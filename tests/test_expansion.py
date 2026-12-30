"""Validate DS landscape and GBA editions and their regenerated appearance."""
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import fitz
import numpy as np
from PIL import Image

from expansion import configurations, build_expansion, ZERO, DIRECTIONS, TOUCH
from generate import DEVICES, ROOT, representation
from test_skins import bounds, screen_overlap, BASE_INPUTS

SYSTEM = "all"


class ExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.generated = Path(cls.tmp.name)
        for device in DEVICES:
            build_expansion(device, cls.generated, SYSTEM)

    def validate(self, path, device, system, maximum, mode, expected):
        with ZipFile(path) as skin:
            self.assertIsNone(skin.testzip())
            data = json.loads(skin.read("info.json"))
            self.assertEqual(data, expected)
            self.assertEqual(data, json.loads((ROOT/"layouts"/(path.stem+".json")).read_text()))
            family, trait = ("iphone","inner") if device.duo else ("ipad","standard")
            self.assertEqual(set(data["representations"]), {family})
            self.assertEqual(set(data["representations"][family]), {trait})
            orientations = {"portrait","landscape"}
            self.assertEqual(set(data["representations"][family][trait]), orientations)
            self.assertEqual(set(skin.namelist()), {"info.json"} | {o+".pdf" for o in orientations})
            self.assertEqual(data["gameTypeIdentifier"], "com.rileytestut.delta.game."+system)
            self.assertFalse(data["debug"])
            images = {}
            for o in orientations:
                with self.subTest(orientation=o):
                    w,h=(device.width,device.height) if o=="portrait" else (device.height,device.width)
                    scale=device.scale
                    rep=representation(data,o)
                    self.assertEqual(rep["mappingSize"], dict(width=w/scale,height=h/scale))
                    self.assertEqual(rep["extendedEdges"], ZERO)
                    self.assertFalse(rep["translucent"])
                    self.assertEqual(rep["assets"], {"resizable":o+".pdf"})
                    nw,nh=(256,192) if system=="ds" else (240,160)
                    self.assertEqual(len(rep["screens"]),2 if system=="ds" else 1)
                    screens=[]
                    for i,s in enumerate(rep["screens"]):
                        self.assertEqual(s["inputFrame"], dict(x=0,y=i*nh,width=nw,height=nh))
                        x,y,sw,sh=box=bounds(s["outputFrame"],scale)
                        self.assertEqual(sw*nh,sh*nw)
                        self.assertTrue(x>=0 and y>=0 and x+sw<=w and y+sh<=h)
                        for previous in screens:
                            self.assertFalse(screen_overlap(box,previous))
                        screens.append(box)
                    touches=[i for i in rep["items"] if i["inputs"]==TOUCH]
                    if system=="ds":
                        self.assertEqual(len(touches),1)
                        self.assertEqual(touches[0]["frame"],rep["screens"][1]["outputFrame"])
                        self.assertEqual(touches[0]["extendedEdges"],ZERO)
                        if o=="landscape":
                            if mode=="balanced":
                                self.assertEqual(screens[0][2:],screens[1][2:])
                            elif mode=="main":
                                self.assertGreater(screens[0][2],screens[1][2])
                            else:
                                self.assertGreater(screens[1][2],screens[0][2])
                        else:
                            legacy_stem=device.maximum if maximum else device.touch
                            legacy=representation(json.loads((ROOT/"layouts"/(legacy_stem+".json")).read_text()))
                            if device.duo and not maximum:
                                # The approved fold trials preserve the physical
                                # control deck and put the crease in the gap.
                                top_width=560 if mode=="main" else 432
                                top_height=top_width*3//4
                                self.assertEqual(rep["screens"][0]["outputFrame"],dict(x=(626-top_width)/2,y=432-top_height,width=top_width,height=top_height))
                                self.assertEqual(rep["screens"][1]["outputFrame"],dict(x=97,y=458,width=432,height=324))
                                self.assertEqual([i for i in rep["items"] if i["inputs"]!=TOUCH],
                                                 [i for i in legacy["items"] if i["inputs"]!=TOUCH])
                            else:
                                self.assertEqual(rep,legacy)
                    else:
                        self.assertFalse(touches)
                    buttons=[i for i in rep["items"] if isinstance(i["inputs"],list)]
                    directions=[i for i in rep["items"] if i["inputs"]==DIRECTIONS]
                    required=BASE_INPUTS | ({"reverseScreens"} if system=="ds" and o=="landscape" else set())
                    if not maximum:
                        required |= {"a","b","l","r"} | ({"x","y"} if system=="ds" else set())
                    self.assertEqual({i["inputs"][0] for i in buttons},required)
                    self.assertEqual(len(buttons),len(required))
                    self.assertEqual(len(directions),0 if maximum else 1)
                    self.assertEqual(len(rep["items"]),len(buttons)+len(directions)+len(touches))
                    hitboxes=[]
                    for item in buttons+directions:
                        x,y,bw,bh=bounds(item["frame"],scale)
                        l,t,r,b=(round(item["extendedEdges"][k]*scale) for k in ("left","top","right","bottom"))
                        self.assertTrue(x-l>=0 and y-t>=0 and x+bw+r<=w and y+bh+b<=h)
                        box=(x-l,y-t,bw+l+r,bh+t+b)
                        for other in screens+hitboxes:
                            self.assertFalse(screen_overlap(box,other),f"Overlapping hitbox: {item['inputs']}")
                        hitboxes.append(box)
                    with fitz.open(stream=skin.read(o+".pdf"),filetype="pdf") as pdf:
                        self.assertEqual(len(pdf),1)
                        self.assertEqual(tuple(pdf[0].rect),(0,0,w/scale,h/scale))
                        bitmap=pdf[0].get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=True)
                        art=np.frombuffer(bitmap.samples,dtype=np.uint8).reshape(h,w,4)
                    transparency=np.zeros((h,w), dtype=bool)
                    for x,y,sw,sh in screens:
                        transparency[y:y+sh,x:x+sw]=True
                    self.assertTrue(np.all(art[:,:,3][transparency]==0))
                    self.assertTrue(np.all(art[:,:,3][~transparency]==255))
                    images[o]=art
            return images,data["identifier"]

    def test_expansion(self):
        identifiers=set()
        for device in DEVICES:
            for system,maximum,mode,stem,data in configurations(device,SYSTEM):
                with self.subTest(skin=stem):
                    name=stem+".deltaskin"
                    released, identifier=self.validate(ROOT/"skins"/name,device,system,maximum,mode,data)
                    rebuilt, _=self.validate(self.generated/"skins"/name,device,system,maximum,mode,data)
                    self.assertNotIn(identifier,identifiers)
                    identifiers.add(identifier)
                    for o in released:
                        self.assertLess(np.mean(np.abs(released[o].astype(np.int16)-rebuilt[o].astype(np.int16))),0.1)

    def test_expansion_previews(self):
        for path in sorted((self.generated/"previews").glob("*.png")):
            with self.subTest(preview=path.name):
                with Image.open(ROOT/"previews"/path.name) as a, Image.open(path) as b:
                    self.assertEqual(a.size,b.size)
                    self.assertLess(np.mean(np.abs(np.asarray(a).astype(np.int16)-np.asarray(b).astype(np.int16))),0.1)
