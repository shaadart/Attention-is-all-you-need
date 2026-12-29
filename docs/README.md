# Documentation

The machine never sings the word "no" on this album, and its last word is "maybe". Rules like that one live here, with the lyrics, the film plans and the look of every screen.

Start with [`album/Lyrics.md`](album/Lyrics.md) for what the songs mean, then [`direction/Track2_Direction.md`](direction/Track2_Direction.md) for how a request becomes a strike. The Album Bible is the oldest document and still the best guide to mood, but its keys, tempos and lyrics have been overtaken by the sessions.

## `album/`: concept, lyrics and video bible

- [`album/Album_Bible.md`](album/Album_Bible.md): Core thesis, three-act narrative, track-by-track musical identity, chord progressions, lyrics, and visual themes.
- [`album/Lyrics.md`](album/Lyrics.md): Current lyrics for all three tracks, the rules they follow, and where each word is first sung. Replaces the lyric drafts in the Album Bible and Track 2's Step C.
- [`album/Attention Is All You Need Video Bible.html`](album/Attention%20Is%20All%20You%20Need%20Video%20Bible.html): Interactive 10-tab HTML Video Bible with schematics, palettes, asset specs, and timings synced to the Ardour sessions. Source URL: [`album/Video_Bible_Source.txt`](album/Video_Bible_Source.txt).

## `direction/`: film, animation and clues

- [`direction/Videography.md`](direction/Videography.md): Music video treatment, shot lists, hardware/Blender Eevee plan, release order, and open decisions.
- [`direction/Track2_Videography.md`](direction/Track2_Videography.md): Film plan for Track 2, re-timed to the v8 markers.
- [`direction/Track2_Direction.md`](direction/Track2_Direction.md): *The letter, the night, the gap*: replaces the typed command everywhere it appears, with numbers measured on GPT-2 small.
- [`direction/Animation_Direction_T2_T3_Reveal.md`](direction/Animation_Direction_T2_T3_Reveal.md): Animation direction for the Track 2 observation room and Track 3 reveal (`Models/Track2_Track3_Observation_Reveal.blend`).
- [`direction/Clue_Ledger.md`](direction/Clue_Ledger.md): Every hidden clue (invisible on first watch, at most one per section) and where it appears.

## `klein_plates/`: the look of the screens and the Nerd Cut

- [`klein_plates/Klein_Plates_Fix_Prompt.md`](klein_plates/Klein_Plates_Fix_Prompt.md): The art bible: phased visual plan for `screens/simulations/` and `screens/studio/`.
- [`klein_plates/Klein_Plates_Image_Prompts.md`](klein_plates/Klein_Plates_Image_Prompts.md): Image prompts (companion to the fix prompt, §1.1); `screens/simulations/_build/art.py` draws every image id procedurally.
- [`klein_plates/Klein_Plates_Overnight_Report.md`](klein_plates/Klein_Plates_Overnight_Report.md): Status report of the Klein Plates pass (2026-11-22).

## `ui/`: Screen Studio specs

- [`ui/PRODUCT.md`](ui/PRODUCT.md): Product scope and narrative rules for `screens/studio/`.
- [`ui/DESIGN.md`](ui/DESIGN.md): Design system and visual tokens for `screens/studio/`.

> **Note:** Where `Album_Bible.md` conflicts with what is actually built in an Ardour session (for example Track 3's key/bridge chords or Track 1/2 edits), the Ardour session is the source of truth.
