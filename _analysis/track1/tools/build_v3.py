# v3: the old sketch's own form and parts (Track_1_Final: 10 movements, meter cuts, wind-up, feed, gold stars...)
# moved to A minor at 128, played on the album's instruments (Track 3 routes), no drums, new singable melody.
import xml.etree.ElementTree as ET,copy,os,shutil,struct,random,glob,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import smf as smfr
random.seed(3)
import json
ONLY=os.environ.get('ONLY');SRC='3/test';OUT=os.environ.get('OUTDIR','1/Training_Data_v3');NAME='Training_Data_v3'
BPM=128;PPQ=1920;BAR=3;B=60/BPM;TOTAL=311;MARK=[]
KEEP_T={'Glok Highest':'musicbox','Glok':'celesta','toy piano':'toy','sitar (high ovtave)':'piano','Domra (low)':'bass',
 'recorder':'clar','saxophone 1':'tpt','String 1':'cello','String':'strings','recorder 1':'calliope','toy piano 1':'clicks',
 'recorder 2':'hum','toy piano 1 riff':'vox','rhodes':'choir'}
KEEP_B=['Master','toy piano bus','Intruments 2','Glokenspeil Bus','DRONE A','Instruments','String Bus']
P={k:[] for k in KEEP_T.values()}
D={}
for f in glob.glob('1/Track_1_Final/interchange/*/midifiles/*.mid'):
    div,notes,*_=smfr.read(f);D[os.path.basename(f)[:2]]=[(s/div,d/div,p,v,c) for s,d,p,v,c in notes]
def q16(x): 
    g=round(x*4)/4
    return g if abs(g-x)<.09 else x
def take(src,part,tr,chans=None,quant=False,ahead=0.0,vs=1.0):
    for s,d,p,v,c in D[src]:
        if chans is not None and c not in chans: continue
        if quant: s=q16(s)
        P[part].append((max(0,s-ahead),d,p+tr,max(1,min(127,int(v*vs)))))
take('01','musicbox',+5)                 # music box / wind-up: timing untouched (its slowing gaps are the point)
take('02','celesta',-7,ahead=.04,vs=.9)  # bells: by hand, a hair ahead of the beat
take('03','toy',+5,ahead=.03,vs=1.6)
take('04','piano',+5,quant=True,vs=.85)  # frame: on the grid
take('05','bass',+5,quant=True)
take('07','clar',-7);take('08','tpt',-7,vs=.8)
take('09','cello',+5);take('10','strings',-7,vs=.8);take('15','choir',-7,vs=.8)
take('11','calliope',-7,chans=(0,2,3));take('11','bass',+5,chans=(1,4))   # gold stars: toy-organ + low pluck, strictly on grid
take('13','hum',-7)
for s,d,p,v,c in D['12']:                # clicks only where they mean something: wind-up, the Feed, the blackout
    if s<18 or 69<=s<111 or 190<=s<194: P['clicks'].append((s,.06,84 if p%2 else 79,min(127,v)))
for s,d,p,v,c in D['14']:                # gold-stars patter kept (down into the singing range)
    if 160<=s<190: P['vox'].append((q16(s),d,p-19,v))
# ---- new sung melody (range G#3-E4 mostly; hook cell E-C-D-A) ----
MM=[(0,3),(141,2),(143,3),(152,2),(154,3),(160,2),(190,4),(194,3)]
bq=[];q=0
while q<TOTAL: bq.append(q);q+=[x for x in MM if x[0]<=q][-1][1]
N=dict(zip('C C# D D# E F F# G G# A A# B'.split(),range(12)))
def line(bar,txt,vel=86):
    for i,b in enumerate(txt.split('|')):
        t=0
        for tok in b.split():
            n,d=tok.split(':');d=float(d)
            if n!='r': P['vox'].append((max(0,bq[bar-1+i]+t-random.gauss(.02,.02)),d*.95,12*(int(n[-1])+1)+N[n[:-1]],vel+random.randint(-7,7)))
            t+=d
HOOK='E4:1.5 C4:.5 D4:1'
VA='A3:1.5 A3:.5 B3:.5 C4:.5|C4:1 B3:2|A3:1.5 A3:.5 B3:.5 C4:.5'
VB='C4:1.5 C4:.5 D4:.5 E4:.5|E4:1 D4:2|'+HOOK
line(7,VA+'|C4:1.5 B3:.5 A3:1',80);line(13,VB+'|B3:1.5 G#3:1.5|A3:3',80)                 # First light
line(19,'E4:1.5 C4:.5 E4:1|D4:1 B3:2|E4:1.5 C4:.5 E4:1|D4:1 B3:2|D4:1 A3:1 D4:.5 E4:.5',84) # The question (ends rising)
line(38,'A3:1.5 G3:1.5|G3:1 E3:.5 G3:.5 A3:1|A3:2 G#3:1|'+HOOK+'|A3:2 C4:1|D4:1.5 A#3:.5 C4:1|B3:1.5 G#3:1.5',86) # The answer
line(45,VA+'|C4:1 B3:1|'+VB+'|B3:1 G#3:1',82)                                           # The crack (bars lose a beat)
CH=HOOK+'|B3:2 G#3:1|'+HOOK+'|A3:3|C4:1.5 A3:.5 C4:1|D4:1.5 C4:.5 A3:1|D4:1.5 C4:.5 B3:1|G#3:3'
line(71,CH,94);line(79,'A3:1 C4:1 E4:1|D4:1 B3:2|E4:1.5 C4:.5 A3:1|B3:1 D4:2',90)       # The prediction (chorus)
line(83,CH,98);line(91,'A3:1 C4:1 E4:1|D4:1 B3:2|E4:1.5 C4:.5 A3:1|B3:1 D4:1 E4:1',94)
line(95,HOOK+'|A3:3|D4:1.5 A#3:.5 C4:1|B3:1 G#3:2',96)                                  # tag: now I know
line(99,'A3:1 C4:1 E4:1|D4:1 C4:2|E4:1.5 C4:.5 E4:1|D4:1 C4:1 A3:1',72)                 # Sleep
line(105,'E4:1 D4:1 C4:1|C4:1 B3:1 A3:1|E4:1 C#4:2',68)                                 # last "Maybe": the one bright wrong note
if ONLY:
    for k in P:
        if k!=ONLY: P[k]=[(0,.01,60,1)]
def vlq(n):
    o=[n&127];n>>=7
    while n: o.insert(0,(n&127)|128);n>>=7
    return bytes(o)
def smf(path,notes,tr=0):
    ev=[]
    for s,d,n,v in notes:
        n=max(0,min(127,n-tr));ev.append((round(s*PPQ),1,bytes([0x90,n,v])));ev.append((round((s+d)*PPQ),0,bytes([0x80,n,0])))
    ev.sort(key=lambda e:(e[0],e[1]));out=b'';t=0
    for tk,_,d in ev: out+=vlq(tk-t)+d;t=tk
    out+=vlq(max(0,TOTAL*PPQ-t))+b'\xff\x2f\x00'
    open(path,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(out))+out)
v1=open(os.path.dirname(os.path.abspath(__file__))+'/build_v1.py').read()
exec(v1.split('# ---------- session ----------')[1].split("r.set('name',NAME)")[0])
# ---- the old sketch's own bar structure (3/4 with 2/4 cuts, 2/4 march, one 4/4 bar) and its markers, at 128 ----
T1=ET.parse('1/Track_1_Final/Track_1_Final.ardour').getroot()
tm=r.find('TempoMap');[tm.remove(x) for x in list(tm)]
for x in T1.find('TempoMap'): tm.append(copy.deepcopy(x))
for t in tm.find('Tempos'): t.set('npm',str(BPM));t.set('enpm',str(BPM))
for m in tm.find('Meters'): m.set('sclock',str(round(int(m.get('quarters').split(':')[0])*B*282240000)))
for x in [x for x in loc if x is not ses]: loc.remove(x)
for x in T1.find('Locations'):
    if 'IsMark' in x.get('flags'):
        m=copy.deepcopy(mk);m.set('id',nid());m.set('name',x.get('name'));m.set('start',x.get('start'));m.set('end',x.get('end'));loc.append(m)
# ---- Track 1 mix start: Track 3's faders are kept per instrument (they are the known-good levels for these sounds);
# only what Track 3 had switched nearly off is raised, and the extreme pans are pulled in. Balance must be finished by ear.
GAIN={'String Bus':.25,'rhodes':.06,'Domra (low)':.3}
PAN={'piano':.35,'bass':.5,'vox':.5,'musicbox':.62,'celesta':.4,'toy':.66,'clar':.22,'tpt':.3,'cello':.6,'strings':.7,'choir':.5,'calliope':.5,'hum':.74,'clicks':.5}
def setc(rt,nm,val):
    for c in rt.iter('Controllable'):
        if c.get('name')==nm: c.set('value',str(val))
for rt in routes:
    n=rt.get('name');part=KEEP_T.get(n)
    if n in GAIN: setc(rt,'gaincontrol',GAIN[n])
    if part: setc(rt,'pan-azimuth',PAN[part])
    if ONLY and n=='DRONE A': setc(rt,'gaincontrol',0)
names={x.get('name') for x in routes}
for port in r.iter('Port'):
    for c in list(port.findall('Connection')):
        o=c.get('other','')
        if '/' in o and ':' not in o.split('/')[0] and o.rsplit('/',1)[0] not in names: port.remove(c)
r.set('name',NAME);r.set('id-counter',str(idc[0]+10))
tree.write(f'{OUT}/{NAME}.ardour',encoding='UTF-8',xml_declaration=True)
print('written',OUT,'%.1f s'%(TOTAL*B))
