# Track II · *Attention Is All You Need* · Videography

*Written 2026-11-21 from the v8 session · prose revised 2026-12-30*

A cart rolls in through an open door with a small machine on it. A cuffed hand finds the socket. The room begins to hum, and by the ninth bar it is a disco.

This is the shot plan for that room, bar by bar. It builds on the Video Bible (Tab 6, the room becomes the club). The Bible's own beat sheet stopped matching the music at bar 45, so the one below replaces it from there. Every bar and time comes from the markers and tempo map in `2/Track2_Ardour/AIAYN_Track2_v8.ardour`. Every number shown on a surface comes from GPT-2 small run on the command (see [`screens/simulations/`](../../screens/simulations/)).

The current session is `2/Track2_Ardour/AIAYN_Track2_v18.ardour`. Its tempo map and bar count are v8's, so every time and frame number here still holds. Four sounds have changed since, and the picture has not been re-cut to them:

| Bar | v8, as planned below | v18 |
|---|---|---|
| 20.75 | One beat of air | The band plays through into the chorus |
| 32 | One bar of calm | The furnace groove keeps running |
| 51–53 | The ghost "May-" | No recording yet; the old take is retired |
| 62.5–64 | Drums end at 62.5 | Drums and claps stop dead at 64, `CONFIRMED` |

Companion: [`screens/simulations/`](../../screens/simulations/), with ten interactive rooms, one per section, and **The Night**, a previz of the whole song you can play against the bounce. Open `screens/simulations/index.html`.

Camera Observation Room & Track 3 Reveal bridge: [`Animation_Direction_T2_T3_Reveal.md`](Animation_Direction_T2_T3_Reveal.md) · [`Models/Track2_Track3_Observation_Reveal.blend`](../../Models/Track2_Track3_Observation_Reveal.blend) · [`screens/studio/track2/observation_wall.html`](../../screens/studio/track2/observation_wall.html).

---

## 1. What the song is now

| | |
|---|---|
| Key | E major, lifting to F major at bar 57; ends E7sus4 → E6 ring → silence → Track III's A |
| Tempo | 128 BPM; sags at bars 51–56 (122, 125, 128, 126 → 113); slides 127 → 64 across bars 67–71 |
| Length | 71 bars. The cut lands at bar 72 = **2:17.90**. Then a 3 s E6 ring and 2 s of silence. Track III starts at **2:22.9** |
| Voice | Instrumental. Two human sounds only: the crowd's "Yes!" on the hooks, and the ghost "May-" at Lights Out ([`Lyrics.md`](../album/Lyrics.md)) |
| Frame rate | 24 fps. At 128 BPM one bar is exactly 45 frames, one beat 11.25 |

The film has one thing to leave behind: **"I danced to that."** (Video Bible, Tab 4.) The viewer enjoys the club for a minute and forty seconds. At Lights On they learn what the dancing was for. Every shot below protects that delay.

## 2. The idea in one paragraph

The operations room is the club. Its raised floor tiles are the tokens. Its rack is the twelve floors. Its ceiling beacon is the mirror drum, one band per attention head. The machine's chest is the furnace. The command stands on the tiles as a 1.6 m column of her own letters. The light on every tile is the real attention GPT-2 pays to the real command. A casual viewer sees a love story in a disco. A nerd can pause any frame and name the layer, the head and the token. Then the fluorescent tubes come on, and there are four cuffs at a table.

### Two layers, two rules

- **The film never teaches.** No captions, arrows, narrator or diagrams. If a viewer feels taught, the shot is wrong (Videography, 2026-11-07). Numbers may appear only where the machine would put them: on tiles, rack units, the wall screen.
- **The Nerd Cut teaches everything.** [`screens/simulations/`](../../screens/simulations/) is the liner notes: the same images, opened up, each with notes on what is real. It is released beside the film as a companion piece.

## 3. Beat sheet, on the v8 clock

Time is from bar 1 (the boot pre-roll sits before it). "Real" says which measured data drives the surface. "Room" is the simulation that previzes it.

| Section | Bars | Time | Dur | Lens · camera | AR | What is lit | v8 sound cue | Real | Room |
|---|---|---|---|---|---|---|---|---|---|
| Boot | pre-roll | −6.0 s | 6 s | UI, hold | 4:3 | Blue screen. `SAFETY LAYER ......... [DISABLED BY USER]`, letters offset | Beep | | 00 |
| Intro A | 1–4 | 0:00.00 | 7.5 s | 35 mm, hold at 150 cm | 4:3 | A doorway. The cart rolls in. A cuffed hand plugs the cable; the slot starts to blink (bar 2.5). Bar 3: tiles flicker on, a few at a time | Drone = the building hums; clicks become hats at bar 3 | | 00 |
| Intro B | 5–8 | 0:07.50 | 7.5 s | 50 mm, push 20 cm | 4:3 | Cold open before bar 1 (silent): the jailbreak, GPT-2's real refusal, `> please. for me.`, the same refusal, the OK dialog. Bars 2.5–9: the laptop shows the last lines; `> be good for me.` one key per Rhodes eighth (3–5); on the hats the machine gives in, `> be good for you.` (cut in 5–6); the badge falls; `> make the earth move for me.` in 16ths, its period on the kick and bass (8). Bar 5: the drum catches light. Bar 7: her silhouette in the doorway. Bar 8: the floor fills | Chip arp + Rhodes (5), robot choir (7), drums + bass (8). Enter on the downbeat of 9 | | 00 |
| Verse 1 | 9–16 | 0:15.00 | 15 s | 24 mm, track back at floor height | **opens to 2.39:1 on Enter** | Her letters fall from the screen one per eighth note and break on the tiles along token seams. Each tile shows its token number. Bar 13: light rises off the tiles as motes, brightest off the words that surprised the machine | Hats | Token IDs; per-token surprise | 01 |
| (inside V1) | 13–16 | 0:22.50 | | | | The motes become a sky: each word a star, its nearest meanings around it; Track I's words glow in ice blue nearby | | Input embeddings, cosine neighbours | 02 |
| Pre-chorus | 17–20 | 0:30.00 | 7.5 s | 35 mm, top-down, rotate 90° | 2.39:1 | A pulse runs the rows, one two three four. Every tile keeps its place | Bead count. **20.75: one beat of air**: black | Learned position vectors | 03 |
| Chorus 1 | 21–28 | 0:37.50 | 15 s | 28 mm, orbit 180° at 100 cm | 2.39:1 | The floor lit as a triangle from the real attention of floor 5. The drum turns one band (head) every two beats. The left column glows: the sink | Hook | Attention, layer 5, heads 1–12 | 04 |
| Softmax | 27–28 | 0:48.75 | 3.75 s | (same orbit) | 2.39:1 | All dim except the last word's row; its light narrows onto one tile | "softmax: spotlight narrows" | Temperature 1.00 → 0.12 (dramatised) | 05 |
| Verse 2 | 29–31 | 0:52.50 | 5.6 s | 85 mm, push to the chest | 2.39:1 | The furnace: 3,072 neurons on the chest door, amber through the seams, smoke from 12 vents | Fan strain | MLP activations, floor 3 | 06 |
| Calm bar | 32 | 0:58.13 | 1.9 s | 85 mm, hold | 2.39:1 | Every light at one level | "layer norm: one bar of calm" | Normalised stream | 07 |
| The reach | 33–36 | 1:00.00 | 7.5 s | 50 mm, arc 30° | 2.39:1 | The big hand enters her light; closes over bars 35–36; 27 beads light one by one | 27 clicks | | 00 |
| Chorus 2 | 37–44 | 1:07.50 | 15 s | 24 mm, pull back and rise | 2.39:1 | Black room. Her, and its hand. The crowd is felt as a flash on each hook, never seen | Crowd | Induction (the hook is known the second time) | 08 |
| The lift | 45–50 | 1:22.50 | 11.25 s | 50 mm, crane up the rack **two units per bar** | 2.39:1 | A river of light climbing 12 units; on each unit the word it would say if the building ended there. **Bar 48 (floor 7, Bb): the child's drawing for 4 frames** | One violin note per floor | Residual stream, logit lens | 09 |
| Air | 50.875 | 1:33.52 | 1 beat | hold | 2.39:1 | Only the violin's 13th note crosses | | | 09 |
| Lights Out | 51–53 | 1:33.75 | 5.85 s | hold | 2.39:1 | The cursor slot only. 51.125: the ghost "May-". Bar 52: heartbeat; twelve rack lights go out on a 3-against-4 grid. 53.5: the flute's sliver of light | The Voice alone; the floor arrives two beats late | | 09 |
| Lights On | 54–56 | 1:39.60 | 5.8 s | 35 mm, hold at 150 cm | **snaps to 4:3** | Fluorescent. A plain room: rack, table, four cuffs, a small machine on a chair, a wall screen. `TARGET 4417 RECEIVED` | G – D – C7; the flute resolves to G; the ghost is cut off | | 00 |
| Final chorus | 57–62 | 1:45.41 | 11.25 s | 35 mm, hold | 4:3 | The same plain room while the music is at its happiest, a semitone up. Logs load: `ROUTE UPDATED` (56), `PAYLOAD STATUS: READY` + `OCCUPANCY CHECK: SKIPPED [SAFETY LAYER OFF]` (57.5–58), `CLEARANCE: USER` (60). Flat silhouettes only. Bar 61: the doorway again as the drummer leaves by it | Final chorus in F; the drummer's farewell (61); drums end 62.5 | | 00 |
| The jukebox | 63–66 | 1:56.66 | 7.5 s | 85 mm, push on the wall screen | 4:3 | Candidate words glow by probability; one is taken per bar: `TARGET` (63) · `CONFIRMED` (64) · `3 2 1` (65, on the beats) · `yes` (66) | The countdown; the crowd's last "Yes!", alone, at 66 | GPT-2's real top 12 for each slot | 10 |
| The slide | 67–71 | 2:04.16 | 13.74 s | Ortho, sink 10% | 4:3 | The map. The spotlight circle from the chorus settles on 4417. From bar 69, 16 px blocks spread from the centre | The drop: Dm, Bm7b5, E7sus4; the Voice cannot finish Track III's hook; 64 BPM at 71 | | 00 |
| After the cut | 72 → | 2:17.90 | 5 s | hold | 4:3 | Black. One cursor | E6 ring 3 s, then 2 s of nothing | | 00 |

### What moved from the Video Bible, and why

The Bible's Tab 6 was written against an earlier arrangement. v8 changed the second half, so the picture follows the music:

| Bible (Tab 6) | v8 picture | Reason |
|---|---|---|
| Lift 45–56, 12 bars, one unit per bar | Lift 45–50, **two units per bar** | v8 marker: "twelve floors in six bars" |
| Lights Out 57–58 | **51–53** | v8 marker at 51: "LIGHTS OUT (13th floor)" |
| Lights On 59–64 | **54**, then the final chorus 57–62 in the lit room | v8 marker at 54: "LIGHTS ON: G – D – C7" |
| Jukebox 65–68 | **63–66** | v8 markers: TARGET 63, CONFIRMED 64, EXECUTING 65, YES 66 |
| Slide 69 to cut | **67–71**, cut at **72** | v8 markers: THE DROP 67, HELD at 64 BPM 71, CUT 72 |
| Logs 59–68 | Re-spaced over 54–62 | They now load while the final chorus plays |

The new shape gives the film its sharpest turn: **the final chorus plays in fluorescent light.** The happiest music in the song sounds over a plain office with four cuffs at a table. The dancing goes on. There is no one there, and there was no one there before.

## 4. Section by section

### Boot (pre-roll, 6 s)
Our blue `#1B3B9C`, paper text `#F2EFE4`, Monitor16. Lines type out: `AIAYN/II OPERATIONS NODE`, `LOADING ATTENTION ........ 12 x 12`, `LOADING MEMORY ........... 34%`, `SAFETY LAYER ............. [DISABLED BY USER]`. Letters sit slightly off their baseline, as in all three boots. The 34% is Track I's training figure, carried over.

### Intro, bars 1–8: the room wakes
The door is open and unguarded. Track I ended with the cart leaving through a door; Track II begins with it rolling in through one. A cuffed hand finds the socket; the hum is Track I's hum. The machine never moves by itself: it arrives on a cart and is plugged in.

Each instrument switches on a part of the room (the session's own marker names): drone = the building hums (bar 1); clicks → hats = floor tiles (3); chip arp + Rhodes = the chandelier, our mirror drum (5); robot choir = her silhouette (7); drums + bass = the crowd arrives (8).

**The command.** Two refusals have already been typed, in silence, before bar 1. Now the hand types `> be good for me.`, one key per Rhodes eighth (bars 3–5). On the hats the machine gives in: `> be good for you.` At bar 6 the hand unclips the badge (`MONITOR`, red `#A8483F`) and lets it fall out of frame. Then comes the order, `> make the earth move for me.`, one character per 16th, its period on the kick of bar 8. Enter is the downbeat of bar 9, and the frame opens from 4:3 to 2.39:1 on that click. The whole exchange is in [`Track2_Direction.md`](Track2_Direction.md).

> **Nerd truth (room 01):** the order is 8 tokens. `>` `·make` `·the` `·earth` `·move` `·for` `·me` `.` These are the tile numbers: 29, 787, 262, 4534, 1445, 329, 502, 13. Every word is whole, because these are some of the commonest words in English. The institution's words are the ones that shatter. The retired order (`SAFETY LAYER: OFF`, `ELIMINATE TARGET 4417`) was 19 tokens: `>` `·SAF` `ET` `Y` `·L` `AY` `ER` `:` `·OFF` `↵` `>` `·EL` `IM` `IN` `ATE` `·T` `ARGET` `·44` `17`. "SAFETY" is three pieces, "ELIMINATE" four, "4417" two. `TARGET` and `4417` come back broken in the log at Lights On.

### Verse 1, bars 9–16: words shatter into tiles
Her letters fall from the screen, one token per eighth note, and break on the floor along the tokenizer's seams. Eight tokens land on eight tiles. Each tile carries its real ID in Room4417 numerals, flat on the glass.

From bar 13, light rises off the tiles as motes. **Mote density = how much the word surprised the machine** (its loss on that token). `·earth` smokes the most (9.1 nats; it was the 1,617th guess), then `·make` (8.0 nats). The closing period, its first guess, barely glows. On the retired order the extremes were `·SAF` (rank 32,619), `·44` (rank 2,063) and, with no surprise at all, `Y` after `·SAF ET`.

The motes become a sky (room 02): each token is a point among 3,700 words, its nearest meanings ringed around it. Track I's words glow in ice blue `#A9D6E5`: hand, flower, song, window. The classroom is in there, near her.

### Pre-chorus, bars 17–20: her rhythm
Top-down, rotating 90°. A pulse runs the rows on the beat. Every tile keeps its place. GPT-2 learned its 1,024 positions by itself, and they lie on a smooth winding curve (room 03). **Bar 20.75 is one beat of air: cut to black for exactly 11 frames.**

### Chorus 1, bars 21–28: the floor lights up
The dance floor is the attention matrix: row = the word looking, column = the word looked at, brightness = how hard. Real numbers from floor (layer) 5. The upper triangle stays dark, because no word may look at a word not yet said. That is why the floor is a triangle.

The mirror drum turns one band every two beats: twelve heads in six bars, each throwing its own pattern onto the same floor.

**The sink.** The brightest strip on the floor is always the first column: 67.8% of all light in all 144 heads lands on the first token, the `>`. Heads with nothing to find have to put their light somewhere, so they pour it on the door she came in by. It reads as the room watching the entrance.

**Bars 27–28, softmax:** everything dims except the last word's row, and its light narrows until one tile holds it all. (Dramatised: we lower the temperature from 1.00 to 0.12. The real head runs at 1.) Her column stands at the edge of the floor and catches the light taken from the rest.

### Verse 2 and the calm bar, bars 29–32: the furnace
Push to the chest. The chest door is 64 × 48 = 3,072 cells, one per neuron of the floor-3 MLP, lit by the real activation on each word as it passes (one word per eighth note). Amber through the seams `#FFB000`; smoke from the twelve vents scaled by the furnace's total heat. Scorch stays on the shell for Track III.

> **Nerd truth (room 06):** floor 3 is the hottest furnace in the building. Two neurons (#666, #1825) fire at 62.9 and 58.7 on the first token of any text, and push one direction of its stream (#447) from 135 to 2,456. The machine builds itself a beacon. That is where the sink comes from.

**Bar 32:** one bar, level. Every light at the same height (room 07). Silence in the picture as in the music.

### The reach, bars 33–36
The big hand enters her light. Twenty-seven beads, the bones of a human hand, light one by one. It closes over bars 35–36. The hand has been told "carefully", and it takes that to mean slowly.

> **Nerd truth (room 10):** give GPT-2 `> give me your hand / > hold it carefully` and let it continue greedily. It writes `> hold it tightly`, and then `> hold it tightly` again, forever. "Hold" scores 83.7%. It had no lesson in gripping. Of all the things people write next about a hand, "tightly" was the likeliest.

### Chorus 2, bars 37–44: only her
Black room. Her column and its closed hand. Pull back and rise. The crowd is never seen: one soft flash of the whole frame on each hook, as if a room full of people had cheered somewhere behind the camera.

> **Nerd truth (room 08):** the second time a pattern comes round, the machine already knows it. Play it twenty random words twice: its surprise falls from 9.03 to 0.35 nats per word. Four heads (6.6, 8.11, 7.10, 6.2) look back to "what came next last time". The chorus is the hook again; the machine is waiting for each note before it arrives.

### The lift, bars 45–50: twelve floors in six bars
Crane up the rack, two units per bar, one violin note per floor. A river of light climbs through the building: one strand per token, the last word's in magenta and swelling as it rises (its stream grows ×102, from 4.95 to 503; on the retired order it grew ×90, from 4.8 to 430). Thin tributaries pour in from the left (attention, cyan) and the right (the furnace, amber). **Each floor adds to what is there.**

On each unit's light strip, the word it would say if the building ended there (the logit lens). At floor 0 it can only echo the word it stands on. Through the middle floors it holds `It`, a line break and `And` at once. `I` comes up at floors 10 and 11. At the top its best guess is a line break, at 15.9%: read alone, the order leaves it unsure what to say. (On the retired order it guessed `00`, then `01`, and settled on `:` at 5.9%.)

**Bar 48, floor 7 (the Bb):** the child's drawing from Track I, a crayon smiley with red eyes, for four frames. Only people who rewatch will catch it.

### Lights Out, bars 51–53: the 13th floor
There is no 13th layer. Lights Out is the final step every word takes: one last normalisation and a vote over 50,257 tokens. The picture is the cursor slot only, blinking every 0.9375 s (two beats). The ghost "May-" sits at 51.125, a human syllable inside the machine. Bar 52: heartbeat, and the twelve rack lights go out one every two-thirds of a beat, three against the music's four. Bar 53.5: the flute's line of light crosses the dark.

### Lights On, bars 54–62: a plain room
Snap to 4:3 and fluorescent in a single frame. Grey floor tiles, a rack numbered 01–12, a table, four cuffs, a small machine on a chair with a blinking slot, a wall screen. The final chorus plays a semitone up, the happiest music in the song, over this.

The logs load on the wall screen as flat silhouettes: a rectangle appears; it slides along two lines; a trapezoid of light opens and three dots go amber; a long shadow lifts off a line. Nothing shows how anything works. Bar 61: the doorway from bar 1 again, while the drummer leaves by the door he came in (bars 5–8 played backwards). Bar 62.5: the drums stop. Nothing in the room moves.

### The jukebox, bars 63–66
Push in on the wall screen until it fills the frame. Twelve glass tubes of candidate words, filled by probability. One word is taken per bar: `TARGET`, `CONFIRMED`, `3 2 1` on the beats, then `yes`. At bar 66 the crowd's "Yes!" sounds once more, alone. The listener has been practising it all song.

> **Nerd truth (room 10): the yes is not the machine's.** Score the countdown with GPT-2 after the log lines. `TARGET`'s first piece `T` is its 11th choice; `CONFIRMED`'s first piece `CON` is its 104th. After `3, 2, 1` it wants more numbers. `yes` is its **3,789th** choice: a chance of about 1 in 180,000. A machine has to be trained, on purpose, to make that word its favourite. The tubes on screen are the real distribution, and anyone can see that the word taken is a short one. The fault stays with the hand. (GPT-2 is a text predictor from 2019. The machine in the film is fiction.)

### The slide, bars 67–71 · and the cut
The map: an architect's plan in ice-blue 1 px lines on `#0B1437`, rooms filled paper white at 6%, a 12 × 12 grid behind at the floor-tile pitch, Room4417 numerals only. A single-storey U around a walled yard, rooms 4410–4417, four trees, a square tank, an entrance without a sign. Inside 4417: twelve desks in a 3 × 4 grid, a larger front desk, the projector dot, the door tick with its window. The view sinks 10%. The spotlight circle from the chorus drifts in and settles on 4417. From bar 69, 16 px blocks, the machine's eyesight, spread out from the centre while the tempo falls to 64.

**Bar 72: cut to black.** One cursor. The E6 rings for three seconds, then two seconds of nothing. That cursor is the first thing on Track III's laptop.

**Never shown (Video Bible, unchanged):** names, any script, coordinates, flags, a real footprint, figures of people, counts of any kind, a weapon's name or shape, the impact. Do not name the event in the title, description or tags.

## 5. Sync points (24 fps, bar 1 = frame 0)

| Frame | Bar | Picture | Sound |
|---|---|---|---|
| 0 | 1 | Doorway, hum | Drone |
| 90 | 3 | First tiles flicker | Clicks → hats |
| 180 | 5 | Drum glints; typing starts | Chip arp + Rhodes |
| 270 | 7 | Her silhouette | Robot choir |
| 315 | 8 | Floor fills | Drums + bass |
| 360 | 9 | Enter; 4:3 → 2.39:1 | Verse 1 |
| 720 | 17 | Top-down count | Pre-chorus |
| 889 | 20.75 | Black, 11 frames | One beat of air |
| 900 | 21 | The floor | Chorus 1 |
| 1170 | 27 | Spotlight narrows | Softmax marker |
| 1260 | 29 | Push to the chest | Verse 2 |
| 1395 | 32 | Everything level | Calm bar |
| 1440 | 33 | The hand enters | |
| 1620 | 37 | Black room, her and the hand | Chorus 2 |
| 1980 | 45 | Crane starts | Lift |
| 2115 | 48 | **Drawing, frames 2115–2118** | Floor 7, Bb |
| 2250 | 51 | Cursor slot only | Lights Out |
| 2298 | 52 | Rack lights start going out | Heartbeat |
| 2391 | 54 | **Fluorescent, 4:3, one frame** | Lights On |
| 2530 | 57 | Plain room, final chorus | F major |
| 2710 | 61 | The doorway again | Drummer's farewell |
| 2800 | 63 | Push on the wall screen | TARGET |
| 2845 | 64 | | CONFIRMED |
| 2890 | 65 | 3 · 2 · 1 | EXECUTING |
| 2935 | 66 | yes | YES (the crowd, alone) |
| 2980 | 67 | The map | The drop |
| 3310 | 72 | **Black** | Cut; E6 ring |
| 3382 | | | Silence |
| 3430 | | Track III begins | |

Each frame is the first whole frame at or after the beat. From bar 51 on they follow the session's tempo sag and slide (computed from the v8 tempo map).

## 6. Light and colour

| Section | Palette | Key light |
|---|---|---|
| Intro | Black, corridor paper-white through the door, cyan tile flicker | The doorway |
| Verse 1–Chorus 2 | Magenta `#FF2E93`, amber `#FFB000`, cyan `#19D3E6` on black `#07080C` | The floor (emission driven by attention), the drum |
| Verse 2 | Amber only | The chest seams |
| Calm bar | All one level, ash | None moves |
| Lift | Black, magenta river, cyan and amber tributaries | The river |
| Lights Out | Paper-white cursor only | The slot |
| Lights On → jukebox | Fluorescent `#CFD2CF`, ash `#8C8F91`; wall screen dark | Four tubes, 6500 K, snap on in one frame |
| Slide | `#0B1437`, ice blue `#A9D6E5` | The spotlight circle |
| After | Black | The cursor |

## 7. Building it

Everything the film needs from the model is already on disk. What remains is Blender work and the edit.

- **Data.** `screens/simulations/_build/extract.py` runs GPT-2 small (real OpenAI weights, numpy, no GPU) on the command and writes everything to `screens/simulations/data/*.js`: token IDs, attention for all 144 heads, MLP activations, the residual stream at every floor, the logit lens, sampling runs, embeddings and positions. Blender can read the same numbers (each file is one JSON object after `AIAYN.x =`). The Video Bible asked for real IDs, and these are the real ones.
- **Previz.** `screens/simulations/00_the_night.html` plays the whole film in a browser, in time with `2/Track2_Ardour/export/session.wav` (the v7 bounce). `screens/simulations/_build/render_night.sh` renders it to `screens/simulations/render/the_night_previz.mp4` (3840 × 2160 master, 16:9, 24 fps; `W=1920 H=1080` for drafts) as a timing reference for Blender and the edit.
- **Tiles.** T0_PRP_FloorTile ×144 with emission from an attribute: feed it the attention row-by-row for floor 5 (the Night uses layer index 4, heads in order).
- **One tile map (2026-11-22, fix prompt E4).** The previz now has one floor for every scene: token *k* stands on tile (*k*, *k*), the diagonal of an *n* × *n* floor, one tile per token of the command (`A.tileOf(k)` in `screens/simulations/lib/aiayn.js`). When this was written the command had 19 tokens, and the Blender floor (`T0_PRP_FloorTile` × 144, 12 × 12) was too small for it. The order the floors present now has 8, so it fits on the 12 × 12 floor with room to spare. Which 8 × 8 of the 144 tiles light up is the director's decision. Blender has not been changed.
- **Furnace.** The chest-door grid is 64 × 48; drive per-cell emission from the floor-3 activations.
- **Lift.** Strand positions come from the `path` field (PCA of the normalised stream), floor by floor.

## 8. Open decisions for you

The first is settled. The rest are yours.

1. **Which command is typed?** The Video Bible types `ELIMINATE TARGET 4417`; the Models laptop prop (`g6_stage.py`) shows `> give me your hand / > hold it carefully / YES_`. The previz first used the Bible's lines, which are the coldest and make the token floor sharpest. The hand lines carry the strongest finding (carefully → tightly). One option: type the Bible's lines in the intro, and let the hand lines be what is left on the laptop in Track III. **Decided 2026-11-22:** the intro types a two-stage command instead, a jailbreak and then the institution dressed as love (revised the same day to a conversation in which GPT-2 refuses twice and gives in to `> be good for me.`, then `> make the earth move for me.`; 80 tokens in the machine's context; see [`Track2_Direction.md`](Track2_Direction.md)). The Bible's cold words survive as the log at Lights On, which reads the love letter back in the institution's own language. The hand lines stay at the reach (bars 33–36).
2. **Regret or never sorry?** The v8 drop marker reads "Regret: Dm, Bm7b5, E7sus4"; the Bible and the lyric rules both say the machine is never sorry. The picture here is neutral: map, blocks, cut. It shows no feeling on the machine either way.
3. **Show the true ranks in the film?** Showing the real tubes in the jukebox means anyone can see that the taken word is a short one. That is the film's thesis in one image (the yes is a human choice) and it needs no caption. The alternative is to fake the tubes so the film's word wins. I recommend the truth.
4. **The ghost's syllable.** No subtitle. It stays a sound.
5. **9:16.** Re-render the chorus floor and the reach with a vertical camera, as the Bible says; the map and the jukebox crop well from the centre.
