# _video — film scenes & animation tests

## `track1/` — *Training Data* film scene

- `Track1_Training_Data.blend` — Self-contained Track 1 scene with the T0/T1 library.
- [`build_track1_blend.py`](track1/build_track1_blend.py) — Builds it from the trilogy master, synced to `1/Training_Data_v4/Training_Data_v4_phase6.ardour` and `1/Training_Data_v4/export/T1_phase6_preview_your_mix_plus_inner.wav`:
  ```bash
  blender -b Models/Attention_Trilogy_Master.blend -P _video/track1/build_track1_blend.py
  ```
- `dataset/` — The robot's training set: 70 events, 571 archival images (see `dataset/README.md`). **Gitignored, because rights vary, so it exists only on this disk.** `UI/` reads `dataset/_slides_4x3/t1_slide_atlas.jpg`.
- Stills: `../Models/previews/track1_film/`.

## `robot_crayon_test/` — UNIT 4417 crayon test (9 s, 1080×1080)

- `UNIT4417_crayon_test.blend`, final `UNIT4417_crayon_test.mp4`.
- Pipeline: `blender -b --factory-startup --python build_gp.py -- <out_dir>` renders `frames_gp/`, then `python3 post.py <out_dir>` adds crayon and paper grain into `frames_final/` and encodes the MP4.
- `test/` — A few loose test frames.

## `robot_last_dance/` — UNIT 4417 & Her last dance (13 s, 1920×1080)

- `UNIT4417_last_dance.blend`, final `UNIT4417_last_dance.mp4`, `contact_sheet.jpg`.
- Pipeline: `blender -b --factory-startup --python build_dance_gp.py -- <out_dir> --render` renders `frames_gp/`, then `python3 post_dance.py <out_dir>` writes `frames_final/`, the contact sheet and the MP4.

> `frames_gp/` and `frames_final/` are intermediate renders and are not committed. `frames_final/` can be rebuilt from `frames_gp/` by the post script. `frames_gp/` needs a Blender re-render.
