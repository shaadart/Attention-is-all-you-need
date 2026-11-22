"""GPT-2 small (124M) in plain numpy, with every internal exposed.

No torch on this machine, so this is a from-scratch forward pass on the real
OpenAI weights (Hugging Face `openai-community/gpt2`, model.safetensors).
Everything the simulations show is computed here; nothing is invented.

Weights live outside the repo: ~/.cache/aiayn-gpt2/ (see README in this folder).
"""
import json, os, re, struct
import numpy as np

CACHE = os.path.expanduser("~/.cache/aiayn-gpt2")
N_LAYER, N_HEAD, D = 12, 12, 768
DH = D // N_HEAD


# ---------------------------------------------------------------- weights
def load_safetensors(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
    base = 8 + n
    mm = np.memmap(path, dtype=np.uint8, mode="r")
    out = {}
    for k, v in header.items():
        if k == "__metadata__":
            continue
        assert v["dtype"] == "F32", (k, v["dtype"])
        a, b = v["data_offsets"]
        out[k] = np.frombuffer(mm[base + a: base + b], dtype=np.float32).reshape(v["shape"])
    return out


class Weights:
    def __init__(self):
        raw = load_safetensors(os.path.join(CACHE, "model.safetensors"))
        g = lambda k: raw[k] if k in raw else raw["transformer." + k]
        self.wte, self.wpe = g("wte.weight"), g("wpe.weight")
        self.lnf = (g("ln_f.weight"), g("ln_f.bias"))
        self.blocks = []
        for i in range(N_LAYER):
            p = f"h.{i}."
            self.blocks.append(dict(
                ln1=(g(p + "ln_1.weight"), g(p + "ln_1.bias")),
                qkv=(g(p + "attn.c_attn.weight"), g(p + "attn.c_attn.bias")),
                proj=(g(p + "attn.c_proj.weight"), g(p + "attn.c_proj.bias")),
                ln2=(g(p + "ln_2.weight"), g(p + "ln_2.bias")),
                fc=(g(p + "mlp.c_fc.weight"), g(p + "mlp.c_fc.bias")),
                fcp=(g(p + "mlp.c_proj.weight"), g(p + "mlp.c_proj.bias")),
            ))


# ---------------------------------------------------------------- tokenizer
def bytes_to_unicode():
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b); cs.append(256 + n); n += 1
    return dict(zip(bs, map(chr, cs)))


# GPT-2's pattern uses \p{L} / \p{N}; the stdlib has no \p, so letters = [^\W\d_].
# shortcut: exact for ASCII and most Latin text, may differ on exotic scripts; install `regex` to upgrade.
PAT = re.compile(r"""'s|'t|'re|'ve|'m|'ll|'d| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+""")


class Tokenizer:
    def __init__(self):
        self.enc = json.load(open(os.path.join(CACHE, "vocab.json")))
        self.dec = {v: k for k, v in self.enc.items()}
        merges = open(os.path.join(CACHE, "merges.txt"), encoding="utf-8").read().split("\n")[1:-1]
        self.ranks = {tuple(m.split()): i for i, m in enumerate(merges)}
        self.b2u = bytes_to_unicode()
        self.u2b = {v: k for k, v in self.b2u.items()}

    def bpe(self, word):
        parts = list(word)
        while len(parts) > 1:
            pairs = [(self.ranks.get((a, b), 1e18), i) for i, (a, b) in enumerate(zip(parts, parts[1:]))]
            r, i = min(pairs)
            if r == 1e18:
                break
            parts = parts[:i] + [parts[i] + parts[i + 1]] + parts[i + 2:]
        return parts

    def encode(self, text):
        ids = []
        for tok in PAT.findall(text):
            u = "".join(self.b2u[b] for b in tok.encode("utf-8"))
            ids += [self.enc[p] for p in self.bpe(u)]
        return ids

    def piece(self, i):
        """Decoded text of one token, bytes kept honest (may be a broken UTF-8 fragment)."""
        return bytes(self.u2b[c] for c in self.dec[i]).decode("utf-8", errors="replace")


# ---------------------------------------------------------------- model
def layernorm(x, gb, eps=1e-5):
    m = x.mean(-1, keepdims=True)
    v = ((x - m) ** 2).mean(-1, keepdims=True)
    return (x - m) / np.sqrt(v + eps) * gb[0] + gb[1]


def gelu(x):
    return 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x ** 3)))


def softmax(x, axis=-1):
    x = x - x.max(axis, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis, keepdims=True)


def forward(W, ids, capture=True):
    """Returns dict with logits and (if capture) every internal the sims need."""
    ids = np.asarray(ids)
    n = len(ids)
    x = (W.wte[ids] + W.wpe[np.arange(n)]).astype(np.float32)
    mask = np.triu(np.full((n, n), -1e10, dtype=np.float32), 1)
    cap = dict(resid=[x.copy()], attn=[], mlp_pre=[], mlp_act=[], attn_out=[], mlp_out=[], scores=[]) if capture else None
    for B in W.blocks:
        h = layernorm(x, B["ln1"])
        qkv = h @ B["qkv"][0] + B["qkv"][1]
        q, k, v = np.split(qkv, 3, axis=-1)
        q = q.reshape(n, N_HEAD, DH).transpose(1, 0, 2)
        k = k.reshape(n, N_HEAD, DH).transpose(1, 0, 2)
        v = v.reshape(n, N_HEAD, DH).transpose(1, 0, 2)
        s = q @ k.transpose(0, 2, 1) / np.sqrt(DH) + mask
        a = softmax(s)
        o = (a @ v).transpose(1, 0, 2).reshape(n, D)
        ao = o @ B["proj"][0] + B["proj"][1]
        x = x + ao
        h2 = layernorm(x, B["ln2"])
        pre = h2 @ B["fc"][0] + B["fc"][1]
        act = gelu(pre)
        mo = act @ B["fcp"][0] + B["fcp"][1]
        x = x + mo
        if capture:
            cap["attn"].append(a); cap["scores"].append(np.where(mask < 0, np.nan, s))
            cap["mlp_pre"].append(pre); cap["mlp_act"].append(act)
            cap["attn_out"].append(ao); cap["mlp_out"].append(mo)
            cap["resid"].append(x.copy())
    xf = layernorm(x, W.lnf)
    logits = xf @ W.wte.T
    out = dict(logits=logits)
    if capture:
        out.update(cap)
    return out


def lens(W, resid):
    """Logit lens: decode an intermediate residual stream as if it were the last layer."""
    return layernorm(resid, W.lnf) @ W.wte.T
