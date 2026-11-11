"""per-section level + band analysis of a wav (float or pcm), numpy only"""
import sys, subprocess, numpy as np
def load(p, sr=48000):
    raw = subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).reshape(-1,2), sr
def db(x): return 20*np.log10(max(x,1e-9))
BANDS=[(20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
def bands(x,sr):
    m=x.mean(1); n=len(m)
    if n<2048: return [ -99]*len(BANDS)
    S=np.abs(np.fft.rfft(m*np.hanning(n)))**2; f=np.fft.rfftfreq(n,1/sr)
    tot=np.sum(m**2)+1e-20; k=np.sum(S)+1e-20
    return [10*np.log10(max(np.sum(S[(f>=a)&(f<b)])/k*tot/n,1e-12)) for a,b in BANDS]
# bar -> seconds for this song: 128 BPM to bar 69; then slide (approx. from session tempo map passed in)
def main(p, marks):
    x,sr=load(p)
    print("file",p,"dur %.1fs peak %.1f dBFS rms %.1f"%(len(x)/sr, db(np.abs(x).max()), db(np.sqrt((x**2).mean()))))
    print("sect            rms    pk   corr  side-mid | "+" ".join("%5d"%b[0] for b in BANDS))
    for name,a,b in marks:
        s=x[int(a*sr):int(b*sr)]
        if len(s)<100: continue
        L,R=s[:,0],s[:,1]; mid=(L+R)/2; side=(L-R)/2
        c=np.corrcoef(L,R)[0,1] if L.std()>0 and R.std()>0 else 1
        print("%-13s %6.1f %5.1f %5.2f %6.1f   | "%(name,db(np.sqrt((s**2).mean())),db(np.abs(s).max()),c,db(np.sqrt((side**2).mean()))-db(np.sqrt((mid**2).mean())))+" ".join("%5.0f"%v for v in bands(s,sr)))
if __name__=="__main__":
    bar=lambda b:(b-1)*1.875
    off=float(sys.argv[2]) if len(sys.argv)>2 else 0
    S=[("intro 1-4",1,5),("intro 5-8",5,9),("verse1",9,17),("pre",17,21),("chorus1",21,27),("softmax",27,29),("verse2",29,37),("chorus2",37,45),("lift 1-4",45,49),("lift 5-8",49,53),("lift 9-12",53,57),("top57",57,58)]
    marks=[(n,bar(a)+off,bar(b)+off) for n,a,b in S]
    marks+= [("final->end",bar(59)+off, bar(59)+off+19),("tail", bar(59)+off+19, 999)]
    main(sys.argv[1],marks)
