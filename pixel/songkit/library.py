"""Songs from the open libraries, looked up fresh for every short. Only songs whose licence allows remixing and use on a channel that earns are taken;
the credit travels with the sound. A song used once is not used again (the log)."""
import html
import json
import os
import re
import subprocess
import time
import urllib.parse
from datetime import date
from pathlib import Path

from common import HOME

LOG = Path(os.environ.get("SONGKIT_LOG", HOME / "used.json"))
INC = "https://incompetech.com/music/royalty-free/"
GENRE = {2: "african", 3: "blues", 4: "classical", 5: "contemporary", 6: "disco", 7: "electronica", 8: "funk", 9: "holiday", 10: "horror", 11: "jazz", 12: "latin", 13: "modern", 14: "musical", 15: "polka",
         16: "pop", 18: "reggae", 19: "rock", 20: "silent film", 21: "ska", 22: "soundtrack", 23: "stings", 24: "unclassifiable", 25: "world", 26: "urban"}
# what a mood asks of a song: feelings wanted, feelings that spoil it, genres, tempo, words for ccMixter
MOOD = {
    "club": (["Grooving", "Driving", "Intense", "Bouncy", "Aggressive"], ["Calming", "Relaxed", "Somber", "Humorous"], ["electronica", "disco", "funk", "urban", "african", "latin"], (98, 135), ["house", "club", "dance", "hip_hop"]),
    "funny": (["Humorous", "Bouncy", "Bright"], ["Dark", "Somber", "Eerie", "Calming"], ["funk", "jazz", "silent film", "polka", "ska", "latin"], (95, 150), ["funky", "quirky", "swing"]),
    "sad": (["Somber", "Calming", "Relaxed"], ["Humorous", "Bouncy", "Aggressive", "Epic"], ["contemporary", "classical", "blues", "soundtrack"], (60, 100), ["sad", "soul", "piano"]),
    "dark": (["Dark", "Mysterious", "Driving", "Suspenseful", "Unnerving"], ["Bright", "Humorous", "Calming", "Uplifting"], ["electronica", "soundtrack", "modern", "horror"], (80, 130), ["dark", "trip_hop", "industrial"]),
    "calm": (["Calming", "Relaxed", "Mystical", "Uplifting"], ["Aggressive", "Intense", "Unnerving", "Humorous", "Eerie"], ["contemporary", "electronica", "world", "classical"], (65, 105), ["chill", "downtempo", "lofi"]),
    "gym": (["Aggressive", "Driving", "Intense", "Action"], ["Calming", "Relaxed", "Somber", "Humorous"], ["rock", "electronica", "urban", "funk"], (90, 150), ["hip_hop", "trap", "breakbeat"]),
    "smooth": (["Grooving", "Relaxed", "Bright"], ["Eerie", "Unnerving", "Humorous", "Aggressive"], ["funk", "jazz", "disco", "reggae", "latin", "african"], (80, 118), ["funky", "soul", "r_and_b"]),
    "hopeful": (["Uplifting", "Bright", "Driving", "Epic"], ["Dark", "Eerie", "Somber", "Humorous"], ["pop", "electronica", "contemporary", "soundtrack"], (90, 130), ["uplifting", "upbeat", "pop"]),
    "curious": (["Bouncy", "Mysterious", "Grooving"], ["Somber", "Aggressive", "Calming", "Epic"], ["electronica", "jazz", "funk", "world", "silent film"], (90, 132), ["electronic", "funky", "groove"]),
    "tense": (["Suspenseful", "Driving", "Intense", "Action", "Dark"], ["Calming", "Relaxed", "Humorous", "Bright"], ["soundtrack", "electronica", "modern", "rock"], (100, 150), ["dark", "drum_n_bass", "intense"]),
}
KNOWN = "Bach Beethoven Mozart Tchaikovsky Grieg Brahms Chopin Vivaldi Strauss Bizet Rossini Offenbach Satie Debussy Dvorak Mussorgsky Handel Pachelbel Joplin Saint-Saens Wagner Liszt Schubert Traditional Folk".split()
OPEN = re.compile(r"creativecommons\.org/(licenses/by/[1-4]\.[05]|publicdomain/(zero|mark)/1\.0)", re.I)  # no NC, no ND, no SA


def _get(url, out=None, tries=3):
    for k in range(tries):
        r = subprocess.run(["curl", "-sSfL", "--max-time", "120", "-A", "songkit/1.0", *(["-o", str(out)] if out else []), url], capture_output=True)
        if r.returncode == 0:
            return r.stdout
        time.sleep(2 * (k + 1))
    raise OSError(r.stderr.decode()[-200:])


def _seconds(s):
    n = 0
    for p in re.findall(r"\d+", str(s or "")):
        n = n * 60 + int(p)
    return n


def _bpm(v):
    m = re.search(r"\d+(\.\d+)?", str(v or ""))  # makers write things like "around 92bpm"
    return float(m[0]) if m else 0.0


def incompetech():
    f = HOME / "incompetech.json"
    if not f.exists() or time.time() - f.stat().st_mtime > 86400:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(_get(INC + "pieces.json"))
    for p in json.loads(f.read_text()):
        words = f"{p['title']} {p.get('description') or ''}"
        yield dict(id="incompetech:" + p["filename"], title=p["title"], by="Kevin MacLeod", url=p["url"], page=INC, licence=p["license"], credit_full=p["credit"].replace("\n", " "), bpm=_bpm(p.get("bpm")),
                   secs=_seconds(p["length"]), feel=[v.strip() for v in (p.get("feel") or "").split(",")], genre=GENRE.get(int(p["genre"] or 24), ""), words=words, year=int((p.get("uploaded") or "2000")[:4]), sings="Voice" in (p.get("instruments") or "") or "Choir" in (p.get("instruments") or ""),
                   liked=0.5 * bool(p.get("video")) + 0.5 * bool(p.get("itunes")))


def ccmixter(tags):
    for tag in tags:
        for lic in ("by", "pd"):
            q = urllib.parse.urlencode(dict(f="json", tags=f"instrumental+{tag}", type="all", lic=lic, sort="score", limit=20), safe="+")
            try:
                found = json.loads(_get(f"https://ccmixter.org/api/query?{q}"), strict=False)
            except (OSError, ValueError):
                continue
            for u in found:
                mp3 = next((f for f in u["files"] if f["download_url"].lower().endswith(".mp3") and _seconds(f["file_format_info"].get("ps"))), None)
                t = u["upload_tags"].lower()
                if not mp3 or "vocals" in t or "acappella" in t or "sample," in t or u["upload_extra"].get("nsfw") not in (False, "false", None):
                    continue
                name, who = html.unescape(u["upload_name"]), html.unescape(u["user_real_name"])
                yield dict(id=f"ccmixter:{u['upload_id']}", title=name, by=who, url=mp3["download_url"], page=u["file_page_url"], licence=u["license_url"], credit_full=f'"{name}" by {who} ({u["file_page_url"]}), {u["license_url"]}', bpm=_bpm(u["upload_extra"].get("bpm")),
                           secs=_seconds(mp3["file_format_info"]["ps"]), feel=[], genre="", words=t.replace("_", " "), year=int((re.search(r"(19|20)\d\d", u["upload_date_format"]) or [2000])[0]), sings=False, liked=min(1.0, int(u.get("upload_num_scores") or 0) / 40), tag=tag)


def credit(s):
    """Short enough to sit in a 100-character caption: title, maker, licence, and that it was changed."""
    lic = re.search(r"licenses/by/([\d.]+)", s["licence"])
    return f"♪ {s['title']} by {s['by']}, CC BY {lic[1]}, remixed" if lic else ""


def used():
    return json.loads(LOG.read_text()) if LOG.exists() else []


def log(song, short, section=None, style=None):
    """Call this when a short with the song goes into the queue."""
    u = [v for v in used() if v["short"] != short]
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text(json.dumps(u + [dict(id=song["id"], title=song["title"], by=song["by"], short=short, section=section, style=style, day=date.today().isoformat())], indent=1))


def choose(brief, most=12):
    """Candidates for one short, best first, each with its reasons. brief: mood, energy 0 to 1, length, words (from the story), credit_room (characters), setting."""
    want, spoil, genres, (lo, hi), tags = MOOD[brief.get("mood") if brief.get("mood") in MOOD else "curious"]
    energy, room = float(brief.get("energy", 0.6)), int(brief.get("credit_room", 60))
    lo, hi = lo + 10 * (energy - 0.6), hi + 10 * (energy - 0.6)
    story = {w for w in re.findall(r"[a-z]{4,}", " ".join(map(str, brief.get("words", []))).lower())} - {"this", "that", "with", "from", "your", "into", "what", "does", "have", "than", "more", "like", "they", "when", "then", "only", "still", "minutes", "later", "body", "whole", "inside", "blood", "brain", "heart", "time", "first", "last", "music", "song"}
    past = used()
    gone, recent = {u["id"] for u in past}, [u.get("by") for u in past[-3:]]
    out = []
    for s in [*incompetech(), *ccmixter(tags)]:
        if s["id"] in gone or not OPEN.search(s["licence"]) or s["sings"] or not 75 <= s["secs"] <= 480 or len(credit(s)) > room or s["genre"] in ("stings", "holiday"):
            continue
        why, v = [], 0.0
        if s["feel"]:
            good, bad = [f for f in s["feel"] if f in want], [f for f in s["feel"] if f in spoil]
            v += sum(1.0 / (1 + want.index(f) * 0.35) for f in good) - 1.0 * len(bad)
            why += good
        else:
            v += 1.1 - 0.2 * tags.index(s["tag"])
            why.append(s["tag"].replace("_", " "))
        if s["genre"] in genres:
            v += 0.9 - 0.08 * genres.index(s["genre"])
            why.append(s["genre"])
        b = s["bpm"]
        if b:
            off = min(max(0, lo - x, x - hi) for x in (b, b / 2 if b > 150 else b))
            v -= off / 25
            why.append(f"{b:.0f} BPM")
        else:
            v -= 0.3
        both = story & set(re.findall(r"[a-z]{4,}", s["words"].lower()))
        v += 0.35 * min(2, len(both))
        why += sorted(both)[:2]
        who = [k for k in KNOWN if re.search(rf"\b{k}\b", s["words"])]
        if who:
            v += 0.6
            why.append("a tune people know (" + who[0] + ")")
        v += 0.4 * s["liked"] + 0.25 * max(0, (s["year"] - 2012) / 14) + (0.2 if re.search(r"beat|drum|percussion|groove|808|bass", s["words"], re.I) else 0)
        v -= 0.25 * recent.count(s["by"]) if s["by"] != "Kevin MacLeod" else 0
        out.append(dict(s, score=round(v, 2), why=why, credit=credit(s)))
    out.sort(key=lambda s: -s["score"])
    line, left = [], out
    while left and len(line) < most:  # best first, but never more than two in a row by one maker: every short should sound like a different record
        k = next((i for i, s in enumerate(left) if len(line) < 2 or {v["by"] for v in line[-2:]} != {s["by"]}), 0)
        line.append(left.pop(k))
    return line


def fetch(s):
    d = HOME / "library"
    d.mkdir(parents=True, exist_ok=True)
    f = d / (re.sub(r"[^a-z0-9]+", "-", s["id"].lower()).strip("-") + ".mp3")
    if not f.exists():
        _get(s["url"], f.with_suffix(".part"))
        f.with_suffix(".part").rename(f)
    return f
