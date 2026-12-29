# Video: film builders, datasets and rendered shots

When UNIT 4417 plays the drums on Track 2, every stick lands on the frame where its drum sounds. The build fails if a drawn stroke misses. The guitar film holds each fretted fingertip to the same rule.

The films follow the sessions note by note, so this folder keeps the scripts that read the music, the archival images for the classroom projector, the Grease Pencil frame pipelines and the finished shots. The `.blend` files they use are in [`../Models/`](../Models/README.md).

## `track1/`: *Training Data* film pipeline

- [`build_track1_blend.py`](track1/build_track1_blend.py): Builds `../Models/Track1_Training_Data.blend` from `../Models/Attention_Trilogy_Master.blend`, synced to `1/Training_Data_v4/Training_Data_v4_phase6.ardour` and `1/Training_Data_v4/export/T1_phase6_preview_your_mix_plus_inner.wav`:
  ```bash
  blender -b Models/Attention_Trilogy_Master.blend -P video/track1/build_track1_blend.py
  ```
- `dataset/`: The robot's training set: 70 events, 571 archival images (see `dataset/README.md`). **Gitignored, because rights vary, so it exists only on this disk.** `screens/studio/` reads `dataset/_slides_4x3/t1_slide_atlas.jpg`.
- Stills: `../Models/previews/track1_film/`.

## `shajareh/`: Shajareh Tayyebeh exported shots (Track 2)

Rendered from `../Models/Shajareh_Tayyebeh_Strike.blend` by scripts in `../Models/build_shajareh/`:

- [`camera_shots/`](shajareh/camera_shots/README.md): 16 stills + contact sheet. `screens/simulations/_build/map_sweep.py` reads `14_Ref1_Satellite_Aftermath.png` from here.
- [`video_shots/`](shajareh/video_shots/README.md): 11 MP4s (`00_MASTER_REEL_Edited_Sequence.mp4` + 10 shots).

## `robot_crayon_test/`: UNIT 4417 crayon test (9 s, 1080×1080)

- Scene: `../Models/UNIT4417_crayon_test.blend` · Final video: `UNIT4417_crayon_test.mp4`.
- Pipeline: `blender -b --factory-startup --python video/robot_crayon_test/build_gp.py -- video/robot_crayon_test` renders `frames_gp/`, then `python3 video/robot_crayon_test/post.py video/robot_crayon_test` adds crayon and paper grain and encodes the MP4.

## `robot_last_dance/`: UNIT 4417 and Her last dance (13 s, 1920×1080)

- Scene: `../Models/UNIT4417_last_dance.blend` · Final video: `UNIT4417_last_dance.mp4` · `contact_sheet.jpg`.
- Pipeline: `blender -b --factory-startup --python video/robot_last_dance/build_dance_gp.py -- video/robot_last_dance --render` renders `frames_gp/`, then `python3 video/robot_last_dance/post_dance.py video/robot_last_dance` writes the contact sheet and the MP4.

## `track2_drummer/`: UNIT 4417 drums Track 2, Robot Jones look (146 s, 1920×1080)

- Scene: `../Models/Track2_Drummer_RobotJones.blend`. The 4 cameras (WIDE, LOW, OVER, CLOSE) are bound to timeline markers. The sound strip is the v13 headless master.
- Pipeline:
  ```bash
  python3 video/track2_drummer/extract_drums.py [AIAYN_Track2_v13]   # drums.json: hits, kit-B merge, limbs
  blender -b --factory-startup --python-exit-code 1 --python video/track2_drummer/build_drummer.py -- --render 1 3505 --pct 50
  video/track2_drummer/mux.sh 1 3505 <audio> video/track2_drummer/Track2_Drummer_UNIT4417.mp4
  ```
- Story beats come from the session markers: Lights Out (bar 51, only the kick emblem glows), sticks raised at TARGET (63), 3-2-1 (65), YES (66), and the power failure at 66.5 (the eye shuts, the robot slumps, the sticks fall).
- The build fails if any drawn stroke misses its drum on the last frame at or before its sound, or arrives without a downstroke.
- The preview audio, `2/Track2_Ardour/export/v13_headless_previews/v13_full_master_headless_noDecentSampler.mp3`, is a headless capture. It has no sitar and no music box (DecentSampler is silent headless). For the final cut, mux a GUI export of v13.

## `track2_guitar/`: UNIT 4417 plays the Track 2 guitar, Robot Jones look (146 s, 1920×1080)

- Scene: `../Models/Track2_Guitarist_RobotJones.blend`. The 4 cameras are WIDE, NECK (fingers on the frets), PICK (the strum hand) and LOW.
- UNIT 4417 plays left-handed because of its design (`../Models/_spec.json`). The right hand has three bead fingers and a thumb, so it frets. The left hand is a mitt, so it holds the pick.
- Pipeline:
  ```bash
  python3 video/track2_guitar/extract_guitar.py [AIAYN_Track2_v13]   # guitar.json: string, fret, finger, strum direction
  blender -b --factory-startup --python-exit-code 1 --python video/track2_guitar/build_guitarist.py -- --stills 1008,1098 --pct 50
  ```
- The fingering is one chord shape per bar in standard tuning, fitted by Viterbi. Each stopped note has its own finger, within four frets, on adjacent strings. The strum goes down on even 16ths and up on odd 16ths.
- The build fails unless three things hold. Every fretted note has its fingertip on its string, just behind its fret, while it sounds. Every note has the pick in the string plane, on its string, on its own frame. The pick never touches a string without an onset.
- Audio offset 20 ms, measured on a headless capture of `06 Guitar`.

## `rj_toon/`: the shared Robot Jones kit

- [`rj_lib.py`](rj_toon/rj_lib.py) is imported by both builders. It holds the palette, cel shading, wobbly ink, the tile room, UNIT 4417 (body, face acting, cables), the story lights, cameras, render and save.

> `frames_gp/`, `frames_eevee/` and `frames_final/` are gitignored intermediate PNG sequences. `frames_final/` can be rebuilt from `frames_gp/` by the post script; `frames_gp/` requires a Blender re-render.
