"""Stage 7, arrange: fit the song to the video. Scenes come as times and moods; the music keeps its own beat and moves its sections onto the cuts.
A section change lands on the beat nearest to the cut, after nudging the tempo by up to 4% so that most cuts fall on a bar line."""
import numpy as np

# what plays in each kind of scene, 0 to 1. lead2 = the octave above, arp = running chord notes, db = how loud the scene sits, crush = the sound breaking up, bend = pitch drifting
MOODS = {
    "intro": dict(db=-3, lead=0.95, lead2=0, arp=0, chords=0.3, bass=0.7, drums=0.55, kick=0.6, ai=0.3),
    "groove": dict(db=-2.5, lead=1, lead2=0.0, arp=0.25, chords=0.6, bass=1, drums=0.9, kick=1, ai=0.7),
    "build": dict(db=-1.5, lead=1, lead2=0.2, arp=0.7, chords=0.6, bass=0.9, drums=0.9, kick=0.8, ai=0.7, rise=1),
    "drop": dict(db=0, lead=1.05, lead2=0.45, arp=0.6, chords=0.8, bass=1.1, drums=1, kick=1.1, ai=1),
    "dark": dict(db=-2, lead=0.9, lead2=0, arp=0.2, chords=0.5, bass=1.1, drums=0.75, kick=0.9, ai=0.5, low=1),
    "crisis": dict(db=1.5, lead=1.05, lead2=0.5, arp=0.8, chords=0.7, bass=1.15, drums=1.1, kick=1.15, ai=0.9, bend=0.35, crush=0.5, twice=1),
    "calm": dict(db=-5, lead=0.8, lead2=0, arp=0.1, chords=0.5, bass=0.7, drums=0.3, kick=0, ai=0.6, soft=1),
    "end": dict(db=-3, lead=0.95, lead2=0.1, arp=0.2, chords=0.5, bass=0.8, drums=0.5, kick=0.6, ai=0.5),
}


def scenes_of(spec, length=None):
    """Accepts {"length": s, "scenes": [{"at": s, "mood": name or "energy": 0..1}, ...]} or nothing at all (then a plain rise and fall)."""
    if not spec or not spec.get("scenes"):
        L = float((spec or {}).get("length") or length or 60)
        plan = [(0, "intro"), (0.08, "groove"), (0.36, "build"), (0.5, "drop"), (0.72, "calm"), (0.82, "drop"), (0.95, "end")]
        return L, [dict(at=round(a * L, 3), mood=m) for a, m in plan]
    L = float(spec.get("length") or length or spec["scenes"][-1].get("end") or spec["scenes"][-1]["at"] + 5)
    out, n = [], len(spec["scenes"])
    for i, s in enumerate(spec["scenes"]):
        m = s.get("mood")
        if m not in MOODS:
            e = float(s.get("energy", 0.6))
            m = "intro" if i == 0 and e < 0.75 else "end" if i == n - 1 and e < 0.6 else "calm" if e < 0.3 else "groove" if e < 0.65 else "build" if e < 0.8 else "drop"
        out.append(dict(at=float(s["at"]), mood=m))
    out[0]["at"] = 0.0
    return L, out


def fit(bpm, scenes, length, play=0.04):
    """The tempo, within a few percent, that puts the most cuts on bar lines, and the beat each section starts on."""
    cuts = np.array([s["at"] for s in scenes[1:]] + [length])
    best = None
    for r in np.arange(1 - play, 1 + play + 1e-6, 0.002):
        beats = cuts * bpm * r / 60
        off_bar = np.abs(beats / 4 - np.round(beats / 4)) * 4
        off_beat = np.abs(beats - np.round(beats))
        cost = np.minimum(off_bar, 1).mean() + 0.6 * off_beat.mean() + 6 * abs(r - 1)
        if best is None or cost < best[0]:
            best = (cost, float(r))
    r = best[1]
    b = 60 / (bpm * r)
    starts = [0]
    for c in cuts[:-1]:
        q = c / b
        bar = round(q / 4) * 4
        starts.append(int(max(starts[-1] + 1, bar if abs(bar - q) <= 0.5 else round(q))))
    return r, starts, [round(float(s * b - c), 3) for s, c in zip(starts[1:], cuts[:-1])]


def plan(g, passages, scenes, length):
    """Which passage, and which beat of it, sits under every scene. The hook carries the strong scenes; the second passage gives the quiet and dark ones
    their own colour and breaks up long stretches. A new passage starts at its beginning; the same one runs on."""
    r, starts, miss = fit(g["bpm"], scenes, length)
    beat = 60 / (g["bpm"] * r)
    total = int(np.ceil(length / beat))
    sections, pos, was = [], 0, None
    for i, s in enumerate(scenes):
        a, z = starts[i], (starts[i + 1] if i + 1 < len(starts) else total)
        use = len(passages) - 1 if s["mood"] in ("dark", "calm", "build") and i else 0
        while a < z:
            n = passages[use]["place"]["bars"] * 4
            if use != was or s["mood"] in ("drop", "crisis") and a == starts[i]:
                pos = 0
            run = z - a
            if run > 2 * n + 4 and len(passages) > 1:
                run = 2 * n - pos
            sections.append(dict(mood=s["mood"], beat=a, beats=run, hook_beat=pos, use=use, first=a == starts[i]))
            pos, was, a = (pos + run) % n, use, a + run
            if a < z and len(passages) > 1:
                use = 1 - use
    return dict(ratio=r, bpm=round(g["bpm"] * r, 3), beat=beat, sections=sections, miss=miss)
