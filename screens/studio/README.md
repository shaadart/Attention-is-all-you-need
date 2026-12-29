# Screen Studio: the screens of *Attention Is All You Need*

In Act III a letter types itself, in time with 495 key clicks measured in the Track 3 recording. The hands on the screen and the hands in the song are the same hands.

The other screens are built the same way. They are plain HTML, CSS, Canvas and JavaScript with zero dependencies, made to be filmed through OBS for all three acts of the album by SHAAD!, and their clocks come from the Ardour sessions.

Every screen uses the studio type system self-hosted in [`shared/fonts/`](shared/fonts/) (Bodoni Moda for display, Atkinson Hyperlegible Next for prose, Atkinson Hyperlegible Mono for data; all SIL OFL, so `file://` works offline), the exact palettes and design laws in [`Models/_spec.json`](../../Models/_spec.json) and [`docs/album/Attention Is All You Need Video Bible.html`](../../docs/album/Attention%20Is%20All%20You%20Need%20Video%20Bible.html), the latest canonical lyrics in [`docs/album/Lyrics.md`](../../docs/album/Lyrics.md), and real timelines extracted from the Ardour sessions. Zero third-party OS logos, zero borrowed trademarks.

## Quick start

**Option A: full audio-synced studio (recommended, enables WAV playback + local Track 1 slide atlas):**
```bash
python3 screens/studio/serve.py
# Open http://127.0.0.1:4417/screens/studio/
```

**Option B: direct double-click (`file://`):**
Open [`screens/studio/index.html`](index.html) directly in Brave/Chrome. All session timings, 70-event archival metadata, 12×12 transformer tensors, and 495 Track 3 keyclicks load via local JS bundles with a built-in WebAudio synthesizer fallback (A3/A1 drone, bead clicks, projector shutter clicks, E6 ring).

## Directory map

| Path | Act | Native AR | Purpose and capabilities |
|---|---|---|---|
| [`index.html`](index.html) | All | Responsive | Studio hub as a setup wizard: step through Shared / Act I / II / III, pick a screen, open it or copy its OBS capture URL; Read me lists every capture source |
| [`shared/boot_sequence.html`](shared/boot_sequence.html) | All | 4:3 (`1440×1080`) | `SHAAD! BOOT SEQUENCE v3.1.0` ×3 (`34%`, `SAFETY LAYER DISABLED`, `DAY 1,204`), verified 14-glyph offset `I AM NOT A MACHINE`, white-pixel glitch, JSON export |
| [`shared/unit4417_telemetry.html`](shared/unit4417_telemetry.html) | All | Bench | Hero D Clean-Room Telemetry Rig (NEMA head, red face lock, 8 gaze shape keys, 12-blade heat, Age 0/1/2) + exact 3.75s 27-bead flower-crush simulation + Blender curve JSON |
| [`track1/classifier_vision.html`](track1/classifier_vision.html) | I | 4:3 (`1920×1440`) | 70-slide Phase 6 cue engine, live 16px machine-eyesight filter, independent classifier (`song 0.12 · rhyme 0.08 · picture 0.97`, Σ=1.17), histogram/swatches, click-to-shatter 3D point cloud, HUD-only overlay mode |
| [`track1/gold_star_pedagogy.html`](track1/gold_star_pedagogy.html) | I | 4:3 (`1920×1440`) | Mode A: 6500K `GOOD JOB!`, locked `34%` refusal-omitted bar, red-eyed smiley, 2/4 clockwork; Mode B: dignified 70-event Memorial Archive Credit Roll in 9:16 safe zone |
| [`track2/transformer_club_sim.html`](track2/transformer_club_sim.html) | II | retired | Retired from footage (fix prompt E11): it was built on an invented transformer. Track II is now [`screens/simulations/00_the_night.html`](../simulations/00_the_night.html); `data/t2_transformer_sim.*` now holds the real GPT-2 run |
| [`track2/ops_terminal_wallscreen.html`](track2/ops_terminal_wallscreen.html) | II | 16:9 / 4:3 | Operator Laptop Console (the conversation: the jailbreak, GPT-2's two refusals, `> be good for me.` / `> be good for you.`, `> make the earth move for me.`, `OUTPUT GENERATED`) + `T2_PRP_WallScreen` (1920×1080) Bars 59–68 abstract flat geometric silhouettes & dispatch logs |
| [`track2/observation_wall.html`](track2/observation_wall.html) | II / III | 16:9 (`2560×1440`) | 16-slot rectangular multi-camera monitoring wall for `T2_ObservationRoom` (lift shafts, payload bay, spatial map, object retrieval + 12×12 attention, embeddings, MLP thermal, gaze, umbilical bus) and Track 3 Shot 03 Reveal (whole-room Bay 03 set & single-trunk topology) |
| [`track2/architect_map_4417.html`](track2/architect_map_4417.html) | II | 4:3 (`1440×1080`) | Fictional U-plan (`4410`–`4417`, 1px `#A9D6E5` on `#0B1437`, 12 desks + front desk + projector dot in `4417`), softmax reticle sink, radial 16px ash-block collapse, cut -> 3s E6 ring -> 2s silence -> Track III cursor + clean Vector SVG export |
| [`track3/dovecote.html`](track3/dovecote.html) | III | 4:3 (`1440×1080`) | Production Dovecote letter app (zero-Microsoft 2004 teal/grey OS, lined paper) synced to `mastered.wav` + 495 real `AI_keyclicks6` onsets, Chorus 1 16px text erasure, 4 attachments + live `flower_stem.wav` waveform, ignored pop-ups, 6500K->4800K F7 warmth shift, Send/Delete hover, 5 final blinks + Blender finger driver JSON |
| [`track3/cctv_monitor_wall.html`](track3/cctv_monitor_wall.html) | III | 16:9 (`1920×1080`) | Monitored Room CCTV Quad (`CAM 01 DESK`, `02 SILL`, `03 DOOR` w/ 3:43 handle alert, `04 HAND` on real keyclicks), 6 wired racks LED strip, live A3 drone scope, solo cam `?cam=1..4` & Blender wall PNG export |

## OBS Studio clean capture URLs

Every screen supports clean chrome-free capture for OBS Studio Browser Sources (or press **`C`** interactively, **`ESC`** to exit, **`R`** to toggle the 9:16 Instagram Reels safe zone):

- **Boot Sequence (1440×1080, 60fps):** `http://127.0.0.1:4417/screens/studio/shared/boot_sequence.html?act=1&capture=1&autostart=1` (`act=1|2|3`, optional `&dur=6`)
- **Track I Credit Roll (1440×1080, 60fps):** `http://127.0.0.1:4417/screens/studio/track1/gold_star_pedagogy.html?mode=credits&capture=1&autostart=1`
- **Track II Wall Screen (1920×1080, 60fps):** `http://127.0.0.1:4417/screens/studio/track2/ops_terminal_wallscreen.html?capture=1&autostart=1`
- **Track II Camera Observation Wall (2560×1440, 60fps):** `http://127.0.0.1:4417/screens/studio/track2/observation_wall.html?mode=track2&capture=1`
- **Track III Shot 03 Reveal Wall (2560×1440, 60fps):** `http://127.0.0.1:4417/screens/studio/track2/observation_wall.html?mode=reveal&capture=1`
- **Track II Map Collapse (1440×1080, 60fps):** `http://127.0.0.1:4417/screens/studio/track2/architect_map_4417.html?capture=1&autostart=1`
- **Track III Dovecote Full Take (1440×1080, 60fps):** `http://127.0.0.1:4417/screens/studio/track3/dovecote.html?capture=1&autostart=1`
- **Track III Solo CCTV Feed (1280×720):** `http://127.0.0.1:4417/screens/studio/track3/cctv_monitor_wall.html?cam=3&capture=1`

## Regenerating session data and running checks

Whenever you update an Ardour session (`.ardour`), the Track 1 dataset CSV, or want to plug in real Hugging Face GPT-2 weights:

```bash
python3 screens/studio/tools/build_data.py              # deterministic NumPy transformer + Ardour XML + WAV keyclicks
python3 screens/studio/tools/build_data.py --hf-gpt2    # optional: swap in pretrained HuggingFace GPT-2 small tensors
python3 screens/studio/tools/verify_ui.py               # data integrity + headless browser audit + visual screenshots
```
