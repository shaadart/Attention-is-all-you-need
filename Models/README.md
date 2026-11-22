# Models — Blender scenes, build scripts & textures

All scenes are built by scripts in this folder. Rebuild a scene from its script instead of hand-patching the `.blend`.

## Scenes

| `.blend` | Built by | Previews |
|---|---|---|
| `Attention_Trilogy_Master.blend` — robot (UNIT 4417), hand, T0–T3 props and stage | [`build/run_all.sh`](build/run_all.sh) (runs `g0_robot.py` → `g6_stage.py`) | `previews/contact_T0.png`–`contact_T3.png`, `previews/robot_unit4417_turnaround.png` |
| `Shajareh_Tayyebeh_Strike.blend` — Track 2 school, neighbourhood, rocket, launch & epic shots | [`build_shajareh/assemble_scene.py`](build_shajareh/assemble_scene.py) (+ `build_*.py`, `materials.py`, `gen_textures.py`) | Final stills: [`../2/Shajareh_Camera_Shots/`](../2/Shajareh_Camera_Shots/README.md) · MP4s: [`../2/Shajareh_Video_Shots/`](../2/Shajareh_Video_Shots/README.md) · earlier test stills: `previews/shajareh_tayyebeh/` |
| `Track2_Track3_Observation_Reveal.blend` — T2 observation room & T3 simulation reveal | [`build/build_observation_reveal.py`](build/build_observation_reveal.py) | `previews/observation_reveal/`, `previews/contact_T2_ObservationRoom.png`, `previews/contact_T3_SimulationReveal.png` |

The Track 1 film scene is built on top of the trilogy master: see [`../_video/README.md`](../_video/README.md). Its stills are in `previews/track1_film/` and `previews/contact_T1_film.png`.

## Folders

- [`build/`](build/) — Trilogy master builders (`g0`–`g6`), shared `lib.py` & `mats.py`, renderers (`render_shots.py`, `render_bay.py`, `render_sprites.py`), texture generators (`gen_t1_textures.py`, `gen_easter_textures.py`), `validate.py`, `sheets.sh`.
- [`build_shajareh/`](build_shajareh/) — Shajareh Tayyebeh builders. `render_video_shots.py`, `render_epic_videos.py` and `assemble_scene.py` write straight into `../2/Shajareh_*`.
- `textures/` — Textures for the trilogy master, Track 1 film and observation reveal (`t1_*`, `ee_*`, `obs_wall_*`).
- `shajareh_textures/` — Textures for the Shajareh scene (`shj_*`).
- `previews/` — Contact sheets and per-scene stills (`_cells/` is a gitignored temp folder).
- [`robot_concepts/`](robot_concepts/) — Robot concept images and curation pages (`robot_curation_21.html`, `hero_fusion_05x06.html`).
- `_spec.json` — Palettes and design laws (also read by `UI/`). `validation.json` — Output of `build/validate.py`.
- `_archive_v1/` — Local v1 archive. **Gitignored, so it exists only on this disk.** (The v2 PLY robot archive was removed from the working tree and remains in git history.)

> `.blend` files store texture paths relative to themselves. Don't move a `.blend` or a texture folder without relinking (*File → External Data*).
