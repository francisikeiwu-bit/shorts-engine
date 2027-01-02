"""Stage 3, read: what notes does one part play? Three readers look at the same part and their answers land on one grid of sixteenths.
Basic Pitch marks notes and their starts, CREPE follows a single voice, and the plain spectrum says how loud each pitch is.
Output: E[sixteenth, pitch] = how strongly that pitch sounds there, O[sixteenth, pitch] = how strongly a note starts there."""
import glob
import os
import warnings

import librosa
import numpy as np

from common import PITCHES, audio

warnings.filterwarnings("ignore")
LO = int(PITCHES[0])


def _basic(path):
    import contextlib
    import io

    import basic_pitch
    from basic_pitch.inference import Model, predict
    global _M
    if "_M" not in globals():
        _M = Model(glob.glob(os.path.dirname(basic_pitch.__file__) + "/saved_models/icassp_2022/*.onnx")[0])
    with contextlib.redirect_stdout(io.StringIO()):
        o, _, events = predict(str(path), _M, minimum_note_length=60)
    return o["note"], o["onset"], [(float(a), float(b), int(m), float(v)) for a, b, m, v, *_ in events]


def _cut(a, lo):
    return np.pad(a, ((0, 0), (max(0, -lo), 0)))[:, max(0, lo):max(0, lo) + len(PITCHES)]


def _crepe(x16, model, fmin=65, fmax=1400):
    import torch
    import torchcrepe
    torch.set_num_threads(os.cpu_count())
    p, c = torchcrepe.predict(torch.tensor(x16.astype(np.float32))[None], 16000, 160, fmin, fmax, model, return_periodicity=True, batch_size=2048, device="cpu", decoder=torchcrepe.decode.weighted_argmax)
    loud = librosa.feature.rms(y=x16, frame_length=1024, hop_length=160)[0][: p.shape[1]]
    c = c[0].numpy() * (loud > 0.04 * np.percentile(loud, 99))
    return 69 + 12 * np.log2(p[0].numpy() / 440), c


def read(path, g, model="tiny", down=0):
    """g is the grid from listen(). Returns E, O, share (how much of the time there is a clear single pitch), glide, events. down = look that many semitones lower (for bass)."""
    six = 15 / g["bpm"]
    n = g["bars"] * 16
    at = g["start"] + np.arange(n) * six
    note, on, events = _basic(path)
    fps = 22050 / 256
    # Basic Pitch stitches windows of 2 s; its own clock drifts a little, so take the frame rate from the file length
    x = audio(path, 22050)
    fps = len(note) / (len(x) / 22050) if abs(len(note) / (len(x) / 22050) - fps) < 2 else fps
    lo, low, notes_ = LO - down - 21, LO - down, PITCHES - down
    N, S = _cut(note, lo), _cut(on, lo)
    idx = lambda t: np.clip((t * fps).astype(int), 0, len(N) - 1)
    C = np.abs(librosa.vqt(x, sr=22050, hop_length=256, fmin=librosa.midi_to_hz(low), n_bins=len(PITCHES) + 24, gamma=24)).T
    raw = C
    C = C[:, : len(PITCHES)] * 0.7 + 0.3 * np.sqrt(C[:, : len(PITCHES)] * C[:, 12:12 + len(PITCHES)])
    C = C / (np.percentile(C.max(1), 95) + 1e-9)
    cf = 22050 / 256
    f0, sure = _crepe(librosa.resample(x, orig_sr=22050, target_sr=16000), model, 32 if down else 65, 500 if down else 1400)
    E, O = np.zeros((n, len(PITCHES))), np.zeros((n, len(PITCHES)))
    late = 0.015  # the reader marks starts a touch late
    for k in range(len(PITCHES)):  # every start goes to the one sixteenth nearest to it, never to two
        v = S[:, k]
        pk = np.where((v[1:-1] > 0.15) & (v[1:-1] >= v[:-2]) & (v[1:-1] > v[2:]))[0] + 1
        for q in pk:
            i = int(round((q / fps - late - g["start"]) / six))
            if 0 <= i < n:
                O[i, k] = max(O[i, k], v[q])
    rise, many, single = np.zeros_like(O), np.zeros_like(E), np.zeros_like(E)
    one, slide = np.zeros(n), np.zeros(n)
    for i, t in enumerate(at):
        a, b = int(idx(np.array(t + 0.15 * six))), int(idx(np.array(t + 0.95 * six))) + 1
        bp = N[a:b].mean(0)
        h = lambda u, v: raw[max(0, int((t + u * six) * cf)):int((t + v * six) * cf) + 1]
        if len(h(0, 0.7)) and len(h(-0.6, 0.05)):  # a real strike gets louder; an echo or a held note does not
            up = np.clip(20 * np.log10((h(0, 0.7).max(0) + 1e-6) / (h(-0.6, 0.05).min(0) + 1e-6)) / 10, 0, 1)
            rise[i] = np.cbrt(up[: len(PITCHES)] * up[12:12 + len(PITCHES)] * up[19:19 + len(PITCHES)])  # the note and its overtones together
        k = C[max(0, int((t + 0.15 * six) * cf)):int((t + 0.95 * six) * cf) + 1]
        amp = np.clip(k.mean(0), 0, 1) if len(k) else 0
        a, b = int((t + 0.1 * six) * 100), int((t + six) * 100) + 1
        v, c = f0[a:b], sure[a:b]
        cr = np.zeros(len(PITCHES))
        ok = c > 0.3
        if ok.sum() >= 2:
            m = np.median(v[ok])
            cr = np.exp(-0.5 * ((notes_ - m) / 0.45) ** 2) * c[ok].mean() * ok.mean()
            one[i], slide[i] = c[ok].mean() * ok.mean(), np.ptp(v[ok])
        many[i], single[i] = 0.55 * bp + 0.45 * np.sqrt(amp) * (bp > 0.12), cr
    # one voice or several? For a lone singer the pitch follower is the better witness, for stacked instruments the note reader is
    here = (many.max(1) > 0.25) | (one > 0.25)
    lone = float(one[here].mean()) if here.any() else 0.0
    a = np.clip(0.9 * lone, 0.25, 0.7)
    E = (1 - a) * many + a * single
    top = E.max(1)
    E *= np.clip(0.8 / (np.percentile(top[top > 0.2], 70) + 1e-9), 1, 1.8) if (top > 0.2).any() else 1
    return dict(E=E, O=np.sqrt(O * rise), rise=rise, one=one, slide=slide, lone=lone, events=events)
