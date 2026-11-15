# Attention Is All You Need

A three-act concept album built in Ardour. One numbered folder per song, plus shared docs and session-building notes.

## Quick start: which file to open

| # | Track | Act | Ardour session folder | Current snapshot | Latest bounce | Guide |
|---|---|---|---|---|---|---|
| 1 | *Training Data* | I — Cause | [`1/Training_Data_v4/`](1/Training_Data_v4/) | `Training_Data_v4_phase5.ardour` (phases 1–4 alongside it) | none yet | [`1/README.md`](1/README.md) |
| 2 | *Attention Is All You Need* | II — Process | [`2/Track2_Ardour/`](2/Track2_Ardour/) | `AIAYN_Track2_v8.ardour` *(script-built, un-auditioned)* · `AIAYN_Track2_v7.ardour` *(last opened & saved)* | `export/session.wav` *(from v7)* | [`2/README.md`](2/README.md) |
| 3 | *Yours Truly, AI* | III — Reflection | [`3/test/`](3/test/) | `master-2.ardour` (`test.ardour` kept as original) | `export/mastered.wav` *(test instrumental export)* | [`3/README.md`](3/README.md) |

## Repository layout

```
.
├── README.md               This overview
├── docs/                   Album concept, lyrics, and video treatment
│   ├── README.md
│   ├── Album_Bible.md
│   ├── Videography.md
│   └── Indepth Docs/       Interactive HTML Video Bible & source reference
├── Fonts/                  Custom AIAYN type foundry (6 TTF/WOFF2 fonts + specimen)
│   ├── README.md
│   ├── build_fonts.py
│   ├── specimen.html
│   └── dist/
├── Models/                 Parametric Blender 3D trilogy assets, build scripts & previews
│   ├── Attention_Trilogy_Master.blend
│   ├── _spec.json
│   ├── validation.json
│   ├── build/
│   └── previews/
├── 1/                      Track 1 — Training Data (Ardour session)
│   ├── README.md
│   └── Training_Data_v4/
├── 2/                      Track 2 — Attention Is All You Need
│   ├── README.md
│   ├── Track2_Ardour/      Current Ardour session (v7, v8)
│   └── Track2_Blueprint/   Arrangement blueprint, MIDI parts, rough GM mockup
├── 3/                      Track 3 — Yours Truly, AI (Ardour session)
│   ├── README.md
│   └── test/
└── _analysis/              Forensics, build logs, raw session dumps, Python builders
    ├── README.md
    ├── track1/
    ├── track2/
    └── track3/
```

Track, doc, font, and analysis folders above have their own `README.md` with details on snapshots, caveats, and scripts.

## Important notes

- **The session is the source of truth.** Where [`docs/Album_Bible.md`](docs/Album_Bible.md) disagrees with an Ardour session (tempo, chords, keys, lyrics), the session wins.
- **Keep Track 2's unimported vocal takes.** `Audio 1-1.wav`, `Take424`, `Take425`, and `Take426_*` in `2/Track2_Ardour/interchange/Track2_Ardour/audiofiles/` are real vocal takes not yet linked in the session XML. Do not prune them.
- **Git LFS.** Large binary assets (`*.wav`, `*.sf2`) are tracked with Git LFS (`.gitattributes`).
- **Deleted drafts.** Early sketches (`Track_1*`, `Training_Data_v1–v3`, `v4_BACKUP_*`), the older Track 2 SoundCraft sessions (`attention-track-2*`), `v1_long_discarded`, unused Track 3 takes/snapshots, and DAW cache/backup junk were removed on 2026-11-12. They remain recoverable from git history; older references to them in `_analysis/` are historical.
