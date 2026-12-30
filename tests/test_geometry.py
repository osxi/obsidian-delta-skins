"""Audit the actual shipped manifests, not just generator configuration."""
import hashlib
import json
import math
import unittest
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

from generate import ROOT, DEVICES
from test_skins import BASE_INPUTS, DIRECTIONS, TOUCH, ZERO_EDGES


class GeometryTests(unittest.TestCase):
    def test_all_shipped_geometry(self):
        skins=sorted((ROOT/"skins").glob("*.deltaskin"))
        manifests=sorted((ROOT/"layouts").glob("*.json"))
        self.assertTrue(skins)
        self.assertEqual({p.stem for p in skins},{p.stem for p in manifests})
        checksums=dict((path,digest) for digest,path in
                       (line.split(maxsplit=1) for line in (ROOT/"SHA256SUMS").read_text().splitlines()))
        self.assertEqual(set(checksums),{p.relative_to(ROOT).as_posix() for p in skins})
        identifiers=set()
        for path in skins:
            with self.subTest(skin=path.name), ZipFile(path) as archive:
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),checksums[path.relative_to(ROOT).as_posix()])
                self.assertIsNone(archive.testzip())
                data=json.loads(archive.read("info.json"))
                self.assertEqual(data,json.loads((ROOT/"layouts"/(path.stem+".json")).read_text()))
                self.assertNotIn(data["identifier"],identifiers)
                identifiers.add(data["identifier"])
                self.assertFalse(data["debug"])
                system=data["gameTypeIdentifier"].rsplit(".",1)[-1]
                self.assertIn(system,("gba","ds"))
                self.assertEqual(len(data["representations"]),1)
                family,traits=next(iter(data["representations"].items()))
                device=DEVICES[1] if family=="iphone" else DEVICES[0]
                self.assertEqual(family,"iphone" if device.duo else "ipad")
                self.assertEqual(set(traits),{"inner" if device.duo else "standard"})
                orientations=next(iter(traits.values()))
                self.assertEqual(set(archive.namelist()),{"info.json"}|{o+".pdf" for o in orientations})
                self.assertEqual(len(archive.namelist()),len(set(archive.namelist())))
                if system=="gba":
                    self.assertEqual(set(orientations),{"portrait","landscape"})
                else:
                    self.assertEqual(set(orientations),{"landscape" if "-Landscape-" in path.stem else "portrait"})
                for orientation,rep in orientations.items():
                    with self.subTest(orientation=orientation):
                        w,h=(device.height,device.width) if orientation=="landscape" else (device.width,device.height)
                        self.audit_rep(rep,device.scale,w,h,system,orientation,path.stem.endswith("-Max"))

    def audit_rep(self,rep,scale,w,h,system,orientation,maximum):
        self.assertEqual(rep["mappingSize"],{"width":w/scale,"height":h/scale})
        self.assertEqual(rep["extendedEdges"],ZERO_EDGES)
        self.assertFalse(rep["translucent"])
        self.assertEqual(rep["assets"],{"resizable":orientation+".pdf"})

        def pixels(value):
            self.assertTrue(math.isfinite(value))
            exact=value*scale
            self.assertAlmostEqual(exact,round(exact),places=6)
            return round(exact)

        def rect(frame,edges=ZERO_EDGES):
            self.assertEqual(set(frame),{"x","y","width","height"})
            self.assertEqual(set(edges),set(ZERO_EDGES))
            x,y,bw,bh=(pixels(frame[k]) for k in ("x","y","width","height"))
            l,t,r,b=(pixels(edges[k]) for k in ("left","top","right","bottom"))
            self.assertTrue(bw>0 and bh>0 and min(l,t,r,b)>=0)
            result=(x-l,y-t,x+bw+r,y+bh+b)
            self.assertTrue(0<=result[0]<result[2]<=w and 0<=result[1]<result[3]<=h,result)
            return result

        def overlap(a,b):
            return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])

        native_w,native_h=(256,192) if system=="ds" else (240,160)
        self.assertEqual(len(rep["screens"]),2 if system=="ds" else 1)
        windows=[]
        for i,screen in enumerate(rep["screens"]):
            self.assertEqual(screen["inputFrame"],{"x":0,"y":i*native_h,"width":native_w,"height":native_h})
            window=rect(screen["outputFrame"])
            self.assertEqual((window[2]-window[0])*native_h,(window[3]-window[1])*native_w)
            for previous in windows:
                self.assertFalse(overlap(window,previous))
            windows.append(window)

        required=set(BASE_INPUTS)
        if system=="ds" and orientation=="landscape":
            required.add("reverseScreens")
        if not maximum:
            required|={"a","b","l","r"}
            if system=="ds":
                required|={"x","y"}
        buttons=set()
        touch_count=direction_count=0
        hitboxes=[]
        for item in rep["items"]:
            inputs=item["inputs"]
            hitbox=rect(item["frame"],item["extendedEdges"])
            if inputs==TOUCH:
                self.assertEqual(system,"ds")
                self.assertEqual(hitbox,windows[1])
                self.assertEqual(item["extendedEdges"],ZERO_EDGES)
                touch_count+=1
                continue
            if inputs==DIRECTIONS:
                direction_count+=1
            else:
                self.assertIsInstance(inputs,list)
                self.assertEqual(len(inputs),1)
                self.assertNotIn(inputs[0],buttons)
                buttons.add(inputs[0])
            for window in windows:
                self.assertFalse(overlap(hitbox,window),f"{inputs} intercepts a game display")
            hitboxes.append((inputs,hitbox))
        self.assertEqual(buttons,required)
        self.assertEqual(touch_count,1 if system=="ds" else 0)
        self.assertEqual(direction_count,0 if maximum else 1)
        for (a,ra),(b,rb) in combinations(hitboxes,2):
            self.assertFalse(overlap(ra,rb),f"overlapping touch targets: {a}, {b}")
