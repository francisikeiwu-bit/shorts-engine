"""Draws the avatars' face decals and clothing textures (PIL + numpy). Run before blender/avatar.py.

  python blender/textures.py [out_dir]     -> render/public/models/tex/{faces,outfits}/*.png

Style: block-game story animation. Faces are bold 2D cartoon decals with thick outlines; clothes are
painted like shirt/pants templates (hoodie pockets and drawstrings, varsity stripes, denim stitching,
jean seams and creases) with a fabric grain so they read as cloth under light.

Clothing atlases are 3 x 2 cells: [front, back, top] over [left, right, bottom] (see avatar.py box_uv).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 2  # supersampling for smooth edges
INK = (22, 18, 20, 255)


def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


# ---------------------------------------------------------------- faces
def face(kind: str, size: int = 512) -> Image.Image:
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = int(S * 0.028)
    cx = S / 2
    ey = S * 0.40          # eye line
    ex = S * 0.20          # eye offset from centre
    my = S * 0.70          # mouth line

    def eye_open(x, y, rx, ry, look=(0.0, 0.0), pupil=0.45, lid=None):
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 255), outline=INK, width=lw)
        pr = min(rx, ry) * pupil
        px, py = x + look[0] * rx * 0.35, y + look[1] * ry * 0.3
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK)
        hr = pr * 0.35
        d.ellipse((px - pr * 0.35 - hr, py - pr * 0.4 - hr, px - pr * 0.35 + hr, py - pr * 0.4 + hr), fill=(255, 255, 255, 255))
        if lid:  # heavy upper lid (smug / tired)
            d.chord((x - rx - lw, y - ry - lw, x + rx + lw, y + ry + lw), 180, 360, fill=(0, 0, 0, 0))
            d.rectangle((x - rx - lw, y - ry - lw, x + rx + lw, y - ry * lid), fill=(0, 0, 0, 0))
            d.line((x - rx, y - ry * lid, x + rx, y - ry * lid), fill=INK, width=lw)

    def dot_eye(x, y, r):
        d.ellipse((x - r * 0.75, y - r, x + r * 0.75, y + r), fill=INK)
        d.ellipse((x - r * 0.35, y - r * 0.6, x + r * 0.05, y - r * 0.15), fill=(255, 255, 255, 255))

    def brow(x, y, w, tilt, thick=1.0):
        dx, dy = w / 2 * math.cos(tilt), w / 2 * math.sin(tilt)
        d.line((x - dx, y + dy, x + dx, y - dy), fill=INK, width=int(lw * 1.5 * thick))

    def arc(box, a0, a1, width=None):
        d.arc(box, a0, a1, fill=INK, width=width or int(lw * 1.2))

    def open_mouth(box, a0=0, a1=180, tongue=True):
        d.chord(box, a0, a1, fill=(140, 24, 34, 255), outline=INK, width=lw)
        x0, y0, x1, y1 = box
        if tongue:
            tw = (x1 - x0) * 0.32
            d.chord((cx - tw, y0 + (y1 - y0) * 0.55, cx + tw, y1 + (y1 - y0) * 0.1), 180, 360, fill=(236, 110, 120, 255))
            d.chord(box, a0, a1, outline=INK, width=lw)
        # teeth strip along the top edge
        if a0 == 0 and a1 == 180:
            d.rectangle((x0 + lw * 2, (y0 + y1) / 2 - lw * 0.2, x1 - lw * 2, (y0 + y1) / 2 + lw * 1.6), fill=(255, 255, 255, 255))
            d.line((x0 + lw, (y0 + y1) / 2, x1 - lw, (y0 + y1) / 2), fill=INK, width=lw)

    if kind == "neutral":
        dot_eye(cx - ex, ey, S * 0.06)
        dot_eye(cx + ex, ey, S * 0.06)
        brow(cx - ex, ey - S * 0.12, S * 0.14, 0.0)
        brow(cx + ex, ey - S * 0.12, S * 0.14, 0.0)
        arc((cx - S * 0.12, my - S * 0.08, cx + S * 0.12, my + S * 0.04), 20, 160)
    elif kind == "smile":
        dot_eye(cx - ex, ey, S * 0.065)
        dot_eye(cx + ex, ey, S * 0.065)
        brow(cx - ex, ey - S * 0.13, S * 0.14, 0.12)
        brow(cx + ex, ey - S * 0.13, S * 0.14, -0.12)
        open_mouth((cx - S * 0.17, my - S * 0.12, cx + S * 0.17, my + S * 0.14))
    elif kind == "happy":  # ^ ^ eyes, big open laugh
        for sx in (-1, 1):
            arc((cx + sx * ex - S * 0.08, ey - S * 0.06, cx + sx * ex + S * 0.08, ey + S * 0.1), 200, 340, int(lw * 1.6))
        open_mouth((cx - S * 0.2, my - S * 0.14, cx + S * 0.2, my + S * 0.18))
        for sx in (-1, 1):
            d.ellipse((cx + sx * S * 0.33 - S * 0.06, my - S * 0.12, cx + sx * S * 0.33 + S * 0.06, my - S * 0.06), fill=(255, 120, 130, 140))
    elif kind == "shock":
        eye_open(cx - ex, ey, S * 0.12, S * 0.13, (0.1, 0.0), 0.32)
        eye_open(cx + ex, ey, S * 0.12, S * 0.13, (-0.1, 0.0), 0.32)
        brow(cx - ex, ey - S * 0.21, S * 0.15, -0.25)
        brow(cx + ex, ey - S * 0.21, S * 0.15, 0.25)
        d.polygon([(cx - S * 0.09, my + S * 0.10), (cx, my - S * 0.08), (cx + S * 0.09, my + S * 0.10)], fill=(140, 24, 34, 255), outline=INK)
        d.line([(cx - S * 0.09, my + S * 0.10), (cx, my - S * 0.08), (cx + S * 0.09, my + S * 0.10), (cx - S * 0.09, my + S * 0.10)], fill=INK, width=lw, joint="curve")
        d.chord((cx - S * 0.05, my + S * 0.02, cx + S * 0.05, my + S * 0.12), 180, 360, fill=(236, 110, 120, 255))
    elif kind == "worried":
        eye_open(cx - ex, ey + S * 0.02, S * 0.085, S * 0.1, (0, 0.3), 0.42)
        eye_open(cx + ex, ey + S * 0.02, S * 0.085, S * 0.1, (0, 0.3), 0.42)
        brow(cx - ex, ey - S * 0.13, S * 0.16, -0.38)
        brow(cx + ex, ey - S * 0.13, S * 0.16, 0.38)
        arc((cx - S * 0.13, my - S * 0.02, cx + S * 0.13, my + S * 0.14), 200, 340)
    elif kind == "smug":
        for sx in (-1, 1):
            x = cx + sx * ex
            d.ellipse((x - S * 0.1, ey - S * 0.05, x + S * 0.1, ey + S * 0.07), fill=(255, 255, 255, 255), outline=INK, width=lw)
            d.ellipse((x + S * 0.01 - S * 0.04, ey - S * 0.01, x + S * 0.01 + S * 0.04, ey + S * 0.06), fill=INK)
            d.rectangle((x - S * 0.11, ey - S * 0.07, x + S * 0.11, ey + S * 0.005), fill=(0, 0, 0, 0))
            d.line((x - S * 0.11, ey + S * 0.005, x + S * 0.11, ey + S * 0.005), fill=INK, width=int(lw * 1.4))
            brow(x, ey - S * 0.1, S * 0.16, sx * 0.08)
        d.arc((cx - S * 0.2, my - S * 0.16, cx + S * 0.12, my + S * 0.06), 15, 150, fill=INK, width=int(lw * 1.3))
    elif kind == "angry":
        eye_open(cx - ex, ey + S * 0.02, S * 0.09, S * 0.075, (0.2, 0), 0.5)
        eye_open(cx + ex, ey + S * 0.02, S * 0.09, S * 0.075, (-0.2, 0), 0.5)
        brow(cx - ex, ey - S * 0.1, S * 0.18, 0.45, 1.3)
        brow(cx + ex, ey - S * 0.1, S * 0.18, -0.45, 1.3)
        box = (cx - S * 0.16, my - S * 0.07, cx + S * 0.16, my + S * 0.08)
        d.rounded_rectangle(box, radius=S * 0.05, fill=(255, 255, 255, 255), outline=INK, width=lw)
        d.line((box[0], my, box[2], my), fill=INK, width=int(lw * 0.8))
        for k in range(1, 5):
            x = box[0] + (box[2] - box[0]) * k / 5
            d.line((x, box[1], x, box[3]), fill=INK, width=int(lw * 0.7))
    elif kind == "crying":
        for sx in (-1, 1):
            x = cx + sx * ex
            arc((x - S * 0.08, ey - S * 0.02, x + S * 0.08, ey + S * 0.1), 200, 340, int(lw * 1.5))
            d.rounded_rectangle((x - S * 0.035, ey + S * 0.06, x + S * 0.035, ey + S * 0.42), radius=S * 0.03, fill=(120, 190, 255, 230))
            brow(x, ey - S * 0.12, S * 0.15, -sx * 0.35)
        open_mouth((cx - S * 0.15, my - S * 0.04, cx + S * 0.15, my + S * 0.2), 180, 360, tongue=False)
    return im.resize((size, size), Image.LANCZOS)


FACES = ["neutral", "smile", "happy", "shock", "worried", "smug", "angry", "crying"]


# ---------------------------------------------------------------- fabric helpers
def grain(w, h, base, amount=10, seed=0, weave=False):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    img = Image.fromarray(np.uint8(np.clip(128 + n * 40, 0, 255))).filter(ImageFilter.GaussianBlur(0.8))
    n = (np.asarray(img).astype(np.float32) - 128) / 40
    if weave:  # denim twill: diagonal lines
        yy, xx = np.mgrid[0:h, 0:w]
        n += np.sin((xx + yy) * 0.9) * 0.9
    rgb = np.array(base, np.float32)[None, None, :] + n[..., None] * amount
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)), "RGB").convert("RGBA")


CELL = 256  # one face of a box in the atlas


def atlas() -> tuple[Image.Image, dict]:
    im = Image.new("RGBA", (CELL * 3, CELL * 2), (0, 0, 0, 255))
    cells = {"front": (0, 0), "back": (1, 0), "top": (2, 0), "left": (0, 1), "right": (1, 1), "bottom": (2, 1)}
    return im, {k: (x * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL) for k, (x, y) in cells.items()}


def paste_fabric(im, box, base, seed, weave=False, amount=10):
    x0, y0, x1, y1 = box
    im.paste(grain(x1 - x0, y1 - y0, base, amount, seed, weave), (x0, y0))


def stitch(d, pts, color, w=2, dash=6):
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(L / (dash * 2)))
        for i in range(n):
            t0, t1 = i / n, (i + 0.5) / n
            d.line((xa + (xb - xa) * t0, ya + (yb - ya) * t0, xa + (xb - xa) * t1, ya + (yb - ya) * t1), fill=color, width=w)


def edge_shade(im, box, k=0.82, band=18):
    """Darkens the cell edges a little: soft ambient occlusion at the block's corners."""
    x0, y0, x1, y1 = box
    sub = np.asarray(im.crop(box)).astype(np.float32)
    h, w = sub.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    f = k + (1 - k) * np.clip(dist / band, 0, 1)
    sub[..., :3] *= f[..., None]
    im.paste(Image.fromarray(np.uint8(sub)), (x0, y0))


# ---------------------------------------------------------------- tops (torso + sleeve atlases)
def top(kind: str, c1: str, c2: str = "#ffffff", c3: str = "#222222", letter: str = "", seed: int = 0):
    """Returns (torso_atlas, sleeve_atlas). Sleeve atlas: the sleeve block above the hand."""
    base, acc, dark = _hex(c1), _hex(c2), _hex(c3)
    T, cells = atlas()
    A, acells = atlas()
    d, da = ImageDraw.Draw(T), ImageDraw.Draw(A)
    denim = kind == "denim"
    for k, box in cells.items():
        paste_fabric(T, box, base, seed + hash(k) % 97, weave=denim, amount=14 if denim else 9)
    sleeve_col = acc if kind == "varsity" else base
    for k, box in acells.items():
        paste_fabric(A, box, sleeve_col, seed + 7 + hash(k) % 97, weave=denim, amount=14 if denim else 9)
    fx0, fy0, fx1, fy1 = cells["front"]
    bx0, by0, bx1, by1 = cells["back"]
    W = CELL
    seam = shade(base, 0.72)
    hi = shade(base, 1.15)
    if kind == "hoodie":
        # hood seam V at the neck, drawstrings with metal tips, kangaroo pocket, ribbed hem
        d.line((fx0 + W * 0.3, fy0, fx0 + W * 0.5, fy0 + W * 0.2, fx0 + W * 0.7, fy0), fill=seam, width=5, joint="curve")
        d.line((fx0 + W * 0.3, fy0 + 2, fx0 + W * 0.5, fy0 + W * 0.2 + 2), fill=hi, width=2)
        for sx in (0.43, 0.57):
            d.line((fx0 + W * sx, fy0 + W * 0.12, fx0 + W * (sx + (sx - 0.5) * 0.3), fy0 + W * 0.42), fill=(240, 240, 240), width=5)
            x, y = fx0 + W * (sx + (sx - 0.5) * 0.3), fy0 + W * 0.42
            d.rectangle((x - 3, y, x + 3, y + 12), fill=(200, 200, 205))
        p = [(fx0 + W * 0.22, fy0 + W * 0.88), (fx0 + W * 0.3, fy0 + W * 0.6), (fx0 + W * 0.7, fy0 + W * 0.6), (fx0 + W * 0.78, fy0 + W * 0.88)]
        d.line(p, fill=seam, width=5, joint="curve")
        stitch(d, [(p[1][0] + 4, p[1][1] + 6), (p[2][0] - 4, p[2][1] + 6)], hi, 2)
        for box in (cells["front"], cells["back"], cells["left"], cells["right"]):
            x0, y0, x1, y1 = box
            d.rectangle((x0, y1 - W * 0.1, x1, y1), fill=shade(base, 0.85))
            for i in range(0, W, 8):
                d.line((x0 + i, y1 - W * 0.1, x0 + i, y1), fill=shade(base, 0.75), width=2)
        d.chord((bx0 + W * 0.2, by0 - W * 0.25, bx1 - W * 0.2, by0 + W * 0.35), 0, 180, fill=shade(base, 0.9), outline=seam, width=4)
    elif kind == "varsity":
        # coloured body, white sleeves, striped cuffs/hem/collar, snap buttons, chest letter, dark tee inside
        d.rectangle((fx0 + W * 0.42, fy0, fx0 + W * 0.58, fy1), fill=dark)
        d.line((fx0 + W * 0.42, fy0, fx0 + W * 0.42, fy1), fill=shade(base, 0.6), width=3)
        d.line((fx0 + W * 0.58, fy0, fx0 + W * 0.58, fy1), fill=shade(base, 0.6), width=3)
        for i in range(6):
            y = fy0 + W * (0.12 + i * 0.13)
            d.ellipse((fx0 + W * 0.36 - 5, y - 5, fx0 + W * 0.36 + 5, y + 5), fill=(245, 245, 245), outline=(160, 160, 160))
        for box in (cells["front"], cells["back"], cells["left"], cells["right"]):
            x0, y0, x1, y1 = box
            d.rectangle((x0, y1 - W * 0.13, x1, y1), fill=base)
            for j, col in enumerate((acc, base, acc)):
                d.rectangle((x0, y1 - W * (0.11 - j * 0.035), x1, y1 - W * (0.085 - j * 0.035)), fill=col)
        if letter:
            from PIL import ImageFont
            try:
                f = ImageFont.truetype("DejaVuSerif-Bold.ttf", int(W * 0.24))
            except OSError:
                f = ImageFont.load_default()
            d.text((fx0 + W * 0.74, fy0 + W * 0.36), letter, fill=acc, font=f, anchor="mm", stroke_width=3, stroke_fill=shade(acc, 0.7))
    elif kind == "denim":
        d.rectangle((fx0 + W * 0.38, fy0, fx0 + W * 0.62, fy1), fill=_hex(c2))           # white tee inside
        for sx in (0.38, 0.62):
            stitch(d, [(fx0 + W * sx, fy0), (fx0 + W * sx, fy1)], (225, 170, 90), 2)
            d.line((fx0 + W * sx, fy0, fx0 + W * sx, fy1), fill=shade(base, 0.6), width=3)
        for x in (0.1, 0.66):  # chest pockets with flaps
            bx = fx0 + W * x
            d.rectangle((bx, fy0 + W * 0.25, bx + W * 0.24, fy0 + W * 0.45), outline=shade(base, 0.65), width=3)
            stitch(d, [(bx + 4, fy0 + W * 0.25 + 6), (bx + W * 0.24 - 4, fy0 + W * 0.25 + 6)], (225, 170, 90), 2)
        for box in cells.values():
            x0, y0, x1, y1 = box
            stitch(d, [(x0 + 6, y1 - 14), (x1 - 6, y1 - 14)], (225, 170, 90), 2)
    elif kind == "tee":
        # crew neck rib, printed graphic
        d.chord((fx0 + W * 0.32, fy0 - W * 0.14, fx0 + W * 0.68, fy0 + W * 0.12), 0, 180, fill=shade(base, 0.8), outline=seam, width=4)
        g = _hex(c2)
        cxg, cyg = fx0 + W * 0.5, fy0 + W * 0.5
        if seed % 3 == 0:  # star
            pts = [(cxg + math.cos(a) * r, cyg + math.sin(a) * r) for i in range(10) for a, r in [(-math.pi / 2 + i * math.pi / 5, W * (0.18 if i % 2 == 0 else 0.08))]]
            d.polygon(pts, fill=g, outline=shade(g, 0.7))
        elif seed % 3 == 1:  # stripes
            for i in range(3):
                d.rectangle((fx0, cyg - W * 0.1 + i * W * 0.08, fx1, cyg - W * 0.07 + i * W * 0.08), fill=g)
        else:  # ring logo
            d.ellipse((cxg - W * 0.16, cyg - W * 0.16, cxg + W * 0.16, cyg + W * 0.16), outline=g, width=12)
    elif kind == "shirt":
        # collar, button placket, tie
        d.polygon([(fx0 + W * 0.3, fy0), (fx0 + W * 0.5, fy0 + W * 0.14), (fx0 + W * 0.42, fy0 + W * 0.22)], fill=(250, 250, 250), outline=seam)
        d.polygon([(fx0 + W * 0.7, fy0), (fx0 + W * 0.5, fy0 + W * 0.14), (fx0 + W * 0.58, fy0 + W * 0.22)], fill=(250, 250, 250), outline=seam)
        d.polygon([(fx0 + W * 0.46, fy0 + W * 0.14), (fx0 + W * 0.54, fy0 + W * 0.14), (fx0 + W * 0.57, fy0 + W * 0.7), (fx0 + W * 0.5, fy0 + W * 0.78), (fx0 + W * 0.43, fy0 + W * 0.7)], fill=dark)
        for i in range(5):
            y = fy0 + W * (0.3 + i * 0.14)
            d.ellipse((fx0 + W * 0.62 - 4, y - 4, fx0 + W * 0.62 + 4, y + 4), fill=(240, 240, 240))
    for box in cells.values():
        edge_shade(T, box)
    # sleeves: cuff band at the bottom (varsity stripes / hoodie rib / denim stitching)
    for k, box in acells.items():
        x0, y0, x1, y1 = box
        if kind == "varsity":
            for j, col in enumerate((base, acc, base)):
                da.rectangle((x0, y1 - W * (0.14 - j * 0.045), x1, y1 - W * (0.1 - j * 0.045)), fill=col)
        elif kind == "hoodie":
            da.rectangle((x0, y1 - W * 0.1, x1, y1), fill=shade(base, 0.85))
            for i in range(0, W, 8):
                da.line((x0 + i, y1 - W * 0.1, x0 + i, y1), fill=shade(base, 0.75), width=2)
        elif kind == "denim":
            stitch(da, [(x0 + 6, y1 - 16), (x1 - 6, y1 - 16)], (225, 170, 90), 2)
            da.line((x0 + W * 0.5, y0, x0 + W * 0.5, y1), fill=shade(base, 0.7), width=2)
        elif kind == "tee":
            da.rectangle((x0, y1 - W * 0.06, x1, y1), fill=shade(base, 0.82))
        edge_shade(A, box)
    return T, A


def pants(kind: str, c1: str, c2: str = "#ffffff", seed: int = 0):
    base = _hex(c1)
    P, cells = atlas()
    d = ImageDraw.Draw(P)
    jeans = kind == "jeans"
    for k, box in cells.items():
        paste_fabric(P, box, base, seed + hash(k) % 89, weave=jeans, amount=15 if jeans else 8)
    W = CELL
    for k, box in cells.items():
        x0, y0, x1, y1 = box
        if k in ("front", "back", "left", "right"):
            # knee creases and a lighter worn patch on jeans
            for j in range(3):
                y = y0 + W * (0.5 + j * 0.05)
                d.arc((x0 + W * 0.15, y - 10, x1 - W * 0.15, y + 10), 200, 340, fill=shade(base, 0.75), width=3)
            if jeans:
                fade = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
                fd = ImageDraw.Draw(fade)
                fd.ellipse((W * 0.2, W * 0.25, W * 0.8, W * 0.7), fill=(255, 255, 255, 38))
                P.alpha_composite(fade.filter(ImageFilter.GaussianBlur(18)), (x0, y0))
                stitch(d, [(x0 + W * 0.08, y0), (x0 + W * 0.08, y1)], (225, 170, 90), 2)
                stitch(d, [(x1 - W * 0.08, y0), (x1 - W * 0.08, y1)], (225, 170, 90), 2)
                d.rectangle((x0, y1 - W * 0.07, x1, y1), fill=shade(base, 0.85))   # turned-up hem
            if kind == "joggers":
                if k in ("left", "right"):
                    d.rectangle((x0 + W * 0.42, y0, x0 + W * 0.58, y1), fill=_hex(c2))
                d.rectangle((x0, y1 - W * 0.1, x1, y1), fill=shade(base, 0.82))
            if k == "front" and kind != "shorts":
                d.line((x0 + W * 0.12, y0, x0 + W * 0.3, y0 + W * 0.2), fill=shade(base, 0.65), width=3)  # pocket
        if k == "top" and jeans:
            d.rectangle((x0, y0, x1, y0 + W * 0.15), fill=shade(base, 0.8))
        edge_shade(P, box)
    return P


# Outfits: (name, top kind, colours..., pants kind, pants colour)
OUTFITS = [
    ("varsity_red", "varsity", "#d7263d", "#f4f4f4", "#1d1d1f", "L", "jeans", "#26304a"),
    ("hoodie_orange", "hoodie", "#f26b1d", "", "", "", "jeans", "#2d4a7a"),
    ("hoodie_grey", "hoodie", "#6f7078", "", "", "", "joggers", "#2b2b30"),
    ("denim_white", "denim", "#4f7fbf", "#f2f2f2", "", "", "joggers", "#9aa0a6"),
    ("tee_blue_star", "tee", "#2f6fdb", "#ffd23f", "", "", "jeans", "#1f2a44"),
    ("tee_green_stripe", "tee", "#3aa05a", "#f4f4f4", "", "", "jeans", "#384e77"),
    ("hoodie_purple", "hoodie", "#7b4bc4", "", "", "", "jeans", "#22263a"),
    ("varsity_navy", "varsity", "#1e3a73", "#f2c14e", "#f4f4f4", "R", "joggers", "#30343c"),
    ("tee_yellow_ring", "tee", "#f6c445", "#e63946", "", "", "jeans", "#2d4a7a"),
    ("shirt_white_tie", "shirt", "#eef1f5", "", "#b0263a", "", "trousers", "#2e3440"),
    ("hoodie_teal", "hoodie", "#1f9e95", "", "", "", "joggers", "#24262b"),
    ("tee_pink_star", "tee", "#ee6fa0", "#ffffff", "", "", "jeans", "#3a4a6b"),
]


def build(out_dir: Path):
    (out_dir / "faces").mkdir(parents=True, exist_ok=True)
    (out_dir / "outfits").mkdir(parents=True, exist_ok=True)
    for k in FACES:
        face(k).save(out_dir / "faces" / f"{k}.png")
    for i, (name, tk, c1, c2, c3, letter, pk, pc) in enumerate(OUTFITS):
        T, A = top(tk, c1, c2 or "#ffffff", c3 or "#222222", letter, seed=i * 13 + 1)
        T.convert("RGB").save(out_dir / "outfits" / f"{name}-torso.png")
        A.convert("RGB").save(out_dir / "outfits" / f"{name}-sleeve.png")
        pants(pk, pc, "#f4f4f4", seed=i * 7 + 3).convert("RGB").save(out_dir / "outfits" / f"{name}-pants.png")
    print("textures:", len(FACES), "faces,", len(OUTFITS), "outfits ->", out_dir)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "render" / "public" / "models" / "tex"
    build(out)
