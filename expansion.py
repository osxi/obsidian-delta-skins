"""Bundled DS and GBA configurations, with legacy portrait DS downloads retained."""
from __future__ import annotations

import io
from copy import deepcopy
import json
from dataclasses import replace
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from generate import DEVICES, ROOT, Renderer, representation, font

ZERO = dict(top=0,bottom=0,left=0,right=0)
DIRECTIONS = dict(up="up",down="down",left="left",right="right")
TOUCH = dict(x="touchScreenX",y="touchScreenY")


def frame(box, scale):
    return dict(zip(("x","y","width","height"), (v/scale for v in box)))


def item(inputs, box, scale, padding=0):
    return dict(inputs=[inputs] if isinstance(inputs,str) else inputs,
                frame=frame(box,scale),extendedEdges={k:padding/scale for k in ZERO})


def centered(cx,cy,w,h):
    return (round(cx-w/2),round(cy-h/2),w,h)


def utilities(cx,cy,duo,swap=False):
    """Single row of touchable utility controls centered in available space."""
    wide=210 if duo else 180
    small=90 if duo else 78
    height=82 if duo else 72
    specs=[("select",wide),("menu",small)]
    if swap:
        specs.append(("reverseScreens",small))
    specs.extend([("toggleFastForward",small),("start",wide)])
    gap=26 if duo else 20
    left=round(cx-(sum(w for _,w in specs)+gap*(len(specs)-1))/2)
    result=[]
    for name,w in specs:
        result.append((name,(left,round(cy-height/2),w,height),0 if name=="menu" else 3))
        left+=w+gap
    return result


def ds_controls(device, maximum, y, layout):
    w,h=device.width,device.height
    duo=device.duo
    if maximum:
        # A controller replaces the gamepad; keep the Delta utilities accessible.
        return utilities(w/2,y,duo,swap=True)
    size=336 if duo else 300
    # The controls stay at the same height regardless of which screen is larger.
    cx=215 if duo else 190
    dy=h-(210 if duo else 190)
    dpad=(cx-size//2,dy-size//2,size,size)
    face_size=122 if duo else 104
    off=130 if duo else 112
    controls=[(DIRECTIONS,dpad,12)]
    for name,dx,dy_ in [("x",0,-off),("a",off,0),("b",0,off),("y",-off,0)]:
        controls.append((name,centered(w-cx+dx,dy+dy_,face_size,face_size),3))
    # Shoulder buttons sit above the directional and face button groups, toward
    # the inside; the upper face button and D-pad are not blocked.
    shoulder_w=260 if duo else 226
    shoulder_h=96 if duo else 84
    shoulder_y=dy-135 if duo else dy-118
    shoulder_cx=545 if duo else 485
    controls += [
        ("l",centered(shoulder_cx,shoulder_y,shoulder_w,shoulder_h),5),
        ("r",centered(w-shoulder_cx,shoulder_y,shoulder_w,shoulder_h),5),
    ]
    controls+=utilities(w/2,dy+45,duo,swap=True)
    return controls


def ds_landscape(device, maximum, mode):
    w,h=device.width,device.height; duo=device.duo
    if mode=="balanced":
        sw=1280 if duo else (1120 if maximum else 1024)
        sh=sw*3//4
        gap=42 if duo else (30 if maximum else 64)
        left=(w-2*sw-gap)//2
        # Max centers the display pair within the available height, leaving
        # a short row of controls beneath; standard keeps the large touch deck.
        sy=(h-sh-140)//2 if maximum else (90 if duo else 64)
        boxes=[(left,sy,sw,sh),(left+sw+gap,sy,sw,sh)]
        utility_y=sy+sh+(82 if duo else 78)
    else:
        # The left window always carries the larger display; the reversed
        # variant assigns the lower touch screen to it without changing art.
        large=(1792 if duo else 1536) if maximum else (1536 if duo else 1280)
        small=(768 if duo else 704) if maximum else (1024 if duo else 768)
        gap=40 if maximum else (42 if duo else 82)
        left=(w-large-small-gap)//2
        sy=(80 if duo else 64) if maximum else (58 if duo else 42)
        boxes=[(left,sy,large,large*3//4),(left+large+gap,sy,small,small*3//4)]
        utility_y=sy+large*3//4+(88 if duo else 78)
        if mode=="touch":
            boxes.reverse()
    controls=ds_controls(device,maximum,utility_y,mode)
    return boxes,controls


def gba_portrait(device,maximum):
    w,h=device.width,device.height; duo=device.duo
    if maximum:
        sw=1800 if duo else 1440
        sh=sw*2//3
        sy=(h-sh-140)//2
        box=( (w-sw)//2,sy,sw,sh )
        return [box],utilities(w/2,sy+sh+100,duo)
    sw=1680 if duo else 1440
    sh=sw*2//3
    sy=120 if duo else 96
    box=((w-sw)//2,sy,sw,sh)
    # Larger controls than DS; the GBA has only one screen and two face buttons.
    size=390 if duo else 342
    cx=305 if duo else 260
    cy=round(h*.73)
    controls=[(DIRECTIONS,centered(cx,cy,size,size),12)]
    face=178 if duo else 152
    controls.extend([
        ("b",centered(w-cx-95,cy+65,face,face),4),
        ("a",centered(w-cx+95,cy-65,face,face),4),
    ])
    shoulder_y=sy+sh+(180 if duo else 160)
    shoulder_w=310 if duo else 264
    shoulder_h=106 if duo else 92
    controls.extend([
        ("l",centered(cx,shoulder_y,shoulder_w,shoulder_h),5),
        ("r",centered(w-cx,shoulder_y,shoulder_w,shoulder_h),5),
    ])
    controls+=utilities(w/2,cy+(300 if duo else 263),duo)
    return [box],controls


def gba_landscape(device,maximum):
    w,h=device.width,device.height; duo=device.duo
    if maximum:
        sw=2520 if duo else 2040
        sh=sw*2//3
        sy=50 if duo else 42
        return [((w-sw)//2,sy,sw,sh)],utilities(w/2,sy+sh+(77 if duo else 57),duo)
    sw=1920 if duo else 1680
    sh=sw*2//3
    sy=(h-sh)//2-45
    box=((w-sw)//2,sy,sw,sh)
    rail=(w-sw)//2
    cx=rail//2
    cy=round(h*.55)
    size=300 if duo else 264
    controls=[(DIRECTIONS,centered(cx,cy,size,size),8)]
    face=138 if duo else 116
    dx=68 if duo else 55
    controls.extend([
        ("b",centered(w-cx-dx,cy+75,face,face),3),
        ("a",centered(w-cx+dx,cy-75,face,face),3),
    ])
    shoulder_w=rail-50
    shoulder_h=100 if duo else 82
    controls += [
        ("l",centered(cx,sy+90,shoulder_w,shoulder_h),4),
        ("r",centered(w-cx,sy+90,shoulder_w,shoulder_h),4),
    ]
    controls+=utilities(w/2,sy+sh+(93 if duo else 78),duo)
    return [box],controls


def layout(device, orientation, system, maximum, mode="balanced"):
    d=replace(device,width=device.height,height=device.width) if orientation=="landscape" else device
    box,controls=ds_landscape(d, maximum,mode) if system=="ds" else (
        gba_landscape(d,maximum) if orientation=="landscape" else gba_portrait(d,maximum))
    items=[item(name,b,d.scale,pad) for name,b,pad in controls]
    if system=="ds":
        items.insert(0,item(TOUCH,box[1],d.scale))
        native=(256,192)
    else:
        native=(240,160)
    screens=[dict(inputFrame=dict(x=0,y=i*native[1],width=native[0],height=native[1]),
                  outputFrame=frame(b,d.scale)) for i,b in enumerate(box)]
    return dict(assets={"resizable":orientation+".pdf"},items=items,
                mappingSize=dict(width=d.width/d.scale,height=d.height/d.scale),
                extendedEdges=ZERO,screens=screens,translucent=False)


def ds_portrait(device, maximum, mode):
    """Reuse the legacy portrait layout; align Duo Standard windows to the fold.

    The 26-point gap is centered on y=445 in full-screen portrait.
    Main uses the device-tested larger upper display. Balanced and Touch
    share equal portrait windows so the existing control deck stays intact.
    """
    stem = device.maximum if maximum else device.touch
    legacy = json.loads((ROOT / "layouts" / (stem + ".json")).read_text())
    rep = deepcopy(representation(legacy))
    if device.duo and not maximum:
        top_width = 560 if mode == "main" else 432
        top_height = top_width * 3 // 4
        top = dict(x=(626-top_width)/2, y=432-top_height, width=top_width, height=top_height)
        bottom = dict(x=97, y=458, width=432, height=324)
        rep["screens"][0]["outputFrame"] = top
        rep["screens"][1]["outputFrame"] = bottom
        next(item for item in rep["items"] if item["inputs"] == TOUCH)["frame"] = deepcopy(bottom)
    return rep


def portrait_cache_key(device, maximum, mode):
    """Repeated portrait profiles share the same rendered artwork."""
    return (maximum, mode == "main" if device.duo and not maximum else False)


def fold_preview_title(maximum, mode):
    if maximum:
        return "Max · all profiles"
    return "Main · Standard" if mode == "main" else "Balanced / Touch · Standard"


def config(device,system,maximum,mode):
    label_="Duo Inner" if device.duo else "Mini 8"
    suffix="Duo-Inner" if device.duo else "Mini8"
    kind="Max" if maximum else "Standard"
    if system=="ds":
        names={"balanced":"Balanced","main":"Main","touch":"Touch"}
        extra=names[mode]
        stem=f"Obsidian-DS-{suffix}-Landscape-{extra}"+("-Max" if maximum else "")
        name=f"Obsidian DS · {label_} · {extra}"+(" Max" if maximum else "")
        ident=f"com.osxi.obsidian.ds.{device.name}.landscape.{mode}.{kind.lower()}"
        orientations=["portrait","landscape"]
    else:
        stem=f"Obsidian-GBA-{suffix}"+("-Max" if maximum else "")
        name=f"Obsidian GBA · {label_}"+(" Max" if maximum else "")
        ident=f"com.osxi.obsidian.gba.{device.name}.{kind.lower()}"
        orientations=["portrait","landscape"]
    family,traits=("iphone","inner") if device.duo else ("ipad","standard")
    manifests={o:(ds_portrait(device,maximum,mode) if system=="ds" and o=="portrait"
                  else layout(device,o,system,maximum,mode)) for o in orientations}
    return stem,dict(name=name,identifier=ident,gameTypeIdentifier=f"com.rileytestut.delta.game.{system}",debug=False,
                     representations={family:{traits:manifests}})


def configurations(device, system="all"):
    if system in ("all","ds"):
        for maximum in (False,True):
            for mode in ("balanced","main","touch"):
                yield "ds",maximum,mode,*config(device,"ds",maximum,mode)
    if system in ("all","gba"):
        for maximum in (False,True):
            yield "gba",maximum,None,*config(device,"gba",maximum,None)


def pdf_asset(image,rep):
    w,h=(rep["mappingSize"][k] for k in ("width","height"))
    pdf=io.BytesIO()
    doc=canvas.Canvas(pdf,pagesize=(w,h),pageCompression=1,invariant=1)
    doc.drawImage(ImageReader(image),0,0,width=w,height=h,mask="auto")
    doc.showPage()
    doc.save()
    return pdf.getvalue()


def zip_asset(archive,name,contents):
    entry=ZipInfo(name,date_time=(1980,1,1,0,0,0))
    archive.writestr(entry,contents,compress_type=ZIP_DEFLATED,compresslevel=9)


def montage(images, path, columns):
    # Preserve the physical proportions; each row holds the same orientation.
    tile_w=610 if columns==2 else 450
    gap=15; header=35
    rows=[images[i:i+columns] for i in range(0,len(images),columns)]
    heights=[max(round(im.height*tile_w/im.width) for _,im in row) for row in rows]
    canvas_=Image.new("RGB",(columns*tile_w+(columns+1)*gap,sum(heights)+len(rows)*(header+gap)+gap),(13,13,14))
    draw=ImageDraw.Draw(canvas_)
    y=gap
    for row,h in zip(rows,heights):
        for c,(title,im) in enumerate(row):
            x=gap+c*(tile_w+gap)
            draw.text((x,y+4),title,font=font(17,True),fill=(210,210,212))
            canvas_.paste(im.convert("RGB").resize((tile_w,round(im.height*tile_w/im.width)),Image.Resampling.LANCZOS),(x,y+header))
        y+=h+header+gap
    canvas_.save(path,optimize=True)


def build_expansion(device,output,system="all",write_layouts=False):
    skins,previews=output/"skins",output/"previews"
    skins.mkdir(parents=True,exist_ok=True)
    previews.mkdir(parents=True,exist_ok=True)
    ds_previews=[]; gba_previews={}; portrait_art={}; fold_previews={}
    for console,maximum,mode,stem,data in configurations(device,system):
        manifest=ROOT/"layouts"/(stem+".json")
        if write_layouts:
            manifest.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
        else:
            # Layouts are maintained as inspectable Delta manifests; fail if
            # geometry definitions and manifests diverge.
            if json.loads(manifest.read_text())!=data:
                raise ValueError(f"Layout manifest out of sync: {manifest}")
        orientations=["portrait","landscape"]
        with ZipFile(skins/(stem+".deltaskin"),"w") as archive:
            zip_asset(archive,"info.json",json.dumps(data,indent=2,ensure_ascii=False).encode())
            for orientation in orientations:
                d=replace(device,width=device.height,height=device.width) if orientation=="landscape" else device
                cache_key = portrait_cache_key(device, maximum, mode) if console=="ds" and orientation=="portrait" else None
                if cache_key is not None and cache_key in portrait_art:
                    asset, preview = portrait_art[cache_key]
                else:
                    renderer=Renderer(d)
                    if cache_key is not None and maximum:
                        # The legacy Noir generator renders Standard first using
                        # the same RNG. Preserve its Max portrait texture.
                        legacy = json.loads((ROOT/"layouts"/(device.touch+".json")).read_text())
                        renderer.render(legacy, False)
                    image,screens=renderer.render(data,maximum,orientation)
                    asset=pdf_asset(image,representation(data,orientation))
                    preview=renderer.preview(image,screens)
                    if cache_key is not None:
                        portrait_art[cache_key] = (asset, preview)
                zip_asset(archive,orientation+".pdf",asset)
                if console=="ds" and orientation=="landscape":
                    title=mode.capitalize()+(" Max" if maximum else " · Standard")
                    ds_previews.append((title,preview))
                elif console=="ds" and device.duo:
                    fold_previews[cache_key] = (fold_preview_title(maximum, mode), preview)
                elif console=="gba":
                    gba_previews[(orientation,maximum)]=(("Max" if maximum else "Standard")+" · "+orientation.capitalize(),preview)
    suffix="Duo" if device.duo else "Mini8"
    if ds_previews: montage(ds_previews,previews/f"Obsidian-DS-{suffix}-Landscape-Preview.png",3)
    if fold_previews:
        montage([fold_previews[k] for k in ((False,False),(False,True),(True,False))],
                previews/"Obsidian-DS-Duo-Fold-Portrait-Preview.png",3)
    if gba_previews:
        ordered=[gba_previews[(ori,max_)] for ori in ("portrait","landscape") for max_ in (False,True)]
        montage(ordered,previews/f"Obsidian-GBA-{suffix}-Preview.png",2)


if __name__=="__main__":
    # Maintainers can sync inspectable manifests and generate a candidate build.
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=ROOT/"build")
    p.add_argument("--sync-layouts",action="store_true")
    args=p.parse_args()
    for device in DEVICES:
        build_expansion(device,args.output,write_layouts=args.sync_layouts)
