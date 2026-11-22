"""Post-process the Lua-built Ardour session: MIDI sources/regions, audio regions, tempo map, markers, plugin port values."""
import sys, os, shutil, time, math
import xml.etree.ElementTree as ET
import mido
sys.argv = ['gen', '/tmp/claude-1000/-home-shaad-Music-Attention-is-all-you-need/c071f2f7-c58d-40cc-8cd2-c7f650809d70/scratchpad/ard/midi_tmp']
sys.path.insert(0, '/tmp/claude-1000/-home-shaad-Music-Attention-is-all-you-need/c071f2f7-c58d-40cc-8cd2-c7f650809d70/scratchpad')
import gen_track2_v2 as G

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SESS_DIR = os.path.join(REPO, "2", "Track2_Ardour")
NAME = "AIAYN_Track2"
XML = os.path.join(SESS_DIR, NAME + ".ardour")
MIDIDIR = os.path.join(SESS_DIR, "interchange", "Track2_Ardour", "midifiles")
AUDDIR = os.path.join(SESS_DIR, "interchange", "Track2_Ardour", "audiofiles")
os.makedirs(MIDIDIR, exist_ok=True); os.makedirs(AUDDIR, exist_ok=True)
T3A = os.path.join(REPO, "3", "test", "interchange", "test", "audiofiles") + os.sep
SC = 282240000  # superclocks per second
TICK = 1920     # ticks per quarter in Ardour's timeline
PPQN = 19200    # Ardour native SMF ppqn
SR = 48000

tree = ET.parse(XML); root = tree.getroot()
idc = [int(root.get('id-counter'))]
def nid():
    idc[0] += 1; return str(idc[0])

routes = {r.get('name'): r.get('id') for r in root.find('Routes').findall('Route')}
playlists = {pl.get('orig-track-id'): pl for pl in root.find('Playlists').findall('Playlist')}
def playlist_for(route_name):
    return playlists[routes[route_name]]
sources = root.find('Sources'); regions_el = root.find('Regions')

# ------------------------------------------------------------ MIDI parts -> native SMF (type 0, 19200 ppqn)
def write_smf(part, path, offset_beats=0.0):
    """write part notes (beats relative to bar 1) minus offset into a type-0 SMF; return length in beats"""
    mf = mido.MidiFile(type=0, ticks_per_beat=PPQN)
    tr = mido.MidiTrack(); mf.tracks.append(tr)
    evs = []
    for s, d, p, v in part.notes:
        sb = s / G.TPB - offset_beats
        if sb < 0: continue
        evs.append((int(round(sb * PPQN)), 1, mido.Message('note_on', note=p, velocity=v, channel=0)))
        evs.append((int(round((sb + d / G.TPB) * PPQN)), 0, mido.Message('note_off', note=p, velocity=0, channel=0)))
    evs.sort(key=lambda e: (e[0], e[1]))
    t = 0; last = 0
    for s, _, msg in evs:
        msg.time = s - t; tr.append(msg); t = s; last = s
    tr.append(mido.MetaMessage('end_of_track', time=0))
    mf.save(path)
    return last / PPQN

PART_TO_TRACK = {
    'Drums': ['01 Drums A (Blonde Bop)', '01b Drums B (Black Pearl, from bar 29)'],
    'Bass': ['02 Bass (Zyn)'], 'Rhodes': ['03 Rhodes (Surge)'], 'Chip Arp (square)': ['04 Chip Arp (Surge square)'],
    'Pad': ['05 Pad (Surge saw)'], 'Muted Guitar': ['06 Muted Guitar (Zyn pluck; swap to sfizz)'],
    'Vocal Melody (guide)': ['07 Vocal Melody GUIDE'], 'Vocal Melody ALT (guide)': ['07b Vocal Melody ALT GUIDE'],
    'Robot Choir (vocoder)': ['08 Robot Choir (Surge -_ vocoder)'], 'Crowd Cheers trigger (sampler)': ['09 Crowd trigger (replace with sampler)'],
    'Game FX (coin/levelup/1up)': ['10 Game FX (Surge 8-bit)'], 'Lead Synth': ['11 Lead Synth (Helm)'],
    'Sitar (DecentSampler from T3)': ['12 Sitar (DecentSampler)'], 'Toy Piano (Dexed from T3)': ['13 Toy Piano (Dexed)'],
    'Music Box seed (celesta)': ['14 Music Box (DecentSampler glock)'], 'Key Clicks trigger (sampler)': ['15 Key Clicks trigger (sampler)'],
}
TOTAL_Q = G.TOTAL_BARS * 4
def add_midi_region(pl, src_id, name, pos_q, len_q, start_q=0):
    r = ET.SubElement(pl, 'Region')
    for k, v in [('name', name), ('muted', '0'), ('opaque', '1'), ('locked', '0'), ('video-locked', '0'), ('automatic', '0'), ('whole-file', '0'),
                 ('import', '0'), ('external', '0'), ('sync-marked', '0'), ('left-of-split', '0'), ('right-of-split', '0'), ('hidden', '0'),
                 ('position-locked', '0'), ('valid-transients', '0'), ('start', 'b%d' % (start_q * TICK)), ('length', 'b%d@b%d' % (len_q * TICK, pos_q * TICK)),
                 ('sync-position', 'b0'), ('ancestral-start', 'b0'), ('ancestral-length', 'b0@b0'), ('stretch', '1'), ('shift', '1'), ('layering-index', '0'),
                 ('tags', ''), ('contents', '0'), ('rgroup', '0'), ('id', nid()), ('type', 'midi'), ('first-edit', 'nothing'), ('source-0', src_id), ('master-source-0', src_id)]:
        r.set(k, v)

for part in G.parts:
    tracks = PART_TO_TRACK[part.name]
    for ti, tname in enumerate(tracks):
        fname = tname.split(' (')[0].replace(' ', '_') + '.mid'
        offset = 0.0
        if tname.startswith('01b'):
            offset = 28 * 4.0   # Drums B starts at bar 29
            fname = '01b_Drums_B_from_bar29.mid'
        path = os.path.join(MIDIDIR, fname)
        last = write_smf(part, path, offset)
        if last <= 0: continue
        sid = nid()
        s = ET.SubElement(sources, 'Source')
        for k, v in [('name', fname), ('take-id', ''), ('type', 'midi'), ('flags', 'Writable,CanRename'), ('id', sid), ('natural-position', 'a0'), ('captured-for', ''), ('origin', '')]:
            s.set(k, v)
        len_q = min(TOTAL_Q - offset, math.ceil(last / 4.0) * 4)
        add_midi_region(playlist_for(tname), sid, fname[:-4] + '.1', int(offset), int(len_q))
        print("region", tname, "len bars", len_q / 4)

# ------------------------------------------------------------ audio: Track 3's drone and clicks
def add_audio(route_name, base, src_files, pos_s, len_s, start_s, region_name):
    ids = []
    for ch, f in enumerate(src_files):
        dst = os.path.join(AUDDIR, os.path.basename(f))
        if not os.path.exists(dst): shutil.copy2(f, dst)
        sid = nid(); ids.append(sid)
        s = ET.SubElement(sources, 'Source')
        for k, v in [('name', os.path.basename(f)), ('take-id', ''), ('type', 'audio'), ('flags', ''), ('id', sid), ('natural-position', 'a0'), ('channel', '0'), ('origin', ''), ('gain', '1')]:
            s.set(k, v)
    r = ET.SubElement(playlist_for(route_name), 'Region')
    for k, v in [('name', region_name), ('muted', '0'), ('opaque', '1'), ('locked', '0'), ('video-locked', '0'), ('automatic', '0'), ('whole-file', '0'),
                 ('import', '0'), ('external', '0'), ('sync-marked', '0'), ('left-of-split', '0'), ('right-of-split', '0'), ('hidden', '0'), ('position-locked', '0'),
                 ('valid-transients', '0'), ('start', 'a%d' % int(start_s * SC)), ('length', 'a%d@a%d' % (int(len_s * SC), int(pos_s * SC))), ('sync-position', 'a0'),
                 ('ancestral-start', 'a0'), ('ancestral-length', 'a0@a0'), ('stretch', '1'), ('shift', '1'), ('layering-index', '0'), ('tags', ''), ('contents', '0'), ('rgroup', '0'),
                 ('envelope-active', '0'), ('default-fade-in', '0'), ('default-fade-out', '0'), ('fade-in-active', '1'), ('fade-out-active', '1'), ('fade-before-fx', '0'),
                 ('scale-amplitude', '1'), ('id', nid()), ('type', 'audio'), ('first-edit', 'nothing'), ('channels', str(len(ids)))]:
        r.set(k, v)
    for ch, sid in enumerate(ids):
        r.set('source-%d' % ch, sid); r.set('master-source-%d' % ch, sid)

b2s = lambda bar: G.beat_to_seconds((bar - 1) * 4)
drone = [T3A + 'AI_drone_A%L.wav', T3A + 'AI_drone_A%R.wav']
add_audio('20 DRONE A (Track 3 sample)', 'drone', drone, 0.0, b2s(13) - 0.0, 20.0, 'DRONE intro (bars 1-12)')
add_audio('20 DRONE A (Track 3 sample)', 'drone', drone, b2s(69), G.beat_to_seconds(G.TOTAL_BARS * 4) - b2s(69), 60.0, 'DRONE outro (bar 69 to cut)')
clicks = [T3A + 'AI_keyclicks6%L.wav', T3A + 'AI_keyclicks6%R.wav']
add_audio('21 KEY CLICKS (Track 3 sample)', 'clicks', clicks, b2s(3), b2s(9) - b2s(3), 12.0, 'CLICKS intro (bars 3-8, slice to grid)')
add_audio('21 KEY CLICKS (Track 3 sample)', 'clicks', clicks, b2s(65), b2s(72) - b2s(65), 130.0, 'CLICKS final+slide (bars 65-71)')

# ------------------------------------------------------------ tempo map
tm = root.find('TempoMap'); tempos = tm.find('Tempos'); meters = tm.find('Meters')
for e in list(tempos): tempos.remove(e)
sclock = 0.0; prev_beat = 0; prev_bpm = G.TEMPO[0][1]
for beat, bpm in G.TEMPO:
    sclock += (beat - prev_beat) * 60.0 / prev_bpm * SC
    t = ET.SubElement(tempos, 'Tempo')
    for k, v in [('npm', repr(float(bpm))), ('enpm', repr(float(bpm))), ('note-type', '4'), ('type', 'Constant'), ('locked-to-meter', '0'), ('continuing', '0'), ('active', '1'),
                 ('sclock', str(int(round(sclock)))), ('quarters', '%d:0' % beat), ('bbt', '%d|%d|0' % (beat // 4 + 1, beat % 4 + 1)), ('omega', '0')]:
        t.set(k, v)
    prev_beat, prev_bpm = beat, bpm
for e in list(meters): meters.remove(e)
mt = ET.SubElement(meters, 'Meter')
for k, v in [('note-value', '4'), ('divisions-per-bar', '4'), ('sclock', '0'), ('quarters', '0:0'), ('bbt', '1|1|0')]: mt.set(k, v)

# ------------------------------------------------------------ locations: session range + markers
loc = root.find('Locations')
for e in list(loc): loc.remove(e)
ts = str(int(time.time()))
end_q = TOTAL_Q + 8   # two extra bars at 64 BPM for the ring and the silence (7.5 s)
L = ET.SubElement(loc, 'Location')
for k, v in [('id', nid()), ('name', 'session'), ('start', 'b0'), ('end', 'b%d' % (end_q * TICK)), ('flags', 'IsSessionRange'), ('locked', '0'), ('timestamp', ts), ('cue', '0')]: L.set(k, v)
for bar, beat, txt in G.MARKERS:
    q = (bar - 1) * 4 + beat - 1
    L = ET.SubElement(loc, 'Location')
    for k, v in [('id', nid()), ('name', txt), ('start', 'b%d' % (q * TICK)), ('end', 'b%d' % (q * TICK)), ('flags', 'IsMark'), ('locked', '0'), ('timestamp', ts), ('cue', '0')]: L.set(k, v)
L = ET.SubElement(loc, 'Location')
for k, v in [('id', nid()), ('name', 'TRACK 3 STARTS HERE (after 3 s ring + 2 s silence)'), ('start', 'b%d' % ((TOTAL_Q + int(5 * 64 / 60 * 1)) * TICK)), ('end', 'b%d' % ((TOTAL_Q + 5) * TICK)), ('flags', 'IsMark'), ('locked', '0'), ('timestamp', ts), ('cue', '0')]: L.set(k, v)
root.set('session-range-is-free', '0')

# ------------------------------------------------------------ plugin port values by symbol (reliable, unlike label-based Lua)
PORTS = {
    ('Drum Bus', 'Dragonfly Hall Reverb'): dict(dry_level=66.67, early_level=20.04, late_level=8.18, size=15.56, width=108.9, delay=19.56, diffuse=79.3, low_cut=58.2, low_xo=391.1, low_mult=1.75, high_cut=13333, high_xo=12533, high_mult=0.53, spin=5.0, wander=23.5, decay=0.408, early_send=35.2, modulation=45.6),
    ('Crowd Bus', 'Dragonfly Hall Reverb'): dict(dry_level=60, early_level=20, late_level=40, size=40, decay=3.0, width=120),
    ('Master', 'ACE EQ'): dict(freql=45, gl=-2, freq1=280, g1=-1.5, bw1=1.2, freq3=3000, g3=1, freqh=10000, gh=2),
    ('Master', 'ACE Compressor (stereo)'): dict(att=30, rel=200, kn=6, rat=2, thr=-16, mak=2),
    ('Master', 'x42-dpl - Digital Peak Limiter Stereo'): dict(gain=3, threshold=-1, release=0.01, truepeak=1),
    ('Drum Bus', 'ACE Compressor (stereo)'): dict(att=10, rel=80, rat=4, thr=-18, mak=3, kn=3),
    ('Vocal Bus', 'ACE Compressor (stereo)'): dict(att=5, rel=120, rat=3, thr=-14, mak=2),
    ('Vocal Bus', 'ACE EQ'): dict(freql=90, gl=-12, freq3=3000, g3=2),
    ('Crowd Bus', 'ACE EQ'): dict(freql=300, gl=-12, freqh=8000, gh=-12),
    ('Bass Bus', 'ZynDistortion'): dict(lrcross=127, drive=40, level=100, type=13, lpf=50, hpf=21),
    ('Bass Bus', 'ACE EQ'): dict(freql=60, gl=2, freq2=800, g2=-3),
    ('Distorted Drum Bus', 'ZynDistortion'): dict(lrcross=76, drive=124, level=105, type=9, lpf=77, hpf=93),
    ('Instruments', 'ZynAlienWah'): dict(lfofreq=92, lforand=108, lfostereo=58, depth=89, fb=120, delay=86, lrcross=67, phase=48),
    ('Guitar Bus', 'GxReverb-Stereo'): dict(dry_wet=33.5, lfo=5, roomsize=0.86, damp=0.505),
    ('06 Muted Guitar (Zyn pluck; swap to sfizz)', 'ACE Delay'): dict(sync=1, div=2, dot=1, drywet=32.5, feedback=20, lpf=11313),
    ('11 Lead Synth (Helm)', 'ACE Delay'): dict(sync=1, div=2, dot=1, drywet=25, feedback=30),
    ('04 Chip Arp (Surge square)', 'ZynDistortion'): dict(drive=30, level=90, type=9, lpf=90),
    ('20 DRONE A (Track 3 sample)', 'ACE EQ'): dict(freql=55, gl=3, freqh=2000, gh=-12),
}
for rt in root.find('Routes').findall('Route'):
    for proc in rt.findall('Processor'):
        key = (rt.get('name'), proc.get('name'))
        if key in PORTS:
            vals = PORTS[key]; hit = 0
            for port in proc.iter('Port'):
                sym = port.get('symbol')
                if sym in vals:
                    port.set('value', repr(float(vals[sym]))); hit += 1
            print("ports set", key, hit, "/", len(vals))

root.set('id-counter', str(idc[0] + 1))
tree.write(XML, encoding='UTF-8', xml_declaration=True)
print("written", XML)

# ------------------------------------------------------------ gains / pans / mutes / bypass via XML (Lua set_value was unreliable headless)
GAINS = {'Master': -3.3, 'Distorted Drum Bus': -18, 'Bass Bus': -6, 'Instruments': -2.5, 'Guitar Bus': -9.4, 'Crowd Bus': -8,
         '03 Rhodes (Surge)': -4, '04 Chip Arp (Surge square)': -10, '05 Pad (Surge saw)': -8, '06 Muted Guitar (Zyn pluck; swap to sfizz)': -2,
         '07 Vocal Melody GUIDE': -6, '07b Vocal Melody ALT GUIDE': -6, '08 Robot Choir (Surge -_ vocoder)': -8, '09 Crowd trigger (replace with sampler)': -12,
         '10 Game FX (Surge 8-bit)': -10, '11 Lead Synth (Helm)': -6, '12 Sitar (DecentSampler)': -8, '13 Toy Piano (Dexed)': -18,
         '14 Music Box (DecentSampler glock)': -20, '15 Key Clicks trigger (sampler)': -14, '21 KEY CLICKS (Track 3 sample)': -14.7,
         '23 VOCAL CHOP +12 (pitch-shift the hook)': -8, '25 E6 RING + SILENCE': -6}
PANS = {'Drum Bus': 0.4, 'Guitar Bus': 0.7, '03 Rhodes (Surge)': 0.6, '11 Lead Synth (Helm)': 0.75, '12 Sitar (DecentSampler)': 0.9,
        '13 Toy Piano (Dexed)': 0.95, '15 Key Clicks trigger (sampler)': 0.1, '21 KEY CLICKS (Track 3 sample)': 0.0}
MUTES = {'07b Vocal Melody ALT GUIDE'}
BYPASS = {('Instruments', 'ZynAlienWah')}
tree = ET.parse(XML); root = tree.getroot()
for rt in root.find('Routes').findall('Route'):
    n = rt.get('name')
    if n in GAINS:
        for proc in rt.findall('Processor'):
            if proc.get('type') == 'amp':
                c = proc.find('Controllable'); c.set('value', repr(10 ** (GAINS[n] / 20.0)))
    if n in PANS:
        for c in rt.iter('Controllable'):
            if c.get('name') == 'pan-azimuth': c.set('value', repr(float(PANS[n])))
    if n in MUTES:
        for c in rt.findall('Controllable'):
            if c.get('name') == 'mute': c.set('value', '1')
    for proc in rt.findall('Processor'):
        if (n, proc.get('name')) in BYPASS: proc.set('active', '0')
tree.write(XML, encoding='UTF-8', xml_declaration=True)
print("gains/pans/mutes written")
