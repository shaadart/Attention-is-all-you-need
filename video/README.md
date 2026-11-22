# video — film builders, datasets & rendered shots

All `.blend` files live in [`../Models/`](../Models/README.md); this folder holds the video scripts, archival dataset, Grease Pencil frame pipelines, and exported shots.

## `track1/` — *Training Data* film pipeline

- [`build_track1_blend.py`](track1/build_track1_blend.py) — Builds `../Models/Track1_Training_Data.blend` from `../Models/Attention_Trilogy_Master.blend`, synced to `1/Training_Data_v4/Training_Data_v4_phase6.ardour` and `1/Training_Data_v4/export/T1_phase6_preview_your_mix_plus_inner.wav`:
  ```bash
  blender -b Models/Attention_Trilogy_Master.blend -P video/track1/build_track1_blend.py
  ```
- `dataset/` — The robot's training set: 70 events, 571 archival images (see `dataset/README.md`). **Gitignored, because rights vary, so it exists only on this disk.** `screens/studio/` reads `dataset/_slides_4x3/t1_slide_atlas.jpg`.
- Stills: `../Models/previews/track1_film/`.

## `shajareh/` — Shajareh Tayyebeh exported shots (Track 2)

Rendered from `../Models/Shajareh_Tayyebeh_Strike.blend` by scripts in `../Models/build_shajareh/`:

- [`camera_shots/`](shajareh/camera_shots/README.md) — 16 stills + contact sheet. `screens/simulations/_build/map_sweep.py` reads `14_Ref1_Satellite_Aftermath.png` from here.
- [`video_shots/`](shajareh/video_shots/README.md) — 11 MP4s (`00_MASTER_REEL_Edited_Sequence.mp4` + 10 shots).

## `robot_crayon_test/` — UNIT 4417 crayon test (9 s, 1080×1080)

- Scene: `../Models/UNIT4417_crayon_test.blend` · Final video: `UNIT4417_crayon_test.mp4`.
- Pipeline: `blender -b --factory-startup --python video/robot_crayon_test/build_gp.py -- video/robot_crayon_test` renders `frames_gp/`, then `python3 video/robot_crayon_test/post.py video/robot_crayon_test` adds crayon and paper grain and encodes the MP4.

## `robot_last_dance/` — UNIT 4417 & Her last dance (13 s, 1920×1080)

- Scene: `../Models/UNIT4417_last_dance.blend` · Final video: `UNIT4417_last_dance.mp4` · `contact_sheet.jpg`.
- Pipeline: `blender -b --factory-startup --python video/robot_last_dance/build_dance_gp.py -- video/robot_last_dance --render` renders `frames_gp/`, then `python3 video/robot_last_dance/post_dance.py video/robot_last_dance` writes the contact sheet and the MP4.

> `frames_gp/` and `frames_final/` are gitignored intermediate PNG sequences. `frames_final/` can be rebuilt from `frames_gp/` by the post script; `frames_gp/` requires a Blender re-render.
