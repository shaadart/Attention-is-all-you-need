import sys, xml.etree.ElementTree as ET
p = sys.argv[1]
r = ET.parse(p).getroot()
print("Session", r.attrib.get('version'), r.attrib.get('name'), 'sr', r.attrib.get('sample-rate'))
tm = r.find('TempoMap')
if tm is not None:
    for sec in tm:
        print(' [%s]' % sec.tag, len(list(sec)))
        for e in list(sec)[:80]:
            a = e.attrib
            print('   ', e.tag, {k: a[k] for k in a if k in ('npm','enpm','note-type','ramped','bbt','quarters','sclock','divisions-per-bar','note-value','beats','name','continuing','locked-to-meter','active')})
print('LOCATIONS')
for l in r.iter('Location'):
    a = l.attrib; print('  ', a.get('name'), a.get('start'), a.get('end'), a.get('flags'))
print('ROUTES')
for rt in r.iter('Route'):
    a = rt.attrib
    mute = rt.find(".//Controllable[@name='mute']")
    gain = rt.find(".//Controllable[@name='gaincontrol']")
    import math
    g = float(gain.attrib['value']) if gain is not None else 1
    gdb = 20*math.log10(g) if g > 0 else -999
    procs = []
    for pr in rt.findall('Processor'):
        t = pr.attrib.get('type'); n = pr.attrib.get('name')
        if t in ('meter','main-outs','amp','trim','polarity','intsend','intreturn'): continue
        procs.append('%s:%s%s' % (t, n, '' if pr.attrib.get('active') in ('1','yes') else '(off)'))
    pans = [c.attrib['value'] for c in rt.iter('Controllable') if c.attrib.get('name') == 'pan-azimuth']
    outs = [c.attrib.get('other','') for io in rt.findall('IO') if io.attrib.get('direction') in ('Output','output') for port in io.findall('Port') for c in port.findall('Connection')]
    print('  %-28s %-6s mute=%s gain=%.1f pan=%s out=%s | %s' % (a.get('name'), a.get('default-type'), mute.attrib['value'] if mute is not None else '?', gdb, pans[:1], sorted(set(o.split('/')[0] for o in outs)), '; '.join(procs)))
print('REGIONS in playlists')
for pl in r.iter('Playlist'):
    regs = pl.findall('Region')
    if not regs: continue
    print('  PL', pl.attrib.get('name'))
    for rg in regs:
        a = rg.attrib
        print('     ', a.get('name'), 'pos', a.get('position'), 'len', a.get('length'), 'start', a.get('start'), 'muted', a.get('muted'))
print('SOURCES')
for s in r.iter('Source'):
    print('  ', s.attrib.get('name'), s.attrib.get('type'))
