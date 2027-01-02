"""What kind of recording is this? Measured from the separated parts, never from a title. The answer sets how the console band plays it.
  sparse  few drum hits with air between them, a plucked or struck riff, deep bass
  log     swung, with a bass that knocks like a drum and busy shakers
  sung    the tune is a voice over warm chords
  stabs   hard chord hits over stiff, heavy drums
  plain   none of these clearly"""
import numpy as np

SET = {  # changes to a style, by kind
    "sparse": dict(arp=0.0, echo=0.35, room=1.3, pad=False, levels=dict(bass=2, drums=2)),
    "log": dict(arp=0.3, echo=0.6, bass_fall=5.0, bass_knock=10, levels=dict(bass=3, drums=1)),
    "sung": dict(arp=0.5, echo=1.0, vib=1.4, pad=True, levels=dict(chords=1, inner=1)),
    "stabs": dict(arp=0.2, echo=0.4, room=0.7, stab_hold=3.2, levels=dict(chords=3, drums=2)),
    "plain": dict(arp=0.6, echo=0.8),
}


def profile(got):
    """Scores from 0 to 1 for each kind, and the best one."""
    h, g, n = got["hits"], got["grid"], len(got["hits"]["hat"])
    steps = np.mean([any(h[k][i] > 0.3 for k in ("kick", "snare", "hat", "tom")) for i in range(n)])
    knocks = np.mean([b[2] <= 3 for b in got["bass"]]) * min(1, len(got["bass"]) / (n / 16) / 4) if got["bass"] else 0
    off = np.mean([b[0] % 4 != 0 for b in got["bass"]]) if got["bass"] else 0
    sung = got["place"]["part"] == "vocals"
    lv = {p: float(np.mean([g["level"][p][b] for b in got["place"]["again"]])) for p in g["level"]}
    s = dict(sparse=(1 - steps) * 1.25 * (not sung), log=(0.45 * min(1, h["swing"] / 0.15) + 0.35 * knocks * off + 0.35 * max(0, steps - 0.5)) * 1.1,
             sung=(0.75 + 0.25 * min(1, lv["vocals"] / (lv["other"] + 1e-6))) if sung else 0.0,
             stabs=(not sung) * (h["swing"] < 0.1) * (0.5 * np.mean([v > 0 for v in h["snare"][4::8]]) + 0.35 * min(1, lv["drums"] / (lv["other"] + 1e-6)) + 0.15 * (g["bpm"] < 112)) * (0.3 + 0.7 * min(1, got.get("short", 0) * 4)))
    s = {k: round(float(min(1, v)), 2) for k, v in s.items()}
    best = max(s, key=s.get)
    return (best if s[best] >= 0.6 else "plain"), s


def fitted(style, kind):
    """The style, adjusted to the recording."""
    a, st = SET[kind], dict(style)
    if st.get("whole"):
        return st
    st["arp_gain"] = a.get("arp", 1.0) * st.get("arp_gain", 1.0)
    st["echo"] = [e * a.get("echo", 1) for e in st["echo"]]
    st["room"], st["vib"] = st.get("room", 0) * a.get("room", 1), st["vib"] * a.get("vib", 1)
    st["pad"] = a.get("pad", st["pad"])
    for k in ("bass_fall", "bass_knock", "stab_hold"):
        if k in a:
            st[k] = a[k]
    st["offsets"] = a.get("levels", {})
    return st
