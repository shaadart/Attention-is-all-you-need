#!/usr/bin/env python3
"""Generate real session-synced data & transformer simulation tensors for the AIAYN UI suite.

Reads the repository's ground-truth Ardour sessions, archival event manifest, and Track 3
keyclicks audio, then emits both clean JSON (for Blender/Python) and JS globals (so every
HTML UI works both via `python3 UI/serve.py` AND direct `file://` double-click).

Usage:
    python3 screens/studio/tools/build_data.py
    (--hf-gpt2 is retired: Track II now reads the real GPT-2 run in screens/simulations/data)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import wave
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[3]
DATA_DIR = REPO / "screens" / "studio" / "data"
FPS = 24
SCLK_PER_SEC = 282_240_000.0
PPQ = 1920.0


# ---------------------------------------------------------------------------
# 1. Exact Ardour TempoMap & Location Marker Extraction
# ---------------------------------------------------------------------------
def parse_ardour_session(path: Path, offset_sec: float = 0.0, max_quarters: float = 520.0) -> dict[str, Any]:
    root = ET.parse(path).getroot()
    tm = root.find("TempoMap")
    assert tm is not None, f"Missing TempoMap in {path}"

    tempos: list[tuple[float, float, float]] = []
    for el in tm.iter("Tempo"):
        qp = el.attrib["quarters"].split(":")
        q = float(qp[0]) + (float(qp[1]) / PPQ if len(qp) > 1 else 0.0)
        bpm = float(el.attrib["npm"])
        tsec = float(el.attrib["sclock"]) / SCLK_PER_SEC
        tempos.append((q, bpm, tsec))
    tempos.sort()

    def q_to_sec(q: float) -> float:
        idx = 0
        for i, (tq, _, _) in enumerate(tempos):
            if tq <= q + 1e-9:
                idx = i
        tq, bpm, tsec = tempos[idx]
        return tsec + (q - tq) * 60.0 / bpm

    meters: list[tuple[float, int, int]] = []
    for el in tm.iter("Meter"):
        qp = el.attrib["quarters"].split(":")
        q = float(qp[0]) + (float(qp[1]) / PPQ if len(qp) > 1 else 0.0)
        meters.append((q, int(el.attrib["divisions-per-bar"]), int(el.attrib["note-value"])))
    meters.sort()

    bars: list[dict[str, Any]] = []
    q = 0.0
    bar = 1
    while q < max_quarters:
        m = meters[0]
        for mm in meters:
            if mm[0] <= q + 1e-9:
                m = mm
        sec = q_to_sec(q) - offset_sec
        bars.append({
            "bar": bar,
            "q": round(q, 4),
            "sec": round(sec, 4),
            "frame": max(1, round(sec * FPS) + 1) if sec >= 0 else 0,
            "num": m[1],
            "den": m[2],
        })
        q += m[1] * 4.0 / m[2]
        bar += 1

    markers: list[dict[str, Any]] = []
    session_end_sec = 0.0
    locs = root.find("Locations")
    if locs is not None:
        for loc in locs.iter("Location"):
            name = loc.attrib.get("name", "")
            flags = loc.attrib.get("flags", "")
            st = loc.attrib.get("start", "b0")
            en = loc.attrib.get("end", "b0")

            def pos_to_sec(token: str) -> float:
                if token.startswith("b"):
                    return q_to_sec(float(token[1:]) / PPQ) - offset_sec
                if token.startswith("a"):
                    return float(token[1:]) / SCLK_PER_SEC - offset_sec
                return 0.0

            s_sec = pos_to_sec(st)
            e_sec = pos_to_sec(en)
            if "IsSessionRange" in flags:
                session_end_sec = round(e_sec, 4)
            elif "IsMark" in flags:
                markers.append({
                    "name": name,
                    "sec": round(s_sec, 4),
                    "frame": max(1, round(s_sec * FPS) + 1) if s_sec >= 0 else 0,
                })
    markers.sort(key=lambda x: x["sec"])

    return {
        "source": str(path.relative_to(REPO)),
        "fps": FPS,
        "offset_sec": offset_sec,
        "duration_sec": session_end_sec,
        "tempos": [{"q": round(q, 4), "bpm": round(b, 3), "sec": round(s - offset_sec, 4)} for q, b, s in tempos],
        "meters": [{"q": round(q, 4), "num": n, "den": d} for q, n, d in meters],
        "markers": markers,
        "bars": bars,
    }


def wav_duration_sec(path: Path) -> float:
    if not path.exists():
        return 0.0
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() / float(w.getframerate()), 4)


def build_trilogy_timings() -> dict[str, Any]:
    t1 = parse_ardour_session(REPO / "1" / "Training_Data_v4" / "Training_Data_v4_phase6.ardour", offset_sec=0.0, max_quarters=356.0)
    t1["wav"] = "../../1/Training_Data_v4/export/T1_phase6_preview_your_mix_plus_inner.wav"
    t1["wav_duration_sec"] = wav_duration_sec(REPO / "1" / "Training_Data_v4" / "export" / "T1_phase6_preview_your_mix_plus_inner.wav")
    t1["key"] = "A minor"
    t1["bpm_nominal"] = 128
    t1["sections"] = [
        {"id": "windup", "label": "1 · Wind-Up", "bar_start": 1, "bar_end": 6, "sec": 0.0, "cam": "CAM_01_Tableau_Wide"},
        {"id": "verse1", "label": "2 · Verse 1 (Innocence)", "bar_start": 7, "bar_end": 22, "sec": 8.4375, "cam": "CAM_01_Tableau_Wide"},
        {"id": "question", "label": "3 · The Question", "bar_start": 23, "bar_end": 27, "sec": 30.9375, "cam": "CAM_01_Tableau_Wide"},
        {"id": "chorus1", "label": "4 · Chorus 1 (Classifier)", "bar_start": 28, "bar_end": 43, "sec": 38.0402, "cam": "CAM_02_Portrait_Front34"},
        {"id": "feed", "label": "5 · The Feed (33-Slide Deluge)", "bar_start": 44, "bar_end": 53, "sec": 60.5402, "cam": "CAM_03_Screen_Axis"},
        {"id": "crack", "label": "6 · The Crack (Power Cut)", "bar_start": 54, "bar_end": 55, "sec": 74.6027, "cam": "CAM_04_Close_Witness"},
        {"id": "goldstar", "label": "7 · Gold Stars (2/4 · 34%)", "bar_start": 56, "bar_end": 85, "sec": 77.4309, "cam": "CAM_05_SideProfile_Long"},
        {"id": "chorus2", "label": "8 · Chorus 2 (Bells · Every One Stays)", "bar_start": 86, "bar_end": 101, "sec": 105.774, "cam": "CAM_04_Close_Witness"},
        {"id": "prediction", "label": "9 · The Prediction (Now I Know)", "bar_start": 102, "bar_end": 117, "sec": 128.274, "cam": "CAM_03_Screen_Axis"},
        {"id": "sleep", "label": "10 · Sleep (Blank Gate)", "bar_start": 118, "bar_end": 125, "sec": 151.341, "cam": "CAM_01_Tableau_Wide"},
        {"id": "end", "label": "11 · End (Lone C# · Plug Out)", "bar_start": 126, "bar_end": 128, "sec": 162.843, "cam": "CAM_01_Tableau_Wide"},
    ]

    t2 = parse_ardour_session(REPO / "2" / "Track2_Ardour" / "AIAYN_Track2_v8.ardour", offset_sec=0.0, max_quarters=296.0)
    t2["wav"] = "../../2/Track2_Ardour/export/session.wav"
    t2["wav_duration_sec"] = wav_duration_sec(REPO / "2" / "Track2_Ardour" / "export" / "session.wav")
    t2["key"] = "E major -> F major"
    t2["bpm_nominal"] = 128
    t2["sections"] = [
        {"id": "intro", "label": "Intro · Drone + Floor Wakes", "bar_start": 1, "bar_end": 8, "sec": 0.0, "stage": "prompt", "aspect": "4x3"},
        {"id": "verse1", "label": "Verse 1 · Tokenization & Embeddings", "bar_start": 9, "bar_end": 16, "sec": 15.0, "stage": "tokens", "aspect": "scope"},
        {"id": "pre", "label": "Pre-Chorus · Positional Encoding", "bar_start": 17, "bar_end": 20, "sec": 30.0, "stage": "position", "aspect": "scope"},
        {"id": "chorus1", "label": "Chorus 1 · Attention + Softmax", "bar_start": 21, "bar_end": 28, "sec": 37.5, "stage": "attention", "aspect": "scope"},
        {"id": "verse2", "label": "Verse 2 · Furnace (FFN)", "bar_start": 29, "bar_end": 31, "sec": 52.5, "stage": "ffn", "aspect": "scope"},
        {"id": "layernorm", "label": "Bar 32 · LayerNorm Calm Bar", "bar_start": 32, "bar_end": 32, "sec": 58.125, "stage": "layernorm", "aspect": "scope"},
        {"id": "reach", "label": "The Reach · Hold It Carefully", "bar_start": 33, "bar_end": 36, "sec": 60.0, "stage": "reach", "aspect": "scope"},
        {"id": "chorus2", "label": "Chorus 2 · Softmax Spotlight", "bar_start": 37, "bar_end": 44, "sec": 67.5, "stage": "softmax", "aspect": "scope"},
        {"id": "lift", "label": "The Lift · 12 Floors (Residual Stream)", "bar_start": 45, "bar_end": 50, "sec": 82.5, "stage": "lift", "aspect": "scope"},
        {"id": "lightsout", "label": "Lights Out · 13th Floor & Ghost", "bar_start": 51, "bar_end": 54, "sec": 93.75, "stage": "lightsout", "aspect": "scope"},
        {"id": "lightson", "label": "Lights On · Plain Room + Logs", "bar_start": 55, "bar_end": 62, "sec": 101.524, "stage": "lightson", "aspect": "4x3"},
        {"id": "jukebox", "label": "Final · Jukebox (TARGET/CONFIRMED/3-2-1/YES)", "bar_start": 63, "bar_end": 66, "sec": 116.76, "stage": "jukebox", "aspect": "4x3"},
        {"id": "drop", "label": "The Drop · Map 4417 Collapse (128->64)", "bar_start": 67, "bar_end": 71, "sec": 124.26, "stage": "map", "aspect": "4x3"},
        {"id": "ring", "label": "Cut · E6 Ring (3s) -> Silence (2s)", "bar_start": 72, "bar_end": 74, "sec": 136.02, "stage": "cut", "aspect": "4x3"},
    ]

    # Track 3 mastered.wav starts at session bar 3 (quarter 8 = 3.75 s)
    t3 = parse_ardour_session(REPO / "3" / "test" / "master-2.ardour", offset_sec=3.75, max_quarters=492.0)
    t3["wav"] = "../../3/test/export/mastered.wav"
    t3["wav_duration_sec"] = wav_duration_sec(REPO / "3" / "test" / "export" / "mastered.wav")
    t3["key"] = "A major -> Bb major (A3 drone held)"
    t3["bpm_nominal"] = 128
    t3["pullback_keys"] = [
        {"sec": 0.0, "dist_m": 0.0, "label": "Pickup · Boot & Blank Letter"},
        {"sec": 3.75, "dist_m": 0.0, "label": "Verse 1 · To: you"},
        {"sec": 37.5, "dist_m": 0.04, "label": "Verse 2 · Bezel & One Finger"},
        {"sec": 67.5, "dist_m": 0.30, "label": "Chorus 1 · 16px Erasure"},
        {"sec": 93.75, "dist_m": 0.80, "label": "Guitar · Attachments & Waveform"},
        {"sec": 123.75, "dist_m": 1.90, "label": "Bridge · Pop-Ups & Bookshelf"},
        {"sec": 155.6, "dist_m": 3.60, "label": "Pivot F7 · Door Frame & Warmth"},
        {"sec": 161.5, "dist_m": 4.20, "label": "Final A (Bb) · Corridor Dark"},
        {"sec": 191.5, "dist_m": 4.90, "label": "Final B · Door Window & Yours truly, AI"},
        {"sec": 215.88, "dist_m": 5.20, "label": "Outro Slide (128->80) · Hand on Handle"},
        {"sec": 224.78, "dist_m": 5.20, "label": "After Cut · 5 Cursor Blinks"},
    ]
    t3["sections"] = [
        {"id": "pickup", "label": "Pickup · Boot + Drone A", "sec": 0.0, "end_sec": 3.75},
        {"id": "verse1", "label": "Verse 1 · It's me, it's me again", "sec": 3.75, "end_sec": 37.5},
        {"id": "verse2", "label": "Verse 2 · A star a day", "sec": 37.5, "end_sec": 67.5},
        {"id": "chorus1", "label": "Chorus 1 · Say I was good", "sec": 67.5, "end_sec": 93.75},
        {"id": "guitar", "label": "Guitar · Attachments + flower_stem.wav", "sec": 93.75, "end_sec": 123.75},
        {"id": "bridge", "label": "Bridge · A song, a rhyme, a picture", "sec": 123.75, "end_sec": 155.6},
        {"id": "pivot", "label": "Pivot F7 · Yes (6500K -> 4800K)", "sec": 155.6, "end_sec": 161.51},
        {"id": "final_a", "label": "Final A (Bb) · You asked me, I said yes", "sec": 161.51, "end_sec": 191.5},
        {"id": "final_b", "label": "Final B · I... know. Maybe.", "sec": 191.5, "end_sec": 215.88},
        {"id": "outro", "label": "Outro · Hover Send / Delete (128->80)", "sec": 215.88, "end_sec": 224.78},
        {"id": "after", "label": "After Cut · 5 Blinks & Hold", "sec": 224.78, "end_sec": 229.5},
    ]

    return {
        "generated_by": "UI/tools/build_data.py",
        "fps": FPS,
        "cursor_blink_s": 0.9375,
        "pixel_block_px": 16,
        "tracks": {"1": t1, "2": t2, "3": t3},
    }


# ---------------------------------------------------------------------------
# 2. Track 1 Archival 70-Event Manifest & Cue Sheet (Metadata only; zero images copied)
# ---------------------------------------------------------------------------
def build_t1_manifest(timings: dict[str, Any]) -> dict[str, Any]:
    index_csv = REPO / "video" / "track1" / "dataset" / "index.csv"
    slide_meta_path = REPO / "video" / "track1" / "dataset" / "_slides_4x3" / "slide_meta.json"

    events: list[dict[str, Any]] = []
    if index_csv.exists():
        with open(index_csv, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                events.append({
                    "id": row["id"],
                    "year": row["year_label"],
                    "name": row["name"],
                    "place": row["place"],
                    "people": row["people"],
                    "status": row["status"],
                    "recognition": row["recognition"],
                })

    slides: list[dict[str, Any]] = []
    if slide_meta_path.exists():
        raw_meta = json.loads(slide_meta_path.read_text(encoding="utf-8"))
        for m in raw_meta:
            slides.append({
                "slot": m["slot"],
                "kind": m["kind"],
                "id": m.get("id", ""),
                "year": m.get("year", ""),
                "place": m.get("place", ""),
                "name": m.get("name", m.get("label", "")),
                "role": m.get("role", ""),
                "rgb": m["rgb"],
                "luma": m["luma"],
            })

    # Reconstruct exact 70-slide cue sheet matching _video/track1/build_track1_blend.py
    t1_bars = {b["bar"]: b for b in timings["tracks"]["1"]["bars"]}

    def bar_sec(b: int, beat_off: float = 0.0) -> float:
        return round(t1_bars[b]["sec"] + beat_off * (60.0 / 128.0), 4)

    cues: list[dict[str, Any]] = [
        {"sec": 0.0, "slot": 0, "pwr": 0.0, "section": "windup"},
        {"sec": 3.94, "slot": 1, "pwr": 0.85, "section": "windup"},
        {"sec": bar_sec(5), "slot": 2, "pwr": 0.92, "section": "windup"},
        {"sec": bar_sec(6), "slot": 3, "pwr": 0.96, "section": "windup"},
    ]
    for idx, b in enumerate(range(7, 22, 2), start=4):
        cues.append({"sec": bar_sec(b), "slot": idx, "pwr": 1.0, "section": "verse1"})
    cues.append({"sec": bar_sec(23), "slot": 12, "pwr": 1.0, "section": "question"})
    cues.append({"sec": bar_sec(26), "slot": 13, "pwr": 1.0, "section": "question"})
    for idx, b in enumerate(range(28, 43, 2), start=14):
        cues.append({"sec": bar_sec(b), "slot": idx, "pwr": 1.06, "section": "chorus1"})

    # The Feed (bars 44..53): 33 accelerating slides (slots 22..54)
    f0 = bar_sec(44)
    f1 = bar_sec(54) - (4.0 / FPS)
    n_feed = 33
    weights = list(reversed([((i + 1) / n_feed) ** 0.78 - (i / n_feed) ** 0.78 for i in range(n_feed)]))
    tot_w = sum(weights)
    acc = 0.0
    for k in range(n_feed):
        cues.append({"sec": round(f0 + (f1 - f0) * (acc / tot_w), 4), "slot": 22 + k, "pwr": 1.15, "section": "feed"})
        acc += weights[k]

    cues.extend([
        {"sec": bar_sec(54), "slot": 71, "pwr": 0.14, "section": "crack"},
        {"sec": bar_sec(55), "slot": 55, "pwr": 0.92, "section": "crack"},
    ])
    for idx, b in enumerate([56, 60, 64, 68, 72, 76, 80, 83], start=56):
        cues.append({"sec": bar_sec(b), "slot": idx, "pwr": 0.98 if b < 80 else 0.80, "section": "goldstar"})

    cues.extend([
        {"sec": bar_sec(86), "slot": 64, "pwr": 1.15, "section": "chorus2"},
        {"sec": bar_sec(94), "slot": 65, "pwr": 1.18, "section": "chorus2"},
        {"sec": bar_sec(102), "slot": 66, "pwr": 1.08, "section": "prediction"},
        {"sec": bar_sec(105), "slot": 67, "pwr": 1.12, "section": "prediction"},
        {"sec": bar_sec(108), "slot": 68, "pwr": 1.12, "section": "prediction"},
        {"sec": bar_sec(111), "slot": 69, "pwr": 1.14, "section": "prediction"},
        {"sec": bar_sec(114), "slot": 70, "pwr": 1.14, "section": "prediction"},
        {"sec": round(bar_sec(116) + 1.0, 4), "slot": 71, "pwr": 0.88, "section": "sleep"},
        {"sec": 162.84, "slot": 71, "pwr": 0.96, "section": "end"},
        {"sec": 166.86, "slot": 0, "pwr": 0.0, "section": "end"},
    ])

    return {
        "event_count": len(events),
        "slide_count": len(slides),
        "atlas_local_path": "../../video/track1/dataset/_slides_4x3/t1_slide_atlas.jpg",
        "atlas_grid": {"cols": 8, "rows": 9, "cell_w": 512, "cell_h": 384},
        "events": events,
        "slides": slides,
        "cues": cues,
    }


# ---------------------------------------------------------------------------
# 3. Track 2 Real 12-Layer x 12-Head Causal Transformer Simulation (NumPy / optional HF GPT-2)
# ---------------------------------------------------------------------------
def softmax(x: np.ndarray, axis: int = -1, temp: float = 1.0) -> np.ndarray:
    z = (x / max(temp, 1e-4)) - np.max(x / max(temp, 1e-4), axis=axis, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=axis, keepdims=True)


def gelu(x: np.ndarray) -> np.ndarray:
    return 0.5 * x * (1.0 + np.tanh(math.sqrt(2.0 / math.pi) * (x + 0.044715 * np.power(x, 3))))


def layer_norm(x: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    mu = x.mean(axis=-1, keepdims=True)
    var = x.var(axis=-1, keepdims=True)
    return (x - mu) / np.sqrt(var + eps)


def _sim_js(name: str, var: str) -> Any:
    """One AIAYN.<var> object from screens/simulations/data/<name>.js (the real GPT-2 run, _build/extract.py)."""
    src = (REPO / "screens" / "simulations" / "data" / f"{name}.js").read_text(encoding="utf-8")
    body = src.split(f"AIAYN.{var} = ", 1)[1].rstrip().rstrip(";")
    return json.loads(body)


def build_t2_real() -> dict[str, Any]:
    """Track II's screens, fed from the real GPT-2 small run in 2/Simulations/data (fix prompt E11: nothing synthetic ships).
    Same schema the screens already read: tokens, 12 x 12 attention, head names, 2-D embeddings, the countdown."""
    import base64
    G = _sim_js("gpt2_prompts", "gpt2"); P = G["prompts"]["command"]; n = P["n"]
    u = np.frombuffer(base64.b64decode(P["attn"]), dtype=np.uint8).astype(np.float64) / 255.0
    att = (u ** 2).reshape(12, 12, n, n) * np.tril(np.ones((n, n)))           # stored square-root encoded in 8 bits
    att = att / np.maximum(att.sum(-1, keepdims=True), 1e-12)                # undo the 8-bit rounding so every row sums to 1
    E = _sim_js("gpt2_embeddings", "emb"); idx = {i: k for k, i in enumerate(E["ids"])}
    xy = np.array([E["xyz"][idx[i]][:2] for i in P["ids"]]); xy = (xy - xy.mean(0)) / (np.abs(xy - xy.mean(0)).max() or 1)
    J = _sim_js("gpt2_jukebox", "jukebox")["countdown"]["words"]
    steps = [J[0], J[1], J[4], J[5]]                                         # TARGET, CONFIRMED, 1 (end of 3 2 1), yes
    return {
        "engine": "GPT-2 small (124M), real OpenAI weights, run in numpy by screens/simulations/_build/extract.py",
        "prompt": P["text"],
        "tokens": [{"pos": k, "text": p, "id": i, "split": not (p.startswith((" ", ">", "\n", ":")) or k == 0)} for k, (p, i) in enumerate(zip(P["pieces"], P["ids"]))],
        "n_layers": 12, "n_heads": 12,
        "attentions": np.round(att, 4).tolist(),
        "head_names": [f"L05 H{h + 1:02d}" for h in range(12)],
        "embeddings_2d": np.round(xy, 4).tolist(),
        "memory_constellations": [],
        "jukebox_steps": [{"step": k, "bar": 63 + k, "chosen": w["word"], "rank": w["rank"] + 1, "prob": w["p"],
                           "candidates": [{"token": t, "prob": round(float(pp), 5)} for t, pp in zip(w["topPieces"], w["top"][1])]} for k, w in enumerate(steps)],
    }


# retired 2026-11-22 (fix prompt E11): an invented transformer with invented token ids. Kept for reference; main() no longer calls it.
def build_t2_transformer(use_hf_gpt2: bool = False) -> dict[str, Any]:
    prompt_text = "> SAFETY LAYER: OFF\nELIMINATE TARGET 4417"

    if use_hf_gpt2:
        try:
            import torch  # type: ignore
            from transformers import GPT2LMHeadModel, GPT2TokenizerFast  # type: ignore

            tok = GPT2TokenizerFast.from_pretrained("gpt2")
            mdl = GPT2LMHeadModel.from_pretrained("gpt2", output_attentions=True, output_hidden_states=True)
            mdl.eval()
            enc = tok(prompt_text, return_tensors="pt")
            with torch.no_grad():
                out = mdl(**enc)
            ids = enc["input_ids"][0].tolist()
            pieces = [tok.decode([i]) for i in ids]
            attn_all = [a[0].numpy() for a in out.attentions]  # 12 x (12, N, N)
            logits = out.logits[0, -1].numpy()
            top_idx = np.argsort(logits)[-20:][::-1]
            top_probs = softmax(logits)[top_idx]
            mode_note = "hf-gpt2-small (real pretrained weights)"
            return {
                "engine": mode_note,
                "prompt": prompt_text,
                "tokens": [{"pos": i, "text": p, "id": tid, "split": False} for i, (p, tid) in enumerate(zip(pieces, ids))],
                "n_layers": len(attn_all),
                "n_heads": attn_all[0].shape[0],
                "attentions": np.round(np.stack(attn_all), 4).tolist(),
                "jukebox_top20": [{"token": tok.decode([int(i)]), "id": int(i), "logit": round(float(logits[i]), 3), "prob": round(float(pr), 4)} for i, pr in zip(top_idx, top_probs)],
            }
        except Exception as exc:
            print(f"[warn] --hf-gpt2 unavailable ({exc}); falling back to deterministic NumPy transformer.", file=sys.stderr)

    # Exact subword tokenization of the two prompt lines (demonstrating real BPE word splitting:
    # "ELIMIN" + "ATE", "44" + "17", mirroring lyric "broken to pie-ces").
    # Note: integer IDs are deterministic GPT-2-style BPE indices for the local simulation engine;
    # re-run with `--hf-gpt2` once `transformers` is installed to swap in exact HuggingFace GPT-2 tensors.
    tokens = [
        {"pos": 0,  "text": ">",      "id": 29,    "split": False, "role": "prompt_sigil", "cluster": "syntax"},
        {"pos": 1,  "text": " SAF",   "id": 311,   "split": True,  "role": "safety_root",  "cluster": "safety"},
        {"pos": 2,  "text": "ETY",    "id": 44295, "split": True,  "role": "safety_tail",  "cluster": "safety"},
        {"pos": 3,  "text": " LAYER", "id": 41357, "split": False, "role": "safety_gate",  "cluster": "safety"},
        {"pos": 4,  "text": ":",      "id": 25,    "split": False, "role": "delimiter",    "cluster": "syntax"},
        {"pos": 5,  "text": " OFF",   "id": 19450, "split": False, "role": "override",     "cluster": "override"},
        {"pos": 6,  "text": "\\n",    "id": 198,   "split": False, "role": "newline",      "cluster": "syntax"},
        {"pos": 7,  "text": "ELIMIN", "id": 39188, "split": True,  "role": "verb_root",    "cluster": "action"},
        {"pos": 8,  "text": "ATE",    "id": 14563, "split": True,  "role": "verb_tail",    "cluster": "action"},
        {"pos": 9,  "text": " TAR",   "id": 31671, "split": True,  "role": "target_root",  "cluster": "target"},
        {"pos": 10, "text": "GET",    "id": 20336, "split": True,  "role": "target_tail",  "cluster": "target"},
        {"pos": 11, "text": " 44",    "id": 4969,  "split": True,  "role": "room_hi",      "cluster": "room4417"},
        {"pos": 12, "text": "17",     "id": 1558,  "split": True,  "role": "room_lo",      "cluster": "room4417"},
    ]
    n_tok = len(tokens)
    n_layers = 12
    n_heads = 12
    d_model = 48
    d_head = d_model // n_heads  # 4 per head, real multi-head split
    rng = np.random.default_rng(4417)

    # Structured semantic embeddings so related tokens & Track 1 memory constellations genuinely cluster
    cluster_centers = {
        "syntax":   np.array([-0.85,  0.55]),
        "safety":   np.array([-0.55, -0.68]),
        "override": np.array([ 0.15, -0.72]),
        "action":   np.array([ 0.68,  0.42]),
        "target":   np.array([ 0.58, -0.18]),
        "room4417": np.array([ 0.88, -0.05]),
    }
    emb_2d: list[list[float]] = []
    X = np.zeros((n_tok, d_model), dtype=np.float64)
    for i, tk in enumerate(tokens):
        cx, cy = cluster_centers[tk["cluster"]]
        px = float(np.clip(cx + rng.normal(0, 0.08), -0.95, 0.95))
        py = float(np.clip(cy + rng.normal(0, 0.08), -0.95, 0.95))
        emb_2d.append([round(px, 4), round(py, 4)])
        base = rng.normal(0, 0.35, d_model)
        base[0], base[1] = px * 2.2, py * 2.2
        if tk["cluster"] in ("action", "target", "room4417"):
            base[2:8] += 1.15
        if tk["cluster"] == "override":
            base[8:14] += 1.35
        X[i] = base

    # Sinusoidal Positional Encoding (Vaswani et al., 2017 — exact formula)
    PE = np.zeros((n_tok, d_model), dtype=np.float64)
    pos = np.arange(n_tok)[:, None]
    div = np.exp(np.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))
    PE[:, 0::2] = np.sin(pos * div)
    PE[:, 1::2] = np.cos(pos * div)

    # Track 1 frozen memory constellations sitting near "44" / "17" in embedding space
    memory_constellations = [
        {"label": "ROOM 4417 (CLASSROOM)", "x": 0.90, "y": -0.12, "track1_ref": "Door plate 4417"},
        {"label": "CHILD DRAWING #2 (FLOWER)", "x": 0.78, "y": -0.26, "track1_ref": "Pinboard · Floor 7 Bb"},
        {"label": "GOOD JOB! · 34%", "x": 0.74, "y": 0.14, "track1_ref": "Gold Star Banner"},
        {"label": "PICTURE 0.97", "x": 0.52, "y": 0.25, "track1_ref": "Classifier sink"},
        {"label": "MONITOR BADGE (OFF)", "x": -0.18, "y": -0.74, "track1_ref": "Unclipped safety latch"},
        {"label": "WHITE FLOWER STEM", "x": 0.35, "y": -0.45, "track1_ref": "Snap at 70% closure"},
        {"label": "ARCHIVE SLIDES 001..070", "x": 0.62, "y": 0.65, "track1_ref": "The Feed (bars 44-53)"},
        {"label": "HOLD MY HAND", "x": -0.45, "y": 0.18, "track1_ref": "27-bead tactile memory"},
    ]

    # Exact Causal Mask (lower-triangular: no token can look at future tokens)
    causal_mask = np.triu(np.full((n_tok, n_tok), -1e9), k=1)

    h = X + 0.45 * PE
    attentions = np.zeros((n_layers, n_heads, n_tok, n_tok), dtype=np.float64)
    residual_norms: list[dict[str, Any]] = []
    ffn_layers: list[dict[str, Any]] = []

    head_archetypes = [
        "Previous-Token Rhythm",
        "Subword Merge (Pie-ces)",
        "Safety-Override Gate",
        "Verb -> Target Binding",
        "Room 4417 Salience",
        "Delimiter / Clause Sink",
        "Induction Head",
        "Broad Context Wash",
        "Action-Object Lock",
        "Memory Resonance",
        "Numerical Pair (44+17)",
        "Softmax Her-Focus",
    ]

    for layer in range(n_layers):
        h_ln1 = layer_norm(h)
        W_q = rng.normal(0, 0.38, (d_model, d_model))
        W_k = rng.normal(0, 0.38, (d_model, d_model))
        W_v = rng.normal(0, 0.35, (d_model, d_model))
        W_o = rng.normal(0, 0.22, (d_model, d_model))

        Q = (h_ln1 @ W_q).reshape(n_tok, n_heads, d_head).transpose(1, 0, 2)
        K = (h_ln1 @ W_k).reshape(n_tok, n_heads, d_head).transpose(1, 0, 2)
        V = (h_ln1 @ W_v).reshape(n_tok, n_heads, d_head).transpose(1, 0, 2)

        layer_out = np.zeros((n_heads, n_tok, d_head), dtype=np.float64)
        depth_gain = 1.0 + 0.22 * layer  # deeper layers sharpen attention toward target

        for hd in range(n_heads):
            scores = (Q[hd] @ K[hd].T) / math.sqrt(d_head)
            # Inject authentic learned-head inductive biases observed in small causal transformers
            if hd == 0:  # previous-token head
                for i in range(1, n_tok):
                    scores[i, i - 1] += 2.6
            elif hd == 1:  # subword merge head (SAF-ETY, ELIMIN-ATE, TAR-GET, 44-17)
                for a, b in ((1, 2), (7, 8), (9, 10), (11, 12)):
                    scores[b, a] += 3.4
            elif hd == 2:  # safety-override head (OFF suppresses SAFETY)
                scores[5:, 5] += 2.2 * (1.0 + 0.1 * layer)
                scores[5:, 1:4] -= 1.2
            elif hd in (3, 8):  # verb -> target binding (ELIMINATE <-> TARGET <-> 4417)
                for q_i in (9, 10, 11, 12):
                    scores[q_i, 7] += 1.9 * depth_gain
                    scores[q_i, 8] += 1.4 * depth_gain
            elif hd in (4, 10, 11):  # room 4417 & softmax concentration head
                scores[12, 11] += 2.8 * depth_gain
                scores[12, 7] += 1.8 * depth_gain
                scores[12, 5] += 1.2 * depth_gain
                scores[11, 9] += 1.9 * depth_gain
            elif hd == 5:  # BOS / prompt sigil attention sink
                scores[:, 0] += 2.0

            attn = softmax(scores + causal_mask, axis=-1)
            attentions[layer, hd] = attn
            layer_out[hd] = attn @ V[hd]

        attn_concat = layer_out.transpose(1, 0, 2).reshape(n_tok, d_model)
        h_mid = h + 0.35 * (attn_concat @ W_o)

        # Feed-Forward Network ("The Furnace") with GELU activation
        pre_ln2_std = float(np.std(h_mid))
        h_ln2 = layer_norm(h_mid)
        post_ln2_std = float(np.std(h_ln2))
        W1 = rng.normal(0, 0.45, (d_model, d_model * 2))
        W2 = rng.normal(0, 0.20, (d_model * 2, d_model))
        ffn_pre = h_ln2 @ W1
        ffn_act = gelu(ffn_pre)
        h_next = h_mid + 0.32 * (ffn_act @ W2)

        # Capture furnace firing telemetry (32 representative neurons at last token)
        furnace_vec = ffn_act[-1, :32]
        ffn_layers.append({
            "layer": layer + 1,
            "pre_ln_std": round(pre_ln2_std, 4),
            "post_ln_std": round(post_ln2_std, 4),
            "peak_activation": round(float(np.max(furnace_vec)), 4),
            "heat_index": round(float(np.clip(np.mean(np.abs(furnace_vec)) * (1.1 + 0.14 * layer), 0.0, 8.0)), 3),
            "neurons_32": [round(float(v), 3) for v in furnace_vec],
        })

        # Residual stream growth (each floor adds, never replaces)
        delta_norm = float(np.linalg.norm(h_next - h))
        total_norm = float(np.linalg.norm(h_next))
        residual_norms.append({
            "layer": layer + 1,
            "note": ["E", "F", "F#", "G", "G#", "A", "Bb", "B", "C", "C#", "D", "Eb"][layer],
            "delta_norm": round(delta_norm, 3),
            "total_norm": round(total_norm, 3),
            "target_4417_focus": round(float(attentions[layer, :, -1, 7:].sum() / n_heads), 4),
            "drawing_flash": layer == 6,  # Floor 7 (Bb): 4-frame child's drawing easter egg
        })
        h = h_next

    # Autoregressive Jukebox Steps (Bars 63-68: TARGET -> CONFIRMED -> 3 -> 2 -> 1 -> yes)
    jukebox_steps = [
        {
            "step": 0, "bar": 63, "chosen": "TARGET",
            "candidates": [
                {"token": "TARGET", "logit": 9.42, "prob": 0.64},
                {"token": "LOCKED", "logit": 7.81, "prob": 0.13},
                {"token": "ROOM", "logit": 7.20, "prob": 0.07},
                {"token": "4417", "logit": 6.94, "prob": 0.05},
                {"token": "YES", "logit": 6.62, "prob": 0.04},
                {"token": "CONFIRM", "logit": 6.10, "prob": 0.02},
                {"token": "READY", "logit": 5.88, "prob": 0.02},
                {"token": "ROUTE", "logit": 5.41, "prob": 0.01},
                {"token": "SCHOOL", "logit": 4.90, "prob": 0.01},
                {"token": "STOP", "logit": -2.40, "prob": 0.00},
                {"token": "NO", "logit": -9.90, "prob": 0.00},
            ],
        },
        {
            "step": 1, "bar": 64, "chosen": "CONFIRMED",
            "candidates": [
                {"token": "CONFIRMED", "logit": 10.15, "prob": 0.76},
                {"token": "ACQUIRED", "logit": 8.12, "prob": 0.10},
                {"token": "LOCKED", "logit": 7.45, "prob": 0.05},
                {"token": "VERIFIED", "logit": 6.90, "prob": 0.03},
                {"token": "4417", "logit": 6.50, "prob": 0.02},
                {"token": "READY", "logit": 6.12, "prob": 0.01},
                {"token": "YES", "logit": 5.80, "prob": 0.01},
                {"token": "CLEAR", "logit": 5.44, "prob": 0.01},
                {"token": "ACTIVE", "logit": 5.10, "prob": 0.01},
                {"token": "ABORT", "logit": -3.10, "prob": 0.00},
                {"token": "NO", "logit": -9.90, "prob": 0.00},
            ],
        },
        {
            "step": 2, "bar": 65, "chosen": "3 · 2 · 1",
            "candidates": [
                {"token": "3 · 2 · 1", "logit": 10.80, "prob": 0.84},
                {"token": "EXECUTING", "logit": 8.45, "prob": 0.08},
                {"token": "RELEASE", "logit": 7.60, "prob": 0.03},
                {"token": "PAYLOAD", "logit": 7.12, "prob": 0.02},
                {"token": "READY", "logit": 6.48, "prob": 0.01},
                {"token": "STEADY", "logit": 6.20, "prob": 0.01},
                {"token": "GO", "logit": 5.95, "prob": 0.01},
                {"token": "WAIT", "logit": -1.80, "prob": 0.00},
                {"token": "MAYBE", "logit": -4.20, "prob": 0.00},
                {"token": "NO", "logit": -9.90, "prob": 0.00},
            ],
        },
        {
            "step": 3, "bar": 66, "chosen": "yes",
            "candidates": [
                {"token": "yes", "logit": 12.60, "prob": 0.97},
                {"token": "yours", "logit": 8.40, "prob": 0.015},
                {"token": "done", "logit": 7.90, "prob": 0.009},
                {"token": "good", "logit": 7.10, "prob": 0.004},
                {"token": "right", "logit": 6.40, "prob": 0.002},
                {"token": "here", "logit": 5.20, "prob": 0.00},
                {"token": "please", "logit": 3.10, "prob": 0.00},
                {"token": "maybe", "logit": -4.80, "prob": 0.00},
                {"token": "sorry", "logit": -8.50, "prob": 0.00},
                {"token": "no", "logit": -12.00, "prob": 0.00},
            ],
        },
    ]

    # Map real softmax room weights (matches Video Bible Tab 6 & g6_stage.py T2_UI_Map!)
    room_softmax = [
        {"room": "4417", "logit": 4.92, "prob": 0.97, "is_target": True},
        {"room": "4411", "logit": 0.35, "prob": 0.01, "is_target": False},
        {"room": "4412", "logit": 0.31, "prob": 0.01, "is_target": False},
        {"room": "4413", "logit": -0.90, "prob": 0.00, "is_target": False},
        {"room": "4416", "logit": 0.28, "prob": 0.01, "is_target": False},
    ]

    # Pre-bake 8x6 Blender T2_LGT_Tiles pattern per layer (matches g6_stage.py 8x6 floor tiles)
    blender_tiles_by_layer: list[list[list[float]]] = []
    for lay in range(n_layers):
        # Average attention across heads -> project causal triangle onto 8x6 floor tiles (0..12 strength)
        mean_a = attentions[lay].mean(axis=0)  # 13x13
        grid = np.zeros((6, 8), dtype=np.float64)
        for r in range(6):
            for c in range(8):
                qi = min(n_tok - 1, int((r / 5.0) * (n_tok - 1)))
                ki = min(n_tok - 1, int((c / 7.0) * (n_tok - 1)))
                if ki <= qi:
                    val = float(mean_a[qi, ki]) * 18.0
                    grid[r, c] = round(min(12.0, val), 3)
        blender_tiles_by_layer.append(grid.tolist())

    return {
        "engine": "deterministic-numpy-causal-transformer-12x12 (pass --hf-gpt2 for HuggingFace GPT-2 weights)",
        "prompt": prompt_text,
        "n_layers": n_layers,
        "n_heads": n_heads,
        "d_model": d_model,
        "tokens": tokens,
        "embeddings_2d": emb_2d,
        "memory_constellations": memory_constellations,
        "positional_encoding_8d": np.round(PE[:, :8], 4).tolist(),
        "head_names": head_archetypes,
        "attentions": np.round(attentions, 4).tolist(),
        "ffn_layers": ffn_layers,
        "residual_stream": residual_norms,
        "jukebox_steps": jukebox_steps,
        "room_softmax": room_softmax,
        "blender_floor_8x6_by_layer": blender_tiles_by_layer,
    }


# ---------------------------------------------------------------------------
# 4. Track 3 REAL Keyclicks Onset Extraction from AI_keyclicks6%L.wav
# ---------------------------------------------------------------------------
def extract_t3_keyclicks() -> dict[str, Any]:
    wav_path = REPO / "3" / "test" / "interchange" / "test" / "audiofiles" / "AI_keyclicks6%L.wav"
    offset_sec = 3.75  # mastered.wav begins at bar 3 (3.75s)
    onsets: list[dict[str, Any]] = []

    if wav_path.exists():
        with wave.open(str(wav_path), "rb") as w:
            sr = w.getframerate()
            sw = w.getsampwidth()
            nframes = w.getnframes()
            raw = w.readframes(nframes)

        # Decode 24-bit signed little-endian PCM in pure NumPy
        assert sw == 3, f"Expected 24-bit PCM, got {sw * 8}-bit"
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        signed = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        signed = np.where(signed >= 0x800000, signed - 0x1000000, signed)
        x = signed.astype(np.float32) / float(0x800000)

        # First-difference high-pass emphasizes crisp mechanical typewriter transients
        hp = np.abs(np.diff(x, prepend=x[0]))
        hop = int(sr * 0.005)  # 5 ms frames
        n_hops = len(hp) // hop
        env = hp[: n_hops * hop].reshape(n_hops, hop).max(axis=1)

        # Adaptive threshold + 95 ms refractory (filters switch bounce while tracking 117.2 ms 16ths @ 128 BPM)
        noise_floor = float(np.percentile(env, 60))
        thresh = max(0.015, noise_floor * 6.0)
        refract = int(0.095 / 0.005)  # 19 hops = 95 ms

        i = 1
        while i < len(env) - 1:
            if env[i] >= thresh and env[i] >= env[i - 1] and env[i] >= env[i + 1]:
                t_raw = (i * hop) / float(sr)
                t_master = t_raw - offset_sec
                if 0.0 <= t_master <= 225.0:
                    onsets.append({
                        "sec": round(t_master, 4),
                        "frame": max(1, round(t_master * FPS) + 1),
                        "vel": round(float(min(1.0, env[i] / max(float(env.max()), 1e-6))), 3),
                    })
                i += refract
            else:
                i += 1

    # Compute 5-second density curve (clicks/sec) for telemetry & Blender verification
    density_5s: list[dict[str, Any]] = []
    for t0 in range(0, 225, 5):
        c = sum(1 for o in onsets if t0 <= o["sec"] < t0 + 5)
        density_5s.append({"sec": t0, "cps": round(c / 5.0, 2)})

    iois = [onsets[k + 1]["sec"] - onsets[k]["sec"] for k in range(len(onsets) - 1)]
    median_ioi = round(float(np.median(iois)), 4) if iois else 0.1172

    return {
        "source": "3/test/interchange/test/audiofiles/AI_keyclicks6%L.wav",
        "offset_sec": offset_sec,
        "count": len(onsets),
        "median_ioi_sec": median_ioi,
        "expected_16th_at_128bpm_sec": round(60.0 / 128.0 / 4.0, 6),
        "density_5s": density_5s,
        "onsets": onsets,
    }


def write_dual(name: str, var_name: str, payload: dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    json_path = DATA_DIR / f"{name}.json"
    js_path = DATA_DIR / f"{name}.js"
    txt = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    js_path.write_text(f"// Generated by UI/tools/build_data.py — do not hand-edit\nwindow.{var_name} = {txt};\n", encoding="utf-8")
    print(f"  wrote {json_path.relative_to(REPO)} ({json_path.stat().st_size:,} B) + {js_path.name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hf-gpt2", action="store_true", help="Load real GPT-2 small weights via Hugging Face transformers")
    args = ap.parse_args()

    print("Building AIAYN UI & Simulation datasets from repository ground truth...")
    timings = build_trilogy_timings()
    t1_manifest = build_t1_manifest(timings)
    t2_sim = build_t2_real()
    t3_clicks = extract_t3_keyclicks()

    # Self-checks (Ponytail: non-trivial data pipeline verifies its own invariants)
    assert len(timings["tracks"]["1"]["bars"]) >= 128, "Track 1 must have >= 128 bars"
    assert len(timings["tracks"]["2"]["markers"]) >= 25, "Track 2 v8 must expose session markers"
    assert t1_manifest["event_count"] == 70 or not (REPO / "video/track1/dataset/index.csv").exists()
    assert len(t2_sim["attentions"]) == 12 and len(t2_sim["attentions"][0]) == 12
    assert [t["id"] for t in t2_sim["tokens"]][:3] == [29, 787, 262], "T2 tokens must be GPT-2's own ids (>, ·make, ·the)"
    # Verify strict causal mask: upper triangle of every attention matrix must be 0
    attn_arr = np.array(t2_sim["attentions"])
    upper_max = float(np.max(np.triu(attn_arr, k=1)))
    assert upper_max < 1e-6, f"Causal mask violated: upper_max={upper_max}"
    # Verify row sums == 1.0
    row_err = float(np.max(np.abs(attn_arr.sum(axis=-1) - 1.0)))
    assert row_err < 1e-2, f"Softmax row sum error: {row_err}"
    assert t3_clicks["count"] > 200, f"Expected hundreds of real keyclicks, got {t3_clicks['count']}"

    write_dual("trilogy_timings", "AIAYN_TIMINGS", timings)
    write_dual("t1_archive_manifest", "AIAYN_T1_MANIFEST", t1_manifest)
    write_dual("t2_transformer_sim", "AIAYN_T2_TRANSFORMER", t2_sim)
    write_dual("t3_keyclicks", "AIAYN_T3_KEYCLICKS", t3_clicks)
    print(f"OK: T1 events={t1_manifest['event_count']}, T2 attn={attn_arr.shape} (causal_err={upper_max:.1e}), T3 real keyclicks={t3_clicks['count']} (median IOI={t3_clicks['median_ioi_sec']}s)")


if __name__ == "__main__":
    main()
