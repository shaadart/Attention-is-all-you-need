# Track 2 "Attention Is All You Need" — Step B (v2, short): the music, no lyrics yet

E major · 128 BPM · 4/4 · 73 bars · slide to 64 · **2:21.5 to the cut, 2:36.5 with pre-roll, ring, silence and Track 3's downbeat.**
Singer range used: E2–E4 (hook top note B3). The discarded v1 long version was deleted in the 2026-11-12 cleanup (it remains in git history).

Files:
- `midi/` — one file per part, each with the full tempo map and section markers named after the video beats. `00_ALL_PARTS.mid` has everything.
- `midi/CHORD_CHART_and_TIMES.txt` — the chart with bar → time.
- `mockup_GM_rough.wav` — General-MIDI render for structure and timing. No drone, no real clicks or crowd, no sound design.
- `src/gen_track2_v2.py` — regenerates all of the above.

Clocks: **song time** = from bar 1. **Video time** = song time + 0:10 (the pre-roll).

---

## 0. The idea that organises everything: the song is a game that gains resolution

The machine boots in a tiny speaker and ends in a stadium. Every section is wider, brighter and higher-resolution than the one before, and nothing comes back smaller until the roof opens. This is the "opens up as it moves ahead" rule, built into four things at once:

| Section | Sample-rate feel | Stereo width | Top end (master low-pass) | Who is in the room |
|---|---|---|---|---|
| Pre-roll + Intro | 8-bit: chip arp in 8ths, bit-crushed clicks, mono | mono | 4 kHz | the building |
| Verse 1 | chip arp silent, Rhodes only | narrow (30%) | 6 kHz | him alone with her words |
| Pre-chorus | arp in 16ths, robot choir counting | 50% | 8 kHz | the grid |
| Chorus 1 | kit, bass, guitar; choir joins halfway | 80% | 12 kHz | the floor, then only her (softmax) |
| Verse 2 | pressure: toms, shaker, distorted kit layer | 80% | 12 kHz | the furnace |
| Chorus 2 | **crowd roar**, full choir | 100% | 16 kHz | everyone |
| Lift | one instrument per floor; floors 5–8 strip back to choir + clicks (he looks down) | 100% | 16 kHz | the lift |
| Final | biggest: crowd, choir, chip, toy piano | 100% | 16 kHz | the jukebox |
| Slide | everything leaves; low-pass closes to **8 kHz** | collapses to mono | 8 kHz = Track 3 | the roof |

In Ardour this is one automated ACE EQ high shelf and one width control on the master, plus the arrangement.

---

## 1. Chord chart

Rule of the key: **no D natural until bar 71** (E7sus4). Voicings: Rhodes = right hand without root; Pad = low block; bass plays the root.

| Chord | Bass | Rhodes | Pad | Role |
|---|---|---|---|---|
| A6/9#11 | A drone | E3 G#3 B3 D#4 F#4 | A3 C#4 F#4 B4 | intro chord: Emaj9 over the A drone = A Lydian; the D# is the Track 1 "wrong note" seed |
| Emaj9 / Emaj7 | E | G#3 B3 D#4 F#4 / G#3 B3 D#4 E4 | E3 G#3 B3 (D#4) | verse home |
| E6/9 | E | G#3 B3 C#4 F#4 | E3 G#3 B3 C#4 | chorus home, no 7th, all sun |
| C#7 | C# | F3 G#3 B3 C#4 | C#3 F3 G#3 B3 | **VI7 = Track 3's A→F#7**; the F natural is the chorus's sweet wrong note |
| F#m9 | F# | A3 C#4 E4 G#4 | F#3 A3 C#4 E4 | |
| G#m7 | G# | B3 D#4 F#4 G#4 | G#3 B3 D#4 F#4 | |
| Amaj9 | A | C#4 E4 G#4 B4 | A3 C#4 E4 G#4 | |
| B7sus4 / B13sus | B | E3 A3 B3 F#4 / A3 B3 E4 G#4 | B3 E4 F#4 A4 / B3 E4 A4 | the jazz dominant that never says D# |
| X6/9 (lift) | X | 3-5-6-9 above the root, E3 → Eb4 | root triad + 6 | one per floor |
| Fmaj7 | F | A3 C4 E4 F4 | F3 A3 C4 E4 | the 13th floor that does not exist |
| **E7sus4** | E1 | A3 B3 D4 E4 | E3 A3 B3 D4 | the outro: first D natural, held over the A drone |

| Bars | Song time | Section | Chords (numbers = bars) |
|---|---|---|---|
| 1–8 | 0:00 | Intro | — (4) · A6/9#11 (2) · Emaj9 (1) · E (½) C#7 (½) |
| 9–16 | 0:15 | Verse 1 | Emaj7 (3) · G#m7 (1) · Amaj9 (2) · F#m9 (1) · B7sus4 (1) |
| 17–20 | 0:30 | Pre-chorus | F#m9 · G#m7 · Amaj9 · B7sus4 (1 each: ii–iii–IV–V walking up, a preview of the lift) |
| 21–28 | 0:37.5 | Chorus 1 | E6/9 (3) · C#7 (1) · F#m9 (2) · B13sus (2) |
| 29–36 | 0:52.5 | Verse 2 (furnace) | Emaj7 (3) · **Amaj9 alone (bar 32, layer norm)** · F#m9 (1) · G#m7 (1) · Amaj9 (1) · B7sus4 (1) |
| 37–44 | 1:07.5 | Chorus 2 | E6/9 (3) · C#7 (1) · F#m9 · G#m7 · Amaj9 · B13sus (1 each: the changes speed up, the spotlight narrows) |
| 45–56 | 1:22.5 | Lift | E6/9 F6/9 F#6/9 G6/9 G#6/9 **A6/9 Bb6/9** B6/9 C6/9 C#6/9 D6/9 Eb6/9 (1 each) |
| 57–58 | 1:45 | Top | Fmaj7 (1) · B7sus4 (1, sag 128→113) |
| 59–68 | 1:49 | Final (jukebox) | E6/9 (3) · C#7 (1) · F#m9 · G#m7 · Amaj9 (1 each) · B7sus4 (bar 65 TARGET) · B13sus (66 CONFIRMED) · B13sus→ (67 EXECUTING, 3-2-1) · E (68 YES) |
| 69–72 | 2:07.8 | Slide 128→64 | E (1) · A6/9#11 (1) · E7sus4 (2) |
| 73 | 2:17.8 | Held, 64 BPM | E7sus4 (1 bar = 3.75 s) |
| — | 2:21.5 | Cut → E6 ring 3 s → silence 2 s | |
| — | 2:26.5 (v 2:36.5) | **Track 3** | A major |

Chords and the 2-bar hook never line up (3-1-2-2 against 2-2-2-2), so the voice floats.

---

## 2. Melodies (E major; beats counted inside a 2-bar phrase)

**Hook** (2 bars, 4× per chorus): **B3** (beat 1, 1.5) · G#3 (2.5, 0.5) · A3 (3, 0.75) · E3 (4, 0.75) · **F#3** (5, 2 beats) · F#3 F#3 (7.5, 8; stutter) · G#3 (8.5, pickup). Degrees 5–3–4–1 | 2. This is Track 3's toy-piano cell 5–3–4–1 | b2 with the last note lifted to the 2nd and Track 3's own rhythm (long–short–med–med | long). Sung in the chest at B3; the bright octave is a chop (+12) of your own take.
*Alternative:* E3 (1) · B3 (2) · A3 (3) · G#3 (4) · F#3 (5–6) · E3 F#3 (8, 8.5). Degrees 1–5–4–3 | 2.

**Verse** (four 2-bar phrases, 8 bars): all phrases start off the beat, 8th-note stabs, one short held note at the end.
1. G#3 G#3 F#3 **E3** (beats 2.5, 3, 3.5, 4) — 3 3 2 1
2. B3 C#4 B3 **G#3** (5.5, 6, 6.5, 7) — 5 6 5 3
3. E3 F#3 G#3 **B3** (1.5, 2, 2.5, 3; B3 held 1.5) — 1 2 3 5
4. C#4 B3 G#3 E3 **E2** (5.5, 6, 6.5, 7, 8) — 6 5 3 1 1: the last word splits down an octave to E2, the lowest note in the song.
Verse 2 is the same tune under pressure; phrase 2 is silent for the calm bar (bar 32).
*Alternative:* pentatonic rising 1–2–3–5–6 then 5–3–2, 3–3–4–3–1, 1–2–3 with a drop to B2.

**Pre-chorus** (4 bars): one note, **B3**, rhythm halving: quarters (bar 17), 8ths (18), 16ths grouped in threes (19: counting, the Track 1 seed), then bar 20: B3 (1.5) A3 (0.5) G#3 (1) = the **5–4–3**. The chords walk up under the fixed note so B3 is 4th, 3rd, 2nd, root in turn.

**Lift** (12 bars): three notes per floor on beats 1, 2, 3 (1, 1, 1.5 beats): **root, 2nd, 3rd** of each floor's chord, from E2 F#2 G#2 (floor 1) to Eb3 F3 G3 (floor 12). A murmur that becomes a full voice. Same three syllables every floor.

**Final** (10 bars): hook ×3 staccato (every note 0.3 beats, air between: one jukebox key per word). Bar 65 **B3** (TARGET) · bar 66 **G#3** (CONFIRMED) · bar 67 **A3 A3 A3** on beats 2, 3, 4 (3 · 2 · 1) · bar 68 **E3 held** (yes). The hook taken apart into its first three notes and its resolution.

**Slide**: optional whispered **E3** over E7sus4 (bars 71–72). The only note in the last 15 seconds if sung.

---

## 3. Rhythm section (16-step grids; x hit, o open, . rest)

| Section | Kick | Snare | Clap | Hats | Extra |
|---|---|---|---|---|---|
| Intro 1–2 | — | — | — | — | drone only |
| Intro 3–4 | — | — | — | — | **key clicks** random → settling onto the 16th grid |
| Intro 5–7 | — | — | — | clicks on 8ths = the hats | chip arp 8ths, Rhodes arpeggio |
| Intro 8 | `x...x...x...x...` | — | `....x.......x...` | disco | crash; crowd murmur |
| Verse 1 | `x.......x..x....` | — | `............x...` | 8ths | rim on step 7, odd bars |
| Pre | `x...x...x...x...` | — | `....x.......x...` | 8ths → 16ths | snare pickup `..............xx` bar 20 |
| Chorus | `x...x...x...x...` | `....x.......x...` | `....x.......x...` | disco (closed 16ths, `..o...o...o...o.`) | crash bar 1 |
| Chorus 1 bars 27–28 (softmax) | same | same | same | **open hats only** | Rhodes and chip drop to nothing; gasp sample |
| Verse 2 | `x...x...x...x..x` | `....x..x....x...` (ghost from bar 33) | `....x.......x...` | 16ths | toms steps 4/12 from bar 33, shaker on off-16ths from bar 34, velocity rising |
| Bar 32 | — | — | — | — | **silence**: drone + one Amaj9 |
| Lift floors 1–4, 9–12 | four | back | back | disco | crash per floor, louder each; snare roll `.............xxx` from floor 9 |
| Lift floors 5–8 | `x.......x.......` | — | — | open only | he looks down: the floor thins |
| Top 57 | `x.......x.......` | — | — | **3-against-4** `x..x..x..x..x..x` | music box on the same grid |
| Top 58 | `x.......x.......` | — | `....x.......x...` | — | sag 128→113 |
| Final 59–64 | four | back | back | disco | crash bar 59 |
| 65 TARGET | four | back | back | disco | fill `..............xx` |
| 66 CONFIRMED | `x.......x.......` | `x...............` | `x.......x.......` | — | crash |
| 67 EXECUTING | `x...x...x...x...` | `....x...x...x...` | same | — | crash; hits on 2, 3, 4 = **3 2 1** |
| 68 YES | `x...............` | `x...............` | `x...............` | — | crash; 1-up sound |
| Slide 69 | four | back | back | 16ths | tempo already falling |
| Slide 70–72 | — | — | — | — | drums gone; clicks on 16ths to bar 71 |
| Held 73 | — | — | — | — | projector click on beat 1 |

Swing: off-16ths pushed late by 0.07 beat (hats, chip arp, guitar). Kick/snare/clap straight.

**Bass** (ZynAddSubFX, Track 3's "bass" patch): chorus/intro-8/final `R..O..R.R..O..5.` (disco octave); verse 1 `R.....O.........` plus the root of any mid-bar chord change on beat 3; pre-chorus walking quarters R 5 O 5; verse 2 pumping `R.RO....R.RO..RR`; lift `R.......R...O.a.` where **a** is a chromatic approach note a semitone below the next floor (Track 3's chromatic riff, one step per floor); final bars 65–68 long roots, three pushes on bar 67 beats 2-3-4; slide half notes; held **E1**.

**Rhodes**: intro arpeggio **E3 G#3 B3 D#4 F#4 D#4 B3 G#3** in 8ths over the A drone (the chandelier, Lydian); verse stabs on the "and" of 2 and on 4; pre-chorus stabs 1, 2&, 3, 4&; chorus stabs on all off-8ths answering the hook; silent in the softmax bars; one clean Amaj9 in bar 32; sustained voicings on lift floors 1–4 and 9–12; the arpeggio returns in bar 70 at the falling tempo; E7sus4 held to the cut.

**Chip arp** (square wave): chord tones two octaves up. 8ths in the intro and verse 2, **16ths** everywhere else: the song's resolution literally doubles. Silent in verse 1, in the softmax, on floors 5–8, in the top, from bar 65.

**Pad** (Surge saw with Track 3's switched tremolo): block voicings on every chord; absent in verse 1 and bar 32; rising through the lift.

**Muted guitar**: verse muted roots on steps 2, 5, 8, 10, 13, 15; pre-chorus muted 16ths with octaves on the off-8ths; chorus/lift/final **chank** (3rd + 5th double stop) on the off-8ths with muted roots between; gone in the top, from bar 65, and after bar 69.

**Robot choir** (vocoder or formant choir on chord tones, "ah"): bar 7, her silhouette: the 5–4–3–1 in three octaves of one voice; pre-chorus: staccato chord tones on each beat, counting; chorus 1 from bar 25 (the room opens), every second bar: the chord held plus a high echo of the hook head B4 G#4; lift floors 5–8: the choir carries the three-note phrase alone over a soft chord; bars 65–68: full stack, pulsing 3-2-1 on bar 67; slide bars 71–73: the choir alone holds E7sus4 with the drone.

**Lead synth**: bar 20 beat 4: **G#4 A4 B4** rising triplet (level-up); bar 36 beat 4: **B4 A4 G#4** (Track 3's sitar fall); bar 58 beat 4: G#4 A4 B4 E5; chorus answers B4 G#4 A4 on beats 5.5–6.5 from bar 25; bar 58: the 5–4–3 slowed and detuned through the sag.

**Sitar** (Track 3's DecentSampler): a 5–4–3 flick into every floor, E5 → Eb6. **Toy piano** (Track 3's Dexed): hook head two octaves up, buried, bars 59 and 63; bar 67 clear and alone for a moment: **B5 G#5 A5 E5 | F#5**, the exact shape Track 3 will play as E–C#–D–A | Bb. **Music box**: B5 G#5 E5 on a dotted-quarter grid in bars 3–4 (almost inaudible) and bar 57 (the waltz, Track 1 seed).

**Crowd** (trigger track; record friends or layer a cheer library): murmur bar 8; cheer bar 21; gasp bars 27–28; **roar** bar 37 with applause bars 43–44; a small cheer on each jukebox floor (53–56); roar bar 59; cheers on TARGET and CONFIRMED; **the biggest roar of the song on YES (bar 68)**, cut off by the slide; applause thinning through bar 70, gone by 71.

**Game FX** (trigger track: coin, level-up, select, 1-up, power-down; make them in Surge with square/noise, 8-bit style): a coin on each intro layer (bars 3, 5, 7, 8); level-up into each chorus; a coin per floor; "select" blips as jukebox keys light (floors 9–12) and on TARGET, CONFIRMED, 3, 2, 1; **1-up on YES**; a power-down glide through bars 70–71 as the tempo falls.

**Key clicks** (Track 3's sample): none bars 1–2; random then gridded bars 3–4; dense 5–7 (they are the hats); thin under the kit; rising through verse 2; light in the lift, denser from floor 9; near-constant bars 65–71; stop at bar 72; **projector click** on bar 73 beat 1.

---

## 4. The bridge as a story (bars 45–58, 1:22.5–1:49)

Twelve floors, one bar each, one semitone each. Same three sung notes every floor (root–2–3). What changes is who plays and what the room does: the same dance, wilder, told as a story.

| Floor | Bar | Chord | Who carries the phrase | What happens |
|---|---|---|---|---|
| 1 | 45 | E6/9 | Rhodes + chip arp (8ths) + full kit | the lift doors close; a coin |
| 2 | 46 | F6/9 | same | first floor up; the crowd below gets quieter (crowd send down 3 dB per floor) |
| 3 | 47 | F#6/9 | same + guitar chank | |
| 4 | 48 | G6/9 | same | the chip arp goes to 16ths: speed |
| 5 | 49 | G#6/9 | **robot choir alone** over a soft pad, kick on 1 and 3, open hats | he looks down through the glass: the floor is far away |
| 6 | 50 | **A6/9** | choir | Track 3's key, for one bar |
| 7 | 51 | **Bb6/9** | choir + the **detuned pad layer** | the drawing on the wall, four frames. Track 3's modulation, hidden |
| 8 | 52 | B6/9 | choir, snare roll starts | he looks up again |
| 9 | 53 | C6/9 | Rhodes + chip + kit return, **sitar flick**, select blip, small cheer | the first jukebox key lights |
| 10 | 54 | C#6/9 | + guitar, crash louder | second key |
| 11 | 55 | D6/9 | + lead synth doubling the voice an octave up | third key |
| 12 | 56 | Eb6/9 | everything, snare roll, the loudest crash | the doors open at the top |
| "13" | 57 | Fmaj7 | hats 3-against-4, music box waltz, bass whole note | a floor that should not exist. The 3/4 ghost for Track 1 |
| sag | 58 | B7sus4 | lead plays 5–4–3 slow and detuned; tempo 128→113 | he catches his breath (Track 3's bar 87–88 ritardando, planted). Snap back to 128 on bar 59 |

The whole climb is one melodic idea transposed twelve times, so it is the most repetitive and the most changing part of the song at once. The listener's body stays on one pulse; the room keeps rising.

---

## 5. Arrangement chart

| Bars | Drone | Clicks | Kit | Bass | Rhodes | Chip | Pad | Gtr | Voice | Choir | Crowd | Lead | Sitar | Toy | Mbox | FX |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pre-roll | in at Enter | typing (free) | | | | | | | | | | | | | ghost | |
| 1–2 | ● | | | | | | | | | | | | | | | |
| 3–4 | ● | random→grid | | | | | | | | | | | | | 3 notes | coin |
| 5–6 | ● | = hats | | | arp | 8ths | | | | | | | | | | coin |
| 7 | ● | = hats | | | chord | 8ths | ● | | wordless | 3 oct. | | | | | | coin |
| 8 | ● | thin | ● | ● | stabs | 8ths | ● | | | | murmur | | | | | coin |
| 9–16 V1 | fade | | sparse | half | stabs | — | — | clipped | ● | | | | | | | |
| 17–20 Pre | | thin | 4-floor | walking | stabs | 16ths | ● | 16ths | B3 | counting | | lvl-up b.20 | | | | lvl |
| 21–24 Ch1 | | | disco | octave | stabs | 16ths | ● | chank | hook | | cheer | | | | | |
| 25–26 | | | disco | octave | stabs | 16ths | ● | chank | hook | ● | | answers | | | | |
| 27–28 softmax | | | open only | octave | — | — | ● | chank | hook | ● | gasp | | | | | |
| 29–31 V2 | | rising | 16ths+ghosts | 16ths | stabs | 8ths | ● | clipped | ● | | | | | | | |
| 32 | ● | | — | — | 1 chord | — | — | — | — | | | | | | | |
| 33–36 | | rising | +toms, shaker | 16ths | stabs | 8ths | ● | clipped | ● | | | 5-4-3 b.36 | | | | lvl |
| 37–44 Ch2 | | | disco | octave | stabs | 16ths | ● | chank | hook | ● | **roar** | answers | | | | |
| 45–48 lift | | light | disco | chromatic | sust. | 8→16 | ● | chank | 1-2-3 | | fading | | flick | | | coin |
| 49–52 | | light | kick 1,3 | chromatic | — | — | soft (+detune 51) | — | 1-2-3 | **alone** | | | flick | | | coin |
| 53–56 | | denser | disco+roll | chromatic | sust. | 16ths | ● | chank | 1-2-3 | | cheers | oct. dbl 55–56 | flick | | | coin+select |
| 57 top | | | 3-vs-4 | whole | sust. | — | detuned | — | — | | | | | | **waltz** | |
| 58 sag | | | kick 1,3 | whole | sust. | — | ● | — | — | | | slow 5-4-3 | | | | |
| 59–64 Final | | | disco | octave | stabs | 16ths | ● | chank | staccato hook | ● | roar | answers | | buried | | lvl |
| 65–66 | | dense | fill / hits | long | held | — | ● | — | B3 / G#3 | stack | cheers | | | | | select |
| 67 | | dense | 2-3-4 hits | pushes | held | — | ● | — | A3 ×3 | pulsing | | | | **clear** | | select ×3 |
| 68 YES | | dense | crash | long | held | — | ● | — | E3 held | stack | **biggest roar** | | | | | **1-up** |
| 69 slide | fade in | ● | 16ths | octave | held | — | ● | chank | | | roar cut, applause | | | | | |
| 70 | ● | ● | — | half | **arp** | — | ● | — | | | applause thins | | | | | power-down |
| 71–72 E7sus4 | ● | ● to 71 | — | half | held | — | ● | — | (E3) | ● | — | | | | | |
| 73 held | ● | proj. click | — | E1 | held | — | ● | — | | ● | | | | | | |
| cut | | | | | | | | | | | | **E6 ring** | | | | |

---

## 6. Sound design per part (Ardour; plugin names as in `3/test/master-2.ardour`)

| Part | Source | Chain | Space / level |
|---|---|---|---|
| Drone | Track 3's `AI_drone_A%L/R.wav` (A) | ACE EQ high shelf 2 kHz -12 dB in the intro, automated flat by bar 8; +3 dB shelf at 55 Hz | Mono, centre, 0 dB. Bars 1–9, fade out over 9–12; fade in bar 69, dies in the silence |
| Key clicks | Track 3's `AI_keyclicks6` in a sampler (or the WAV cut to `15_KeyClicks_trigger.mid`) | Pre-roll and bars 3–4: through a bit-crusher (Surge FX or ZynDistortion type 9, drive 124 copied from Track 3's Distorted Drum Bus) at 8-bit; clean from bar 5 | Hard left (mirror of Track 3's recorder). Projector click = one dry sample, centre |
| Kit A | Blonde Bop Drumkit (LV2) | → Drum Bus with **Dragonfly Hall at Track 3's settings** (dry 67, early 20, late 8, size 15.6, predelay 19.6 ms, decay 0.41, width 109) → ACE Compressor 4:1 -18 dB 10/80 ms | Kit slightly left (0.4). Mirror of Track 3's right-hand drums |
| Kit B (verse 2 onwards, lift, final) | Black Pearl Drumkit Multi (LV2) | → Distorted Drum Bus: **Guitarix → CHOWTapeModel → ZynDistortion** copied from Track 3, bus -18 dB, blended under Kit A | Mono, centre-left |
| Bass | ZynAddSubFX, Track 3's "bass" patch | Bass Bus: Track 3's ZynDistortion (type 13) at drive 40 / level 100, bus -6 dB; ACE EQ +2 dB at 60 Hz, -3 dB at 800 Hz | Centre, mono; 2 dB side-chain duck from the kick |
| Chip arp | Surge XT, one square oscillator, no filter, 5 ms attack, 60 ms decay, or Helm square | Bit-depth reduction (Surge "Waveshaper" digital or ZynDistortion type 9 low drive) in the intro only; clean later | Narrow in the intro, widening with the song (pan two detuned copies apart by automation) |
| Rhodes | Surge XT "rhodes 1" state + Dyson compressor (as Track 3), or sfizz Rhodes | ACE EQ -2 dB at 250 Hz; Gxswitched_tremolo at 1/8 | Centre-right (0.6), short Dragonfly plate (size 10, decay 0.3) |
| Pad | Surge XT "SurgeXT 1" state with its tremolo | Instruments bus with Track 3's ZynAlienWah **off** until bar 45, on through the lift, off at 69 | Wide, 30% hall send |
| Detuned layer (bars 51, 57) | second pad instance, -30 cents, LPF 1.2 kHz | | Right, quiet |
| Muted guitar | sfizz clean/nylon or ZynAddSubFX pluck | Guitar Bus: Track 3's **GxAmplifier-X → GxReverb-Stereo (33.5%, room 0.86) → CHOWTapeModel**, copied | Right (0.7), mirror of Track 3 |
| Chank hits | same track, velocity > 85 → Track 3's ACE Delay (synced, dotted, 32% wet) with feedback cut to 20% | | |
| Voice | recorded | ACE Compressor 3:1 -14 dB 5/120 ms → ACE EQ HPF 90 Hz, +2 dB at 3 kHz → 12% Dragonfly Hall (the drum instance) | Centre |
| Vocal chop +12 | the recorded hook, duplicated, Ardour region pitch-shift +12, cut to 16ths on the hook head and the F# tail | HPF 400 Hz; ACE Delay 1/16 40% ping-pong (two copies panned) | Wide, 8 dB under the lead |
| Robot choir | your own "ah" on the chord tones (one note per take, stacked), through a vocoder (Surge XT has one; carrier = Surge saw pad) or TAL-Vocoder; or the pitched-voice stack (+12 / 0 / -12) from bar 7 | ACE EQ HPF 200 Hz; Dragonfly Hall 40%, size 25, decay 1.5 s | Wide; grows from 50% to 100% width across the song |
| Crowd | recorded friends (phone, 10 takes, layered) or a cheer library | HPF 300 Hz, LPF 8 kHz, heavy Dragonfly Hall (size 40, decay 3 s) | Far left + far right, never centre; sent through the master low-pass so it closes with the roof |
| Game FX | Surge XT patches: coin = two square blips B5→E6 10 ms; level-up = G#–A–B–E arpeggio 30 ms per note; select = one 8 ms square at E5; 1-up = E–G#–B–E–G# up fast; power-down = square sweep E4→E2 over 2 s with falling pitch | Dry | Centre, -10 dB |
| Lead synth | Helm (Track 3's "Synth" state), glide 60 ms, or Surge | ACE Delay 1/8 dotted 25% | Right (0.75) |
| Sitar | Track 3's DecentSampler sitar, same preset | GxReverb 20% | Hard right |
| Toy piano | Track 3's Dexed state, exact → copy of Track 3's "toy piano bus" CHOWTapeModel | | Far right, -18 dB; -6 dB for bar 67 |
| Music box | Track 3's DecentSampler glock (the "Glok" track) +12, or Dexed celesta | HPF 1 kHz, Dragonfly 50% | Centre, -20 dB |
| E6 ring | Surge sine at 1318.5 Hz, 3 s release, through CHOWTapeModel, LPF 8 kHz | | Centre, starts on the cut |
| Master | **Copy Track 3's chain**: fader -3.3 dB → ACE EQ (45 Hz -2, 280 Hz -1.5, 3 kHz +1, 10 kHz +2) → ACE Compressor (-16 dB, 2:1, 30/200 ms, knee 6, +2) → x42 limiter (+3 dB, -1 dBTP, 10 ms, true peak). Plus the **resolution automation**: an ACE EQ high shelf (12 kHz) from -24 dB (intro) rising to 0 dB (chorus 2), back to -24 dB by bar 72; a width control (mid/side) from mono to full by the same points | Target -14 LUFS, like Track 3 |

Stereo rule: Track 2 percussion left, lead and guitar right; Track 3 is the mirror. The room flips at the join.

---

## 7. The landing (unchanged from Step A, re-timed)

| Song time (video) | Bar | Event |
|---|---|---|
| 2:07.8 (2:17.8) | 69 | YES's roar is cut by the slide. 128→64 over 4 bars (16 beats, ease-in). Frame to 4:3. Master shelf begins closing. Drone fades in. |
| 2:09.7 (2:19.7) | 70 | Drums out. Clicks alone on 16ths. The Rhodes chandelier arpeggio returns over the A drone at the falling tempo. Power-down glide. Applause thins to nothing. |
| 2:11.9 (2:21.9) | 71 | **E7sus4**: the first D natural of the song. Bass to half notes. Choir holds the chord with the drone. Clicks stop at the end of this bar. |
| 2:17.8 (2:27.8) | 73 | 64 BPM. One bar held (3.75 s). Projector click on beat 1. |
| 2:21.5 (2:31.5) | — | Cut. **E6 ring**, 3 s. |
| 2:24.5 (2:34.5) | — | Silence, 2 s. |
| 2:26.5 (2:36.5) | — | **Track 3**: A-major stack with the drone; the ring was its top. 3.75 s later Track 3's first strum lands on the 64 pulse. |

---

## 8. Ear candy with times (song time; add 0:10 for video)

| Time | Bar | What |
|---|---|---|
| pre-roll | — | each typed character of the command = one bit-crushed click, hard left, no grid; Enter = projector click; music-box ghost under it |
| 0:00 | 1 | drone enters on Enter: the building hums on A, in a tiny speaker (4 kHz) |
| 0:03.75 | 3 | clicks start at random, snap to the 16th grid by bar 5; coin |
| 0:07.5 | 5 | chip arp in 8ths + Rhodes arpeggio with D# over the A drone: chandelier in the wrong key for a bar |
| 0:11.25 | 7 | her silhouette: one voice in three octaves, B–A–G#–E, through the vocoder; coin |
| 0:13.1 | 8 | kick, bass, crowd murmur arrive together on a pulse the pad already pumped |
| 0:15 | 9 | verse: pad and chip vanish, Rhodes stabs only; every phrase chopped to 16ths |
| 0:28 | 16 | the word splits down an octave to E2 |
| 0:30 | 17 | one sung note while the rhythm halves twice; robot choir counts on the beats |
| 0:36.8 | 20 beat 4 | level-up: G#–A–B rising triplet |
| 0:37.5 | 21 | hook; the +12 chop stutters its first syllable in 16ths; crowd cheer |
| 0:43.1 | 24 | C#7: the first F natural, under the hook's A |
| 0:45 | 25 | the room opens: choir and lead answers join |
| 0:48.75 | 27–28 | softmax: Rhodes and chip gone, closed hats gone, open hats only, the hook alone, a gasp |
| 0:58 | 32 | layer norm: one bar of drone + one clean Amaj9 |
| 1:00–1:07 | 33–36 | furnace: toms, shaker, distorted kit layer, the chip back in 8ths grinding |
| 1:07 | 36 beat 4 | Track 3's sitar fall B–A–G# on the lead |
| 1:07.5 | 37 | chorus 2: the crowd roars for the first time; full choir |
| 1:22.5 | 45 | lift: everything up a semitone per bar; a coin per floor; sitar flick into each floor |
| 1:30 | 49–52 | floors 5–8: only the robot choir and a soft pad; he looks down |
| 1:31.9 / 1:33.75 | 50 / 51 | floors A and Bb: Track 3's modulation; the detuned layer touches in on Bb |
| 1:37.5 | 53 | the jukebox keys light: select blips, small cheers, the band returns |
| 1:45 | 57 | the 13th floor: Fmaj7, hats 3-against-4, music-box waltz |
| 1:46.9 | 58 | the sag: tempo falls to 113 with the lead's slow detuned 5–4–3, snaps back |
| 1:49 | 59 | jukebox: the hook word by word, staccato; biggest roar yet |
| 2:00.3 | 65 | TARGET: a single sung B3, select blip, clicks near-constant |
| 2:02.1 | 66 | CONFIRMED: G#3, one crash |
| 2:04 | 67 | EXECUTING: the toy piano plays B G# A E | F# clear and alone for a moment; 3-2-1 on beats 2, 3, 4 |
| 2:05.9 | 68 | YES: E3 held, 1-up sound, the biggest cheer of the song |
| 2:07.8 | 69 | the slide cuts the cheer; the room closes down to Track 3's ceiling |
| 2:11.9 | 71 | E7sus4, the floor opens |
| 2:17.8 | 73 | held at 64; projector click |
| 2:21.5 | — | cut, E6 ring, silence, Track 3 |
