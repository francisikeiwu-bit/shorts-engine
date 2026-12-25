"""Paint the city seen through the interview office's window (render/src/three/Scene.tsx, OfficeView).

  python blender/window_art.py [out.jpg]

A 5 m x 2 m daytime view: sky with soft clouds, three layers of towers (hazy far, mid, near) with lit
window grids, rooftop details, and the window's mullions and a blind along the top. Generic buildings,
no signs or logos.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2048, 820


def paint(out: Path) -> None:
    rng = np.random.default_rng(11)
    t = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([120, 175, 230]) * (1 - t) + np.array([205, 228, 245]) * t
    img = Image.fromarray(np.repeat(sky, W, axis=1).astype(np.uint8))
    # soft clouds, drawn at quarter size and blurred
    cl = Image.new("L", (W // 4, H // 4))
    cd = ImageDraw.Draw(cl)
    for _ in range(14):
        cx, cy = rng.uniform(0, W // 4), rng.uniform(5, H // 4 * 0.45)
        for _ in range(6):
            r = rng.uniform(8, 22)
            ox, oy = rng.uniform(-30, 30), rng.uniform(-6, 6)
            cd.ellipse([cx + ox - r * 1.6, cy + oy - r, cx + ox + r * 1.6, cy + oy + r], fill=200)
    cl = cl.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    img = Image.composite(Image.new("RGB", (W, H), (250, 252, 255)), img, cl)
    d = ImageDraw.Draw(img)

    def tower(x0, w, top, col, win, lit, depth):
        d.rectangle([x0, top, x0 + w, H], fill=col)
        # a lighter sunlit edge and rooftop kit
        d.rectangle([x0, top, x0 + max(3, w // 12), H], fill=tuple(min(255, c + 18) for c in col))
        if rng.random() < 0.6:
            d.rectangle([x0 + w * 0.3, top - 14 - depth * 6, x0 + w * 0.5, top], fill=tuple(c - 10 for c in col))
        if rng.random() < 0.3:
            d.line([x0 + w * 0.7, top, x0 + w * 0.7, top - 40 - depth * 10], fill=tuple(c - 20 for c in col), width=3)
        gx, gy = win
        for yy in range(int(top + gy), H - 6, int(gy * 1.8)):
            for xx in range(int(x0 + gx), int(x0 + w - gx), int(gx * 2.2)):
                c = lit if rng.random() < 0.25 else tuple(max(0, v - 25) for v in col)
                d.rectangle([xx, yy, xx + gx, yy + gy * 0.9], fill=c)

    x = -40
    while x < W:  # far, hazy
        w = int(rng.uniform(90, 170))
        tower(x, w, int(rng.uniform(H * 0.18, H * 0.42)), (150, 170, 195), (8, 10), (190, 205, 220), 0)
        x += w + int(rng.uniform(-10, 20))
    x = -60
    while x < W:  # mid
        w = int(rng.uniform(140, 240))
        tower(x, w, int(rng.uniform(H * 0.32, H * 0.55)), (105, 122, 150), (12, 14), (230, 220, 170), 1)
        x += w + int(rng.uniform(30, 90))
    x = -80
    while x < W:  # near
        w = int(rng.uniform(220, 360))
        tower(x, w, int(rng.uniform(H * 0.5, H * 0.7)), (70, 82, 104), (18, 20), (250, 230, 160), 2)
        x += w + int(rng.uniform(120, 260))

    # window frame: mullions and a half-open blind at the top
    for mx in (W // 3, 2 * W // 3):
        d.rectangle([mx - 9, 0, mx + 9, H], fill=(236, 238, 240))
    d.rectangle([0, 0, W, 70], fill=(228, 224, 214))
    for k in range(0, 70, 10):
        d.line([0, k, W, k], fill=(205, 200, 190), width=2)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=88)
    print("wrote", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    paint(Path(sys.argv[1] if len(sys.argv) > 1 else "render/public/models/tex/office-view.jpg"))
