# v2 "circus waltz": Track 3 sounds pushed to the background, circus band (ACE Fluid Synth, GM) in front.
import xml.etree.ElementTree as ET,copy,os,shutil,struct,random,glob,sys
random.seed(11)
SRC='3/test';OUT='1/Training_Data_v2';NAME='Training_Data_v2'
BPM=128;PPQ=1920;BAR=3;B=60/BPM;TOTAL=96*BAR
KEEP_T={'recorder':'vox','toy piano 1':'chords','toy piano':'hook','Glok':'glok','Glok Low':'gloklow','Glok Highest':'box'}
KEEP_B=['Master','toy piano bus','Intruments 2','Glokenspeil Bus','DRONE A']
FL={'Calliope':[(0,82)],'Tuba':[(0,58)],'Accordion':[(0,21)],'Circus Drums':[],
    'Candy':[(0,78),(1,76),(2,56),(3,47),(4,123),(5,79),(6,8),(7,70)]}
WH,BOT,TPT,TIMP,BIRD,OCA,CEL,BSN=range(8)
N=dict(zip('C C# D D# E F F# G G# A A# B'.split(),range(12)))
def p(s): return 12*(int(s[-1])+1)+N[s[:-1]]
CH={'Am':'A3 C4 E4','F':'A3 C4 F4','C':'G3 C4 E4','G':'G3 B3 D4','E':'G#3 B3 E4','Dm':'A3 D4 F4','D':'A3 D4 F#4','A':'A3 C#4 E4'}
ROCK={'Am':'A5 C6 A5 E5','F':'A5 C6 A5 F5','C':'G5 C6 G5 E5','G':'G5 B5 G5 D5','Dm':'A5 D6 A5 F5','E':'G#5 B5 G#5 E5','A':'A5 C#6 A5 E5'}
P={k:[] for k in KEEP_T.values()};F={k:[] for k in FL}
def add(part,bar,beat,dur,note,vel=80,tr=0,ch=0):
    n=(note if isinstance(note,int) else p(note))+tr;t=(bar-1)*BAR+beat
    if part in P: P[part].append((t,dur,n,vel))
    else: F[part].append((t,dur,n,vel,ch))
def line(part,bar,txt,vel=84,tr=0,ch=0,st=.95):
    for i,b in enumerate(txt.split('|')):
        t=0
        for tok in b.split():
            n,d=tok.split(':');d=float(d)
            if n!='r': add(part,bar+i,t,d*st,n,vel,tr,ch)
            t+=d
def dr(bar,beat,note,vel): add('Circus Drums',bar,beat,.2,note,vel,0,9)
def oompah(bar,chords,bassn,vel=78,walk=False,drums=0):
    for i,(c,b) in enumerate(zip(chords,bassn)):
        fifth=(not walk) and i%2==1 and chords[i-1]==c
        add('Tuba',bar+i,0,.9,b,vel+6,-5 if fifth else 0)
        for k in (1,2):
            for n in CH[c].split(): add('Accordion',bar+i,k,.38,n,vel-22+random.randint(-4,4),12)
        if drums:
            dr(bar+i,0,36,70+drums*12)
            for k in (1,2): dr(bar+i,k,38,28+drums*14+random.randint(-5,5))
            if drums>1:
                for k in (1,2): dr(bar+i,k,54,50)
            if i%(8 if drums<2 else 4)==0: dr(bar+i,0,49,84)
def roll(bar,beat0,beats,v0,v1):
    n=int(beats*4)
    for k in range(n): dr(bar,beat0+k/4,38,int(v0+(v1-v0)*k/n))
def rock(part,bar,chords,tr=0,vel=58):
    for i in range(0,len(chords),2):
        for k,n in enumerate(ROCK[chords[i]].split()): add(part,bar+i+k//2,(k%2)*1.5,1.4,n,vel+random.randint(-12,16),tr)
def strum(bar,c,dur,vel):
    for n in CH[c].split(): add('chords',bar,0,dur,n,vel)
def gliss(part,ch,bar,beat,a,b,vel):
    st=1 if b>a else -1
    for k,n in enumerate(range(a,b+st,st)): add(part,bar,beat+k/4,.24,n,vel,0,ch)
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
def sec(n,b): MARK.append((n,b))
# 1-8 INTRO: hum, music box stops one note short; a bird; then the show is announced
sec('Intro: hum + music box',1)
line('box',5,'E6:1.5 C6:1.5|D6:3|E6:1.5 C6:1.5|D6:3',62)
add('Candy',5,2.5,.3,74,40,0,BIRD)                       # candy: one bird, answered at the very end
roll(8,0,3,22,100);gliss('Candy',WH,8,1.5,84,89,70)      # drum roll + slide whistle up
# 9-24 VERSE 1: oom-pah-pah, calliope only answers at the ends of lines
sec('Verse 1: oom-pah',9);dr(9,0,49,80)
oompah(9,VCH,VB);oompah(17,VCH2,VB2)
line('vox',9,V1);line('vox',17,V2)
line('Calliope',12,'r:1 C5:.5 D5:.5 C5:.5 A4:.5',66);line('Calliope',20,'r:1 C5:.5 D5:.5 E5:.5 C5:.5',66)
dr(16,1,81,60);dr(16,2,81,48)
line('Calliope',24,'B4:.5 C5:.5 C#5:.5 D5:.5 D#5:.5 E5:.5',86)   # chromatic circus run into the chorus
# 25-40 CHORUS 1: full band, calliope carries the tune
sec('Chorus 1: big top',25)
oompah(25,CCH,CB,84,drums=1);oompah(33,CCH2,CB2,84,drums=1)
line('vox',25,C1,92);line('vox',33,C2,92)
line('Calliope',25,C1,84,12);line('Calliope',33,C2,84,12)
dr(40,1.5,58,70)                                          # vibraslap: the "boing" before the bowl
# 41-56 GOLDFISH: the band falls into the bowl. bubbles, a tuba that sings, a message from Track 3
sec('Goldfish: under water',41)
gliss('Candy',WH,41,0,88,76,60)                           # slide whistle falling in
for b,c in ((41,'F'),(43,'C'),(45,'F'),(47,'C'),(49,'Dm'),(51,'E')): strum(b,c,5.5,50)
for b in range(41,53):                                    # celesta bubbles
    for k in range(6):
        if random.random()<.38: add('Candy',b,k/2,.3,random.choice(['A6','C7','D7','E7','G6']),random.randint(28,52),0,CEL)
for beat,n in ((3,80),(3.5,81),(6,80),(6.5,80)): dr(41,beat,n,34)   # hidden: triangle taps ".-  .." = A I in Morse
line('Tuba',45,C2,88,-12,st=1.0)                          # the tuba sings the chorus alone, low and tender
line('Candy',46,'r:1 A5:.5 C6:.5 E6:1|',52,0,OCA);line('Candy',50,'r:1 D6:.5 F6:.5 A6:1|',52,0,OCA)  # ocarina "blub" answers
line('Candy',53,'E5:1.5 C#5:.5 D5:1|A4:3|A#4:5',70,0,BOT,1.0)  # bottle: Track 3's hook, once, from the future
roll(55,1,5,18,112);add('Candy',56,0,3,'E2',70,0,TIMP)
# 57-72 VERSE 2: bass walks down by semitones, bassoon mocks the singer, music box hides inside
sec('Verse 2: the walk down',57);dr(57,0,49,90)
oompah(57,XCH,XB,80,walk=True,drums=1);oompah(65,VCH2,VB2,80,drums=1)
line('vox',57,V1.replace('G3:2 C4:1','A3:2 C4:1'));line('vox',65,V2)
line('Candy',60,'r:1 C3:1 A2:1',74,0,BSN);line('Candy',64,'r:1.5 B2:.75 G#2:.75',74,0,BSN);line('Candy',68,'r:1 C3:1 A2:1',74,0,BSN)
line('box',61,'E7:1.5 C7:.5 D7:1|A6:3',26);line('box',69,'E7:1.5 C7:.5 D7:1|A6:3',24)   # hidden: 5th-listen music box
rock('gloklow',65,VCH2,-12,48)
line('Candy',72,'r:1 E5:.5 E5:.25 E5:.25 G#5:.5 B5:.5',92,0,TPT,.8)                  # trumpet fanfare
line('Calliope',72,'r:1.5 B4:.25 C5:.25 C#5:.25 D5:.25 D#5:.25 E5:.25',80)
# 73-88 CHORUS 2: everyone, bells in octaves, and the one wrong note (C#)
sec('Chorus 2: everyone',73)
oompah(73,CCH,CB,90,drums=2);oompah(81,CCH3,CB3,90,drums=2)
line('vox',73,C1,96);line('vox',81,C2end,98)
line('Calliope',73,C1,90,12);line('Calliope',81,C2end,90,12)
line('Candy',79,HOOK+'|A3:3',84,12,TPT);line('Candy',87,HOOK+'|C#4:3',92,12,TPT)
line('hook',73,HOOK+'|A3:3',80,24);line('hook',87,HOOK+'|C#4:3',84,24)
rock('glok',73,CCH);rock('glok',81,CCH3);rock('gloklow',81,CCH3,-12,50);rock('box',81,CCH3,12,50)
# 89-96 OUTRO: one last stab, the tent is empty, the box winds down onto the wrong note, the bird answers
sec('Outro: empty tent',89)
dr(89,0,49,100);dr(89,0,36,100);add('Tuba',89,0,1.2,'A1',96)
for n in CH['A'].split(): add('Accordion',89,0,1.0,n,80,12)
strum(89,'A',9,46)
for beat,n,d in ((0,'E6',2),(2,'C6',3),(5.2,'D6',4.5),(10.5,'C#6',10)): add('box',91,beat,d,n,56)
add('Candy',95,1.5,.3,74,36,0,BIRD);add('Candy',95,2.1,.3,76,30,0,BIRD)
sec('End',97)
# feel: tune and bells by hand, slightly ahead; band (tuba, accordion, drums) on the grid
def hum(L,mean,sd): return [(max(0,e[0]-random.gauss(mean,sd)/B),e[1],e[2],max(20,min(127,e[3]+random.randint(-7,7))))+tuple(e[4:]) for e in L]
for k in ('glok','gloklow','box'): P[k]=hum(P[k],.022,.020)
P['vox']=hum(P['vox'],.010,.012);F['Calliope']=hum(F['Calliope'],.014,.012);F['Candy']=hum(F['Candy'],.006,.010)
def vlq(n):
    o=[n&127];n>>=7
    while n: o.insert(0,(n&127)|128);n>>=7
    return bytes(o)
def smf(path,notes,tr=0,progs=()):
    ev=[(0,-1,bytes([0xC0|c,pg])) for c,pg in progs]
    for e in notes:
        s,d,n,v=e[:4];c=e[4] if len(e)>4 else 0
        ev.append((round(s*PPQ),1,bytes([0x90|c,n-tr,v])));ev.append((round((s+d)*PPQ),0,bytes([0x80|c,n-tr,0])))
    ev.sort(key=lambda e:(e[0],e[1]));out=b'';t=0
    for tk,_,d in ev: out+=vlq(tk-t)+d;t=tk
    out+=vlq(max(0,TOTAL*PPQ-t))+b'\xff\x2f\x00'
    open(path,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(out))+out)
v1=open(os.path.dirname(os.path.abspath(__file__))+'/build_v1.py').read()
exec(v1.split('# ---------- session ----------')[1].split("r.set('name',NAME)")[0])
# ---------- circus band: ACE Fluid Synth routes copied from the old sketch, sent through the tape bus ----------
T1=ET.parse('1/Track_1_Final/Track_1_Final.ardour').getroot()
t0=[x for x in T1.find('Routes') if x.get('name')=='Music Box'][0]
p0=[x for x in T1.find('Playlists') if x.get('id')==t0.get('midi-playlist')][0]
bus=routes.find("Route[@name='toy piano bus']")
for k,(nm,progs) in enumerate(FL.items()):
    g=ET.fromstring(ET.tostring(t0).decode().replace('Music Box',nm));m={}
    for e in g.iter():
        if 'id' in e.attrib: m[e.get('id')]=nid();e.set('id',m[e.get('id')])
        if e.tag=='Connection' and e.get('other','').startswith('Master/'): e.set('other',e.get('other').replace('Master/','toy piano bus/'))
        if e.tag=='PresentationInfo': e.set('order',str(900+k))
    plid=nid();g.set('midi-playlist',plid)
    for old,new in m.items():
        if os.path.isdir(f'1/Track_1_Final/plugins/{old}'): shutil.copytree(f'1/Track_1_Final/plugins/{old}',f'{OUT}/plugins/{new}')
    routes.append(g)
    for port in bus.iter('Port'):
        if 'audio_in' in (port.get('name') or ''): ET.SubElement(port,'Connection',{'other':f"{nm}/audio_out {port.get('name')[-1]}"})
    fn=f"T1_{nm.replace(' ','_')}.mid";smf(f'{OUT}/interchange/{NAME}/midifiles/{fn}',F[nm],0,progs)
    s=copy.deepcopy(tmplS);sid=nid();s.set('id',sid);s.set('name',fn);s.attrib.pop('take-id',None);s.set('captured-for',nm);srcs.append(s)
    pl=copy.deepcopy(p0);[pl.remove(x) for x in list(pl)];pl.set('id',plid);pl.set('name',nm);pl.set('orig-track-id',g.get('id'))
    rg=copy.deepcopy(tmplR);rg.set('id',nid());rg.set('name',f'T1 {nm}');rg.set('start','b0');rg.set('length',f'b{TOTAL*PPQ}@b0')
    rg.set('source-0',sid);rg.set('master-source-0',sid);rg.set('muted','0');rg.set('ancestral-start','b0');rg.set('ancestral-length','b0@b0')
    pl.append(rg);regs.append(copy.deepcopy(rg));pls.append(pl);print(nm,len(F[nm]),'notes')
names={x.get('name') for x in routes}
for port in r.iter('Port'):
    for c in list(port.findall('Connection')):
        o=c.get('other','')
        if '/' in o and ':' not in o.split('/')[0] and o.rsplit('/',1)[0] not in names: port.remove(c)
r.set('name',NAME);r.set('id-counter',str(idc[0]+10))
tree.write(f'{OUT}/{NAME}.ardour',encoding='UTF-8',xml_declaration=True)
print('written',OUT,'96 bars, %.1f s'%(TOTAL*B))
