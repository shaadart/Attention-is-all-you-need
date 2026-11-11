import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smf import read, nn
base = sys.argv[1]; lo=float(sys.argv[2]); hi=float(sys.argv[3])
parts = [  # name, file, region pos (b), region start (b), region len (b)
 ('Glok (DecentSampler)','Take610_String 2-1.mid',521280,22080,118822),
 ('Glok Low','AI_Glok_Low_m6.mid',0,0,10**9),
 ('Glok Highest','AI_Glok_Highest_m6.mid',0,0,10**9),
 ('toy piano 1 riff','Take599_toy piano 1 riff-1.mid',517440,25920,128640),
 ('riff (Surge)','Take123_riff-1.mid',504320,0,156160),
 ('toy piano (Dexed hook)','AI_toy_piano_m6.mid',0,0,10**9),
 ('toy piano 1 (strum)','AI_toy_piano_1_m6.mid',0,0,10**9),
 ('dreamy','AI_dreamy_m6.mid',0,0,10**9),
]
for name,f,pos,st,ln in parts:
    div,notes,meta,progs,ccs = read(os.path.join(base,f))
    print('==',name,'(',f,')')
    line=[]; last=None
    for s,d,p,v,ch in notes:
        qf = s/div
        if qf*1920 < st or qf*1920 >= st+ln: continue
        q = (pos-st)/1920 + qf
        bar = int(q//4)+1; bt = q - (bar-1)*4 + 1
        if bar<lo or bar>hi: continue
        if bar!=last:
            if line: print('  bar %3d: %s' % (last,' '.join(line)))
            line=[]; last=bar
        line.append('%s@%.2f(%.2f,v%d)' % (nn(p),bt,d/div,v))
    if line: print('  bar %3d: %s' % (last,' '.join(line)))
