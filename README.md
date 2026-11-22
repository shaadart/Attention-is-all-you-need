# Attention Is All You Need

A three-act concept album built in Ardour, organized by pillar: audio sessions (`1/`, `2/`, `3/`), docs (`docs/`), 3D scenes (`Models/`), video pipelines & renders (`video/`), interactive screens (`screens/`), custom fonts (`Fonts/`), and session forensics (`_analysis/`).

## Audio: which session to open

| # | Track | Act | Ardour session folder | Current snapshot | Latest bounce | Guide |
|---|---|---|---|---|---|---|
| 1 | *Training Data* | I — Cause | [`1/Training_Data_v4/`](1/Training_Data_v4/) | `Training_Data_v4_phase6.ardour` (phases 1–5 alongside it) | `export/nearcome_session.wav` *(GUI mixdown)* · `export/T1_phase6_preview_your_mix_plus_inner.wav` *(preview)* | [`1/README.md`](1/README.md) |
| 2 | *Attention Is All You Need* | II — Process | [`2/Track2_Ardour/`](2/Track2_Ardour/) | `AIAYN_Track2_v8.ardour` *(script-built, un-auditioned)* · `AIAYN_Track2_v7.ardour` *(last opened & saved)* | `export/session.wav` *(from v7)* | [`2/README.md`](2/README.md) |
| 3 | *Yours Truly, AI* | III — Reflection | [`3/test/`](3/test/) | `master-2.ardour` (`test.ardour` kept as original) | `export/mastered.wav` *(test instrumental export)* | [`3/README.md`](3/README.md) |

## Screens & previz: which page to open

| What | Open | Guide |
|---|---|---|
| Screen Studio: 10 OBS-capturable screens for all three tracks | `python3 screens/studio/serve.py`, then http://127.0.0.1:4417/screens/studio/ (or [`screens/studio/index.html`](screens/studio/index.html) via `file://`, without audio) | [`screens/studio/README.md`](screens/studio/README.md) |
| The Nerd Cut: 10 GPT-2 rooms for Track 2, plus `00_the_night.html` whole-song previz | [`screens/simulations/index.html`](screens/simulations/index.html) | [`screens/simulations/README.md`](screens/simulations/README.md) |
| Interactive Video Bible | [`docs/album/Attention Is All You Need Video Bible.html`](docs/album/Attention%20Is%20All%20You%20Need%20Video%20Bible.html) | [`docs/README.md`](docs/README.md) |
| Font specimen | [`Fonts/specimen.html`](Fonts/specimen.html) | [`Fonts/README.md`](Fonts/README.md) |

## 3D & video: which file to open

| What | `.blend` | Renders | Guide |
|---|---|---|---|
| Trilogy master (robot, T0–T3 sets, stage) | `Models/Attention_Trilogy_Master.blend` | `Models/previews/contact_T*.png` | [`Models/README.md`](Models/README.md) |
| Track 1 film scene | `Models/Track1_Training_Data.blend` | `Models/previews/track1_film/` | [`video/README.md`](video/README.md) |
| Shajareh Tayyebeh strike (Track 2) | `Models/Shajareh_Tayyebeh_Strike.blend` | [`video/shajareh/camera_shots/`](video/shajareh/camera_shots/README.md) (stills) · [`video/shajareh/video_shots/`](video/shajareh/video_shots/README.md) (MP4s) · `Models/previews/shajareh_tayyebeh/` | [`Models/README.md`](Models/README.md) |
| Observation room (T2) & simulation reveal (T3) | `Models/Track2_Track3_Observation_Reveal.blend` | `Models/previews/observation_reveal/` | [`Models/README.md`](Models/README.md) |
| Track 2 simulation scenes | `Models/Track2_Cartographic_Simulations.blend` · `Models/Track2_RobotJones_Simulations.blend` | `screens/simulations/render/` *(gitignored)* | [`screens/simulations/README.md`](screens/simulations/README.md) |
| UNIT 4417 Grease Pencil tests | `Models/UNIT4417_crayon_test.blend` · `Models/UNIT4417_last_dance.blend` | `video/robot_crayon_test/UNIT4417_crayon_test.mp4` · `video/robot_last_dance/UNIT4417_last_dance.mp4` | [`video/README.md`](video/README.md) |

## Repository layout

```
.
├── README.md               This overview
├── 1/                      Track 1 — Training Data (Ardour session)
├── 2/                      Track 2 — Attention Is All You Need (Ardour session + blueprint)
├── 3/                      Track 3 — Yours Truly, AI (Ardour session)
├── docs/                   Album bible, lyrics, film direction, Klein Plates, UI specs
│   ├── album/              Album_Bible.md, Lyrics.md, Video Bible HTML
│   ├── direction/          Videography, Track2_Videography, Track2_Direction, T2/T3 reveal, Clue Ledger
│   ├── klein_plates/       Klein Plates brief, image prompts, overnight report
│   └── ui/                 PRODUCT.md, DESIGN.md
├── Models/                 All .blend scenes, build scripts, textures & previews
├── video/                  Video builders, datasets & rendered shots
│   ├── track1/             Track 1 builder & gitignored archival dataset/
│   ├── shajareh/           camera_shots/ (16 stills) & video_shots/ (11 MP4s)
│   ├── robot_crayon_test/  UNIT 4417 crayon test scripts & MP4
│   └── robot_last_dance/   UNIT 4417 & Her last dance scripts, sheet & MP4
├── screens/                Interactive browser suites
│   ├── studio/             Screen Studio (serve.py on :4417), 10 OBS screens, data/
│   └── simulations/        The Nerd Cut + 00_the_night previz
├── Fonts/                  Custom AIAYN type foundry (TTF/WOFF2 + specimen)
└── _analysis/              Forensics, build logs, raw session dumps, Python builders
```

Every folder above has its own `README.md`.

## Important notes

- **The session is the source of truth.** Where [`docs/album/Album_Bible.md`](docs/album/Album_Bible.md) disagrees with an Ardour session (tempo, chords, keys, lyrics), the session wins.
- **Keep Track 2's unimported vocal takes.** `Audio 1-1.wav`, `Take424`, `Take425`, and `Take426_*` in `2/Track2_Ardour/interchange/Track2_Ardour/audiofiles/` are real vocal takes not yet linked in the session XML. Do not prune them.
- **Keep folder paths stable.** Scripts and `.blend` files resolve relative paths across `1/`, `2/`, `3/`, `Models/`, `video/`, and `screens/`.
- **Git LFS.** Only `*.wav` and `*.sf2` are tracked with Git LFS (`.gitattributes`). `.blend`, `.png` and `.mp4` files are committed as plain git objects.
- **Not in git.** `*.blend1`, `Models/_archive_v1/`, `Models/previews/_cells/`, `video/track1/dataset/`, `video/**/frames_*/`, and `screens/simulations/render/` are gitignored.
- **Deleted drafts.** Early sketches (`Track_1*`, `Training_Data_v1–v3`, `v4_BACKUP_*`), older Track 2 SoundCraft sessions (`attention-track-2*`), `v1_long_discarded`, unused Track 3 takes/snapshots, `Models/_archive_v2_ply_robot/`, and DAW cache/backup junk were removed and remain recoverable from git history.
