# Attention Is All You Need

A small robot sits down for its first day of school. The projector shows it an alphabet, then a flower, then the record of what people have done to each other. It files every slide under *picture*, because that is the closest word it has.

*Attention Is All You Need* is a three-act concept album by SHAAD!, and it lays the blame on the hand that wrote the command. The machine learns what it is shown. It does what it is told. The songs follow it from that classroom, through the night somebody asks it for something and it says yes, to the years after, when it keeps a chair warm for a person who has not come back.

The album was made from the end. Track 3 came first, and its toy-piano hook and its 128 BPM reach back into the other two. The music is built in Ardour, the films in Blender, and the screens run in a browser on numbers computed from GPT-2.

Tracks 1 and 2 are still moving, and the tables below say which file is current. The songs are in `1/`, `2/` and `3/`. The words and the film plans are in `docs/`, the scenes in `Models/`, the shots in `video/`, the screens in `screens/`, the typefaces in `Fonts/`, and the build notes in `_analysis/`.

## Audio: which session to open

| # | Track | Act | Ardour session folder | Current snapshot | Latest bounce | Guide |
|---|---|---|---|---|---|---|
| 1 | *Training Data* | I: Cause | [`1/Training_Data_v4/`](1/Training_Data_v4/) | `Training_Data_v4_phase8.ardour` (phases 1–7 alongside it) | `export/Training_Data_v4_phase8_preview.wav` *(preview, every plugin rendered)* · `export/nearcome_session.wav` *(GUI mixdown, phase 5)* · `export/T1_phase6_preview_your_mix_plus_inner.wav` *(used by the film)* | [`1/README.md`](1/README.md) |
| 2 | *Attention Is All You Need* | II: Process | [`2/Track2_Ardour/`](2/Track2_Ardour/) | `AIAYN_Track2_v18.ardour` *(2026-12-25)* · `AIAYN_Track2_v17.ardour` *(the full version before it)* | `export/AIAYN_Track2_v18.wav` and `.mp3` *(full song, not yet heard by the artist)* | [`2/README.md`](2/README.md) |
| 3 | *Yours Truly, AI* | III: Reflection | [`3/test/`](3/test/) | `master-3.ardour` *(newest, 2026-11-28)* · `master-2.ardour` *(forensics baseline)* · `test.ardour` *(first session, kept for its Dexed toy-piano patch)* | `export/mastered.wav` *(instrumental test bounce, vocals muted)* | [`3/README.md`](3/README.md) |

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
├── 1/                      Track 1: Training Data (Ardour session)
├── 2/                      Track 2: Attention Is All You Need (Ardour session, blueprint/, section bounces)
├── 3/                      Track 3: Yours Truly, AI (Ardour session)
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
│   ├── robot_last_dance/   UNIT 4417 & Her last dance scripts, sheet & MP4
│   ├── track2_drummer/     UNIT 4417 drums Track 2 (Robot Jones look)
│   ├── track2_guitar/      UNIT 4417 plays the Track 2 guitar (Robot Jones look)
│   └── rj_toon/            Shared Robot Jones kit
├── screens/                Interactive browser suites
│   ├── studio/             Screen Studio (serve.py on :4417), 10 OBS screens, data/
│   └── simulations/        The Nerd Cut + 00_the_night previz
├── Fonts/                  Custom AIAYN type foundry (TTF/WOFF2 + specimen)
└── _analysis/              Forensics, build logs, raw session dumps, Python builders
```

Every folder above has its own `README.md`.

## Before you change anything

- **The session is the source of truth.** Where [`docs/album/Album_Bible.md`](docs/album/Album_Bible.md) disagrees with an Ardour session (tempo, chords, keys, lyrics), the session wins.
- **Track 2's voice takes were a test.** `Audio 1-1.wav`, `Take424`, `Take425`, and `Take426_*` in `2/Track2_Ardour/interchange/Track2_Ardour/audiofiles/` must not be used in the song (the artist, 2026-12-24). Do not prune them either: v8 to v15 use sounds made from them.
- **Keep folder paths stable.** Scripts and `.blend` files resolve relative paths across `1/`, `2/`, `3/`, `Models/`, `video/`, and `screens/`.
- **Git LFS.** Only `*.wav` and `*.sf2` are tracked with Git LFS (`.gitattributes`). `.blend`, `.png` and `.mp4` files are committed as plain git objects.
- **Not in git.** `*.blend1`, `Models/_archive_v1/`, `Models/previews/_cells/`, `video/track1/dataset/`, `video/**/frames_*/`, and `screens/simulations/render/` are gitignored.
- **Deleted drafts.** Early sketches (`Track_1*`, `Training_Data_v1–v3`, `v4_BACKUP_*`), older Track 2 SoundCraft sessions (`attention-track-2*`), `v1_long_discarded`, unused Track 3 takes/snapshots, `Models/_archive_v2_ply_robot/`, and DAW cache/backup junk were removed and remain recoverable from git history.
