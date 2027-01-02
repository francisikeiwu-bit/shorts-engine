"""Shared bits: reading audio, paths, the cache folder of one song."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

import numpy as np

HOME = Path(os.environ.get("SONGKIT_HOME", Path.home() / ".songkit"))  # tools and models (setup.sh fills it)
CACHE = Path(os.environ.get("SONGKIT_CACHE", HOME / "songs"))  # one folder per song, so a second run is quick
PITCHES = np.arange(40, 89)  # notes a hook can use (E2 to E6)
NAMES = "C C# D D# E F F# G G# A A# B".split()


def audio(path, sr, mono=True):
    """Any audio or video file as floats, (n,) or (n, 2)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1" if mono else "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    return x if mono else x.reshape(-1, 2)


def folder(song):
    h = hashlib.sha256(Path(song).read_bytes()).hexdigest()[:10]
    d = CACHE / f"{Path(song).stem}-{h}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def keep(path, make):
    """Read a saved json step, or do the step once and save it."""
    path = Path(path)
    if path.exists():
        return json.loads(path.read_text())
    v = make()
    path.write_text(json.dumps(v))
    return v
