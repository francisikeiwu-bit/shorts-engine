"""Render the hour one scene at a time: night_render.py out_dir [seconds to work for]. Re-run to carry on; finished scenes are kept."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE, out, t0 = os.path.dirname(os.path.abspath(__file__)), sys.argv[1], time.time()
budget = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
os.makedirs(out, exist_ok=True)
shots = json.load(open(f"{HERE}/night.json"))["shots"]
jobs = [(i, s) for i, s in enumerate(shots) if not os.path.exists(f"{out}/{i:02d}-{s['id']}.mp4")]


def one(job):
    i, s = job
    if time.time() - t0 > budget - s["dur"] * 7:
        return
    done = f"{out}/{i:02d}-{s['id']}.mp4"
    env = {**os.environ, "HEVC": "1"}
    subprocess.run(["node", f"{HERE}/night.mjs", "--part", str(s["start"]), str(s["start"] + s["dur"]), done + ".tmp.mp4"], check=True, env=env)
    os.rename(done + ".tmp.mp4", done)


with ThreadPoolExecutor(4) as p:
    list(p.map(one, jobs))
have = [i for i, s in enumerate(shots) if os.path.exists(f"{out}/{i:02d}-{s['id']}.mp4")]
secs, size = sum(shots[i]["dur"] for i in have), sum(os.path.getsize(f"{out}/{i:02d}-{shots[i]['id']}.mp4") for i in have)
print(f"{len(have)} of {len(shots)} scenes, {secs / 60:.1f} min, {size / 1e6:.0f} MB, {size * 8 / max(secs, 1) / 1e6:.2f} Mbit/s")
