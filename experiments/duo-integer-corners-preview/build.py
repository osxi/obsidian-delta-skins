#!/usr/bin/env python3
"""Trial DS Main portrait variants: full-area and integer-scaled, with rounded chassis."""
from copy import deepcopy
from pathlib import Path
import json
import sys
from zipfile import ZipFile

import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from generate import DEVICES, representation
from expansion import pdf_asset, zip_asset, frame, TOUCH, DIRECTIONS
from xray import Chassis, XRayDarkRenderer

DEVICE = DEVICES[1]
OUTPUT = Path(__file__).resolve().parent
PREFIX = "Obsidian-XRay-Dark-DS-Duo-Inner"
SOURCE = ROOT / "skins" / (PREFIX + "-Landscape-Main.deltaskin")


class RoundedChassis(Chassis):
    """Rounded chassis rails, with a small dark gutter around the perimeter.

    Radius is a trial assumption, not a measured Duo hardware specification.
    Coordinates are chosen in the original 1000px-wide chassis artwork space.
    """
    def bezel(self):
        self.shade((.012,.0085,.976,.983),100,(40,44,48),(98,105,108),brushed=True,depth=15)
        self.shade((.026,.0185,.948,.963),86,(24,27,30),(62,69,73),brushed=True,depth=11)
        self.d.rounded_rectangle(self.box((.040,.0285,.920,.943)),radius=74,outline=(57,62,67),width=3)
        for x in (.043,.957):
            for y in (.05,.22,.43,.63,.83,.95):
                self.screw(x,y,6)


class RoundedDarkRenderer(XRayDarkRenderer):
    def base(self):
        # Render hardware only; controls and screen cutouts stay native-size.
        image = RoundedChassis(True).render().resize(
            (self.device.width,self.device.height), Image.Resampling.LANCZOS)
        pixels = np.asarray(image,dtype=np.float32)
        rgb = pixels[:,:,:3]
        neutral = rgb.mean(axis=2,keepdims=True)
        rgb = (rgb*.72+neutral*.28)*np.array([.58,.62,.68])+2
        pixels[:,:,:3] = np.clip(rgb,0,255)
        return Image.fromarray(pixels.astype(np.uint8))


def integer_portrait(rep):
    # Keep the crease gap (y=432 through y=458 points) unchanged.
    # Screen width/height and all positions are exact native pixel coordinates.
    rep["screens"][0]["outputFrame"] = frame((171,144,1536,1152),3)
    rep["screens"][1]["outputFrame"] = frame((299,1374,1280,960),3)
    next(i for i in rep["items"] if i["inputs"] == TOUCH)["frame"] = deepcopy(rep["screens"][1]["outputFrame"])


def build():
    with ZipFile(SOURCE) as original:
        data = json.loads(original.read("info.json"))
        landscape_pdf = original.read("landscape.pdf")
    for mode in ("Fill","Integer"):
        skin = deepcopy(data)
        skin["identifier"] += ".cornerpreview." + mode.lower()
        skin["name"] = "Obsidian X-Ray Dark DS · Duo Main · " + mode + " (Corner Trial)"
        rep = representation(skin)
        if mode == "Integer":
            integer_portrait(rep)
        else:
            # Slightly inset the upper window and its bezel to clear the
            # rounded corners, retaining the same crease-side edge.
            rep["screens"][0]["outputFrame"] = frame((117,63,1644,1233),3)
        # Keep the entire D-pad touch target inside a conservative rounded
        # rectangle; the cap size and all other button positions are unchanged.
        next(i for i in rep["items"] if i["inputs"] == DIRECTIONS)["frame"]["x"] += 8
        renderer = RoundedDarkRenderer(DEVICE)
        image,screens = renderer.render(skin,False)
        stem = PREFIX + "-Main-Corner-Trial-" + mode
        with ZipFile(OUTPUT / (stem + ".deltaskin"),"w") as archive:
            zip_asset(archive,"info.json",json.dumps(skin,indent=2,ensure_ascii=False).encode())
            zip_asset(archive,"portrait.pdf",pdf_asset(image,rep))
            zip_asset(archive,"landscape.pdf",landscape_pdf)
        preview=renderer.preview(image,screens)
        preview.thumbnail((626,890))
        preview.convert("RGB").save(OUTPUT / (stem + ".png"),optimize=True)

if __name__ == "__main__":
    build()
