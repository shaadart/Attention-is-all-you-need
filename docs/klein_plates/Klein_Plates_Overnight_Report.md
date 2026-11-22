# Klein Plates · overnight report, 2026-11-22

For the director. What was built while you slept, against `docs/Klein_Plates_Fix_Prompt.md`, what is waiting for your call, and what is not done.

You said "go", then "do all that seems artistically intuitive and all the great directors stand for it", so I ran the phases without stopping after each. The hard rules held: Ardour was only read, nothing was exported from it, the master `.blend` was opened but never saved (checksum unchanged after every render), no existing `Models/build/*` file was edited, and nothing was committed.

## Watch these first

| File | What |
|---|---|
| `2/Simulations/render/phase8/the_night_1080.mp4` | The whole film, 1080p, v7 bounce under it (final pass of the night) |
| `2/Simulations/render/phase3/night_contact.jpg` | 45 frames, one per beat-sheet moment |
| `2/Simulations/render/phase2/*.mp4` | The two signature shots, early cut (chorus 1 + softmax; reach; jukebox) |
| `2/Simulations/render/phase8/loops_916/` | Six vertical loops |
| `2/Simulations/render/phase1/art_sheet.png`, `icon_sheet.png` | The 23 textures and the 12 icons |
| `docs/Clue_Ledger.md` | All 13 clues, where each landed, and the Track I / III list for Blender |

## Phase by phase

- **1 · Foundations.** 16:9 master with the 4:3 box; the walls open on frame 360 and slam back on frame 2391. Every light is a real note of the v8 session. One tile map. Period windows in an original pixel font. Figure labels. A guard against telling. The dream pass. The art kit (23 textures, drawn procedurally; your `plate_paper_grain_01` is used where it exists).
- **2 · The signature shots.** Chorus 1 is a stained-glass rose window: twelve panes, one per head of floor 5, each pane the head's real causal triangle in polar form. The three angles cut on the odd beats so every shot holds one snap of the drum. Angle b throws twelve pools onto the floor, each pool its head's own pane turned twelve times, sitting on the twelve desks of room 4417. Softmax is an iris in blued steel closing on her row; the pools' areas always sum to one disc. The reach: the human types the hand prompt token by token; the machine's grey ghost offers `> hold it tightly` four times, darker as it grows surer (7.7 % → 89.3 %). Bar 36: the hand closes, its 27 beads lit three at a time on the nine tom hits of the fill. The jukebox pushes in by hard cuts at whole-number scales, shows each word where it really ranks, then runs past 3,788 real rows to `yes`; beat 4 it is a CAPTCHA; a human types y, e, s; Continue; "Thank you."
- **3 · Everything else.** Verse 1: her words fall whole and break along GPT-2's seams on the next kick; each piece is pinned with a tag carrying its number; bubble-chamber tracks rise by surprise into a ballpoint atlas of real neighbours. Pre-chorus: a ballroom chart of footprints walking the real position curve. The furnace under a microscope: 3,072 crystal grains, #666 and #1825 flaring on bar 29.0. The calm bar's ember lines are the stream's real outlier dimensions. Chorus 2 is chorus 1 again with one change: black, her and the hand, every light three frames early, chorus 1 burnt in three frames ahead. The lift is an architect's section with a stem growing through the slabs, buds opening on the logit lens. Lights On in Severance symmetry with four cuffs. The slide closes on 4417, takes a postmark, fills like a defragmenter to 34 %, and its write head becomes the cursor.
- **4 · Bodies.** `Models/build/render_sprites.py` (new) renders the robot on its cart, the hand closing in 28 steps, the cuffed human hand, the MONITOR badge, the chest door and the chair; the Night pastes them as cut-outs with a paper edge.
- **6 · The UI suite.** Every telling string section 7 names is gone; one boot engine with the Bible's words per track; the theme is Klein Plates, Garamond and Plex; the Track II data in `UI/data/` is now the real GPT-2 run; the hub points to the Night; the Dovecote erases token by token and, in its last section, shows each word a 16th before its key click; the architect map uses the Night's plan.
- **7 · The ledger.** `docs/Clue_Ledger.md`.
- **8 · Partly.** Six 9:16 loops; the compression test at 1080 (results below). No 4K master yet.

## Checks (fix prompt section 9)

All eleven automatic checks pass (`2/Simulations/_build/check_night.sh` → `render/check_night.json`):

| Check | Result |
|---|---|
| Banned text on screen | none, over 636 frames (every eighth note) |
| Light law, chorus 1 | light rises on the kick, lag 0 frames |
| Light law, chorus 2 | light rises 3 frames before the kick |
| Blink | 22.5 frames everywhere; exactly one missed blink, frames 2250–2261; still 22.5 through the slide |
| Furnace | bar 29.0 is the hottest frame of the verse, 1.18 × anything after the first word |
| Softmax | the light sums to 1 at every frame |
| Format | picture area × 1.3333 at frame 371; back in the box at 2391 |
| Tiles | intro, verse 1 and pre-chorus all use the one tile map |
| Slide | 34.07 % covered at frame 3309; the write head is the lit cursor at 3310, in the centre third |
| Centre third | the slot, the hands and the door handle stay in the centre column (the robot hand's entrance from frame right is checked once it is placed) |
| Dream | frames 2391–3309 are never dreamed; every frame from bar 1 to 53 is |

Compression at 1080 (8 Mb/s, 15 s each): chorus 1 SSIM 0.981 (x264) and 0.986 (VP9); the lift 0.975 and 0.996. Labels stay legible, the dark gradients keep 64–65 distinct levels: no banding. The 2160 test waits for the 4K master.

The UI suite: every screen loads without an error, and the guard finds no telling string in capture mode.

## Your calls

1. **The away message** (*at lunch. back in half an hour :)*): I put it in, at bar 59. `AWAY = false` in `00_the_night.html` cuts it.
2. **The postmark at the slide:** in. `POSTMARK = false` gives back the plain circle.
3. **The Blender floor:** 19 × 19 or 12 × 12? Nothing changed in Blender.
4. **The observation wall** (`UI/track2/observation_wall.html`): kept, now fed real data; is it still in the film?
5. **The v8 bounce, the crowd's "Yes!" and the ghost:** still needed (E7). Until then chorus 2's crowd flash falls on each bar's downbeat.
6. **Clues too loud?** The ledger lists the three closest to being noticed.
7. **The badge:** it falls slowly, turning like a petal, over a bar and a half. Faster or closer is one number.

## Things I found that you should know

- **The v8 session vs the beat sheet.** Hats start at bar 5, not 3. The chip arp has no note before bar 17, so the Rhodes lights the mirror drum at bar 5. Both key-click regions are muted, and bars 3–8 have only six clicks, so the intro types on a 16th grid. The ghost's voice starts near bar 51.18; the missed blink follows the 51.125 marker.
- **The Blender T2 set is the old club.** `T2_OpsRoom` is red drapes with a full figure of her as a woman in a dress. The art bible rules that out (she is never drawn as a person; no body but the cuffed hand), so Lights On stays a drawn plate. The set needs a pass before any T2 Blender render.
- **No cuffs in the master file.** The four cuffs are drawn.
- **The boot's hidden acrostic.** The lines the prompt told me to delete spelled "I AM NOT A MACHINE" in hidden letters. It went with them; it also clashed with clue 9 (no "no").

## Not done

- **Phase 5, the rooms.** Each room now dreams with its own gel, breathes on the blink and opens on a poster bar; room 10's bars agree; the header no longer wraps. They are not yet rebuilt around their sections' new images, and the thumbnails are not re-shot.
- **The 4K master and the six loops at 4K.** The loops are cut from the 1080 draft.
- **Track I and III in Blender.** Waiting for your approval of the ledger.
