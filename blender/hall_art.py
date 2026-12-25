"""Paint the back wall of the debate hall (seen behind the audience in reverse shots).

  python blender/hall_art.py [out.jpg]

40 m x 15 m of wall at about 100 px per metre: dark acoustic panels with cool LED strips, a row of warm
house lights, a lit control booth with operators at their monitors, a "DEBATE NIGHT" banner, speaker stacks,
exit doors. Everything is generic (no brands, no real people). Used as the colour and glow map of a plane
in render/src/three/Venue.tsx (HallBack).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 4096, 1536
PX = W / 40.0  # pixels per metre
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def m(x: float) -> int:
    return int(round(x * PX))


def wy(y: float) -> int:
    """Wall height (m, from the floor) to image row."""
    return int(round(H - y * PX))


def paint(out: Path) -> None:
    rng = np.random.default_rng(7)
    # base: deep navy, a little lighter near the floor
    t = np.linspace(0, 1, H)[:, None]
    base = (np.array([10, 14, 30]) * (1 - t)[..., None] + np.array([18, 24, 44]) * t[..., None])
    img = np.repeat(base, W, axis=1).astype(np.float32)
    # acoustic panels 1.6 m wide, 3 m tall, each a touch different
    pw, ph = m(1.6), m(3.0)
    for x0 in range(0, W, pw):
        for y0 in range(0, H, ph):
            img[y0:y0 + ph, x0:x0 + pw] *= 0.88 + rng.random() * 0.22
    for x0 in range(0, W, pw):
        img[:, x0:x0 + 3] *= 0.55
    for y0 in range(0, H, ph):
        img[y0:y0 + 3, :] *= 0.6
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    glow = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    g = ImageDraw.Draw(glow)

    # cool LED strips between every fourth panel
    for x0 in range(pw * 2, W, pw * 4):
        d.rectangle([x0 - 3, wy(13.2), x0 + 3, wy(0.4)], fill=(150, 200, 255))
        g.rectangle([x0 - 10, wy(13.2), x0 + 10, wy(0.4)], fill=(40, 90, 200))
    # warm house lights along the top
    for i in range(40):
        cx, cy = m(0.5 + i), wy(13.9)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 226, 170))
        g.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(170, 110, 40))

    # control booth: a long lit window above the balcony
    bx0, bx1, by0, by1 = m(13.5), m(26.5), wy(8.6), wy(6.0)
    for yy in range(by0, by1):
        k = (yy - by0) / max(1, by1 - by0)
        col = (int(120 + 70 * k), int(80 + 45 * k), int(40 + 20 * k))
        d.line([bx0, yy, bx1, yy], fill=col)
    g.rectangle([bx0 - 20, by0 - 20, bx1 + 20, by1 + 20], fill=(90, 55, 20))
    # monitors (blue screens) and operators (dark heads and shoulders) behind the glass
    for i, xm in enumerate(np.linspace(14.2, 25.8, 9)):
        cx = m(float(xm))
        d.rectangle([cx - 40, wy(7.35), cx + 40, wy(6.85)], fill=(60, 120, 220))
        d.rectangle([cx - 36, wy(7.31), cx + 36, wy(6.89)], fill=(90 + 10 * (i % 3), 160, 255))
        if i % 2 == 0:
            hx = cx + 55
            d.ellipse([hx - 22, wy(7.05) - 22, hx + 22, wy(7.05) + 22], fill=(16, 12, 14))
            d.rounded_rectangle([hx - 45, wy(6.75), hx + 45, by1], radius=20, fill=(16, 12, 14))
    for xm in np.linspace(13.5, 26.5, 7):  # window mullions
        d.rectangle([m(float(xm)) - 5, by0, m(float(xm)) + 5, by1], fill=(14, 16, 24))
    d.rectangle([bx0 - 12, by0 - 12, bx1 + 12, by0], fill=(30, 34, 48))
    d.rectangle([bx0 - 12, by1, bx1 + 12, by1 + 14], fill=(30, 34, 48))

    # banner: DEBATE NIGHT, red and white bands with stars on navy
    nx0, nx1, ny0, ny1 = m(11.0), m(29.0), wy(11.9), wy(9.4)
    d.rectangle([nx0, ny0, nx1, ny1], fill=(16, 28, 70))
    d.rectangle([nx0, ny1 - 34, nx1, ny1 - 16], fill=(200, 30, 45))
    d.rectangle([nx0, ny1 - 16, nx1, ny1], fill=(240, 240, 245))
    d.rectangle([nx0, ny0, nx1, ny0 + 14], fill=(200, 30, 45))
    font = ImageFont.truetype(FONT, 150)
    text = "DEBATE NIGHT"
    tw = d.textlength(text, font=font)
    d.text(((nx0 + nx1 - tw) / 2, ny0 + 38), text, font=font, fill=(250, 250, 255))
    for side in (-1, 1):
        for k in range(3):
            cx = (nx0 + nx1) / 2 + side * (tw / 2 + 90 + k * 95)
            cy = ny0 + 125
            pts = []
            for a in range(10):
                r = 38 if a % 2 == 0 else 16
                ang = -np.pi / 2 + a * np.pi / 5
                pts.append((cx + r * np.cos(ang), cy + r * np.sin(ang)))
            d.polygon(pts, fill=(250, 250, 255))
    g.rectangle([nx0, ny0, nx1, ny1], fill=(40, 40, 70))

    # speaker stacks hanging either side of the banner
    for cx in (m(7.0), m(33.0)):
        for k in range(4):
            y0 = wy(12.6 - k * 1.1)
            d.rectangle([cx - 70, y0, cx + 70, y0 + m(1.0)], fill=(12, 12, 16))
            for j in range(3):
                d.rectangle([cx - 58, y0 + 10 + j * 30, cx + 58, y0 + 22 + j * 30], fill=(26, 26, 32))

    # exit doors at the far ends, below glowing green signs
    sf = ImageFont.truetype(FONT, 46)
    for cx in (m(2.4), m(37.6)):
        d.rectangle([cx - 80, wy(2.3), cx + 80, wy(0)], fill=(20, 22, 30))
        d.rectangle([cx - 4, wy(2.3), cx + 4, wy(0)], fill=(10, 10, 14))
        d.rectangle([cx - 70, wy(2.95), cx + 70, wy(2.5)], fill=(30, 190, 90))
        ew = d.textlength("EXIT", font=sf)
        d.text((cx - ew / 2, wy(2.95) + 2), "EXIT", font=sf, fill=(235, 255, 240))
        g.rectangle([cx - 110, wy(3.2), cx + 110, wy(2.3)], fill=(10, 120, 50))

    # glow: blurred at quarter size, added on top
    small = glow.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    halo = np.asarray(small.resize((W, H), Image.BILINEAR), dtype=np.uint16)
    out_px = np.clip(np.asarray(im, dtype=np.uint16) + halo, 0, 255).astype(np.uint8)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_px).save(out, quality=88)
    print("wrote", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    paint(Path(sys.argv[1] if len(sys.argv) > 1 else "render/public/models/tex/hall-back.jpg"))
