"""One call for the video build: a short's brief in, a finished soundtrack out, or a clear "use the other method".

  python autoscore.py brief.json out/ --style 8bit          picks a song, scores the short, checks it; tries the next song when one fails
  python autoscore.py --used out/choice.json                after the short is queued: remember the song, so it is not used again

Exit code 0: out/sound.wav, out/choice.json (song, credit line for the caption, reasons) and out/report.json are ready.
Exit code 3: no song passed. Nothing is broken: make the music the usual way."""
import argparse
import json
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import library  # noqa: E402
import songkit  # noqa: E402

NEED = {"worst_cut_in_beats", "tune_leads", "hook_sureness", "longest_gap_s", "loudness_lufs", "rhythm_match"}


def score(brief, out, style="8bit", tries=5, minutes=25, song=None):
    out, t0, tried = Path(out), time.time(), []
    out.mkdir(parents=True, exist_ok=True)
    picks = [song] if song else library.choose(brief)
    for s in picks[:tries]:
        if time.time() - t0 > minutes * 60:
            break
        try:
            f = s.get("file") or library.fetch(s)
            r = songkit.make(f, brief, style, out, name="sound", credit=s.get("credit", ""))
        except (Exception, SystemExit) as e:  # a song that cannot be read is simply not the song
            tried.append(dict(song=s["title"], ok=False, why=str(e)[:160] or traceback.format_exc()[-160:]))
            continue
        bad = [k for k in NEED if not r["checks"][k]["ok"]]
        if style != "original" and len([w for w in r["warnings"] if "tempo moves" in w]):
            bad.append("tempo moves")
        tried.append(dict(song=s["title"], ok=not bad, why=bad or s.get("why", []), values={k: v["value"] for k, v in r["checks"].items()}))
        print(json.dumps(tried[-1]), flush=True)
        if not bad:
            got = dict(short=brief.get("short"), style=style, song={k: s.get(k) for k in ("id", "title", "by", "page", "licence")}, credit=s.get("credit", ""), credit_full=s.get("credit_full", ""), why=s.get("why", []), section_s=r["hook"]["at_s"], tempo=r["tempo_used"], minutes=round((time.time() - t0) / 60, 1), tried=tried)
            (out / "choice.json").write_text(json.dumps(got, indent=1, ensure_ascii=False))
            return got
    (out / "choice.json").write_text(json.dumps(dict(short=brief.get("short"), song=None, tried=tried), indent=1, ensure_ascii=False))
    (out / "sound.wav").unlink(missing_ok=True)
    return None


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("brief", nargs="?")
    a.add_argument("out", nargs="?", default="out")
    a.add_argument("--style", default="8bit")
    a.add_argument("--tries", type=int, default=5)
    a.add_argument("--file", help="use this song file instead of choosing one")
    a.add_argument("--used", help="a choice.json whose short has been queued")
    v = a.parse_args()
    if v.used:
        c = json.loads(Path(v.used).read_text())
        if c.get("song"):
            library.log(c["song"], c["short"], c["section_s"], c["style"])
        sys.exit()
    b = json.loads(Path(v.brief).read_text())
    got = score(b, v.out, v.style, v.tries, song=dict(id="file:" + v.file, title=Path(v.file).stem, by="", file=v.file) if v.file else None)
    if not got:
        print("No song passed the checks. Make the music the usual way.")
        sys.exit(3)
    print(json.dumps({k: got[k] for k in ("song", "credit", "why", "section_s", "minutes")}, indent=1, ensure_ascii=False))
