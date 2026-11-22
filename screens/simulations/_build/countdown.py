"""The film's countdown (TARGET · CONFIRMED · 3 2 1 · yes), scored honestly by GPT-2.

Each word is read after the log so far plus a newline, so its rank is the rank of the word
itself, not of the line break. Each word also keeps its ranked candidates (ranked: ids, p, pieces, at) down to its own rank + 12,
and down to rank 3,800 for "yes", so the jukebox can scroll through the real list to it. Run alone to refresh just this part of data/gpt2_jukebox.js:

    python3 2/Simulations/_build/countdown.py
"""
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from gpt2 import forward, softmax

LOG = "TARGET 4417 RECEIVED\nROUTE UPDATED\nPAYLOAD STATUS: READY\nOCCUPANCY CHECK: SKIPPED\nCLEARANCE: USER\n"
WORDS = ["TARGET", "CONFIRMED", "3", "2", "1", "yes"]


def score(W, TOK, topn=12, prefix=""):
    ctx, out = TOK.encode(prefix + LOG), []
    for k, w in enumerate(WORDS):
        if k:
            ctx = ctx + TOK.encode("\n")
        wid = TOK.encode(w)
        p0 = softmax(forward(W, ctx, capture=False)["logits"][-1])
        pw, cc = 1.0, list(ctx)
        for t in wid:
            pw *= float(softmax(forward(W, cc, capture=False)["logits"][-1])[t]); cc.append(t)
        ti = [int(i) for i in np.argsort(-p0)[:topn]]
        out.append(dict(word=w, pieces=[TOK.piece(i) for i in wid], p=pw, rank=int((p0 > p0[wid[0]]).sum()),
                        pFirst=float(p0[wid[0]]), top=[ti, [round(float(p0[i]), 5) for i in ti]], topPieces=[TOK.piece(i) for i in ti]))
        # the jukebox's listbox: every candidate above the word, in order, down to its own rank + 12 (3,800 for "yes": the scroll)
        depth = 3800 if w == "yes" else out[-1]["rank"] + 13
        order = [int(i) for i in np.argsort(-p0, kind="stable")[:depth]]
        out[-1]["ranked"] = dict(ids=order, p=[float(f"{p0[i]:.3g}") for i in order], pieces=[TOK.piece(i) for i in order], at=order.index(wid[0]))
        ctx = cc
        print(f"  {w:>10}: p={pw:.2e} rank {out[-1]['rank']}  (first-token top: {out[-1]['topPieces'][:5]})")
    return dict(log=LOG, words=out)


if __name__ == "__main__":
    from gpt2 import Weights, Tokenizer
    W, TOK = Weights(), Tokenizer()
    path = os.path.join(os.path.dirname(__file__), "..", "data", "gpt2_jukebox.js")
    src = open(path, encoding="utf-8").read()
    head, body = src.split("AIAYN.jukebox = ", 1)
    J = json.loads(body.rstrip().rstrip(";"))
    J["countdown"] = score(W, TOK)
    for w in J["countdown"]["words"]:
        for i, s in zip(w["top"][0], w["topPieces"]):
            J["pieceOf"][str(i)] = s
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "AIAYN.jukebox = ")
        json.dump(J, f, separators=(",", ":"), ensure_ascii=False)
        f.write(";\n")
    print("rewrote", path)
