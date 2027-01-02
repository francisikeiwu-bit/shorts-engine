"""Song in, pixel instrumental out, cut to a video's scenes.

  python songkit.py song.mp3 --scenes scenes.json --style 16bit --out out/
  python songkit.py song.mp3 --length 65 --style 8bit --video short.mp4

From other code:  from songkit import make;  make("song.mp3", {"length": 65, "scenes": [{"at": 0, "mood": "groove"}, ...]}, "16bit", "out/")
Every stage saves its answer in the song's own folder, so a second run is quick. --redo listen|notes|band runs from that stage on.
The notes are also written as notes.json and notes.mid: change them and pass the file back with --notes."""
import argparse
import json
import pickle
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import midi  # noqa: E402
import parts as band  # noqa: E402
import produce  # noqa: E402
import profiles  # noqa: E402
from arrange import plan as lay, scenes_of  # noqa: E402
from common import audio, folder  # noqa: E402
from hook import clean, inner, places  # noqa: E402
from listen import listen  # noqa: E402
from read import read  # noqa: E402
from split import split  # noqa: E402

STAGES = ("split", "listen", "notes", "band")
MARKS = dict(rhythm=0.85, cut_beats=0.5, minutes=15, gap=0.3, loud=1.0, tune_leads=0.7, sure=0.6)


def _step(d, name, make_it, redo):
    f = d / f"{name}.pkl"
    if f.exists() and not (redo and STAGES.index(name) >= STAGES.index(redo)):
        return pickle.loads(f.read_bytes()), 0.0
    t = time.time()
    v = make_it()
    f.write_bytes(pickle.dumps(v))
    return v, round(time.time() - t, 1)


def _pick(reads, g, at=None, bars=None, part=None):
    """The best hook over the sung part and the played part, each candidate cleaned first: a hook that reads badly loses."""
    best = []
    for p, r in reads.items():
        if part and p != part or not any(v > 0.004 for v in g["level"][p]):
            continue
        cand = places(r, g)
        if at is not None:
            b = int(round((at - g["start"]) * g["bpm"] / 240))
            cand = [c for c in cand if c["bar"] == b and c["bars"] == (bars or 4)] or sorted(cand, key=lambda c: (abs(c["bar"] - b), -c["score"]))[:1]
        seen = []
        for c in cand:
            if any(abs(c["bar"] - s) < 2 for s in seen):
                continue
            seen.append(c["bar"])
            h = clean(r, g, c)
            busy = sum(n[2] for n in h["notes"]) / (c["bars"] * 16)
            band_on = np.mean([g["level"]["drums"][b] > 0.3 * max(g["level"]["drums"]) for b in range(c["bar"], min(g["bars"], c["bar"] + c["bars"]))])
            best.append((c["score"] * h["sure"] * (0.4 + 0.6 * h["agree"]) * min(1, busy / 0.5) * (0.7 + 0.3 * band_on), p, c, h))
            if len(seen) >= 5:
                break
    if not best:
        raise SystemExit("No clear tune was found in this song. Point at it with --hook-at SECONDS, or try another song.")
    best.sort(key=lambda b: -b[0])
    s, p, c, h = best[0]
    mine = {b + k for b in c["again"] for k in range(c["bars"])}
    other = [v for v in best[1:] if v[2]["bars"] >= 4 and not mine & set(range(v[2]["bar"], v[2]["bar"] + v[2]["bars"])) and v[3]["sure"] > 0.5 and v[3]["agree"] > 0.5 and v[0] > 0.15 * s]
    return [(dict(q, part=o, rank=round(k, 2)), g_) for k, o, q, g_ in [best[0]] + other[:1]]


def _short(parts, g, place):
    """How hard the chords are hit: the share of the played part's sound that sits in loud, short bursts."""
    x = audio(parts / "other.wav", 11025)
    a, n = int((g["start"] + place["bar"] * 240 / g["bpm"]) * 11025), int(place["bars"] * 240 / g["bpm"] * 11025)
    r = np.sqrt((x[a:a + n // 256 * 256].reshape(-1, 256) ** 2).mean(1))
    return float(np.clip((np.percentile(r, 92) / (np.median(r) + 1e-6) - 1.3) / 2.5, 0, 1))


def understand(song, redo=None, hook_at=None, hook_bars=None, hook_part=None, notes=None):
    """Stages 1 to 5. Returns everything the song gave, and the seconds each stage took."""
    d, took = folder(song), {}
    t = time.time()
    parts = split(song, d)
    took["split"] = round(time.time() - t, 1)
    g, took["listen"] = _step(d, "listen", lambda: listen(parts), redo)
    reads, took["notes"] = _step(d, "notes", lambda: {p: read(parts / f"{p}.wav", g) for p in ("vocals", "other")}, redo)
    t = time.time()
    passages = []
    for place, h in _pick(reads, g, hook_at, hook_bars, hook_part):  # the hook, and a second passage for the scenes in between
        f = d / f"band-{place['bar']}-{place['bars']}.json"
        if not f.exists() or redo:
            f.write_text(json.dumps(dict(bass=band.bass(parts / "bass.wav", g, place), chords=band.chords(parts, g, place), hits=band.hits(parts / "drums.wav", g, place, parts / "other.wav"))))
        b = json.loads(f.read_text())
        passages.append(dict(place=place, notes=[list(n) for n in h["notes"]], agree=h["agree"], sure=h["sure"], bass=b["bass"]["notes"], chords=b["chords"], hits=b["hits"], inner=inner(reads["other"], place, h["notes"])))
    took["band"] = round(time.time() - t, 1)
    got = dict(passages[0], grid=g, passages=passages, edited=0, parts=str(parts), song=str(song))
    got["short"] = _short(parts, g, passages[0]["place"])
    got["profile"], got["profile_scores"] = profiles.profile(got)
    if notes:
        new = midi.load(notes) if str(notes).endswith((".mid", ".midi")) else json.loads(Path(notes).read_text())
        for k, name in (("hook", "notes"), ("bass", "bass")):
            if k in new:
                old = {tuple(n[:3]) for n in got[name]}
                got["edited"] += len(old ^ {tuple(n[:3]) for n in new[k]})
                got[name] = passages[0][name] = [list(n) for n in new[k]]
    return got, took


def make(song, scenes=None, style="8bit", out="out", *, length=None, video=None, ai=False, notes=None, credit="", redo=None, hook_at=None, hook_bars=None, hook_part=None, name=None):
    """The whole thing. Writes NAME.wav (and NAME.mp4 when a video is given), notes.json, notes.mid and report.json into `out`; returns the report."""
    t0, out = time.time(), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    spec = json.loads(Path(scenes).read_text()) if isinstance(scenes, (str, Path)) else scenes
    if video and not length and not (spec or {}).get("length"):
        length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True).stdout)
    st = style if isinstance(style, dict) else json.loads((Path(__file__).parent / "presets" / f"{style}.json").read_text())
    got, took = understand(song, redo, hook_at, hook_bars, hook_part, notes)
    st = profiles.fitted(st, got["profile"])
    L, sc = scenes_of(spec, length)
    plan = lay(got["grid"], got["passages"], sc, L)
    parts, t = Path(got["parts"]), time.time()
    layer = None
    if ai:
        import ailayer
        layer = ailayer.layer(got, plan, parts.parent)
        took["ai"], t = round(time.time() - t, 1), time.time()
    tracks = produce.play(got, plan, st, L, parts, layer)
    y, lead = produce.mix(tracks, got, plan, st, song)
    took["play_and_mix"], t = round(time.time() - t, 1), time.time()
    name = name or f"{Path(song).stem}-{style if isinstance(style, str) else 'custom'}"
    wav = out / f"{name}.wav"
    produce.save(wav, y)
    if video:
        lay_on(video, wav, out / f"{name}.mp4")
    (out / "notes.json").write_text(json.dumps(dict(hook=got["notes"], bass=got["bass"])))
    midi.save(out / "notes.mid", dict(hook=got["notes"], bass=got["bass"]), got["grid"]["bpm"])
    rhythm = produce.groove_match(y, got, plan, song)
    gap, jump = produce.gaps(y)
    loud = produce.lufs(y)
    took["check"] = round(time.time() - t, 1)
    mins = (time.time() - t0) / 60
    worst = max([abs(m) for m in plan["miss"]] or [0]) / plan["beat"]
    g, p = got["grid"], got["place"]
    checks = dict(
        rhythm_match=[round(rhythm, 2), rhythm >= MARKS["rhythm"]], worst_cut_in_beats=[round(worst, 2), worst <= MARKS["cut_beats"]], tune_leads=[lead["tune_leads"], lead["tune_leads"] is None or lead["tune_leads"] >= MARKS["tune_leads"]],
        hook_sureness=[got["sure"], bool(st.get("whole")) or got["sure"] >= MARKS["sure"]], longest_gap_s=[round(gap, 2), gap <= MARKS["gap"]], loudness_lufs=[round(loud, 1), abs(loud - st.get("loud", -14)) <= MARKS["loud"]], minutes=[round(mins, 1), mins <= MARKS["minutes"]])
    warn = []
    if g["wander_ms"] > 25:
        warn.append("The tempo moves during the song (live playing or a tempo change), so notes and beats may sit off the grid.")
    if got["sure"] < 0.6 or got["agree"] < 0.55:
        warn.append("The hook was hard to read. Listen to it against the song before using it.")
    if len(p["again"]) < 2:
        warn.append("The hook was not found a second time, so its notes could not be checked against a repeat.")
    rep = dict(song=Path(song).name, credit=credit, style=style if isinstance(style, str) else "custom", corrected="by hand, %d note changes" % got["edited"] if got["edited"] else "automatic",
               tempo=g["bpm"], tempo_used=plan["bpm"], key=g["key"], kind=got["profile"], kind_scores=got["profile_scores"], hook=dict(part=p["part"], at_s=round(g["start"] + p["bar"] * 240 / g["bpm"], 1), bars=p["bars"], times_heard=len(p["again"]), notes=len(got["notes"]), sure=got["sure"], agree=got["agree"]),
               checks={k: dict(value=v, ok=bool(o)) for k, (v, o) in checks.items()}, loudness_jump_db=round(jump, 1), passed=all(bool(o) for _, o in checks.values()), warnings=warn, seconds=took,
               sections=[dict(s, at=round(s["beat"] * plan["beat"], 2)) for s in plan["sections"]], audio=str(wav))
    (out / "report.json").write_text(json.dumps(rep, indent=1))
    return rep


def lay_on(video, wav, out):
    """Put the finished sound on a finished video. The picture is copied, not made again."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("song")
    a.add_argument("--scenes", help="json file with length and scenes")
    a.add_argument("--length", type=float)
    a.add_argument("--style", default="8bit", help="8bit, 16bit, arcade, modern, original, or any file name in presets/")
    a.add_argument("--out", default="out")
    a.add_argument("--video", help="also write this video with the new sound")
    a.add_argument("--ai", action="store_true", help="add the AI supporting layer (needs setup --ai)")
    a.add_argument("--notes", help="a corrected notes.json or notes.mid")
    a.add_argument("--credit", default="", help="optional, copied into the report")
    a.add_argument("--redo", choices=STAGES[1:])
    a.add_argument("--hook-at", type=float, help="seconds into the song, when you know where the hook is")
    a.add_argument("--hook-bars", type=int, choices=(2, 4, 8))
    a.add_argument("--hook-part", choices=("vocals", "other"))
    v = vars(a.parse_args())
    r = make(v.pop("song"), v.pop("scenes"), v.pop("style"), v.pop("out"), **v)
    print(json.dumps({k: r[k] for k in ("tempo", "tempo_used", "key", "hook", "corrected", "checks", "passed", "warnings", "seconds", "audio")}, indent=1))
