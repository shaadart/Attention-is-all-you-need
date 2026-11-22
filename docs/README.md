# Documentation

Shared creative documents for the album.

## Album & lyrics

- [`Album_Bible.md`](Album_Bible.md) — Core thesis, three-act narrative, track-by-track musical identity, chord progressions, lyrics, and visual themes.
- [`Lyrics.md`](Lyrics.md) — Current lyrics for all three tracks, the rules they follow, and where each word is first sung. Replaces the lyric drafts in the Album Bible and Track 2's Step C.

## Film & animation direction

- [`Videography.md`](Videography.md) — Music video treatment, shot lists, hardware/Blender Eevee plan, release order, and open decisions.
- [`Track2_Direction.md`](Track2_Direction.md) — *The letter, the night, the gap*: replaces the typed command everywhere it appears, with numbers measured on GPT-2 small. Its film plan continues in [`../2/Track2_Videography.md`](../2/Track2_Videography.md).
- [`Animation_Direction_T2_T3_Reveal.md`](Animation_Direction_T2_T3_Reveal.md) — Animation direction for the Track 2 observation room and Track 3 reveal (`Models/Track2_Track3_Observation_Reveal.blend`).
- [`Clue_Ledger.md`](Clue_Ledger.md) — Every hidden clue (invisible on first watch, at most one per section) and where it appears. Kept current by whoever touches a clue.
- [`Indepth Docs/Attention Is All You Need Video Bible.html`](Indepth%20Docs/Attention%20Is%20All%20You%20Need%20Video%20Bible.html) — Interactive 10-tab HTML Video Bible with schematics, palettes, asset specs, and timings synced to the Ardour sessions. Source URL: [`Indepth Docs/Video_Bible_Source.txt`](Indepth%20Docs/Video_Bible_Source.txt).

## Klein Plates (the look of the screens & Nerd Cut)

- [`Klein_Plates_Fix_Prompt.md`](Klein_Plates_Fix_Prompt.md) — The art bible: a phased plan written after a review of `2/Simulations/`, `UI/`, the previz and the Video Bible.
- [`Klein_Plates_Image_Prompts.md`](Klein_Plates_Image_Prompts.md) — Image prompts (companion to the fix prompt, §1.1). `2/Simulations/_build/art.py` draws every image id procedurally.
- [`Klein_Plates_Overnight_Report.md`](Klein_Plates_Overnight_Report.md) — Status of the Klein Plates pass (2026-11-22): what was built, what is still open, and what is not done.

Product and design rules for `UI/` live at the repo root in [`../PRODUCT.md`](../PRODUCT.md) and [`../DESIGN.md`](../DESIGN.md).

> **Note:** Where `Album_Bible.md` conflicts with what is actually built in an Ardour session (for example Track 3's key/bridge chords or Track 1/2 edits), the Ardour session is the source of truth.
>
> Code in `UI/` and `2/Simulations/` cites these files by path in comments, so keep the file names stable.
