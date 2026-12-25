"""Paint the debate venue's LED wall (used by blender/stage.py): a deep blue studio graphic with a glowing,
dead-flat sound line across the middle (the debate is ninety minutes of silence) and a LIVE bug.
Original artwork, no logos or real emblems.

  python blender/screen_art.py [out.jpg]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2048, 1024
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def paint(out: Path) -> None:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    # radial navy-to-indigo glow, brighter behind the line
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.52) / (H * 0.75)) ** 2)
    k = np.clip(1 - r, 0, 1) ** 1.6
    base = np.stack([8 + 40 * k, 14 + 60 * k, 44 + 120 * k], -1)
    # faint perspective floor grid in the lower half
    gy = (y - H * 0.55) / (H * 0.45)
    grid = np.zeros_like(x)
    below = gy > 0
    zz = 1 / np.maximum(gy, 1e-3)
    grid[below] = ((np.abs(((x[below] - W / 2) * zz[below] / 260) % 1 - 0.5) > 0.47)
                   | (np.abs((zz[below] * 1.6) % 1 - 0.5) > 0.46)).astype(np.float32) * np.clip(gy[below] * 1.4, 0, 1)
    base += grid[..., None] * np.array([30, 60, 110]) * 0.55
    # soft diagonal light streaks
    for cx, w, a in ((0.22, 90, 26), (0.38, 40, 18), (0.71, 120, 22), (0.86, 50, 16)):
        d = np.abs((x - W * cx) - (y - H / 2) * 0.55)
        base += (np.exp(-(d / w) ** 2) * a)[..., None] * np.array([0.8, 0.9, 1.0])
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    # the flat sound line: a thin bright core with a wide glow, tiny ticks at the ends
    glow = Image.new("RGB", (W, H), 0)
    g = ImageDraw.Draw(glow)
    ymid = int(H * 0.5)
    g.line([(160, ymid), (W - 160, ymid)], fill=(90, 220, 255), width=26)
    for x0 in (160, W - 160):
        g.line([(x0, ymid - 40), (x0, ymid + 40)], fill=(90, 220, 255), width=14)
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    img = Image.fromarray(np.clip(np.asarray(img, np.int16) + np.asarray(glow, np.int16) * 1.3, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.line([(160, ymid), (W - 160, ymid)], fill=(235, 252, 255), width=7)
    # LIVE bug, top left
    f = ImageFont.truetype(FONT, 64)
    d.rounded_rectangle([96, 80, 392, 176], radius=18, fill=(214, 38, 58))
    d.ellipse([124, 110, 160, 146], fill=(255, 255, 255))
    d.text((180, 128), "LIVE", font=f, fill=(255, 255, 255), anchor="lm")
    img.save(out, quality=90)
    print("wrote", out)


if __name__ == "__main__":
    paint(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "art" / "debate-screen.jpg")
