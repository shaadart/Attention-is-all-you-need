# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

One user: SHAAD!, the artist and director of the concept album *Attention Is All You Need*. They open `UI/` on their own machine (served by `UI/serve.py` on port 4417, or via `file://`) to launch, preview and capture screens that become footage inside the three music videos. Viewers of the videos meet these screens only as frames in the film; nobody browses the hub except the artist.

## Product Purpose

`UI/` is the album's screen studio: a hub that launches ten self-contained HTML/Canvas screens, each synced to the real Ardour session timing, and each capturable chrome-free in OBS (`?capture=1`, key `C`). Success: every frame captured from it is worthy of the album, readable to a casual viewer as image and emotion, and exact enough that a nerd pausing the video finds real transformer math, real session timings and real data underneath.

## Positioning

The screens are not mock-ups of AI. They run the actual mechanisms the songs are about (a 12-layer × 12-head causal attention simulation, a 16px classifier over the Track 1 archive, 495 real keyclick onsets from Track 3) timed to the album's own sessions. The surface is for everyone; the substance is secretly for nerds.

## Operating Context

- Three acts: I *Training Data* (Cause), II *Attention Is All You Need* (Process), III *Yours Truly, AI* (Reflection). Each act has its own session, tempo map and palette in `Models/_spec.json`.
- Capture workflow: OBS Browser Source at fixed sizes (1440×1080 4:3, 1920×1080 16:9, 2.39:1 for Track 2), 60 fps, plus a 9:16 Reels safe-zone guide (`R`).
- Data comes from `UI/tools/build_data.py` (Ardour XML, WAV onsets, NumPy transformer); `UI/tools/verify_ui.py` audits it.
- Ardour sessions are the source of truth where docs disagree.

## Capabilities and Constraints

- Zero-dependency static HTML/CSS/JS; must keep working over `file://` with the WebAudio fallback.
- Audio sync, capture mode, keyboard shortcuts and Blender JSON exports are working behavior and must be preserved.
- Screens split into two kinds: **in-story props** (Dovecote letter app, CCTV monitor wall, boot sequence, ops terminal/wall screen) that exist inside the film's world, and **studio surfaces** (hub, simulation and analysis screens, shared chrome).
- No third-party OS logos or borrowed trademarks on any screen.

## Brand Commitments

- The internal AIAYN typefaces in `Fonts/dist/` are retired from `UI/` (artist, 2026-11-21): typography must carry grace and importance instead.
- In-story props keep a period-OS costume (90s/2000s desktop software), rebuilt with better craft; only the hub and out-of-story chrome take the new system (artist, 2026-11-21).
- The artist's Pinterest board "ATTENTION IS ALL YOU NEED" (in.pinterest.com/shaadpng/attention-is-all-you-need, 7 sections: cover, subject, prompting, cracked, boombap, yours truly, char) is the binding reference for taste.
- Lyrics follow `docs/Lyrics.md`: feeling, not explanation; never nerdy on the surface.

## Evidence on Hand

- Session timings, archive manifest, transformer tensors, keyclick onsets: `UI/data/`.
- Track 1 archive dataset (70 events, 571 images): `_video/track1/dataset/` (gitignored; artist direction on gore and faces applies).
- Video plan: `docs/Indepth Docs/Attention Is All You Need Video Bible.html`.
- Blender trilogy assets and previews: `Models/`.

## Product Principles

1. Every frame is footage: design for the captured rectangle first, the browser window second.
2. Real mechanism over decoration: anything that looks like math or data is computed from the album's own material.
3. Readable at a glance, rewarding on pause.
4. The session is the source of truth.
5. Preserve working sync and capture behavior through every redesign.
