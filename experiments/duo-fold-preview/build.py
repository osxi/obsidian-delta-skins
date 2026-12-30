#!/usr/bin/env python3
"""Build experimental fold-aligned Duo DS Standard packages for device testing."""
from copy import deepcopy
from pathlib import Path
import json
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from generate import DEVICES, representation
from expansion import pdf_asset, zip_asset
from xray import XRayDarkRenderer

OUTPUT = Path(__file__).resolve().parent
DEVICE = DEVICES[1]
PREFIX = "Obsidian-XRay-Dark-DS-Duo-Inner"
PORTRAIT = ROOT / "skins" / (PREFIX + ".deltaskin")
LANDSCAPE = ROOT / "skins" / (PREFIX + "-Landscape-Balanced.deltaskin")

def rect(width, height, bottom=None, top=None):
    return {"x": (626-width)/2, "y": top if top is not None else bottom-height,
            "width": width, "height": height}

def build():
    with ZipFile(PORTRAIT) as p, ZipFile(LANDSCAPE) as l:
        portrait = json.loads(p.read("info.json"))
        landscape = json.loads(l.read("info.json"))
        landscape_pdf = l.read("landscape.pdf")
    for mode, top_width, top_height in (("Equal", 432, 324), ("Large-Top", 560, 420)):
        data = deepcopy(portrait)
        data["identifier"] += ".foldpreview." + mode.lower()
        data["name"] = "Obsidian X-Ray Dark DS · Duo Fold Trial · " + mode.replace("-", " ")
        orientations = data["representations"]["iphone"]["inner"]
        orientations["landscape"] = representation(landscape, "landscape")
        rep = orientations["portrait"]
        # Assumed crease at y=445 pt. Keep the displays 13 points clear
        # on either side. Preserve the original controls and their hitboxes.
        rep["screens"][0]["outputFrame"] = rect(top_width, top_height, bottom=432)
        rep["screens"][1]["outputFrame"] = rect(432, 324, top=458)
        touch = next(i for i in rep["items"] if i["inputs"] == {"x":"touchScreenX","y":"touchScreenY"})
        touch["frame"] = deepcopy(rep["screens"][1]["outputFrame"])
        renderer = XRayDarkRenderer(DEVICE)
        image, screens = renderer.render(data, False, "portrait")
        stem = PREFIX + "-Fold-Trial-" + mode
        with ZipFile(OUTPUT / (stem + ".deltaskin"), "w") as archive:
            zip_asset(archive, "info.json", json.dumps(data, indent=2, ensure_ascii=False).encode())
            zip_asset(archive, "portrait.pdf", pdf_asset(image, rep))
            zip_asset(archive, "landscape.pdf", landscape_pdf)
        preview = renderer.preview(image, screens)
        preview.thumbnail((626,890))
        preview.convert("RGB").save(OUTPUT / (stem + ".png"), optimize=True)

if __name__ == "__main__":
    build()
