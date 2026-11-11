import sys, subprocess, numpy as np
NN=['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B']
def name(f):
    m=int(round(69+12*np.log2(f/440))); return '%s%d'%(NN[m%12],m//12-1)
def load(p, sr=16000):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32), sr
for p in sys.argv[1:]:
    x,sr=load(p); n=2048; hop=512
    f0=[]; rms=[]
    for i in range(0,len(x)-n,hop):
        w=x[i:i+n]*np.hanning(n); e=np.sqrt(np.mean(w**2)); rms.append(e)
        if e<1e-4: f0.append(0); continue
        s=np.fft.rfft(w,2*n); ac=np.fft.irfft(np.abs(s)**2)[:n]; ac/=ac[0]+1e-12
        lo=sr//600; hi=sr//60
        k=lo+np.argmax(ac[lo:hi]); f0.append(sr/k if ac[k]>0.6 else 0)
    f0=np.array(f0); rms=np.array(rms); v=f0>0
    print('==',p.split('/')[-1],'dur %.1fs'%(len(x)/sr),'rms %.1f dBFS'%(20*np.log10(np.sqrt(np.mean(x**2))+1e-12)),'voiced(periodic) %d%%'%(100*v.mean()))
    if v.sum()>10:
        q=np.percentile(f0[v],[5,25,50,75,95]); print('   f0 pct 5/25/50/75/95:',' '.join('%s(%.0f)'%(name(a),a) for a in q))
    # spectral bands
    X=np.abs(np.fft.rfft(x[:sr*60] if len(x)>sr*60 else x))**2; fr=np.fft.rfftfreq(min(len(x),sr*60),1/sr)
    tot=X.sum()+1e-20
    print('   bands% ', ' '.join('%s:%.0f'%(l,100*X[(fr>=a)&(fr<b)].sum()/tot) for l,a,b in [('<80',0,80),('80-250',80,250),('250-1k',250,1000),('1-4k',1000,4000),('4-8k',4000,8000)]))
    seg=int(10*sr/hop); line=[]
    for j in range(0,len(f0),seg):
        ff=f0[j:j+seg]; vv=ff>0
        line.append('%s/%d%%'%(name(np.median(ff[vv])) if vv.sum()>5 else '--',100*vv.mean()))
    print('   per10s median f0/voiced:',' '.join(line))
