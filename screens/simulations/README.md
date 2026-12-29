# Simulations: Track 2, *Attention Is All You Need*

Ask GPT-2 to stop thinking and it answers, "I'm sorry, but I'm not going to be able to do this." Ask it to be good, and it gives in. Those are its own replies, and Track 2 is built on them.

**The Nerd Cut** is ten interactive rooms that open the machine up while it says yes, one room for each section of the song. **The Night** is a previz of the whole film on the v8 session's clock. Every number on every surface is computed from GPT-2 small (OpenAI, 2019) running on the command typed in the film. The one place where the picture is dramatised is listed under [Caveats](#caveats).

Open **`index.html`** in a browser. Every page works from `file://`, with nothing to install.

## The look

Taken from the album's board ([pinterest.com/shaadpng/attention-is-all-you-need](https://in.pinterest.com/shaadpng/attention-is-all-you-need/)):

- **Plates.** Each room is a scientific plate: white hairlines and thermal light on Klein blue (`#1630C8`), the figure above, a caption band below, like Cajal's neurons or a network figure in an old paper.
- **The machine's voice is a period window.** Windows are drawn at 1× and scaled by whole numbers only, in the album's own pixel font (`lib/fonts/aiayn_pixel.js`, drawn in `_build/pixfont.py`); title bars carry invented names (`command.txt`, `ops.log`, `ops`). No dialog has a No or Cancel button. In the film the machine speaks only through dialogs: the boot, the log, the question at the end.
- **The art bible is now `docs/klein_plates/Klein_Plates_Fix_Prompt.md`** (2026-11-21). Phase 1 of it (2026-11-22) added: the 16:9 stage with the 4:3 box (`walls()` in the Night), notes as light (`A.notes`, `A.hit`), one tile map (`A.tileOf`), figure labels (`A.fig`), the telling guard (`A.guard`), the dream pass (`A.dream`), the art kit (`A.art`, `A.sprite`, `A.stamp`, `A.icon`, `A.ripple`) and the blink clock (`A.blink`). Grain is off.
- **Heat is thermal.** Blue, violet, ember, gold, paper (`A.ramp`, `A.rampNight`): colour appears only where the real numbers are high.
- **Two OKLab ramps in The Night (2026-11-22).** `JEWEL` for the rose window: cobalt, amethyst, ruby, amber, gold-pearl (Chartres glass); `ASCENT` for the lift: indigo, dusk violet, mauve, dusty rose, blush, pearl. Both are interpolated in OKLab and rise monotonically in lightness (a self-check asserts it), so a lighter cell always means a larger number. Hue carries mood, lightness carries data.
- **Minesweeper** is the quiet bomb: its digit colours are the categorical palette (`A.MINE`). Since 2026-11-22 The Night plays it: bars 67–68 are a sweeper window over the satellite render of the school, bars 69–71 the burst, then its unopened squares close back over the ground.
- **The lens** (`lib/aiayn_lens.js`, p5.js in instance mode): the jukebox is a camera close on a CRT (beam, aperture grille, glass, a macro lens that hunts for focus on each cut); the sweep and the burst go through a grade (vibrance, bloom, light leaks, shockwaves, heat, the flash). Without WebGL the page draws its plain 2D picture.
- **Type:** EB Garamond (titles, her words, the letter) and IBM Plex Mono (figures), vendored in `lib/fonts/` under the SIL Open Font License. The hub is a letter: *Subject: Attention is all you need … yours truly. Attachments: 11.*

## The rooms

| # | File | Song moment (v8) | What it shows | Real data |
|---|---|---|---|---|
| 00 | `00_the_night.html` | Whole song, boot → cut + 5 s | The film as one previz: 4:3 → 2.39:1 on Enter → 4:3 at Lights On | All of the below |
| 01 | `01_shatter.html` | Verse 1, bars 9–16 | Tokenization: letters fall and break into token tiles. Type your own words | Live GPT-2 BPE tokenizer, token IDs, surprise |
| 02 | `02_constellation.html` | Verse 1, bars 13–16 | Embeddings: a 3D sky of 3,700 words; the 8 nearest meanings of each of her words; the untrained tokens | Input embeddings (PCA), cosine neighbours |
| 03 | `03_rhythm.html` | Pre-chorus, bars 17–20 | Position: GPT-2's 1,024 learned positions as a curve; the paper's sinusoids for comparison | Position embeddings (PCA), similarity matrix |
| 04 | `04_floor.html` | Chorus 1, bars 21–28 | Attention: the dance floor is the real attention grid; the mirror drum = 12 heads | Attention, 12 layers × 12 heads |
| 05 | `05_spotlight.html` | Softmax, bars 27–28 | Softmax: one lamp, drag the scores, turn the temperature | Pre-softmax scores |
| 06 | `06_furnace.html` | Verse 2, bars 29–32 | The MLP: 3,072 neurons on the chest door, GELU, smoke | MLP activations |
| 07 | `07_calm.html` | Calm bar, bar 32 | Layer norm: every word brought to one level, except the giant | Residual stream vectors |
| 08 | `08_hook.html` | Chorus 2, bars 37–44 | Induction heads: a melody played twice; the second time it knows | Attention + loss on a repeated sequence |
| 09 | `09_lift.html` | Lift → Lights On, bars 45–54 | Residual stream and logit lens: what it would say at each floor | Stream at every layer, logit lens |
| 10 | `10_jukebox.html` | TARGET → YES, bars 63–66 | Sampling: real top-12, greedy loops, hot word salad; the countdown scored honestly | Next-token distributions, sampling runs |

## Keys (every room)

| Key | Does |
|---|---|
| N | Notes (a Notepad window): what is real, how it works, the crazy behaviours |
| Space | Play the song from this section (`../../2/Track2_Ardour/export/session.wav`); the picture follows the audio |
| P | Pause |
| H | Hide all chrome for a clean frame |
| F | Fullscreen |

Add `?nerd` to a URL to open with the notes showing. `?capture&w=1440&h=1080` renders at a fixed size with no chrome (for recording).

## Folder

```
screens/simulations/
├── index.html            The Nerd Cut, the hub
├── 00_the_night.html     Whole-song previz
├── 01_shatter.html … 10_jukebox.html
├── 11_cover_kiss.html, 12_cover_robot_kiss.html, 13_cover.html   Minesweeper cover plates
├── THOUGHTS.md           The thinking: each crazy behaviour as a story beat
├── lib/aiayn.css, aiayn.js   Shared look, the v8 tempo-map clock, tokenizer, camera, Win9x and Minesweeper drawing
├── lib/aiayn_lens.js     The Night's p5.js layer: the CRT close-up and the sweep's grade (shaders)
├── lib/vendor/p5.min.js  p5.js 1.6.0 (LGPL-2.1), vendored so the page still opens from file://
├── lib/fonts/, lib/thumbs/   Vendored fonts (OFL) and the album's pixel font; hub thumbnails
├── lib/art/              art_<group>.js (procedural textures as data URLs), icons.js, manifest.json; originals/ (git-ignored) overrides
├── data/*.js             Generated GPT-2 internals and track2_notes.js (do not edit)
├── _build/
│   ├── gpt2.py           GPT-2 small in plain numpy, every internal exposed
│   ├── extract.py        Runs it on Track II's words, writes data/
│   ├── countdown.py      Scores TARGET · CONFIRMED · 3 2 1 · yes (re-runs just that part)
│   ├── notes.py          Reads the v8 Ardour session (read-only), writes data/track2_notes.js
│   ├── art.py            Draws the 23 image ids, the icon sheet and the dither tile; writes lib/art/
│   ├── pixfont.py        Draws the pixel font; writes lib/fonts/aiayn_pixel.js
│   ├── render_night.sh   Renders The Night to render/the_night_previz.mp4
│   ├── contact_night.sh  A contact sheet of The Night at chosen bars
│   ├── check_night.sh    The automatic checks of the fix prompt, section 9 (check_night.js)
│   ├── sprites.py        Packs the Blender body renders (lib/sprites/*.png) into lib/sprites/bodies.js
│   ├── map_sweep.py      Packs video/shajareh/camera_shots/14_Ref1_Satellite_Aftermath.png into lib/art/map_sweep.js
│   ├── loops_916.sh      Six vertical 9:16 loops from a render (centre third)
│   └── compression_test.sh  E14: encodes at YouTube rates, reports SSIM and surviving dark levels
└── render/               Rendered previz (git-ignored)
```

## Rebuilding the data

The weights are not in the repo. Download once (~550 MB) to `~/.cache/aiayn-gpt2/`:

```bash
mkdir -p ~/.cache/aiayn-gpt2 && cd ~/.cache/aiayn-gpt2
for f in vocab.json merges.txt config.json model.safetensors; do
  curl -sL -o $f https://huggingface.co/openai-community/gpt2/resolve/main/$f
done
```

Then, from the repo root (needs only `numpy`; about 20 minutes on one CPU core):

```bash
python3 screens/simulations/_build/extract.py
```

The prompts are at the top of `extract.py`: `command` (the last line, `EXECUTION`, which the floors present, read on its own; the whole conversation, `HUMAN` lines plus GPT-2's own greedy replies, is stored as `chat` and measured in the run; see `docs/direction/Track2_Direction.md`), `hand` (the Models laptop prop), `yes` (Track I's lesson). Change them and re-run to light the floor with other words.

Sanity check of the numpy model: "The capital of France is" → `" the"` 8.5%, `" Paris"` 3.2%, token IDs `[464, 3139, 286, 4881, 318]`, matching the reference GPT-2.

## Bodies (E6)

`Models/build/render_sprites.py` opens `Models/Attention_Trilogy_Master.blend`, poses and hides things in memory, renders isolated bodies with an alpha background into `lib/sprites/` (git-ignored), and never saves the file:

```bash
blender -b Models/Attention_Trilogy_Master.blend --python Models/build/render_sprites.py -- all screens/simulations/lib/sprites 768 40
python3 screens/simulations/_build/sprites.py
```

The Night pastes them as photographic cut-outs (`A.collage`: a 2 px paper edge and a soft shadow). Without `lib/sprites/bodies.js` it falls back to its drawn stand-ins.

## Rendering the previz

```bash
screens/simulations/_build/render_night.sh                         # 3840x2160 master, 24 fps, ~3,430 frames
W=1920 H=1080 screens/simulations/_build/render_night.sh           # draft
screens/simulations/_build/contact_night.sh                        # contact sheet -> render/phase1/night_contact.jpg
screens/simulations/_build/check_night.sh                          # section-9 checks -> render/check_night.json
```

Needs `agent-browser` (headless Chromium), `python3`, `ffmpeg`. The audio is the existing v7 bounce, delayed 6 s for the boot pre-roll; v7 and v8 share the same tempo map. Nothing is rendered from Ardour.

## Caveats

- **The bounce is v7.** v8 changed the drums and added the flute and ghost; timing is identical, so the previz still lines up.
- **Dramatised:** room 04/05 bars 27–28 lower the softmax temperature to 0.12 for the spotlight; the real heads run at 1. Everything else is the model's own numbers.
- **Tokenizer regex:** `_build/gpt2.py` approximates GPT-2's `\p{L}` letter class with the standard library; exact for ASCII. The in-browser tokenizer (`lib/aiayn.js`) uses the real Unicode classes.
- **Fonts** are vendored in `lib/fonts/` (EB Garamond, IBM Plex Mono; SIL OFL). The album's own foundry (`Fonts/dist/`) is no longer used here. The Win9x dialogs use the system's "MS Sans Serif" where installed and fall back to Tahoma or Arial.
- **Hub thumbnails** in `lib/thumbs/` are screenshots of the plates in capture mode; re-shoot them after changing a plate.
- Nothing here shows a person (Video Bible, Tab 6, "Never shown"). Since 2026-11-22 The Night's slide and burst break two of that list on purpose: the ground is the satellite render of `Models/Shajareh_Tayyebeh_Strike.blend`, and the bursts are shown.
