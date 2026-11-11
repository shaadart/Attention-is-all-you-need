import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smf import read, nn
base = sys.argv[1]
# bar map: meters at quarters
meters = [(0,3),(141,2),(143,3),(152,2),(154,3),(160,2),(190,4),(194,3)]
def bbt(q):
    bar=1; cur=0.0
    for i,(mq,n) in enumerate(meters):
        nxt = meters[i+1][0] if i+1<len(meters) else 1e9
        if q < nxt:
            b = int((q-mq)//n); return bar+b, (q-mq) - b*n + 1
        bar += int((nxt-mq)//n)
marks = {0:'1 Wind-up',18:'2 First light',54:'3 The question',69:'4 The Feed',111:'5 The answer',132:'6 The crack',160:'7 Gold stars',190:'8 Blackout',194:'9 The prediction',278:'10 Sleep'}
print('markers (quarters -> bar):', {v:(k,bbt(k)[0], round(k*60/132,1)) for k,v in marks.items()})
for f in sys.argv[2:]:
    div, notes, meta, progs, ccs = read(os.path.join(base,f))
    print('==', f)
    line=[]; lastbar=None
    for s,d,p,v,ch in notes:
        q=s/div; b,bt=bbt(q)
        if b!=lastbar:
            if line: print('  bar %3d: %s' % (lastbar,' '.join(line)))
            line=[]; lastbar=b
        line.append('%s@%.2f(%.2f,v%d)' % (nn(p),bt,d/div,v))
    if line: print('  bar %3d: %s' % (lastbar,' '.join(line)))
