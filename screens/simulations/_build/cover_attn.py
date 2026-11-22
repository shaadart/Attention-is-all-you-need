"""The numbers on the cover (13_cover.html): GPT-2 small reading the album title.

Prints one JS line to paste into the cover's DATA block. Real weights, nothing invented.
Run: python3 cover_attn.py   (needs ~/.cache/aiayn-gpt2, see gpt2.py)

The 144 lines. The last token, " need", has 144 heads (12 layers x 12); together they hand out
144 heads' worth of attention over the title's 6 tokens. Each token gets lines in proportion to the
attention it receives, rounded so the total stays 144 (largest remainder), and every head draws
exactly one line, to the token the optimal pairing gives it (the assignment that keeps the most real
attention, solved exactly below). So the lines can be counted from either end and the counts hold:
per token = its share of attention, per head = one.
"""
import json
import numpy as np
from gpt2 import Weights, Tokenizer, forward, softmax

TITLE = "Attention is all you need"


def hungarian(cost):
    """Minimum-cost perfect assignment for a square matrix (O(n^3)). Returns col for each row."""
    n = len(cost)
    INF = float("inf")
    u, v, p, way = [0.0] * (n + 1), [0.0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [INF] * (n + 1), [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], INF, 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    col = [0] * n
    for j in range(1, n + 1):
        col[p[j] - 1] = j - 1
    return col


W, T = Weights(), Tokenizer()
ids = T.encode(TITLE)
r = forward(W, ids)
last = np.stack(r["attn"])[:, :, -1, :]                  # [L, H, n]: what " need" looks at
L, H, n = last.shape
p = softmax(r["logits"][-1])
order = np.argsort(-p)
rank = lambda w: int(np.where(order == T.encode(w)[0])[0][0]) + 1
assert np.allclose(last.sum(-1), 1, atol=1e-4)            # every head's row is a distribution

# lines per token: attention mass in heads' worth, largest remainder to a total of L*H
mass = last.sum((0, 1))
lines = np.floor(mass).astype(int)
lines[np.argsort(-(mass - lines))[: L * H - lines.sum()]] += 1
assert lines.sum() == L * H

# one line per head: pair heads with token slots to keep the most attention
w = last.reshape(L * H, n)
slots = [j for j in range(n) for _ in range(lines[j])]
pick = hungarian([[-w[i, j] for j in slots] for i in range(L * H)])
assign = [slots[pick[i]] for i in range(L * H)]
assert np.bincount(assign, minlength=n).tolist() == lines.tolist()
kept = sum(w[i, assign[i]] for i in range(L * H))

out = dict(
    pieces=[T.piece(i) for i in ids],
    attn=np.round(last, 4).tolist(),
    mass=np.round(mass, 3).tolist(),
    lines=lines.tolist(),
    assign=assign,                                       # head l*12+h draws its one line to token assign[l*12+h]
    kept=round(float(kept), 3),
    next=[T.piece(int(order[0])), round(float(p[order[0]]) * 100, 2)],
    rankYes=rank(" yes"),
    pYes=float(f"{p[T.encode(' yes')[0]] * 100:.2g}"),
)
print("const DATA = " + json.dumps(out, separators=(",", ":")) + ";")
