"""Isolated appearance, source evidence identity and a one-paint signed mask."""
import hashlib
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from isolated_units import audit, measure, reference_checks, validate
from source_partition import build_source_partition


class IsolatedUnitTests(unittest.TestCase):
    def setUp(self):
        self.source=Image.new('RGBA',(48,48))
        self.rect=[.36,.36,.64,.64]
        painter=ImageDraw.Draw(self.source)
        painter.ellipse((2,2,45,45),fill='#654098')
        painter.ellipse((11,11,36,36),fill=(0,0,0,0))
        self.probes=[dict(name='opening',kind='clear',rect=self.rect)]

    def test_internal_cuts_across_all_grid_gaps(self):
        img=Image.new('RGBA',(400,400),'white')
        checks=reference_checks(img)
        self.assertEqual(checks[-1]['kind'],'support')
        for center in range(50,400,50):
            for horizontal in (True,False):
                damaged=img.copy()
                bounds=(0,center-3,400,center+3) if horizontal else (center-3,0,center+3,400)
                damaged.paste((0,0,0,0),bounds)
                rows=measure(damaged,checks)
                self.assertTrue(all(row['status']=='PASS' for row in rows[:-1]))
                self.assertEqual(rows[-1]['differences'],['missing'])
                self.assertEqual(rows[-1]['missing']['area'],2400)

    def test_support_preserves_true_voids_and_flags_unregistered_exports(self):
        probe=reference_checks(self.source)[-1]
        self.assertEqual(measure(self.source,[probe])[0]['status'],'PASS')
        shifted=self.source.resize((49,48))
        self.assertEqual(measure(shifted,[probe])[0]['status'],'NOT_VERIFIED')
        filled=self.source.copy()
        filled.paste((50,0,0,255),(18,18,30,30))
        self.assertEqual(measure(filled,[probe])[0]['differences'],['extra'])
        with self.assertRaises(ValueError):
            validate([dict(probe,mask=probe['mask'][:-5])])

    def test_signed_support_and_chroma_are_independent(self):
        self.assertEqual(measure(self.source,self.probes)[0]['status'],'PASS')
        filled=self.source.copy()
        ImageDraw.Draw(filled).rectangle((15,15,32,32),fill='#654098')
        self.assertEqual(measure(filled,self.probes)[0]['status'],'FAIL')
        checks=reference_checks(self.source)
        pixels=np.array(self.source)
        pixels[pixels[:,:,3]>0,1]=240
        recolored=measure(Image.fromarray(pixels),checks)
        self.assertTrue(any('rgb' in r.get('differences',[]) for r in recolored))
        pixels=np.array(self.source)
        pixels[pixels[:,:,3]==0,:3]=[120,23,42]
        self.assertTrue(all(r['status']=='PASS' for r in measure(Image.fromarray(pixels),checks)))
        self.assertEqual(measure(self.source,[dict(name='subpixel',kind='ink',rect=[0,0,.004,.004])])[0]['status'],'NOT_VERIFIED')
        with self.assertRaises(ValueError):validate([dict(name='x',kind='ink',rect=[.5,.1,.2,.2])])

    def test_missing_swapped_and_stale_files_are_unverified(self):
        item=dict(id='shell',output_id='10',isolated_checks=self.probes)
        self.assertTrue(audit([item],None)['unverified'])
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);png=root/'unit-1-10.png';self.source.save(png)
            ref=dict(path=png.name,sha256=hashlib.sha256(png.read_bytes()).hexdigest())
            shape=dict(shape_id=10,name='shell',isolated_export=ref)
            verified=dict(status='BOUND',evidence_path=str(root/'office.json'),slides=[dict(index=1,shapes=[shape])])
            self.assertEqual(audit([item],verified)['unverified'],[])
            shape['name']='other'
            self.assertTrue(audit([item],verified)['unverified'])
            shape['name']='shell';ref['path']='../unit-1-10.png'
            self.assertTrue(audit([item],verified)['unverified'])
            ref['path']=png.name;ref['sha256']='0'*64
            self.assertTrue(audit([item],verified)['unverified'])

    @unittest.skipUnless(shutil.which('node'),'Node required for native tracing')
    def test_one_fill_preserves_multiple_boundaries(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'reference.png';mask=root/'support.png'
            self.source.convert('RGB').save(source);self.source.getchannel('A').save(mask)
            sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
            plan=dict(source_sha256=sha(source),support_sha256=sha(mask),source_bbox=[0,0,48,48],
                      support_observation='Annulus with visible interior opening.',
                      markers=[dict(id='ring',observation='Continuous ring.',seeds=[[24,5]])],
                      colors_per_part=4,max_native_paths=1,max_native_commands=600,
                      surface_paints={'ring':dict(fill='654098',observation='One color on the source support.')})
            comps,labels,report=build_source_partition(source,mask,plan)
            part=comps[0]['parts'][0]
            self.assertEqual(report['native_paths'],1)
            self.assertGreaterEqual(part['d'].upper().count('M'),2)
            self.assertEqual(labels[24,24],0)
            self.assertEqual(labels[5,24],1)
            with self.assertRaisesRegex(ValueError,'observed parts'):
                build_source_partition(source,mask,dict(plan,surface_paints={'typo':{}}))
