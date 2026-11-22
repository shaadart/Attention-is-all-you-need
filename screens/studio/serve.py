#!/usr/bin/env python3
"""Zero-dependency local HTTP studio server for the AIAYN UI & Simulations Suite.

Serves the repository root with HTTP Byte-Range support so HTML5 `<audio>` scrubbing on
Track 1/2/3 WAV bounces, custom WOFF2 fonts, and optional local Track 1 slide atlas all
work cleanly in Brave/Chrome and OBS Browser Sources.

Usage:
    python3 screens/studio/serve.py              # serves on http://127.0.0.1:4417/screens/studio/
    python3 screens/studio/serve.py --port 8080
"""
from __future__ import annotations

import argparse
import os
import re
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


class RangeHTTPRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPO), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path) or "Range" not in self.headers:
            return super().send_head()
        if not os.path.exists(path):
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        size = os.path.getsize(path)
        m = re.match(r"bytes=(\d+)-(\d*)", self.headers["Range"])
        if not m:
            return super().send_head()

        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else size - 1
        end = min(end, size - 1)
        if start > end or start >= size:
            self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
            return None

        f = open(path, "rb")
        f.seek(start)
        self.send_response(HTTPStatus.PARTIAL_CONTENT)
        self.send_header("Content-type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self._range_remaining = end - start + 1
        return f

    def copyfile(self, source, outputfile) -> None:
        rem = getattr(self, "_range_remaining", None)
        try:
            if rem is None:
                super().copyfile(source, outputfile)
                return
            self._range_remaining = None
            buf = 64 * 1024
            while rem > 0:
                chunk = source.read(min(buf, rem))
                if not chunk:
                    break
                outputfile.write(chunk)
                rem -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=4417)
    args = ap.parse_args()

    srv = ThreadingHTTPServer((args.host, args.port), RangeHTTPRequestHandler)
    base = f"http://{args.host}:{args.port}"
    print(f"\n  UNIT 4417 // AIAYN UI & SIMULATION STUDIO")
    print(f"  Hub:            {base}/screens/studio/")
    print(f"  Boot (Act I):   {base}/screens/studio/shared/boot_sequence.html?act=1&capture=1")
    print(f"  Telemetry Rig:  {base}/screens/studio/shared/unit4417_telemetry.html")
    print(f"  Track I Vision: {base}/screens/studio/track1/classifier_vision.html")
    print(f"  Track I 34%/CR: {base}/screens/studio/track1/gold_star_pedagogy.html")
    print(f"  Track II Club:  {base}/screens/studio/track2/transformer_club_sim.html")
    print(f"  Track II Ops:   {base}/screens/studio/track2/ops_terminal_wallscreen.html")
    print(f"  Track II Map:   {base}/screens/studio/track2/architect_map_4417.html")
    print(f"  Track III App:  {base}/screens/studio/track3/dovecote.html")
    print(f"  Track III CCTV: {base}/screens/studio/track3/cctv_monitor_wall.html\n")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
