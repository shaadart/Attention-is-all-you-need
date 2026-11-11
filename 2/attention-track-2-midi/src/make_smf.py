"""Bar-aligned Standard MIDI Files from the generator's absolute-time events.

The song's tempo curve becomes one tempo event per beat (960 PPQ), and each event's time is
mapped through that same quantised map, so every note keeps its human timing while sitting in
the right bar and beat in any DAW.
"""
import json
import struct
from song import *

PPQ = 960
EV = json.load(open(f"{OUT}/src/band_events.json"))
NBEATS = TOTAL_BARS * 4 + 8
us = [int(round((float(T(k + 1)) - float(T(k))) * 1e6)) for k in range(NBEATS)]
tk = np.arange(NBEATS + 1) * PPQ
ts = np.concatenate([[0.0], np.cumsum(np.array(us) / 1e6)])


def tick(t):
    return int(round(float(np.interp(t, ts, tk))))


def vlq(n):
    o = [n & 127]
    n >>= 7
    while n:
        o.insert(0, (n & 127) | 128)
        n >>= 7
    return bytes(o)


def track_bytes(ev):
    ev.sort(key=lambda e: (e[0], e[1]))
    out, last = bytearray(), 0
    for t, _, d in ev:
        out += vlq(t - last) + d
        last = t
    return bytes(out + vlq(0) + b"\xff\x2f\x00")


def tempo_track():
    ev = [(0, -3, b"\xff\x03" + vlq(len("Tempo")) + b"Tempo"), (0, -2, b"\xff\x58\x04\x04\x02\x18\x08")]
    for k, u in enumerate(us):
        ev.append((k * PPQ, -1, b"\xff\x51\x03" + struct.pack(">I", u)[1:]))
    for n, (a, e) in SEC.items():
        nm = n.encode()
        ev.append((a * 4 * PPQ, 0, b"\xff\x06" + vlq(len(nm)) + nm))
    return track_bytes(ev)


# (part name, generator stem, MIDI channel it used there, GM program)
PARTS = [("Bass", "Bass", 0, 33), ("Rhodes", "Rhodes", 0, 4), ("Piano", "Piano", 0, 0), ("Guitar", "Guitar", 0, 27),
         ("Guitar Mutes", "Guitar", 1, 28), ("Strings", "Strings", 0, 48), ("Trumpet", "Trumpet", 0, 56), ("Tenor", "Tenor", 0, 66),
         ("Trombone", "Trombone", 0, 57), ("Sarangi", "Sarangi", 0, 110), ("Bansuri", "Bansuri", 0, 73), ("Choir", "Choir", 0, 52)]


def part_track(name, stem, ch, prog):
    nm = name.encode()
    ev = [(0, -3, b"\xff\x03" + vlq(len(nm)) + nm), (0, -2, bytes([0xC0, prog])), (0, -2, bytes([0xB0, 7, 127])), (0, -2, bytes([0xB0, 11, 127]))]
    for t, order, d in EV[stem]["ev"]:
        d = bytes(d)
        if d[0] < 0x80 or (d[0] & 0x0F) != ch:
            continue
        st = d[0] & 0xF0
        if st == 0xB0 and d[1] in (7, 91, 93):
            continue
        ev.append((tick(t), order, bytes([st]) + d[1:]))
    return track_bytes(ev)


def smf(tracks):
    b = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ)
    for t in tracks:
        b += b"MTrk" + struct.pack(">I", len(t)) + t
    return b


if __name__ == "__main__":
    import os
    os.makedirs(f"{OUT}/midi/parts", exist_ok=True)
    tt = tempo_track()
    allp = [tt]
    for name, stem, ch, prog in PARTS:
        p = part_track(name, stem, ch, prog)
        allp.append(p)
        open(f"{OUT}/midi/parts/{name}.mid", "wb").write(smf([tt, p]))
    open(f"{OUT}/midi/attention-is-all-you-need-band.mid", "wb").write(smf(allp))
    worst = max(abs(float(np.interp(tick(t) / PPQ, np.arange(NBEATS + 1), ts)) - t) for s in EV.values() for t, _, _ in s["ev"][:400] if t >= 0)
    print("parts", len(PARTS), "tempo events", len(us), "worst round-trip error ms", round(worst * 1000, 4))
