"""Render the hour one scene at a time: night_render.py out_dir [seconds to work for] [quiet]. Re-run to carry on; finished pieces are kept.

Each scene is two pieces: a, with the captions, and b, after the last spoken line. "quiet" renders only the b pieces, which do not need the voice."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE, out, t0 = os.path.dirname(os.path.abspath(__file__)), sys.argv[1], time.time()
budget = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
only_quiet = sys.argv[3:] == ["quiet"]
os.makedirs(out, exist_ok=True)
shots = json.load(open(f"{HERE}/night.json"))["shots"]
pieces = []
for i, s in enumerate(shots):
    a, q, b = s["start"], s["start"] + s["quiet"], s["start"] + s["dur"]
    pieces += [(f"{out}/{i:02d}{k}-{s['id']}.mp4", x, y) for k, x, y in (("a", a, q), ("b", q, b)) if y - x > 0.02]
jobs = [p for p in pieces if not os.path.exists(p[0]) and not (only_quiet and p[0].split("/")[-1][2] == "a")]


def one(job):
    done, a, b = job
    if time.time() - t0 > budget - (b - a) * 7:
        return
    env = {**os.environ, "HEVC": "1"}
    subprocess.run(["node", f"{HERE}/night.mjs", "--part", str(a), str(b), done + ".tmp.mp4"], check=True, env=env)
    os.rename(done + ".tmp.mp4", done)


with ThreadPoolExecutor(4) as p:
    list(p.map(one, jobs))
have = [p for p in pieces if os.path.exists(p[0])]
secs, size = sum(b - a for _, a, b in have), sum(os.path.getsize(p[0]) for p in have)
print(f"{len(have)} of {len(pieces)} pieces, {secs / 60:.1f} min, {size / 1e6:.0f} MB, {size * 8 / max(secs, 1) / 1e6:.2f} Mbit/s")
