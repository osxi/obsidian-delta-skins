"""Validate released and regenerated skin geometry and artwork."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import fitz
import numpy as np
from PIL import Image

from generate import DEVICES, ROOT, build, representation

ZERO_EDGES = dict(top=0, bottom=0, left=0, right=0)
BASE_INPUTS = {"menu", "start", "select", "toggleFastForward"}
TOUCH_INPUTS = BASE_INPUTS | {"a", "b", "x", "y", "l", "r"}
DIRECTIONS = dict(up="up", down="down", left="left", right="right")
TOUCH = dict(x="touchScreenX", y="touchScreenY")


def bounds(frame, scale):
    return tuple(round(frame[k] * scale) for k in ("x", "y", "width", "height"))


def screen_overlap(a, b):
    x, y, w, h = a
    x2, y2, w2, h2 = b
    return x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h


def read_art(zip_file, device):
    with fitz.open(stream=zip_file.read("portrait.pdf"), filetype="pdf") as pdf:
        page = pdf[0]
        assert len(pdf) == 1
        assert tuple(page.rect) == (0, 0, device.width/device.scale, device.height/device.scale)
        bitmap = page.get_pixmap(matrix=fitz.Matrix(device.scale, device.scale), alpha=True)
        return np.frombuffer(bitmap.samples, dtype=np.uint8).reshape(device.height, device.width, 4)


class SkinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.generated = Path(cls.tmp.name)
        for device in DEVICES:
            build(device, cls.generated)

    def validate_skin(self, path, device, maximum):
        with ZipFile(path) as skin:
            self.assertIsNone(skin.testzip())
            self.assertEqual(set(skin.namelist()), {"info.json","portrait.pdf"})
            data = json.loads(skin.read("info.json"))
            self.assertEqual(data, json.loads((ROOT/"layouts"/(path.stem+".json")).read_text()))
            self.assertEqual(data["gameTypeIdentifier"], "com.rileytestut.delta.game.ds")
            self.assertFalse(data["debug"])
            self.assertEqual(set(data["representations"]), {"iphone" if device.duo else "ipad"})
            family = next(iter(data["representations"].values()))
            self.assertEqual(set(family), {"inner" if device.duo else "standard"})
            self.assertEqual(set(next(iter(family.values()))), {"portrait"})
            rep = representation(data)
            self.assertEqual(rep["mappingSize"], dict(width=device.width/device.scale,height=device.height/device.scale))
            self.assertEqual(rep["assets"], {"resizable":"portrait.pdf"})
            self.assertFalse(rep["translucent"])
            self.assertEqual(rep["extendedEdges"], ZERO_EDGES)
            self.assertEqual(len(rep["screens"]),2)
            boxes = []
            for i, screen in enumerate(rep["screens"]):
                self.assertEqual(screen["inputFrame"],dict(x=0,y=i*192,width=256,height=192))
                x,y,w,h = box = bounds(screen["outputFrame"],device.scale)
                self.assertEqual(w*3,h*4)
                self.assertGreaterEqual(x,0)
                self.assertGreaterEqual(y,0)
                self.assertLessEqual(x+w,device.width)
                self.assertLessEqual(y+h,device.height)
                boxes.append(box)
            self.assertEqual(boxes[0][2:],boxes[1][2:])
            self.assertEqual(boxes[0][0],boxes[1][0])
            self.assertLessEqual(boxes[0][1]+boxes[0][3],boxes[1][1])
            touch = [item for item in rep["items"] if item["inputs"] == TOUCH]
            self.assertEqual(len(touch),1)
            self.assertEqual(touch[0]["frame"],rep["screens"][1]["outputFrame"])
            self.assertEqual(touch[0]["extendedEdges"],ZERO_EDGES)
            buttons = [i for i in rep["items"] if isinstance(i["inputs"],list)]
            self.assertEqual({i["inputs"][0] for i in buttons},BASE_INPUTS if maximum else TOUCH_INPUTS)
            self.assertEqual(len(buttons),len(BASE_INPUTS if maximum else TOUCH_INPUTS))
            dpad = [i for i in rep["items"] if i["inputs"]==DIRECTIONS]
            self.assertEqual(len(dpad),0 if maximum else 1)
            for b in buttons+dpad:
                x,y,w,h=bounds(b["frame"],device.scale)
                pad=b["extendedEdges"]
                l,t,r,bottom=(round(pad[k]*device.scale) for k in ("left","top","right","bottom"))
                self.assertGreaterEqual(x-l,0)
                self.assertGreaterEqual(y-t,0)
                self.assertLessEqual(x+w+r,device.width)
                self.assertLessEqual(y+h+bottom,device.height)
                hitbox=(x-l,y-t,w+l+r,h+t+bottom)
                for screen in boxes:
                    self.assertFalse(screen_overlap(hitbox,screen))
            art = read_art(skin,device)
            transparency=np.zeros((device.height,device.width),dtype=bool)
            for x,y,w,h in boxes:
                transparency[y:y+h,x:x+w]=True
            self.assertTrue(np.all(art[:,:,3][transparency]==0))
            self.assertTrue(np.all(art[:,:,3][~transparency]==255))
            return art, data["identifier"]

    def test_all_skins(self):
        identifiers=set()
        for device in DEVICES:
            for maximum,stem in enumerate((device.touch,device.maximum)):
                with self.subTest(skin=stem):
                    released, identifier = self.validate_skin(ROOT/"skins"/(stem+".deltaskin"),device,maximum)
                    regenerated, _ = self.validate_skin(self.generated/"skins"/(stem+".deltaskin"),device,maximum)
                    self.assertNotIn(identifier,identifiers)
                    identifiers.add(identifier)
                    # Allow minute platform-specific font rasterization differences.
                    # Alpha masks above are exact; broad visual changes fail.
                    self.assertLess(np.mean(np.abs(released.astype(np.int16)-regenerated.astype(np.int16))),0.1)

    def test_previews(self):
        for path in sorted((self.generated/"previews").glob("*.png")):
            path = ROOT/"previews"/path.name
            with self.subTest(preview=path.name):
                with Image.open(path) as a, Image.open(self.generated/"previews"/path.name) as b:
                    self.assertEqual(a.size,b.size)
                    self.assertLess(np.mean(np.abs(np.asarray(a).astype(np.int16)-np.asarray(b).astype(np.int16))),0.1)

    def test_release_hashes(self):
        import hashlib
        for line in (ROOT/"SHA256SUMS").read_text().splitlines():
            digest, relative_path=line.split(maxsplit=1)
            self.assertEqual(hashlib.sha256((ROOT/relative_path).read_bytes()).hexdigest(),digest)


if __name__ == "__main__":
    unittest.main()
