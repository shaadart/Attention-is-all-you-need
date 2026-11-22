# Attention Is All You Need

A three-act concept album built in Ardour, with its films, 3D scenes, interactive screens and docs. One numbered folder per song, plus shared folders for visuals and notes.

## Audio: which session to open

| # | Track | Act | Ardour session folder | Current snapshot | Latest bounce | Guide |
|---|---|---|---|---|---|---|
| 1 | *Training Data* | I — Cause | [`1/Training_Data_v4/`](1/Training_Data_v4/) | `Training_Data_v4_phase6.ardour` (phases 1–5 alongside it) | `export/nearcome_session.wav` *(GUI mixdown)* · `export/T1_phase6_preview_your_mix_plus_inner.wav` *(preview, used by `UI/` and `_video/track1/`)* | [`1/README.md`](1/README.md) |
| 2 | *Attention Is All You Need* | II — Process | [`2/Track2_Ardour/`](2/Track2_Ardour/) | `AIAYN_Track2_v8.ardour` *(script-built, un-auditioned)* · `AIAYN_Track2_v7.ardour` *(last opened & saved)* | `export/session.wav` *(from v7)* | [`2/README.md`](2/README.md) |
| 3 | *Yours Truly, AI* | III — Reflection | [`3/test/`](3/test/) | `master-2.ardour` (`test.ardour` kept as original) | `export/mastered.wav` *(test instrumental export)* | [`3/README.md`](3/README.md) |

## Screens & previz: which page to open

| What | Open | Guide |
|---|---|---|
| Screen Studio: 10 OBS-capturable screens for all three tracks | `python3 UI/serve.py`, then http://127.0.0.1:4417/UI/ (or [`UI/index.html`](UI/index.html) from `file://`, without audio) | [`UI/README.md`](UI/README.md) |
| The Nerd Cut: 10 GPT-2 rooms for Track 2, plus `00_the_night.html` whole-song previz | [`2/Simulations/index.html`](2/Simulations/index.html) | [`2/Simulations/README.md`](2/Simulations/README.md) |
| Interactive Video Bible | [`docs/Indepth Docs/Attention Is All You Need Video Bible.html`](docs/Indepth%20Docs/Attention%20Is%20All%20You%20Need%20Video%20Bible.html) | [`docs/README.md`](docs/README.md) |
| Font specimen | [`Fonts/specimen.html`](Fonts/specimen.html) | [`Fonts/README.md`](Fonts/README.md) |

## 3D & video: which file to open

| What | `.blend` | Renders | Guide |
|---|---|---|---|
| Trilogy master (robot, T0–T3 sets, stage) | `Models/Attention_Trilogy_Master.blend` | `Models/previews/contact_T*.png` | [`Models/README.md`](Models/README.md) |
| Shajareh Tayyebeh strike (Track 2) | `Models/Shajareh_Tayyebeh_Strike.blend` | [`2/Shajareh_Camera_Shots/`](2/Shajareh_Camera_Shots/README.md) (stills) · [`2/Shajareh_Video_Shots/`](2/Shajareh_Video_Shots/README.md) (MP4s) · `Models/previews/shajareh_tayyebeh/` (earlier test stills) | [`Models/README.md`](Models/README.md) |
| Observation room (T2) & simulation reveal (T3) | `Models/Track2_Track3_Observation_Reveal.blend` | `Models/previews/observation_reveal/` | [`Models/README.md`](Models/README.md) |
| Track 1 film scene | `_video/track1/Track1_Training_Data.blend` | `Models/previews/track1_film/` | [`_video/README.md`](_video/README.md) |
| Track 2 simulation scenes | `2/Simulations/Track2_Cartographic_Simulations.blend` · `Track2_RobotJones_Simulations.blend` | `2/Simulations/render/` | [`2/Simulations/README.md`](2/Simulations/README.md) |
| UNIT 4417 Grease Pencil tests | `_video/robot_crayon_test/UNIT4417_crayon_test.blend` · `_video/robot_last_dance/UNIT4417_last_dance.blend` | the `.mp4` next to each `.blend` | [`_video/README.md`](_video/README.md) |

## Repository layout

```
.
├── README.md               This overview
├── PRODUCT.md, DESIGN.md   Product & design rules for UI/ (read by .impeccable/; keep at root)
├── 1/                      Track 1 — Training Data (Ardour session)
├── 2/                      Track 2 — Attention Is All You Need
│   ├── Track2_Ardour/      Current Ardour session (v7, v8)
│   ├── Track2_Blueprint/   Arrangement blueprint, MIDI parts, rough GM mockup
│   ├── Track2_Videography.md  Film plan re-timed to v8
│   ├── Simulations/        The Nerd Cut + 00_the_night previz (+ 2 .blend, render/)
│   ├── Shajareh_Camera_Shots/  16 stills rendered from Models/Shajareh_Tayyebeh_Strike.blend
│   └── Shajareh_Video_Shots/   11 MP4s rendered from the same .blend
├── 3/                      Track 3 — Yours Truly, AI (Ardour session)
├── UI/                     Screen Studio (serve.py on :4417), screens per track, data/
├── Models/                 Blender scenes, build scripts, textures & previews
├── _video/                 Track 1 film scene + UNIT 4417 Grease Pencil tests
├── docs/                   Album bible, lyrics, film direction, Klein Plates, Video Bible
├── Fonts/                  Custom AIAYN type foundry (TTF/WOFF2 + specimen)
└── _analysis/              Forensics, build logs, raw session dumps, Python builders
```

Every folder above has its own `README.md`.

## Important notes

- **The session is the source of truth.** Where [`docs/Album_Bible.md`](docs/Album_Bible.md) disagrees with an Ardour session (tempo, chords, keys, lyrics), the session wins.
- **Keep Track 2's unimported vocal takes.** `Audio 1-1.wav`, `Take424`, `Take425`, and `Take426_*` in `2/Track2_Ardour/interchange/Track2_Ardour/audiofiles/` are real vocal takes not yet linked in the session XML. Do not prune them.
- **Don't move render or bounce folders.** Scripts write to and read from fixed paths: `Models/build_shajareh/` writes into `2/Shajareh_*`, `2/Simulations/_build/` reads `2/Shajareh_Camera_Shots/`, and `UI/` and `_video/track1/` read the `export/` WAVs and `_video/track1/dataset/`.
- **Git LFS.** Only `*.wav` and `*.sf2` are tracked with Git LFS (`.gitattributes`). `.blend`, `.png` and `.mp4` files are committed as plain git objects.
- **Not in git.** `*.blend1`, `Models/_archive_v1/`, `Models/previews/_cells/` and `_video/track1/dataset/` are gitignored.
- **Deleted drafts.** Early sketches (`Track_1*`, `Training_Data_v1–v3`, `v4_BACKUP_*`), the older Track 2 SoundCraft sessions (`attention-track-2*`), `v1_long_discarded`, unused Track 3 takes/snapshots, and DAW cache/backup junk were removed on 2026-11-12. They remain recoverable from git history; older references to them in `_analysis/` are historical.
