"""Stage 5b, the rest of the band: bass line, chords and drum hits, read from the separated parts on the same grid as the hook."""
import librosa
import numpy as np

import hook as hk
import read as rd
from common import audio

SR = 22050
DOWN = 16  # the bass is read with the same eyes, 16 semitones lower


def bass(path, g, place, model="tiny"):
    """The bass line under the hook. A log drum is a bass that is also a drum: its pitch is read here, its knock by hits()."""
    r = rd.read(path, g, model, down=DOWN)
    low = dict(g, scale=[(s + DOWN) % 12 for s in g["scale"]])
    k = dict(hk.KNOBS, odd=0.05, brief=0.1, hop=0.0)
    n = hk.clean(r, low, place, k)
    n["notes"] = [[i, m - DOWN, d, s] for i, m, d, s in n["notes"]]
    return n


def chords(parts, g, place):
    """The best-fitting plain chord for every half bar, as pitch classes."""
    x = audio(parts / "other.wav", SR) + 0.7 * audio(parts / "bass.wav", SR)
    c = librosa.feature.chroma_cqt(y=x, sr=SR, hop_length=512)
    half, out = 120 / g["bpm"], []
    t0 = g["start"] + place["bar"] * 240 / g["bpm"]
    for h in range(place["bars"] * 2):
        v = c[:, int((t0 + h * half) * SR / 512):int((t0 + (h + 1) * half) * SR / 512) + 1].mean(1)
        v = v / (v.max() + 1e-9)
        best = max(((v[[r, (r + t) % 12, (r + 7) % 12]].sum() + 0.3 * v[r] - 0.25 * sum(p % 12 not in g["scale"] for p in (r, r + t, r + 7)), r, t) for r in range(12) for t in (3, 4)))
        out.append([best[1], (best[1] + best[2]) % 12, (best[1] + 7) % 12])
    return out


def hits(path, g, place, other=None):
    """Kick, snare and hat on every sixteenth, 0 to 1, as played: this is where the groove lives. Also the swing."""
    x = audio(path, SR)
    S = np.abs(librosa.stft(x, n_fft=1024, hop_length=128))
    f = librosa.fft_frequencies(sr=SR, n_fft=1024)
    six, w = 15 / g["bpm"], place["bars"] * 16
    t0 = g["start"] + place["bar"] * 16 * six
    out, late = {}, []
    for name, lo, hi in (("kick", 30, 110), ("tom", 130, 380), ("snare", 250, 3500), ("hat", 6500, 11000)):
        e = np.sqrt((S[(f >= lo) & (f < hi)] ** 2).sum(0))
        fl = np.maximum(0, e[2:] - e[:-2])
        fl = np.r_[0, fl, 0] / (np.percentile(fl, 99.3) + 1e-9)
        v = []
        for i in range(w):
            a = int((t0 + (i - 0.35) * six) * SR / 128)
            s = fl[max(0, a):int((t0 + (i + 0.45) * six) * SR / 128) + 1]
            p = float(s.max(initial=0))
            v.append(round(min(1.0, p), 2))
            if i % 2 and p > 0.35:
                late.append((a + s.argmax()) * 128 / SR - t0 - i * six)
        out[name] = [h if h > {"kick": 0.3, "snare": 0.28, "tom": 0.25, "hat": 0.2}[name] else 0 for h in v]
    out["tom"] = [t if not k and n < 0.5 * t else 0 for t, k, n in zip(out["tom"], out["kick"], out["snare"])]  # hand drums and toms: the skin sounds, without a kick or a crack
    out["tom_at"] = []  # and how high each one is tuned
    for i, t in enumerate(out["tom"]):
        b = S[:, int((t0 + (i + 0.2) * six) * SR / 128):int((t0 + (i + 0.8) * six) * SR / 128) + 1].mean(1) * ((f > 110) & (f < 400))
        out["tom_at"].append(int(round(float(librosa.hz_to_midi(f[b.argmax()])))) if t and b.any() else 0)
    if other is not None:  # where the chords are struck, so that the console band strikes them there too
        e = librosa.onset.onset_strength(y=audio(other, SR), sr=SR, hop_length=128)
        v = np.mean([[e[max(0, int((g["start"] + (b * 16 + i - 0.3) * six) * SR / 128)):int((g["start"] + (b * 16 + i + 0.4) * six) * SR / 128) + 1].max(initial=0) for i in range(w)] for b in place["again"]], 0)
        v = np.clip(v / (np.percentile(v, 92) + 1e-9), 0, 1)
        out["stab"] = [round(float(h), 2) if h > 0.35 else 0 for h in v]
    sw = float(np.median(late)) / six if len(late) > 6 else 0.0
    out["swing"] = round(min(sw, 0.35), 2) if sw > 0.08 else 0.0
    return out
