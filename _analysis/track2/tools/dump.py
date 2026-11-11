import sys, math, xml.etree.ElementTree as ET
p = sys.argv[1]; verbose = len(sys.argv) > 2
r = ET.parse(p).getroot()
print("SESSION", r.attrib.get('version'), r.attrib.get('name'), 'sr', r.attrib.get('sample-rate'))
def db(g):
    g = float(g); return 20*math.log10(g) if g > 0 else -999
print("ROUTES")
for rt in r.iter('Route'):
    a = rt.attrib
    def ctl(n):
        c = rt.find("./Controllable[@name='%s']" % n)
        if c is None: c = rt.find(".//Controllable[@name='%s']" % n)
        return c.attrib.get('value') if c is not None else None
    mute = None
    mm = rt.find('MuteMaster')
    mute = mm.attrib.get('muted') if mm is not None else ctl('mute')
    solo = ctl('solo')
    gain = None
    for pr in rt.findall('Processor'):
        if pr.attrib.get('type') == 'amp':
            c = pr.find(".//Controllable[@name='gaincontrol']")
            if c is not None: gain = c.attrib['value']
    pans = [c.attrib['value'] for c in rt.iter('Controllable') if c.attrib.get('name') == 'pan-azimuth']
    widths = [c.attrib['value'] for c in rt.iter('Controllable') if c.attrib.get('name') == 'pan-width']
    outs = set()
    for io in rt.findall('IO'):
        if io.attrib.get('direction','').lower() == 'output':
            for port in io.findall('Port'):
                for c in port.findall('Connection'): outs.add(c.attrib.get('other','').split('/')[0])
    procs = []
    for pr in rt.findall('Processor'):
        t = pr.attrib.get('type'); n = pr.attrib.get('name')
        if t in ('meter','main-outs','amp','trim','polarity','intreturn','monitor','capture','triggerbox'): continue
        act = pr.attrib.get('active')
        procs.append((t, n, act, pr))
    print("%-44s %-5s act=%s mute=%s solo=%s gain=%6.1f pan=%s w=%s out=%s" % (a.get('name'), a.get('default-type'), a.get('active'), mute, solo, db(gain) if gain else 0, pans[:1], widths[:1], sorted(outs)))
    for t, n, act, pr in procs:
        print("      [%s] %s active=%s" % (t, n, act))
        if verbose:
            for port in pr.iter('Port'):
                if 'symbol' in port.attrib: print("           %s=%s" % (port.attrib['symbol'], port.attrib.get('value')))
    # automation
    for al in rt.iter('AutomationList'):
        ev = al.find('events')
        if ev is not None and ev.text and ev.text.strip():
            print("      AUTOMATION %s state=%s points=%d" % (al.attrib.get('automation-id'), al.attrib.get('state'), len(ev.text.strip().split('\n'))))
print("TEMPO")
tm = r.find('TempoMap')
if tm is not None:
    for sec in tm:
        for e in sec:
            a = e.attrib
            print("  ", e.tag, a.get('npm'), a.get('enpm'), a.get('bbt'), a.get('divisions-per-bar'), a.get('ramped'))
print("LOCATIONS")
for l in r.iter('Location'):
    a = l.attrib; print("  ", a.get('name'), a.get('start'), a.get('end'), a.get('flags'))
print("PLAYLISTS")
for pls in r.findall('Playlists'):
    for pl in pls.findall('Playlist'):
        regs = pl.findall('Region')
        print("  PL %s (orig %s) regions=%d" % (pl.attrib.get('name'), pl.attrib.get('orig-track-id'), len(regs)))
        for rg in regs[:40]:
            a = rg.attrib
            print("      %s pos=%s len=%s start=%s muted=%s src=%s" % (a.get('name'), a.get('position'), a.get('length'), a.get('start'), a.get('muted'), a.get('source-0')))
print("SOURCES")
for s in r.iter('Source'):
    print("  ", s.attrib.get('id'), s.attrib.get('name'), s.attrib.get('type'))
c = r.find('Click')
print("CLICK", ET.tostring(c)[:600] if c is not None else None)
