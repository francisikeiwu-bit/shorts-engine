"""Songs from the open libraries, looked up fresh for every short. Only songs whose licence allows remixing and use on a channel that earns are taken;
the credit travels with the sound. A song used once is not used again (the log)."""
import gzip
import json
import os
import re
import subprocess
import time
import urllib.parse
from datetime import date
from pathlib import Path

from common import HOME

SHARED = Path("/mnt/project-files/body-brain")  # kept between nights, unlike the machine's own disk
LOG = Path(os.environ.get("SONGKIT_LOG") or (SHARED / "music-log.json" if SHARED.is_dir() else HOME / "used.json"))
INC = "https://incompetech.com/music/royalty-free/"
GENRE = {2: "african", 3: "blues", 4: "classical", 5: "contemporary", 6: "disco", 7: "electronica", 8: "funk", 9: "holiday", 10: "horror", 11: "jazz", 12: "latin", 13: "modern", 14: "musical", 15: "polka",
         16: "pop", 18: "reggae", 19: "rock", 20: "silent film", 21: "ska", 22: "soundtrack", 23: "stings", 24: "unclassifiable", 25: "world", 26: "urban"}
# what a mood asks of a song: feelings wanted, feelings that spoil it, genres, tempo, words for Jamendo, the best fit first
MOOD = {
    "club": (["Grooving", "Driving", "Intense", "Bouncy", "Aggressive"], ["Calming", "Relaxed", "Somber", "Humorous"], ["electronica", "disco", "funk", "urban", "african", "latin"], (98, 135), ["house", "dance", "deephouse", "edm", "party", "techno", "disco", "energetic", "trance"]),
    "funny": (["Humorous", "Bouncy", "Bright"], ["Dark", "Somber", "Eerie", "Calming"], ["funk", "jazz", "silent film", "polka", "ska", "latin"], (95, 150), ["quirky", "fun", "happy", "funk", "80s"]),
    "sad": (["Somber", "Calming", "Relaxed"], ["Humorous", "Bouncy", "Aggressive", "Epic"], ["contemporary", "classical", "blues", "soundtrack"], (60, 100), ["sad", "melancholic", "emotional", "soul", "neoclassical"]),
    "dark": (["Dark", "Mysterious", "Driving", "Suspenseful", "Unnerving"], ["Bright", "Humorous", "Calming", "Uplifting"], ["electronica", "soundtrack", "modern", "horror"], (80, 130), ["dark", "triphop", "industrial", "darkwave", "synthwave", "trap"]),
    "calm": (["Calming", "Relaxed", "Mystical", "Uplifting"], ["Aggressive", "Intense", "Unnerving", "Humorous", "Eerie"], ["contemporary", "electronica", "world", "classical"], (65, 105), ["peaceful", "chillout", "lofi", "downtempo", "dreamy", "soft"]),
    "gym": (["Aggressive", "Driving", "Intense", "Action"], ["Calming", "Relaxed", "Somber", "Humorous"], ["rock", "electronica", "urban", "funk"], (90, 150), ["trap", "energetic", "hiphop", "breakbeat", "aggressive", "powerful"]),
    "smooth": (["Grooving", "Relaxed", "Bright"], ["Eerie", "Unnerving", "Humorous", "Aggressive"], ["funk", "jazz", "disco", "reggae", "latin", "african"], (80, 118), ["rnb", "soul", "funk", "groovy", "acidjazz", "lounge", "sexy"]),
    "hopeful": (["Uplifting", "Bright", "Driving", "Epic"], ["Dark", "Eerie", "Somber", "Humorous"], ["pop", "electronica", "contemporary", "soundtrack"], (90, 130), ["uplifting", "inspirational", "upbeat", "happy", "pop"]),
    "curious": (["Bouncy", "Mysterious", "Grooving"], ["Somber", "Aggressive", "Calming", "Epic"], ["electronica", "jazz", "funk", "world", "silent film"], (90, 132), ["electropop", "electronica", "synthpop", "groovy", "breakbeat", "upbeat"]),
    "tense": (["Suspenseful", "Driving", "Intense", "Action", "Dark"], ["Calming", "Relaxed", "Humorous", "Bright"], ["soundtrack", "electronica", "modern", "rock"], (100, 150), ["drumnbass", "action", "dark", "fast", "cinematic", "trap"]),
}
# boss-battle music: only for a story with a real showdown (mood "showdown"); every other mood leaves these out
MOOD["showdown"] = (["Action", "Driving", "Intense", "Aggressive", "Epic", "Suspenseful"], ["Calming", "Relaxed", "Somber"], ["electronica", "soundtrack", "rock", "classical"], (120, 185), ["8bit", "action", "epic", "fast", "powerful", "chiptunes", "videogame"])
BOSS = re.compile(r"\b(boss|battle|duel|showdown|siege|swarm)\b", re.I)
COVER = re.compile(r"\b(cover|remix|medley|tribute|theme from|ost)\b|battletoads|mega ?man|zelda|mario|sonic|undertale|deltarune|cuphead|funkin|touhou|pokemon|castlevania|final fantasy", re.I)  # a free licence on somebody else's tune is worth nothing


def boss(s):
    """Is this a fight tune? By its title, or chip music that is tagged as action."""
    t = set(s.get("tags", []))
    return bool(BOSS.search(s["title"])) or bool(t & {"8bit", "chiptunes"}) and bool(t & {"action", "epic", "powerful"})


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


def jamendo():
    """Instrumental songs by independent artists, all CC BY (jamendo.json.gz: id, title, artist, seconds, year, licence, speed, genres, moods, instruments)."""
    for i, name, who, secs, year, lic, speed, ge, va, ins in json.loads(gzip.decompress((Path(__file__).parent / "jamendo.json.gz").read_bytes())):
        page = f"https://www.jamendo.com/track/{i}"
        url = f"https://creativecommons.org/licenses/{lic}/"
        yield dict(id=f"jamendo:{i}", title=name, by=who, url=f"https://prod-1.storage.jamendo.com/download/track/{i}/mp32/", page=page, licence=url, credit_full=f'"{name}" by {who} ({page}), {url}', bpm=0.0, speed=speed, secs=secs,
                   tags=ge + va, words=" ".join([name, *ge, *va, *ins]), year=int(year), liked=0)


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
    for s in [*incompetech(), *jamendo()]:
        if s["id"] in gone or not OPEN.search(s["licence"]) or s.get("sings") or not 75 <= s["secs"] <= 480 or len(credit(s)) > room or s.get("genre") in ("stings", "holiday"):
            continue
        if COVER.search(s["title"]) or (boss(s) != (brief.get("mood") == "showdown") and (boss(s) or "feel" not in s)):
            continue
        why, v = [], 0.0
        if "feel" in s:
            good, bad = [f for f in s["feel"] if f in want], [f for f in s["feel"] if f in spoil]
            v += sum(1.0 / (1 + want.index(f) * 0.35) for f in good) - 1.0 * len(bad)
            why += good
        else:
            good = sorted({t for t in s["tags"] if t in tags}, key=tags.index)
            if not good or set(s["tags"]) & {"ambient", "drone", "experimental", "avantgarde", "soundscape", "abstract"}:
                continue
            v += sum(1.25 / (1 + 0.12 * tags.index(t)) for t in good[:3]) + (0.3 if s["speed"] in (("high", "veryhigh") if lo >= 88 else ("low", "medium")) else 0)
            why += good
        if s.get("genre") in genres:
            v += 0.9 - 0.08 * genres.index(s["genre"])
            why.append(s["genre"])
        b = s["bpm"]
        if b:
            off = min(max(0, lo - x, x - hi) for x in (b, b / 2 if b > 150 else b))
            v -= off / 25
            why.append(f"{b:.0f} BPM")
        elif "feel" in s:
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
