# Models: Blender scenes, build scripts and textures

UNIT 4417 is the robot from the first song. It has a school desk, a badge that says MONITOR, three bead fingers and a thumb on one hand, and a mitt for the other. It lives in these files, with the classroom, the club, the observation room and the letter desk around it.

Every `.blend` in the project is here, built by a script in `Models/`, `video/` or `screens/simulations/_build/`. Change the script and rebuild the scene: an edit made by hand in the `.blend` is lost on the next build.

## Scenes

| `.blend` | Built by | Previews / renders |
|---|---|---|
| `Attention_Trilogy_Master.blend`: robot (UNIT 4417), hand, T0–T3 props and stage | [`build/run_all.sh`](build/run_all.sh) (`g0_robot.py` → `g6_stage.py`) | `previews/contact_T0.png`–`contact_T3.png`, `previews/robot_unit4417_turnaround.png` |
| `Track1_Training_Data.blend`: Track 1 classroom film scene + slide atlas | [`../video/track1/build_track1_blend.py`](../video/track1/build_track1_blend.py) | `previews/track1_film/`, `previews/contact_T1_film.png` |
| `Shajareh_Tayyebeh_Strike.blend`: Track 2 school, neighbourhood, rocket, launch & epic shots | [`build_shajareh/assemble_scene.py`](build_shajareh/assemble_scene.py) | [`../video/shajareh/camera_shots/`](../video/shajareh/camera_shots/README.md) · [`../video/shajareh/video_shots/`](../video/shajareh/video_shots/README.md) · `previews/shajareh_tayyebeh/` |
| `Track2_Track3_Observation_Reveal.blend`: T2 observation room & T3 simulation reveal | [`build/build_observation_reveal.py`](build/build_observation_reveal.py) | `previews/observation_reveal/`, `previews/contact_T2_ObservationRoom.png`, `previews/contact_T3_SimulationReveal.png` |
| `Track2_Cartographic_Simulations.blend`: Track 2 cartographic Grease Pencil scenes | [`../screens/simulations/_build/build_cartographic_blend.py`](../screens/simulations/_build/build_cartographic_blend.py) | `../screens/simulations/render/cartographic/` *(gitignored)* |
| `Track2_RobotJones_Simulations.blend`: Track 2 Robot Jones Grease Pencil scenes | [`../screens/simulations/_build/build_robotjones_blend.py`](../screens/simulations/_build/build_robotjones_blend.py) | `../screens/simulations/render/robotjones/` *(gitignored)* |
| `UNIT4417_crayon_test.blend`: UNIT 4417 Grease Pencil crayon test | [`../video/robot_crayon_test/build_gp.py`](../video/robot_crayon_test/build_gp.py) | `../video/robot_crayon_test/UNIT4417_crayon_test.mp4` |
| `UNIT4417_last_dance.blend`: UNIT 4417 & Her Grease Pencil dance | [`../video/robot_last_dance/build_dance_gp.py`](../video/robot_last_dance/build_dance_gp.py) | `../video/robot_last_dance/UNIT4417_last_dance.mp4` |
| `Track2_Drummer_RobotJones.blend`: UNIT 4417 drums Track 2 in the Robot Jones look, synced hit for hit to the v13 drum MIDI, 4 cameras | [`../video/track2_drummer/build_drummer.py`](../video/track2_drummer/build_drummer.py) | `../video/track2_drummer/*.mp4` |
| `Track2_Guitarist_RobotJones.blend`: UNIT 4417 plays the Track 2 guitar part left-handed: every note fretted and picked where it sounds, 4 cameras | [`../video/track2_guitar/build_guitarist.py`](../video/track2_guitar/build_guitarist.py) | `../video/track2_guitar/frames_eevee/` *(gitignored)* |

## Folders

- [`build/`](build/): Trilogy master builders (`g0`–`g6`), shared `lib.py` & `mats.py`, renderers (`render_shots.py`, `render_bay.py`, `render_sprites.py`), texture generators (`gen_t1_textures.py`, `gen_easter_textures.py`), `validate.py`, `sheets.sh`.
- [`build_shajareh/`](build_shajareh/): Shajareh Tayyebeh builders. `render_video_shots.py`, `render_epic_videos.py` and `assemble_scene.py` write straight into `../video/shajareh/`.
- `textures/`: Textures for the trilogy master, Track 1 film and observation reveal (`t1_*`, `ee_*`, `obs_wall_*`).
- `shajareh_textures/`: Textures for the Shajareh scene (`shj_*`).
- `previews/`: Contact sheets and per-scene stills (`_cells/` is a gitignored temp folder).
- [`robot_concepts/`](robot_concepts/): Robot concept images and curation pages (`robot_curation_21.html`, `hero_fusion_05x06.html`).
- `_spec.json`: Palettes and design laws (also read by `screens/studio/`). `validation.json`: Output of `build/validate.py`.
- `_archive_v1/`: Local v1 archive. **Gitignored, so it exists only on this disk.** (The v2 PLY robot archive was removed from the working tree and remains in git history.)

> `.blend` files store texture and audio paths relative to themselves. Don't move a `.blend` or texture folder without updating relative links.
