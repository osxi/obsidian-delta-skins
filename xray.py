"""Build Obsidian X-Ray from the existing Delta mappings.

The original, deterministic component artwork uses normalized chassis layouts
inspired by public repair documentation; it is not an exact teardown image.
No third-party artwork or logos are embedded.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from expansion import montage, pdf_asset, zip_asset, portrait_cache_key, fold_preview_title
from generate import DEVICES, ROOT, Renderer, representation

COLORWAY = "X-Ray"


class Chassis:
    """Original front-facing stylized disassembly render with shaded materials."""

    def __init__(self, duo):
        self.duo = duo
        self.w = 1000
        self.h = round(1000 * (2670/1878 if duo else 2316/1512))
        self.rng = np.random.default_rng(830 if duo else 820)
        self.im = Image.new("RGB", (self.w,self.h), (18,19,22))
        self.d = ImageDraw.Draw(self.im)

    def box(self, b):
        x,y,w,h=b
        return (round(x*self.w),round(y*self.h),round((x+w)*self.w)-1,round((y+h)*self.h)-1)

    def shade(self, b, radius, base, rim=(76,78,82), brushed=False, depth=10):
        x,y,X,Y=self.box(b)
        w,h=X-x+1,Y-y+1
        if min(w,h)<=2: return
        r=min(radius,w//2,h//2)
        # Raised dark rim and soft contact shadow.
        self.d.rounded_rectangle((x-3,y-2,X+5,Y+7),r+3,fill=(7,8,10))
        self.d.rounded_rectangle((x,y,X,Y),r,fill=tuple(base),outline=rim,width=2)
        if w<=7 or h<=7: return
        yy,xx=np.ogrid[:h-4,:w-4]
        light=depth*(.64-yy/max(1,h-5)) + depth*.22*np.cos((xx/max(1,w-5)-.15)*math.pi)
        if brushed:
            # Anisotropic grain, rather than generic static noise.
            light=light+self.rng.normal(0,1.5,(h-4,1)) + self.rng.normal(0,.7,(h-4,w-4))
        else:
            light=light+self.rng.normal(0,.7,(h-4,w-4))
        color=np.asarray(base,dtype=float)[None,None,:]+light[:,:,None]
        tile=Image.fromarray(np.uint8(np.clip(color,0,255)))
        mask=Image.new("L",tile.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,w-5,h-5),max(1,r-2),fill=255)
        self.im.paste(tile,(x+2,y+2),mask)
        self.d.line((x+r,y+3,X-r,y+3),fill=tuple(min(255,c+12) for c in rim),width=1)

    def screw(self, x,y,r=7):
        x,y=round(x*self.w),round(y*self.h)
        self.d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=(13,15,18))
        self.d.ellipse((x-r,y-r,x+r,y+r),fill=(113,115,117),outline=(177,177,174))
        self.d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),fill=(85,88,91))
        self.d.line((x-r+2,y,x+r-2,y),fill=(26,29,32),width=2)
        self.d.line((x,y-r+2,x,y+r-2),fill=(26,29,32),width=2)
        self.d.arc((x-r+1,y-r+1,x+r-1,y+r-1),190,300,fill=(191,194,192),width=1)

    def flex(self, points, width=18):
        xy=[(round(x*self.w),round(y*self.h)) for x,y in points]
        self.d.line(xy,fill=(7,10,12),width=width+6,joint="curve")
        self.d.line(xy,fill=(111,75,43),width=width,joint="curve")
        self.d.line(xy,fill=(154,105,59),width=max(2,width-5),joint="curve")
        self.d.line(xy,fill=(79,52,32),width=max(1,width//4),joint="curve")
        self.d.line(xy,fill=(179,136,86),width=max(1,width//9),joint="curve")

    def chip(self,b,metal=False):
        self.shade(b,5,(69,73,74) if metal else (30,32,36),
                   (130,133,132) if metal else (59,62,65),brushed=metal,depth=12)
        x,y,X,Y=self.box(b)
        if X-x>15 and Y-y>15:
            # Pin pads along package edges.
            for i in range(x+5,X-2,5):
                self.d.line((i,y-3,i,y+1),fill=(139,112,75))
                self.d.line((i,Y-1,i,Y+3),fill=(119,96,66))
            if metal:
                self.d.line((x+5,Y-5,X-5,Y-5),fill=(39,44,47),width=1)

    def pcb(self,b,seed=0):
        x,y,w,h=b
        self.shade(b,11,(36,48,46),(77,92,81),depth=8)
        pp,qq,XX,YY=self.box(b)
        rng=np.random.default_rng(943+seed)
        # Copper vias, etched traces and small passives, all inside the board.
        for _ in range(int(w*h*1500)):
            u=int(rng.integers(pp+8,XX-7)); v=int(rng.integers(qq+8,YY-7))
            end_x=int(np.clip(u+rng.integers(-28,29),pp+6,XX-6))
            end_y=int(np.clip(v+rng.integers(-38,39),qq+6,YY-6))
            col=(80,86,65) if rng.random()<.8 else (110,97,63)
            self.d.line([(u,v),(end_x,v),(end_x,end_y)],fill=col,width=1)
            self.d.ellipse((u-1,v-1,u+1,v+1),fill=(119,100,68))
        # A handful of substantial ICs and shielded sections.
        vertical=h*self.h > w*self.w
        if vertical:
            for i,(v,hh) in enumerate(((.07,.16),(.30,.13),(.54,.19),(.79,.12))):
                self.chip((x+w*.17,y+h*v,w*.65,h*hh),metal=i in (0,2))
        else:
            for i in range(4):
                self.chip((x+w*(.055+i*.24),y+h*.22,w*.18,h*.55),metal=i in (0,3))
        for _ in range(int(w*h*950)):
            u=int(rng.integers(pp+7,XX-8)); v=int(rng.integers(qq+7,YY-8))
            # Soldered capacitors only where board substrate is exposed.
            r,g,b_=self.im.getpixel((u,v))
            if g>r+1 and g>b_+1:
                self.d.rectangle((u-2,v-2,u+3,v+2),fill=(120,109,86))
                self.d.line((u-2,v-2,u-2,v+2),fill=(199,190,167))
                self.d.line((u+3,v-2,u+3,v+2),fill=(160,154,138))

    def battery(self,b):
        x,y,w,h=b
        self.shade(b,17,(61,65,68),(118,121,122),brushed=True,depth=19)
        self.shade((x+.009,y+.008,w-.018,h-.016),12,(46,50,53),(84,88,91),brushed=True,depth=14)
        X,Y,XX,YY=self.box(b)
        # Folded foil seal and subtle dark insulating stripes rather than logos.
        self.d.line((X+12,Y+7,XX-12,Y+7),fill=(152,151,144),width=2)
        self.d.line((X+12,YY-8,XX-12,YY-8),fill=(128,129,127),width=2)
        for xx in (X+14,XX-14):
            self.d.line((xx,Y+17,xx,YY-17),fill=(34,37,40),width=1)
        for i in range(3):
            yy=YY-21-i*6
            self.d.line((X+18,yy,X+min(90,int((XX-X)*.4)),yy),fill=(74,78,80),width=1)
        # Unbranded twin contact tabs at the end.
        for xx in (X+(XX-X)//2-12,X+(XX-X)//2+8):
            self.d.rectangle((xx,Y-6,xx+8,Y+5),fill=(137,113,69),outline=(63,55,42))

    def speaker(self,b):
        self.shade(b,9,(28,31,35),(84,89,94),depth=8)
        x,y,X,Y=self.box(b)
        dx=max(8,(X-x)//12); dy=max(5,(Y-y)//5)
        for u in range(x+dx,X-dx,dx):
            for v in range(y+dy,Y-dy,dy):
                self.d.ellipse((u-2,v-2,u+2,v+2),fill=(10,13,16),outline=(53,60,65))

    def lens(self,x,y,r):
        x,y=round(x*self.w),round(y*self.h)
        self.d.rounded_rectangle((x-r-9,y-r-9,x+r+9,y+r+9),9,fill=(34,38,41),outline=(99,104,106),width=2)
        for rr,col in ((r,(95,99,106)),(r-3,(33,37,45)),(r-8,(9,14,23)),(r-12,(26,36,54)),(r-17,(6,11,17))):
            if rr>0: self.d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=col)
        self.d.arc((x-r+7,y-r+7,x+r-7,y+r-7),195,278,fill=(100,139,159),width=2)

    def bezel(self):
        # Silvery metal under a smoked polymer shell, without an external device silhouette.
        self.shade((.008,.006,.984,.988),31,(40,44,48),(98,105,108),brushed=True,depth=15)
        self.shade((.023,.017,.954,.966),27,(24,27,30),(62,69,73),brushed=True,depth=11)
        self.d.rounded_rectangle(self.box((.036,.026,.928,.948)),radius=22,outline=(57,62,67),width=3)
        for x in (.038,.963):
            for y in (.05,.22,.43,.63,.83,.95):
                self.screw(x,y,6)

    def mini(self):
        # Based on public parts lists: one large cell, main board, separate
        # narrow TCON, four speakers, cameras, antenna and USB-C module.
        self.battery((.255,.12,.58,.73))
        self.pcb((.07,.17,.16,.67),1)
        self.pcb((.856,.16,.078,.66),2)
        for b in ((.07,.047,.27,.054),(.64,.047,.29,.054),(.07,.886,.28,.065),(.64,.886,.29,.065)):
            self.speaker(b)
        self.lens(.115,.115,24)
        self.lens(.88,.12,17)
        self.flex([(.17,.15),(.17,.11),(.40,.11),(.40,.135)],15)
        self.flex([(.22,.49),(.245,.49),(.245,.76),(.55,.76),(.55,.85)],18)
        self.flex([(.89,.83),(.89,.87),(.58,.87),(.58,.925)],16)
        self.flex([(.20,.84),(.20,.87),(.44,.87),(.44,.925)],12)
        self.pcb((.40,.895,.20,.058),3)
        self.shade((.465,.952,.07,.023),6,(100,104,107),(153,155,153),True)
        self.shade((.477,.956,.046,.015),3,(13,16,19),(44,49,52))
        for x,y in ((.09,.158),(.217,.158),(.09,.85),(.215,.85),(.865,.15),(.92,.85),(.38,.93),(.62,.93)):
            self.screw(x,y)

    def duo_layout(self):
        # The open phone's two leaf cavities are intentionally asymmetric.
        # Actual cell capacities differ (7.5 Wh and 11.6 Wh); their silhouettes
        # here are a visual approximation, not a physical-location diagram.
        for x in (.046,.526):
            self.shade((x,.025,.428,.945),20,(30,33,36),(83,88,93),True,14)
        self.shade((.474,.018,.052,.964),16,(73,77,81),(137,143,145),True,24)
        for y in np.linspace(.055,.945,29):
            self.shade((.481,float(y),.039,.013),3,(58,62,66),(122,127,130),True,8)
        self.battery((.079,.22,.274,.58))
        self.battery((.556,.14,.352,.66))
        self.pcb((.365,.19,.086,.60),11)
        self.pcb((.557,.82,.35,.105),12)
        self.pcb((.078,.12,.25,.073),13)
        self.speaker((.079,.865,.32,.08))
        self.speaker((.55,.048,.36,.066))
        self.shade((.079,.814,.20,.036),5,(77,80,81),(119,122,119),True)
        self.lens(.118,.081,27)
        self.lens(.208,.081,27)
        self.lens(.905,.123,15)
        self.flex([(.324,.17),(.407,.17),(.407,.39),(.482,.39),(.482,.40),(.520,.40),(.520,.39),(.66,.39)],21)
        self.flex([(.321,.791),(.452,.791),(.452,.864),(.481,.864),(.481,.875),(.519,.875),(.519,.864),(.557,.864)],20)
        self.flex([(.719,.807),(.719,.827),(.777,.827),(.777,.926)],14)
        self.shade((.708,.942,.118,.024),6,(88,92,95),(149,151,149),True)
        self.shade((.724,.947,.085,.014),3,(10,12,14),(43,47,52))
        for x,y in ((.071,.21),(.355,.20),(.36,.81),(.07,.85),(.44,.91),(.55,.126),(.925,.13),(.93,.81),(.55,.93),(.93,.93)):
            self.screw(x,y)

    def render(self):
        self.bezel()
        self.duo_layout() if self.duo else self.mini()
        # Smoke tint plus a restrained diagonal reflected highlight: simulated
        # transparent polymer above the fixed artwork, not app-wide opacity.
        a=np.asarray(self.im,dtype=np.float32)
        y,x=np.ogrid[:self.h,:self.w]
        reflection=np.maximum(0,1-np.abs((x/self.w+.25*y/self.h)-.38)/.27)*4.5
        tint=np.array([.76,.79,.83])
        a=np.clip(a*tint[None,None,:]+reflection[:,:,None]+3,0,255)
        # A nearly invisible quantization keeps the PDF archive lightweight.
        a=(np.uint8(a)//2)*2
        return Image.fromarray(a).convert("RGBA")


@lru_cache(maxsize=2)
def chassis(duo):
    return Chassis(duo).render()


class XRayRenderer(Renderer):
    def base(self):
        image=chassis(self.device.duo)
        if self.device.width>self.device.height:
            image=image.transpose(Image.Transpose.ROTATE_270)
        # Exact native orientation, preserving the original mapping pixel grid.
        return image.resize((self.device.width,self.device.height), Image.Resampling.LANCZOS)

    def _contrast_cap(self, image, box, draw):
        """Separate the functional controls from the busy chassis layer.

        Keep the original geometry but make the caps opaque, lift their
        graphite surface and glyphs, and locally suppress hardware detail
        in a feathered zone around the silhouette.
        """
        x,y,w,h=box
        margin=42 if self.device.duo else 35
        left,top=max(0,x-margin),max(0,y-margin)
        right,bottom=min(image.width,x+w+margin),min(image.height,y+h+margin)
        layer=Image.new("RGBA",(right-left,bottom-top))
        draw(layer,(x-left,y-top,w,h))
        a=np.array(layer)

        # Local smoked backing: make rails, copper cables and screws recede
        # only where they intersect the controls. No global loss of detail.
        silhouette=Image.fromarray(np.uint8(a[:,:,3]==255)*255)
        radius=15 if self.device.duo else 12
        halo=silhouette.filter(ImageFilter.MaxFilter(2*radius+1))
        halo=halo.filter(ImageFilter.GaussianBlur(8 if self.device.duo else 6))
        backing=np.array(image.crop((left,top,right,bottom)))
        opacity=np.asarray(halo,dtype=np.float32)/255
        backing[:,:,:3]=np.uint8(backing[:,:,:3]*(1-.56*opacity[:,:,None]))
        image.paste(Image.fromarray(backing),(left,top))

        # A solid, subtly raised graphite face, silver-gray edges and
        # bright neutral glyphs. Preserve shadows' alpha, without letting
        # the components bleed through the opaque surfaces.
        curve=np.interp(np.arange(256),
            [0,8,16,28,35,41,53,58,135,157,173,255],
            [0,9,22,46,60,79,100,113,205,222,233,255]).astype(np.uint8)
        a[:,:,:3]=curve[a[:,:,:3]]
        image.alpha_composite(Image.fromarray(a),(left,top))

    def button(self,image,name,box,maximum):
        self._contrast_cap(image,box,lambda layer,b: super(XRayRenderer,self).button(layer,name,b,maximum))

    def dpad(self,image,box):
        self._contrast_cap(image,box,lambda layer,b: super(XRayRenderer,self).dpad(layer,b))


class XRayDarkRenderer(XRayRenderer):
    """Heavier smoke tint, applied only to the hardware layer."""
    def base(self):
        image=super().base()
        pixels=np.asarray(image,dtype=np.float32)
        rgb=pixels[:,:,:3]
        neutral=rgb.mean(axis=2,keepdims=True)
        rgb=(rgb*.72+neutral*.28)*np.array([.58,.62,.68])+2
        pixels[:,:,:3]=np.clip(rgb,0,255)
        return Image.fromarray(pixels.astype(np.uint8))


def original_layouts(system="all"):
    for path in sorted((ROOT/"layouts").glob("Obsidian-*.json")):
        if "-XRay-" in path.stem:
            continue
        data=json.loads(path.read_text())
        console=data["gameTypeIdentifier"].rsplit(".",1)[-1]
        if console not in ("ds","gba") or system not in ("all",console):
            continue
        yield path.stem,data


def colorway_config(stem,data,tone="regular"):
    new=copy.deepcopy(data)
    new["identifier"]+=".xray"+(".dark" if tone=="dark" else "")
    name="Obsidian X-Ray Dark" if tone=="dark" else "Obsidian X-Ray"
    prefix="Obsidian-XRay-Dark-" if tone=="dark" else "Obsidian-XRay-"
    new["name"]=new["name"].replace("Obsidian",name,1)
    return stem.replace("Obsidian-",prefix,1),new


def device_for(data):
    return DEVICES[1] if "iphone" in data["representations"] else DEVICES[0]


def build_xray(output,system="all",sync_layouts=False,tone="regular",target_device="all"):
    skins,previews=output/"skins",output/"previews"
    skins.mkdir(parents=True,exist_ok=True)
    previews.mkdir(parents=True,exist_ok=True)
    groups={}; portrait_art={}; fold_previews={}
    for stem,original in original_layouts(system):
        device=device_for(original)
        if target_device not in ("all",device.name):
            continue
        variant,data=colorway_config(stem,original,tone)
        standard=not stem.endswith("-Max")
        path=ROOT/"layouts"/(variant+".json")
        if sync_layouts:
            path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
        elif json.loads(path.read_text())!=data:
            raise ValueError(f"Manifest does not match source layout: {path}")
        device=device_for(data)
        orientations=next(iter(next(iter(data["representations"].values())).values()))
        bundled_ds = "-Landscape-" in stem
        mode = next((m.lower() for m in ("Balanced","Main","Touch") if "-Landscape-"+m in stem), None)
        with ZipFile(skins/(variant+".deltaskin"),"w") as archive:
            zip_asset(archive,"info.json",json.dumps(data,indent=2,ensure_ascii=False).encode())
            for ori in orientations:
                d=replace(device,width=device.height,height=device.width) if ori=="landscape" else device
                cache_key = (device.name, *portrait_cache_key(device, not standard, mode)) if bundled_ds and ori=="portrait" else None
                if cache_key is not None and cache_key in portrait_art:
                    asset, preview = portrait_art[cache_key]
                else:
                    renderer=(XRayDarkRenderer if tone=="dark" else XRayRenderer)(d)
                    image,screens=renderer.render(data,not standard,ori)
                    asset=pdf_asset(image,representation(data,ori))
                    preview=renderer.preview(image,screens)
                    if cache_key is not None:
                        portrait_art[cache_key]=(asset,preview)
                zip_asset(archive,ori+".pdf",asset)
                if bundled_ds and ori=="portrait":
                    if device.duo:
                        fold_previews[cache_key[1:]]=(fold_preview_title(not standard,mode),preview)
                    continue
                kind="Standard" if standard else "Max"
                console=data["gameTypeIdentifier"].rsplit(".",1)[-1].upper()
                if bundled_ds and ori=="landscape":
                    kind=f"{mode.capitalize()} · {kind}"
                label=f"{kind} · {ori.capitalize()}" if console=="GBA" else kind
                key=(device.name,console,ori)
                groups.setdefault(key,[]).append((label,preview))
        print(variant,flush=True)
    # Device and orientation headings belong to README; montage cells use
    # concise edition names, same style as the first colorway.
    for (device,console,ori),images in groups.items():
        order={"Balanced":0,"Main":1,"Touch":2}
        images.sort(key=lambda x: (("Max" in x[0]),order.get(x[0].split(" · ")[0],0)))
        suffix="Duo" if device=="duo" else "Mini8"
        prefix="Obsidian-XRay-Dark" if tone=="dark" else "Obsidian-XRay"
        name=f"{prefix}-{console}-{suffix}-{ori.capitalize()}-Preview.png"
        montage(images,previews/name,3 if len(images)==6 else 2)
    if fold_previews:
        prefix="Obsidian-XRay-Dark" if tone=="dark" else "Obsidian-XRay"
        montage([fold_previews[k] for k in ((False,False),(False,True),(True,False))],
                previews/f"{prefix}-DS-Duo-Fold-Portrait-Preview.png",3)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"build")
    parser.add_argument("--system",choices=["all","ds","gba"],default="all")
    parser.add_argument("--sync-layouts",action="store_true",help="Regenerate X-Ray manifests from original layouts")
    parser.add_argument("--tone",choices=["regular","dark"],default="regular")
    parser.add_argument("--device",choices=["all","mini","duo"],default="all")
    args=parser.parse_args()
    build_xray(args.output,args.system,args.sync_layouts,args.tone,args.device)
