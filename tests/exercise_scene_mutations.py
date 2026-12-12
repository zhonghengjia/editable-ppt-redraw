"""Optional package-level mutation campaign. Run with --output NEW_DIR."""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import itertools
import random
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import reconstruction_pipeline as pipeline

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
SLIDE = 'ppt/slides/slide1.xml'
# Each expectation is the changed object's identity and an independently observable property.
# Native connector reports identify the changed endpoint/arrow in the issue detail.
EXPECT = {
    'label_suffix': ('label','text.content'), 'label_number': ('label','text.content'),
    'label_duplicate': ('label','text.content'), 'label_hidden': ('label','object.hidden'),
    'label_move_x': ('label','frame.x'), 'label_move_y': ('label','frame.y'),
    'label_width': ('label','frame.width'), 'label_height': ('label','frame.height'),
    'label_font': ('label','text.font'), 'label_size': ('label','text.size'),
    'label_bold': ('label','text.bold'), 'label_color': ('label','text.color'),
    'label_rotate': ('label','frame.vertical_skew'), 'label_alignment': ('label','text.alignment'),
    'box_remove': ('left','object.count'), 'box_ellipse': ('left','rectangle.geometry'),
    'box_fill': ('left','rectangle.fill'), 'box_transparent': ('left','rectangle.fill'),
    'box_line_width': ('left','rectangle.stroke_width'), 'box_line_rgb': ('left','rectangle.stroke'),
    'box_over_label': ('label','paint.order'), 'picture_replaces_box': ('left','object.type'),
    'link_arrow': ('link','end_arrow'), 'link_unbound': ('link','source'),
    'link_port': ('link','target_port'), 'link_remove': ('link','missing_expected_connector')}
CONTROLS = ('original','split_run','explicit_run','angle_zero','opaque_rgb','disjoint_order')


def source_scene(folder, index):
    x = 18 + index % 9 * 4
    y = 21 + index % 7 * 4
    w = 148 + index % 6 * 9
    h = 66 + index % 5 * 5
    right = 344 - index % 8 * 4
    fill = f'{150+index%80:02X}{201+index%42:02X}{241-index%35:02X}'
    ink = f'{36+index%73:02X}{67+index%81:02X}{92+index%61:02X}'
    word = ('Cohort','Samples','Follow-up','Review','Group')[index % 5]
    text = f'{word} {index+101}'
    size = 13 + index % 4
    cy = y + h / 2
    reference = Image.new('RGB', (560,175), 'white')
    draw = ImageDraw.Draw(reference)
    modules, items = [], []
    for seq, (name, left) in enumerate((('left',x), ('right',right)), 1):
        draw.rectangle((left,y,left+w,y+h), fill='#'+fill, outline='#'+ink, width=2)
        bounds = [left,y,w,h]
        module = name+'-mod'
        modules.append(dict(id=module, type='illustration', bbox=bounds, reading_order=seq))
        items.append(dict(id=name, module=module, role='shape', bbox=bounds, representation='native_primitive',
                          construction=dict(kind='rectangle', container=True, observation='Colored rectangular node.',
                                            options=dict(fill=fill, stroke=ink, stroke_pt=1.5))))
    draw.line((x+w,cy,right,cy), fill='#'+ink, width=2)
    draw.polygon([(right,cy),(right-8,cy-4),(right-8,cy+4)],fill='#'+ink)
    try:
        font = ImageFont.truetype('arialbd.ttf',size)
    except OSError:
        font = ImageFont.load_default()
    draw.text((x+10,cy),text,anchor='lm',font=font,fill='#'+ink)
    source = folder/'source.png'
    reference.save(source)
    items.append(dict(id='label',module='left-mod',role='text',text=text,bbox=[x+10,y+10,w-20,h-20],
        representation='native_primitive',construction=dict(kind='text',parent='left',observation='Label in left node.',
        options=dict(font_size_px=size,font='Arial',bold=True,align='left',color=ink))))
    items.append(dict(id='link',module='left-mod',role='connector',bbox=[x+w,cy-1,right-x-w,2],
        representation='native_composite',construction=dict(kind='rect_link',connection='edge',endpoints=['left','right'],
        z=-10,observation='Straight directed link.',options=dict(source_port='right',target_port='left',color=ink))))
    return dict(schema_version=1, mode='faithful', execution_profile='fast', canvas=dict(width=560,height=175),
                source=dict(path=source.name,width=560,height=175,sha256=pipeline.sha(source)),
                targets=[dict(format='pptx',path='candidate.pptx')], modules=modules, source_inventory=items,
                connections=[dict(id='edge',source='left-mod',target='right-mod')], uncertainties=[],
                construction=dict(version=4,slide_width_inches=10))


def package_parts(data):
    with ZipFile(io.BytesIO(data)) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def with_picture(data):
    deck = Presentation(io.BytesIO(data))
    payload = io.BytesIO()
    Image.new('RGB',(30,20),'#89ABCD').save(payload, format='PNG')
    payload.seek(0)
    deck.slides[0].shapes.add_picture(payload,0,0,Inches(2),Inches(.6)).name = 'standin'
    result = io.BytesIO()
    deck.save(result)
    return package_parts(result.getvalue())


def first(node, path):
    return node.xpath(path, namespaces=NS)[0]


def named(node, name):
    return node.xpath('.//p:cNvPr[@name=$name]/../..',namespaces=NS,name=name)[0]


def mutate(root, case):
    text, box, link = (named(root,name) for name in ('label','left','link'))
    run = first(text,'.//a:r')
    string = first(run,'a:t')
    font = first(text,'.//a:defRPr')
    props = first(box,'p:spPr')
    frame = first(text,'p:spPr/a:xfrm')
    tree = box.getparent()
    changes = {
        'label_hidden':(text,'.//p:cNvPr','hidden','1'),
        'label_font':(font,'a:latin','typeface','Courier New'),
        'label_size':(text,'.//a:defRPr','sz',str(int(font.get('sz'))+500)),
        'label_bold':(text,'.//a:defRPr','b','0'),
        'label_color':(font,'a:solidFill/a:srgbClr','val','CE2244'),
        'label_rotate':(text,'p:spPr/a:xfrm','rot','1200000'),
        'label_alignment':(text,'.//a:pPr','algn','r'),
        'box_ellipse':(props,'a:prstGeom','prst','ellipse'),
        'box_fill':(props,'a:solidFill/a:srgbClr','val','FF9911'),
        'box_line_width':(props,'a:ln','w','88900'),
        'box_line_rgb':(props,'a:ln//a:srgbClr','val','FF2200'),
        'link_arrow':(link,'.//a:tailEnd','type','none'),
        'link_port':(link,'.//a:endCxn','idx','0'),
        'angle_zero':(text,'p:spPr/a:xfrm','rot','0')}
    if case in changes:
        node, path, key, value = changes[case]
        first(node,path).set(key,value)
    elif case in ('label_move_x','label_move_y','label_width','label_height'):
        key = {'label_move_x':'x','label_move_y':'y','label_width':'cx','label_height':'cy'}[case]
        extent = key.startswith('c')
        node = first(frame,'a:ext' if extent else 'a:off')
        node.set(key,str(int(node.get(key))+(-180000 if extent else 210000)))
    elif case == 'label_suffix':
        string.text += ' extra'
    elif case == 'label_number':
        string.text = string.text[:-1] + 'X'
    elif case == 'label_duplicate':
        string.text += ' ' + string.text
    elif case == 'box_remove':
        tree.remove(box)
    elif case == 'box_transparent':
        props.replace(first(props,'a:solidFill'),etree.Element('{%s}noFill'%NS['a']))
    elif case == 'box_over_label':
        text.addnext(box)
    elif case == 'picture_replaces_box':
        picture = named(root,'standin')
        meta = first(picture,'.//p:cNvPr')
        for key in ('id','name'):
            meta.set(key,first(box,'.//p:cNvPr').get(key))
        first(picture,'p:spPr').replace(first(picture,'p:spPr/a:xfrm'),copy.deepcopy(first(props,'a:xfrm')))
        tree.replace(box,picture)
    elif case == 'link_unbound':
        binding = first(link,'.//a:stCxn')
        binding.getparent().remove(binding)
    elif case == 'link_remove':
        tree.remove(link)
    elif case == 'split_run':
        other = copy.deepcopy(run)
        string.text, first(other,'a:t').text = string.text[:3],string.text[3:]
        run.addnext(other)
    elif case == 'explicit_run':
        style = copy.deepcopy(font)
        style.tag = '{%s}rPr'%NS['a']
        run.insert(0,style)
    elif case == 'opaque_rgb':
        etree.SubElement(first(props,'a:solidFill/a:srgbClr'),'{%s}alpha'%NS['a'],val='100000')
    elif case == 'disjoint_order':
        tree.append(named(root,'right'))
    elif case != 'original':
        raise ValueError(case)


def localized(checks, expected):
    identity, code = expected
    for check in checks:
        if check['status'] != 'FAIL' or check['check'] not in ('authored_scene','native_connections'):
            continue
        for finding in check['detail']['issues']:
            if finding.get('id',finding.get('name')) != identity:
                continue
            if finding['code'] == code or (
                    finding['code'] == 'semantic_connection_mismatch' and
                    finding['detail'].startswith(code+':')):
                return True
    return False


def compound_cases(index):
    """Cross independent properties; one deleted object must not mask another expectation."""
    omitted={'box_over_label','box_remove','picture_replaces_box','link_remove'}
    groups=[[op for op,(obj,_) in EXPECT.items() if obj==owner and op not in omitted]
            for owner in ('label','left','link')]
    doubles=[pair for a,b in itertools.combinations(groups,2) for pair in itertools.product(a,b)]
    rng=random.Random(41001+index)
    return rng.sample(doubles,100)+rng.sample(list(itertools.product(*groups)),100)


def exercise(folder, index, compound=False):
    folder.mkdir()
    manifest = folder/'manifest.json'
    pipeline.write_json(manifest,source_scene(folder,index))
    pipeline.prepare(manifest,folder/'prepared')
    built = folder/'built'
    pipeline.build(folder/'prepared',built)
    base = (built/'candidate.pptx').read_bytes()
    plain, picture = package_parts(base), with_picture(base)
    quality = pipeline.load('run-quality-checks').run_checks
    results = []
    faults=compound_cases(index) if compound else [(c,) for c in EXPECT]
    for ops in faults+[(c,) for c in CONTROLS]:
        case='+'.join(ops)
        parts = picture if case == 'picture_replaces_box' else plain
        root = etree.fromstring(parts[SLIDE])
        for operation in ops:
            mutate(root,operation)
        xml = etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
        artifact = folder/(case+'.pptx')
        with ZipFile(artifact,'x',ZIP_DEFLATED) as archive:
            for name, value in parts.items():
                archive.writestr(name,xml if name == SLIDE else value)
        report = quality(artifact,built/'resolved-manifest.json')
        passed = report['automation_passed']
        expected=[EXPECT[c] for c in ops if c in EXPECT]
        ok = (not passed and all(localized(report['checks'],e) for e in expected)) if expected else passed
        results.append(dict(layout=index, case=case, expected=expected if compound else EXPECT.get(case), accepted=passed,
                            matched=ok, artifact=artifact.name, slide_sha256=hashlib.sha256(xml).hexdigest()))
    pipeline.write_json(folder/'scores.json',results)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--layouts',type=int,default=50)
    parser.add_argument('--compound',action='store_true',help='Run 100 double and 100 triple faults per layout')
    args = parser.parse_args()
    if not 1 <= args.layouts <= 500:
        parser.error('choose 1 to 500 layouts')
    args.output.mkdir(parents=True,exist_ok=False)
    results = []
    for index in range(args.layouts):
        results.extend(exercise(args.output/f'{index:03d}',index,args.compound))
    faults = [r for r in results if r['expected']]
    distinct = len({r['slide_sha256'] for r in faults})
    errors = [r for r in results if not r['matched']]
    pipeline.write_json(args.output/'summary.json',dict(faults=len(faults),distinct_faults=distinct,
                       controls=len(results)-len(faults),errors=errors))
    print(f'{len(faults)} faults, {distinct} distinct slide payloads, {len(results)-len(faults)} controls, {len(errors)} mismatches')
    return int(bool(errors) or distinct != len(faults))


if __name__ == '__main__':
    raise SystemExit(main())
