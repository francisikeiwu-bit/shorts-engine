"""One call for the video build: a short's brief in, a finished soundtrack out, or a clear "use the other method".

  python autoscore.py brief.json out/ --style 8bit          picks a song, scores the short, checks it; tries the next song when one fails
  python autoscore.py --used out/choice.json                after the short is queued: remember the song, so it is not used again

Exit code 0: out/sound.wav, out/choice.json (song, credit line for the caption, reasons) and out/report.json are ready.
Exit code 3: no song passed. Nothing is broken: make the music the usual way."""
import argparse
import json
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import library  # noqa: E402
import songkit  # noqa: E402
from common import audio  # noqa: E402

NEED = {"worst_cut_in_beats", "tune_leads", "hook_sureness", "longest_gap_s", "loudness_lufs", "rhythm_match"}


def excerpt(f, secs=112):
    """The fullest stretch of a long song, so that splitting and reading take a minute or two instead of five. Returns the file and where it starts."""
    f = Path(f)
    x = audio(f, 8000)
    if len(x) / 8000 <= secs + 20:
        return f, 0.0
    r = np.sqrt((x[: len(x) // 8000 * 8000].reshape(-1, 8000) ** 2).mean(1))
    a = int(np.argmax(np.convolve(r, np.ones(secs), "valid")))
    out = library.HOME / "library" / f"{f.stem}-{a}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(secs), "-i", str(f), "-vn", "-ar", "44100", "-c:a", "pcm_s16le", str(out)], check=True)
    return out, float(a)


def attempt(s, brief, out, style):
    """One song in one style: (what happened, the report)."""
    try:
        f, skipped = excerpt(s.get("file") or library.fetch(s))
        r = songkit.make(f, brief, style, out, name="sound", credit=s.get("credit", ""))
    except (Exception, SystemExit) as e:  # a song that cannot be read is simply not the song
        return dict(song=s["title"], style=style, ok=False, why=[str(e)[:160] or traceback.format_exc()[-160:]]), None
    bad = [k for k in NEED if not r["checks"][k]["ok"]]
    if style != "original" and any("tempo moves" in w for w in r["warnings"]):
        bad.append("tempo moves")
    r["section_s"] = round(skipped + r["hook"]["at_s"], 1)
    return dict(song=s["title"], style=style, ok=not bad, why=bad, values={k: v["value"] for k, v in r["checks"].items()}), r


def score(brief, out, style="8bit", tries=5, minutes=12, song=None):
    """style "mix": 8-bit when a song passes that way, otherwise the first song that passes as its own recording fitted to the scenes.
    No new song is started after `minutes`; one song takes about four, so leave that much on top."""
    out, t0, tried, spare = Path(out), time.time(), [], None
    out.mkdir(parents=True, exist_ok=True)

    def done(s, r, kind):
        got = dict(short=brief.get("short"), style=kind, song={k: s.get(k) for k in ("id", "title", "by", "page", "licence")}, credit=s.get("credit", ""), credit_full=s.get("credit_full", ""), why=s.get("why", []), section_s=r["section_s"], tempo=r["tempo_used"], minutes=round((time.time() - t0) / 60, 1), tried=tried)
        (out / "choice.json").write_text(json.dumps(got, indent=1, ensure_ascii=False))
        return got

    for s in ([song] if song else library.choose(brief))[:tries]:
        if time.time() - t0 > minutes * 60:
            break
        first = "8bit" if style == "mix" else style
        t, r = attempt(s, brief, out, first)
        tried.append(t)
        print(json.dumps(t), flush=True)
        if t["ok"]:
            return done(s, r, first)
        if style == "mix" and r and not spare:
            t, r = attempt(s, brief, out / "spare", "original")
            tried.append(t)
            print(json.dumps(t), flush=True)
            spare = (s, r) if t["ok"] else None
    if spare:
        for f in (out / "spare").iterdir():
            f.replace(out / f.name)
        return done(*spare, "original")
    (out / "choice.json").write_text(json.dumps(dict(short=brief.get("short"), song=None, tried=tried), indent=1, ensure_ascii=False))
    (out / "sound.wav").unlink(missing_ok=True)
    return None


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("brief", nargs="?")
    a.add_argument("out", nargs="?", default="out")
    a.add_argument("--style", default="8bit", help="8bit, 16bit, original, or mix (8bit when it passes, else original)")
    a.add_argument("--tries", type=int, default=5)
    a.add_argument("--minutes", type=float, default=12, help="start no new song after this long")
    a.add_argument("--file", help="use this song file instead of choosing one")
    a.add_argument("--used", help="a choice.json whose short has been queued")
    v = a.parse_args()
    if v.used:
        c = json.loads(Path(v.used).read_text())
        if c.get("song"):
            library.log(c["song"], c["short"], c["section_s"], c["style"])
        sys.exit()
    b = json.loads(Path(v.brief).read_text())
    got = score(b, v.out, v.style, v.tries, v.minutes, song=dict(id="file:" + v.file, title=Path(v.file).stem, by="", file=v.file) if v.file else None)
    if not got:
        print("No song passed the checks. Make the music the usual way.")
        sys.exit(3)
    print(json.dumps({k: got[k] for k in ("song", "credit", "why", "section_s", "minutes")}, indent=1, ensure_ascii=False))
