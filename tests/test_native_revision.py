"""Regression tests for editing-unit drift, axis correction and safe failure."""
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.util import Pt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import reconstruction_pipeline as pipeline
from native_revision import check_stack, review, signature
from scene_readback import audit, NS

ordered = pipeline.load('audit-pptx-editability').slide_parts_in_order
checks = pipeline.load('run-quality-checks').run_checks


def example(path, vertical=False):
    deck = Presentation()
    deck.slide_width = deck.slide_height = Pt(500)
    shapes = deck.slides.add_slide(deck.slide_layouts[6]).shapes
    line = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(250), Pt(10), Pt(250), Pt(490)) if vertical else (
        shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(10), Pt(250), Pt(490), Pt(250)))
    line.name = 'ruler'
    stations = []
    for n, pos in enumerate((80, 200, 410)):
        x, y = (250, pos) if vertical else (pos, 250)
        mark = shapes.add_shape(MSO_SHAPE.OVAL, Pt(x-5), Pt(y-5), Pt(10), Pt(10))
        mark.name = f'm{n}'
        lx,ly = (x+40,y) if vertical else (x,y+40)
        label = shapes.add_textbox(Pt(lx-30),Pt(ly-10),Pt(60),Pt(20))
        label.name = f't{n}'
        label.text = f'T{n}'
        stations.append(dict(at=pos/500,mark=mark.name,followers=[dict(name=label.name,offset_pt=40)]))
    group = shapes.add_group_shape()
    group.name = 'cluster'
    circle = group.shapes.add_shape(MSO_SHAPE.DONUT,Pt(10),Pt(12),Pt(42),Pt(42))
    circle.fill.solid()
    circle.fill.fore_color.rgb = RGBColor(70,80,90)
    circle.name = 'rim'
    deck.save(path)
    return dict(slide=1, axes=[dict(name='ruler',direction='y' if vertical else 'x',
                                   position=.5,stations=stations)])


class NativeRevisionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.good = self.root/'reference.pptx'
        self.bad = self.root/'wrong.pptx'
        self.out = self.root/'new.pptx'
        self.plan = self.root/'plan.json'
        self.spec = example(self.good)

    def test_stack_only_blocks_overlapping_inversions(self):
        items = [dict(id='back', bbox=[1,1,10,10]), dict(id='front', bbox=[8,8,10,10]),
                 dict(id='other', bbox=[40,40,20,20])]
        scene = dict(order=['back','front','other'], groups=[])
        self.assertEqual(check_stack(items,scene,{},dict(other=0,back=1,front=2)),[])
        self.assertEqual(check_stack(items,scene,{},dict(other=0,front=1,back=2)),
                         [dict(id='back',code='paint.stack',expected_front='front')])

    def test_plan_rejects_unused_reference_and_malformed_children(self):
        pipeline.write_json(self.plan,self.spec)
        with self.assertRaises(ValueError):
            review(self.good,self.plan,ordered,self.good)
        self.spec['axes'][0]['stations'][0]['followers'] = None
        config = self.root/'malformed.json'
        pipeline.write_json(config,self.spec)
        with self.assertRaises(ValueError):
            review(self.good,config,ordered)

    def test_axes_horizontal_vertical_and_label_edits(self):
        for vertical in (False, True):
            with self.subTest(vertical=vertical):
                plan = example(self.good,vertical)
                config = self.root/f'{vertical}.json'
                pipeline.write_json(config,plan)
                self.assertEqual(review(self.good,config,ordered)['issues'],[])
                deck = Presentation(self.good)
                shapes = deck.slides[0].shapes
                shapes[0].left += Pt(14) if vertical else 0
                shapes[0].top += 0 if vertical else Pt(14)
                shapes[1].top += Pt(17)
                shapes[2].left -= Pt(9)
                shapes[2].text = 'edited'
                deck.save(self.bad)
                bad = checks(self.bad,native_plan=config)
                entry = next(c for c in bad['checks'] if c['check']=='native_plan')
                self.assertEqual(entry['status'],'FAIL')
                self.assertEqual({r['id'] for r in entry['detail']['issues']},{'ruler','m0','t0'})
                output = self.root/f'{vertical}.pptx'
                review(self.bad,config,ordered,output=output,input_sha256=bad['artifact_sha256'])
                self.assertEqual(review(output,config,ordered)['issues'],[])
                self.assertEqual(Presentation(output).slides[0].shapes[2].text,'edited')
                with ZipFile(self.bad) as src, ZipFile(output) as dst:
                    self.assertEqual([p for p in src.namelist() if src.read(p)!=dst.read(p)],
                                     ['ppt/slides/slide1.xml'])

    def test_out_of_bounds_label_requires_explicit_span_no_implicit_crop(self):
        deck = Presentation(self.good)
        text = deck.slides[0].shapes[2]
        text.width, text.left = Pt(220), Pt(-30)
        deck.save(self.bad)
        pipeline.write_json(self.plan,self.spec)
        with self.assertRaisesRegex(ValueError,'outside slide'):
            review(self.bad,self.plan,ordered)
        follower = self.spec['axes'][0]['stations'][0]['followers'][0]
        follower['span_pt'] = 140
        config = self.root/'resize.json'
        pipeline.write_json(config,self.spec)
        review(self.bad,config,ordered,output=self.out,input_sha256=pipeline.sha(self.bad))
        saved = Presentation(self.out).slides[0].shapes[2]
        self.assertEqual((saved.left, saved.width, saved.text), (Pt(10),Pt(140),'T0'))
        follower['name'] = 'cluster'
        config = self.root/'invalid.json'
        pipeline.write_json(config,self.spec)
        with self.assertRaisesRegex(ValueError,'text box'):
            review(self.bad,config,ordered)

    def test_changed_group_and_child_are_located_and_restored(self):
        deck = Presentation(self.good)
        unit = deck.slides[0].shapes[-1]
        old = signature(unit._element)
        manifest = dict(source=dict(width=500,height=500),construction=dict(slide_width_inches=500/72),
            source_inventory=[dict(id='cluster',output_id=str(unit.shape_id),native_signature=old,
                                   construction=dict(kind='native_component'))])
        unit.left += Pt(7)
        child = unit.shapes[0]
        child.left += Pt(10)
        child.fill.fore_color.rgb = RGBColor(200,90,0)
        child._element.find('p:spPr/a:prstGeom',NS).set('prst','ellipse')
        child._element.find('*/p:cNvPr',NS).set('hidden','1')
        deck.save(self.bad)
        found = audit(self.bad,manifest,ordered)
        self.assertEqual({i['code'] for i in found['issues']},
                         {'native.frame','native.visibility','native.geometry','native.paint'})
        pipeline.write_json(self.plan,dict(slide=1,restore=dict(sha256=pipeline.sha(self.good),names=['cluster'])))
        review(self.bad,self.plan,ordered,self.good,self.out,pipeline.sha(self.bad))
        self.assertEqual(audit(self.out,manifest,ordered)['issues'],[])
        self.assertEqual(signature(Presentation(self.out).slides[0].shapes[-1]._element),old)

    def test_no_write_on_ambiguous_unsupported_or_stale_inputs(self):
        pipeline.write_json(self.plan,self.spec)
        for case in ('repeat','reverse','duplicate','rotated','stale','outside'):
            with self.subTest(case=case):
                deck = Presentation(self.good)
                shapes = deck.slides[0].shapes
                shapes[1].left += Pt(3)
                plan = pipeline.read_json(self.plan)
                stations = plan['axes'][0]['stations']
                if case=='repeat':
                    stations[1]['mark']='m0'
                if case=='reverse':
                    stations.reverse()
                if case=='duplicate':
                    shapes[-1].name='m0'
                if case=='rotated':
                    shapes[1].rotation=9
                if case=='outside':
                    stations[0]['followers'][0]['offset_pt']=400
                config = self.root/(case+'.json')
                pipeline.write_json(config,plan)
                deck.save(self.bad)
                with self.assertRaises(ValueError):
                    review(self.bad,config,ordered,output=self.out,
                           input_sha256='0'*64 if case=='stale' else pipeline.sha(self.bad))
                self.assertFalse(self.out.exists())

    def test_changed_structure_or_reference_is_not_transplanted(self):
        deck = Presentation(self.good)
        group = deck.slides[0].shapes[-1]
        group.shapes[0].name='different'
        deck.save(self.bad)
        pipeline.write_json(self.plan,dict(slide=1,restore=dict(sha256=pipeline.sha(self.good),names=['cluster'])))
        for ref in [self.bad,self.good]:
            with self.assertRaises(ValueError):
                review(self.bad,self.plan,ordered,ref,self.out,pipeline.sha(self.bad))
        self.assertFalse(self.out.exists())
