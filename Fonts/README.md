# Fonts: the typefaces of *Attention Is All You Need*

The robot's crayon hand is generated with `seed=34`, because its training is 34% complete. The letter in Track 3 is set in a typewriter face worn down by 1,204 days of use.

There are six typefaces here, one for each voice in the films: the boot screen, the classroom stencil, the club, the letter, the subtitles and the crayon. One Python script draws them all from scratch and writes them as `.ttf` for the desktop and `.woff2` for the browser.

## Quick overview

| Font file (`Fonts/dist/`) | Family name | Style | Main use in the trilogy |
|---|---|---|---|
| [`AIAYN-Monitor16.ttf`](dist/AIAYN-Monitor16.ttf) | `AIAYN Monitor 16` | 16×16 pixel-grid CRT monospace with 45° beam chamfers, slashed `0`, crossed `7`, `█▓▒░`, `★` | Boot screen (`SHAAD! BOOT SEQUENCE`), laptop prompt (`> SAFETY LAYER: OFF`), Track II softmax logs, Track III CCTV (`CAM 01 DESK · REC DAY 1204`) |
| [`AIAYN-Room4417.ttf`](dist/AIAYN-Room4417.ttf) | `AIAYN Room 4417` | Octagonal 45°-chamfered military/school stencil monospace (straight segments, low-poly) | Physical 3D props (`MONITOR` badge, door plate `4417`, rack units `01`–`12`), Track I classifier (`song 0.12 · picture 0.97`), Track II architect's map |
| [`AIAYN-HerClub.ttf`](dist/AIAYN-HerClub.ttf) | `AIAYN Her Club` | High-contrast Art-Deco / Disco display with horizontal attention prism slice and diamond dots | Track II `T2_CHR_Her` 1.6m spinning column (`YES / I / WILL / TAKE / ME UP...`), jukebox predictions (`TARGET`, `CONFIRMED`, `yes`), title cards |
| [`AIAYN-Dovecote.ttf`](dist/AIAYN-Dovecote.ttf) | `AIAYN Dovecote` | Mechanical slab-serif typewriter monospace with 1,204-day worn steel-ferrule organic strike | Track III **Dovecote** letter pad (`To: you`, typed/erased lyrics, `Yours truly, AI_`) |
| [`AIAYN-TwentySeven.ttf`](dist/AIAYN-TwentySeven.ttf) | `AIAYN TwentySeven` | **Human × Machine intersection**: proportional humanist curves with squared 16px dots and machine-chamfered joints | Video subtitles & lyric captions across all three acts (4:3 master + 9:16 Reels center-third safe zone) and Track I memorial archive credit roll |
| [`AIAYN-Crayon4417.ttf`](dist/AIAYN-Crayon4417.ttf) | `AIAYN Crayon 4417` | Primary-school double-pass marker/crayon hand (`seed=34` for 34% training complete) | Track I `GOOD JOB!` banner experiments, classroom pinboard notes, naive hand overlays |

## Files in this folder

- [`build_fonts.py`](build_fonts.py): Pure-Python parametric font generator and binary `.ttf` + `.woff2` compiler.
- [`specimen.html`](specimen.html): Interactive browser lab: live-editable type cards, 4:3 + 9:16 Reels subtitle safe-zone tester, Boot Screen simulator, Club wall preview, and Dovecote letter pad.
- [`dist/`](dist/): Compiled `.ttf`, `.woff2`, and [`preview_sheet.png`](dist/preview_sheet.png).

## Rebuilding and experimenting

Edit any parameter in `FONT_SPECS` at the bottom of [`build_fonts.py`](build_fonts.py) (`sw` stroke weight, `thin` contrast, `serif` slab length, `naive` hand jitter, `stencil_gap`, `chamfer`, `xh` x-height) and run:

```bash
python3 Fonts/build_fonts.py
```

## Installing locally (for DaVinci Resolve or the desktop)

```bash
cp Fonts/dist/*.ttf ~/.local/share/fonts/ && fc-cache -f
```
