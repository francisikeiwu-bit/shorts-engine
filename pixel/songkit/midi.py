"""Notes to and from .mid, so any note editor can open what the kit read. No library needed to write; mido reads edits back."""
import struct


def save(path, tracks, bpm):
    """tracks: {name: [[sixteenth, pitch, length in sixteenths, sureness], ...]}"""
    def vl(n):
        o = [n & 127]
        n >>= 7
        while n:
            o.insert(0, n & 127 | 128)
            n >>= 7
        return bytes(o)

    def chunk(ev):
        b, last = b"", 0
        for t, _, d in sorted(ev, key=lambda e: e[:2]):
            b += vl(t - last) + d
            last = t
        b += b"\0\xff\x2f\0"
        return b"MTrk" + struct.pack(">I", len(b)) + b

    parts = [chunk([(0, 0, b"\xff\x51\x03" + int(60e6 / bpm).to_bytes(3, "big"))])]
    for c, (name, ns) in enumerate(tracks.items()):
        ev = [(0, 0, b"\xff\x03" + bytes([len(name)]) + name.encode())]
        for s, m, d, *_ in ns:
            ev += [(int(s * 120), 2, bytes([0x90 | c, m, 100])), (int((s + d) * 120) - 1, 1, bytes([0x80 | c, m, 0]))]
        parts.append(chunk(ev))
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 1, len(parts), 480) + b"".join(parts))


def load(path):
    import mido
    f, out = mido.MidiFile(path), {}
    q = f.ticks_per_beat / 4
    for tr in f.tracks:
        t, on, ns = 0, {}, []
        for e in tr:
            t += e.time
            if e.type == "note_on" and e.velocity:
                on[e.note] = t
            elif e.type in ("note_off", "note_on") and e.note in on:
                s = on.pop(e.note)
                ns.append([round(s / q), e.note, max(1, round((t - s) / q)), 1.0])
        if ns:
            out[tr.name] = sorted(ns)
    return out
