#!/usr/bin/env python3
"""E2 · notes as light. Read the v8 Ardour session and its sources (read-only) and write
data/track2_notes.js: AIAYN.notes = {tracks: {id: [[sec, note, vel, dur], ...]}, ...}.

sec = seconds on the song clock (bar 1 = 0), the clock A.secAtBar uses.
MIDI tracks come from interchange/*/midifiles (Standard MIDI Files, parsed here: mido is not installed).
Audio-only tracks (key clicks, ghost, crowd) take region positions from the XML and onsets from the
region's source WAV, the way screens/studio/tools/build_data.py does it for Track III's key clicks.

    python3 screens/simulations/_build/notes.py
"""
import json, struct, sys, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[1]
SESS = REPO / "2" / "Track2_Ardour"
XML = SESS / "AIAYN_Track2_v8.ardour"
MIDI = SESS / "interchange" / "Track2_Ardour" / "midifiles"
WAVS = SESS / "interchange" / "Track2_Ardour" / "audiofiles"
OUT = HERE / "data" / "track2_notes.js"
TICKS = 1920  # Ardour's beat time: "b<ticks>" positions, 1920 per quarter

# id -> (playlist name prefix, kind). Kit map for the drums: 36 kick, 38 snare, 42/44/46 hats, 49/57 crash, 51 ride
TRACKS = {
    "01": ("01 Drums A", "midi"), "01b": ("01b Drums B", "midi"), "03": ("03 Rhodes", "midi"),
    "04": ("04 Chip Arp", "midi"), "08": ("08 Robot Choir", "midi"), "17": ("17 Violin", "midi"),
    "18": ("18 Flute", "midi"), "13": ("13 Toy Piano", "midi"), "14": ("14 Music Box", "midi"),
    "21": ("21 KEY CLICKS", "audio"), "19": ("19 GHOST", "audio"), "24": ("24 CROWD", "audio"),
}
NAMES = {"01": "drums A", "01b": "drums B", "03": "rhodes", "04": "chip arp", "08": "robot choir", "17": "violin",
         "18": "flute", "13": "toy piano", "14": "music box", "21": "key clicks", "19": "ghost", "24": "crowd"}


def tempo_map(root):
    tm = root.find("TempoMap"); spc = float(tm.get("superclocks-per-second"))
    segs = []
    for t in tm.find("Tempos"):
        q = t.get("quarters").split(":"); segs.append((int(q[0]) + int(q[1]) / TICKS, int(t.get("sclock")) / spc, float(t.get("npm"))))
    for t in segs: assert t[0] >= 0
    def sec_at_q(q):
        s = segs[0]
        for x in segs:
            if q >= x[0]: s = x
        return s[1] + (q - s[0]) * 60 / s[2]
    def q_at_sec(sec):
        s = segs[0]
        for x in segs:
            if sec >= x[1]: s = x
        return s[0] + (sec - s[1]) * s[2] / 60
    return spc, sec_at_q, q_at_sec


def timepos(s, spc, sec_at_q):
    """Ardour 9 timepos: 'a<superclock>' (audio time) or 'b<ticks>' (beat time) -> seconds."""
    return int(s[1:]) / spc if s[0] == "a" else sec_at_q(int(s[1:]) / TICKS)


def span(s):  # "<len>@<pos>" -> (len, pos) strings, each with its own a/b prefix
    a, b = s.split("@"); return a, b


def read_smf(path):
    """Notes of a Standard MIDI File: [(tick, note, vel, dur_ticks)], plus its division."""
    d = path.read_bytes(); assert d[:4] == b"MThd"
    fmt, ntrk, div = struct.unpack(">HHH", d[8:14]); assert not div & 0x8000, "SMPTE time not handled"
    p, notes = 14, []
    for _ in range(ntrk):
        assert d[p:p + 4] == b"MTrk"; ln = struct.unpack(">I", d[p + 4:p + 8])[0]; p += 8; end = p + ln
        tick, run, on = 0, 0, {}
        def vlq():
            nonlocal p
            v = 0
            while True:
                b = d[p]; p += 1; v = (v << 7) | (b & 0x7F)
                if not b & 0x80: return v
        while p < end:
            tick += vlq(); st = d[p]
            if st == 0xFF: p += 2; n = vlq(); p += n; continue                 # meta (Ardour writes ff7f note ids)
            if st in (0xF0, 0xF7): p += 1; n = vlq(); p += n; continue         # sysex
            if st & 0x80: run = st; p += 1
            hi, n2 = run & 0xF0, (1 if run & 0xF0 in (0xC0, 0xD0) else 2)
            a, b = d[p], (d[p + 1] if n2 == 2 else 0); p += n2
            if hi == 0x90 and b > 0: on.setdefault(a, []).append((tick, b))
            elif hi == 0x80 or (hi == 0x90 and b == 0):
                if on.get(a): t0, v = on[a].pop(0); notes.append((t0, a, v, tick - t0))
        for a, l in on.items():
            for t0, v in l: notes.append((t0, a, v, 0))
        p = end
    return sorted(notes), div


def read_wav(path):
    """Mono float32 samples and rate. Handles PCM 16/24/32 and IEEE float (format 3), which wave cannot."""
    d = path.read_bytes(); assert d[:4] == b"RIFF" and d[8:12] == b"WAVE"
    p, fmt, data = 12, None, None
    while p < len(d) - 8:
        cid, ln = d[p:p + 4], struct.unpack("<I", d[p + 4:p + 8])[0]
        if cid == b"fmt ": fmt = struct.unpack("<HHIIHH", d[p + 8:p + 24])
        if cid == b"data": data = d[p + 8:p + 8 + ln]
        p += 8 + ln + (ln & 1)
    tag, ch, sr, _, _, bits = fmt
    if tag == 0xFFFE: tag = 3 if bits == 32 and b"\x03\x00\x00\x00\x00\x00\x10\x00" in d[:200] else 1
    if tag == 3: x = np.frombuffer(data, "<f4" if bits == 32 else "<f8").astype(np.float32)
    elif bits == 16: x = np.frombuffer(data, "<i2").astype(np.float32) / 32768
    elif bits == 24:
        b = np.frombuffer(data, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16); x = (np.where(v >= 0x800000, v - 0x1000000, v)).astype(np.float32) / 0x800000
    elif bits == 32: x = np.frombuffer(data, "<i4").astype(np.float32) / 2 ** 31
    else: raise ValueError(f"{path.name}: {bits}-bit PCM")
    return x.reshape(-1, ch).mean(axis=1), sr


def onsets(x, sr, hop_s=0.005, refract_s=0.095, k=6.0, floor=0.015, smooth=False):
    """Peak-picked first-difference envelope (build_data.py's key-click method). smooth=True for voices."""
    sig = np.abs(x) if smooth else np.abs(np.diff(x, prepend=x[0]))
    hop = int(sr * hop_s); n = len(sig) // hop
    env = (np.sqrt((sig[: n * hop] ** 2).reshape(n, hop).mean(1)) if smooth else sig[: n * hop].reshape(n, hop).max(1))
    if smooth: env = np.maximum(0, np.diff(env, prepend=env[0]))   # rises in level, not the level
    thr = max(floor, float(np.percentile(env, 60)) * k); ref = max(1, int(refract_s / hop_s)); mx = float(env.max()) or 1
    out, i = [], 1
    while i < len(env) - 1:
        if env[i] >= thr and env[i] >= env[i - 1] and env[i] >= env[i + 1]:
            out.append((i * hop / sr, float(env[i] / mx))); i += ref
        else: i += 1
    return out


def main():
    root = ET.parse(XML).getroot()
    spc, sec_at_q, q_at_sec = tempo_map(root)
    sources = {s.get("id"): s.get("name") for s in root.find("Sources")}
    playlists = list(root.find("Playlists"))
    tracks, meta = {}, {}
    for tid, (prefix, kind) in TRACKS.items():
        pl = next((x for x in playlists if x.get("name").startswith(prefix)), None)
        regs = pl.findall("Region") if pl is not None else []
        rows, info = [], []
        for rg in regs:
            ln, pos = span(rg.get("length")); start = rg.get("start"); muted = rg.get("muted") == "1"
            src = sources[rg.get("source-0")]; info.append({"region": rg.get("name"), "source": src, "muted": muted})
            if kind == "midi":
                notes, div = read_smf(MIDI / src)
                q0 = int(pos[1:]) / TICKS if pos[0] == "b" else q_at_sec(int(pos[1:]) / spc)
                qs = int(start[1:]) / TICKS; qlen = int(ln[1:]) / TICKS
                for tk, n, v, dt in notes:
                    q = tk / div - qs
                    if q < 0 or q >= qlen: continue
                    s0 = sec_at_q(q0 + q); s1 = sec_at_q(q0 + q + dt / div)
                    rows.append([round(s0, 4), n, v, round(s1 - s0, 4)])
            else:
                x, sr = read_wav(WAVS / src)
                p0, off, L = timepos(pos, spc, sec_at_q), timepos(start, spc, sec_at_q), timepos(ln, spc, sec_at_q)
                voice = tid == "19"
                for ts, v in onsets(x[int(off * sr): int((off + L) * sr)], sr, smooth=voice, refract_s=0.25 if voice else 0.095, k=4 if voice else 6, floor=0.002 if voice else 0.015):
                    rows.append([round(p0 + ts, 4), 0, round(127 * v), 0])
        rows.sort(); tracks[tid] = rows
        meta[tid] = {"name": NAMES[tid], "kind": kind, "count": len(rows), "regions": info}
        print(f"{tid:>3} {NAMES[tid]:<12} {kind:<5} {len(rows):5d} events" + ("  (all regions muted)" if info and all(r["muted"] for r in info) else "") + ("  (EMPTY)" if not rows else ""))

    # check: the session's own markers against A.TEMPO (lib/aiayn.js) at five bars
    A_TEMPO = [[0, 128], [200, 122], [208, 125], [216, 128], [220, 126], [221, 122], [222, 118], [223, 113], [224, 128], [264, 127], [265, 125.17],
               [266, 122.8], [267, 120], [268, 116.82], [269, 113.3], [270, 109.48], [271, 105.37], [272, 101], [273, 96.38], [274, 91.52],
               [275, 86.43], [276, 81.13], [277, 75.62], [278, 69.91], [279, 64]]
    def a_sec_at_bar(bar):
        q, t = (bar - 1) * 4, 0.0
        for i, (qq, bpm) in enumerate(A_TEMPO):
            q1 = A_TEMPO[i + 1][0] if i + 1 < len(A_TEMPO) else 1e9
            if q < q1: return t + (q - qq) * 60 / bpm
            t += (q1 - qq) * 60 / bpm
    worst = 0
    for bar in (9, 21, 51, 54, 72):
        s, a = sec_at_q((bar - 1) * 4), a_sec_at_bar(bar); worst = max(worst, abs(s - a))
        print(f"  bar {bar:>2}: session {s:8.4f} s · A.secAtBar {a:8.4f} s · diff {1000 * (s - a):+.1f} ms")
    assert worst < 0.025, "A.TEMPO drifts from the session's tempo map by more than half a frame"

    OUT.write_text("/* generated by _build/notes.py from 2/Track2_Ardour/AIAYN_Track2_v8.ardour (read-only). Do not edit.\n"
                   "   tracks[id] = [[sec, note, vel, dur], ...] on the song clock (bar 1 = 0). Audio tracks: note 0, vel = onset strength. */\n"
                   "window.AIAYN = window.AIAYN || {};\nAIAYN.notesData = " + json.dumps({"session": XML.name, "tracks": tracks, "meta": meta}, separators=(",", ":")) + ";\n")
    print(f"wrote {OUT.relative_to(HERE.parent.parent)} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    sys.exit(main())
