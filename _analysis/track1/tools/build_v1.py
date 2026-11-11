# Builds 1/Training_Data_v1 from a COPY of Track 3's session (sounds, buses, master chain) + new Track 1 notes.
import xml.etree.ElementTree as ET,copy,os,shutil,struct,random,glob,sys
random.seed(7)
SRC='3/test';OUT='1/Training_Data_v1';NAME='Training_Data_v1'
BPM=128;PPQ=1920;BAR=3
KEEP_T={'sitar (high ovtave)':'bass','recorder':'vox','toy piano 1':'chords','toy piano':'hook','Glok':'glok','Glok Low':'gloklow','Glok Highest':'box'}
KEEP_B=['Master','toy piano bus','Intruments 2','Glokenspeil Bus','DRONE A']
N=dict(zip('C C# D D# E F F# G G# A A# B'.split(),range(12)))
def p(s): return 12*(int(s[-1])+1)+N[s[:-1]]
CH={'Am':'A3 C4 E4','F':'A3 C4 F4','C':'G3 C4 E4','G':'G3 B3 D4','E':'G#3 B3 E4','Dm':'A3 D4 F4','D':'A3 D4 F#4','A':'A3 C#4 E4'}
ROCK={'Am':'A5 C6 A5 E5','F':'A5 C6 A5 F5','C':'G5 C6 G5 E5','G':'G5 B5 G5 D5','Dm':'A5 D6 A5 F5','E':'G#5 B5 G#5 E5','A':'A5 C#6 A5 E5'}
P={k:[] for k in set(KEEP_T.values())}   # part -> (beat,dur,pitch,vel)
def add(part,bar,beat,dur,note,vel=80,tr=0): P[part].append(((bar-1)*BAR+beat,dur,p(note)+tr,vel))
def line(part,bar,txt,vel=84,tr=0):
    # txt: bars split by '|', tokens note:dur or r:dur
    for i,b in enumerate(txt.split('|')):
        t=0
        for tok in b.split():
            n,d=tok.split(':');d=float(d)
            if n!='r': add(part,bar+i,t,d*0.95,n,vel,tr)
            t+=d
def comp(bar,chords,bassn,sway,vel=70):
    for i,(c,b) in enumerate(zip(chords,bassn)):
        for n in CH[c].split(): add('chords',bar+i,0,2.6,n,vel)
        if sway:
            for n in CH[c].split()[1:]: add('chords',bar+i,1.5,1.3,n,vel-14)
        add('bass',bar+i,0,2.5,b,78)
        if sway: add('bass',bar+i,1.5,1.2,b,62)
def rock(part,bar,chords,tr=0,vel=74):
    for i in range(0,len(chords),2):
        ns=ROCK[chords[i]].split()
        for k,n in enumerate(ns): add(part,bar+i+k//2,(k%2)*1.5,1.4,n,vel+random.randint(-14,22),tr)
HOOK='E4:1.5 C4:.5 D4:1'
V1=HOOK+'|A3:2 C4:1|D4:1.5 C4:.5 A3:1|C4:3|'+HOOK+'|G3:2 C4:1|D4:1.5 C4:.5 B3:1|B3:1.5 G#3:1.5'
V2=HOOK+'|A3:2 C4:1|D4:1.5 C4:.5 A3:1|C4:3|D4:1.5 E4:.5 D4:1|A3:2 B3:1|C4:1 B3:1 G#3:1|B3:3'
C1=HOOK+'|A3:3|'+HOOK+'|G3:2 C4:1|D4:1.5 B3:.5 C4:1|D4:2 E4:1|'+HOOK+'|A3:3'
C2=HOOK+'|A3:3|'+HOOK+'|G3:2 C4:1|D4:1.5 C4:.5 A3:1|D4:3|E4:1.5 D4:.5 B3:1|G#3:3'
C2end=HOOK+'|A3:3|'+HOOK+'|G3:2 C4:1|D4:1.5 C4:.5 A3:1|D4:3|'+HOOK+'|C#4:3'
VCH=['Am','Am','F','F','C','C','E','E'];VB='A2 A2 F2 F2 C3 C3 E2 E2'.split()
VCH2=['Am','Am','F','F','Dm','Dm','E','E'];VB2='A2 A2 F2 F2 D3 D3 E2 E2'.split()
XCH=['Am','Am','Am','D','F','F','E','E'];XB='A2 G#2 G2 F#2 F2 F2 E2 E2'.split()
CCH=['F','F','C','C','G','G','Am','Am'];CB='F2 F2 C3 C3 G2 G2 A2 A2'.split()
CCH2=['F','F','C','C','Dm','Dm','E','E'];CB2='F2 F2 C3 C3 D3 D3 E2 E2'.split()
CCH3=['F','F','C','C','Dm','Dm','A','A'];CB3='F2 F2 C3 C3 D3 D3 A2 A2'.split()
MARK=[]
def sec(name,bar): MARK.append((name,bar))
# INTRO 1-8: drone alone, then the music box stops one note short
sec('Intro (hum, music box)',1)
line('box',5,'E6:1.5 C6:1.5|D6:3|E6:1.5 C6:1.5|D6:3',66)
# VERSE 1 9-24
sec('Verse 1',9)
comp(9,VCH,VB,False);comp(17,VCH2,VB2,False)
line('vox',9,V1);line('vox',17,V2)
# CHORUS 1 25-40
sec('Chorus 1',25)
comp(25,CCH,CB,True,78);comp(33,CCH2,CB2,True,78)
line('vox',25,C1,92);line('vox',33,C2,92)
for b in (25,31,33): line('hook',b,HOOK+'|A3:3',96,24)
rock('glok',33,CCH2)
# GOLD STARS 41-48 (strictly on the grid)
sec('Gold stars',41)
comp(41,VCH,VB,False,60)
for i,c in enumerate(VCH):
    ns=CH[c].split()
    for k in range(3): add('hook',41+i,k,0.45,ns[(k+i)%3],88,24)
line('box',47,'E6:1.5 C6:1.5|D6:3',60)
# VERSE 2 49-64 (chromatic bass walks down)
sec('Verse 2',49)
comp(49,XCH,XB,False);comp(57,VCH2,VB2,False)
line('vox',49,V1.replace('G3:2 C4:1','A3:2 C4:1'));line('vox',57,V2)
rock('gloklow',57,VCH2,-12,60)
# CHORUS 2 65-80: bells in octaves, then the one wrong note (C#)
sec('Chorus 2',65)
comp(65,CCH,CB,True,82);comp(73,CCH3,CB3,True,82)
line('vox',65,C1,96);line('vox',73,C2end,98)
for b in (65,71,73,79): line('hook',b,HOOK+('|A3:3' if b<79 else '|C#4:3'),100,24)
rock('glok',65,CCH);rock('glok',73,CCH3)
rock('gloklow',67,CCH[2:],-12);rock('gloklow',73,CCH3,-12)
rock('box',73,CCH3,12,64)
# OUTRO 81-92: music box winds down, lands on the wrong note, hum stays
sec('Outro (wind-down)',81)
for c,b in ((81,'A'),(85,'A')):
    for n in CH[b].split(): add('chords',c,0,8,n,52)
add('bass',81,0,9,'A2',60)
for beat,n,d in ((0,'E6',2),(2,'C6',3),(5.2,'D6',4.5),(10.5,'C#6',12)): add('box',83,beat,d,n,58)
sec('End',93)
TOTAL=92*BAR
# feel: tune and bells by hand, slightly AHEAD of the beat; frame (chords, bass, hook) on the grid
B=60/BPM
for k,(mean,sd) in {'glok':(.022,.020),'gloklow':(.024,.020),'box':(.020,.018),'vox':(.010,.012)}.items():
    P[k]=[(max(0,s-(random.gauss(mean,sd))/B),d,n,max(30,min(127,v+random.randint(-8,8)))) for s,d,n,v in P[k]]
def vlq(n):
    o=[n&127];n>>=7
    while n: o.insert(0,(n&127)|128);n>>=7
    return bytes(o)
def smf(path,notes,tr):
    ev=[]
    for s,d,n,v in notes:
        ev.append((round(s*PPQ),1,bytes([0x90,n-tr,v])));ev.append((round((s+d)*PPQ),0,bytes([0x80,n-tr,0])))
    ev.sort(key=lambda e:(e[0],e[1]));out=b'';t=0
    for tk,_,d in ev: out+=vlq(tk-t)+d;t=tk
    out+=vlq(TOTAL*PPQ-t)+b'\xff\x2f\x00'
    open(path,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(out))+out)
# ---------- session ----------
if os.path.exists(OUT): sys.exit('refusing to overwrite '+OUT)
tree=ET.parse(SRC+'/master-2.ardour');r=tree.getroot()
idc=[int(r.get('id-counter'))+1000]
def nid(): idc[0]+=1;return str(idc[0])
os.makedirs(f'{OUT}/interchange/{NAME}/midifiles');os.makedirs(f'{OUT}/interchange/{NAME}/audiofiles')
routes=r.find('Routes');keepnames=set(KEEP_T)|set(KEEP_B)
for rt in list(routes):
    if rt.get('name') not in keepnames: routes.remove(rt)
srcs=r.find('Sources');regs=r.find('Regions');pls=r.find('Playlists')
tmplS=copy.deepcopy([x for x in srcs if x.get('type')=='midi'][0])
tmplR=None
for pl in pls:
    for rg in pl:
        if rg.tag=='Region' and rg.get('type')=='midi': tmplR=copy.deepcopy(rg);break
    if tmplR is not None: break
for c in list(tmplR): tmplR.remove(c)
drone=routes.find("Route[@name='DRONE A']");dpl=[x for x in pls if x.get('id')==drone.get('audio-playlist')][0]
dregs=[x for x in dpl if x.tag=='Region'];d0=dregs[0]
print('drone regions',[(x.get('name'),x.get('start'),x.get('length')) for x in dregs])
dsrc={v for k,v in d0.attrib.items() if 'source-' in k}
keepS=[x for x in srcs if x.get('id') in dsrc]
for x in list(srcs): srcs.remove(x)
for x in keepS:
    srcs.append(x);print('drone src',x.attrib)
    for f in glob.glob(f'{SRC}/interchange/*/audiofiles/'+x.get('name')): shutil.copy(f,f'{OUT}/interchange/{NAME}/audiofiles/')
for x in list(regs): regs.remove(x)
# tile the drone across the song
ln,pos=d0.get('length').split('@');unit=ln[0];L=int(ln[1:])
L=min(L,round((TOTAL*B+4)*282240000)) if unit=='a' else L
Lbeats=L/PPQ if unit=='b' else L/282240000/B
for x in dregs: dpl.remove(x)
t=0;i=0
while t<TOTAL:
    g=copy.deepcopy(d0);g.set('id',nid());g.set('name',f'drone.{i}');g.set('muted','0')
    g.set('length',f'{unit}{L}@'+(f'b{round(t*PPQ)}' if unit=='b' else f'a{round(t*B*282240000)}'))
    dpl.append(g);regs.append(copy.deepcopy(g));t+=Lbeats;i+=1
keeppl={drone.get('audio-playlist')}
for rt in routes:
    part=KEEP_T.get(rt.get('name'))
    for mm in rt.iter('MuteMaster'): mm.set('muted','0')
    tr=0
    for pr in rt.findall('Processor'):
        if 'Transpose' in pr.get('name',''):
            for port in pr.iter('Port'):
                if port.get('symbol')=='transpose' or port.get('symbol')=='trans': tr=int(float(port.get('value')))
            print(rt.get('name'),'transpose ports',[(q.get('symbol'),q.get('value')) for q in pr.iter('Port')],'active',pr.get('active'))
            if pr.get('active') in ('0','no'): tr=0
        d=f"{SRC}/plugins/{pr.get('id')}"
        if os.path.isdir(d): shutil.copytree(d,f"{OUT}/plugins/{pr.get('id')}")
    if not part: continue
    keeppl.add(rt.get('midi-playlist'))
    fn=f'T1_{part}.mid';smf(f'{OUT}/interchange/{NAME}/midifiles/{fn}',P[part],tr)
    s=copy.deepcopy(tmplS);sid=nid();s.set('id',sid);s.set('name',fn);s.attrib.pop('take-id',None);s.set('captured-for',rt.get('name'));srcs.append(s)
    pl=[x for x in pls if x.get('id')==rt.get('midi-playlist')][0]
    for x in list(pl): pl.remove(x)
    g=copy.deepcopy(tmplR);g.set('id',nid());g.set('name',f'T1 {part}');g.set('start','b0');g.set('length',f'b{TOTAL*PPQ}@b0')
    g.set('source-0',sid);g.set('master-source-0',sid);g.set('muted','0');g.set('ancestral-start','b0');g.set('ancestral-length','b0@b0')
    pl.append(g);regs.append(copy.deepcopy(g))
    print(rt.get('name'),'->',part,len(P[part]),'notes, range',min(n for _,_,n,_ in P[part])-tr,max(n for _,_,n,_ in P[part])-tr,'written transpose',tr)
for x in list(pls):
    if x.get('id') not in keeppl: pls.remove(x)
for tag in ('UnusedPlaylists','Selection'):
    e=r.find(tag)
    if e is not None:
        for x in list(e): e.remove(x)
tm=r.find('TempoMap')
for grp in tm:
    for x in list(grp)[1:]: grp.remove(x)
t0=tm.find('Tempos')[0];t0.set('npm',str(BPM));t0.set('enpm',str(BPM))
m0=tm.find('Meters')[0];print('meter attrs',m0.attrib);m0.set('divisions-per-bar','3')
loc=r.find('Locations');ses=[x for x in loc if 'IsSessionRange' in x.get('flags')][0];mk=copy.deepcopy([x for x in loc if x.get('flags')=='IsMark'][0])
for x in list(loc): loc.remove(x)
ses.set('start','b0');ses.set('end',f'b{TOTAL*PPQ}');loc.append(ses)
for nm,bar in MARK:
    m=copy.deepcopy(mk);m.set('id',nid());m.set('name',nm);b=f'b{(bar-1)*BAR*PPQ}';m.set('start',b);m.set('end',b);loc.append(m)
r.set('name',NAME);r.set('id-counter',str(idc[0]+10))
tree.write(f'{OUT}/{NAME}.ardour',encoding='UTF-8',xml_declaration=True)
print('written',OUT,'bars 92, length %.1f s'%(TOTAL*B))
