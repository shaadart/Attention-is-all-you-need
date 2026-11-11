import wave
from song import *
def rd(p):
    with wave.open(p) as f:
        k, ch = f.getnframes(), f.getnchannels()
        b = np.frombuffer(f.readframes(k), "u1").reshape(-1, 3)
    x = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
    return (np.where(x >= 2 ** 23, x - 2 ** 24, x) / 2 ** 23).reshape(-1, ch)
