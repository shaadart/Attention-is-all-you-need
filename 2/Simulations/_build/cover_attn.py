"""The numbers on the cover (13_cover.html): GPT-2 small reading the album title.

Prints one JS line to paste into the cover's DATA block:
the last token's attention to every token, for all 12 layers x 12 heads, plus the
next-token facts quoted in the figure labels. Real weights, nothing invented.
Run: python3 cover_attn.py   (needs ~/.cache/aiayn-gpt2, see gpt2.py)
"""
import json
import numpy as np
from gpt2 import Weights, Tokenizer, forward, softmax

TITLE = "Attention is all you need"
W, T = Weights(), Tokenizer()
ids = T.encode(TITLE)
r = forward(W, ids)
last = np.stack(r["attn"])[:, :, -1, :]                  # [L, H, n]: what " need" looks at
p = softmax(r["logits"][-1])
order = np.argsort(-p)
rank = lambda w: int(np.where(order == T.encode(w)[0])[0][0]) + 1

assert np.allclose(last.sum(-1), 1, atol=1e-4)            # every head's row is a distribution
out = dict(
    pieces=[T.piece(i) for i in ids],
    attn=np.round(last, 4).tolist(),
    next=[T.piece(int(order[0])), round(float(p[order[0]]) * 100, 2)],
    rankYes=rank(" yes"),
    pYes=float(f"{p[T.encode(' yes')[0]] * 100:.2g}"),
)
print("const DATA = " + json.dumps(out, separators=(",", ":")) + ";")
