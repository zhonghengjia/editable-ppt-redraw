"""Source-pixel grids, native PowerPoint tables and position-sensitive readback."""
from itertools import accumulate
import math
import re


SIDES = {'left': 'lnL', 'right': 'lnR', 'top': 'lnT', 'bottom': 'lnB'}


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def color(value):
    return isinstance(value, str) and re.fullmatch(r'#?[a-fA-F0-9]{6}', value)


def checked_style(value, base):
    if not isinstance(value, dict) or value.keys() - {
        'font', 'font_size_px', 'color', 'fill', 'align', 'bold', 'borders'
    }:
        raise ValueError('unsupported native table style field')
    style = {**base, **value}
    if (not positive(style.get('font_size_px')) or not isinstance(style['font'], str)
            or not style['font'].strip() or type(style['bold']) is not bool
            or style['align'] not in ('left', 'center', 'right') or not color(style['color'])
            or (style['fill'] is not None and not color(style['fill']))):
        raise ValueError('invalid native table font, size, alignment or color')
    borders = value.get('borders', {})
    if not isinstance(borders, dict) or borders.keys() - SIDES.keys():
        raise ValueError('invalid native table border sides')
    for spec in borders.values():
        if spec is not None and (not isinstance(spec, dict) or set(spec) != {'color', 'width_px'}
                                 or not color(spec['color']) or not positive(spec['width_px'])):
            raise ValueError('a visible border requires color and positive width_px')
    style['borders'] = {**base.get('borders', {}), **borders}
    return style


def observed_cells(options, bbox):
    """Collect each visible owner once. None marks a covered cell; '' is real content."""
    if not isinstance(options, dict) or set(options) != {'column_widths_px', 'row_heights_px', 'cells', 'style'}:
        raise ValueError('table needs column_widths_px, row_heights_px, cells and style')
    widths, heights, cells = (options[k] for k in ('column_widths_px', 'row_heights_px', 'cells'))
    for tracks, size in ((widths, bbox[2]), (heights, bbox[3])):
        if (not isinstance(tracks, list) or not tracks or not all(positive(n) for n in tracks)
                or not math.isclose(sum(tracks), size, rel_tol=0, abs_tol=1e-6)):
            raise ValueError('table tracks must be positive source-pixel lengths summing to its bbox')
    if (not isinstance(cells, list) or len(cells) != len(heights)
            or any(not isinstance(row, list) or len(row) != len(widths) for row in cells)):
        raise ValueError('table cell matrix must match the observed tracks')
    default = checked_style(options['style'], dict(font='Arial', align='left', color='222222', bold=False, fill=None))
    occupied = set()
    owners = []
    for r, row in enumerate(cells):
        for c, value in enumerate(row):
            label = f'R{r+1}C{c+1}'
            if (r, c) in occupied:
                if value is not None:
                    raise ValueError(f'{label}: a covered cell must be null')
                continue
            cell = {'text': value} if isinstance(value, str) else value
            if (not isinstance(cell, dict) or cell.keys() - {'text', 'row_span', 'col_span', 'style'}
                    or not isinstance(cell.get('text'), str)):
                raise ValueError(f'{label}: expected transcribed text, including explicit blank cells')
            rs, cs = cell.get('row_span', 1), cell.get('col_span', 1)
            if (type(rs) is not int or type(cs) is not int or min(rs, cs) < 1
                    or r + rs > len(heights) or c + cs > len(widths)):
                raise ValueError(f'{label}: invalid or out-of-grid span')
            region = {(rr, cc) for rr in range(r, r + rs) for cc in range(c, c + cs)}
            if occupied.intersection(region):
                raise ValueError(f'{label}: overlapping table spans')
            occupied.update(region)
            style = checked_style(cell['style'], default) if 'style' in cell else default
            owners.append((r, c, rs, cs, cell['text'], style))
    return owners


def _track_lengths(pixels, extent):
    total = sum(pixels)
    edges = [0] + [round(edge * extent / total) for edge in accumulate(pixels)]
    return [b-a for a, b in zip(edges, edges[1:])]


def _paint(cell, style, emu_per_px):
    from pptx.dml.color import RGBColor
    from pptx.oxml.xmlchemy import OxmlElement
    props = cell._tc.get_or_add_tcPr()
    for side, tag in SIDES.items():
        line = OxmlElement('a:' + tag)
        spec = style['borders'].get(side)
        if spec is None:
            line.append(OxmlElement('a:noFill'))
        else:
            line.set('w', str(round(spec['width_px'] * emu_per_px)))
            fill = OxmlElement('a:solidFill')
            rgb = OxmlElement('a:srgbClr')
            rgb.set('val', spec['color'].lstrip('#').upper())
            fill.append(rgb)
            line.append(fill)
        props.append(line)
    if style['fill'] is None:
        cell.fill.background()
    else:
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor.from_string(style['fill'].lstrip('#').upper())


def table_draw(item):
    options = item['construction']['options']
    owners = observed_cells(options, item['bbox'])

    def draw(slide, bbox, identity, source_scale):
        from pptx.dml.color import RGBColor
        from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
        from pptx.oxml.xmlchemy import OxmlElement
        from pptx.util import Inches, Pt
        widths, heights = options['column_widths_px'], options['row_heights_px']
        x, y, w, h = (Inches(v) for v in bbox)
        shape = slide.shapes.add_table(len(heights), len(widths), x, y, w, h)
        table = shape.table
        table.first_row = table.horz_banding = False
        for col, width in zip(table.columns, _track_lengths(widths, w)):
            col.width = width
        for row, height in zip(table.rows, _track_lengths(heights, h)):
            row.height = height
        for r, c, rs, cs, text, style in owners:
            target = table.cell(r, c)
            if rs > 1 or cs > 1:
                target.merge(table.cell(r+rs-1, c+cs-1))
            for rr in range(r, r+rs):
                for cc in range(c, c+cs):
                    _paint(table.cell(rr, cc), style, source_scale * 914400)
            target.margin_top = target.margin_bottom = target.margin_left = target.margin_right = 0
            target.vertical_anchor = MSO_ANCHOR.MIDDLE
            target.text = text
            for paragraph in target.text_frame.paragraphs:
                paragraph.alignment = {'left': PP_ALIGN.LEFT, 'right': PP_ALIGN.RIGHT, 'center': PP_ALIGN.CENTER}[style['align']]
                paragraph.space_before = paragraph.space_after = Pt(0)
                # Set the default as well, so an empty cell is editable with the source style.
                for font in [paragraph.font, *(run.font for run in paragraph.runs)]:
                    font.name = style['font']
                    font.size = Pt(style['font_size_px'] * source_scale * 72)
                    font.bold = style['bold']
                    font.color.rgb = RGBColor.from_string(style['color'].lstrip('#').upper())
                    ea = OxmlElement('a:ea')
                    ea.set('typeface', style['font'])
                    font._rPr.insert_element_before(ea, 'a:cs', 'a:sym', 'a:hlinkClick', 'a:extLst')
        return shape
    return draw


def audit_tables(path, items, canvas_width=None):
    """Read the actual saved table object, including empty and covered coordinates."""
    from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL
    from pptx import Presentation
    from pptx.util import Pt
    deck = Presentation(path)
    findings = []
    for item in items:
        problems = []
        page = item.get('output_slide', 1)
        name = item.get('output_name', item['id'])
        shapes = [s for s in deck.slides[page-1].shapes if s.name == name and
                  ('output_id' not in item or str(s.shape_id) == str(item['output_id']))] if 1 <= page <= len(deck.slides) else []
        opts, bbox = item['construction']['options'], item['bbox']
        expected = observed_cells(opts, bbox)
        if len(shapes) != 1 or not shapes[0].has_table:
            problems.append('expected one bound native table on the specified slide')
        else:
            shape = shapes[0]
            table = shape.table
            widths, heights = opts['column_widths_px'], opts['row_heights_px']
            if len(table.rows) != len(heights) or len(table.columns) != len(widths):
                problems.append('grid dimensions differ')
            else:
                if canvas_width:
                    scale = deck.slide_width / canvas_width
                    if any(abs(v-p*scale) > Pt(.1) for v, p in zip((shape.left,shape.top,shape.width,shape.height), bbox)):
                        problems.append('table frame differs from the source')
                for tracks, sizes, extent, axis in ((table.rows, heights, shape.height, 'height'),
                                                     (table.columns, widths, shape.width, 'width')):
                    if any(abs(getattr(track, axis) - length) > Pt(.1)
                           for track, length in zip(tracks, _track_lengths(sizes, extent))):
                        problems.append('track ' + axis + ' differs')
                anchors = {(r,c):(rs,cs,text,style) for r,c,rs,cs,text,style in expected}
                owners = {(rr,cc):(r,c) for r,c,rs,cs,_,_ in expected
                          for rr in range(r,r+rs) for cc in range(c,c+cs)}
                for r, row in enumerate(table.rows):
                    if len(row.cells) != len(widths):
                        problems.append(f'R{r+1}: stored cell count differs')
                        continue
                    for c, cell in enumerate(row.cells):
                        where = f'R{r+1}C{c+1}'
                        if (r,c) not in anchors:
                            ar, ac = owners[r,c]
                            if ((cell._tc.hMerge, cell._tc.vMerge) != (c != ac, r != ar)
                                    or cell.text != ''):
                                problems.append(where + ': expected empty merge continuation')
                            continue
                        rs, cs, text, style = anchors[r,c]
                        if cell.is_spanned or (cell.span_height, cell.span_width) != (rs, cs):
                            problems.append(where + ': merge differs')
                        if cell.text != text:
                            problems.append(where + ': text differs')
                        fill = style['fill']
                        if fill is None:
                            fill_matches = cell.fill.type == MSO_FILL.BACKGROUND
                        else:
                            fill_matches = (cell.fill.type == MSO_FILL.SOLID
                                            and cell.fill.fore_color.type == MSO_COLOR_TYPE.RGB
                                            and str(cell.fill.fore_color.rgb) == fill.lstrip('#').upper())
                        if not fill_matches:
                            problems.append(where + ': cell fill differs')
        findings.append({'id': item['id'], 'slide': page, 'errors': problems})
    return findings
