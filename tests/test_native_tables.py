"""Reopen a canonical build and mutate its native grid independently of the writer."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import reconstruction_pipeline as pipeline
from native_tables import observed_cells
from office_evidence import table_layout


class NativeTable(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        src = self.root/'ref.png'
        Image.new('RGB', (640, 360), 'white').save(src)
        self.opts = dict(column_widths_px=[120, 190, 100], row_heights_px=[42, 40, 55, 50],
                         style=dict(font_size_px=16, align='center'), cells=[
                             [dict(text='复测\nSignal', row_span=2, col_span=2, style={'fill':'DEEBF2'}), None, 'Unit'],
                             [None, None, 'mV'], ['A', '0.18', '0.81'], ['A', '<0.01', '']])
        self.item = dict(id='grid', module='main', role='table', representation='native_primitive',
                         bbox=[40, 40, 410, 187], construction=dict(kind='table', observation='Observed reference grid',
                                                                 options=self.opts))
        self.manifest = dict(schema_version=1, mode='faithful', execution_profile='standard',
                             source=dict(path=src.name, width=640, height=360, sha256=pipeline.sha(src)),
                             canvas=dict(width=640, height=360), targets=[dict(format='pptx', path='sample.pptx')],
                             modules=[dict(id='main', type='table', bbox=[0,0,640,360], reading_order=1)],
                             connections=[], uncertainties=[], construction=dict(version=4, slide_width_inches=8),
                             source_inventory=[self.item])

    def build(self):
        m = self.root/'manifest.json'
        pipeline.write_json(m, self.manifest)
        pipeline.prepare(m, self.root/'prepared')
        receipt = pipeline.build(self.root/'prepared', self.root/'build')
        self.assertTrue(receipt['automation_passed'])
        path = self.root/'build'/'sample.pptx'
        self.resolved = pipeline.read_json(path.with_name('resolved-manifest.json'))
        return Presentation(path)

    def test_matrix_validation(self):
        for edit in (lambda o: o['cells'][1].pop(), lambda o: o['column_widths_px'].__setitem__(0, 0),
                     lambda o: o['cells'][0][0].update(row_span=True),
                     lambda o: o['cells'][0][0].update(col_span=4),
                     lambda o: o['cells'][0].__setitem__(1, 'discarded content'),
                     lambda o: o['cells'][3].__setitem__(2, None),
                     lambda o: o['row_heights_px'].__setitem__(0, 80),
                     lambda o: o['style'].update(borders={'top':{'color':'gray'}})):
            options = deepcopy(self.opts)
            edit(options)
            with self.assertRaises(ValueError):
                observed_cells(options, self.item['bbox'])
        # Two valid-sized anchors collide inside a later row.
        self.opts['cells'] = [['', {'text':'V','row_span':2}, ''], [{'text':'H','col_span':2},None,''],
                              ['','',''],['','','']]
        with self.assertRaisesRegex(ValueError,'overlapping'):
            observed_cells(self.opts,self.item['bbox'])

    def test_native_shape_and_merge_topology(self):
        deck = self.build()
        shapes = deck.slides[0].shapes
        self.assertEqual(len(shapes),1)
        table = shapes[0].table
        self.assertEqual((len(table.rows),len(table.columns)),(4,3))
        self.assertEqual(table.cell(0,0).text, '复测\nSignal')
        self.assertTrue(table.cell(1,1)._tc.hMerge and table.cell(1,1)._tc.vMerge)
        self.assertEqual(table.cell(3,2).text,'')
        self.assertGreater(table.columns[1].width,table.columns[0].width)

    def test_saved_artifact_damage_is_localized(self):
        deck = self.build()
        table = deck.slides[0].shapes[0].table
        table.cell(2,1).text, table.cell(2,2).text = '0.81', '0.18'
        table.cell(0,0).fill.fore_color.rgb = RGBColor.from_string('FF0000')
        table.cell(1,1)._tc.hMerge = False
        table.columns[1].width += 25000
        path = self.root/'damaged.pptx'
        deck.save(path)
        audit = pipeline.load('audit-pptx-editability').audit_pptx(
            path,.8,required_texts=['0.18','0.81'],source_inventory=self.resolved['source_inventory'],
            component_manifest=self.resolved)
        self.assertEqual(audit['totals']['missing_required_texts'],0)
        errors = audit['content_integrity']['tables'][0]['errors']
        for issue in ('R3C2: text differs','R3C3: text differs','R1C1: cell fill differs',
                      'R2C2: expected empty merge continuation','track width differs'):
            self.assertIn(issue,errors)
        self.assertGreater(audit['totals']['blocking_risks'],0)

    def test_table_binding_is_not_satisfied_by_other_object(self):
        deck = self.build()
        deck.slides[0].shapes[0].name = 'unrelated'
        path = self.root/'different.pptx'
        deck.save(path)
        result = pipeline.load('run-quality-checks').run_checks(path,self.root/'build'/'resolved-manifest.json')
        check = next(c for c in result['checks'] if c['check'] == 'editability')
        self.assertEqual(check['status'],'FAIL')
        self.assertEqual(check['detail']['totals']['table_mismatches'],1)

    def test_missing_trailing_blank_cell(self):
        deck = self.build()
        cell = deck.slides[0].shapes[0].table.cell(3,2)._tc
        cell.getparent().remove(cell)
        path = self.root/'truncated.pptx'
        deck.save(path)
        report = pipeline.load('audit-pptx-editability').audit_pptx(path,.8,source_inventory=self.resolved['source_inventory'])
        self.assertIn('R4: stored cell count differs',report['content_integrity']['tables'][0]['errors'])

    def test_office_tracks_reflow_and_missing_evidence(self):
        item = dict(self.item,output_id='2')
        record = dict(name='grid',shape_id=2,type=19,rotation=0,parent_groups=[],
                      row_heights_pt=[42,40,95,50],column_widths_pt=[120,190,100])
        evidence = dict(status='BOUND',dimensions_pt=[640,360],slides=[dict(index=1,shapes=[record])])
        def check():
            return table_layout(evidence,[item],self.manifest['canvas'])
        self.assertEqual(check()['issues'],[dict(table='grid',axis='row_heights_pt',index=3,expected_pt=55,actual_pt=95)])
        record['row_heights_pt'][2] = 55.02
        self.assertFalse(check()['issues'])
        del record['row_heights_pt']
        self.assertTrue(check()['unverified'])
        record.update(shape_id=3)
        self.assertFalse(check()['checked'])
