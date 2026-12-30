"""Check that X-Ray preserves Noir's mappings and exact screen masks."""
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import fitz
import numpy as np
from PIL import Image

from generate import ROOT, representation
from test_skins import bounds
from xray import original_layouts, colorway_config, device_for, build_xray


class XRayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.generated=Path(cls.tmp.name)
        build_xray(cls.generated)

    def verify_archive(self,path,original,expected):
        device=device_for(expected)
        with ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            data=json.loads(archive.read("info.json"))
            self.assertEqual(data,expected)
            self.assertEqual(data["representations"],original["representations"])
            self.assertEqual(data["gameTypeIdentifier"],original["gameTypeIdentifier"])
            self.assertNotEqual(data["identifier"],original["identifier"])
            config=json.loads((ROOT/"layouts"/(path.stem+".json")).read_text())
            self.assertEqual(data,config)
            reps=next(iter(next(iter(data["representations"].values())).values()))
            self.assertEqual(set(archive.namelist()),{"info.json"}|{o+".pdf" for o in reps})
            images={}
            for ori,rep in reps.items():
                width,height=(device.height,device.width) if ori=="landscape" else (device.width,device.height)
                with fitz.open(stream=archive.read(ori+".pdf"),filetype="pdf") as pdf:
                    self.assertEqual(len(pdf),1)
                    self.assertEqual(tuple(pdf[0].rect),(0,0,width/device.scale,height/device.scale))
                    bitmap=pdf[0].get_pixmap(matrix=fitz.Matrix(device.scale,device.scale),alpha=True)
                    art=np.frombuffer(bitmap.samples,dtype=np.uint8).reshape(height,width,4)
                transparency=np.zeros((height,width),dtype=bool)
                for s in rep["screens"]:
                    x,y,w,h=bounds(s["outputFrame"],device.scale)
                    transparency[y:y+h,x:x+w]=True
                self.assertTrue(np.all(art[:,:,3][transparency]==0))
                self.assertTrue(np.all(art[:,:,3][~transparency]==255))
                images[ori]=art
            return images

    def test_xray_archives(self):
        seen=set()
        for stem,original in original_layouts():
            variant,expected=colorway_config(stem,original)
            self.assertNotIn(expected["identifier"],seen)
            seen.add(expected["identifier"])
            with self.subTest(skin=variant):
                name=variant+".deltaskin"
                released=self.verify_archive(ROOT/"skins"/name,original,expected)
                built=self.verify_archive(self.generated/"skins"/name,original,expected)
                for o in released:
                    self.assertLess(np.mean(np.abs(released[o].astype(np.int16)-built[o].astype(np.int16))),0.1)

    def test_xray_previews(self):
        for path in (self.generated/"previews").glob("*.png"):
            with self.subTest(preview=path.name):
                with Image.open(ROOT/"previews"/path.name) as a,Image.open(path) as b:
                    self.assertEqual(a.size,b.size)
                    self.assertLess(np.mean(np.abs(np.asarray(a).astype(np.int16)-np.asarray(b).astype(np.int16))),0.1)
