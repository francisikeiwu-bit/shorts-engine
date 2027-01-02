"""Stages 6 to 8, play it: the read notes on console voices, over the song's own groove, following the scene plan. Then mix, master and measure."""
import subprocess
import tempfile
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

from arrange import MOODS
from common import PITCHES, audio
from voices import SR, Mix, chip_chord, drum, flt, note


def _speed(path, ratio):
    """The whole part at the new tempo, same pitch."""
    if abs(ratio - 1) < 1e-4:
        return audio(path, SR, mono=False)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-af", f"atempo={ratio:.6f}", "-ar", str(SR), "-ac", "2", f"{t}/a.wav"], check=True)
        return audio(f"{t}/a.wav", SR, mono=False)


def _octave(notes, want):
    m = np.median([n[1] for n in notes]) if notes else want
    return int(round((want - m) / 12)) * 12


def _walk(notes, sec, bars):
    """The hook's notes under one section: (sixteenth inside the section, pitch, length, previous pitch), looping the hook."""
    w, out = bars * 16, []
    a, z = sec["hook_beat"] * 4, sec["hook_beat"] * 4 + sec["beats"] * 4
    for lap in range(z // w + 1):
        prev = None
        for i, m, d, *_ in notes:
            s = i + lap * w
            if a <= s < z:
                out.append((s - a, m, min(d, z - s), prev if prev and prev[0] >= s - 1 else None))
            prev = (s + d, m)
    return out


def play(read, plan, style, length, parts, ai=None):
    """read = what the song gave: notes, bass, chords, hits, place, grid. Returns the separate tracks, not yet mixed."""
    if style.get("whole"):
        return whole(read, plan, length, parts)
    g, six = read["grid"], plan["beat"] / 4
    x = Mix(length)
    lead_k, up = style["lead"], _octave(read["notes"], style.get("lead_at", 76))
    real = {p: _speed(parts / f"{p}.wav", plan["ratio"]) for p in ("drums", "bass") if style["real_" + p] > 0}
    swing = read["hits"]["swing"]
    full = read
    at = lambda b, s: b * plan["beat"] + (s + (swing if s % 2 else 0)) * six
    laps = 0
    for n, sec in enumerate(plan["sections"]):
        read = full["passages"][sec["use"]]
        place = read["place"]
        w = place["bars"] * 16
        m, b0, total = MOODS[sec["mood"]], sec["beat"], sec["beats"] * 4
        nxt = plan["sections"][n + 1]["mood"] if n + 1 < len(plan["sections"]) else None
        grow = lambda s: 0.75 + 0.25 * s / total if m.get("rise") else 1.0
        lower = -12 if m.get("low") and up + np.median([q[1] for q in read["notes"]] or [72]) > 74 else 0
        kind = "triangle" if m.get("soft") else lead_k
        # the hook
        for s, p, d, prev in _walk(read["notes"], sec, place["bars"]):
            t, dur = at(b0, s), d * six * 0.97
            cut = [(t, dur)] if not (m.get("twice") and d >= 2) else [(t + k * six, six * 0.9) for k in range(d)]
            for t1, d1 in cut:
                q = p + up + lower
                v = note(kind, q, d1, style["steps"], fall=1.2 if d > 3 else 2.5, vib=style["vib"] if d1 > 0.28 else 0, scoop=0.6 if d > 2 and prev is None else 0,
                         frm=prev[1] + up + lower if prev else None, bend=m.get("bend", 0))
                if style.get("double") and kind != "triangle":
                    v = v * 0.75 + 0.45 * note(style["double"], q + 0.07, d1, style["steps"], fall=2, bend=m.get("bend", 0))
                g0 = m["lead"] * grow(s) * 0.3
                x.put("lead", t1, v, g0)
                for k, e in enumerate(style["echo"]):
                    x.put("echo", t1 + (k + 1) * 3 * six, v, g0 * e, pan=0.5 * (-1) ** k)
                if m["lead2"]:
                    x.put("lead", t1, note("pulse12", q + 12, d1, style["steps"], fall=4, bend=m.get("bend", 0)), g0 * 0.4 * m["lead2"], pan=0.25)
        # bass
        if style["real_bass"] < 1:
            ups = _octave(read["bass"], 36)
            for s, p, d, prev in _walk(read["bass"], sec, place["bars"]):
                v = note(style["bass"], p + ups, d * six * 0.95, style["steps"], fall=style.get("bass_fall", 1.5), frm=prev[1] + ups if prev else None, bend=m.get("bend", 0) * 0.5, top=2500, knock=style.get("bass_knock", 0))
                x.put("bass", at(b0, s), v, 0.34 * m["bass"] * (1 - style["real_bass"]) ** 0.5)
        # chords where the song strikes them, and running notes
        tune_on = {s for s, *_ in _walk(read["notes"], sec, place["bars"])}
        for s in range(total):
            i = (sec["hook_beat"] * 4 + s) % w
            ns = sorted(57 + (v - 57) % 12 for v in read["chords"][i // 8])
            h = read["hits"]["stab"][i]
            if m["chords"] and h and s not in tune_on:
                x.put("chords", at(b0, s), chip_chord(ns, six * style.get("stab_hold", 1.8), style["chord"], fall=5, steps=style["steps"]), 0.1 * h * m["chords"] * grow(s), pan=-0.3)
            if m["chords"] and style["pad"] and i % 8 == 0:
                x.put("pad", at(b0, s), chip_chord(ns, six * min(8, total - s) * 0.97, style["chord"], fall=0.8, steps=style["steps"]), 0.06 * m["chords"] * grow(s), pan=0.2)
            if m["arp"] and style.get("arp_gain", 1):
                x.put("arp", at(b0, s), note("pulse12", ns[s % 3] + 12 * (s // 3 % 2), six * 0.8, style["steps"], fall=12, top=5000), 0.055 * m["arp"] * style.get("arp_gain", 1) * grow(s), pan=0.45)
        for s, p, d, _ in _walk(read["inner"], sec, place["bars"]):  # the quieter notes around the tune
            x.put("inner", at(b0, s), note(style["inner"], p + (12 if p < 55 else 0), d * six * 0.95, style["steps"], fall=2.5, bend=m.get("bend", 0), top=5000), 0.12 * (0.4 + 0.6 * m["chords"]) * grow(s), pan=-0.35 if p % 2 else 0.35)
        # drums: hits where the song has them
        if style["real_drums"] < 1:
            for s in range(total):
                i = (sec["hook_beat"] * 4 + s) % w
                for name, g0, pan in (("kick", 0.6, 0), ("snare", 0.3, 0), ("hat", 0.13, 0.2), ("tom", 0.4, -0.15)):
                    h = read["hits"][name][i]
                    if h:
                        x.put(name if name == "kick" else "drums", at(b0, s), drum(name, style, read["hits"]["tom_at"][i]), g0 * (0.15 + 0.85 * h) * m["kick" if name == "kick" else "drums"] * (1 - style["real_drums"]) ** 0.5)
        # the song's own groove, from each repeat of the hook in turn
        beatn = int(plan["beat"] * SR)
        for p in real:
            k = 0
            while k < sec["beats"]:
                hb = (sec["hook_beat"] + k) % (place["bars"] * 4)
                run = min(sec["beats"] - k, place["bars"] * 4 - hb)
                src = place["again"][laps % len(place["again"])]
                laps += p == "bass" or "bass" not in real
                a = int((g["start"] / plan["ratio"] + (src * 4 + hb) * plan["beat"]) * SR)
                c = real[p][max(0, a):max(0, a) + run * beatn + 480].copy()
                if len(c) > 1000:
                    c[:120] *= np.linspace(0, 1, 120)[:, None]
                    c[-480:] *= np.linspace(1, 0, 480)[:, None]
                    i = int((b0 + k) * plan["beat"] * SR)
                    bus = x.bus.setdefault("real_" + p, np.zeros((x.n, 2)))
                    c = c[: x.n - i]
                    bus[i:i + len(c)] += c * (m["drums"] if p == "drums" else m["bass"]) * style["real_" + p]
                k += run
        # a change of scene is announced: a short roll into it, a splash on it
        if nxt in ("drop", "crisis", "build") and sec["beats"] >= 4:
            for k in range(8 if sec["beats"] >= 8 else 4):
                s = total - (8 if sec["beats"] >= 8 else 4) + k
                x.put("drums", at(b0, s), drum("snare", style), 0.08 + 0.02 * k)
        if n and sec["first"] and sec["mood"] not in ("calm", "end"):
            x.put("drums", at(b0, 0), drum("open", style), 0.3)
    if ai is not None:
        pad = np.zeros((x.n, 2))
        loop = int(place["bars"] * 4 * plan["beat"] * SR)
        for sec in plan["sections"]:
            i, n = int(sec["beat"] * plan["beat"] * SR), int(sec["beats"] * plan["beat"] * SR)
            idx = (np.arange(n) + int(sec["hook_beat"] * plan["beat"] * SR)) % min(loop, len(ai))
            seg = ai[idx] * MOODS[sec["mood"]]["ai"]
            e = min(480, n // 2)
            seg[:e] *= np.linspace(0, 1, e)[:, None]
            seg[n - e:] *= np.linspace(1, 0, e)[:, None]
            seg = seg[: x.n - i]
            pad[i:i + len(seg)] += seg
        x.bus["ai"] = pad
    return x


def whole(read, plan, length, parts):
    """Style "original": the song itself, untouched where it can be. Scenes pull its own parts up and down, and the cuts fall on its beats."""
    g, beat, x = read["grid"], plan["beat"], Mix(length)
    song = _speed(read["song"], plan["ratio"])
    part = {p: _speed(parts / f"{p}.wav", plan["ratio"]) for p in ("drums", "bass", "vocals")}
    sung = np.mean(g["level"]["vocals"]) > 0.15 * np.mean(g["level"]["other"])
    shape = dict(intro=(0.5, 0.8), groove=(1, 1), build=(1, 1), drop=(1.1, 1.1), dark=(0.7, 1.15), crisis=(1.15, 1.15), calm=(0.1, 0.6), end=(0.7, 1))
    out, zero, turn = np.zeros((x.n + SR, 2)), (g["start"] / plan["ratio"]), {}
    for sec in plan["sections"]:
        place, k = read["passages"][sec["use"]]["place"], 0
        bars = place["bars"] * 4
        dr, ba = shape[sec["mood"]]
        while k < sec["beats"]:
            hb = (sec["hook_beat"] + k) % bars
            run = min(sec["beats"] - k, bars - hb)
            lap = turn.get(sec["use"], 0)
            src = place["again"][lap % len(place["again"])]
            turn[sec["use"]] = lap + (hb + run == bars)
            a, n, e = int((zero + (src * 4 + hb) * beat) * SR), int(run * beat * SR), 720
            cut = lambda v: np.pad(v, ((e, 2 * e), (0, 0)))[max(0, a):a + n + 2 * e]  # 15 ms of overlap on both sides
            c = cut(song) + (dr - 1) * cut(part["drums"]) + (ba - 1) * cut(part["bass"]) - (cut(part["vocals"]) if sung else 0)
            f = np.ones(len(c))
            f[:e], f[-e:] = np.sin(np.linspace(0, np.pi / 2, e)) ** 2, np.cos(np.linspace(0, np.pi / 2, e)) ** 2
            if sec["mood"] == "dark":
                c = 0.4 * c + 0.6 * flt(c, "low", 1400)
            if sec["mood"] == "build":
                c = c + np.linspace(0, 0.5, len(c))[:, None] * flt(c, "high", 2500)
            i = int((sec["beat"] + k) * beat * SR) - e
            c = c * f[:, None]
            if i < 0:
                c, i = c[-i:], 0
            c = c[: len(out) - i]
            out[i:i + len(c)] += c
            k += run
    x.bus["whole"] = out[: x.n]
    return x


def _norm(b, db):
    """Set a track's loudness by the parts where it plays."""
    r = np.sqrt(np.convolve((b ** 2).mean(1), np.ones(4800) / 4800, "same")[::480])
    live = r[r > r.max() * 0.15] if r.max() > 0 else r
    return b * (10 ** (db / 20) / (np.sqrt((live ** 2).mean()) + 1e-9))


def _pump(n, plan, depth):
    """Everything but the tune ducks a little under each beat, as club records do."""
    t = np.arange(n) / SR
    return (1 - depth * np.exp(-(t % plan["beat"]) * 14))[:, None]


def limit(x, top=0.89):
    """Look-ahead limiter on 5 ms steps."""
    hop = 240
    n = len(x) // hop + 1
    pk = np.array([np.abs(x[i * hop:(i + 1) * hop]).max(initial=0) for i in range(n)])
    pk = np.maximum(np.maximum(pk, np.r_[pk[1:], 0]), np.r_[0, pk[:-1]])
    need = np.minimum(1, top / (pk + 1e-9))
    g = np.ones(n)
    for i in range(n - 2, -1, -1):
        need[i] = min(need[i], need[i + 1] + 0.12)
    for i in range(1, n):
        g[i] = min(need[i], g[i - 1] + 0.02)
    return np.clip(x * np.interp(np.arange(len(x)), np.arange(n) * hop, g)[:, None], -top, top)


def lufs(x):
    import pyloudnorm
    return float(pyloudnorm.Meter(SR).integrated_loudness(x))


def heard(mix, read, plan, up):
    """How often the tune's own note is the loudest thing in its range when the finished mix is read back."""
    y = librosa.resample(mix.mean(1), orig_sr=SR, target_sr=22050)
    C = np.abs(librosa.cqt(y, sr=22050, hop_length=512, fmin=librosa.midi_to_hz(60), n_bins=40))
    six, ok = plan["beat"] / 4, []
    for sec in plan["sections"]:
        for s, p, d, _ in _walk(read["passages"][sec["use"]]["notes"], sec, read["passages"][sec["use"]]["place"]["bars"]):
            a = (sec["beat"] * 4 + s) * six
            i, j = int((a + 0.02) * 22050 / 512), int((a + min(d, 4) * six * 0.8) * 22050 / 512) + 1
            v = C[:, i:j].mean(1) if j <= C.shape[1] else None
            if v is not None:
                ok += [(60 + v.argmax()) % 12 == p % 12] * d
    return float(np.mean(ok)) if ok else 0.0


def balance(x, read, plan, style, song):
    lv = dict(lead=-20, kick=-19, drums=-25, real_drums=-19, bass=-20, real_bass=-20, chords=-29, inner=-27, pad=-35, arp=-34, ai=-31)
    lv.update(style.get("levels", {}))
    for k, v in style.get("offsets", {}).items():
        lv[k] += v
    if "real_drums" in x.bus:
        lv["kick"], lv["drums"] = lv["kick"] - 4, lv["drums"] - 3
    if "real_bass" in x.bus and "bass" in x.bus:
        lv["bass"] -= 5
    duck = _pump(x.n, plan, style["pump"])
    gain = 10 ** (lv["lead"] / 20) / (np.sqrt((x.bus["lead"][np.abs(x.bus["lead"]).sum(1) > 1e-3] ** 2).mean()) + 1e-9)
    bus = {}
    for k, b in x.bus.items():
        if k in ("lead", "echo"):
            continue
        b = _norm(b, lv[k])
        if k in ("ai", "chords", "pad", "inner"):
            b = flt(b, "high", 180)
        if k == "ai":
            b = flt(b, "low", 3500)
        bus[k] = b * duck if k not in ("kick", "real_drums", "drums") else b
    lead = flt(x.bus["lead"] * gain + flt(x.bus.get("echo", np.zeros((x.n, 2))), "low", 3500) * gain, "high", 150)
    rest, moved = sum(bus.values()), {}
    score = lambda r: groove_match(r + lead * 0.7, read, plan, song)
    best = score(rest)
    for k in sorted(set(bus) - {"ai", "pad", "inner"}):  # one track at a time, never more than 5 dB from its usual place
        for db in (5, -5, 2.5, -2.5):
            r = rest + bus[k] * (10 ** (db / 20) - 1)
            v = score(r)
            if v > best + 0.01:
                best, rest, moved[k] = v, r, db
                break
    low = lambda r: (flt(r, "low", 250) ** 2).sum() / ((r + lead) ** 2).sum()
    for _ in range(6):  # phones have small speakers: the weight under 250 Hz may not swallow the rest
        if low(rest) < style.get("weight", 0.6):
            break
        rest = rest - 0.16 * flt(rest, "low", 200, 1)
    up, lift = 0, -5
    for _ in range(8):
        y = rest + lead * 10 ** (lift / 20)
        h = heard(y, read, plan, up)
        if h >= 0.88:
            break
        lift += 1.5
    if style.get("room"):  # a small, dark room around the tune and the inner notes
        t = np.arange(int(0.7 * SR)) / SR
        ir = np.random.default_rng(3).normal(0, 1, (len(t), 2)) * np.exp(-t * 9)[:, None]
        wet = np.stack([fftconvolve((lead + bus.get("inner", 0) + bus.get("chords", 0))[:, c], ir[:, c])[: x.n] for c in (0, 1)], 1)
        y = y + style["room"] * flt(flt(wet, "high", 300), "low", 4000) / np.sqrt((ir ** 2).sum(0).mean())
    return y, dict(tune_leads=round(h, 2), tune_lift_db=lift, moved_db=moved)


def mix(x, read, plan, style, song):
    """Balance by measurement. First the band is set so that its accents fall as the song's do, then the tune is raised until it is the strongest line."""
    if "whole" in x.bus:
        y, info = _norm(x.bus["whole"], -16), dict(tune_leads=None)
    else:
        y, info = balance(x, read, plan, style, song)
    for sec in plan["sections"]:  # scenes that go wrong: the sound itself breaks up, more towards the end of the scene
        c = MOODS[sec["mood"]].get("crush")
        if c:
            a, z = int(sec["beat"] * plan["beat"] * SR), min(x.n, int((sec["beat"] + sec["beats"]) * plan["beat"] * SR))
            seg, k = y[a:z], np.linspace(0, c, z - a)[:, None]
            y[a:z] = seg * (1 - k) + k * 0.5 * np.tanh(4 * np.repeat(seg[::6], 6, 0)[: z - a])
    t = np.arange(x.n) / SR / plan["beat"]
    want = [MOODS[c["mood"]]["db"] for c in plan["sections"]]
    have = [20 * np.log10(np.sqrt((y[int(c["beat"] * plan["beat"] * SR):int((c["beat"] + c["beats"]) * plan["beat"] * SR)] ** 2).mean()) + 1e-6) for c in plan["sections"]]
    knots = [(c["beat"] + e, w - h) for c, w, h in zip(plan["sections"], want, have) for e in (0.1, c["beats"] - 0.1)]
    shift = np.interp(t, *zip(*knots))  # each scene at its own loudness, changing within a fifth of a beat
    y = y * 10 ** ((shift - shift.mean()) / 20)[:, None]
    y = flt(y, "high", 28)
    y = np.tanh(y * 1.15) / 1.15
    for _ in range(3):
        y = limit(y * 10 ** ((style.get("loud", -14) - lufs(y)) / 20))
    f = int(0.02 * SR)
    y[:f // 4] *= np.linspace(0, 1, f // 4)[:, None]
    y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y, info


def _hits(y, sr, t0, six, n):
    e = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    v = []
    for i in range(n):
        a = (t0 + i * six) * sr / 256
        v.append(e[max(0, int(a - 2)):int(a + 3) + 1].max(initial=0))
    return np.array(v)


def groove_match(y, read, plan, song):
    """Accents on every sixteenth, ours against the song's, over the scenes that carry the full band. 1 = the same rhythm."""
    g, got = read["grid"], []
    if "accents" not in read:
        a = audio(song, 22050)
        read["accents"] = [np.mean([_hits(a, 22050, g["start"] + b * 240 / g["bpm"], 15 / g["bpm"], p["place"]["bars"] * 16) for b in p["place"]["again"]], 0) for p in read["passages"]]
    m = librosa.resample(y.mean(1), orig_sr=SR, target_sr=22050)
    for u, ref in enumerate(read["accents"]):
        w = len(ref)
        acc = np.zeros(w), np.zeros(w)
        for s in plan["sections"]:
            if s["mood"] in ("groove", "build", "drop", "dark") and s["use"] == u:
                h = _hits(m, 22050, s["beat"] * plan["beat"], plan["beat"] / 4, s["beats"] * 4)
                np.add.at(acc[0], (s["hook_beat"] * 4 + np.arange(len(h))) % w, h)
                np.add.at(acc[1], (s["hook_beat"] * 4 + np.arange(len(h))) % w, 1)
        k = acc[1] > 0
        if k.sum() > 15:
            got.append((float(np.corrcoef(acc[0][k] / acc[1][k], ref[k])[0, 1]), acc[1].sum()))
    return sum(a * b for a, b in got) / sum(b for _, b in got) if got else 0.0


def gaps(y):
    """Longest near-silence, and how much the loudness jumps from one second to the next."""
    r = np.sqrt((y[: len(y) // 2400 * 2400].reshape(-1, 2400, 2) ** 2).mean((1, 2)))
    q, best = 0, 0
    for v in r:
        q = q + 1 if v < 0.01 else 0
        best = max(best, q)
    s = 20 * np.log10(np.sqrt((r[: len(r) // 20 * 20].reshape(-1, 20) ** 2).mean(1)) + 1e-6)
    return best * 0.05, float(np.abs(np.diff(s)).max(initial=0))


def save(path, y):
    sf.write(path, y, SR, subtype="PCM_16")
