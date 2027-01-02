"""Stage 2, listen: tempo, where the bars start, key, how full each bar is. Everything later sits on this grid."""
import librosa
import numpy as np

from common import NAMES, audio

SR, HOP = 22050, 256
MAJOR = (0, 2, 4, 5, 7, 9, 11)


def onsets(x):
    return librosa.onset.onset_strength(y=x, sr=SR, hop_length=HOP)


def grid(env, low, lo=70, hi=180):
    """A steady tempo and the time of one beat: the pulse that best lines up with the hits over the whole song."""
    t = np.arange(len(env)) * HOP / SR
    e = env - env.mean()
    first = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=env, sr=SR, hop_length=HOP, start_bpm=115))[0])
    pull = lambda b, k: np.abs(np.exp(-2j * np.pi * np.outer(np.atleast_1d(b) * k / 60, t)) @ e) / len(e)
    best, top = first, -1
    for m in (0.5, 2 / 3, 0.75, 1, 4 / 3, 1.5, 2):  # a beat finder often lands on half, double or two thirds
        c = first * m
        if not lo <= c <= hi:
            continue
        b = np.arange(c * 0.96, c * 1.04, 0.02)
        s = pull(b, 1) + pull(b, 2) + pull(b, 4)
        s = s * np.exp(-0.5 * (np.log2(b / 112) / 0.7) ** 2)
        if s.max() > top:
            top, best = s.max(), b[s.argmax()]
    fine = np.arange(best - 0.03, best + 0.03, 0.002)
    best = float(fine[(pull(fine, 1) + pull(fine, 2) + pull(fine, 4)).argmax()])
    if abs(best - round(best)) < 0.035:
        best = float(round(best))
    beat = 60 / best
    ph = np.arange(0, beat, 0.004)
    both = env / (env.mean() + 1e-9) + 1.5 * low[: len(env)] / (low.mean() + 1e-9)  # the low drum marks the beat; swung shakers only blur it
    at = lambda s: np.interp(s, t, both)
    n = np.arange(int(t[-1] / beat) - 1) * beat
    score = [at(n + p).mean() + 0.5 * at(n + p + beat / 2).mean() for p in ph]
    return best, float(ph[int(np.argmax(score))])


def steady(env, bpm):
    """How far the grid wanders, in milliseconds: a live drummer or a tempo change shows up here."""
    t = np.arange(len(env)) * HOP / SR
    w = int(16 * SR / HOP)
    ph = [np.angle((env[i:i + w] * np.exp(-2j * np.pi * bpm / 15 * t[i:i + w])).sum()) for i in range(0, len(env) - w, w)]
    ph = np.unwrap(ph) if len(ph) > 1 else np.zeros(1)
    return float(np.ptp(ph) / (2 * np.pi) * 15 / bpm * 1000)


def listen(parts):
    x = {p: audio(parts / f"{p}.wav", SR) for p in ("drums", "bass", "vocals", "other")}
    beatish = onsets(x["drums"]) + 0.5 * onsets(x["bass"])
    S = librosa.feature.melspectrogram(y=x["drums"], sr=SR, hop_length=HOP, n_mels=20, fmin=35, fmax=130)
    lowd = np.maximum(0, np.diff(np.sqrt(S.sum(0)), prepend=0))
    bpm, first = grid(beatish, np.pad(lowd, (0, max(0, len(beatish) - len(lowd)))))
    beat = 60 / bpm
    n = int((len(x["drums"]) / SR - first) / beat)
    # which of the four beats starts the bar: where the bass and chords change, and the low drum lands
    chroma = librosa.feature.chroma_stft(y=x["bass"] + x["other"], sr=SR, hop_length=HOP)
    ce = [chroma[:, int((first + i * beat) * SR / HOP):int((first + (i + 1) * beat) * SR / HOP) + 1].mean(1) for i in range(n)]
    ce = np.array([c / (np.linalg.norm(c) + 1e-9) for c in ce])
    change = np.r_[0, 1 - (ce[1:] * ce[:-1]).sum(1)]
    S = np.abs(librosa.stft(x["drums"] + x["bass"], n_fft=2048, hop_length=HOP))[:12].sum(0)
    low = np.maximum(0, np.diff(S, prepend=0))
    kick = np.array([low[max(0, int((first + i * beat) * SR / HOP) - 2):int((first + i * beat) * SR / HOP) + 4].max(initial=0) for i in range(n)])
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    votes = [float(z(change)[k::4].mean() + 0.6 * z(kick)[k::4].mean()) for k in range(4)]
    k = int(np.argmax(votes))
    start = first + k * beat
    while start - 4 * beat >= -0.02:
        start -= 4 * beat
    bars = int((len(x["drums"]) / SR - start) / (4 * beat) + 0.05)
    hist = ce.sum(0)
    fit = [hist[[(r + d) % 12 for d in MAJOR]].sum() for r in range(12)]
    r = int(np.argmax(fit))
    level = {p: [round(float(np.sqrt((x[p][max(0, int((start + b * 4 * beat) * SR)):int((start + (b + 1) * 4 * beat) * SR)] ** 2).mean() + 1e-12)), 5) for b in range(bars)] for p in x}
    return dict(bpm=round(bpm, 3), start=round(start, 4), bars=bars, wander_ms=round(steady(beatish, bpm), 1), scale=[(r + d) % 12 for d in MAJOR],
                key=f"{NAMES[r]} major / {NAMES[(r + 9) % 12]} minor", level=level, bar_votes=[round(v, 2) for v in votes])
