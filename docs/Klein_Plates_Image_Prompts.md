# Klein Plates · image prompts for Antigravity

*Attention Is All You Need* (SHAAD!). Written 2026-11-21. Companion to [`Klein_Plates_Fix_Prompt.md`](Klein_Plates_Fix_Prompt.md), section 1.1 ("generate the skin, compute the bones").

Paste this whole file into Antigravity. It is written to the Antigravity agent.

> **Status, 2026-11-21:** Antigravity was down. The build (`2/Simulations/_build/art.py`, fix prompt E16) now draws every id below procedurally, so nothing waits on this file. Run it later only to replace a procedural image with a generated one. A generated file saved at the path below overrides the procedural version for that id.

---

## Your job

1. Generate the images listed in this file and save each one at the exact path given.
2. Record each one in the manifest.
3. Do not edit, resize, crop or retouch any image. A later build step does that.
4. Do not change any other file in the repository.

These images are **skin, not content**: textures, papers, glass, ink, stamps. Code later cuts, tints and masks them with real data from a language model, so they must be clean, even and free of anything readable.

## Rules for every image

Add this line to the end of every prompt, word for word:

> Original artwork made for this project. No text, letters, numbers, symbols, logos, watermarks or signatures. No people, faces, hands or body parts. No real places or landmarks. Do not imitate any named artist or existing album cover.

Then:

- **Resolution:** use the highest resolution the model offers, at the aspect ratio given. If that aspect ratio is not available, use the closest wider one.
- **Background:** where a prompt names one (pure black or pure white), keep it truly flat. The build step uses it to cut the image out.
- **Check every image before saving.** If it shows any letters, numbers, a face, a hand, a person or a logo, throw it away and generate again. Allow up to three tries. If the third try still fails, save it with `_REJECT` at the end of the file name and say so in your report.
- **Tileable:** where a prompt asks for a seamless tile, ask for it. If the result still shows a seam, save it anyway; the build step repairs seams.
- **Format:** PNG.

## Where to save

Root: `2/Simulations/lib/art/originals/` (create it if it is missing).

| Folder | Holds |
|---|---|
| `plate/` | Papers, ink, ballpoint, specimen tags |
| `glass/` | Glass, droplets, breath, caustics |
| `heat/` | Marbling, crystal, microscope |
| `post/` | Stamp ink, footprints, postmarks, postage stamps, vignettes |
| `web/` | CAPTCHA noise |
| `metal/` | Blued steel |
| `film/` | Bubble-chamber film |

**File name:** `<id>_<nn>.png`, where `nn` is the variant number (`01`, `02`, `03`). Example: `2/Simulations/lib/art/originals/glass/glass_cathedral_grey_02.png`.

## The manifest

Keep one file: `2/Simulations/lib/art/manifest.json`. Create it if it is missing. If it exists, append to its `assets` list and never remove entries. Keep the JSON valid.

```json
{
  "assets": [
    {
      "id": "glass_cathedral_grey",
      "variant": 2,
      "file": "originals/glass/glass_cathedral_grey_02.png",
      "tool": "Antigravity",
      "model": "<the image model Antigravity reports>",
      "prompt": "<the full prompt you sent, including the rules line>",
      "seed": null,
      "date": "YYYY-MM-DD",
      "width": 0,
      "height": 0,
      "background": "none | black | white",
      "tileable_requested": true,
      "rejected": false,
      "chosen": false,
      "notes": ""
    }
  ]
}
```

Leave `chosen` as `false` on every entry. The director marks the chosen variant later.

## What not to generate

These are made elsewhere, so do not attempt them:

- **Icons:** drawn pixel-exact in code.
- **Bodies, the robot, its hand, the badge, cuffs, chair and room:** Blender.
- **The rose window's geometry and lead lines, the kaleidoscope and every data picture:** code.
- **Blue-noise dither:** computed by an algorithm.
- **Any text:** set in code.

---

## The images

Each entry gives the id, the folder, the number of variants, the aspect ratio, where it is used in the film, and the prompt. Send the prompt, then the rules line.

### Group A · Plate surfaces (folder `plate/`)

**A1 · `plate_paper_grain`** · 3 variants · 1:1
*Used on every Klein-blue plate, under the ink, so the plates feel like real paper.*
> Seamless tileable texture of heavy cotton rag drawing paper, photographed flat under perfectly even diffuse light. Fine fibres, gentle mottling and tiny irregularities in the surface tooth. No folds, stains, shadows or vignette. Neutral mid-grey greyscale image, low contrast, with detail spread evenly from edge to edge so it repeats without seams.

**A2 · `ballpoint_hatch`** · 3 variants · 1:1 · white
*Used for the blue-ballpoint celestial atlas (verse 1, bars 13–16) and hatched fills on every plate.*
> Seamless tileable texture of dense hand-drawn ballpoint pen hatching on pure white paper. Layered cross-hatching in navy-blue ballpoint ink, with varying pressure, occasional ink blobs, and skipped strokes where the pen ran dry. Strokes run in several directions and cover the whole surface evenly. Flat scan, even light, no vignette.

**A3 · `ink_blooms_sheet`** · 2 variants · 4:3 · white
*Used for ink bleeding into the field (the dream's "wet" layer) and for scene transitions.*
> Twelve separate ink blooms arranged in a loose 4 by 3 grid on pure white watercolour paper. Each is a drop of deep navy-blue ink spreading into wet paper, with feathered capillary edges, darker pooled rims and soft inner gradients. Every bloom has a different size and shape, with clear white space between them so each can be cut out. Flat scan, even light.

**A4 · `specimen_paper`** · 2 variants · 1:1
*Used as the paper of the specimen tags in verse 1 and the slide labels in the furnace.*
> Seamless tileable texture of old museum specimen-label card. Warm off-white, faint foxing spots, soft visible fibres, very slight yellowing. Flat scan under even light, with no creases, shadows or printing.

**A5 · `specimen_tags_pins`** · 2 variants · 4:3 · white
*Used for verse 1: each piece of her words is pinned to the floor like a specimen, with a tag tied to it.*
> Top-down flat-lay on a pure white background. Eight small paper specimen tags of the kind tied to museum objects, all completely blank: some rectangular with a reinforced punched hole, some with a short loop of thin cotton thread. Beside them, lying separately, four long thin entomology pins with small black heads. Soft even light, minimal shadow, every object separated by white space.

### Group B · Glass, wet, breath (folder `glass/`)

**B1 · `glass_cathedral_grey`** · 3 variants · 1:1
*Used for the panes of the stained-glass rose window (chorus 1). Code tints each pane with the real attention values.*
> Seamless tileable texture of hand-blown antique cathedral glass, backlit. Seeds (tiny trapped bubbles), reamy streaks, slow ripples and uneven thickness, glowing with light coming through. Greyscale only, bright overall with soft darker swirls. No lead lines, no frame, even from edge to edge.

**B2 · `glass_wet_droplets`** · 3 variants · 1:1 · black
*Used for the wet glass tiles her letters fall onto (verse 1) and the wet lens in the club.*
> Macro photograph of water droplets and fine condensation on a vertical glass pane, backlit against a pure black background. Droplets of many sizes with sharp bright rims and highlights, and a few droplets running down, leaving thin trails. Pure black between the droplets. Seamless and tileable, with even density from edge to edge.

**B3 · `breath_fog`** · 2 variants · 16:9 · black
*Used for the calm bar (bar 32), a breath fogging the lens, and the haze in Lights Out.*
> A soft cloud of breath condensation fogging a sheet of glass, photographed against pure black. Milky and organic, densest toward the edges and thinning to a clearer area near the centre, with delicate micro-droplet texture. No droplet trails, no objects. Wide frame, black background.

**B4 · `ripple_caustics`** · 2 variants · 1:1 · black
*Used for the ripple every note makes when it lands on the floor (the light law).*
> Top-down view of light caustics on a dark floor from a single drop landing in shallow water. Concentric, bright, rippling rings of refracted light with sharp shimmering caustic lines, fading outward. Pure black background, centred, nothing else in frame.

### Group C · Heat and crystal (folder `heat/`)

**C1 · `heat_marbling_grey`** · 3 variants · 1:1
*Used for the full-frame heat in chorus 1. Code maps it through the album's heat colours, driven by the real attention.*
> Seamless tileable texture of liquid marbling: swirling, folding currents of ink floating on water, with fine filaments, turbulent eddies and feathered combed patterns, very rich in detail. Greyscale only, using the full tonal range from black to white, evenly detailed from edge to edge.

**C2 · `crystal_thin_section`** · 3 variants · 1:1 · black
*Used for the furnace (bars 29–31) as the look of 3,072 neurons as crystals. Code recolours each grain from its real activation.*
> Photomicrograph of a mineral thin section under crossed polarisers. Tightly packed angular crystal grains in first-order interference colours only: dark grey, silver white, straw yellow, orange, magenta-red and violet. Fine twinning stripes and hairline fractures inside the grains, sharp grain boundaries, and pure black extinction in some grains and in the gaps. Microscope-sharp, high detail, flat even illumination, no circular vignette.

**C3 · `crystal_grain_detail_grey`** · 2 variants · 1:1
*Used for the texture inside each furnace crystal.*
> Seamless tileable greyscale texture of the inside of crystal grains seen under a microscope: parallel twinning lamellae, hairline cleavage fractures, tiny inclusions and growth zoning. Sharp and fine, mid-grey on average, with no dominant grain boundaries. Evenly detailed from edge to edge.

**C4 · `microscope_field`** · 2 variants · 1:1 · black
*Used for the furnace: we see the chest's crystals through a microscope eyepiece.*
> The view down a microscope eyepiece with no specimen: a perfectly round bright field of pure white light, centred in the frame. Its edge softens through a thin dark ring with a faint blue and amber colour fringe. A few out-of-focus dust specks sit inside the field. Pure black outside the circle.

### Group D · Stamps and post (folder `post/`)

**D1 · `stamp_ink_grain`** · 2 variants · 1:1 · white
*Used for the ink of every rubber stamp in the album.*
> Seamless tileable greyscale texture of a rubber stamp's inked impression on paper. Solid black ink broken by uneven pressure: speckles, pinholes, dry patchy voids, and slightly fuzzy edges where the ink soaked in. Scanned flat on white, about half the surface covered, evenly from edge to edge.

**D2 · `stamp_footprints_sheet`** · 2 variants · 4:3 · white
*Used for the pre-chorus (bars 17–20): footprints stamped on the beat, walking the curve the model learned for word positions.*
> A sheet of rubber-stamp impressions in black ink on white paper: eight shoe-sole footprints like those printed in vintage ballroom dance instruction charts. Four are a man's lace-up oxford (two left, two right) and four are a woman's heeled dance shoe (two left, two right). Each is a slightly uneven stamp with ink grain and pressure variation. Arranged in a loose grid with clear white space between them. Flat scan. No arrows, numbers or letters.

**D3 · `stamp_postmark_sheet`** · 2 variants · 4:3 · white
*Used for the slide (bar 67), if the director approves it: a postmark ring lands on room 4417.*
> A sheet of four postal cancellation marks in black ink on white paper, each a rubber-stamp impression. Each mark is a blank circular double ring with nothing inside it, beside a set of six parallel wavy cancellation lines. Real stamp texture: uneven ink, a slightly heavier edge, small gaps. The rings are completely empty: no letters, no numbers, no date. Each mark separated by white space. Flat scan.

**D4 · `postage_frames`** · 2 variants · 16:9 · black
*Used album-wide: the frames of the three stamps that seal each track (thumbnails, chapter cards, the hub).*
> Three blank postage stamps standing upright side by side on a pure black background. Each has a deckled perforated edge, an intricate engraved guilloche border in a single ink colour (one deep Klein blue, one oxblood red, one slate teal), and an empty white centre panel. No portrait, no picture, no lettering, no numerals. Flat scan, sharp.

**D5 · `stamp_vignette_t1`, `stamp_vignette_t2`, `stamp_vignette_t3`** · 2 variants each · 1:1 · white
*Used for the pictures inside the three track stamps.*

Shared prompt; replace `[subject]` for each id:
> A miniature intaglio line engraving like a classic postage-stamp vignette: single dark ink on white, fine parallel and cross-hatched burin lines, rich tonal depth from line density alone. The subject: [subject]. Centred, square, no border, no text.

| id | [subject] |
|---|---|
| `stamp_vignette_t1` | one small white flower on a long thin stem, its head slightly bowed |
| `stamp_vignette_t2` | a circular rose window of twelve petal-shaped glass panes, seen straight on |
| `stamp_vignette_t3` | a plain door standing ajar with a small square window at head height, light falling through the gap |

### Group E · Period web (folder `web/`)

**E1 · `captcha_noise`** · 3 variants · widest available (21:9, else 16:9)
*Used for the jukebox (bar 66): the CAPTCHA a human hand types "yes" into. The word itself is drawn in code.*
> The background band of an early-2000s web captcha with nothing written on it: pale lilac and grey noise, scratchy random lines, smudges, dots and faint curving strokes. Slightly blurry and compressed-looking, as a wide horizontal strip. No letters, symbols or anything readable.

### Group F · Metal (folder `metal/`)

**F1 · `iris_blade_metal`** · 2 variants · 1:1
*Used for the iris diaphragm that closes like an eyelid (softmax, bars 27–28). The blades are drawn in code and filled with this.*
> Seamless tileable texture of blued steel: deep blue-black with fine circular machining marks, faint scratches and a soft oily sheen. Photographed flat under even light, evenly detailed.

### Group G · Film (folder `film/`)

**G1 · `bubble_chamber_film`** · 2 variants · 16:9
*Used for verse 1 (bars 13–16): the film the particle tracks curl across.*
> Background of a vintage bubble-chamber photograph with no particle tracks: a dark liquid field with soft uneven illumination, fine film grain, dust and a few scratches, and small faint plus-shaped reference marks spaced regularly across the frame. Slight vignette. Greyscale.

---

## When you finish

Write a short report in `2/Simulations/lib/art/REPORT.md`:

- Every file you saved, grouped by folder.
- Any file marked `_REJECT`, and why it failed.
- The model name Antigravity used.
- Anything in a prompt that the model could not do.

**The full set:** 23 ids, 53 images.

| Group | Ids | Images |
|---|---|---|
| A, plate | 5 | 12 |
| B, glass | 4 | 10 |
| C, heat and crystal | 4 | 10 |
| D, stamps and post | 7 (D1–D4, plus three vignettes) | 14 |
| E, period web | 1 | 3 |
| F, metal | 1 | 2 |
| G, film | 1 | 2 |
