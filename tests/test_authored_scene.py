"""A small regression in CI; the same fixture and oracle drive the optional full campaign."""
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from exercise_scene_mutations import CONTROLS, EXPECT, exercise, localized, pipeline, source_scene


class AuthoredSceneTests(unittest.TestCase):
    def test_faults_are_localized_and_equivalent_representations_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            rows = exercise(Path(directory)/'scene', 7)
        self.assertEqual(len(rows), len(EXPECT)+len(CONTROLS))
        self.assertEqual(len({r['slide_sha256'] for r in rows}),len(rows))
        for row in rows:
            with self.subTest(case=row['case']):
                self.assertTrue(row['matched'],row)

    def test_actual_foreground_and_connector_strokes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root/'manifest.json'
            pipeline.write_json(manifest, source_scene(root, 1))
            pipeline.prepare(manifest, root/'prepared')
            pipeline.build(root/'prepared', root/'built')
            run = pipeline.load('run-quality-checks').run_checks
            for case, expect in [('opaque', ('label','text.fully_covered')), ('clear', None), ('disjoint', None),
                                 ('stroke', ('link','connector.stroke')), ('width', ('link','connector.stroke_width'))]:
                with self.subTest(case=case):
                    deck = Presentation(root/'built/candidate.pptx')
                    shapes = deck.slides[0].shapes
                    by = {s.name:s for s in shapes}
                    if case in ('opaque','clear','disjoint'):
                        text = by['label']
                        overlay = shapes.add_shape(MSO_SHAPE.RECTANGLE, text.left, text.top, text.width, text.height)
                        if case == 'clear':
                            overlay.fill.background()
                        else:
                            overlay.fill.solid()
                            overlay.fill.fore_color.rgb = RGBColor(220,220,220)
                        if case == 'disjoint':
                            overlay.left = deck.slide_width - overlay.width
                    elif case == 'stroke':
                        by['link'].line.color.rgb = RGBColor(240,100,194)
                    else:
                        by['link'].line.width = 112000
                    out = root/(case+'.pptx')
                    deck.save(out)
                    report = run(out,root/'built/resolved-manifest.json')
                    self.assertEqual(report['automation_passed'], expect is None)
                    if expect:
                        self.assertTrue(localized(report['checks'],expect))
