"""Track 3's toy-piano phrase: the first four notes of its hook, at Track 3's 128 BPM, after our tone."""
from song import *
from make_smf import smf, tempo_track, track_bytes, tick, vlq
t0 = float(T(TONE)) + 1.6
NOTES = [(1.5, 3.27, 97, 101), (4.75, 2.23, 98, 59), (6.88, 2.10, 97, 56), (8.88, 2.6, 92, 41)]   # Take491 in test.ardour
nm = b"Track 3 Toy Piano"
ev = [(0, -3, b"\xff\x03" + vlq(len(nm)) + nm), (0, -2, bytes([0xB0, 7, 127])), (0, -2, bytes([0xB0, 11, 127])), (0, -2, bytes([0xB0, 64, 0]))]
for b, l, p, v in NOTES:
    s = t0 + (b - 1.5) * 60 / 128
    ev += [(tick(s), 2, bytes([0x90, p, v])), (tick(s + l * 60 / 128), 0, bytes([0x80, p, 0]))]
if __name__ == "__main__":
    open(f"{OUT}/midi/parts/Track 3 Toy Piano.mid", "wb").write(smf([tempo_track(), track_bytes(ev)]))
if __name__ == "__main__":
    open(f"{OUT}/tmp/end_seconds.txt", "w").write(f"{t0 + (8.88 - 1.5 + 2.6) * 60 / 128 + 2.2:.3f}")
if __name__ == "__main__":
    print("toy piano from", round(t0, 2), "s")
