# Clue Ledger

*Attention Is All You Need* (SHAAD!). Kept current by whoever touches a clue. Source: `docs/Klein_Plates_Fix_Prompt.md`, section 5.

Every clue is invisible on first watch, is never pointed at by a camera move or a sound, comes from the real data or the Bible's lore, and appears at most once per section.

**Status, 2026-11-22.** Track II is built in the previz (`2/Simulations/00_the_night.html`) and checked by `2/Simulations/_build/check_night.sh`. Track I and Track III placements below are proposals. Nothing in Blender has changed: they wait for your approval (fix prompt, phase 7).

## The ledger

| # | Clue | Track I: plant | Track II: turn (built) | Track III: pay | Source |
|---|---|---|---|---|---|
| 1 | **The seam in 4417.** GPT-2 reads it as `·44` + `17` | The door number plate is two screwed halves | Every printed 4417 has a +0.08 em seam (`A.text`, `A.pixText`: one pixel). Since 2026-11-22 the letter never names the room, so the seam's Track II turn is the log line at Lights On, where 4417 first appears | Any 4417 on screen has it | Tokenizer: ids 5846, 1558 |
| 2 | **The door takes the spare light.** In every wide shot the door is the brightest region | Corridor glow through the door window | Intro (bars 1–8): the doorway, centred, is the brightest thing in frame; the machine stands in its light. Chorus 1: the current pane's sink spoke comes to rest on the door side. Bar 61: the empty doorway, still the brightest | The screen's spill lights the door handle in the final frame | Attention sink: 61 % on token 0; floor 5's last row puts 0.50 on `>` |
| 3 | **The blink.** 0.9375 s, the only blink in the album | Slot blinks from bar 2.5 | One clock everywhere (`A.blink`). It misses exactly one blink: frames 2250–2261, under the ghost's "May—". Still 22.5 frames through the slide | Five final pulses at the same period | Bible blink |
| 4 | **Twelve in a 3 × 4** | 12 desks, 3 × 4 | Chorus 1, angle b: twelve pools, one per head, on the desks' 3 × 4. The slide closes on room 4417 until its twelve desks sit on the same pixels (`DESKS()`) | 12 shelves; the 12-band lampshade | 12 heads, 12 layers |
| 5 | **27 beads** | Counted in threes | Bar 36: the hand closes; its beads light three at a time on the nine tom hits of the fill. The Blender hand has exactly 27 bead meshes | One bead click per key | Bible rewatch secret |
| 6 | **34** | TRAINING COMPLETE 34 % | Boot: `LOADING MEMORY … 34%`. The slide's fill covers 34.07 % of the cells at frame 3309. Never printed in the slide | 34 gold stars | Bible |
| 7 | **Carefully becomes tightly** | "Hold my hand"; the stem breaks | Bar 35: the human types `> hold it carefully`; the machine's grey ghost offers `> hold it tightly` four times, darker each time (7.7 %, 20.8 %, 73.2 %, 89.3 %). Nobody accepts it | "I hold it still" | GPT-2 greedy continuation of the hand prompt |
| 8 | **The yes is human** | "the answer is yes" | Bar 65: the list runs past 3,788 real rows to `yes`; beat 4 it is a CAPTCHA; a human hand types y, e, s; bar 66, Continue | The cursor hovers between Send and Delete; a hand rests on the handle | Countdown: `yes` is rank 3,789, p ≈ 5.6 × 10⁻⁶ |
| 9 | **No "no"** | Boot: press space to continue | Boot dialog: OK only. Jukebox: no buttons; the CAPTCHA has Continue only. No dialog anywhere has No or Cancel | Dovecote: Send / Delete (Delete is not no) | Bible: "the word no" left out |
| 10 | **It already knows the song** | | Chorus 2: every light lands 3 frames (one 16th) before its note; chorus 1 is burnt into the film three frames ahead | Final section: each typed word appears one 16th before its key click | Induction: 9.03 → 0.35 nats |
| 11 | **The red-eyed drawing** | On its desk with the red pen | The lift, floor 7: inside the bud for exactly four frames (2115–2118) | Framed by the sill | Bible |
| 12 | **The square becomes the cursor** | | The slide's write head is drawn as the cursor slot from the start; at frame 3310 everything else goes black and it blinks on, in the centre third | Track III opens on that cursor | Bible hand-off |
| 13 | **Deep cut: #666 and #1825** | | The furnace: grains 666 and 1825 of the 64 × 48 grid flare white-gold on bar 29.0, the hottest frame of the verse (2.4 × anything after the first word) | Two standby lights on shelf 3 at 666/3072 and 1825/3072 of the shelf's width; they never blink | Floor-3 neurons, 62.9 and 58.5 |

## Track I and Track III: the placement list for Blender (for approval)

None of this is built. Each line names the file it would touch.

| # | Track | Placement | Where |
|---|---|---|---|
| 1 | I | Split the door number plate into two screwed halves, `44` and `17`, with a hairline gap | `Models/build/g3_t1.py` (door) |
| 1 | III | Any 4417 in the Dovecote or CCTV screens gets the seam | `UI/track3/dovecote.html`, `UI/track3/cctv_monitor_wall.html` |
| 2 | I | The corridor glow through the door window is the brightest region of every wide shot (about 68 % of the key light: 67.8 % for the order the floors present since 2026-11-22, 61 % under the old one-line order; lights not yet retuned) | `Models/build/g3_t1.py` (lights) |
| 2 | III | The screen's spill lights the door handle in the final frame | `Models/build/g5_t3.py` (lights) |
| 3 | I | The slot blinks at 0.9375 s from bar 2.5 | Track I edit / `UI/track1/*` |
| 3 | III | Five final pulses at 0.9375 s | Track III edit |
| 4 | III | 12 shelves; a 12-band lampshade | `Models/build/g5_t3.py` |
| 5 | III | One bead click per key in the final section | Track III sound (yours) |
| 6 | III | 34 gold stars, somewhere a rewatch finds them | `Models/build/g5_t3.py`, `Models/build/gen_easter_textures.py` |
| 11 | III | The red-eyed drawing framed by the sill | `Models/build/g5_t3.py`, `Models/build/gen_t1_textures.py` |
| 13 | III | Two standby lights on shelf 3 at 666/3072 and 1825/3072 of its width; never blinking | `Models/build/g5_t3.py` |

## Too loud? Tell me

Your call per clue (fix prompt section 12, item 5). The ones closest to being noticed on first watch: 10 (the double exposure can read as a style), 12 (the write head is a bright square), 5 (bead lights on drum hits).
