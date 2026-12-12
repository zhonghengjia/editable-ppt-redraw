"""Source-marked observations on an independently exported PowerPoint editing unit."""
from pathlib import Path
import base64
import hashlib
import math
import re
import zlib
import numpy as np
from PIL import Image, ImageFilter
from component_geometry import MAX_PIXELS, support_region


def _support_mask(probe):
    size = probe.get('size')
    if (set(probe) != {'kind', 'name', 'size', 'mask', 'max_connected_pixels'}
            or not isinstance(size, list) or len(size) != 2
            or any(type(n) is not int or n < 1 for n in size)
            or math.prod(size) > MAX_PIXELS or type(probe['max_connected_pixels']) is not int
            or not 0 <= probe['max_connected_pixels'] < math.prod(size)
            or not isinstance(probe['mask'], str) or len(probe['mask']) > 200000):
        raise ValueError('invalid isolation support dimensions, mask or limit')
    count = math.prod(size)
    expected = (count + 7) // 8
    decoder = zlib.decompressobj()
    try:
        packed = decoder.decompress(base64.b64decode(probe['mask'], validate=True), expected + 1)
    except (ValueError, zlib.error) as exc:
        raise ValueError('invalid compressed support') from exc
    if len(packed) != expected or not decoder.eof or decoder.unused_data:
        raise ValueError('support length disagrees with export size')
    return np.unpackbits(np.frombuffer(packed, dtype=np.uint8), count=count).reshape(size[::-1]).astype(bool)


def _compare_support(pixels, probe):
    row = dict(name=probe['name'], kind='support', differences=[])
    if list(pixels.shape[:2][::-1]) != probe['size']:
        return dict(row, status='NOT_VERIFIED', reason='registered export dimensions differ')
    reference = _support_mask(probe)
    # Exclude only the one-pixel boundary of the trusted reference. Never erode
    # the candidate: a narrow new crack must remain measurable.
    mask = Image.fromarray(reference.astype('uint8') * 255)
    interior = np.asarray(mask.filter(ImageFilter.MinFilter(3))) > 0
    exterior = np.asarray(mask.filter(ImageFilter.MaxFilter(3))) == 0
    actual = pixels[:, :, 3] >= 128
    for key, diff in [('missing', interior & ~actual), ('extra', exterior & actual)]:
        region = support_region(diff)
        row[key] = dict(area=region['area'], bbox=region['bbox'], total=int(diff.sum()))
        if region['area'] > probe['max_connected_pixels']:
            row['differences'].append(key)
    return dict(row, status='FAIL' if row['differences'] else 'PASS')


def validate(checks):
    """Normalized rectangles are [left, top, right, bottom] in the isolated export."""
    if not isinstance(checks, list) or not 1 <= len(checks) <= 128:
        raise ValueError('isolated_checks requires 1 to 128 source observations')
    seen = set()
    for probe in checks:
        if not isinstance(probe, dict):
            raise ValueError('invalid isolation observation')
        name, kind = probe.get('name'), probe.get('kind')
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError('each isolation observation requires a unique name')
        seen.add(name)
        if kind == 'support':
            _support_mask(probe)
            continue
        fields = {'name', 'kind', 'rect'}
        if kind == 'color':
            fields.add('rgb')
        if kind == 'tone':
            fields.update(('opacity','rgb','spread'))
        if set(probe) != fields or kind not in ('clear','ink','color','tone'):
            raise ValueError('expected clear/ink/color/tone observation with its own fields')
        rect = probe['rect']
        if not isinstance(rect, list) or len(rect) != 4 or not all(
                type(n) in (int, float) and math.isfinite(n) and 0 <= n <= 1 for n in rect):
            raise ValueError('invalid normalized isolation rectangle')
        if rect[0] >= rect[2] or rect[1] >= rect[3]:
            raise ValueError('empty isolation rectangle')
        for key in fields.intersection(('rgb','spread')):
            if not isinstance(probe[key],str) or not re.fullmatch('[0-9A-Fa-f]{6}', probe[key]):
                raise ValueError(f'expected six hexadecimal digits for {key}')
        if kind == 'tone' and not (type(probe['opacity']) in (int,float) and 0 <= probe['opacity'] <= 1):
            raise ValueError('expected mean opacity between zero and one')


def paint_moments(region):
    rgb=region[:,:,:3].astype(float)
    weights=region[:,:,3:4].astype(float)/255
    mass=weights.sum()
    center=(rgb*weights).sum(axis=(0,1))/max(mass,1.e-9)
    spread=np.sqrt((((rgb-center)**2)*weights).sum(axis=(0,1))/max(mass,1.e-9))
    return float(weights.mean()),center,spread


def measure(image, checks):
    validate(checks)
    if 'A' not in image.getbands() and 'transparency' not in image.info:
        raise ValueError('isolated observation requires an image with real alpha')
    pixels = np.asarray(image.convert('RGBA'))
    h, w = pixels.shape[:2]
    results = []
    for probe in checks:
        if probe['kind'] == 'support':
            results.append(_compare_support(pixels, probe))
            continue
        x0, y0, x1, y1 = probe['rect']
        # Include pixel centers inside the marked rectangle, without bleed from adjacent pixels.
        bounds = [math.ceil(v*size-.5) for v, size in zip((x0,y0,x1,y1),(w,h,w,h))]
        l,t,r,b = bounds
        region = pixels[t:b,l:r]
        row = dict(name=probe['name'], kind=probe['kind'], pixels=int(region.shape[0]*region.shape[1]))
        if row['pixels'] < 4:
            row['status'] = 'NOT_VERIFIED'
        else:
            alpha = region[:,:,3]
            if probe['kind'] == 'tone':
                observed,center,spread=paint_moments(region)
                differences=[]
                if abs(observed-probe['opacity'])>.08:
                    differences.append('coverage')
                if min(observed,probe['opacity'])*row['pixels']>=3:
                    for field,actual,limit in [('rgb',center,28),('spread',spread,22)]:
                        expected=np.array(list(bytes.fromhex(probe[field])))
                        if np.max(np.abs(actual-expected))>limit:
                            differences.append(field)
                row.update(mean_opacity=round(observed,5),differences=differences,status='FAIL' if differences else 'PASS')
                results.append(row)
                continue
            if probe['kind'] == 'clear':
                matching = alpha <= 24
            elif probe['kind'] == 'ink':
                matching = alpha >= 224
            else:
                rgb = np.array(list(bytes.fromhex(probe['rgb'])), dtype=np.int16)
                matching = (alpha >= 224) & (np.abs(region[:,:,:3].astype(np.int16)-rgb).max(axis=2) <= 32)
            fraction = float(np.mean(matching))
            row.update(matching_fraction=round(fraction,5), status='PASS' if fraction >= .85 else 'FAIL')
        results.append(row)
    return results


def reference_checks(image):
    """Sample stable interiors from a trusted isolated reference, before seeing a candidate."""
    if 'A' not in image.getbands() and 'transparency' not in image.info:
        raise ValueError('reference needs its own alpha channel')
    data=np.array(image.convert('RGBA'))
    h,w=data.shape[:2]
    checks=[]
    for iy in range(8):
        for ix in range(8):
            rect=[(ix+.13)/8,(iy+.13)/8,(ix+.87)/8,(iy+.87)/8]
            l,t,r,b=[math.ceil(v*s-.5) for v,s in zip(rect,(w,h,w,h))]
            area=data[t:b,l:r]
            if area.shape[0]*area.shape[1]<4:
                continue
            alpha=area[:,:,3]
            check=dict(name=f'grid-{ix}-{iy}',rect=rect)
            if np.all(alpha<=24):
                check['kind']='clear'
            else:
                opacity,center,spread=paint_moments(area)
                check.update(kind='tone',opacity=round(opacity,5),
                             rgb=bytes(np.rint(center).astype('uint8')).hex().upper(),
                             spread=bytes(np.rint(spread).astype('uint8')).hex().upper())
            checks.append(check)
    if not checks or all(c['kind']=='clear' for c in checks):
        raise ValueError('no stable foreground at this scale; mark distinctive source regions manually')
    if w*h <= MAX_PIXELS and np.any(data[:,:,3] >= 128):
        packed = np.packbits(data[:,:,3] >= 128).tobytes()
        checks.append(dict(name='registered-support', kind='support', size=[w,h],
                           mask=base64.b64encode(zlib.compress(packed)).decode('ascii'),
                           max_connected_pixels=max(3, math.ceil(min(w,h) * .05))))
    return checks


def audit(items, office):
    issues, pending, measurements = [], [], []
    for item in items:
        identity = item['id']
        slide = item.get('output_slide',1)
        want = str(item.get('output_id',''))
        try:
            validate(item['isolated_checks'])
            if not office or office.get('status') != 'BOUND':
                raise ValueError('fresh bound Office isolation evidence required')
            hits = [shape for page in office['slides'] if page['index']==slide for shape in page['shapes']
                    if str(shape['shape_id']) == want]
            if len(hits) != 1 or hits[0]['name'] != item.get('output_name',identity):
                raise ValueError('resolved shape id and name must match exactly')
            obj = hits[0]
            ref = obj.get('isolated_export')
            if not isinstance(ref,dict):
                raise ValueError('no independent PNG export for this object')
            root = Path(office['evidence_path']).parent.resolve()
            expected = f'unit-{slide}-{int(want)}.png'
            if ref.get('path') != expected:
                raise ValueError('isolated export must use its slide and object ID')
            path=(root/expected).resolve()
            if path.parent != root or hashlib.sha256(path.read_bytes()).hexdigest()!=ref.get('sha256'):
                raise ValueError('isolated PNG file or digest mismatch')
            with Image.open(path) as im:
                if im.format != 'PNG':
                    raise ValueError('isolated export must be PNG')
                results=measure(im,item['isolated_checks'])
            for row in results:
                record=dict(id=identity,slide=slide,**row)
                measurements.append(record)
                if row['status']=='FAIL':
                    issues.append(record)
                elif row['status']!='PASS':
                    pending.append(record)
        except (ValueError,OSError,KeyError,TypeError) as exc:
            pending.append(dict(id=identity,slide=slide,reason=str(exc)))
    return dict(units=len(items), measurements=measurements, issues=issues, unverified=pending)


def fine_difference(reference, candidate, threshold=.05, node=None):
    """Diagnostic for a reference and a final isolated export at the identical scale and pose."""
    from component_fidelity import worker, rgba, MAX_PIXELS
    if reference.size!=candidate.size or reference.width*reference.height>MAX_PIXELS:
        raise ValueError('supply equal-sized source and candidate crops of at most one million pixels')
    w,h=reference.size
    results={}
    for matte in ('black','white'):
        planes=[]
        for image in (reference,candidate):
            back=Image.new('RGBA',image.size,matte)
            back.alpha_composite(image.convert('RGBA'))
            planes.append(rgba(back))
        results[matte]=worker(dict(action='compare',width=w,height=h,first=planes[0],second=planes[1],
                                   window=min(16,w,h),threshold=threshold),node)
    return dict(size=[w,h],threshold=threshold,mattes=results)


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description='Draft normalized isolation observations from an independently identified source component.')
    parser.add_argument('reference',type=Path)
    parser.add_argument('--compare',type=Path,help='Compare a registered crop using bundled Pixelmatch on two mattes')
    parser.add_argument('--node',help='Existing Node.js executable for the fine comparison')
    parser.add_argument('--threshold',type=float,default=.05)
    args=parser.parse_args()
    with Image.open(args.reference) as source:
        if args.compare:
            with Image.open(args.compare) as candidate:
                result=fine_difference(source,candidate,args.threshold,args.node)
        else:
            result=reference_checks(source)
        print(json.dumps(result,indent=2))
