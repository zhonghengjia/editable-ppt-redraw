"""Compare the resolved drawing contract with the objects a PPTX consumer opens."""
from collections import defaultdict
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET

from component_assets import IDENTITY, multiply, transform
from reconstruction_scene import RectLink, SourceFrame

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
EMU = 914400
PORT = {'top': '0', 'left': '1', 'bottom': '2', 'right': '3'}


def links(inventory):
    names = {item['id']: item.get('output_name', item['id']) for item in inventory}
    expected = []
    for item in inventory:
        recipe = item.get('construction', {})
        if recipe.get('kind') == 'rect_link':
            start, end = recipe['endpoints']
            options = recipe['options']
            expected.append(dict(slide=item.get('output_slide', 1), name=names[item['id']],
                                 source=names[start], target=names[end],
                                 source_port=PORT[options['source_port']], target_port=PORT[options['target_port']],
                                 start_arrow='none', end_arrow='triangle'))
    return expected


def local(node):
    return node.tag.rsplit('}', 1)[-1]


def visible_objects(tree, matrix=IDENTITY, hidden=False):
    for body in tree:
        kind = local(body)
        if kind not in ('grpSp', 'sp', 'pic', 'graphicFrame', 'cxnSp'):
            continue
        nv = body.find('*/p:cNvPr', NS)
        if nv is None:
            continue
        invisible = hidden or nv.get('hidden') in ('1', 'true')
        yield nv, body, matrix, invisible
        if kind == 'grpSp':
            try:
                mapping = multiply(matrix, transform(body.find('p:grpSpPr/a:xfrm', NS), True)) if matrix else None
            except (TypeError, ValueError):
                mapping = None
            yield from visible_objects(body, mapping, invisible)


def paint(node):
    """Return the explicit effective RGB/none. Other color spaces need editor resolution."""
    if node is None:
        return 'inherited'
    if node.find('a:noFill', NS) is not None:
        return None
    rgb = node.find('a:solidFill/a:srgbClr', NS)
    if rgb is None:
        return 'inherited' if not any(local(c).endswith('Fill') for c in node) else 'unresolved paint'
    transforms = [(local(c), c.get('val')) for c in rgb]
    if any(kind != 'alpha' for kind, value in transforms):
        return 'unresolved paint'
    if any(value != '100000' for kind, value in transforms):
        return 'nonopaque ' + str(rgb.get('val'))
    return rgb.get('val', '').upper()


def label(body, item, scale, check, unknown):
    options = item['construction']['options']
    paragraphs = body.findall('p:txBody/a:p', NS)
    lines = []
    for para in paragraphs:
        pp = para.find('a:pPr', NS)
        defaults = para.find('a:pPr/a:defRPr', NS)
        align = pp.get('algn') if pp is not None else None
        if align is None:
            unknown('text.alignment')
        else:
            check('text.alignment', {'left': 'l', 'right': 'r', 'center': 'ctr'}[options.get('align', 'left')], align)
        line = []
        for run in para:
            if local(run) == 'br':
                line.append('\v')
            if local(run) not in ('r', 'fld'):
                continue
            text = run.findtext('a:t', '', NS)
            line.append(text)
            if not text:
                continue
            styles = [el for el in (run.find('a:rPr', NS), defaults) if el is not None]
            def attribute(key):
                return next((style.get(key) for style in styles if style.get(key) is not None), None)
            face = next((el.get('typeface') for style in styles for el in style.findall('a:latin', NS)), None)
            rgb = next((p for style in styles if (p := paint(style)) != 'inherited'), 'inherited')
            bold = attribute('b')
            size = attribute('sz')
            expected_rgb = options.get('color', '222222').lstrip('#').upper()
            if face is None or face.startswith('+'):
                unknown('text.font')
            else:
                check('text.font', options.get('font', 'Arial').casefold(), face.casefold())
            if rgb in ('inherited', 'unresolved paint'):
                unknown('text.color')
            else:
                check('text.color', expected_rgb, rgb)
            if bold is None:
                unknown('text.bold')
            else:
                check('text.bold', options.get('bold', False), bold in ('true', '1'))
            if size is None:
                unknown('text.size')
            else:
                check('text.size', options['font_size_px'] * scale * 7200, int(size), 1.1)
        lines.append(''.join(line))
    check('text.content', item['text'], '\n'.join(lines))


def stroke(body, expected, width, prefix, check, unknown):
    line = body.find('p:spPr/a:ln', NS)
    color = paint(line)
    if color in ('inherited', 'unresolved paint'):
        unknown(prefix + '.stroke')
    else:
        check(prefix + '.stroke', expected.lstrip('#').upper() if expected else None, color)
    if expected is not None:
        if line is None or line.get('w') is None:
            unknown(prefix + '.stroke_width')
        else:
            check(prefix + '.stroke_width', width * 12700, int(line.get('w')), 2)


def rectangle(body, item, check, unknown):
    opts = item['construction'].get('options', {})
    props = body.find('p:spPr', NS)
    geom = body.find('p:spPr/a:prstGeom', NS)
    check('rectangle.geometry', 'rect', geom.get('prst') if geom is not None else None)
    fill = paint(props)
    if fill in ('inherited', 'unresolved paint'):
        unknown('rectangle.fill')
    else:
        expected = opts.get('fill')
        check('rectangle.fill', expected.lstrip('#').upper() if expected else None, fill)
    stroke(body, opts.get('stroke', '222222'), opts.get('stroke_pt', 1), 'rectangle', check, unknown)


def opaque_rectangle(body):
    geom = body.find('p:spPr/a:prstGeom', NS)
    props = body.find('p:spPr', NS)
    if (geom is None or geom.get('prst') != 'rect' or
            not re.fullmatch('[0-9A-F]{6}', paint(props) or '') or
            any(local(c) in ('scene3d', 'sp3d', 'effectDag') or
                (local(c) == 'effectLst' and len(c)) for c in props)):
        return None
    try:
        w, skew_y, skew_x, h, x, y = transform(props.find('a:xfrm', NS))
    except (TypeError, ValueError):
        return None
    if abs(skew_x) < 1 and abs(skew_y) < 1 and min(w, h) > 0:
        return x, y, x+w, y+h
    return None


def audit(artifact, manifest, ordered_parts):
    inventory = [i for i in manifest['source_inventory'] if i.get('construction') and 'output_id' in i]
    source = manifest['source']
    width = manifest['construction']['slide_width_inches']
    frame = SourceFrame((0, 0, source['width'], source['height']),
                        (0, 0, width, width * source['height'] / source['width']))
    objects = defaultdict(list)
    covers = defaultdict(list)
    declared = {(i.get('output_slide', 1), str(i['output_id'])) for i in inventory}
    with ZipFile(artifact) as archive:
        parts, slide_size = ordered_parts(archive)
        for slide in {i.get('output_slide', 1) for i in inventory}:
            if 1 <= slide <= len(parts):
                tree = ET.fromstring(archive.read(parts[slide-1])).find('p:cSld/p:spTree', NS)
                top = set(tree)
                for rank, (nv, body, parent, hidden) in enumerate(visible_objects(tree)):
                    key = (slide, nv.get('id'))
                    objects[key].append((nv.get('name'), body, parent, hidden, rank))
                    if key not in declared and body in top and not hidden and local(body) == 'sp':
                        area = opaque_rectangle(body)
                        if area:
                            covers[slide].append((rank, area, nv.get('name')))
    issues, pending, order = [], [], {}
    if any(abs(actual - inches * EMU) > 3175 for actual, inches in zip(slide_size, frame.viewport[2:])):
        issues.append(dict(id='canvas', code='slide.size', actual=slide_size, expected_inches=frame.viewport[2:]))
    for item in inventory:
        identity, recipe = item['id'], item['construction']
        slide = item.get('output_slide', 1)
        def check(code, expected, actual, tolerance=None):
            same = expected == actual if tolerance is None else abs(expected - actual) <= tolerance
            if not same:
                finding = dict(id=identity, slide=slide, code=code, expected=expected, actual=actual)
                if finding not in issues:
                    issues.append(finding)
        def unknown(code):
            finding = dict(id=identity, slide=slide, code=code)
            if finding not in pending:
                pending.append(finding)
        hits = objects[(slide, str(item['output_id']))]
        check('object.count', 1, len(hits))
        if len(hits) != 1:
            continue
        name, body, parent, hidden, rank = hits[0]
        check('object.name', item.get('output_name', identity), name)
        check('object.hidden', False, hidden)
        if 'native_signature' in item:
            from native_revision import signature
            try:
                current = signature(body)
            except ValueError:
                check('native.structure', 'native shape or group', local(body))
            else:
                for field, actual in current.items():
                    check('native.' + field, item['native_signature'].get(field), actual)
        if item.get('surface_editing') in ('single_fill', 'single_gradient'):
            # The caller declared one editable paint surface. Nested semantic
            # wrappers are harmless, fragmented paint paths and pictures are not.
            children = [el for el in body.iter() if local(el) in ('sp','pic','graphicFrame','cxnSp')]
            check('surface.editable_units', 1, len(children))
            if len(children) == 1:
                shape = children[0]
                check('surface.type','sp',local(shape))
                if local(shape)=='sp':
                    fills = [local(el) for el in shape.findall('p:spPr/*', NS)
                             if local(el) in ('gradFill','solidFill','noFill','pattFill','blipFill','grpFill')]
                    allowed = ('gradFill',) if item['surface_editing']=='single_gradient' else ('solidFill','gradFill')
                    check('surface.editable_paint', True, len(fills)==1 and fills[0] in allowed)
        order[identity] = (slide, rank)
        kind = recipe['kind']
        if kind == 'rect_link':
            check('object.type', 'cxnSp', local(body))
            if local(body) == 'cxnSp':
                link = RectLink(**recipe['options'])
                stroke(body, link.color, link.width_pt, 'connector', check, unknown)
        if kind not in ('text', 'rectangle'):
            continue
        check('object.type', 'sp', local(body))
        if local(body) != 'sp':
            continue
        if kind == 'text':
            label(body, item, frame.scale, check, unknown)
        else:
            rectangle(body, item, check, unknown)
        try:
            mapping = multiply(parent, transform(body.find('p:spPr/a:xfrm', NS))) if parent is not None else None
        except (ValueError, TypeError):
            mapping = None
        if mapping is None:
            unknown('object.frame')
        else:
            x, y, w, h = frame.place(recipe.get('frame_bbox', item['bbox']))
            for coordinate, want, got in zip(('width','vertical_skew','horizontal_skew','height','x','y'),
                                             (w,0,0,h,x,y), mapping):
                check('frame.' + coordinate, want * EMU, got, 3175)  # 0.25 PowerPoint point
            mw, my, mx, mh, ox, oy = mapping
            if kind == 'text' and max(abs(mx), abs(my)) < 1 and min(mw, mh) > 0:
                for cover_rank, (x0, y0, x1, y1), name in covers[slide]:
                    if cover_rank > rank and x0 <= ox and y0 <= oy and x1 >= ox+mw and y1 >= oy+mh:
                        issues.append(dict(id=identity, slide=slide, code='text.fully_covered', occluder=name))
    for item in inventory:
        identity, recipe = item['id'], item['construction']
        pairs = [(identity, front) for front in recipe.get('behind', [])]
        if recipe.get('parent'):
            pairs.append((recipe['parent'], identity))
        for rear, front in pairs:
            if rear in order and front in order and order[rear][0] == order[front][0] and order[rear][1] >= order[front][1]:
                issues.append(dict(id=identity, slide=order[rear][0], code='paint.order', behind=rear, front=front))
    if 'native_scene' in manifest:
        from native_revision import check_stack
        issues.extend(check_stack(inventory, manifest['native_scene'], objects, order))
    return dict(checked=len(inventory), issues=issues, unverified=pending)
