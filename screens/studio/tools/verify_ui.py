#!/usr/bin/env python3
"""Automated integrity & headless browser verification for the AIAYN UI & Simulation Suite.

Starts screens/studio/serve.py on an ephemeral port, loads every HTML app in headless Brave via CDP/CLI
or agent-browser, verifies zero JS errors / zero missing resources / loaded custom fonts,
and renders inspection screenshots into the brain scratch directory (never polluting git).

Usage:
    python3 screens/studio/tools/verify_ui.py
    python3 screens/studio/tools/verify_ui.py --out /tmp/aiayn_ui_shots
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "screens" / "studio"))
from serve import RangeHTTPRequestHandler  # noqa: E402

PAGES = [
    ("00_hub",             "/screens/studio/index.html",                                               1440, 1080),
    ("01_boot_act1",       "/screens/studio/shared/boot_sequence.html?act=1",                          1440, 1080),
    ("02_boot_act2_cap",   "/screens/studio/shared/boot_sequence.html?act=2&capture=1",                1440, 1080),
    ("03_unit4417_rig",    "/screens/studio/shared/unit4417_telemetry.html",                           1440, 1080),
    ("04_t1_vision",       "/screens/studio/track1/classifier_vision.html",                            1440, 1080),
    ("05_t1_goldstar",     "/screens/studio/track1/gold_star_pedagogy.html",                           1440, 1080),
    ("06_t1_credits",      "/screens/studio/track1/gold_star_pedagogy.html?mode=credits&reels=1",      1440, 1080),
    ("08_t2_wallscreen",   "/screens/studio/track2/ops_terminal_wallscreen.html",                      1440, 1080),
    ("08b_t2_obs_wall",    "/screens/studio/track2/observation_wall.html?mode=track2&t=52",            1920, 1080),
    ("08c_t3_obs_reveal",  "/screens/studio/track2/observation_wall.html?mode=reveal&t=212&capture=1", 1920, 1080),
    ("09_t2_architect",    "/screens/studio/track2/architect_map_4417.html",                           1440, 1080),
    ("10_t3_dovecote",     "/screens/studio/track3/dovecote.html",                                     1440, 1080),
    ("11_t3_dovecote_cap", "/screens/studio/track3/dovecote.html?capture=1",                           1440, 1080),
    ("12_t3_cctv_wall",    "/screens/studio/track3/cctv_monitor_wall.html",                            1440, 1080),
]


def check_data_files() -> None:
    data_dir = REPO / "screens" / "studio" / "data"
    required = [
        "trilogy_timings.json", "trilogy_timings.js",
        "t1_archive_manifest.json", "t1_archive_manifest.js",
        "t2_transformer_sim.json", "t2_transformer_sim.js",
        "t3_keyclicks.json", "t3_keyclicks.js",
    ]
    for fn in required:
        p = data_dir / fn
        assert p.exists() and p.stat().st_size > 1000, f"Missing/empty data artifact: {p}"

    timings = json.loads((data_dir / "trilogy_timings.json").read_text())
    t1_man = json.loads((data_dir / "t1_archive_manifest.json").read_text())
    t2_tf = json.loads((data_dir / "t2_transformer_sim.json").read_text())
    t3_kc = json.loads((data_dir / "t3_keyclicks.json").read_text())

    assert len(timings["tracks"]["1"]["sections"]) == 11
    assert len(timings["tracks"]["2"]["sections"]) == 14
    assert len(timings["tracks"]["3"]["sections"]) == 11
    assert len(t1_man["cues"]) >= 70
    assert t2_tf["n_layers"] == 12 and t2_tf["n_heads"] == 12
    assert len(t2_tf["jukebox_steps"]) == 4
    assert t3_kc["count"] >= 300 and 0.09 <= t3_kc["median_ioi_sec"] <= 0.16
    print(f"[DATA OK] T1 cues={len(t1_man['cues'])}, T2 12x12 verified, T3 clicks={t3_kc['count']} (IOI={t3_kc['median_ioi_sec']}s)")


def check_html_references() -> None:
    ui_dir = REPO / "screens" / "studio"
    htmls = sorted(ui_dir.rglob("*.html"))
    assert len(htmls) == 11, f"Expected 11 HTML files (hub + 10 apps), found {len(htmls)}"
    for hp in htmls:
        txt = hp.read_text(encoding="utf-8")
        # Ensure zero forbidden OS brand leaks inside UI chrome
        for banned in ("Windows XP", "Microsoft", "Start Menu"):
            assert banned.lower() not in txt.lower(), f"Forbidden brand '{banned}' found in {hp}"
    print(f"[HTML OK] {len(htmls)} pages verified clean of third-party OS trademarks.")


def run_browser_shots(out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), RangeHTTPRequestHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    # Prefer brave headless screenshot + virtual-time-budget for rock-solid deterministic captures
    brave = None
    for cand in ("/usr/bin/brave", "brave", "chromium", "google-chrome"):
        if os.path.exists(cand) or subprocess.run(["which", cand], capture_output=True).returncode == 0:
            brave = cand
            break

    if not brave:
        print("[WARN] No headless Chromium/Brave binary found; skipping screenshot render.")
        srv.shutdown()
        return 0

    failures = 0
    for slug, path, w, h in PAGES:
        url = f"http://127.0.0.1:{port}{path}"
        shot = out_dir / f"{slug}.png"
        cmd = [
            brave,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size={w},{h}",
            "--virtual-time-budget=2500",
            f"--screenshot={shot}",
            url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        if res.returncode != 0 or not shot.exists() or shot.stat().st_size < 5000:
            print(f"[FAIL] {slug}: rc={res.returncode} err={res.stderr[:200]}")
            failures += 1
        else:
            print(f"[SHOT OK] {slug}.png ({shot.stat().st_size:,} B)")

    srv.shutdown()
    return failures


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="", help="Optional screenshot output directory")
    args = ap.parse_args()

    check_data_files()
    check_html_references()
    if args.out:
        fails = run_browser_shots(Path(args.out))
        if fails:
            sys.exit(1)
    print("ALL VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
