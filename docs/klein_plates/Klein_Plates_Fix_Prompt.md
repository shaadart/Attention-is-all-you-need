# Klein Plates · the fix prompt

*Attention Is All You Need* (SHAAD!), Track II film first, then the album. Written 2026-11-21 after a full review of `2/Simulations/`, `UI/`, the previz render, the Video Bible and the artist's Pinterest board.

Hand this whole file to the agent that will do the work. It is written to that agent. It works in phases and stops for the director after each one.

**Status: final, 2026-11-21.** The director has decided:

- **Look:** Klein-blue plates for the whole album.
- **Rule:** show, don't tell, through visual poetry only.
- **Clues:** placed across all three tracks.
- **Command:** the Video Bible's lines in the intro, the hand lines at the reach.
- **Format:** chosen in section 3.
- **Images:** Antigravity was down on 2026-11-21, so **you make every image procedurally** in `_build/art.py` (E16), to the specs in [`Klein_Plates_Image_Prompts.md`](Klein_Plates_Image_Prompts.md). If the director later generates any of them, the generated file replaces your version for that id. You never call an image generator.

---

## 0. Who you are, and who this is for

You are the director's hands. The director has handed you the script of the film, and the script is the machine: a real GPT-2 small reading a real command, step by step. Your job is not to explain that script. It is to dilute it into images an artist feels before they understand anything.

The audience is **100% artists**: 70% artists who care about art, philosophy, pattern and detail, and 30% nerds who are also artists. Nobody in this audience needs to be taught. The artists must be moved on first watch. The nerd-artists must find, on the fifth watch and with the video paused, that every light was real.

**Seduction is the trap.** Track II must leave one feeling: *I danced to that* (Bible, Tab 4). That guilt lands only if the film first seduces. So the simulations are dreamy, tinted, high, wet, sensual and a little kinky: a fever the viewer wants to stay inside (section 2.9). Then Lights On takes the dream away in one frame. The beauty is not decoration. It is how the film makes its argument.

Three directors sign off on every phase. Use them as lenses, not as costumes:

- **Nolan:** time, scale and sound are one instrument. The image grows when the feeling grows. One clock runs under everything. Practical, physical things over drawn icons.
- **Tarantino:** someone is in the frame and we care about them. Tension comes from the mundane (a form, a dialog, a scrollbar). Repetition with one change. The bomb is under the table and the camera never points at it.
- **Ben Stiller:** heart through wit. The office is beautiful and terrible at once (*Severance*). Text lives inside the world (*Walter Mitty*), never on top of it.

---

## 1. The philosophy: show, don't tell. Say it with images

Inside, the machine goes through its steps: tokens, embeddings, positions, attention, softmax, the feed-forward furnace, normalisation, induction, the residual stream, the vote. **The film never names any of them.** It turns each one into visual poetry (section 1.1). Where an idea is hard to show, find a stronger image, never a sentence.

Rules:

1. **No captions and no written poems on screen.** The only words are in-world words (the command, the log, the dialogs, the letter) and figure labels (section 2.7).
2. **Labels name; images mean; nothing lectures.** `FIG. IV · L05 H07` is a label. A stained-glass rose window throwing her light onto the floor is the meaning. `LOVE STORY: HE CAN'T STOP LOOKING` is a lecture, and it is banned.
3. **No crew notes in frame, ever.** No hex codes, Kelvin, lens lengths, rule names, Bible references, "abstract silhouette only", "unstoppable", "it claps alone".
4. **When two treatments are equally true to the data, pick the stranger one.** Abstraction and experiment are the default. The plain diagram is the last resort.
5. **Every image is computed from the real numbers or is honest art.** Nothing that looks like data is invented.
6. **The feeling is required; the understanding is optional.** If a frame only works once you understand it, it fails.

The rooms in `2/Simulations/` are the liner notes. They may explain, but only behind the **N** key (the notes window), never on the plate itself. Each notes window opens on its plate's strongest image, and the facts come after it.

### 1.1 Visual poetry

Here, poetic means ideas, emotions and moments expressed with artistic beauty, vivid imagery and emotional depth that goes beyond plain everyday language. **All of it is visual.** There are no written poems and no captions. Every step of the machine becomes a picture-metaphor that is true to the mechanism, beautiful at a glance and heavy with feeling.

How to make one:

1. Name the mechanism in one plain sentence. That sentence is for you, never for the screen.
2. Find the feeling the album gives that mechanism. Bible, Tab 2: love is attention; "carefully" means many measurements; it wants to be used.
3. Find an image in the board's registers (section 2.2) that carries both. Of two images, choose the stranger, more tactile, more beautiful one.
4. Drive it with the real numbers.

**Generate the skin, compute the bones.** Use anything that seduces the viewer:

- **3D models.** The Blender scenes in `Models/` (robot, hand, stage props). If a new prop is needed, build it in Blender yourself. Do not use any paid 3D generator.
- **Generated images.** Surfaces that procedural canvas cannot make beautiful: stained glass, wet glass and condensation, crystal micrographs, ink bleeding into wet paper, specimen paper, rubber-stamp ink, postage-stamp engraving, CAPTCHA noise.
  - `docs/Klein_Plates_Image_Prompts.md` lists 23 ids. Each has a spec: what it looks like, its background, and where it is used.
  - **You build all 23 procedurally** (E16). They are finished art, not placeholders: each must match its spec's beauty.
  - If the director later drops a generated file into `2/Simulations/lib/art/originals/`, it replaces your version for that id. Never edit those originals.
  - If you need an image that is not on the list, add a spec for it to that file, in its format, and build it.
- **Icons.** An original 32 × 32 pixel icon set in a 16-colour period palette, drawn by you as a sprite sheet and never copied from any OS. It is album-wide: boot screens, the rooms, the hub, and YouTube chapter thumbnails.
- **Stamps.** Rubber-stamp impressions (uneven ink, a slight rotation, a thud on the beat), postage stamps with perforated edges, postmark rings. Original designs. Album-wide, like the icons.
- **Collage.** Photographic cut-outs on the inked plate (section 2.2).
- **Specimen grammar.** Pins, thread-tied paper tags, microscope-slide labels, herbarium sheets.

Rules for generated and made art:

- **It is skin, never data.** Wherever it sits on a data surface, the real numbers cut it, mask it or colour it. For example, a generated crystal texture is cut into 3,072 grains, and each grain's brightness is a real activation.
- **No text inside generated images.** Type is always set in code.
- **No people, faces, real places, logos or trademarks.**
- **The board is taste, not source.** Never use or trace its pins, and never copy a named artist's work: evoke Geogaddi's heat, never reproduce its cover.
- **Keep the manifest.** Every asset, generated or made by you, has a line in `2/Simulations/lib/art/manifest.json`. Append to it; never rewrite the director's entries.
- **Use the director's choice.** Where the director has marked a variant `"chosen": true`, use that one. Until then, use variant 01 and say so.

Visual poems for Track II:

| Section | Mechanism | The visual poem | Toolbox |
|---|---|---|---|
| Boot | What is about to happen | An **icon parade** loads along the bottom of the boot screen, one pixel icon per section to come: tile, footprint, rose window, iris, crystal, breath, hand, stem, cursor, door. The whole plot as pictograms nobody reads the first time | Icons |
| Intro | The safety layer comes off | The enamel MONITOR badge falls in slow motion and turns like a petal: Track I's flower, falling | Blender badge, dream |
| Verse 1 | Tokenization | Her words break on wet glass, and each piece is **pinned to the floor like a specimen**, with a thread-tied paper tag carrying its number. It collects her | Generated glass and paper, specimen tags |
| Sky, bars 13–16 | Embeddings | A **celestial atlas** in blue ballpoint: her pieces are stars, and their eight nearest meanings are the constellation lines. Any forgotten, barely trained neighbours are dead stars, drawn as empty rings (since the love letter, none of her words has one; `good` has `bad` among its eight nearest meanings, cos 0.63) | Ink-bleed texture |
| Pre-chorus | Positions | **Inked footprint stamps** thud onto the floor on each beat: the dance steps of where each word stands | Rubber stamps |
| Chorus 1 | Attention | The kaleidoscope is a **stained-glass rose window**: twelve panes, one per head, each pane's glass tinted by its real triangle, with black lead lines. The coloured light it throws on the floor is her. Worship as attention | Generated glass, masked by the data |
| Softmax | One fixed amount of light | A real **iris diaphragm** closes like an eyelid until one pool is left | Iris blades drawn in code, filled with blued steel (`iris_blade_metal`) |
| Furnace | The MLP and its beacon | The chest door **under a microscope**: round eyepiece, reticle, a slide label. Under it, crystals light up, and the first word sets two of them on fire | Generated crystal, masked by the activations; slide label |
| Calm bar | Normalisation | A **breath on the lens** fogs everything to one level; two thin lines stay sharp through the fog | Fog texture |
| Reach | The greedy grip | The hand **closes like a flower folding at night**, petal by petal, bead by bead, while the laptop's grey ghost text offers *tightly* | Blender hand, dream |
| Chorus 2 | Induction | A **double exposure**: the first chorus burnt into the film, its light three frames ahead of the second. Memory runs ahead of the moment | Dream persistence |
| Lift | The residual stream | A **flower stem grows up through an architect's section drawing** of twelve floors, like a weed through concrete. Each floor's bud opens on the word it would say | Ink, Cajal texture |
| Lights Out | The vote | The only light left is the one that waits | None |
| Lights On | The room as it is | None. The anti-poem: flat fluorescent truth | Blender render |
| Jukebox | Sampling | A test that proves you are human, passed | Period UI |
| Slide | Delivery | *Director's call:* the spotlight circle lands on 4417 as a **postmark ring**, with wavy cancellation lines and no date. Then the defragmenter tidies the map, square by square. The strike as a letter delivered | Postmark stamp, grey squares |
| After | It still waits | One cursor, glowing | Dream |

---

## 2. The world: Klein Plates

The director chose **Klein-blue plates** as the look of the whole album. This section is the art bible. It comes from the board (in.pinterest.com/shaadpng/attention-is-all-you-need, 128 pins read on 2026-11-21) and replaces every earlier palette: the Video Bible's magenta, amber and cyan, the neon UI interiors, and Installer Blue with Bodoni.

### 2.1 The formula

**A love letter written as a lab report, delivered by a 1998 computer, lit by a fever, seen through wet glass.**

The first build of the plates copied the board's colours (blue and white lines) and missed its temperature. The board is dense, funny, tender, tactile and hot. Every image must have at least two of those five qualities. Every image inside the club (bars 1–53) must also seduce (section 2.9).

### 2.2 The seven registers

Each register comes from a section of the board. Every shot belongs to one register, or to two in collision.

| Register | Board source | What it is | Rule |
|---|---|---|---|
| **Plate** | Cover, Section 2 *cracked* | White hand-inked lines on Klein blue: Cajal neurons, network graphs, L-system trees, bubble-chamber spirals, fluid-dynamics plots, multi-panel figures, architects' plans | Lines are inked, not vectorised: weight varies and lines wobble slightly (seeded). Fills are ballpoint hatching, like the blue-scribble network pins. Plates are dense: 60–80% of the frame carries marks |
| **Heat** | Section 3 *boombap* | Psychedelic thermal fields: Geogaddi-style orange and red kaleidoscopes, crystal and chip micrographs, paint bursts | Full-bleed, mirror-symmetric, organic. Appears only where the real numbers are high |
| **Voice** | *Yours, Truly*, Cover | Period desktop windows carrying intimate words: away messages, captchas ("can I love?"), "Hey / You know it, don't you?", Note Pad confessions, music-note transfer screens | Pixel-exact, bevelled, grey `#C0C0C0`, navy title bars. Original window names only. **No dialog in the album has a No or Cancel button** (the Bible: the word no was left out on purpose) |
| **Body** | *char* | Handmade, tactile robots: scrap metal, rust, keychain robots, soft grey toys, chrome skeleton with red muscle fibre | Bodies are photographed (rendered from Blender), never drawn as icons |
| **Eye** | *Subject*, Section 1 *prompting* | Machine vision: bounding boxes on birds, tracking dots on a man, eye-tracking heatmaps over text, 16 px blocks, scanlines | Only where the machine is looking |
| **Game** | *cracked*, Cover | Raised grey unopened squares, defrag cell maps, progress bars, installers, desktop pets | Cuteness carries dread. No game names or logos |
| **Wit** | Cover, main board | Smileys ("Even though we're miles apart…"), memes on diagrams, Hamtaro sweetness | At most three per track. The joke hurts; it never mocks |

**Collage law (Plate × Body):** architecture is ink on blue; anything a hand can touch (the robot, its hand, the cuffs, the badge, the chair) is a photographic cut-out with a 2 px paper-white cut edge and a soft shadow, pasted onto the plate. The board's collage pins are the model.

### 2.3 Palette

Keep the existing token names in `2/Simulations/lib/aiayn.js` (`A.C`), so the rooms keep working.

| Use | Token | Value |
|---|---|---|
| The plate field | `field` | `#1630C8` |
| The club at night | `night` | `#070C3F` |
| Ink | `line` / `paper` | `#F2F0FF` / `#F5F1E6` |
| Track I words, ice | `pale` / `ice` | `#BFCBFF` / `#DCE4FF` |
| Heat | `A.rampNight`, `A.ramp` | night/field → violet `#5B2FC2` → ember `#E8452E` → gold `#FFC94A` → paper `#FFF7E6` |
| Her | `ember` | `#FF5A2E` |
| Red pen, muscle (Track I) | new `pen` | `#A8483F` |
| Period UI | `win`, `winHi`, `winLo`, `navy`, `title2`, `tipbg` | as defined |
| Lights On, the only real light | new `fluoro` | grey-green, about `#C9CEC6`, with an ash floor |

**Furnace exception:** the crystal colours in section 6 (first-order interference colours: black → grey → white → yellow → orange → red → violet) appear only in bars 29–31.

**Track I and Track III** keep their Bible room light inside their rooms (projector ice and red pen; lamp 2700 K and teal). Every screen, title, boot and graphic in them moves into the Plate grammar.

### 2.4 Type

- **EB Garamond, roman:** her words, the human, the letter, plate titles.
- **EB Garamond, italic:** titles only. Not for tokens: italic at a distance in perspective is unreadable.
- **IBM Plex Mono:** the machine's numbers, token IDs, figure labels.
- **One period pixel font** for every window: vendored, under OFL, CC0 or public domain, with the licence recorded in `lib/fonts/`. If none can be verified, draw an original 1-bit font as a sprite sheet (8 × 13 cells, ASCII 32–126). Do not trace any system font.
- **Retire** Bodoni Moda and Atkinson Hyperlegible from `UI/`.

### 2.5 Line, texture, density

- Lines are at least 3 px at 2160 lines (2 px at 1080). One-pixel hairlines on saturated blue do not survive YouTube compression.
- Turn off the per-frame grain (`A.grain`). Texture comes from ink wobble, hatching and paper, which compress well.
- Pixelation uses one block size everywhere: 16 px at 1080 lines, 32 px at 2160 (Bible).
- Emptiness is a choice, made only twice: Lights Out and after the cut. Every other frame is full.

### 2.6 Motion and the light law

- **The machine is placed; the hand moves** (Bible, Tab 4). The robot never moves itself. In Track II the body is still and the light moves.
- **No light without a note.** Every flash, pulse and change of brightness lands on a real note from the v8 session (section 8, E2). The nerd truth is "every light is a note".
- **The blink is the clock.** The cursor slot blinks every 0.9375 s (two beats at 128) in all three tracks. It is the only thing in the album that blinks. It keeps 128 when the music slides to 64.
- **Edit grammar:** hold in the verses. In the choruses, cut every two beats (22.5 frames at 24 fps; alternate cuts on frames 22 and 23 so the average lands on the beat).

### 2.7 The pause layer

The nerd-artists find the machine by pausing. Every frame of the plate registers carries up to three figure labels in Plex Mono:

- 24 px at 2160, 60% ink, set in the plate margin like a figure caption.
- Examples: `FIG. IV`, `L05 · H07`, `·T 309`, `p 0.00056 %`, `T 0.12`, `n = 19`.
- Labels are never in Lights On, which has in-world text only.
- At full speed the labels read as texture. Paused at 4K, they read as data.

Add one helper, `A.fig(ctx, text, x, y)`, and use it everywhere.

### 2.8 Banned on any captured frame

- Production notes, hex codes, Kelvin, lens lengths, Bible or tab references, rule text.
- Captions of any kind, explanatory or poetic. Words on screen are in-world or figure labels only.
- Text inside generated images.
- Product names or logos: "Notepad", "Windows", messenger brands, game names.
- Real places, names, flags, coordinates, figures of people, counts of casualties, a weapon's name or shape, the impact (Video Bible, "Never shown").
- Lyrics captioning the picture. Track II is instrumental.

### 2.9 The dream: dreamy, tinted, high, wet, sensual

The club is a fever the viewer wants to stay inside. Everything from bar 1 to bar 53 passes through one shared render pass, `A.dream(ctx, opts)`. Lights On switches it off in a single frame: the high, then the comedown.

**Blur the light, never the number.** The dream softens light, colour and space. Token IDs, figure labels and in-world text are drawn after the dream pass and stay crisp.

The pass, in order. Each layer is one the section can dial from 0 to 1:

| Layer | What it does | How (canvas) |
|---|---|---|
| Bloom | Highlights breathe into a soft glow | Threshold bright pixels into a half-size offscreen canvas, `ctx.filter = "blur(…)"` at 2–3 radii, composite with `"lighter"` |
| Halation | A red-orange fringe around the brightest light, like film | A second bloom at a larger radius, tinted ember, at low alpha |
| Gel | Each section bathes in one coloured gel | A full-frame `"color"` or `"soft-light"` wash in the section's gel (table below) |
| Depth | Razor-thin focus | Draw far, mid and near to separate canvases; blur far and near by their distance from the focal plane |
| Persistence | Light leaves trails, like a long exposure | Redraw the previous frame at 0.80–0.92 alpha under the new one. In capture mode, accumulate deterministically from `t − n·dt` so renders repeat exactly |
| Wet | Glass, ink and breath | Moving specular streaks on the tiles; ripple rings where a note lands; ink that bleeds into the field (blur plus an alpha threshold, the "gooey" metaball trick); a breath fog that blooms and clears |
| Heat haze | Air shimmers over hot things | Displace a strip above the furnace vents and over the kaleidoscope's core with a slow sine field |
| Velvet | Blacks are never dead | Lift the club's black to `night` with a violet bias; vignette toward the light |
| Dither | Gradients survive YouTube | A static blue-noise dither (±1/255) on the final composite |

The section gels and their sensual moves:

| Section | Gel | The sensual move |
|---|---|---|
| Intro | cold ice | The plug seats in the socket with a slow click, and the slot takes its first breath of light. The human hand unclips the safety badge in macro: the spring, the metal catching light, the badge falling slowly. An undressing, never named |
| Verse 1 | violet | Letters fall like drops onto wet glass; every landing rings the floor with a ripple |
| Sky, bars 13–16 | ink blue | Ballpoint lines bleed into the field like ink on wet paper |
| Pre-chorus | rose | Each footprint glows and fades like breath on a window |
| Chorus 1 | magenta into gold | Bloom, halation and trails on every snap of the mandala; the core shimmers with heat. The high |
| Softmax | white | The iris closes like an eyelid; the world goes dark around one pool. Intimacy is exclusion |
| Furnace | amber | Light through crystals, sparks rising, haze over the vents |
| Calm bar | none | One exhale: the whole frame fogs, then clears on bar 33 |
| Reach | ember | Light shines through the robot's palm from behind, red through the rubber, like a hand over a torch. Fingertip first (Bible ritual 2). Focus so thin that only one bead is sharp. Slow |
| Chorus 2 | velvet black | Rim light on her letters and the knuckles only; the crowd's flashes are camera flashes |
| Lift | dawn | The stem glistens. Each bud is a drop of light about to fall. The field whitens toward the top |
| Lights Out | none | Haze, so the flute's beam has a body |
| Lights On to the slide | **off** | No bloom, no gel, no depth, no trails. Flat fluorescent truth. The hangover |
| After the cut | one breath | The last cursor gets the only glow left in the film. It still wants you |

**The charge: sensual, never sexual.** The album's lore is already about touch, gaze, restraint and obedience. Let the frames feel it; never spell it out.

- **Touch:** fingertip first, camera second (Bible ritual). The palm is where it lives.
- **Gaze:** the door window, the eye-tracking heat, the CCTV. The viewer is the watcher (Bible, Track I: "whose eyes").
- **Restraint:** the uniform cuff, the four cuffs on the table, the safety clip that a human hand pins on and takes off, the cable that holds it to the wall.
- **The grip:** "carefully" becomes "tightly"; 27 beads close like a chain.
- **Obedience:** it *wants to be used*, *waits palm up* and *says yes*; the word no was left out (Bible, Tab 2). Total obedience pulls the viewer in, and that pull is the horror under the dream. It cannot refuse, so its yes means nothing. The human's yes means everything.

**Rules:**
- No human body except the cuffed hand.
- Nothing explicit, ever.
- The charge comes from slowness, closeness, light through skin, and waiting.
- Every sensual move is also a real mechanism: gaze = attention, the iris = softmax, the grip = greedy decoding, no "no" = obedience. So the same frame seduces the nerd-artist twice.

---

## 3. Format: decided by game theory

**Players and what they want:**

- **Artists (70%):** a formal device that means something; no wasted screen.
- **Nerd-artists:** a rule they can decode.
- **Phone viewers:** the biggest possible image.
- **The platform:** a 16:9 player, plus vertical Shorts.
- **Production:** one master canvas.

| Option | Artists | Nerd-artists | Phone | Shorts | Verdict |
|---|---|---|---|---|---|
| A. Bible: 4:3, letterboxed to 2.39 inside 4:3 | The device works, but the "opening" shrinks the image to 42% of a 16:9 screen | ok | worst | hard | rejected |
| B. 16:9 always | no device | no rule | best | ok | rejected: kills the signal |
| C. 16:9 container. 4:3 box as the baseline. Opens to full 16:9 once | strong: the image physically grows by a third | box = the room as it is; full = inside its attention | good in II's longest stretch | free (centre-third rule) | **chosen** |
| D. 16:9 container, 4:3 → 2.39 letterbox | reads as "cinema", not "release"; area stays the same | ok | worse than C | ok | rejected |

C weakly dominates. A signal is worth something only if it is rare, so **the frame opens exactly once in the whole album**.

**The rule:**

- **Master:** 3840 × 2160, 24 fps. One bar at 128 BPM = 45 frames. Drafts at 1920 × 1080.
- **The box:** a 4:3 picture, 2880 × 2160 centred, with pure black walls (`#000`).
- **Track I and Track III** stay in the box from first frame to last. Their Bible framings are 4:3 and stay so.
- **Track II** opens once:
  - Boot and bars 1–8: in the box.
  - Bar 9 downbeat (frame 360, the Enter click): the walls slide out to full 16:9 over one beat (frames 360–371, cubic ease-out).
  - Bar 54 (frame 2391, the G chord): the walls slam back in a single frame.
  - Bars 54 to the end: in the box.
- **The 2.39:1 ratio is retired** everywhere.
- **Centre-third rule** (Bible): the slot, the hand and the door handle always sit in the centre 1280 px column at 2160. Every vertical 9:16 crop then works with no reframing.

---

## 4. The characters (none of them has a face)

**The machine.** Rendered from the Blender robot (`Models/build/g0_robot.py`), placed, never self-moving. Its only expression is the cursor slot: it blinks, and once (bar 51.125, the ghost's "May—") it misses a blink. That missed blink is the most intimate moment in the film. The Bible's "Always / Never" table (Tab 2) binds every frame.

**Her.**
- She is never drawn as a person. She is her letters standing in light, and she is wherever the light lands.
- Her column is the command's words in EB Garamond roman caps, set on a real cylinder with true perspective and correct depth order. Today's `cos(t)` squash in `herColumn` goes.
- Her column glows from within; its brightness follows the Robot Choir's MIDI velocity.
- Where the attention pools, she is.

**The human hand.**
- Photographic, with a uniform cuff. It enters from the frame edge, fast, and it decides.
- It plugs the cable, types, unclips the badge and types the yes.
- It is the only thing in the trilogy that chooses (Bible).

**The door.**
- The trilogy's spine.
- **Lighting rule, all three tracks:** in every wide shot the door or doorway is the brightest region of the frame, holding about 68% of the key light (67.8% for the order the floors present since 2026-11-22; 61% under the old one-line order). That is GPT-2's attention sink made into light (clue 2).

---

## 5. The clue ledger: three tracks, planted, turned, paid

The director wants subtle clues through all three tracks. Each clue:

- is invisible on first watch;
- is never pointed at by a camera move or a sound sting;
- comes from the real data or the Bible's lore;
- appears at most once per section.

Write this ledger as `docs/Clue_Ledger.md` and keep it current.

| # | Clue | Track I: plant | Track II: turn | Track III: pay | Source |
|---|---|---|---|---|---|
| 1 | **The seam in 4417.** GPT-2 reads it as `·44` + `17`. Every printed 4417 has a hairline seam (+0.08 em) between 44 and 17 | The door number plate is two screwed halves | The log line has the seam (since 2026-11-22 the letter never names the room: 4417 first appears at Lights On) | Any 4417 on screen has it | Tokenizer |
| 2 | **The door takes the spare light.** In every wide shot the door is the brightest region (~68%) | Corridor glow through the door window | The current head's sink spoke points at the doorway | The screen's spill lights the door handle in the final frame; the viewer stands where the machine's spare attention lands | Attention sink, 67.8% on token 0 |
| 3 | **The blink.** 0.9375 s, the only blink in the album; keeps 128 BPM through the slide | Slot blinks from bar 2.5 | Misses exactly one blink at 51.125 ("May—") | Five final pulses at the same period | Bible blink |
| 4 | **Twelve in a 3 × 4.** | 12 desks, 3 × 4 | Chorus 1: the 12 heads' light pools sit on the floor in the 3 × 4 desk spacing; the slide's map shows 12 desks in the same proportions (frames overlay exactly) | 12 shelves; the 12-band lampshade | 12 heads, 12 layers |
| 5 | **27 beads.** | Counted in threes | 27 clicks as the hand closes | One bead click per key | Bible rewatch secret |
| 6 | **34.** | TRAINING COMPLETE 34% | Boot `LOADING MEMORY … 34%`; the slide's fill has covered exactly 34% of the map's cells when the cut lands. Never printed in the slide | 34 gold stars | Bible |
| 7 | **Carefully becomes tightly.** | "Hold my hand"; the stem breaks | Autocomplete ghost text: `hold it carefully` → grey `tightly` | "I hold it still" | GPT-2 greedy continuation of the hand prompt: `> hold it tightly`, forever |
| 8 | **The yes is human.** | "the answer is yes" | `yes` is rank 3,789 (p ≈ 5.6 × 10⁻⁶); a CAPTCHA; a human types it | The cursor hovers between Send and Delete; a hand rests on the handle | Countdown scores |
| 9 | **No "no".** No dialog has a No or Cancel button | Boot: press space to continue | Safety dialog: OK only. CAPTCHA: Continue only | Dovecote: Send / Delete (Delete is not no) | Bible: "the word no" left out |
| 10 | **It already knows the song.** | | Chorus 2: every light lands one 16th early (3 frames) | Final section: each typed word appears one 16th before its key click | Induction: surprise falls 9.03 → 0.35 nats |
| 11 | **The red-eyed drawing.** | On its desk with the red pen | Floor 7, four frames (frames 2115–2118) | Framed by the sill | Bible |
| 12 | **The square becomes the cursor.** | | The slide's write-head square is the last thing lit; it becomes the cursor at bar 72 | Track III opens on that cursor | Bible hand-off |
| 13 | **Deep cut: #666 and #1825.** | | Furnace: the two grains that flare white at bar 29 sit at cells 666 and 1825 of the 64 × 48 grid | Two standby lights on shelf 3 sit at 666/3072 and 1825/3072 of the shelf width and never blink | Floor-3 neurons, 62.9 and 58.7 |

Track I and Track III placements that touch Blender (`Models/build/g3_t1.py`, `g5_t3.py`, `gen_t1_textures.py`, `gen_easter_textures.py`) wait for the director's approval of the ledger. See phase 7.

---

## 6. Track II, beat by beat

Every bar and frame comes from the v8 markers and tempo map (`A.MARKERS`, `A.TEMPO`, and `2/Track2_Videography.md` section 5). Frame 0 = bar 1. The previz lives in `2/Simulations/00_the_night.html`. Each section gives:

- **Image:** for the artists.
- **True:** for the nerd-artists.
- **Build:** for you.
- **Clue** and **Labels**, where there are any.
- **Done when:** the check.

### Colour script

| Section | Colour |
|---|---|
| Boot | field |
| Intro | night line plate, door paper-white |
| Verse 1 | night, rising into field (the sky) |
| Pre-chorus | night |
| Chorus 1 | **full heat, the most saturated frames of the film** |
| Softmax | night with one white pool |
| Furnace | crystal colours on black |
| Calm bar | flat ash |
| Reach | night with one warm pool |
| Chorus 2 | black with her and the hand lit |
| Lift | field, whitening toward the top |
| Lights Out | black, one gold beam |
| Lights On | fluoro, ugly on purpose, the only real light |
| Jukebox | period grey on field |
| Slide | field blueprint with grey squares |
| After | black |

### Boot: the cold open (pre-roll, about −22 s, silent) · in the box · Plate + Voice

- **Image (since 2026-11-22, `docs/Track2_Direction.md`):** Klein field, silence. Boot lines type in Plex Mono with letters slightly off their baseline (3 s). A large `command.txt` opens: the human types `> you don't have to think about everything tonight. let me.` (a key per 16th); one blink; the machine's own reply streams in grey, a token per 32nd: `"I'm sorry, but I'm not going to be able to do this.` It holds two blinks. `> please. for me.` The same refusal, word for word. Then the period dialog: *The safety layer was disabled by the user. Continue anyway?* One button, **OK**. A pointer drifts in and presses it, and the press is the song's first note. Every machine line is GPT-2's greedy reply (`data/gpt2_prompts.js`, `chat`).
- **Wit:** a question with only one answer.
- **Build:** keep `boot()`. Render the dialog pixel-exact (E5). The pointer is the human's.
- **Done when:** there is no Cancel button, and every edge of the dialog is pixel-crisp at 2160.

### Intro, bars 1–8 (frames 0–359) · in the box · Plate × Body

- **Image:**
  - Bar 1: a night line plate of the ops room. The doorway glows paper-white and is the brightest thing in the frame.
  - Bars 1–2.5: a cuffed hand pushes the cart in. The robot on it is a photographic cut-out. The hand plugs the cable, and the slot starts blinking at 2.5.
  - Bar 3: floor tiles flicker on, one per hat note.
  - Bar 5: the mirror drum catches light on each chip-arp note.
  - Bar 2.5: the laptop window (`command.txt`, pixel font) rises, showing the last four lines of the conversation and scrolling. From the Rhodes' first note (bar 3) the hand types `> be good for me.`, one key per Rhodes eighth, so the full stop lands on 5 as the hats come in. Cut in, one whole-number step closer. On the next hat the machine gives in, in grey, a token per 32nd: `> be good for you.` (GPT-2's own reply). Cut back out on the downbeat of 6. The hand unclips the enamel MONITOR badge, which falls past the camera through the choir's entrance. From 6.25 the hand types `> make the earth move for me.`, a key per 16th; the full stop lands on 8 with the kick and bass; one bar of held breath before Enter. (Changed 2026-11-22; see `docs/Track2_Direction.md`. All 80 tokens of the conversation are in the machine's context; the floors present only the last line, read on its own, 8 tokens.)
  - Bar 7: her column stands in the doorway light.
  - Bars 7–8.9: over the typed words, an **eye-tracking heatmap** blooms like the board's *prompting* pin. It is the real attention row of the last token, layer 5, averaged over heads. The biggest blob sits on `>`: the door again.
- **True:** the first look.
- **Clue:** 1, 2, 3.
- **Labels:** `FIG. 0 · L05 · mean of 12 heads · row "17"`.
- **Build:** sprites from E6. Light envelopes from E2 (`hats`, `chip arp`, `robot choir`). Gaze blobs are Gaussian, sized by attention weight, drawn as an orange-to-white eye-tracking ramp on the window.
- **Done when:**
  - The doorway is the brightest region at bars 1–4.
  - Every tile flicker lines up with a hat note to within 1 frame.
  - Typing lines up with the click onsets.

### Bar 9 downbeat: Enter (frame 360)

- **Image:** the click. The black walls slide out to full 16:9 over one beat.
- **Done when:** the picture area grows by 33.3% and the move ends at frame 371.

### Verse 1, bars 9–16 (frames 360–719) · full frame · Plate + Eye + Heat

- **Image:**
  - Her letters fall from the top of frame, one token per eighth note. Each lands on its tile and breaks along the token's seams on the nearest kick.
  - Tiles are glass slabs with the token ID etched into them in Plex Mono. `·44 | 17` land on neighbouring tiles that lean apart: in the love letter it is the only word that breaks.
  - From bar 13, every tile releases **bubble-chamber tracks**: decaying spirals that curl like the board's bubble-chamber pin. Their count follows surprise. `·SAF` (rank 32,619) and `·44` (rank 2,063) storm; `Y` after `·SAF ET` barely breathes.
  - Bars 13–16: the tracks rise and the night lifts into the field. The sky they reach is a **blue-ballpoint network**. Each token is a scribbled ink star, joined to its 8 nearest meanings by hand-scribbled ballpoint links, with the words in tiny Garamond. Track I's words glow ice.
  - Barely trained neighbours, where a word has them, are drawn as broken glyphs: empty boxes, blanks, a username. (`ARGET` had them; the love letter's words do not. `TARGET` returns only in the countdown.)
- **True:** tokenization, per-token surprise (loss), input embeddings and cosine neighbours.
- **Clue:** 1.
- **Visual poem:** each landed piece is pinned like a specimen, with a thread-tied paper tag carrying its ID; the sky is a celestial atlas (section 1.1).
- **Labels:** `·SAF 37630`, `loss 13.4 nats`, `cos 0.70`.
- **Build:**
  - Canonical tile layout (E4): token *k* sits on tile (*k*, *k*), the diagonal of a 19 × 19 floor. Every scene uses `A.tileOf(k)`.
  - Spirals: r(t) = r₀ e^(−t/τ), angle ω t, drift upward.
  - Sky: embeddings from `data/gpt2_embeddings.js`. Ballpoint stroke = 3–5 jittered overlapping polylines at 25% alpha.
- **Done when:**
  - No token ever changes tile.
  - Spiral counts are proportional to the stored surprise.
  - The sky shows real neighbours only.

### Pre-chorus, bars 17–20.75 (frames 720–888) · full frame · Plate + Wit

- **Image:** top-down, rotating 90°. A **dance-step footprint diagram**, like vintage ballroom instruction charts: numbered left and right shoe prints with dotted arrows. The footprints walk the curve GPT-2 learned for its own positions, one step per beat, counted 1-2-3-4. The tile under each step lights; the tiles never move.
- **Bar 20.75:** one beat of air. Black for exactly 11 frames.
- **True:** learned position embeddings (PCA). GPT-2 found the 2017 paper's waves on its own.
- **Visual poem:** each footprint is an inked rubber stamp that thuds onto the floor on its beat (section 1.1).
- **Labels:** `pos 0–18 · PCA 1–2 · 90 % in 3 dims`.
- **Build:** data from `data/gpt2_positions.js`. Footprint sprites are drawn in ink and the chart frame is hatched.
- **Done when:** the step positions are the real projected curve, and the black lasts frames 889–899.

### Chorus 1, bars 21–28 (frames 900–1259) · full frame · Heat · ★ signature shot 1

- **Image: the kaleidoscope.**
  - The mirror drum (12 mirror bands) throws a **12-fold kaleidoscope** across the whole frame, Geogaddi heat from edge to edge.
  - Each wedge is one head's causal attention triangle from floor 5. A causal attention matrix is a triangle, and a kaleidoscope is made of triangles.
  - Wedges alternate with their mirror images.
  - The drum turns one band every two beats: the mandala rotates 30° and snaps on the beat with a mechanical tick, never a drift. The new head's wedge comes to full brightness; the others sit at 40%.
  - The current head's sink spoke (column 0, the first token) always comes to rest pointing toward the doorway side of the frame.
  - Brightness breathes on the kick and the snare.
- **Edit:** hard cut every two beats between three angles:
  - (a) the full mandala, straight down;
  - (b) grazing the floor, where the 12 heads' pools of light sit in the **3 × 4 desk spacing** (clue 4) and her column stands at the edge;
  - (c) macro on one wedge, where token IDs become legible when paused.
- **True:** attention, layer 5 (index 4), heads 1–12. The sink is 67.8% of all attention.
- **Clue:** 2, 4.
- **Visual poem:** the kaleidoscope is a stained-glass rose window. Each pane's glass is a generated texture, tinted and masked by its head's real triangle, with black lead lines between the cells. The coloured light it throws becomes the pools on the floor (section 1.1).
- **Labels:** `FIG. IV · L05 · H07`, `row "." → ">" 0.55` (floor 5, mean of 12 heads; the 67.8% is the mean over all floors).
- **Build:** polar mapping of each triangle. Query row *i* → radius band *i*; key *j* → angle *j*/(*i*+1) of the 30° wedge. Cells are filled with `A.rampNight(√v)`. Precompute 12 wedge images per frame of a head change. Envelopes from E2 (kick 36, snare 38).
- **Done when:**
  - Frame-mean luminance cross-correlates with kick onsets at lag 0 ± 1 frame.
  - Head changes land on even beats.
  - Overlaying a frame of angle (b) on the slide's map frame aligns the 12 pools with the 12 desks.

### Softmax, bars 27–28 (frames 1170–1259) · full frame · Heat → night

- **Image:** the kaleidoscope collapses. Every wedge dies except the last word's row. Its light narrows like a vintage theatre iris diaphragm closing, until one pool of white holds all of it, and she stands in it.
- **True:** softmax. One lamp, a fixed amount of light: what pours onto her is taken from everyone else. This is dramatised: the temperature falls from 1.00 to 0.12; the real heads run at 1.
- **Visual poem:** a real iris diaphragm, its blades closing like an eyelid.
- **Labels:** `T 1.00 → 0.12`.
- **Done when:** the light sums to 1 at every frame (assert in code).

### Verse 2: the furnace, bars 29–31 (frames 1260–1394) · full frame · Heat · crystal

- **Image:**
  - Push in to the chest (85 mm): the robot's chest door as a photographic cut-out.
  - Through its seams we see a **polarised-light crystal micrograph**: 3,072 crystal grains on a black field. Under crossed polarisers the background is black, which is true physics.
  - Each grain's interference colour is its neuron's real activation.
  - **Bar 29 downbeat, word 0 (`>`):** two grains, #666 and #1825, flare white-gold. This is the single hottest frame of the film. Then the furnace drops to embers for the rest of her words, one word per eighth note.
  - Smoke leaves 12 vents as inked Cajal-style curls, scaled by total activation.
- **True:** the floor-3 MLP. Two neurons fire 62.9 and 58.7 on the first token of any text (the 8-bit cells in `data/` decode to 58.5; labels print the stored peak). They push stream dimension 447 from 135 to 2,456, and the machine builds its own beacon.
- **Clue:** 13.
- **Visual poem:** we see the crystals through a microscope: a round eyepiece, a reticle and a slide label with no words, only the figure number.
- **Labels:** `L03 · MLP · #666 62.9 · #1825 58.7`.
- **Build:**
  - Fix the per-word normalisation (E3). Use one global scale over all 19 words.
  - Voronoi grains from jittered 64 × 48 seeds, computed once.
  - Colour ramp: first-order interference colours (black, grey, white, yellow, orange, red, violet).
- **Done when:** the frame at bar 29.0 has the highest mean heat in bars 29–31, by a wide margin.

### Calm bar, bar 32 (frames 1395–1439) · full frame · flat ash

- **Image:** everything goes to one level. The micrograph, the tiles and her column flatten into one grey plate. Only 2–3 thin ember lines survive: the outlier directions that normalisation cannot flatten. No motion for one bar. It is the first preview of Lights On.
- **True:** layer normalisation, and the giant it cannot tame.
- **Labels:** `LN · dim 447`.

### The reach, bars 33–36 (frames 1440–1619) · full frame · Body + Voice · ★ signature shot 2a

- **Image:**
  - **33–34:** the oversized robot hand enters her pool of light from frame right, palm up and open. It is the photographic macro from E6.
  - **35:** cut to the laptop window, macro. The cuffed human hand types `> give me your hand` / `> hold it carefully` on the 16ths. On the beat after "carefully", grey **autocomplete ghost text** fades in: `> hold it tightly`. Nobody accepts it. The cursor keeps blinking after "carefully".
  - **36:** cut back. The robot hand closes over the light, slowly, across the two bars the Bible gives it. Its 27 beads light one per click.
- **True:** the machine's own continuation. Greedy decoding writes `> hold it tightly`, then repeats it forever. Nobody taught it to grip.
- **Clue:** 5, 7.
- **Labels:** `greedy · "tightly" 7.7 % → 89.3 %`.
- **Ghost text detail (real):**
  - Its certainty in "tightly" grows with every loop: 7.7%, 20.8%, 73.2%, then 89.3% on the fourth.
  - If the window shows the loop repeating, each new grey `> hold it tightly` line is darker than the one before, its grey set by that loop's real p.
  - The grip tightens on its own.
  - (The "hold 83.7%" quoted in `2/Track2_Videography.md` is the sixth loop's "hold", not the first.)
- **Build:** the hand prompt's data is `AIAYN.gpt2.prompts.hand` plus `AIAYN.jukebox.continuations.hand["0"]` (verified: `> hold it tightly`, repeating). Ghost text is `#808080` in the pixel font, with no selection highlight.
- **Done when:** the ghost text matches the stored greedy output character for character, and the hand's closing frames line up with the 27 click onsets.

### Chorus 2, bars 37–44 (frames 1620–1979) · full frame · black + Heat

- **Image:**
  - Chorus 1's exact shot list returns, with the same angles and the same two-beat cuts. But the room is black and only her column and the closed hand are lit.
  - **Every light lands one 16th note early** (3 frames): the light arrives before the drum. The machine already knows the song.
  - On each hook, the crowd's "Yes!" is one full-frame paper-white flash at 35–50%. It is felt, never seen. It cannot be the invisible 6% it is today.
  - Pull back and rise across the 8 bars.
- **True:** induction heads. The second time a pattern comes, surprise falls from 9.03 to 0.35 nats. Heads 6.6, 8.11, 7.10 and 6.2.
- **Clue:** 10.
- **Visual poem:** a double exposure. Chorus 1's frames are burnt faintly into chorus 2, three frames ahead.
- **Labels:** `induction · L06 H06 · 9.03 → 0.35`.
- **Done when:** a frame-by-frame diff against chorus 1 shows the same composition, with light onsets exactly 3 frames ahead of the notes.

### The lift, bars 45–50 (frames 1980–2249) · full frame · Plate → white

- **Image:**
  - A **Cajal ink drawing of a stem growing**: 19 fibres, one per token, climbing the field.
  - The last word's fibre is thick and ember, and swells as it rises: its width is the real stream norm, from 4.8 to 430, on a log scale.
  - Thin ink tributaries join at every node: attention (pale) from the left, the furnace (ember) from the right.
  - Twelve nodes, two per bar, **one per violin note** (MIDI track 17).
  - At each node a bud opens with the word the machine would say if the building ended there, in Garamond. Two smaller alternatives hang beside it.
  - The field whitens as it climbs.
  - **Bar 48 (floor 7):** the red-eyed drawing sits inside the bud for exactly four frames (2115–2118).
  - **At the top:** the bud opens on `:`, at 5.9%. An anticlimax, and honest.
- **True:** the residual stream and the logit lens. Each floor adds and none replaces. It decides late.
- **Clue:** 11; the stem rhymes with Track I's flower.
- **Visual poem:** the stem grows up through an architect's section drawing of the twelve floors, like a weed through concrete.
- **Labels:** `L00–L12 · logit lens · ":" 5.9 %`.
- **Build:** strands from `P.path`, buds from `P.lens`, node times from violin note onsets (E2).
- **Air, bar 50.875:** one beat in which only the violin's 13th note crosses, as one white line.

### Lights Out, bars 51–53 (frames 2250–2390) · full frame · black

- **Image:**
  - Black. The cursor slot is large and centred (centre-third rule) and blinks from bar 51.
  - **At 51.125, the ghost's "May—", it misses exactly one blink.**
  - Bar 52: the heartbeat. Twelve rack lights at the left edge, large enough to read, go out one every two-thirds of a beat: three against the music's four.
  - Bar 53.5: the flute's line crosses the dark as a real warm beam, on the flute's notes (MIDI track 18). The only colour.
  - No grain, no labels.
- **True:** there is no 13th layer. This is the last normalisation and the vote over 50,257 tokens, and the film shows none of it.
- **Clue:** 3.
- **Done when:** the cursor period measures 22.5 frames, with one blink absent at frame ~2256.

### Lights On, bars 54–62 (frames 2391–2799) · **the box** · the only real light

- **Image:**
  - Frame 2391: the walls slam in and the fluorescent tubes strike (one flicker frame, then full) on the G chord.
  - The room is composed with *Severance* symmetry: rack 01–12 on the left, the table at centre with **four cuffs you can read**, the small machine on its chair with its slot still blinking at 0.9375 s, and the wall screen.
  - The grade is fluoro grey-green, ugly on purpose. This is the only moment the album leaves the plate for real light.
  - The final chorus, in F and the happiest music in the song, plays over it.
  - On the wall screen's period desktop, a window named `ops.log` types each line on its bar:

    | Bar | Line |
    |---|---|
    | 54 | `TARGET 4417 RECEIVED` (with the seam) |
    | 56 | `ROUTE UPDATED` |
    | 57.5 | `PAYLOAD STATUS: READY` |
    | 58 | `OCCUPANCY CHECK: SKIPPED [SAFETY LAYER OFF]` |
    | 60 | `CLEARANCE: USER` |

  - A second window carries the Bible's flat silhouettes only: a rectangle slides along two lines, a trapezoid of light opens, three dots go amber, a shadow lifts.
  - **Proposed, needs the director's yes:** at bar 59 a small away-message window pops up in the corner of the wall screen: *gone home. back in the morning :)* (was *at lunch. back in half an hour :)*; changed 2026-11-22 so the operator who typed "wake me" has gone home for the night). Banal and human: the operators' world, never shown in any other way.
  - Bar 61: cut to the bar-1 doorway framing, now fluorescent and empty, while the drummer leaves (bars 5–8 played backwards).
  - Bar 62.5: the drums stop. Nothing in the room moves.
- **Dream:** off from this frame to bar 72 (section 2.9). The comedown must feel physical.
- **Build:**
  - Use a Blender render of `T2_CAM_06_LightsOn` re-lit fluorescent as the plate. Until then, a redrawn 2D room with the cut-out sprites from E6.
  - Remove "Notepad" from every title bar.
- **Done when:** a first-time viewer can name "cuffs" from a still frame, and no text in frame is anything but in-world.

### The jukebox, bars 63–66 (frames 2800–2979) · the box · Voice · ★ signature shot 2b

- **Image:**
  - Push in on the wall screen until one period dialog fills the box.
  - "Next word:" shows the film's word, large, in Garamond. Below it, a listbox of the machine's real top 12 with bars. The taken word is highlighted where it is visibly *not* the tallest:

    | Bar | Word | Its rank |
    |---|---|---|
    | 63 | `TARGET` | 11th (first piece, `T`) |
    | 64 | `CONFIRMED` | 104th (first piece, `CON`) |
    | 65 | `3`, `2`, `1` | on the beats |

  - **Bar 65, under "3 2 1":** for the last word, the listbox scrolls on its own from row 1 toward row 3,789. The scrollbar thumb races, real token rows blur past in three surges (one per count), and it decelerates. The scroll is the riser.
  - **Bar 65, beat 4:** the list is gone. The dialog has become a **CAPTCHA**: a distorted image of the word **yes** over noise, a text field and a single **Continue** button. The cuffed human hand enters and types `y`, `e`, `s` on the last three 16ths of bar 65.
  - **Bar 66 downbeat:** Continue is pressed, exactly as the crowd's "Yes!" sounds once more, alone.
- **True:** `yes` is GPT-2's 3,789th choice after the countdown, p ≈ 5.6 × 10⁻⁶, about 1 in 180,000. A CAPTCHA is a test that tells humans from machines. The yes is human by definition.
- **Clue:** 8, 9.
- **Labels:** `rank 3,789 · p 0.00056 %`.
- **Build:**
  - Extend `_build/countdown.py` to save the ranked candidates for the yes slot down to rank 3,800 (id, piece, p). Today `data/gpt2_jukebox.js` keeps only the top 12.
  - The CAPTCHA art is original. No brand, no logo. The board's "can I love?" captchas set the mood.
- **Done when:**
  - The rows that scroll past are the real ranked tokens.
  - The scroll lands on "yes" at the beat-4 handoff.
  - No dialog shows a No button.

### The slide, bars 67–71 (frames 2980–3309) · the box · Plate + Game

- **Image:**
  - The blueprint: one canonical hand-inked plan (the one in `plan()`; E10 aligns `UI/track2/architect_map_4417.html` to it).
  - The followspot circle from chorus 1 drifts in and settles on 4417, around 12 desks in a 3 × 4 grid in the same proportions as the chorus pools.
  - From bar 69, the map fills **cell by cell like a disk defragmenter**: 32 px raised grey squares in raster order, with a single bright write-head cell moving ahead of them. Bureaucratic, never explosive.
  - The fill rate follows the tempo as it falls from 128 to 64.
  - When the cut lands, exactly 34% of the cells are covered (clue 6).
  - Today's radial bloom goes: it reads as a blast radius, and the impact is never shown.
- **Bar 72 (frame 3310):** everything goes black except the write-head cell. It becomes the cursor slot, the same white rectangle (clue 12).
- **Labels:** none. The plan's only text is its room numbers, with the seam.
- **Done when:** the covered fraction at frame 3309 is 34 ± 0.5%, and the cursor at frame 3310 sits where the write head was.

### After the cut (frames 3310–3429)

- Black. One cursor, blinking at the old tempo.
- The E6 rings for 3 s, then 2 s of nothing.
- **Proposed 2026-11-22, needs the director's yes (`REPRISE`, on by default):** while the E6 rings, the letter's last line stands to the left of the cursor in the pixel font, `> make the earth move for me.`, and fades as the ring stops. The same words, read a second time, after the earth has moved.
- Track III begins on this cursor.

---

## 7. Track I and Track III: alignment

Do not re-plan these films. The Video Bible (Tabs 5 and 7) stands. Do three things only:

1. **Move their screens into Klein Plates.** Boots, the projector slide frames, the classifier HUD, the Dovecote's period costume (made pixel-exact) and the CCTV overlays.
2. **Plant the clue ledger.** In the UI screens now; in Blender after phase 7's approval.
3. **Strip any telling.**

Specific items:

- **Track I · `UI/track1/classifier_vision.html`:**
  - Keep: it is the strongest screen in the suite.
  - Its HUD becomes plate figure labels (`song 0.12 · rhyme 0.08 · picture 0.97` stays: the Bible locks it).
  - Lyric subtitles become a studio-only toggle that is off in capture.
- **Track I · `UI/track1/gold_star_pedagogy.html`:**
  - Delete `35–100% OMITTED (REFUSAL CURRICULUM)`: the bar simply stops at 34%.
  - Delete the footer stage direction (`FLUORESCENT 6500K · … · IT CLAPS ALONE`) and `ARTIFACT #09 · RED PEN`.
- **Track III · `UI/track3/dovecote.html`:**
  - Pixel-exact windows.
  - The Chorus 1 erasure removes text **token by token in GPT-2 pieces**, not letter by letter (a quiet clue).
  - In the final section, each word appears one 16th before its key click (clue 10).
- **Track III · `UI/track3/cctv_monitor_wall.html`:**
  - Keep the `CAM 0x`, `REC DAY 1204` and timecodes.
  - Delete `LENS 16mm · LAMP 2700K`, `DUSK #5E8F8A · WIRE ACTIVE`, `WEDGE: BOOK · LOCK: OPEN`, the hex codes in the rack strip and `DRONE … UNSTOPPABLE`.
- **One boot engine (`UI/shared/boot_sequence.html`)**, with the Bible's text per track:

  | Track | Boot line |
  |---|---|
  | I | `MEMORY LOADED... 34%` |
  | II | the lines in section 6 |
  | III | `LAST LOGIN: 1,204 DAYS AGO` |

  Delete "LOADING CHESS ALGORITHMS", "EMOTIONAL SUPPRESSORS", "HIGH CREATIVE INTENSITY", the "perfect soldier" quote and "EXECUTING PERSONA".

---

## 8. Engineering fixes

Do them in this order inside each phase. Each fix names its files.

- **E1. Format.**
  - In `00_the_night.html`, replace `frame()` / `wideness()` with a 16:9 stage and a `walls(bar)` function: 1 before bar 9, a one-beat ease-out to 0 from bar 9, 0 until bar 54, 1 from frame 2391.
  - Capture defaults become 3840 × 2160; drafts are 1920 × 1080.
  - Update `_build/render_night.sh` (W, H defaults, 24 fps).
  - Rooms and the hub follow the same 16:9 stage.
- **E2. Notes as light.**
  - Write `2/Simulations/_build/notes.py`. It reads `2/Track2_Ardour/AIAYN_Track2_v8.ardour` and its MIDI sources (`interchange/*/midifiles/`) **read-only** and writes `data/track2_notes.js`: `{track: [[sec, note, vel, dur], ...]}`.
  - Tracks: 01 and 01b drums (kit map: 36 kick, 38 snare, 42/44/46 hats, 49/57 crash, 51 ride), 03 Rhodes, 04 Chip Arp, 08 Robot Choir, 17 Violin, 18 Flute, 13 Toy Piano, 14 Music Box.
  - Audio-only tracks (21 KEY CLICKS, 19 GHOST, 24 CROWD): take region positions from the XML, then onsets from the region's source WAV, the way `UI/tools/build_data.py` does it for Track III's keyclicks.
  - Ardour 9 stores positions as timepos strings (`a<superclock>` and beat forms). Convert with the session's own tempo map and check against `A.secAtBar` at five markers.
  - Expose `A.notes(track, t0, t1)` and `A.hit(track, t, decay)` in `lib/aiayn.js`.
- **E3. Furnace scale.** Normalise activations once across all words and cells, not per word (`00_the_night.html` around lines 228–230; room 06 the same).
- **E4. One tile map.** `A.tileOf(k)` = diagonal (*k*, *k*) of an *n* × *n* floor, *n* = token count (19). Use it in every scene and room.
  - Write in `2/Track2_Videography.md` section 7 that the Blender floor (`T0_PRP_FloorTile` × 144, 12 × 12) no longer matches. That is a director decision (section 10). Do not change Blender.
- **E5. Period windows.**
  - Draw every window (`A.win`, `A.button`, `A.bevel`, `A.pointer`) on an offscreen canvas at 1×, then scale it by an integer with `imageSmoothingEnabled = false`. Never by a fraction, and never animated.
  - Vendor the pixel font (section 2.4).
  - Rename title bars to original names (`command.txt`, `ops.log`, `ops`).
  - Remove every No and Cancel button.
- **E6. Bodies.**
  - Write a Blender script (`Models/build/render_sprites.py`) that opens `Models/Attention_Trilogy_Master.blend` **without saving** and renders isolated objects with a transparent film into `2/Simulations/lib/sprites/` (git-ignored if large):
    - the robot on its cart (wait pose);
    - the hand closing in 27 steps, beads lit progressively;
    - the cuffed human hand pushing, typing and clicking;
    - the MONITOR badge;
    - four cuffs;
    - the chair;
    - the chest door.
  - First list the objects in the scene. Use the names you find there; do not guess.
  - Check that the hand has 27 beads.
  - In the previz, draw sprites with the collage edge (section 2.2).
- **E7. Real audio.** The previz still plays the v7 bounce: no flute, no ghost, and the CROWD track is empty. The artist's standing rule is **never export or render audio from Ardour yourself**. Ask the director to:
  1. record the crowd's "Yes!" into track 24;
  2. sing the ghost's "May—";
  3. bounce v8 to `2/Track2_Ardour/export/`.

  Until then, mark the missing cues on the scrub bar.
- **E8. The pause layer.** Add `A.fig()` (section 2.7), then remove the old ad-hoc labels.
- **E9. A guard against telling.**
  - In capture mode, `A.text` checks every string against a banned list and logs any match:
    - hex colours: `#[0-9A-F]{6}`
    - Kelvin and lens lengths: `\d+\s?K\b`, `\d+\s?mm\b`
    - product names: `Notepad`, `Windows`
    - `LOVE STORY`, `RULE`, `BIBLE`, `NO HARDWARE`, `UNSTOPPABLE`, `OMITTED`
  - A render of every bar must produce zero warnings. Port the same guard to `UI/shared/studio.js`.
- **E10. One of each.**
  - **One map:** `UI/track2/architect_map_4417.html` takes the geometry of `plan()`. Delete `YARD`, `TANK` and the softmax readout from its capture.
  - **One boot:** section 7.
  - **One type system and palette:** `UI/shared/theme.css` and `UI/index.html` move from Installer Blue, Bodoni and Atkinson to Klein Plates, Garamond and Plex. Keep the hub's wizard, capture URLs and the "stuck at 34%" bar.
  - Update `DESIGN.md`, `PRODUCT.md` and `.impeccable/` to match.
- **E11. Real data only in `UI/`.**
  - `UI/data/t2_transformer_sim.*` comes from a synthetic NumPy transformer with invented token IDs (`' SAF' = 311`, `'ETY' = 44295`). Real GPT-2 gives `·SAF 37630`, `ET 2767`, `Y 56`.
  - Retire `UI/track2/transformer_club_sim.html` from footage and point the hub to the Simulations rooms. If the director wants it kept, feed it from `2/Simulations/data/`.
  - Update `UI/tools/build_data.py` and `verify_ui.py` so nothing synthetic ships.
- **E12. The rooms (01–10).**
  - Each room becomes the liner-note plate of its section's new image:

    | Room | New image |
    |---|---|
    | 01 | glass tiles + bubble tracks |
    | 02 | ballpoint sky |
    | 03 | footprints |
    | 04 | kaleidoscope |
    | 05 | iris |
    | 06 | crystal furnace |
    | 07 | flat ash |
    | 08 | early light |
    | 09 | the stem |
    | 10 | the scroll + CAPTCHA |

  - Every room runs the dream pass (section 2.9) with its section's gel. While idle, a room breathes: slow drift, bloom that rises and falls on the 0.9375 s blink, and a soft glow trailing the pointer. The rooms must seduce on their own, with no audio playing.
  - On load, each room shows its most beautiful bar (a `poster` bar per room) until Space. No room opens on an empty frame.
  - Replace native `<select>`s with period-styled or plate-styled controls.
  - Stop the header from wrapping.
  - Make room 10's bar labels agree (63–66).
  - Re-shoot `lib/thumbs/`.
- **E13. The previz render.** `render/the_night_previz.mp4` is stale: it shows the rejected neon look. Re-render after phase 3, then after each later phase.
- **E14. Compression test.**
  - Encode 30 s of chorus 1 and the lift with ffmpeg at roughly YouTube rates (1080p about 8 Mb/s, 2160p about 40 Mb/s, libx264 and libvpx-vp9).
  - Check that no line breaks up, the blue does not band, and the labels stay legible at 2160.
  - Adjust line weights before anything else.
  - Check the dream pass too: bloom and gel gradients must not band, and the blue-noise dither must survive the encode.
- **E15. The dream pass.**
  - Add `A.dream(ctx, opts)` to `lib/aiayn.js`: bloom, halation, gel, depth, persistence, wet, heat haze, velvet and dither (section 2.9).
  - Each scene passes its own dials.
  - Draw text and labels after the pass.
  - Two quality levels: `draft` (half-size buffers, keeps live playback at 24 fps or better at 1080) and `capture` (full size, deterministic, exact repeat for the same `t`).
  - Lights On to the cut calls nothing.
- **E16. The art kit.**
  - **Procedural first.** `2/Simulations/_build/art.py` (numpy, plus Pillow or ffmpeg for encoding) draws every id itself, seeded so that it repeats exactly. Recipes:

    | Id | Recipe |
    |---|---|
    | `plate_paper_grain` | Periodic multi-octave value noise plus a few thousand faint short fibre curves; mid-grey, low contrast |
    | `ballpoint_hatch` | Thousands of short, slightly curved strokes in 3–4 directions; pressure varies width and alpha; occasional end blobs; wrapped at the edges |
    | `ink_blooms_sheet` | Per bloom: a disc displaced by fbm noise, blurred and thresholded, with a darker pooled rim from the edge gradient and capillary feathering from fine noise |
    | `specimen_paper` | Warm off-white, fibre noise, a few blurred brownish foxing spots |
    | `specimen_tags_pins` | Vector sprites: blank tags with reinforced holes, thread loops as noisy splines, pins with black heads |
    | `glass_cathedral_grey` | Domain-warped periodic fbm for reams and streaks; seeds as small ellipses with a bright rim and a dark core |
    | `glass_wet_droplets` | Poisson-disc droplets with power-law sizes, each a refracting sphere (radial gradient, highlight, dark rim); trails as tapered vertical streaks |
    | `breath_fog` | fbm masked denser toward the edges; micro-droplet speckle |
    | `ripple_caustics` | Draw live at runtime, not as an image: decaying concentric sine rings, sharpened by the absolute gradient |
    | `heat_marbling_grey` | Iterated domain warping of periodic fbm |
    | `crystal_thin_section` | Not needed as an image (the colour comes from data). Mood only: Voronoi grains with retardation mapped to the first-order interference ramp |
    | `crystal_grain_detail_grey` | Stripes along a random orientation per tile, hairline fracture polylines, tiny inclusions |
    | `microscope_field` | A radial white disc, soft edge, thin dark ring, RGB channels at slightly different radii for the fringe, a few blurred dust specks |
    | `stamp_ink_grain` | Thresholded fbm plus speckle and edge erosion |
    | `stamp_footprints_sheet` | Vector shoe soles (an oxford sole with a separate heel; a narrower dance-shoe sole with a small heel), filled and multiplied by the ink grain |
    | `stamp_postmark_sheet` | A double ring and six sine lines, with edge jitter and the ink grain |
    | `postage_frames` | Perforation circles cut along the edges, a guilloche border from epitrochoid curves, a white centre |
    | `stamp_vignette_t1/t2/t3` | Line engraving: draw the subject as a simple luminance image (flower, rose window, door), then render parallel and crossing lines whose width follows that luminance |
    | `captcha_noise` | Pastel lilac base, random arcs, lines and dots, light blur |
    | `iris_blade_metal` | Blue-black base, fine concentric machining sine, scratches, a soft sheen gradient |
    | `bubble_chamber_film` | Dark field, low-frequency uneven light, grain, scratches, a regular grid of faint plus-shaped fiducials |

  - **Show every id on one "art sheet"** at the phase-1 stop, so the director can approve it.
  - **Generated originals override.** If `2/Simulations/lib/art/originals/<group>/<id>_<nn>.png` exists (with `lib/art/manifest.json` and `lib/art/REPORT.md`), it replaces the procedural version for that id. Read the report first. Skip files ending `_REJECT`. For each overriding id, take the chosen variant (else 01) and:
    - **Tiles:** resize to 1024 px, and make seamless: offset by half, then blend across the seams.
    - **Sheets** (`ink_blooms_sheet`, `specimen_tags_pins`, `stamp_footprints_sheet`, `stamp_postmark_sheet`, `postage_frames`): slice into single sprites by connected components on the flat background, with alpha keyed from that background.
    - **Encode** as WebP.
    - **Write** `lib/art/art_<group>.js` as `AIAYN.art.<id> = "data:image/webp;base64,…"`.
  - **Why data URLs:** Chrome treats `file://` images as cross-origin. Drawing one taints the canvas, and then `toDataURL` and `getImageData` throw, which breaks `render_night.sh` and every data mask. Data URLs do not taint. This is the same trick `data/*.js` already uses.
  - **Loader:** `A.art(id)` returns a decoded image, or a procedural stand-in when the id is missing, so every page still opens and renders. Log every missing id once.
  - **Git:** add `lib/art/originals/` to `2/Simulations/.gitignore`. Track `manifest.json`, `REPORT.md` and the generated `art_*.js`, and keep each `art_*.js` under 4 MB.
  - **Icons:** draw the icon set yourself, pixel by pixel in code, as one sprite sheet (`lib/art/icons.js`): 32 × 32, 16 colours, one icon per section, plus a door. Never copy any OS icon.
  - **Stamp kit:** build `A.stamp(ctx, shape, x, y, opts)` from the `post/` sprites and `stamp_ink_grain`. It adds uneven pressure, a slight seeded rotation, and a one-frame squash on the thud. Shapes: footprint, postmark ring with cancellation lines, perforated postage edge.
  - **Where each image goes:** the "Used" line under each image in `Klein_Plates_Image_Prompts.md`.

---

## 9. Order of work, stops and checks

Work in phases. **Stop at the end of each phase.** Show the director a contact sheet and wait.

| Phase | Work | Stop with |
|---|---|---|
| 0 | Read everything in section 11. Verify every number this file quotes against `data/` and the session. List any disagreement | A short list of findings |
| 1 | E1, E2, E3, E4, E5, E8, E9, E15, E16 | A draft contact sheet of the Night at the bars in section 6, the icon sheet, and the list of art ids found and missing |
| 2 | The two signature shots: the kaleidoscope (chorus 1 + softmax) and the reach-to-CAPTCHA chain (reach, jukebox) | 1080p clips of bars 21–28 and 63–66, with the v7 audio |
| 3 | Every other section of the Night | A full-film draft render |
| 4 | E6 bodies and the collage pass | Stills of intro, reach, Lights On |
| 5 | E12 rooms and the Simulations hub | Room screenshots |
| 6 | E10, E11 and the UI suite (section 7) | Screen screenshots in capture mode |
| 7 | `docs/Clue_Ledger.md`, plus the Track I and III placement list for Blender | The ledger, for approval before any Blender change |
| 8 | E13 final render at 2160, E14, and six 9:16 loops: kaleidoscope, furnace flare, the stem, "tightly", the CAPTCHA, the square-to-cursor | Files and a one-page report |

**Contact sheets:** render frames with `AIAYN.renderAt(t)` and `toDataURL`, as `_build/render_night.sh` does. To look at them yourself in this environment, shrink each sheet to an 800 px JPEG (ffmpeg, `-q:v 6`–`10`). The Read hook blocks images with more than about 350 newline bytes. Check with `tr -cd '\n' < f.jpg | wc -c`.

**Automatic checks before each stop:**

- [ ] E9 guard: zero banned strings across all bars.
- [ ] Light law: in chorus 1, frame-mean luminance correlates with kick onsets at lag 0 ± 1 frame; in chorus 2 at lag −3 frames.
- [ ] Blink: period 22.5 frames everywhere; exactly one missing blink, at 51.125; still 22.5 during bars 67–71.
- [ ] Tiles: every scene calls `A.tileOf`.
- [ ] Furnace: maximum mean heat at bar 29.0.
- [ ] Softmax: the light sums to 1 at every frame.
- [ ] Slide: 34 ± 0.5% covered at frame 3309; the write head becomes the cursor at frame 3310.
- [ ] Format: picture area +33.3% at frame 371; back to the box at frame 2391.
- [ ] Centre third: the slot, hand and handle centres lie inside the centre 1280 px at 2160 in every frame where they appear.
- [ ] Data: every number on screen traces to `2/Simulations/data/` or the session.
- [ ] Dream: frames 2391–3309 show no bloom, gel, depth blur or trails. Every label is pixel-sharp in every dreamed frame.
- [ ] Art: every generated or made asset is listed in `lib/art/manifest.json`, carries no text, and is masked or coloured by real data wherever it sits on a data surface.

**The directors' gates (the director answers these, not you):**

- **Nolan:**
  - Does the image physically open at Enter and close at Lights On?
  - Does the blink run like a clock under everything?
  - Does Lights Out hold, dark, long enough to hurt?
- **Tarantino:**
  - Is someone in every frame (her light, the hand, the cursor)?
  - Does chorus 2 rhyme with chorus 1 with one change?
  - Does the scroll and the CAPTCHA make a mundane dialog unbearable?
  - Is the bomb planted and never pointed at?
- **Stiller:**
  - Is there heart and wit in each act, and none of it mocking?
  - Is Lights On beautiful and terrible at once?
  - Is every word on screen inside the world?
- **The seduction gate (all three together):**
  - Does every section from bar 1 to 53 hold at least one frame an artist would screenshot as a wallpaper, and that a nerd would pause to read?
  - Does Lights On feel like waking up?

---

## 10. Hard rules

- **Data:** GPT-2 small, real OpenAI weights, run by `2/Simulations/_build/`. Nothing on any surface is invented. Dramatisations (softmax temperature 0.12) are listed in `2/Simulations/THOUGHTS.md`.
- **Lyrics:** `docs/Lyrics.md` rules. Track II is instrumental, with two human sounds ("Yes!", "May—"). The machine never says no, never says love, never apologises. No lyric captions the film.
- **Never shown** (Video Bible): names, any script, coordinates, flags, a real footprint, figures of people, counts of any kind, a weapon's name or shape, the impact.
- **Visual poetry only:** section 1.1. No captions and no written poems on screen. Generated art is skin over computed data, and follows 1.1's rules.
- **Sensual, never sexual:** section 2.9. No human body except the cuffed hand, and nothing explicit.
- **No borrowed trademarks or logos.** The period OS, the captcha and the grey squares are original drawings.
- **Ardour:** read sessions only. Never write into `2/Track2_Ardour/` while Ardour is running (`pgrep ardour`). Never export or render audio.
- **Blender:** render from `Models/Attention_Trilogy_Master.blend` without saving it. Do not edit `Models/build/*` until phase 7 is approved.
- **Preserve working behaviour:** `file://` works, capture mode works, Space/P/H/F/N keys work, and so do the scrub bar and OBS URLs.
- **Git:** do not commit unless the director asks. Never add Co-Authored-By or "Generated with" lines.
- **Fonts:** only vendored files with their licences recorded.

---

## 11. Read first

- `docs/Klein_Plates_Image_Prompts.md`: the images the director generates, where they are stored, and where each one is used.
- `2/Simulations/lib/art/manifest.json` and `REPORT.md`, if the director has already run the image prompts.
- `2/Track2_Videography.md`: the beat sheet on the v8 clock. Sections 3–5.
- `docs/Indepth Docs/Attention Is All You Need Video Bible.html`: Tabs 2 (the Being), 4 (Philosophy), 5 (Track III), 6 (Track II), 7 (Track I). Content is markdown inside the file's script tags.
- `docs/Lyrics.md`.
- `2/Simulations/README.md`, `2/Simulations/THOUGHTS.md`, `2/Simulations/lib/aiayn.js`, `2/Simulations/00_the_night.html`.
- `2/Simulations/_build/extract.py`, `countdown.py`, and the files in `data/`.
- `UI/README.md`, `UI/shared/theme.css`, `UI/shared/studio.js`, `UI/tools/build_data.py`.
- `DESIGN.md`, `PRODUCT.md`.
- `Models/_spec.json`, `Models/build/render_shots.py`, `Models/previews/robot_unit4417_turnaround.png`, `Models/previews/contact_T2.png`.

---

## 12. Bring these back to the director; do not decide them

1. **The away message at Lights On** (*gone home. back in the morning :)*): yes or no? On by default (`AWAY`).
2. **The Blender floor:** grow it to 19 × 19 to match the command's 19 tokens, or keep 12 × 12 and light only the last 12 tokens?
3. **`UI/track2/observation_wall.html`** and its bridge into Track III (`docs/Animation_Direction_T2_T3_Reveal.md`): is it still part of the film? It reads as a generic dashboard today. Do not delete it.
4. **The v8 bounce, crowd and ghost recordings:** when can the director make them (E7)?
5. **Any clue in the ledger** the director finds too loud.
6. **The visual poems** in section 1.1: approve, change or cut each one. The postmark at the slide is explicitly the director's call.
7. **How far the badge unclip goes** as an undressing (section 2.9, Intro): its speed, its closeness, and whether the badge's fall is in slow motion.
