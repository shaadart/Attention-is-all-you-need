"""Converts General MIDI presets of an SF2 soundfont into SFZ instruments for sfizz.

Each sample a preset uses is written once as a WAV, and every zone becomes an SFZ region with
the SF2 generators translated: key/velocity ranges, root key and tuning, attenuation, pan,
volume envelope, filter with its envelope and LFO, vibrato, and loops.
"""
import os
import struct
import sys
import wave

import numpy as np

SF2 = "/usr/share/soundfonts/FluidR3_GM.sf2"
ATTEN_SCALE = 0.4      # fluidsynth reads initialAttenuation at 0.4 dB per unit (EMU behaviour)

DEFAULTS = {8: 13500, 9: 0, 21: -12000, 22: 0, 23: -12000, 24: 0, 25: -12000, 26: -12000, 27: -12000, 28: -12000,
            29: 0, 30: -12000, 33: -12000, 34: -12000, 35: -12000, 36: -12000, 37: 0, 38: -12000, 48: 0, 51: 0,
            52: 0, 56: 100, 58: -1, 17: 0, 0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 12: 0, 45: 0, 50: 0, 5: 0, 6: 0, 7: 0,
            10: 0, 11: 0, 13: 0, 31: 0, 32: 0, 39: 0, 40: 0, 54: 0, 57: 0}
INST_ONLY = {0, 1, 2, 3, 4, 12, 45, 50, 46, 47, 54, 57, 58}
RANGE = {43, 44}


def chunks(data, off, end):
    while off + 8 <= end:
        cid, size = data[off:off + 4], struct.unpack("<I", data[off + 4:off + 8])[0]
        yield cid, off + 8, size
        off += 8 + size + (size & 1)


class SoundFont:
    def __init__(self, path):
        d = open(path, "rb").read()
        self.d = d
        for cid, o, s in chunks(d, 12, len(d)):
            if cid == b"LIST":
                kind = d[o:o + 4]
                for sid, so, ss in chunks(d, o + 4, o + s):
                    if kind == b"sdta" and sid == b"smpl":
                        self.smpl = np.frombuffer(d, "<i2", ss // 2, so)
                    elif kind == b"pdta":
                        setattr(self, sid.decode(), d[so:so + ss])
        u = lambda b, f, n: [struct.unpack(f, b[i:i + n]) for i in range(0, len(b) - n + 1, n)]
        self.ph = [(nm.split(b"\0")[0].decode("latin1"), pre, bank, bag) for nm, pre, bank, bag, *_ in u(self.phdr, "<20sHHHIII", 38)]
        self.pb = [x[0] for x in u(self.pbag, "<HH", 4)]
        self.pg = u(self.pgen, "<Hh", 4)
        self.pgr = u(self.pgen, "<HBB", 4)
        self.ins = [(nm.split(b"\0")[0].decode("latin1"), bag) for nm, bag in u(self.inst, "<20sH", 22)]
        self.ib = [x[0] for x in u(self.ibag, "<HH", 4)]
        self.ig = u(self.igen, "<Hh", 4)
        self.igr = u(self.igen, "<HBB", 4)
        self.sh = [(nm.split(b"\0")[0].decode("latin1"), *rest) for nm, *rest in u(self.shdr, "<20sIIIIIBbHH", 46)]

    def zones(self, bags, gens, granges, a, b, term):
        out, glob = [], {}
        for z in range(a, b):
            g, rr = {}, {}
            for k in range(bags[z], bags[z + 1]):
                op, amt = gens[k]
                if op in RANGE:
                    rr[op] = granges[k][1:]
                else:
                    g[op] = amt
            g.update({k: v for k, v in rr.items()})
            if term not in g:
                if z == a:
                    glob = g
                continue
            out.append(g)
        return glob, out

    def preset(self, bank, prog):
        i = next(k for k, p in enumerate(self.ph[:-1]) if p[1] == prog and p[2] == bank)
        pglob, pz = self.zones(self.pb, self.pg, self.pgr, self.ph[i][3], self.ph[i + 1][3], 41)
        regions = []
        for z in pz:
            pz_full = {**pglob, **z}
            inst = pz_full[41]
            iglob, iz = self.zones(self.ib, self.ig, self.igr, self.ins[inst][1], self.ins[inst + 1][1], 53)
            for y in iz:
                g = {**DEFAULTS, **iglob, **y}
                for op, v in pz_full.items():
                    if op in RANGE or op in INST_ONLY or op in (41, 53):
                        continue
                    g[op] = g.get(op, 0) + v
                kr = isect(g.get(43, (0, 127)), pz_full.get(43, (0, 127)))
                vr = isect(g.get(44, (0, 127)), pz_full.get(44, (0, 127)))
                if kr and vr:
                    g[43], g[44] = kr, vr
                    regions.append(g)
        return self.ph[i][0], regions


def isect(a, b):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if lo <= hi else None


def tc(v):
    return 2.0 ** (v / 1200.0)


def hz(cents):
    return 8.176 * 2.0 ** (cents / 1200.0)


def write_sample(sf, sid, folder, cache):
    if sid in cache:
        return cache[sid]
    name, start, end, ls, le, rate, pitch, corr, link, typ = sf.sh[sid]
    data = sf.smpl[start:end]
    fn = f"s{sid:04d}.wav"
    with wave.open(os.path.join(folder, fn), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data.astype("<i2").tobytes())
    cache[sid] = (fn, start, end, ls, le, rate, pitch, corr)
    return cache[sid]


def region_lines(sf, g, folder, cache, bend):
    fn, start, end, ls, le, rate, pitch, corr = write_sample(sf, g[53], folder, cache)
    o = {}
    o["sample"] = f"samples/{fn}"
    o["lokey"], o["hikey"] = g[43]
    o["lovel"], o["hivel"] = g[44]
    o["pitch_keycenter"] = g[58] if g[58] >= 0 else pitch
    o["transpose"] = g[51]
    o["tune"] = g[52] + corr
    if g[56] != 100:
        o["pitch_keytrack"] = g[56]
    o["volume"] = round(-g[48] * ATTEN_SCALE / 10.0, 3)
    if g[17]:
        o["pan"] = round(max(-500, min(500, g[17])) / 5.0, 2)
    so = g[0] + 32768 * g[4]
    eo = g[1] + 32768 * g[12]
    if so:
        o["offset"] = max(0, so)
    o["end"] = max(1, end - start - 1 + eo)
    mode = g[54] & 3
    if mode in (1, 3):
        o["loop_mode"] = "loop_continuous" if mode == 1 else "loop_sustain"
        o["loop_start"] = max(0, ls - start + g[2] + 32768 * g[45])
        o["loop_end"] = max(o["loop_start"] + 1, le - start - 1 + g[3] + 32768 * g[50])
    else:
        o["loop_mode"] = "no_loop"
    # Volume envelope. SF2 decay is the time for a full 100 dB fall; sfizz's is the time to sustain.
    sus_cb = max(0, min(1440, g[37]))
    o["ampeg_delay"] = round(tc(g[33]), 5) if g[33] > -12000 else 0
    o["ampeg_attack"] = round(tc(g[34]), 5)
    o["ampeg_hold"] = round(tc(g[35]), 5) if g[35] > -12000 else 0
    o["ampeg_sustain"] = round(100 * 10 ** (-sus_cb / 200.0), 4)
    o["ampeg_decay"] = round(tc(g[36]) * max(sus_cb, 1) / 1000.0, 5) if sus_cb < 1000 else round(tc(g[36]), 5)
    o["ampeg_release"] = round(tc(g[38]), 5)
    # Filter: on when the zone sets it below the open ceiling or modulates it.
    if g[8] < 13500 or g[11] or g[10]:
        o["fil_type"] = "lpf_2p"
        o["cutoff"] = round(hz(min(g[8], 13500)), 2)
        o["resonance"] = round(max(0, g[9]) / 10.0, 2)
        if g[11]:
            o["fileg_depth"] = g[11]
            o["fileg_delay"] = round(tc(g[25]), 5) if g[25] > -12000 else 0
            o["fileg_attack"] = round(tc(g[26]), 5)
            o["fileg_hold"] = round(tc(g[27]), 5) if g[27] > -12000 else 0
            o["fileg_decay"] = round(tc(g[28]), 5)
            o["fileg_sustain"] = round(100 - max(0, min(1000, g[29])) / 10.0, 2)
            o["fileg_release"] = round(tc(g[30]), 5)
        if g[10]:
            o["fillfo_depth"] = g[10]
            o["fillfo_freq"] = round(hz(g[22]), 4)
            o["fillfo_delay"] = round(tc(g[21]), 5) if g[21] > -12000 else 0
    if g[7]:
        o["pitcheg_depth"] = g[7]
        o["pitcheg_attack"] = round(tc(g[26]), 5)
        o["pitcheg_decay"] = round(tc(g[28]), 5)
        o["pitcheg_sustain"] = round(100 - max(0, min(1000, g[29])) / 10.0, 2)
        o["pitcheg_release"] = round(tc(g[30]), 5)
    vib = g[6] or g[5]
    if vib:
        o["pitchlfo_depth"] = vib
        o["pitchlfo_freq"] = round(hz(g[24] if g[6] else g[22]), 4)
        d = g[23] if g[6] else g[21]
        o["pitchlfo_delay"] = round(tc(d), 5) if d > -12000 else 0
    if g[13]:
        o["amplfo_depth"] = round(-g[13] / 10.0, 2)
        o["amplfo_freq"] = round(hz(g[22]), 4)
        o["amplfo_delay"] = round(tc(g[21]), 5) if g[21] > -12000 else 0
    variants = [o]
    out = []
    keys = [None]
    if g[39] or g[40]:   # key-scaled hold/decay: one region per key
        keys = list(range(g[43][0], g[43][1] + 1))
    for k in keys:
      for base in variants:
        r = dict(base)
        if k is not None:
            r["lokey"] = r["hikey"] = k
            dec = g[36] + g[40] * (60 - k)
            r["ampeg_decay"] = round(tc(dec) * max(sus_cb, 1) / 1000.0, 5) if sus_cb < 1000 else round(tc(dec), 5)
            if g[39]:
                r["ampeg_hold"] = round(tc(g[35] + g[39] * (60 - k)), 5)
        out.append("<region> " + " ".join(f"{a}={b}" for a, b in r.items()))
    return out


def convert(bank, prog, folder, bend_cents=200, expression=False):
    sf = convert.sf
    os.makedirs(os.path.join(folder, "samples"), exist_ok=True)
    name, regs = sf.preset(bank, prog)
    cache = {}
    lines = [f"// {name} (bank {bank}, program {prog}) from FluidR3 GM, MIT License (Frank Wen, Toby Smithe).",
             "// Converted for sfizz; samples are the soundfont's own.",
             "<curve> curve_index=10 " + " ".join(f"v{i:03d}={(i / 127) ** 2:.6f}" for i in range(128)),
             "<control> set_cc7=127 set_cc11=127",
             f"<global> bend_up={bend_cents} bend_down=-{bend_cents} amp_veltrack=100"
             + (" amplitude_oncc11=100 amplitude_curvecc11=10" if expression else "")]
    for g in regs:
        lines += region_lines(sf, g, os.path.join(folder, "samples"), cache, bend_cents)
    base = os.path.basename(folder.rstrip("/"))
    open(os.path.join(folder, f"{base}.sfz"), "w").write("\n".join(lines) + "\n")
    return name, len(regs), len(cache)


convert.sf = None

if __name__ == "__main__":
    convert.sf = SoundFont(SF2)
    out = sys.argv[1]
    for nm, prog, bend in [("bass", 33, 200), ("rhodes", 4, 200), ("piano", 0, 200), ("guitar-clean", 27, 200), ("guitar-mute", 28, 200),
                           ("strings", 48, 200), ("trumpet", 56, 200), ("tenor-sax", 66, 200), ("trombone", 57, 200),
                           ("sarangi-fiddle", 110, 400), ("bansuri-flute", 73, 200), ("choir", 52, 200)]:
        # Only parts that swell (strings, sarangi, bansuri) follow CC11; the rest ignore it.
        print(nm, convert(0, prog, os.path.join(out, nm), bend, nm in ("strings", "sarangi-fiddle", "bansuri-flute")))
