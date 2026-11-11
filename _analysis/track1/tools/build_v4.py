# v4 = v1 (its song, hook, sounds and mix) with v3 (the old sketch's movements on album instruments) spliced in, ~55% v3 by length.
import xml.etree.ElementTree as ET,copy,os,shutil,struct,random,glob,sys
HERE=os.path.dirname(os.path.abspath(__file__))
def comp(fn,stop):
    ns={'__file__':HERE+'/'+fn,'__name__':'x'};exec(open(HERE+'/'+fn).read().split(stop)[0],ns);return ns['P']
P1=comp('build_v1.py','def vlq(n):')          # v1 parts, time in quarters (3 per bar)
P3=comp('build_v3.py','def vlq(n):')          # v3 parts, time in quarters of the old sketch
SRC='3/test';OUT='1/Training_Data_v4';NAME='Training_Data_v4'
BPM=128;PPQ=1920;BAR=3;B=60/BPM;MARK=[]
# route -> [(source, part)]
RT={'Glok Highest':[(1,'box'),(3,'musicbox')],'Glok':[(1,'glok'),(3,'celesta')],'Glok Low':[(1,'gloklow')],
 'toy piano':[(1,'hook'),(3,'toy')],'sitar (high ovtave)':[(1,'bass'),(3,'piano')],'toy piano 1':[(1,'chords'),(3,'clicks')],
 'recorder':[(1,'vox'),(3,'vox')],'Domra (low)':[(3,'bass')],'recorder 1':[(3,'clar'),(3,'calliope')],'recorder 2':[(3,'hum')],
 'saxophone 1':[(3,'tpt')],'String 1':[(3,'cello')],'String':[(3,'strings')],'rhodes':[(3,'choir')]}
# (name, source, from_q, to_q, [(q_inside_source, beats_per_bar)...])
b=lambda n:(n-1)*3
SEG=[('1 Wind-up',3,0,18,[(0,3)]),
 ('2 Verse 1',1,b(9),b(25),[(b(9),3)]),
 ('3 The question',3,54,69,[(54,3)]),
 ('4 Chorus 1',1,b(25),b(41),[(b(25),3)]),
 ('5 The Feed (click: CUT)',3,69,99,[(69,3)]),
 ('6 The crack',3,132,160,[(132,3),(141,2),(143,3),(152,2),(154,3)]),
 ('7 Gold stars',3,160,190,[(160,2)]),
 ('8 Blackout',3,190,194,[(190,4)]),
 ('9 Chorus 2 (bells)',1,b(65),b(73),[(b(65),3)]),
 ('9b',1,b(33),b(41),[(b(33),3)]),
 ('10 The prediction: build + now I know',3,230,278,[(230,3)]),
 ('11 Sleep (last Maybe: C#)',3,278,311,[(278,3)])]
KEEP_T={r:r for r in RT};P={r:[] for r in RT};METERS=[];off=0;stat={1:0,3:0}
for i,(nm,src,q0,q1,mm) in enumerate(SEG):
    last=i==len(SEG)-1;stat[src]+=q1-q0
    if not nm.endswith('b'): MARK.append((nm,off))
    for mq,div in mm: METERS.append((off+mq-q0,div))
    for r,parts in RT.items():
        for s_,part in parts:
            if s_!=src: continue
            for s,d,p,v in (P1 if src==1 else P3)[part]:
                if q0-.12<=s<q1-.12: P[r].append((max(0,s-q0+off),d if last else min(d,q1-s+.75),p,v))
    off+=q1-q0
TOTAL=off;print('length %d quarters = %.0f s; from v1 %d%%, from v3 %d%%'%(TOTAL,TOTAL*B,100*stat[1]/TOTAL,100*stat[3]/TOTAL))
KEEP_B=['Master','toy piano bus','Intruments 2','Glokenspeil Bus','DRONE A','Instruments','String Bus']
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
MARK_,MARK=MARK,[]
v1=open(HERE+'/build_v1.py').read()
exec(v1.split('# ---------- session ----------')[1].split("r.set('name',NAME)")[0])
# meters
T1=ET.parse('1/Track_1_Final/Track_1_Final.ardour').getroot();mt=T1.find('TempoMap').find('Meters')[0]
me=r.find('TempoMap').find('Meters');[me.remove(x) for x in list(me)]
bar=1;pq=0;pd=None
for q,div in METERS:
    if div==pd: continue
    if pd: bar+=round((q-pq)/pd)
    m=copy.deepcopy(mt);m.set('divisions-per-bar',str(div));m.set('quarters',f'{q}:0');m.set('bbt',f'{bar}|1|0');m.set('sclock',str(round(q*B*282240000)));me.append(m)
    pq,pd=q,div
for nm,q in MARK_:
    m=copy.deepcopy(mk);m.set('id',nid());m.set('name',nm);m.set('start',f'b{q*PPQ}');m.set('end',f'b{q*PPQ}');loc.append(m)
# mix: v1's routes keep exactly the faders and pans v1 had; only the routes that are new from v3 get v3's settings
GAIN={'String Bus':.25,'rhodes':.06,'Domra (low)':.3}
PAN={'Domra (low)':.5,'recorder 1':.5,'recorder 2':.74,'saxophone 1':.3,'String 1':.6,'String':.7,'rhodes':.5}
for rt in routes:
    for c in rt.iter('Controllable'):
        if c.get('name')=='gaincontrol' and rt.get('name') in GAIN: c.set('value',str(GAIN[rt.get('name')]))
        if c.get('name')=='pan-azimuth' and rt.get('name') in PAN: c.set('value',str(PAN[rt.get('name')]))
names={x.get('name') for x in routes}
for port in r.iter('Port'):
    for c in list(port.findall('Connection')):
        o=c.get('other','')
        if '/' in o and ':' not in o.split('/')[0] and o.rsplit('/',1)[0] not in names: port.remove(c)
r.set('name',NAME);r.set('id-counter',str(idc[0]+10))
tree.write(f'{OUT}/{NAME}.ardour',encoding='UTF-8',xml_declaration=True)
print('written',OUT);print([(m.get('bbt'),m.get('divisions-per-bar')) for m in me])
