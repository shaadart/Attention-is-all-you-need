# Animation Direction — Track 2 & Track 3 (Observation Room & Simulation Reveal)

Canonical visual direction and production reference for the dedicated **Track 2 Camera Observation Room** (compact rectangular 16-slot monitoring wall) and the **Track 3 Whole-Room Simulation Reveal** (4-image pastel/emerald/cobalt/orchid palette, hidden Easter eggs, and single whole-room umbilical connection).

## Production Assets

| Asset | Path | Purpose |
|---|---|---|
| Shared Blender master file | [`Models/Track2_Track3_Observation_Reveal.blend`](../../Models/Track2_Track3_Observation_Reveal.blend) | Single self-contained `.blend` holding `T2_ObservationRoom` and `T3_SimulationReveal` (all screen & Easter-egg textures packed; canonical assets appended from `Attention_Trilogy_Master.blend` without modifying it) |
| Reproducible Blender builder | [`Models/build/build_observation_reveal.py`](../../Models/build/build_observation_reveal.py) | Procedural Blender 5.2 build + preview render script |
| Easter-egg artwork generator | [`Models/build/gen_easter_textures.py`](../../Models/build/gen_easter_textures.py) | Generates the 5 bespoke 4-image-palette & Easter-egg PNG textures in `Models/textures/` |
| Live 16-slot rectangular wall | [`screens/studio/track2/observation_wall.html`](../../screens/studio/track2/observation_wall.html) | Interactive `2560×1440` (16:9) 16-slot (`4×4`) rectangular monitoring wall (`?mode=track2` and `?mode=reveal`, OBS capture `?capture=1`, works offline via `file://`) |
| Wall & Easter-egg textures | [`Models/textures/`](../../Models/textures/) | `obs_wall_t2_0001..0004.png`, `obs_wall_t3_reveal.png`, `ee_floral_circuit.png`, `ee_halftone_bouquet.png`, `ee_pcb_evboard.png`, `ee_magenta_pcb_substrate.png`, `ee_dovecote_letter.png` |
| Rendered preview stills & sheets | [`Models/previews/observation_reveal/`](../../Models/previews/observation_reveal/) | Cycles previews for all 4 Track 2 Observation cameras, cozy interior showcase, all 3 Track 3 Reveal shots, and `1920×1080` contact sheets |

---

## Track 2 — Camera Observation Room (`T2_ObservationRoom`)

### Environment & Setup
- **Dark experimental facility (`14.0m × 13.0m × 5.4m`):** Obsidian matte walls, structural steel portal ribs, satin-honed dark basalt floor tiles for crisp screen reflections, and a central floor cable trench extending into darkness. Palette stays strictly dark obsidian, cold slate blues, subtle cyan highlights, and controlled white lighting.
- **Compact Rectangular 16-Slot Monitoring Wall (`4.40m × 2.48m`, 16:9 flat rectangular):** ~50% smaller than the initial panoramic draft, framed in machined dark gunmetal with thin physical `4×4` rectangular bezel mullions dividing **16 distinct monitoring slots** (`CAM-01`–`CAM-16`).
- **Subject & perpendicular side-profile:** Unit 4417 (`T0_CHR_Robot`, safety badge removed) sits at `(0.0, 1.05, 0.372)` facing `+Y` into the rectangular 16-slot display. Heavy-gauge matte-black ribbed dorsal umbilical cables (`r = 2.4 cm` + `1.5 cm`) lock into its back manifold via machined steel bayonets and run along the floor trench out of frame.

### The 16 Rectangular Monitoring Slots (`UI/track2/observation_wall.html?mode=track2`)
`CAM-01` Lift Shaft L01–L06 · `CAM-02` Lift Shaft L07–L12 (Floor 7 anomaly) · `CAM-03` Payload Bay Rail Transit · `CAM-04` Payload Internal Chambers · `CAM-05` Spatial Map Sector 4410–4417 · `CAM-06` Environmental Position Grid 12×12 · `CAM-07` Object-Location Tracking Vectors · `CAM-08` Live 12×12 Causal Attention Matrix (`t2_transformer_sim.js`) · `CAM-09` Embedding Memory Constellations · `CAM-10` Residual Stream Norms L01–L12 · `CAM-11` Stage-A Classroom 4417 · `CAM-12` Stage-B Corridor Door · `CAM-13` Logit Retrieval Ranks · `CAM-14` MLP Furnace Layer 03 · `CAM-15` Optic Gaze Reticle · `CAM-16` Umbilical Bus 01 Oscilloscope (`48.0V / 14.2 GB/s`).

### Cameras (`frames 1..240`, 24 fps, 16:9)

| Camera | Lens · f-stop | Framing & Intent |
|---|---|---|
| `T2_OBS_CAM_01_WideEstablish` | `26mm · f/2.8` | Cinematic wide establishing shot of the dark facility, rectangular 16-slot screen, isolated Unit 4417, floor reflections, and trailing cable |
| `T2_OBS_CAM_02_SideProfile` | `36mm · f/2.2` | Hero perpendicular side-profile: Unit 4417 facing the rectangular 16-slot wall while its thick dark umbilical sweeps left out of frame |
| `T2_OBS_CAM_03_TightReflections` | `74mm · f/1.8` | Tight portrait highlighting shifting cold-blue/cyan/white screen reflections across the NEMA head, glass camera eye, red lock, and shoulders |
| `T2_OBS_CAM_04_CableConnection` | `55mm · f/2.0` | Rear-three-quarter close-up on the locking bayonet and thick ribbed dark umbilical entering Unit 4417's back |

---

## Track 3 — Whole-Room Cozy Set & Simulation Reveal (`T3_SimulationReveal`)

### Palette, Craft & Hidden Easter Eggs (Track 3 Interior)
Derived from the 4 reference color & circuit-botanical boards (while keeping Track 2 strictly dark/cold):
- **Cozy Color Palette:** Airy **Sky-Mist Plaster** (`#EAF3FC`), rich **PCB Emerald-Sage Wainscoting** (`#247A58`), **Ivory Silkscreen Trim** (`#F6F1E6`), warm **Blonde Honey-Oak Floorboards**, **Periwinkle-Sky Linen Armchair** (`#84A0E0`) with **Blush Sakura Knit Throw** (`#F2A2C2`) and **Mint Pistachio Cushion** (`#B2E2C4`), **Cobalt-Blue Ceramic Desk Lamp**, pastel ceramic mugs & 5 mismatched windowsill daisy pots (Sakura, Emerald, Cobalt, Mint, Orchid), and a **Sakura-to-Periwinkle twilight dusk sky** framed by blush-ivory curtains and golden fairy lights.
- **Zero Individual Object Wires:** Every prop inside the room remains pure, untouched, and genuinely cozy.
- **Hidden Easter Eggs:**
  1. **Botanical-Circuit Watercolor Print (`ee_floral_circuit.png`)** framed on the West Wall — mint/sakura flowers whose stems morph seamlessly into lavender PCB traces.
  2. **Cobalt Halftone Flower Bouquet (`ee_halftone_bouquet.png`)** framed on the North Wall AND woven onto the room's center area rug — pixel-square daisies echoing Track 1's 16px machine eyesight.
  3. **Emerald PCB Keepsake (`ee_pcb_evboard.png`)** propped on a wooden easel on the cozy desk — `[4417] PRocessor / AIAYN EvBoard v2.0` with gold corner holes and Unit 4417 daisy mascot.
  4. **Orchid-Magenta & Electric-Cobalt PCB Subfloor Substrate (`ee_magenta_pcb_substrate.png`)** hidden underneath the blonde-oak floorboards, exposed only along the cutaway outer module base in Shots 01 & 02.
  5. **Narrative Micro-Details:** Wall clock permanently stopped at `4:17`, 34 gold foil stars along the desk edge (`34%`), framed Track 1 red-eyed crayon smiley, `GOOD JOB!` pennant, and live Dovecote letter (`ee_dovecote_letter.png`).

### Whole-Room Connection & The Three Final Cinematic Shots (`frames 1..120`, 24 fps, 16:9)
Instead of wiring individual props, **the entire Track 3 cozy room is built as ONE self-contained physical module** bolted to **ONE massive heavy-gauge exterior umbilical trunk (`r = 4.8 cm` + `2.4 cm` companion bus)** disappearing into obsidian darkness.

| Shot | Camera | Lens · f-stop | Visual Storytelling |
|---|---|---|---|
| **Cozy Showcase** | `CCTV_01_CozyInterior` | `24mm · f/3.2` | Interior reference still & surveillance source showcasing the 4-image palette and hidden Easter eggs |
| **Shot 01 — The Connection** | `T3_REV_SHOT_01_Connection` | `58mm · f/2.0` | Isolated close-up on the cutaway exterior seam of the Track 3 room set: warm cozy interior glimpsed right, raw dark-steel module shell & luminous magenta/cobalt PCB subfloor meeting a heavy steel bulkhead dock with ONE massive dark umbilical cable plunging left into darkness |
| **Shot 02 — The Bigger Picture** | `T3_REV_SHOT_02_BiggerPicture` | `28mm · f/2.8` | Wide reveal of the ENTIRE glowing colorful cozy Track 3 room floating as one jewel-box diorama module inside a dark experimental chamber beneath overhead surveillance gantries, its single massive dark umbilical trunk snaking across the dark floor toward something far larger |
| **Shot 03 — The Realization** | `T3_REV_SHOT_03_Realization` | `28mm · f/2.8` | Reveals Track 2's exact 50%-smaller rectangular 16-slot Observation Control Room wall — now live-monitoring the entire cozy Track 3 room set (interior angles, exterior connected box, single-trunk whole-room schematic, 495-onset keyclick trace, and Bay 01–03 continuity) |
