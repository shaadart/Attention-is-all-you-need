"""Shared helpers for the v5 snapshot: MIDI in/out (notes, pitch bend, CC) and Ardour session XML edits.
Nothing here touches an existing session file; callers write new snapshots and new MIDI files only."""
import os, struct, copy, shutil, xml.etree.ElementTree as ET

D = 19200                 # MIDI ticks per quarter in the session's .mid files
BAR = 4 * D
MS = D / 468.75           # ticks per millisecond at 128 BPM
SC = 282240000            # Ardour superclock ticks per second
BT = 1920                 # Ardour beat-time ticks per quarter


def read_notes(path):
    """-> [[start, dur, pitch, vel], ...] from a format-0/1 file (channel ignored)"""
    d = open(path, "rb").read()
    hl, fmt, ntr, div = struct.unpack(">IHHH", d[4:14])
    assert div == D, (path, div)
    pos = 8 + hl; notes = []
    for _ in range(ntr):
        ln = struct.unpack(">I", d[pos + 4:pos + 8])[0]
        p = pos + 8; end = p + ln; t = 0; rs = 0; on = {}
        while p < end:
            v = 0
            while True:
                b = d[p]; p += 1; v = (v << 7) | (b & 0x7f)
                if not b & 0x80: break
            t += v
            if d[p] & 0x80: st = d[p]; p += 1
            else: st = rs
            if st == 0xff:
                p += 1; l = 0
                while True:
                    b = d[p]; p += 1; l = (l << 7) | (b & 0x7f)
                    if not b & 0x80: break
                p += l
            elif st in (0xf0, 0xf7):
                l = 0
                while True:
                    b = d[p]; p += 1; l = (l << 7) | (b & 0x7f)
                    if not b & 0x80: break
                p += l
            else:
                rs = st; hi = st & 0xf0
                if hi in (0xc0, 0xd0): p += 1
                else:
                    a, b2 = d[p], d[p + 1]; p += 2
                    if hi == 0x90 and b2 > 0: on.setdefault(a, []).append((t, b2))
                    elif hi == 0x80 or (hi == 0x90 and b2 == 0):
                        if on.get(a):
                            s, vel = on[a].pop(0); notes.append([s, t - s, a, vel])
        pos = end
    notes.sort()
    return notes


def write_midi(path, notes, bends=(), ccs=()):
    """notes [(start, dur, pitch, vel)], bends [(tick, value -1..1)], ccs [(tick, cc, 0..127)]"""
    ev = []
    for s, d, p, v in notes:
        s = max(0, int(round(s))); d = max(240, int(round(d))); v = max(1, min(127, int(round(v))))
        ev.append((s, 2, bytes([0x90, int(p), v]))); ev.append((s + d, 0, bytes([0x80, int(p), 0])))
    for t, val in bends:
        n = max(0, min(16383, int(round(8192 + val * 8191))))
        ev.append((max(0, int(round(t))), 1, bytes([0xe0, n & 0x7f, n >> 7])))
    for t, cc, val in ccs:
        ev.append((max(0, int(round(t))), 1, bytes([0xb0, cc, max(0, min(127, int(round(val))))])))
    ev.sort(key=lambda e: (e[0], e[1]))
    out = bytearray(); t = 0

    def vlq(n):
        b = [n & 0x7f]; n >>= 7
        while n: b.append((n & 0x7f) | 0x80); n >>= 7
        return bytes(reversed(b))
    for tt, _, data in ev:
        out += vlq(tt - t) + data; t = tt
    out += b"\x00\xff\x2f\x00"
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, D) + b"MTrk" + struct.pack(">I", len(out)) + bytes(out))


class Session:
    def __init__(self, path):
        self.tree = ET.parse(path); self.r = self.tree.getroot()
        self.next_id = int(self.r.get("id-counter")) + 1000

    def new_id(self):
        self.next_id += 1
        return str(self.next_id)

    def save(self, path):
        self.r.set("id-counter", str(self.next_id + 10))
        self.tree.write(path, encoding="UTF-8", xml_declaration=True)

    def route(self, prefix):
        return next(rt for rt in self.r.iter("Route") if rt.get("name").startswith(prefix))

    def proc(self, route_prefix, name_part, nth=0):
        ps = [p for p in self.route(route_prefix).findall("Processor") if p.get("type") in ("lv2", "vst3", "lua", "ladspa")]
        return [p for p in ps if name_part in p.get("name", "")][nth]

    def amp(self, prefix):
        return next(p for p in self.route(prefix).findall("Processor") if p.get("type") == "amp")

    def fader_db(self, prefix, db=None):
        c = next(c for c in self.amp(prefix).iter("Controllable") if c.get("name") == "gaincontrol")
        if db is not None: c.set("value", repr(10 ** (db / 20)))
        return float(c.get("value"))

    def pan(self, prefix, v):
        next(c for c in self.route(prefix).find("Pannable").findall("Controllable") if c.get("name") == "pan-azimuth").set("value", repr(v))

    def mute(self, prefix, on):
        rt = self.route(prefix); rt.find("MuteMaster").set("muted", "1" if on else "0")
        next(c for c in rt.findall("Controllable") if c.get("name") == "mute").set("value", "1" if on else "0")

    def port(self, route_prefix, plugin, sym, val, nth=0):
        """set an LV2 control port (both the <Port> and its <Controllable>)"""
        p = self.proc(route_prefix, plugin, nth); hit = 0
        for po in p.iter("Port"):
            if po.get("symbol") == sym: po.set("value", repr(float(val))); hit += 1
        for c in p.findall("Controllable"):
            if c.get("symbol") == sym: c.set("value", repr(float(val)))
        assert hit, (route_prefix, plugin, sym)

    def clone_proc(self, src_route, plugin, dst_route, session_dir, after_type=None, before_type=None, nth=0):
        """deep-copy a plugin processor into another route with fresh ids (and a copy of its state folder)"""
        src = self.proc(src_route, plugin, nth); new = copy.deepcopy(src)
        old = src.get("id")
        for e in new.iter():
            if e.get("id"): e.set("id", self.new_id())
        sd = os.path.join(session_dir, "plugins", old)
        if os.path.isdir(sd):
            shutil.copytree(sd, os.path.join(session_dir, "plugins", new.get("id")), dirs_exist_ok=True)
        dst = self.route(dst_route); kids = list(dst)
        if before_type: idx = next(i for i, k in enumerate(kids) if k.tag == "Processor" and k.get("type") == before_type)
        else: idx = next(i for i, k in enumerate(kids) if k.tag == "Processor" and k.get("type") == after_type) + 1
        dst.insert(idx, new)
        return new

    def set_events(self, al, pts, state="Play"):
        al.set("state", state)
        for e in al.findall("events"): al.remove(e)
        ET.SubElement(al, "events").text = "".join("a%d %.6g\n" % (int(t), v) for t, v in sorted(pts))
