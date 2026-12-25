"""Paint real-world logos and brand ads out of the street set's textures, in the GLB itself.

  python blender/scrub_logos.py [render/public/models/set-street.glb]

The City Props pack ships with real branding: a US postal mailbox (USPS eagle and lettering), a dumpster
with a waste company's logo and phone number, and bus-shelter ads for real brands (a debt-relief firm, an
energy drink, a payments company). The channel never shows real logos, so this replaces them:
  - the mailbox becomes plain navy;
  - the dumpster sign becomes a generic "CITY WASTE SERVICES" sign;
  - the three ads become made-up posters (a soda, the city bus, and a "WHAT IF?" channel teaser).
The bus schedule stays (generic). The pack's sources are not kept in the repo, so blender/street.py can't be
rebuilt here; run this on its output after any rebuild. It is idempotent.

The pack stores these textures upside down (higher on the model = lower in the image), so posters are
painted upright and flipped before they go in.
"""
from __future__ import annotations

import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_REG = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

# poster areas on the bus shelter's sign texture (1024 px), from its UV islands: x0, y0, x1, y1
POSTERS = {
    "soda": (27, 5, 416, 538),
    "bus": (517, 5, 906, 538),
    "whatif": (490, 562, 840, 1019),
}
WASTE_SIGN = (150, 668, 452, 846)  # the dumpster's company sign


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(FONT if bold else FONT_REG, size)
    except OSError:
        return ImageFont.truetype(FONT, size)


def centred(d: ImageDraw.ImageDraw, y: float, text: str, f, fill, w: int) -> None:
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def vgrad(w: int, h: int, top, bottom) -> Image.Image:
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top)[None, None, :] * (1 - t) + np.array(bottom)[None, None, :] * t
    return Image.fromarray(np.repeat(a, w, axis=1).astype(np.uint8))


def poster_soda(w: int, h: int) -> Image.Image:
    im = vgrad(w, h, (255, 170, 40), (200, 60, 20))
    d = ImageDraw.Draw(im)
    # rays behind a plain can
    cx, cy = w / 2, h * 0.42
    for k in range(18):
        a = k * np.pi / 9
        d.polygon([(cx, cy), (cx + np.cos(a) * w, cy + np.sin(a) * w), (cx + np.cos(a + 0.12) * w, cy + np.sin(a + 0.12) * w)], fill=(255, 196, 90))
    cw, ch = w * 0.3, h * 0.42
    x0, y0 = cx - cw / 2, cy - ch / 2
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=18, fill=(245, 245, 250))
    d.rectangle([x0, y0 + ch * 0.22, x0 + cw, y0 + ch * 0.78], fill=(255, 120, 20))
    d.ellipse([x0 + cw * 0.2, y0 + ch * 0.32, x0 + cw * 0.8, y0 + ch * 0.68], fill=(255, 235, 120))
    centred(d, y0 + ch * 0.42, "FIZZ", font(int(cw * 0.22)), (200, 60, 20), w)
    centred(d, h * 0.72, "ORANGE FIZZ", font(int(w * 0.13)), (255, 255, 255), w)
    centred(d, h * 0.83, "Tastes like it sounds.", font(int(w * 0.06), bold=False), (255, 240, 220), w)
    return im


def poster_bus(w: int, h: int) -> Image.Image:
    im = vgrad(w, h, (20, 120, 200), (10, 60, 130))
    d = ImageDraw.Draw(im)
    centred(d, h * 0.08, "RIDE THE", font(int(w * 0.1)), (255, 255, 255), w)
    centred(d, h * 0.16, "18", font(int(w * 0.42)), (255, 210, 60), w)
    # a simple bus pictogram
    bx0, by0, bx1, by1 = w * 0.18, h * 0.56, w * 0.82, h * 0.74
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=24, fill=(255, 255, 255))
    for k in range(4):
        wx = bx0 + 18 + k * (bx1 - bx0 - 36) / 4
        d.rounded_rectangle([wx + 6, by0 + 16, wx + (bx1 - bx0 - 36) / 4 - 6, by0 + (by1 - by0) * 0.5], radius=8, fill=(20, 110, 190))
    for x in (bx0 + (bx1 - bx0) * 0.22, bx0 + (bx1 - bx0) * 0.78):
        d.ellipse([x - 26, by1 - 26, x + 26, by1 + 26], fill=(30, 30, 40))
        d.ellipse([x - 11, by1 - 11, x + 11, by1 + 11], fill=(200, 200, 210))
    centred(d, h * 0.82, "Downtown in 12 minutes", font(int(w * 0.065), bold=False), (255, 255, 255), w)
    return im


def poster_whatif(w: int, h: int) -> Image.Image:
    im = vgrad(w, h, (16, 18, 40), (60, 20, 70))
    d = ImageDraw.Draw(im)
    # a soft glowing ring behind the question
    glow = Image.new("RGB", (w, h))
    g = ImageDraw.Draw(glow)
    g.ellipse([w * 0.1, h * 0.12, w * 0.9, h * 0.62], outline=(120, 200, 255), width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    im = Image.fromarray(np.clip(np.asarray(im, dtype=np.uint16) + np.asarray(glow, dtype=np.uint16), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.ellipse([w * 0.1, h * 0.12, w * 0.9, h * 0.62], outline=(200, 235, 255), width=4)
    centred(d, h * 0.2, "?", font(int(h * 0.36)), (255, 255, 255), w)
    centred(d, h * 0.68, "WHAT IF?", font(int(w * 0.17)), (255, 214, 90), w)
    centred(d, h * 0.8, "everything were different", font(int(w * 0.062), bold=False), (225, 225, 245), w)
    return im


def sign_waste(w: int, h: int) -> Image.Image:
    im = Image.new("RGB", (w, h), (236, 238, 232))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=(30, 70, 40), width=6)
    centred(d, h * 0.18, "CITY WASTE", font(int(h * 0.26)), (30, 90, 50), w)
    centred(d, h * 0.56, "SERVICES", font(int(h * 0.2), bold=False), (30, 90, 50), w)
    return im


def paste_flipped(tex: Image.Image, art: Image.Image, box: tuple[int, int, int, int], bleed: int = 4) -> None:
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - bleed), max(0, y0 - bleed)
    x1, y1 = min(tex.width, x1 + bleed), min(tex.height, y1 + bleed)
    tex.paste(art.resize((x1 - x0, y1 - y0), Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM), (x0, y0))


def fix_sign(tex: Image.Image) -> Image.Image:
    makers = {"soda": poster_soda, "bus": poster_bus, "whatif": poster_whatif}
    for name, box in POSTERS.items():
        w, h = box[2] - box[0], box[3] - box[1]
        paste_flipped(tex, makers[name](w * 2, h * 2), box)
    return tex


def fix_postbox(tex: Image.Image) -> Image.Image:
    a = np.asarray(tex.convert("RGB")).astype(np.int16)
    navy = np.median(a.reshape(-1, 3), axis=0)
    lum = a.mean(axis=2)
    logo = (lum > navy.mean() + 35) | ((a[..., 0] > a[..., 2] + 20) & (a[..., 0] > 90))
    logo = np.asarray(Image.fromarray((logo * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    rng = np.random.default_rng(3)
    fill = navy[None, :] + rng.normal(0, 3, (int(logo.sum()), 3))
    a[logo] = np.clip(fill, 0, 255).astype(np.int16)
    return Image.fromarray(a.astype(np.uint8))


def fix_dumpster(tex: Image.Image) -> Image.Image:
    x0, y0, x1, y1 = WASTE_SIGN
    paste_flipped(tex, sign_waste((x1 - x0) * 2, (y1 - y0) * 2), WASTE_SIGN, bleed=0)
    return tex


FIXES = {
    "Sign_shader_baseColor": fix_sign,
    "PostBox_shader_baseColor": fix_postbox,
    "Dumpster_shader_baseColor": fix_dumpster,
}


def scrub(path: Path) -> None:
    raw = path.read_bytes()
    jlen = struct.unpack("<I", raw[12:16])[0]
    g = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack("<I", raw[off:off + 4])[0]
    bin_ = raw[off + 8: off + 8 + blen]
    views = [bin_[v.get("byteOffset", 0): v.get("byteOffset", 0) + v["byteLength"]] for v in g["bufferViews"]]
    done = []
    for im in g["images"]:
        fix = FIXES.get(im.get("name", ""))
        if not fix:
            continue
        tex = Image.open(io.BytesIO(views[im["bufferView"]])).convert("RGB")
        out = io.BytesIO()
        fix(tex).save(out, format="PNG")
        views[im["bufferView"]] = out.getvalue()
        im["mimeType"] = "image/png"
        done.append(im["name"])
    # repack the binary chunk (4-byte aligned views)
    blob = bytearray()
    for v, data in zip(g["bufferViews"], views):
        while len(blob) % 4:
            blob.append(0)
        v["byteOffset"] = len(blob)
        v["byteLength"] = len(data)
        blob += data
    while len(blob) % 4:
        blob.append(0)
    g["buffers"][0]["byteLength"] = len(blob)
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(blob)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<I", len(js)) + b"JSON" + js
                     + struct.pack("<I", len(blob)) + b"BIN\x00" + bytes(blob))
    print("scrubbed", path, done)


if __name__ == "__main__":
    scrub(Path(sys.argv[1] if len(sys.argv) > 1 else "render/public/models/set-street.glb"))
