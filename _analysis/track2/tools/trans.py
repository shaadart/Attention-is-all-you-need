import sys, subprocess, numpy as np
NN=['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B']
def nm(m): return '%s%d'%(NN[m%12],m//12-1)
def f0track(p, sr=16000, n=1024, hop=160):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.float32)
    thr=np.sqrt(np.mean(x**2))*0.25
    out=[]
    for i in range(0,len(x)-n,hop):
        w=x[i:i+n]; e=np.sqrt(np.mean(w**2))
        if e<thr: out.append((0,e)); continue
        w=w*np.hanning(n); s=np.fft.rfft(w,2*n); ac=np.fft.irfft(np.abs(s)**2)[:n]; ac/=ac[0]+1e-12
        lo=sr//450; hi=sr//75; k=lo+np.argmax(ac[lo:hi])
        if ac[k]<0.55: out.append((0,e)); continue
        # parabolic
        a,b,c=ac[k-1],ac[k],ac[k+1]; kk=k+0.5*(a-c)/(a-2*b+c+1e-12)
        out.append((sr/kk,e))
    return np.array(out), hop/sr
for p in sys.argv[1:]:
    tr,dt=f0track(p); f=tr[:,0]
    midi=np.where(f>0, 69+12*np.log2(np.maximum(f,1)/440), 0)
    # tuning offset
    v=midi[midi>0]; dev=(v-np.round(v)); print('==',p.split('/')[-1],'mean cents dev %+.0f, spread %.0f'%(100*np.median(dev),100*np.std(dev)))
    notes=[]; cur=None
    for i,m in enumerate(midi):
        r=int(round(m)) if m>0 else None
        if cur and r==cur[0]: cur[2]=i
        else:
            if cur: notes.append(cur)
            cur=[r,i,i] if r else None
    if cur: notes.append(cur)
    notes=[(a,b*dt,(c-b+1)*dt) for a,b,c in notes if (c-b+1)*dt>=0.09]
    # merge print: phrases split by gaps > 0.6s
    beat=60/128; line=[]; last=None; start=None
    for a,t,d in notes:
        if last is not None and t-last>0.7:
            print('  %6.1fs | %s'%(start,' '.join(line))); line=[]; start=None
        if start is None: start=t
        line.append('%s(%.1f)'%(nm(a),d/beat)); last=t+d
    if line: print('  %6.1fs | %s'%(start,' '.join(line)))
    import collections
    pc=collections.Counter(); 
    for a,t,d in notes: pc[NN[a%12]]+=d
    tot=sum(pc.values()); print('  pitch-class time%:',' '.join('%s:%d'%(k,100*v/tot) for k,v in pc.most_common()))
