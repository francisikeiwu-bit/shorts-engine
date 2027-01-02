"""Stage 1, split: one song file in, four wav files out (drums, bass, vocals, other).
Any splitter that writes those four names will do: set SONGKIT_SPLIT to a command that takes <song.wav> <out folder>."""
import os
import shlex
import shutil
import subprocess

from common import HOME

PARTS = ("drums", "bass", "vocals", "other")


def split(song, d):
    out = d / "parts"
    if all((out / f"{p}.wav").exists() for p in PARTS):
        return out
    wav, tmp = d / "song.wav", d / "split"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(song), "-vn", "-ac", "2", "-ar", "44100", "-c:a", "pcm_s16le", str(wav)], check=True)
    cmd = os.environ.get("SONGKIT_SPLIT")
    if cmd:
        subprocess.run([*shlex.split(cmd), str(wav), str(tmp)], check=True)
    else:
        subprocess.run(["node", str(HOME / "node_modules/demucs/dist/cli.js"), "--output", str(tmp), str(wav)], check=True, capture_output=True)
    out.mkdir(exist_ok=True)
    for p in PARTS:
        shutil.move(next(tmp.rglob(f"{p}.wav")), out / f"{p}.wav")
    shutil.rmtree(tmp)
    return out
