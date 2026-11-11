import struct, sys, os, glob
NN = ['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B']
def nn(n): return '%s%d' % (NN[n%12], n//12-1)
def read(path):
    d = open(path,'rb').read()
    assert d[:4]==b'MThd'
    hl, fmt, ntr, div = struct.unpack('>IHHH', d[4:14])
    pos = 8+hl; notes=[]; meta=[]; progs=[]; ccs=[]
    for _ in range(ntr):
        assert d[pos:pos+4]==b'MTrk'; ln = struct.unpack('>I', d[pos+4:pos+8])[0]
        p = pos+8; end = p+ln; t=0; rs=0; on={}
        while p<end:
            v=0
            while True:
                b=d[p]; p+=1; v=(v<<7)|(b&0x7f)
                if not b&0x80: break
            t+=v
            b=d[p]
            if b&0x80: st=b; p+=1
            else: st=rs
            if st==0xff:
                ty=d[p]; p+=1; l=0
                while True:
                    b=d[p]; p+=1; l=(l<<7)|(b&0x7f)
                    if not b&0x80: break
                meta.append((t,ty,d[p:p+l])); p+=l
            elif st in (0xf0,0xf7):
                l=0
                while True:
                    b=d[p]; p+=1; l=(l<<7)|(b&0x7f)
                    if not b&0x80: break
                p+=l
            else:
                rs=st; hi=st&0xf0; ch=st&0xf
                if hi in (0xc0,0xd0):
                    a=d[p]; p+=1
                    if hi==0xc0: progs.append((t,ch,a))
                else:
                    a=d[p]; b2=d[p+1]; p+=2
                    if hi==0x90 and b2>0: on.setdefault((ch,a),[]).append((t,b2))
                    elif hi==0x80 or (hi==0x90 and b2==0):
                        if on.get((ch,a)):
                            s,vel=on[(ch,a)].pop(0); notes.append((s,t-s,a,vel,ch))
                    elif hi==0xb0: ccs.append((t,ch,a,b2))
        pos=end
    notes.sort()
    return div, notes, meta, progs, ccs
if __name__=='__main__':
    for f in sorted(glob.glob(os.path.join(sys.argv[1],'*.mid'))):
        div, notes, meta, progs, ccs = read(f)
        if not notes: print(os.path.basename(f),'EMPTY'); continue
        ps=[n[2] for n in notes]; vs=[n[3] for n in notes]
        offg = sum(1 for n in notes if (n[0] % (div//4)) not in (0,)) 
        print('%-28s div %d notes %4d range %s-%s vel %d-%d (distinct %d) off-16th-grid %d%% chans %s progs %s cc %s first %.1fq last %.1fq' % (os.path.basename(f), div, len(notes), nn(min(ps)), nn(max(ps)), min(vs), max(vs), len(set(vs)), 100*offg//len(notes), sorted(set(n[4] for n in notes)), sorted(set((c,p) for _,c,p in progs)), sorted(set(c[2] for c in ccs)), notes[0][0]/div, (notes[-1][0]+notes[-1][1])/div))
        tempos=[(t/div, 60000000/int.from_bytes(m,'big')) for t,ty,m in meta if ty==0x51]
        ts=[(t/div, m[0], 2**m[1]) for t,ty,m in meta if ty==0x58]
        if tempos or ts: print('     tempos', tempos[:12], 'timesigs', ts[:12])
