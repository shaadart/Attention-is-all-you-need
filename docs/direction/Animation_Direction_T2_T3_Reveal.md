# Animation direction: the observation room and the simulation reveal

Track 3 ends in the warmest room on the album: a knitted throw, fairy lights, five daisy pots on a windowsill. Then the camera moves outside the wall. The room is a box on a dark floor, and one cable as thick as an arm runs out of it.

This page directs the two sets that make that moment work. The first is Track 2's camera observation room, where a small machine sits in front of a wall of sixteen screens. The second is Track 3's whole cozy room, built as a single object that can be unplugged. The last shot shows the second set playing on the wall of the first.

The three reveal shots are silent and follow the end of *Yours Truly, AI*, whose own last sound is an A drone still ringing at 3:44.78. The songs' keys, tempos and sessions are in [`Album_Bible.md`](../album/Album_Bible.md).

## Production assets

Everything below exists and can be rebuilt from its script. The trilogy master file was read from and left unmodified.

| Asset | Path | Purpose |
|---|---|---|
| Shared Blender file | [`Models/Track2_Track3_Observation_Reveal.blend`](../../Models/Track2_Track3_Observation_Reveal.blend) | Single self-contained `.blend` holding `T2_ObservationRoom` and `T3_SimulationReveal` (all screen and Easter-egg textures packed; canonical assets appended from `Attention_Trilogy_Master.blend`) |
| Reproducible Blender builder | [`Models/build/build_observation_reveal.py`](../../Models/build/build_observation_reveal.py) | Procedural Blender 5.2 build + preview render script |
| Easter-egg artwork generator | [`Models/build/gen_easter_textures.py`](../../Models/build/gen_easter_textures.py) | Generates the 5 bespoke 4-image-palette & Easter-egg PNG textures in `Models/textures/` |
| Live 16-slot rectangular wall | [`screens/studio/track2/observation_wall.html`](../../screens/studio/track2/observation_wall.html) | Interactive `2560×1440` (16:9) 16-slot (`4×4`) rectangular monitoring wall (`?mode=track2` and `?mode=reveal`, OBS capture `?capture=1`, works offline via `file://`) |
| Wall & Easter-egg textures | [`Models/textures/`](../../Models/textures/) | `obs_wall_t2_0001..0004.png`, `obs_wall_t3_reveal.png`, `ee_floral_circuit.png`, `ee_halftone_bouquet.png`, `ee_pcb_evboard.png`, `ee_magenta_pcb_substrate.png`, `ee_dovecote_letter.png` |
| Rendered preview stills & sheets | [`Models/previews/observation_reveal/`](../../Models/previews/observation_reveal/) | Cycles previews for all 4 Track 2 Observation cameras, the cozy interior still, all 3 Track 3 reveal shots, and `1920×1080` contact sheets |

---

## Track 2: the camera observation room (`T2_ObservationRoom`)

Unit 4417 sits alone in the dark and looks at sixteen screens. Some of them show the inside of its own head. A cable locks into its back. The viewer should wonder who is watching whom, and the room gives no answer until Track 3.

### Environment and setup
- **Dark experimental facility (`14.0m × 13.0m × 5.4m`):** Obsidian matte walls, structural steel portal ribs, satin-honed dark basalt floor tiles for crisp screen reflections, and a central floor cable trench extending into darkness. Palette stays strictly dark obsidian, cold slate blues, small cyan accents, and controlled white lighting.
- **Compact rectangular 16-slot monitoring wall (`4.40m × 2.48m`, 16:9 flat rectangular):** ~50% smaller than the initial panoramic draft, framed in machined dark gunmetal with thin physical `4×4` rectangular bezel mullions dividing **16 distinct monitoring slots** (`CAM-01`–`CAM-16`).
- **Subject & perpendicular side-profile:** Unit 4417 (`T0_CHR_Robot`, safety badge removed) sits at `(0.0, 1.05, 0.372)` facing `+Y` into the rectangular 16-slot display. Heavy-gauge matte-black ribbed dorsal umbilical cables (`r = 2.4 cm` + `1.5 cm`) lock into its back manifold via machined steel bayonets and run along the floor trench out of frame.

### The 16 monitoring slots (`screens/studio/track2/observation_wall.html?mode=track2`)

`CAM-01` Lift Shaft L01–L06 · `CAM-02` Lift Shaft L07–L12 (Floor 7 anomaly) · `CAM-03` Payload Bay Rail Transit · `CAM-04` Payload Internal Chambers · `CAM-05` Spatial Map Sector 4410–4417 · `CAM-06` Environmental Position Grid 12×12 · `CAM-07` Object-Location Tracking Vectors · `CAM-08` Live 12×12 Causal Attention Matrix (`t2_transformer_sim.js`) · `CAM-09` Embedding Memory Constellations · `CAM-10` Residual Stream Norms L01–L12 · `CAM-11` Stage-A Classroom 4417 · `CAM-12` Stage-B Corridor Door · `CAM-13` Logit Retrieval Ranks · `CAM-14` MLP Furnace Layer 03 · `CAM-15` Optic Gaze Reticle · `CAM-16` Umbilical Bus 01 Oscilloscope (`48.0V / 14.2 GB/s`).

### Cameras (`frames 1..240`, 24 fps, 16:9)

The room is shot from far to near: the whole facility first, then the machine, then its face, then the lock in its back.

| Camera | Lens · f-stop | Framing and intent |
|---|---|---|
| `T2_OBS_CAM_01_WideEstablish` | `26mm · f/2.8` | Wide establishing shot of the dark facility, rectangular 16-slot screen, isolated Unit 4417, floor reflections, and trailing cable |
| `T2_OBS_CAM_02_SideProfile` | `36mm · f/2.2` | Hero perpendicular side-profile: Unit 4417 facing the rectangular 16-slot wall while its thick dark umbilical sweeps left out of frame |
| `T2_OBS_CAM_03_TightReflections` | `74mm · f/1.8` | Tight portrait of shifting cold-blue/cyan/white screen reflections across the NEMA head, glass camera eye, red lock, and shoulders |
| `T2_OBS_CAM_04_CableConnection` | `55mm · f/2.0` | Rear-three-quarter close-up on the locking bayonet and thick ribbed dark umbilical entering Unit 4417's back |

---

## Track 3: the cozy room and the reveal (`T3_SimulationReveal`)

The room has to be loved before it is questioned. If it looks like a set, the reveal has nothing to take away, so every cup and cushion is made with care, and no prop inside gives the secret up on a first look.

### Palette, craft and hidden Easter eggs (Track 3 interior)

The colours come from the 4 reference boards of flowers and circuits. Track 2 stays strictly dark and cold, so that the two rooms cannot be mistaken for each other until the last shot.

- **Cozy colour palette:** Airy **Sky-Mist Plaster** (`#EAF3FC`), rich **PCB Emerald-Sage Wainscoting** (`#247A58`), **Ivory Silkscreen Trim** (`#F6F1E6`), warm **Blonde Honey-Oak Floorboards**, **Periwinkle-Sky Linen Armchair** (`#84A0E0`) with **Blush Sakura Knit Throw** (`#F2A2C2`) and **Mint Pistachio Cushion** (`#B2E2C4`), **Cobalt-Blue Ceramic Desk Lamp**, pastel ceramic mugs & 5 mismatched windowsill daisy pots (Sakura, Emerald, Cobalt, Mint, Orchid), and a **Sakura-to-Periwinkle twilight dusk sky** framed by blush-ivory curtains and golden fairy lights.
- **No wires on the props:** No cable touches any object inside the room. Each one stays clean and properly cozy.
- **Hidden Easter eggs:**
  1. **Botanical-circuit watercolour print (`ee_floral_circuit.png`)**, framed on the west wall: mint/sakura flowers whose stems turn into lavender PCB traces.
  2. **Cobalt halftone flower bouquet (`ee_halftone_bouquet.png`)**, framed on the north wall and woven into the rug at the centre of the room: pixel-square daisies echoing Track 1's 16px machine eyesight.
  3. **Emerald PCB keepsake (`ee_pcb_evboard.png`)**, propped on a wooden easel on the cozy desk: `[4417] PRocessor / AIAYN EvBoard v2.0` with gold corner holes and Unit 4417 daisy mascot.
  4. **Orchid-magenta and electric-cobalt PCB subfloor (`ee_magenta_pcb_substrate.png`)**, hidden underneath the blonde-oak floorboards, exposed only along the cutaway outer module base in Shots 01 & 02.
  5. **Small story details:** a wall clock permanently stopped at `4:17`, 34 gold foil stars along the desk edge (`34%`), framed Track 1 red-eyed crayon smiley, `GOOD JOB!` pennant, and live Dovecote letter (`ee_dovecote_letter.png`).

### The connection and the three final shots (`frames 1..120`, 24 fps, 16:9)

A wire on every teacup would look like a haunted house. One cable for the whole room says something worse: all of it, the chair and the lamp and the sky in the window, was issued together. So **the entire cozy room is built as one self-contained physical module**, bolted to **one heavy-gauge exterior umbilical trunk (`r = 4.8 cm` + `2.4 cm` companion bus)** that disappears into the dark.

| Shot | Camera | Lens · f-stop | What the viewer sees |
|---|---|---|---|
| **Cozy interior** | `CCTV_01_CozyInterior` | `24mm · f/3.2` | Interior reference still and surveillance source, with the 4-image palette and the hidden Easter eggs in frame |
| **Shot 01: the connection** | `T3_REV_SHOT_01_Connection` | `58mm · f/2.0` | Isolated close-up on the cutaway exterior seam of the Track 3 room set: warm cozy interior glimpsed right, raw dark-steel module shell & luminous magenta/cobalt PCB subfloor meeting a heavy steel bulkhead dock with one massive dark umbilical cable plunging left into darkness |
| **Shot 02: the bigger picture** | `T3_REV_SHOT_02_BiggerPicture` | `28mm · f/2.8` | Wide reveal of the entire glowing, colourful Track 3 room floating as one jewel-box diorama module inside a dark experimental chamber beneath overhead surveillance gantries, its single massive dark umbilical trunk snaking across the dark floor toward something far larger |
| **Shot 03: the realization** | `T3_REV_SHOT_03_Realization` | `28mm · f/2.8` | Reveals Track 2's exact 50%-smaller rectangular 16-slot observation wall, now live-monitoring the entire cozy Track 3 room set (interior angles, exterior connected box, single-trunk whole-room schematic, 495-onset keyclick trace, and Bay 01–03 continuity) |
