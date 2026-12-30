#!/usr/bin/env python3
"""Render and package the Obsidian Nintendo DS and GBA skins from their layout manifests."""
from __future__ import annotations

import argparse
import io
import json
import os
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
SEED = 412


@dataclass(frozen=True)
class Device:
    name: str
    width: int
    height: int
    scale: int
    touch: str
    maximum: str

    @property
    def duo(self):
        return self.scale == 3


DEVICES = (
    Device("mini", 1512, 2316, 2, "Obsidian-DS-Mini8", "Obsidian-DS-Mini8-Max"),
    Device("duo", 1878, 2670, 3, "Obsidian-DS-Duo-Inner", "Obsidian-DS-Duo-Inner-Max"),
)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    font_dir = os.environ.get("OBSIDIAN_FONT_DIR")
    path = Path(font_dir) / name if font_dir else Path("/usr/share/fonts/truetype/dejavu") / name
    return ImageFont.truetype(str(path) if path.exists() or font_dir else name, size)


def rounded(draw, bounds, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(tuple(map(int, bounds)), radius=radius, fill=fill,
                           outline=outline, width=width)


def label(draw, center, text, size, color=(173, 174, 175, 255), bold=True):
    draw.text(center, text, font=font(size, bold), fill=color, anchor="mm")


class Renderer:
    def __init__(self, device):
        self.device = device
        self.rng = np.random.default_rng(SEED)

    def base(self):
        w, h = self.device.width, self.device.height
        y, x = np.ogrid[:h, :w]
        noise = self.rng.normal(0, 2.2, (h, w))
        coarse = Image.fromarray(np.uint8(np.clip(
            128 + self.rng.normal(0, 24, (h // 4, w // 4)), 0, 255
        )))
        coarse = coarse.resize((w, h), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(.65))
        lighting = 4 * (1 - y / h) + 2.0 * np.cos((x - w * .26) / w * np.pi) - 2.7 * ((x - w / 2) / (w / 2)) ** 2
        values = np.clip(20 + lighting + noise + (np.array(coarse).astype(float) - 128) * .09, 0, 255).astype(np.uint8)
        return Image.fromarray(np.stack([values, values, values, np.full_like(values, 255)], axis=-1))

    @staticmethod
    def shadow(image, shape, offset=(0, 5), blur=5, opacity=140):
        layer = Image.new("RGBA", image.size)
        shape(ImageDraw.Draw(layer), offset, (0, 0, 0, opacity))
        image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))

    def screen(self, image, box):
        x, y, w, h = box
        draw = ImageDraw.Draw(image)
        outer = 12 if self.device.duo else 11
        inner = 8 if self.device.duo else 7
        rounded(draw, (x-outer, y-outer, x+w+outer-1, y+h+outer-1), 15 if self.device.duo else 13,
                (11, 11, 12, 255), (43, 43, 44, 255), 2)
        rounded(draw, (x-inner, y-inner, x+w+inner-1, y+h+inner-1), 10 if self.device.duo else 9,
                (4, 4, 5, 255), (6, 6, 7, 255), 3)
        draw.rectangle((x-3, y-3, x+w+2, y+h+2), fill=(0, 0, 0, 255))
        image.paste((0, 0, 0, 0), (x, y, x+w, y+h))

    def dpad(self, image, box):
        x, y, size, height = box
        if size != height:
            raise ValueError("D-pad must be square")
        a = size // 3
        s = size
        poly = [(x+a,y),(x+2*a,y),(x+2*a,y+a),(x+s,y+a),(x+s,y+2*a),
                (x+2*a,y+2*a),(x+2*a,y+s),(x+a,y+s),(x+a,y+2*a),(x,y+2*a),(x,y+a),(x+a,y+a)]
        self.shadow(image, lambda d,o,f: d.polygon([(px+o[0],py+o[1]) for px,py in poly], fill=f),
                    blur=7, opacity=200)
        d = ImageDraw.Draw(image)
        d.polygon(poly, fill=(6,6,7,255))
        r = 14 if self.device.duo else 12
        rounded(d, (x+a+3,y+3,x+2*a-3,y+s-3), r, (35,35,36,255), (53,53,53,255), 2)
        rounded(d, (x+3,y+a+3,x+s-3,y+2*a-3), r, (35,35,36,255), (53,53,53,255), 2)
        d.rectangle((x+a+5,y+a+5,x+2*a-5,y+2*a-5), fill=(35,35,36,255))
        cx, cy = x+s//2, y+s//2
        r = 18 if self.device.duo else 15
        d.ellipse((cx-r,cy-r,cx+r,cy+r), fill=(28,28,29,255), outline=(43,43,44,255), width=2)
        tip, back, side = (16,10,12) if self.device.duo else (13,8,10)
        for dx,dy in [(0,-1),(0,1),(-1,0),(1,0)]:
            px,py = cx+dx*a,cy+dy*a
            dx2,dy2 = -dy,dx
            d.polygon([(px+dx*tip,py+dy*tip),
                       (px-dx*back+dx2*side,py-dy*back+dy2*side),
                       (px-dx*back-dx2*side,py-dy*back-dy2*side)], fill=(135,136,138,255))

    def button_radius(self, name, box, maximum):
        _, _, w, h = box
        if name in ("a", "b", "x", "y"):
            return min(w, h) // 2
        if maximum:
            if self.device.duo:
                return 18 if name == "toggleFastForward" else 19
            return 17 if name == "toggleFastForward" else 18
        if name in ("l", "r", "menu"):
            return 22 if self.device.duo else 18
        return 40 if self.device.duo else 35

    def button(self, image, name, box, maximum):
        x0, y0, w, h = box
        x1, y1 = x0+w-1, y0+h-1
        r = self.button_radius(name, box, maximum)
        self.shadow(image, lambda d,o,f: rounded(d,(x0+o[0]-4,y0+o[1]-4,x1+o[0]+4,y1+o[1]+4),r+4,f))
        d = ImageDraw.Draw(image)
        rounded(d,(x0-5,y0-5,x1+5,y1+5),r+5,(8,8,9,255),(41,41,42,255),2)
        rounded(d,(x0,y0,x1,y1),r,(16,16,17,255),(3,3,4,255),2)
        yy,xx = np.ogrid[0:h,0:w]
        values = np.clip(38-12*yy/max(h-1,1)+2.7*np.cos((xx-w/2)/max(w,1)*np.pi)
                         +self.rng.normal(0,.9,(h,w)),0,255).astype(np.uint8)
        cap = Image.fromarray(np.stack([values,values,values,np.full_like(values,255)],axis=-1))
        mask = Image.new("L",(w,h))
        rounded(ImageDraw.Draw(mask),(2,2,w-3,h-3),max(1,r-2),255)
        image.paste(cap,(x0,y0),mask)
        d = ImageDraw.Draw(image)
        rounded(d,(x0+2,y0+2,x1-2,y1-2),max(1,r-2),None,(58,58,59,255),2)
        cx,cy = (x0+x1)//2,(y0+y1)//2
        if name == "menu":
            spacing, half = (12,19) if self.device.duo else (10,15)
            for dy in (-spacing,0,spacing):
                rounded(d,(cx-half,cy+dy-1,cx+half,cy+dy+1),1,(165,167,169,255))
        elif name == "toggleFastForward":
            positions, width, height = ([-19,2],18,14) if self.device.duo else ([-14,3],14,11)
            for dx in positions:
                d.polygon([(cx+dx,cy-height),(cx+dx+width,cy),(cx+dx,cy+height)],fill=(157,159,161,255))
        elif name == "reverseScreens":
            # Opposing arrows, matching Obsidian's monochrome menu/fast-forward glyphs.
            half, dy, arrow = (22, 10, 9) if self.device.duo else (18, 8, 7)
            ink = (165,167,169,255)
            d.line([(cx-half,cy-dy),(cx+half,cy-dy),(cx+half-arrow,cy-dy-arrow)],fill=ink,width=3)
            d.line([(cx+half,cy+dy),(cx-half,cy+dy),(cx-half+arrow,cy+dy+arrow)],fill=ink,width=3)
        else:
            face = name in ("a","b","x","y")
            size = (39 if face else 29 if len(name)>1 else 36) if self.device.duo else (32 if face else 24 if len(name)>1 else 29)
            label(d,(cx,cy-1),name.upper(),size)

    def pixel_box(self, frame):
        return tuple(round(frame[k] * self.device.scale) for k in ("x", "y", "width", "height"))

    def render(self, data, maximum, orientation="portrait"):
        rep = representation(data, orientation)
        image = self.base()
        for item in rep["items"]:
            inputs = item["inputs"]
            if isinstance(inputs, dict):
                if "up" in inputs:
                    self.dpad(image, self.pixel_box(item["frame"]))
                continue
            self.button(image, inputs[0], self.pixel_box(item["frame"]), maximum)
        screens = [self.pixel_box(s["outputFrame"]) for s in rep["screens"]]
        for box in screens:
            self.screen(image, box)
        return image, screens

    def preview(self, image, screens):
        bg = Image.new("RGBA", image.size, (9,12,16,255))
        d = ImageDraw.Draw(bg)
        for i,(x,y,w,h) in enumerate(screens):
            d.rectangle((x,y,x+w-1,y+h-1),fill=(14,20,27,255))
            for xx in range(x+16,x+w,32):
                d.line((xx,y,xx,y+h-1),fill=(16,23,30,255))
            for yy in range(y+16,y+h,32):
                d.line((x,yy,x+w-1,yy),fill=(16,23,30,255))
            dy, size, dy2, size2 = (-19,44,43,32) if self.device.duo else (-15,36,39,26)
            label(d,(x+w//2,y+h//2+dy),("GAME DISPLAY" if len(screens)==1 else ["TOP DISPLAY","TOUCH DISPLAY"][i]),size,(117,134,151,255),False)
            label(d,(x+w//2,y+h//2+dy2),f"{w} × {h} pixels",size2,(78,95,110,255),False)
        bg.alpha_composite(image)
        return bg


def representation(data, orientation="portrait"):
    family = next(iter(data["representations"].values()))
    return next(iter(family.values()))[orientation]


def package(path, data, image):
    logical = representation(data)["mappingSize"]
    w,h = logical["width"], logical["height"]
    pdf = io.BytesIO()
    doc = canvas.Canvas(pdf, pagesize=(w,h), pageCompression=1, invariant=1)
    doc.drawImage(ImageReader(image),0,0,width=w,height=h,mask="auto")
    doc.showPage()
    doc.save()
    with ZipFile(path, "w") as archive:
        for name, contents in (
            ("info.json", json.dumps(data,indent=2,ensure_ascii=False).encode()),
            ("portrait.pdf", pdf.getvalue()),
        ):
            entry = ZipInfo(name, date_time=(1980,1,1,0,0,0))
            archive.writestr(entry, contents, compress_type=ZIP_DEFLATED, compresslevel=9)


def build(device, output):
    skins, previews = output / "skins", output / "previews"
    skins.mkdir(parents=True, exist_ok=True)
    previews.mkdir(parents=True, exist_ok=True)
    renderer = Renderer(device)
    images = []
    for maximum, stem in enumerate((device.touch,device.maximum)):
        data = json.loads((ROOT / "layouts" / (stem + ".json")).read_text())
        image, screens = renderer.render(data, bool(maximum))
        package(skins / (stem + ".deltaskin"),data,image)
        images.append(renderer.preview(image,screens))
    pw = 660 if device.duo else 600
    ph = round(pw * device.height / device.width)
    preview = Image.new("RGB",(pw*2+60,ph+90),(13,13,14))
    d = ImageDraw.Draw(preview)
    for i,image in enumerate(images):
        px = 20+i*(pw+20)
        preview.paste(image.convert("RGB").resize((pw,ph),Image.Resampling.LANCZOS),(px,58))
        title = ["OBSIDIAN DS","OBSIDIAN DS MAX"][i] + (" · DUO" if device.duo else "")
        d.text((px,23),title,font=font(20,True),fill=(210,210,212))
    preview.save(previews / ("Obsidian-DS-Duo-Preview.png" if device.duo else "Obsidian-DS-Preview.png"),optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device",choices=["all","mini","duo"],default="all")
    parser.add_argument("--system", choices=["all","ds","gba"], default="all")
    parser.add_argument("--output",type=Path,default=ROOT/"build",
                        help="Output directory (default: build/; shipped skins are not overwritten)")
    args = parser.parse_args()
    for device in DEVICES:
        if args.device in ("all",device.name):
            from expansion import build_expansion
            if args.system in ("all","ds"):
                build(device,args.output)
            build_expansion(device,args.output,args.system)


if __name__ == "__main__":
    main()
