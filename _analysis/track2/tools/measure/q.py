"""q.py [t0 t1] name=path ...  -> rms, peak, corr, side-mid, bands for a time window (seconds in file)"""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from an import load, db, bands, BANDS
a = sys.argv[1:]; t0, t1 = 0, 1e9
if "=" not in a[0]: t0, t1 = float(a[0]), float(a[1]); a = a[2:]
print("%-10s  rms    pk  corr  s-m | " % "" + " ".join("%5d" % b[0] for b in BANDS))
for it in a:
    n, p = it.split("=", 1); x, sr = load(p); x = x[int(t0 * sr):int(min(t1, len(x) / sr) * sr)]
    L, R = x[:, 0], x[:, 1]
    c = np.corrcoef(L, R)[0, 1] if L.std() > 0 and R.std() > 0 else 1
    sm = db(np.sqrt((((L - R) / 2) ** 2).mean())) - db(np.sqrt((((L + R) / 2) ** 2).mean()))
    print("%-10s %5.1f %5.1f %5.2f %4.0f | " % (n[:10], db(np.sqrt((x ** 2).mean())), db(np.abs(x).max()), c, sm) + " ".join("%5.0f" % v for v in bands(x, sr)))
