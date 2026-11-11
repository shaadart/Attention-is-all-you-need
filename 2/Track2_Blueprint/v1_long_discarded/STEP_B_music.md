# Track 2 "Attention Is All You Need" — Step B: the music (no lyrics yet)

E major · 128 BPM · 4/4 · slide to 64 · Direction 2 from Step A.
Singer range used: **E2–E4** (one octave-and-a-bit drop at E2 in the verse, hook top note B3, nothing above E4 is sung; the high doubles are chops).

Files in this folder:
- `midi/` — one MIDI file per part, all carrying the full tempo map and section markers. `00_ALL_PARTS.mid` has everything; `00_TempoMap_Markers.mid` is tempo + markers only.
- `midi/CHORD_CHART_and_TIMES.txt` — the chart below in plain text with bar → time.
- `mockup_GM_rough.wav` — a General-MIDI render (FluidR3) of the MIDI, for structure and timing only. No drone, no real clicks, no sound design. Do not judge the sound by it.

Two clocks: **song time** starts at bar 1. **Video time** = song time + 0:24 (the free-time pre-roll). All times below are song time unless marked (v).

Import into Ardour: *Session → Import*, pick the MIDI files, "one track per file", and tick "import tempo map" on the first one (Ardour reads the tempo and markers from the file). MIDI note numbers for drums follow General MIDI, which is what Blonde Bop and Black Pearl use (kick 36, snare 38, clap 39, closed hat 42, pedal hat 44, open hat 46, crash 49, ride 51, low tom 45, high tom 50, rim 37, shaker 70).

---

## 1. Chord charts

Durations are in bars (0.5 = two beats). Chords never line up with the 2-bar vocal phrases: the hook starts at bars 41, 43, 45… while the chords change at 44, 45, 47, 49, 52, 53, 54, 55.

**Rule of the key:** no D natural anywhere until bar 121. The flat seventh is the one note the song is saving.

### Voicings (Rhodes = right hand, no root; Pad = low block; bass plays the root)

| Chord | Bass | Rhodes | Pad | Notes |
|---|---|---|---|---|
| Emaj9 | E | G#3 B3 D#4 F#4 | E3 G#3 B3 D#4 | |
| E6/9 | E | G#3 B3 C#4 F#4 | E3 G#3 B3 C#4 | the chorus home chord: no 7th, all sunshine |
| Emaj7 | E | G#3 B3 D#4 E4 | E3 G#3 B3 | verse home |
| E | E | G#3 B3 E4 | E3 G#3 B3 | |
| C#7 | C# | F3 G#3 B3 C#4 | C#3 F3 G#3 B3 | **VI7 = Track 3's A→F#7 move**, the F natural is the first "wrong" note in the chorus |
| C#m7 | C# | E3 G#3 B3 C#4 | C#3 E3 G#3 B3 | |
| F#m9 | F# | A3 C#4 E4 G#4 | F#3 A3 C#4 E4 | |
| F#m7 | F# | A3 C#4 E4 F#4 | F#3 A3 C#4 E4 | |
| G#m7 | G# | B3 D#4 F#4 G#4 | G#3 B3 D#4 F#4 | |
| Amaj9 | A | C#4 E4 G#4 B4 | A3 C#4 E4 G#4 | |
| Aadd9 | A | C#4 E4 B4 | A3 C#4 E4 | |
| **A6/9#11** | A (drone) | E3 G#3 B3 D#4 F#4 | A3 C#4 F#4 B4 | the intro chord: Emaj9 played over the A drone = A Lydian. The D# against A is the Track 1 "wrong note" seed |
| B7sus4 | B | E3 A3 B3 F#4 | B3 E4 F#4 A4 | |
| B13sus | B | A3 B3 E4 G#4 | B3 E4 A4 | |
| Fmaj7 | F | A3 C4 E4 F4 | F3 A3 C4 E4 | the shadow, one bar only |
| **E7sus4** | E (E1) | A3 B3 D4 E4 | E3 A3 B3 D4 | the outro chord, first D natural of the song, held over the A drone |
| X6/9 (lift) | X | 3-5-6-9 above the root, rising from E3 to Eb4 | root triad + 6 | one per floor, E F F# G G# A Bb B C C# D Eb |

### The chart

| Bars | Song time | Section | Chords |
|---|---|---|---|
| 1–4 | 0:00 | Intro A | — (drone A, clicks; no chord) |
| 5–8 | 0:07.5 | Intro B | A6/9#11 (4) |
| 9–12 | 0:15 | Intro C | A6/9#11 (2) · Emaj9 (2) |
| 13–16 | 0:22.5 | Intro D | E (2) · C#7 (1) · F#m7 (0.5) · B7sus4 (0.5) |
| 17–32 | 0:30 | Verse 1 | Emaj7 (3) · G#m7 (1) · Amaj9 (2) · F#m9 (2) · Emaj7 (3) · C#m7 (1) · Aadd9 (3) · B7sus4 (1) |
| 33–40 | 1:00 | Pre-chorus 1 | F#m9 (2) · G#m7 (2) · Amaj9 (1.5) · B7sus4 (0.5) · B13sus (2) |
| 41–56 | 1:15 | Chorus 1 | E6/9 (3) · C#7 (1) · F#m9 (2) · B13sus (2) · E6/9 (3) · C#7 (1) · F#m9 (1) · G#m7 (1) · Amaj9 (1) · B7sus4 (1) |
| 57–72 | 1:45 | Verse 2 (furnace) | Emaj7 (3) · G#m7 (1) · Amaj9 (2) · F#m9 (1) · **Amaj9 alone (bar 64, layer norm)** · Emaj7 (3) · C#7 (1) · Aadd9 (2) · B7sus4 (2) |
| 73–76 | 2:15 | Pre-chorus 2 | F#m9 (1) · G#m7 (1) · Amaj9 (1) · B7sus4 (1) |
| 77–84 | 2:22.5 | Chorus 2 | E6/9 (3) · C#7 (1) · F#m9 (2) · B13sus (2) |
| 85–96 | 2:37.5 | Lift | E6/9 · F6/9 · F#6/9 · G6/9 · G#6/9 · **A6/9 · Bb6/9** · B6/9 · C6/9 · C#6/9 · D6/9 · Eb6/9 (1 bar each) |
| 97–100 | 3:00 | Top of the lift | Emaj7 (2) · Fmaj7 (1) · B7sus4 (1, with the 2-bar sag 128→113 across 99–100) |
| 101–116 | 3:07.8 | Final chorus | E6/9 (3) · C#7 (1) · F#m9 (2) · B13sus (2) · E6/9 (3) · C#7 (1) · F#m9 (1) · G#m7 (1) · E (2, bars 115–116) |
| 117–124 | 3:37.8 | Outro slide 128→64 | E (2) · A6/9#11 (2) · E7sus4 (4) |
| 125–126 | 3:57.5 | Held, 64 BPM | E7sus4 (2) |
| — | 4:05 | Cut → E6 ring 3 s → silence 2 s | |
| — | 4:10 | **Track 3 begins** (v 4:34) | A major |

Note on the lift: floors 6 and 7 are **A6/9 and Bb6/9**. That is Track 3's A → Bb modulation, planted in the middle of the climb (bars 90–91, song 2:46.9–2:50.6). The chart's second half speeds up its chord changes (3-1-2-2 then 3-1-1-1-1-1) so the chorus feels like it is narrowing: the spotlight.

---

## 2. Melodies

Rhythm notation: beat.position inside a 2-bar phrase (beats 1–8), note lengths in beats. Degrees are in E major.

### The hook (2 bars, repeats 8× per 16-bar chorus)

| Beat | Note | Degree | Length | Comment |
|---|---|---|---|---|
| 1 | **B3** | 5 | 1.5 | long, open vowel |
| 2.5 | G#3 | 3 | 0.5 | |
| 3 | A3 | 4 | 0.75 | |
| 4 | E3 | 1 | 0.75 | |
| 5 (bar 2, beat 1) | **F#3** | 2 | 2 | the landing note. Track 3's toy piano lands a semitone lower (Bb in A = b2). Here it is the sweet 2nd over F#m9 / B13sus |
| 7.5, 8 | F#3 F#3 | 2 | 0.25 each | stutter (the chop takes over here) |
| 8.5 | G#3 | 3 | 0.5 | pickup into the next repeat |

This is Track 3's cell **5–3–4–1 | b2** turned into **5–3–4–1 | 2**, with Track 3's own rhythm (long–short–med–med | long). Sung an octave below where a tenor would put it, so it sits in the chest; the +12 chop puts the bright version on top.

**Hook alternative:** E3 (1) · B3 (1) · A3 (0.75) · G#3 (1) · | F#3 (2) · rest · E3 F#3 (0.5 each). Degrees 1–5–4–3 | 2. Same notes, rising first. Use this if the first version feels too close to Track 3 when sung.

### Verse 1 melody (clipped, 4 two-bar phrases; sung twice for 16 bars)

| Phrase | Beats | Notes | Degrees | Length each |
|---|---|---|---|---|
| 1 | 2.5 · 3 · 3.5 · 4 | G#3 G#3 F#3 E3 | 3 3 2 1 | 0.25 0.25 0.25 0.75 |
| 2 | 5.5 · 6 · 6.5 · 7 | B3 C#4 B3 G#3 | 5 6 5 3 | 0.25 0.25 0.25 1 |
| 3 | 1.5 · 2 · 2.5 · 3 | E3 F#3 G#3 B3 | 1 2 3 5 | 0.25 0.25 0.25 1.5 |
| 4 | 5.5 · 6 · 6.5 · 7 · 8 | C#4 B3 G#3 E3 **E2** | 6 5 3 1 1 | 0.25 0.25 0.25 0.5 0.75 |

Every phrase starts off the beat and is mostly 8th-note stabs with a short held last note: words breaking into pieces. Phrase 4's last word drops an octave to **E2**: the word splits in two (one token becomes two). That E2 is in your range and is the lowest note in the song.

**Verse alternative:** pentatonic rising 1–2–3–5–6 (E3 F#3 G#3 B3 C#4) in phrase 1, then 5–3–2 (B3 G#3 F#3), then 3–3–4–3–1 (G#3 G#3 A3 G#3 E3), then 1–2–3 and a drop to **B2**. Smoother, less staccato; use if the first reads too robotic.

### Pre-chorus (8 bars) — "her rhythm"

One note, **B3** (the 5th), and only the rhythm changes, finer each 2 bars: quarter notes (bars 33–34), 8ths (35–36), 16ths grouped in threes (37–38: a 3-against-4 "counting" pattern, Track 1 seed), then a rising A3 B3 C#4 D#4 in bar 39 and the **5–4–3 pickup B3 A3 G#3** in bar 40. The chords walk up F#m9 → G#m7 → Amaj9 → B under the fixed note so the same B3 is 4th, 3rd, 2nd, root in turn. Pre-chorus 2 is the same compressed to 4 bars.

### Lift (12 bars) — one floor per bar

Three notes per bar on beats 1, 2, 3 (1, 1, 1.5 beats): **root, 2nd, 3rd of each floor's chord**, starting **E2 F#2 G#2** on floor 1 and climbing one semitone per floor to **Eb3 F3 G3** on floor 12. The whole climb is E2 → G3, inside your range, from a murmur to a full voice. Same three syllables every floor (Step C).

### Final chorus (16 bars) — the jukebox

Bars 101–112: the hook, but every note is staccato (0.3 beats) with air between: one word per note, one glowing jukebox key per word. Bars 113–116: one note per bar, the hook disassembled into its three first notes and its resolution: **B3** (bar 113, "3") · **G#3** (114, "2") · **A3** (115, "1") · **E3 held 3 beats** (116, the yes).

### Outro

Optional held **E3** (bars 121–124, song 3:45.9–3:57.5) over E7sus4: the root of the dominant and the 5th of Track 3's tonic. If sung, it is the only note in the last 20 seconds and should be nearly whispered.

---

## 3. Rhythm section

### Drums (16-step grid per bar; x = hit, o = open hat, . = rest; steps are 16ths 1–16)

| Section | Kick | Snare | Clap | Hats | Extra |
|---|---|---|---|---|---|
| Intro B/C (5–12) | — | — | — | closed 8ths `x.x.x.x.x.x.x.x.` (these are the key clicks, see §6) | music-box ghost in bars 3–4 |
| Intro D (13–16) | `x...x...x...x...` | — | `....x.......x...` | disco: closed 16ths, open on `..o...o...o...o.` | crash on bar 13 |
| Verse 1 | `x.......x..x....` | — | `............x...` | closed 8ths | rim click step 7 every even bar |
| Pre-chorus | `x...x...x...x...` | — | `....x.......x...` | 8ths for 2 bars, then straight 16ths | snare pickup `..............xx` in the last bar |
| Chorus | `x...x...x...x...` | `....x.......x...` | `....x.......x...` | disco (closed 16ths + open off-8ths) | crash bar 41 / 77 / 101 |
| Chorus 1 bars 53–56 (softmax) | same | same | same | **open hats only** `..o...o...o...o.`, closed hats gone | the floor empties around the hook |
| Verse 2 (furnace) | `x...x...x...x..x` (extra 16th on odd bars) | `....x..x....x...` (ghost at 8 from bar 63) | `....x.......x...` | straight 16ths | toms at steps 4 and 12 from bar 65, shaker on every off-16th from bar 69; velocity rises bar by bar |
| Bar 64 (layer norm) | — | — | — | — | **silence**: only the drone and one Rhodes chord |
| Lift | `x...x...x...x...` | `....x.......x...` | same | disco | crash on beat 1 of every floor, louder each floor; snare roll `.............xxx` from floor 9 |
| Top 97–98 (shadow) | `x.......x.......` | — | — | **3-against-4**: hats every 3 sixteenths `x..x..x..x..x..x` | music box on the same grid |
| Top 99–100 (sag) | `x.......x.......` | — | `....x.......x...` | — | tempo 128 → 113 |
| Final chorus 101–112 | as chorus | | | disco | |
| Bar 113 | `x...x...x...x...` | `....x.......x...` | | disco | fill `..............xx` |
| Bars 114, 115 | `x...............` | `x...............` | `x...............` | — | crash, then nothing: "3", "2" |
| Bar 116 | `x.......x...x.x.` | `x...............` | | — | crash on "1", three kicks run into the slide |
| Outro 117–118 | `x...x...x...x...` | `....x.......x...` | | 16ths | tempo already falling |
| Outro 119–124 | — | — | — | — | drums gone; clicks on 16ths carry the grid |
| Held 125–126 | — | — | — | — | projector click on bar 126 beat 1 |

Swing: every off-16th (the "e" and "a") is pushed late by 0.07 beat (≈33 ms at 128). This is in the MIDI. It applies to hats and muted guitar only; kick, snare and clap stay straight.

### Bass (ZynAddSubFX patch from Track 3's "bass" track, see §6)

| Section | Pattern (16 steps) | Notes |
|---|---|---|
| Intro | none until bar 13 | |
| Intro D / Chorus / Final | `R..O..R.R..O..5.` | disco octave: root on 1, octave on the "a" of 1, root on "and" of 2, root on 3, octave on "a" of 3, 5th on "and" of 4 |
| Verse 1 | `R.....O.........` + root of a mid-bar chord change on beat 3 | long root (1.5 beats), octave on the "and" of 2; half the floor missing |
| Pre-chorus | quarter notes R 5 O 5 | walking, locked to the grid: the bass "finds the beat" |
| Verse 2 | `R.RO....R.RO..RR` | pumping 16ths, pressure |
| Lift | `R.......R...O.a.` | root, root, octave, then a **chromatic approach note** (a semitone below the next floor) on the "and" of 4: Track 3's chromatic riff, one step per floor |
| Top | whole-note roots | |
| Outro 117–118 | `R..O....R..O....` | |
| Outro 119–124 | half notes, root only | half time |
| Held | **E1** for both bars | the floor |

Range: E1–D#2 for roots (A1 = 45), octaves up to D#3.

### Rhodes (Surge XT, Track 3's "rhodes 1" patch, or sfizz Rhodes)

- Intro B: arpeggio, one note per 8th, **E3 G#3 B3 D#4 F#4 D#4 B3 G#3** over the A drone (the chandelier; the D# against A is the Lydian "wrong note").
- Verse: two short chord stabs per bar on the "and" of 2 and on 4 (steps 7 and 13), 0.4 beat long, swung.
- Pre-chorus: stabs on 1, "and" of 2, 3, "and" of 4.
- Chorus: stabs on all four off-8ths (steps 3, 7, 11, 15), 0.3 beat: it answers the hook in the gaps.
- Bar 64: one clean Amaj9, whole bar, alone with the drone.
- Lift: one sustained voicing per floor, rising.
- Outro bars 119–120: the intro arpeggio returns at the falling tempo (the chandelier again, slower), then the E7sus4 voicing A3 B3 D4 E4 held to the cut.

### Muted guitar (sfizz guitar or ZynAddSubFX pluck → Track 3's GxAmplifier-X → GxReverb)

- Verse: single muted root notes on steps 2, 5, 8 (5th), 10, 13, 15 (5th): clipped, like the vocal.
- Pre-chorus: muted root 16ths with the octave on every "and" of 2 and 4; builds.
- Chorus / Lift / Final / Outro to bar 118: **chank** on the off-8ths (steps 3, 7, 11, 15): a double stop of 3rd + 5th, 0.2 beat; muted root on the remaining off-16ths at low velocity.
- Silent in intro, bar 64, top of the lift, bars 113–116, outro after 118.

### Pad (Surge XT saw, Track 3's "SurgeXT 1" patch with its tremolo)

Sustained block voicings following every chord change; absent in verse 1 (so the Rhodes stabs are the only harmony) and in bar 64. Rises in velocity through the lift. In the outro it holds the E7sus4 to the cut.

### Lead synth (Surge or Helm, bright square/saw with glide)

- The **5–4–3 pickup B4 A4 G#4** as triplet-ish 8ths on the last beat before every chorus (bars 40 and 76): Track 3's sitar E–D–C# gesture.
- In every chorus repeat: the hook's first three notes an octave up (B4 G#4 A4) on beats 5.5, 6, 6.5: an answer after the voice.
- Bars 99–100 (the sag): the 5–4–3 slowed to 2 + 2 + 4 beats, detuned, as the tempo drops.

### Sitar (Track 3's DecentSampler sitar)

On the last beat of every floor of the lift, a 5–4–3 flick (three 16th-ish notes) from the top of the chord into the next floor, climbing E5 → Eb6. Twelve flicks, each a semitone higher.

### Toy piano (Track 3's Dexed patch)

Final chorus, bars 101, 105, 109: the hook's first five notes two octaves up, far right, buried. Bar 113: once, clearly, **B5 G#5 A5 E5 | F#5**: the exact shape Track 3 will play as E–C#–D–A | Bb. The listener hears the toy at the moment the jukebox spells TARGET.

### Music-box / celesta (Track 1 seed)

- Bars 3–4 (under the clicks, very quiet): **B5 G#5 E5** (5–3–1) on a dotted-quarter grid.
- Bars 97–98 (the shadow): the same three notes cycling on the dotted-quarter grid with the 3-against-4 hats. This is the waltz Track 1 will later "originate".

### Key clicks (Track 3's `AI_keyclicks6` sample in a sampler, or the audio file cut on the grid)

A trigger track (`12_KeyClicks_trigger.mid`, note C4) on a 16th grid with varying density: 0 in bars 1–2, sparse in 3–4, dense in 5–12 (they are the hi-hat until the kit arrives), thinning when the drums enter, rising again through verse 2, near-constant in bars 109–122, stopping at bar 123. Bar 126 beat 1 carries a second note (C#4) = the single **projector click**.

---

## 4. Arrangement chart

| Section (bars) | Drone | Clicks | Hats | Kick/Snare | Bass | Rhodes | Pad | Guitar | Voice | Chop +12 | Lead | Sitar | Toy | Music box |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Pre-roll (free) | in at Enter | typing | | | | | | | | | | | | ghost |
| Intro A 1–4 | ● | sparse | | | | | | | | | | | | 3 notes |
| Intro B 5–8 | ● | = hats | | | | arp | | | | | | | | |
| Intro C 9–12 | ● | = hats | | | | chords | ● | | wordless 5–4–3 | | | | | |
| Intro D 13–16 | ● | thin | ● | ● | ● | | ● | | | | | | | |
| Verse 1 17–32 | fade | | 8ths | kick sparse, clap on 4 | half | stabs | — | clipped | ● | call/resp. | | | | |
| Pre 33–40 | | thin | → 16ths | 4-floor | walking | stabs | ● | 16ths | B3 rhythm | | pickup b.40 | | | |
| Chorus 1 41–56 | | | disco | ● | octave | stabs | ● | chank | hook | ● | answers | | | |
| 53–56 softmax | | | open only | ● | ● | | ● | | hook | ● | | | | |
| Verse 2 57–72 | | rising | 16ths | ● + ghosts, toms, shaker | 16ths | stabs | ● | clipped | ● louder | | | | | |
| bar 64 | ● | | | | | 1 chord | | | | | | | | |
| Pre 2 73–76 | | thin | 16ths | ● | walking | stabs | ● | 16ths | B3 | | pickup b.76 | | | |
| Chorus 2 77–84 | | | disco | ● | octave | stabs | ● | chank | hook | ● | answers | | | |
| Lift 85–96 | | light | disco | ● + crash/floor | chromatic | sustained | ● rising | chank | 1-2-3 climb | | | flick/floor | | |
| Top 97–98 | | | 3-vs-4 | kick 1,3 | whole | sustained | soft + **detuned layer** | | | | | | | waltz |
| Top 99–100 sag | | | | kick 1,3, clap | whole | sustained | | | | | slow 5–4–3 | | | |
| Final 101–112 | | dense from 109 | disco | ● | octave | stabs | ● | chank | staccato hook | ● | answers | | buried | |
| 113 | | ● | disco | fill | octave | stabs | ● | | B3 "3" | | | | **clear** | |
| 114–115 | | ● | | one hit each | long root | held | ● | | G#3 "2", A3 "1" | | | | | |
| 116 | | ● | | crash + 3 kicks | long | held | ● | | E3 "yes" | | | | | |
| Outro 117–118 | fade in | ● | 16ths | ● | octave | held | ● | chank | | | | | | |
| 119–120 | ● | ● | | | half | **arp returns** | ● | | | | | | | |
| 121–124 E7sus4 | ● | ● to 122 | | | half | held | ● | | optional E3 | | | | | |
| Held 125–126 | ● | proj. click | | | E1 | held | ● | | | | | | | |
| Cut | | | | | | | | | | | **E6 ring** | | | |

---

## 5. Sound design per instrument (Ardour)

Plugin names are the ones in `3/test/master-2.ardour`. Where a Track 3 track is named, copy its plugin state (Ardour: right-click the processor → Copy, paste into the new track).

| Part | Source | Chain | Space |
|---|---|---|---|
| Drone | Track 3's `AI_drone_A%L/R.wav` (pitch A) | ACE EQ: high shelf 2 kHz -12 dB in the intro, opened by automation to flat by bar 13; low shelf +3 dB at 55 Hz | Mono centre, 0 dB. Bars 1–16, fade out over 17–20; fade in from bar 117, cut at the end |
| Key clicks | `AI_keyclicks6` sample, or the WAV sliced to the trigger MIDI | Dry. A gate keyed from the trigger track if you use the long file | **Hard left** (mirror of Track 3's recorder); when they become hats, a touch of Dragonfly Hall early reflections |
| Kit A (intro → chorus 2) | Blonde Bop Drumkit (LV2) | → Drum Bus: **Dragonfly Hall at Track 3's exact settings** (dry 67, early 20, late 8, size 15.6, predelay 19.6 ms, decay 0.41) → ACE Compressor 4:1, -18 dB, 10 ms / 80 ms (glue), no ZynDistortion yet | Kit panned **slightly left** (0.4), the mirror of Track 3's right-hand drums |
| Kit B (verse 2 pressure layer, lift, final) | Black Pearl Drumkit Multi (LV2) | → Distorted Drum Bus: **Guitarix → CHOWTapeModel → ZynDistortion** copied from Track 3's "Distorted Drum Bus 1", bus fader -18 dB, blended under Kit A | Mono, centre-left. Enters bar 65, full from the lift |
| Bass | ZynAddSubFX, Track 3's "bass" patch | → Bass Bus with Track 3's ZynDistortion (type 13) but **drive 40, level 100**, bus fader -6 dB, then ACE EQ low shelf +2 dB at 60 Hz, bell 800 Hz -3 dB | Centre, mono, side-chained 2 dB duck from the kick |
| Pad | Surge XT, Track 3's "SurgeXT 1" state (keep the Gxswitched_tremolo) | → Instruments bus: ZynAlienWah from Track 3 **off** until the lift, on from bar 85 (the river of light wobbles), off at bar 117 | Wide stereo, 30% Dragonfly Hall send |
| Detuned layer (bars 97–98 only) | Second instance of the pad, Surge pitch -30 cents, LPF 1.2 kHz | | Right, quiet |
| Rhodes | Surge XT "rhodes 1" state + Dyson compressor (as in Track 3), or sfizz Rhodes | ACE EQ bell 250 Hz -2 dB; Gxswitched_tremolo at 1/8 note | Centre-right (0.6). Short plate: Dragonfly Hall size 10, decay 0.3 |
| Muted guitar | sfizz nylon/clean or ZynAddSubFX pluck | → Guitar Bus: Track 3's **GxAmplifier-X → GxReverb-Stereo (33.5% wet, room 0.86) → CHOWTapeModel** copied as is | Right (0.7), mirror of Track 3 |
| Guitar chank | same track, velocity > 85 → ACE Delay copied from Track 3's "Guitar Chords Bus" (synced, dotted, 32% wet, 76% feedback) but **feedback 20%** | | |
| Voice (lead) | recorded | ACE Compressor 3:1, -14 dB, 5 ms / 120 ms → ACE EQ high-pass 90 Hz, bell 3 kHz +2 dB → Dragonfly Hall 12% (same instance as drums) | Centre |
| Vocal chop +12 | the recorded hook, duplicated, Ardour region pitch-shift +12 (rubberband), cut on the 16th grid to `07_Vocal_Chop_plus12.mid` | ACE EQ high-pass 400 Hz; ACE Delay 1/16, 40% feedback, ping-pong by panning two copies L/R | Wide, 8 dB under the lead |
| Wordless intro voice (bars 9–12) | the lead singer humming B3–A3–G#3–E3, pitch-shifted **+12 and -12** and layered (three octaves of one voice) | Dragonfly Hall 60% wet, size 30, decay 2 s | Wide. Her silhouette in the doorway |
| Lead synth | Helm (Track 3's "Synth" state) with glide 60 ms, or Surge | ACE Delay 1/8 dotted 25% | Right (0.75) |
| Sitar | Track 3's DecentSampler sitar, same preset | GxReverb 20% | Hard right, mirror of Track 3's centre |
| Toy piano | Track 3's Dexed state, exact | → a copy of Track 3's "toy piano bus" CHOWTapeModel | Far right, -18 dB under the final chorus; -8 dB for bar 113 |
| Music box | DecentSampler glockenspiel from Track 3's "Glok" track, transposed +12, or Dexed celesta | ACE EQ high-pass 1 kHz; Dragonfly Hall 50% | Centre, -20 dB |
| E6 ring | a sine (Surge, one oscillator) at E6 = 1318.5 Hz with 3 s release, through CHOWTapeModel for a little grit, low-passed at 8 kHz | None | Centre. Starts exactly on the cut |
| Master | **Copy Track 3's master chain**: fader -3.3 dB → ACE EQ (45 Hz -2, 280 Hz -1.5, 3 kHz +1, 10 kHz +2) → ACE Compressor (-16 dB, 2:1, 30/200 ms, knee 6, makeup +2) → x42 limiter (+3 dB in, -1 dBTP, 10 ms, true peak) | Target -14 LUFS integrated | |
| The ceiling | A master-bus ACE EQ high shelf (12 kHz) automated from 0 dB at bar 117 to -24 dB at bar 124: Track 2's open top end closes down to Track 3's | | |

Stereo rule: Track 2's percussion sits left, its lead and guitar right. Track 3 is the opposite. When Track 3 starts, the room flips.

---

## 6. The weird bits (ear candy), with times

| Song time (video) | Bar | What |
|---|---|---|
| pre-roll (0:00–0:24 v) | — | Room tone, slowed voices. Each typed character of `ELIMINATE TARGET 4417` is one key-click sample, dry, hard left, **on no grid**; the Enter key is the projector-click sample. Under it, almost inaudible: the three music-box notes B5 G#5 E5. |
| 0:00 (0:24 v) | 1 | The drone enters with the Enter key: the building hums on A. Nothing else for 2 bars. |
| 0:03.75 (0:28 v) | 3 | Clicks begin, sparse and random, then settle onto the 16th grid by bar 5: the floor tiles flicker on in no order, then in order. |
| 0:07.5 (0:31 v) | 5 | Rhodes arpeggio with a D# against the A drone: the chandelier is in the wrong key for one bar until your ear re-hears A as the 4th. |
| 0:15 (0:39 v) | 9 | Her silhouette: one voice in three octaves at once (+12 / 0 / -12), B–A–G#–E, panning slowly left to right across the four bars. |
| 0:22.5 (0:46 v) | 13 | Kick arrives on a pulse the pad has already been pumping for 8 bars (side-chain from a silent kick track in bars 5–12). |
| 0:30 (0:54 v) | 17 | Pad disappears for the whole verse: only Rhodes stabs, clicks and a sparse kick. Her words shatter: every vocal phrase cut to 16ths. |
| 0:44 (1:08 v) | 24 | First word-split: the vocal drops an octave to E2 mid-word (phrase 4). Repeat at bar 32. |
| every 2 bars in verse 1 | 17–32 | The "oh / ah" chop on beats 4 and 4.5: E4 → C#5 (Track 3's recorder call), pitched from your own voice. |
| 1:00–1:15 (1:24–1:39 v) | 33–40 | One sung note (B3) while the rhythm halves its length every two bars: quarters, 8ths, 16ths-in-threes. Counting. |
| 1:14.5 (1:38.5 v) | 40 beat 4 | The 5–4–3 pickup (B–A–G#) on the lead synth, triplet, glide. Track 3's sitar gesture at speed. |
| 1:15 (1:39 v) | 41 | Hook enters and the first 4 sixteenths of the +12 chop stutter the first syllable (B4 ×4, fading): the word splits in half. Every chorus repeat. |
| 1:20.6 (1:44.6 v) | 44 | C#7: the first F natural in the song, under the hook's A3. A sweet wrong chord for one bar, eight times in the song. |
| 1:37.5–1:45 (2:01.5–2:09 v) | 53–56 | Softmax: closed hats vanish, only open hats on the off-beats; Rhodes stops; the hook keeps going. Everything else is taken from the room and given to her. |
| 1:58 (2:22 v) | 64 | Layer norm: total silence for one bar except the drone and one clean Amaj9. Then the furnace restarts louder. |
| 2:07.5 (2:31.5 v) | 69 | A shaker on every off-16th from here: smoke. |
| 2:37.5–3:00 (3:01.5–3:24 v) | 85–96 | The lift: everything transposes up a semitone every bar, 12 times. The bass plays a chromatic approach note into each floor. The sitar flicks 5–4–3 at the top of each floor. A crash on every floor, louder each time. |
| 2:46.9–2:50.6 (3:10.9–3:14.6 v) | 90–91 | Floors A and Bb: Track 3's modulation hidden in plain sight. The detuned pad layer touches in here only (the drawing on the wall). |
| 3:00 (3:24 v) | 97–98 | Top of the lift: home chord, but the hats go 3-against-4 and the music box plays its waltz figure. The 3/4 ghost for Track 1. |
| 3:03.75 (3:27.75 v) | 99 | Fmaj7 for one bar (the 13th floor that doesn't exist) and the tempo sags to 113 across bars 99–100 with the lead's slow 5–4–3: Track 3's bar 87–88 ritardando, planted. Snaps back to 128 on bar 101. |
| 3:07.8 (3:31.8 v) | 101 | Jukebox: the hook returns staccato, one word per note, a gap after each. |
| 3:22.8 (3:46.8 v) | 109 | `TARGET`: clicks go near-constant. Toy piano creeps in far right. |
| 3:30.3 (3:54.3 v) | 113 | `EXECUTING`: the Dexed toy piano plays B G# A E | F#, clear, once. Track 3 will play E C# D A | Bb. |
| 3:32–3:36 (3:56–4:00 v) | 114–116 | 3 · 2 · 1: one hit, one word, one chord per bar, air between. "1" lands on E with a crash and three kicks that fall straight into the slide. |
| 3:37.8 (4:01.8 v) | 117 | Slide begins (128 → 64 over 8 bars, ease-in: slow at first, fast at the end). The master high shelf starts closing. The drone fades in. |
| 3:41.6 (4:05.6 v) | 119 | Drums out. Clicks alone on the 16th grid, slowing with the tempo. The Rhodes chandelier arpeggio comes back over the A drone, at the falling tempo. |
| 3:45.9 (4:09.9 v) | 121 | **E7sus4.** The first D natural of the entire song. The floor opens. Bass to half notes. |
| 3:54 (4:18 v) | 123 | Clicks stop. Pad, Rhodes, bass, drone only. Tempo passing 70. |
| 3:57.5 (4:21.5 v) | 125–126 | 64 BPM. Two bars held. Nothing moves. Projector click on bar 126 beat 1. |
| 4:05 (4:29 v) | — | Cut. E6 ring, 3 s, decaying through tape. |
| 4:08 (4:32 v) | — | Silence, 2.0 s, digital black. |
| 4:10 (4:34 v) | — | Track 3: A-major stack with the drone; Track 2's E6 is now the top of Track 3's chord. 3.75 s later Track 3's strum arrives on the 64 pulse Track 2 ended on. |

---

## 7. What the mockup does and doesn't show

`mockup_GM_rough.wav` plays the MIDI through General MIDI sounds: structure, harmony, melodies, grooves, the lift, the sag, the slide and the held chord are all audible and correctly timed (4:05 to the cut). It has no drone, no real clicks, no vocal chop processing, no sound design, no pre-roll, no E6 ring, no silence and no Track 3 after it. Use it to check the bones, not the flesh.

Known places to listen for in the mockup: the lift at 2:37.5, the shadow and sag at 3:00, the countdown at 3:30, the slide from 3:37.8.
