"""Inspect native drawing units, then apply the same reviewed constraints to a new PPTX."""
from collections import defaultdict
from copy import deepcopy
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

from lxml import etree as ET

from scene_readback import NS, local

PT = 12700
DRAWING = ('grpSp', 'sp', 'cxnSp', 'pic', 'graphicFrame')
PROPERTIES = {
    'frame': ('xfrm',),
    'geometry': ('prstGeom', 'custGeom'),
    'paint': ('noFill', 'solidFill', 'gradFill', 'pattFill', 'blipFill', 'grpFill', 'ln'),
}


def _nv(shape):
    return shape.find('*/p:cNvPr', NS)


def _parts(unit):
    yield unit
    if local(unit) == 'grpSp':
        for child in unit:
            if local(child) in DRAWING:
                yield from _parts(child)


def _props(shape):
    return shape.find('p:grpSpPr' if local(shape) == 'grpSp' else 'p:spPr', NS)


def _values(node):
    # Compare DrawingML values, independent of prefixes, attribute order and whitespace.
    attrs = dict(node.attrib)
    if local(node) == 'xfrm':
        for key in ('rot', 'flipH', 'flipV'):
            if attrs.get(key) in ('0', 'false'):
                del attrs[key]
    children = [_values(c) for c in node if local(c) != 'extLst'
                and not (local(c) == 'alpha' and c.get('val') == '100000')]
    return node.tag, sorted(attrs.items()), children


def signature(unit):
    """Capture the emitted native drawing, separately from text and the rendered reference."""
    parts = list(_parts(unit))
    values = defaultdict(list)
    for part in parts:
        nv = _nv(part)
        if nv is None:
            raise ValueError('native component missing object identity')
        values['members'].append((local(part), nv.get('id'), nv.get('name'),
                                  sum(local(c) in DRAWING for c in part)))
        values['visibility'].append(nv.get('hidden') in ('1','true'))
        props = _props(part)
        if props is None:
            raise ValueError('cannot compare this native drawing type')
        for field, tags in PROPERTIES.items():
            values[field].append([_values(c) for c in props if local(c) in tags])
    return {key: hashlib.sha256(json.dumps(value, separators=(',',':')).encode()).hexdigest()
            for key, value in values.items()}


def capture(slide, inventory, receipt):
    """Record component internals before serialization, plus author-declared editing groups."""
    shapes = {shape.name: shape for shape in slide.shapes}
    units = {row['id']: row['editing_group'] for row in receipt['items']}
    for item in inventory:
        if item['construction']['kind'] not in ('native_component', 'svg', 'trace'):
            continue
        group = units[item['id']]
        shape = (next(s for s in shapes[group].shapes if s.name == item['id'])
                 if group else shapes[item['id']])
        item['native_signature'] = signature(shape._element)
    groups = [dict(g, transform=group_transform(shapes[g['id']]._element))
              for g in receipt['editing_groups']]
    return {'order': receipt['paint_order'], 'groups': groups}


def group_transform(unit):
    xf = _props(unit).find('a:xfrm', NS)
    return json.dumps(_values(xf)) if xf is not None else None


def check_stack(inventory, scene, objects, order):
    issues = []
    for group in scene['groups']:
        hits = objects[1,str(group['shape_id'])]
        if len(hits) != 1 or hits[0][0] != group['id'] or local(hits[0][1]) != 'grpSp':
            issues.append(dict(id=group['id'],code='group.identity'))
            continue
        body = hits[0][1]
        names = [_nv(el).get('name') for el in body if local(el) in DRAWING]
        if names != group['members']:
            issues.append(dict(id=group['id'],code='group.members',actual=names,expected=group['members']))
        if group_transform(body) != group['transform']:
            issues.append(dict(id=group['id'],code='group.frame'))
    # Independent disjoint units may be reordered without changing the picture.
    by_id = {item['id']:item for item in inventory}
    ordered = [key for key in scene['order'] if key in order]
    if all(order[a] < order[b] for a,b in zip(ordered,ordered[1:])):
        return issues
    for index, back in enumerate(ordered):
        x,y,w,h = by_id[back]['bbox']
        for front in ordered[index+1:]:
            if order[back] < order[front]:
                continue
            u,v,s,t = by_id[front]['bbox']
            if x < u+s and u < x+w and y < v+t and v < y+h:
                issues.append(dict(id=back,code='paint.stack',expected_front=front))
    return issues


def _unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('repeated JSON property in native plan')
    return dict(pairs)


def _number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError('a finite coordinate is required')
    return value


def _fraction(value):
    if not 0 <= _number(value) <= 1:
        raise ValueError('slide fraction must lie in [0,1]')
    return value


def _objects(tree):
    objects = defaultdict(list)
    for part in tree:
        if local(part) in DRAWING:
            objects[_nv(part).get('name')].append(part)
    return objects


def _one(objects, name):
    if not isinstance(name, str) or not name.strip() or len(objects.get(name, [])) != 1:
        raise ValueError(f'expected one top-level object named {name!r}')
    return objects[name][0]


def _axis(size, spec, claim, issues):
    if (not isinstance(spec,dict) or set(spec) != {'name','direction','position','stations'}
            or spec['direction'] not in ('x','y')):
        raise ValueError('axis requires name, direction (x/y), position and stations')
    along = 0 if spec['direction'] == 'x' else 1
    across = 1-along
    cross = round(_fraction(spec['position']) * size[across])
    stations = spec['stations']
    if not isinstance(stations, list) or len(stations) < 2:
        raise ValueError('at least two ordered stations required')

    def place(name, center, perpendicular, line=None, text_span=None):
        obj = claim(name)
        if local(obj) not in ('sp','grpSp','cxnSp') or _nv(obj).get('hidden') in ('1','true'):
            raise ValueError(f'{name}: unsupported or hidden axis object')
        props = _props(obj)
        xf = props.find('a:xfrm', NS)
        if xf is None or int(xf.get('rot','0')) % 21600000:
            raise ValueError(f'{name}: missing or rotated frame')
        off, ext = xf.find('a:off',NS), xf.find('a:ext',NS)
        if off is None or ext is None:
            raise ValueError(f'{name}: incomplete frame')
        origin = [int(off.get(k)) for k in ('x','y')]
        span = [int(ext.get(k)) for k in ('cx','cy')]
        prev = origin + span
        if line:
            geom = props.find('a:prstGeom',NS)
            if (local(obj) != 'cxnSp' or geom is None or geom.get('prst') not in ('line','straightConnector1')
                    or obj.find('.//a:stCxn', NS) is not None or obj.find('.//a:endCxn',NS) is not None):
                raise ValueError(f'{name}: use an unbound straight guide only')
            if line == 'axis':
                span[across] = 0
            else:
                span[along] = 0
                span[across] = line
        elif local(obj) == 'cxnSp' or min(span) <= 0:
            raise ValueError(f'{name}: expected a positive shape frame')
        if text_span is not None:
            text_box = obj.find('p:nvSpPr/p:cNvSpPr',NS)
            if (text_box is None or text_box.get('txBox') not in ('1','true')
                    or round(text_span*PT) <= 0):
                raise ValueError(f'{name}: span_pt needs a text box and a positive size')
            span[along] = round(text_span*PT)
        if center is not None:
            origin[along] = round(center - span[along]/2)
        origin[across] = round(perpendicular - span[across]/2)
        if min(span) < 0 or any(origin[j] < 0 or origin[j]+span[j] > size[j] for j in (0,1)):
            raise ValueError(f'{name}: planned frame outside slide')
        new = origin + span
        if max(abs(a-b) for a,b in zip(prev,new)) > 1:
            issues.append(dict(id=name, code='axis.frame', actual_emu=prev, expected_emu=new))
            for j, key in enumerate(('x','y')):
                off.set(key, str(origin[j]))
                ext.set('c'+key, str(span[j]))
        return origin[along], origin[along]+span[along]

    start,end = place(spec['name'],None,cross,'axis')
    previous = -1
    for station in stations:
        if (not isinstance(station,dict) or not {'at','mark'} <= set(station)
                <= {'at','mark','followers','guides'}):
            raise ValueError('invalid station fields')
        center = round(_fraction(station['at']) * size[along])
        if not start <= center <= end or center <= previous:
            raise ValueError('stations must advance within the axis span')
        previous = center
        place(station['mark'],center,cross)
        if any(not isinstance(station.get(k,[]),list) for k in ('followers','guides')):
            raise ValueError('followers and guides must be lists')
        for follow in station.get('followers',[]):
            if (not isinstance(follow,dict) or not {'name','offset_pt'} <= set(follow)
                    <= {'name','offset_pt','span_pt'}):
                raise ValueError('invalid follower')
            span = _number(follow['span_pt']) if 'span_pt' in follow else None
            place(follow['name'],center,cross + _number(follow['offset_pt'])*PT,text_span=span)
        for guide in station.get('guides',[]):
            if not isinstance(guide,dict) or set(guide) != {'name','from_pt','to_pt'}:
                raise ValueError('invalid guide')
            low, high = [_number(guide[k])*PT for k in ('from_pt','to_pt')]
            if round(high-low) < 1:
                raise ValueError('guide requires increasing offsets')
            place(guide['name'],center,cross+(low+high)/2,round(high-low))


def _restore(target, baseline, name, issues):
    before, wanted = signature(target), signature(baseline)
    if before['members'] != wanted['members']:
        raise ValueError(f'{name}: changed membership or identity requires source reconstruction')
    for obj, original in zip(_parts(target), _parts(baseline)):
        if local(obj) not in ('sp','grpSp'):
            raise ValueError('only native vector shapes and their groups can be restored')
        src = _props(original)
        if any(k.startswith('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}')
               for c in src.iter() for k in c.attrib):
            raise ValueError('linked drawing properties cannot be transplanted')
        dst = _props(obj)
        if before['visibility'] != wanted['visibility']:
            _nv(obj).set('hidden',_nv(original).get('hidden','0'))
        for field, tags in PROPERTIES.items():
            if before[field] == wanted[field]:
                continue
            original_nodes = [c for c in src if local(c) in tags]
            for child in list(dst):
                if local(child) in tags:
                    dst.remove(child)
            # Schema order is xfrm, geometry, paints, line, effects and extensions.
            before_tags = [k for group in list(PROPERTIES.values())[:list(PROPERTIES).index(field)]
                           for k in group]
            position = sum(local(c) in before_tags for c in dst)
            for offset,child in enumerate(original_nodes):
                dst.insert(position+offset,deepcopy(child))
    for field in wanted:
        if before[field] != wanted[field]:
            issues.append(dict(id=name,code='native.'+field))
    if signature(target) != wanted:
        raise ValueError(f'{name}: native repair could not reproduce the requested properties')


def _slide(data, number, ordered_parts):
    with ZipFile(io.BytesIO(data)) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('duplicate package paths')
        parts, size = ordered_parts(archive)
        if type(number) is not int or not 1 <= number <= len(parts) or min(size) <= 0:
            raise ValueError('invalid slide index or dimensions')
        part = parts[number-1]
        xml = ET.fromstring(archive.read(part), parser=ET.XMLParser(resolve_entities=False, no_network=True))
        return part, size, xml, _objects(xml.find('p:cSld/p:spTree',NS))


def _plan(data, plan, reference, ordered_parts):
    if not isinstance(plan,dict) or 'slide' not in plan or set(plan)-{'slide','axes','restore'}:
        raise ValueError('invalid native plan')
    if not isinstance(plan.get('axes',[]),list) or (reference is not None and 'restore' not in plan):
        raise ValueError('axes must be a list and any reference needs a restore rule')
    part, size, xml, objects = _slide(data,plan['slide'],ordered_parts)
    claimed, issues = set(), []
    def claim(name):
        shape = _one(objects,name)
        if name in claimed:
            raise ValueError(f'duplicate native target {name}')
        claimed.add(name)
        return shape
    if 'restore' in plan:
        rule = plan['restore']
        if (not isinstance(rule,dict) or set(rule) != {'sha256','names'} or not isinstance(rule['names'],list)
                or not rule['names'] or reference is None or hashlib.sha256(reference).hexdigest() != rule['sha256']):
            raise ValueError('need named native units and matching reviewed reference digest')
        ref_part, ref_size, _, originals = _slide(reference,plan['slide'],ordered_parts)
        if size != ref_size or part != ref_part:
            raise ValueError('reference slide or dimensions differ')
        for name in rule['names']:
            _restore(claim(name),_one(originals,name),name,issues)
    for spec in plan.get('axes',[]):
        _axis(size,spec,claim,issues)
    if not claimed:
        raise ValueError('empty native plan')
    return part, xml, dict(slide=plan['slide'],checked=len(claimed),issues=issues)


def review(artifact, plan_file, ordered_parts, reference=None, output=None, input_sha256=None):
    """Audit entirely in memory. A write requires the reviewed input hash and a clean second read."""
    data = Path(artifact).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    plan = json.loads(Path(plan_file).read_bytes(),object_pairs_hook=_unique)
    baseline = Path(reference).read_bytes() if reference else None
    part, xml, report = _plan(data,plan,baseline,ordered_parts)
    report['input_sha256'] = digest
    if output is None:
        return report
    output = Path(output)
    if digest != input_sha256 or output.suffix.lower() != '.pptx' or Path(artifact).suffix.lower() != '.pptx':
        raise ValueError('repair requires the inspected PPTX hash and a new PPTX destination')
    if not report['issues']:
        raise ValueError('no native changes needed')
    buffer = io.BytesIO()
    with ZipFile(io.BytesIO(data)) as src, ZipFile(buffer,'w') as dst:
        if any(n.lower().startswith('_xmlsignatures/') for n in src.namelist()):
            raise ValueError('signed presentations require a separate reauthoring decision')
        for member in src.infolist():
            payload = (ET.tostring(xml,encoding='UTF-8',xml_declaration=True,standalone=True)
                       if member.filename == part else src.read(member))
            dst.writestr(member,payload)
    result = buffer.getvalue()
    if _plan(result,plan,baseline,ordered_parts)[2]['issues']:
        raise ValueError('reopened package still violates native plan')
    with output.open('xb') as stream:
        stream.write(result)
    return dict(report, output_sha256=hashlib.sha256(result).hexdigest(), status='RECHECKED_NATIVE_PLAN',
                visual_review='NOT_PERFORMED')
