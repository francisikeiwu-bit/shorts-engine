"""Paint tiling ground textures for the street set (render/src/three/Set.tsx lays them on its flat
pavement and road planes from blender/street.py).

  python blender/ground_art.py [out_dir]

paving.jpg: 4 x 4 square concrete slabs (one tile = 3.6 m), each a slightly different grey, with joints,
grain, a few cracks, stains and gum spots. asphalt.jpg: speckled tarmac (one tile = 6 m) with patch repairs
and hairline cracks. Both tile seamlessly.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 1024


def grain(rng, scale: int, amp: float) -> np.ndarray:
    """Tileable value noise: random grid upsampled with wrap-around."""
    g = rng.normal(0, 1, (S // scale, S // scale)).astype(np.float32)
    im = Image.fromarray(((g - g.min()) / (np.ptp(g) + 1e-6) * 255).astype(np.uint8))
    big = np.tile(np.asarray(im), (3, 3))
    up = Image.fromarray(big).resize((S * 3, S * 3), Image.BICUBIC)
    a = np.asarray(up, dtype=np.float32)[S:2 * S, S:2 * S] / 255.0 - 0.5
    return a * amp


def crack(d: ImageDraw.ImageDraw, rng, x, y, length, col, width=2):
    ang = rng.uniform(0, np.pi * 2)
    pts = [(x, y)]
    for _ in range(int(length / 12)):
        ang += rng.normal(0, 0.5)
        x, y = x + np.cos(ang) * 12, y + np.sin(ang) * 12
        pts.append((x, y))
    d.line(pts, fill=col, width=width)


def paving(out: Path) -> None:
    rng = np.random.default_rng(5)
    n, joint = 4, 5
    cell = S // n
    base = np.zeros((S, S, 3), np.float32)
    for i in range(n):
        for j in range(n):
            tone = rng.uniform(168, 196)
            warm = rng.uniform(-4, 6)
            base[j * cell:(j + 1) * cell, i * cell:(i + 1) * cell] = (tone + warm, tone + warm * 0.4, tone - warm * 0.6)
    base += grain(rng, 4, 26)[..., None] + grain(rng, 32, 30)[..., None]
    # speckled aggregate
    sp = rng.random((S, S)) < 0.02
    base[sp] -= rng.uniform(20, 45)
    sp = rng.random((S, S)) < 0.01
    base[sp] += 25
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for i in range(n + 1):  # joints (drawn on both edges so the tile wraps)
        p = i * cell
        d.rectangle([p - joint // 2, 0, p + joint // 2, S], fill=(118, 116, 110))
        d.rectangle([0, p - joint // 2, S, p + joint // 2], fill=(118, 116, 110))
    for _ in range(3):  # cracked slabs
        crack(d, rng, rng.uniform(80, S - 80), rng.uniform(80, S - 80), rng.uniform(80, 200), (110, 108, 102))
    over = Image.new("L", (S, S))
    od = ImageDraw.Draw(over)
    for _ in range(7):  # damp stains
        cx, cy, r = rng.uniform(100, S - 100), rng.uniform(100, S - 100), rng.uniform(25, 70)
        od.ellipse([cx - r * 1.4, cy - r, cx + r * 1.4, cy + r], fill=int(rng.uniform(40, 80)))
    over = over.filter(ImageFilter.GaussianBlur(18))
    img = Image.composite(Image.new("RGB", (S, S), (120, 118, 112)), img, over)
    d = ImageDraw.Draw(img)
    for _ in range(26):  # gum spots
        x, y, r = rng.uniform(10, S - 10), rng.uniform(10, S - 10), rng.uniform(3, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(95, 94, 92))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=88)
    print("wrote", out, out.stat().st_size // 1024, "KB")


def asphalt(out: Path) -> None:
    rng = np.random.default_rng(9)
    base = np.full((S, S, 3), (64, 66, 70), np.float32)
    base += grain(rng, 2, 22)[..., None] + grain(rng, 64, 18)[..., None]
    sp = rng.random((S, S)) < 0.05
    base[sp] += rng.uniform(15, 40)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    over = Image.new("L", (S, S))
    od = ImageDraw.Draw(over)
    for _ in range(2):  # patch repairs, a shade darker, soft-edged
        x, y = rng.uniform(80, S - 300), rng.uniform(80, S - 260)
        od.rectangle([x, y, x + rng.uniform(120, 240), y + rng.uniform(90, 180)], fill=110)
    over = over.filter(ImageFilter.GaussianBlur(3))
    img = Image.composite(Image.new("RGB", (S, S), (50, 52, 56)), img, over)
    d = ImageDraw.Draw(img)
    for _ in range(5):
        crack(d, rng, rng.uniform(120, S - 120), rng.uniform(120, S - 120), rng.uniform(60, 160), (46, 47, 50), width=1)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=88)
    print("wrote", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    d = Path(sys.argv[1] if len(sys.argv) > 1 else "render/public/models/tex")
    paving(d / "paving.jpg")
    asphalt(d / "asphalt.jpg")
