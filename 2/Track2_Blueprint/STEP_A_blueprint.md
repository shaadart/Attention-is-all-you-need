# Track 2 "Attention Is All You Need" — Step A: Concept and Blueprint

Everything below is derived from the Track 3 forensics (`../track3/TRACK3_FORENSICS_REPORT.md`), not from the Bible.

---

## 1. Tempo, key and mode

### Tempo: 128 BPM, 4/4, ending on 64

128 is Track 3's real tempo and the video's tempo. The ending slide goes **128 → 64**, not 128 → 80.

Why 64: Track 3 has no kick for its first 1:33. Its only pulse is the strummed chord every half bar, which is a pulse of exactly **64 per minute** (0.9375 s). If Track 2 decelerates to 64, the listener's foot is already tapping Track 3's pulse when Track 3 starts. The join is felt in the body, not heard as a tempo change. 80 (the Bible's number) relates to nothing in Track 3's opening; it only matches Track 3's *final* tempo. If the animator has already timed Movement 3 to 80, the slide can end at 80 and the last two bars of silence absorb the difference; 64 is better.

Track 3's own slide (bars 118–121, 128 → 80 over four bars) will then be heard as a shorter echo of Track 2's eight-bar slide: the album slows down twice, the second time faster.

### Key: three candidates (see section 6 for the full directions)

| | Home key | What Track 3's A becomes | Last chord of Track 2 | Risk |
|---|---|---|---|---|
| Direction 1 | **A** | The same home, now empty | E7sus4 (V) | Same key as Track 3 for 4½ + 3¾ minutes |
| Direction 2 (recommended) | **E** | The IV, heard as a resolution because the outro turns E into a dominant | E7sus4 (I7sus4 = V of A) | None musical; vocal range must be checked |
| Direction 3 | **F# Dorian** | The bIII, the relative major, "the sun comes up" | E7sus4 (bVII7sus4) | Dorian reads cooler, less euphoric |

In every direction the **drone pitch is A** (Track 3's drone sample), so the building hums the same note in both songs. In Direction 2 that drone is the 4th of the key: a sus colour under the whole intro that resolves only when Track 3 begins.

### Mode

Bright major with Lydian and Mixolydian colour; Dorian only on the ii chord. The flat seventh (D natural in E) is **held back until the outro**: it is the one note that turns home into a dominant, and it enters exactly when the spotlight swings up through the roof. Darkness elsewhere is limited to:
- one passing chord a semitone up (the Track 3 lift, planted),
- a detuned layer for four bars at the top of the lift,
- the bII in the bridge climb.

---

## 2. Section map

128 BPM, 1 bar = 1.875 s. A tempo-free pre-roll precedes bar 1. Timestamps are approximate for the pre-roll and exact from bar 1 onward (relative to bar 1 = 0:24).

| Time | Bars | Section | Length | Video beat | Model stage |
|---|---|---|---|---|---|
| 0:00–0:24 | — | **Pre-roll** (free time) | ~24 s | Security footage; `> SAFETY LAYER: OFF`; the bouncer leaves; `ELIMINATE TARGET 4417`; Enter | The prompt is typed |
| 0:24 | 1–16 | **Intro** | 16 bars | The club wakes: drone (bar 1), clicks → hats (bar 3), Rhodes (bar 5), wordless voice (bar 9), drums + bass (bar 13) | The prompt arrives |
| 0:54 | 17–32 | **Verse 1** | 16 bars | Words shatter into tiles; tiles become stars | Tokens → embeddings |
| 1:24 | 33–40 | **Pre-chorus** | 8 bars | A pulse runs through the stars | Positional encoding |
| 1:39 | 41–56 | **Chorus 1** | 16 bars | Floor lights up; mirror ball; spotlight narrows | Attention, multi-head, softmax |
| 2:09 | 57–72 | **Verse 2 (the furnace)** | 16 bars | Gauges spike, smoke. Bar 64: one bar of calm (layer norm). Then again. | Feed-forward + layer norm |
| 2:39 | 73–76 | **Pre-chorus 2** | 4 bars | The pulse again, shorter | Position (second pass) |
| 2:46 | 77–84 | **Chorus 2** | 8 bars | Only her in the room | Softmax |
| 3:01 | 85–96 | **Bridge: the lift** | 12 bars, one floor per bar | Glass lift, 12 floors, river of light | 12 stacked layers, residual stream |
| 3:24 | 97–100 | **Top of the lift (the shadow)** | 4 bars | 4417's tile touches the child's drawing for four frames | Residual stream carries everything |
| 3:31 | 101–116 | **Final chorus (the jukebox)** | 16 bars | Every word glows; one is picked; `TARGET` (bar 109) `CONFIRMED` (bar 111) `EXECUTING` (bar 113); 3-2-1 on bars 114–116 | Prediction, sampling, autoregression |
| 3:50 | — | *(Movement 3 begins inside the final chorus)* | | Log lines, hangar light, crate on rails | |
| 4:01 | 117–124 | **Outro: the slide** | 8 bars, 128 → 64 (~22 s) | Spotlight through the roof; frame snaps to 4:3; satellite view; reticle; pixelation | The output |
| ~4:23 | 125–126 | **Held chord** | 2 bars at 64 (~7.5 s) | The hole, the smoke, the classroom, the projector clicks once | |
| ~4:31 | — | **Ring, then silence** | E6 ring ~3 s, silence 2 s | `OUTPUT GENERATED`; cursor | |
| ~4:36 | — | **Track 3 begins** | | | |

Total ≈ 4:36 including the pre-roll. Chord durations inside sections are deliberately odd (3 + 5, 5 + 3, 6 + 2 bars) so the vocal lines never land with the harmony; the chord charts in Step B carry those.

---

## 3. The DNA plan

| # | From Track 3 | Transformed into | Appears |
|---|---|---|---|
| 1 | **Toy-piano hook E–C#–D–A \| Bb** (5–3–4–1 \| b2) | **The sung hook**, same scale degrees in Track 2's key, bright and fast, **last note raised to the 2nd** (in E: B–G#–A–E \| F#). The listener learns the shape with a happy ending. Track 3 plays it with the ending bent down a semitone. | Chorus, every 4 bars; final chorus one word per note |
| 2 | **The A → F#7 move** (I → VI7) | Chorus chord 2 is **VI7** (in E: C#7). The ear learns "home then a bright wrong dominant" at 128 with a kick; Track 3 does it without one | Chorus |
| 3 | **Drone A, never stops** | The **same sample** (`AI_drone_A`), low-passed, is the first sound after Enter: the building humming. Returns under the outro and dies in the silence; Track 3's first sound is it coming back | Intro bars 1–4, outro |
| 4 | **Key clicks on 16ths** | The hand typing the command in the pre-roll (dry, close), then **the hi-hat** (the clicks fed into a gate/sampler, panned left), then the vocal stutter trigger | Pre-roll, bars 3–end |
| 5 | **Half-bar strum, no kick** | Side-chained pad pumping every two beats in the intro before the kick exists; the kick arrives on top of a pulse the listener already knows | Intro bars 5–12 |
| 6 | **Sitar / recorder 5–4–3** (E–D–C#) | Synth lead pickup into every chorus (in E: B–A–G#), and sitar itself as ear candy in the lift | Chorus pickups, bridge |
| 7 | **Recorder call** (two notes up a sixth every two bars) | Vocal-chop call and response "oh / ah" in verse 1 | Verse 1 |
| 8 | **Chromatic riff** (8th-note chromatic scale) | The bridge's bass line: the lift climbs one semitone per bar, the chromatic riff played one note per floor | Bridge |
| 9 | **Ritardando before the key change** (bars 87–88) | A two-bar sag (128 → 113, snap back) before the final chorus; the big slide at the end is then a known gesture, bigger | Bars 99–100 |
| 10 | **A → Bb semitone lift** | Planted twice: as floors 6–7 of the lift (A then Bb, in Direction 2 these are exactly bars 90–91), and as a one-beat bII chord in the final chorus | Bridge, final chorus |
| 11 | **Bass: ZynAddSubFX → ZynDistortion** | Same patch, same distortion, but octave disco pattern and the bus at a sane level | Everywhere |
| 12 | **Dexed toy-piano patch** | Plays the hook once, far right, buried under the last chorus | Final chorus |
| 13 | **Dragonfly Hall (drums) and GxReverb (guitar) at Track 3's settings** | Same instances, same settings, on Track 2's drum and guitar buses: one room for the album | Mix |
| 14 | **No energy above 8 kHz** | Track 2 is wide open to 16 kHz until bar 117; the slide closes a low-pass down to Track 3's ceiling over 8 bars | Outro |
| 15 | **Drums right, recorder left** | Mirror image in Track 2: percussion left, lead right. The album flips sides when Track 3 starts | Mix |
| 16 | **-14 LUFS, -1 dBTP, same master chain** | Identical chain, same loudness | Master |

### Seeds for Track 1 (motif ledger, to be originated later)

| Seed | Placed in Track 2 | Track 1 will "originate" it as |
|---|---|---|
| A **music-box figure**: the hook cell played on a celesta/music-box patch, 3 notes, in 3/4 feel (dotted-quarter grid over the 4/4) | Pre-roll, under the typing, almost inaudible; and the four-bar shadow | Its first melody |
| A **3/4 ghost**: for the 4-bar shadow the hats play a 3-against-4 pattern (dotted-eighth hats) | Bars 97–100 | Its waltz |
| A **projector click** sound (single, dry) | The Enter key in the pre-roll is this sound | Its slide projector |
| The **"wrong note"** (a raised 4th against the chord) | The Lydian #4 in the intro Rhodes voicing | Its G# against E minor |

---

## 4. The landing: last 30 seconds of Track 2 + first 10 seconds of Track 3

Designed as one continuous event. Times are from the start of the slide (bar 117).

| Time | Bar | Track 2 does | What Track 3 will pick up |
|---|---|---|---|
| 0:00 | 117 | Final chorus ends on the hook's last word. **Slide begins: 128 → 64 over bars 117–124**, one tempo step per beat (32 steps, roughly 2 BPM each). Frame snaps to 4:3. The low-pass starts closing (16 kHz → 8 kHz by bar 124). | The dark top end of Track 3 |
| 0:04 | 119 | Kick and snare drop out. Hats thin to the bare key-click sample, on 16ths, still on grid. Bass goes half-time, root only. | Key clicks on 16ths continue identically in Track 3 |
| 0:08 | 121 | Chord changes to **E7sus4** (E A B D), voiced wide: bass E1, Rhodes A3 B3 D4, pad E4 A4 B4, top E6. First appearance of the D natural in the whole song. The Track 3 drone sample (A) fades in underneath, so the chord is really E7sus4 over A: the A is already there, waiting. | The A drone, the A1 sub, the E partials |
| 0:14 | 123 | Clicks stop one bar before the end. Pad and bass hold. Tempo now ≈ 70. | |
| ~0:22 | 125–126 | **Tempo 64. Held chord, 2 bars (7.5 s).** Nothing moves. The projector clicks once (the single dry click sample) on the downbeat of bar 126. | Track 3's first strum will arrive on this same 64-pulse |
| ~0:29 | — | **Cut.** Everything stops except a **ringing E6 (1318 Hz)**, sine-plus-a-little-tape, ~3 s decay. E is the 5th of A: it is already a loud partial in Track 3's first second (E4, E5 measured at 0 and -4 dB). The ring is the note that survives the explosion and becomes Track 3's pad. *(The video treatment says "ringing F#". F# is not in Track 3's opening chord and would clash with the A stack; E is the correct note. If the animator wants a visual on F#, make the ring E with a faint F# an octave down, 12 dB quieter.)* | |
| ~0:32 | — | **Silence, 2.0 s.** True digital silence. | |
| ~0:34 | T3 0:00 | **Track 3 begins**: the A-major stack (A1, A3, C#, E) and the drone. The E6 ring is now heard as having been the top of this chord. E7sus4 → A = V → I, delayed by silence. | |
| | T3 0:01 | Sitar E7–D7–C#7: the 5–4–3 pickup Track 2 used before every chorus, now alone | |
| | T3 0:03.75 | Strummed A on the 64-pulse Track 2 ended on | |
| | T3 0:05.6 | Toy-piano hook E–C#–D–A: Track 2's sung hook, same first four notes | |
| | T3 0:07.5 | …\| Bb over F#7: the note Track 2 sang as the 2nd, now a semitone lower | |
| | T3 0:11.25 | Bass A1 | |

Tempo bookkeeping for Ardour: 8 bars × 4 beats = 32 tempo events from 128 down to 64 at bar 125 (the per-beat ramp Track 3 already uses, so it will feel like the same hand did both). Bar 125 = 64 constant. Session end after bar 126 plus the ring and silence as audio regions beyond the tempo map.

---

## 5. Conflicts with the Bible / the video plan, and the fix

| Conflict | Proposal |
|---|---|
| Video: tempo falls to 80 | Fall to 64 (Track 3's audible pulse). If the animatic is locked to 80, fall to 80 and let the silence absorb it. |
| Video: ringing F# | Ring on E (in Track 3's chord). Optional faint F# below it. |
| Bible: Track 2 in A minor / A Dorian | A minor would make "the best night of its life" sound sinister. Major (E or A) or Dorian in F# only. |
| Bible: final chord E7sus4 | Kept. It works in all three directions. |
| Bible: 4/8 time | 4/4. The "4/8 feel" is just 8th-note hats. |
| Video: the 4-bar shadow during the lift | Moved to the top of the lift (bars 97–100), right after floor 12, so the climb is unbroken and the shadow sits where the drawing is touched. Floors 6–7 (A, Bb) get a detuned layer only. |

---

## 6. Three directions (pick one)

### Direction 1 — "Neon A" (closest DNA)
Home key A major, Lydian intro (D# in the Rhodes), chorus A – F#7 – Bm – E (Track 3's exact chords at 128 with a four-on-the-floor kick). Hook cell E–C#–D–A–B, sung a 5th above the baritone range (E4–B4). The lift climbs A → Bb → B … → A an octave up, so the first floor is Track 3's modulation. Sound: 80s synth-pop drive, big saw pads, octave bass, gated snare, Rhodes comping 9ths and 13ths, muted guitar 16ths, swung hats. Risk: 8 minutes of the album in A. Reward: when Track 3 opens, the listener is in the same room with the lights off, and every chord in Track 3 is a chord they danced to.

### Direction 2 — "E, then the floor drops" (recommended)
Home key E major. The whole song avoids D natural; the chorus is E – C#7 – F#m – B (the Track 3 move, I–VI7–ii–V, a fourth up). The drone A sits under the intro as a sus4 the song never resolves. The lift climbs E → F → F# → … → D# → E (12 floors, one semitone each), passing through A and Bb at floors 6–7 where the only shadow lives. In the outro the first D natural turns E into E7sus4, the floor drops, and Track 3's A arrives as the resolution the whole song was walking toward. Hook cell B–G#–A–E–F# (sung D4–B4 for a tenor, or down an octave with a chopped double up high). Sound: same neon drive as Direction 1 but jazzier: Rhodes with a tremolo (the Gx tremolo from Track 3), muted jazz guitar through Track 3's GxAmplifier-X and GxReverb, brushed-sounding swung 16th hats made from the key-click sample, vocal stutters cut on the 16th grid, a sitar flourish at the top of each floor. Reward: two home keys a fourth apart, so the songs sound different and still resolve into each other; the moment the flat seventh appears is the exact moment the video leaves the club.

### Direction 3 — "F# Dorian jazz-house" (the weird one)
Home F# Dorian (F# G# A B C# D# E): the relative minor of A with a raised 6th, so it is minor on paper and sunny in the ear. Chorus F#m9 – B13 – E maj7 – C#7sus. Everything Track 3 does in A major is heard here from the vi: the bass walks, the Rhodes plays 11ths, the hats are swung hard, the kick is deep house rather than synth-pop. The lift climbs F# → F#. The outro moves to E7sus4 (the bVII, already in the key), and Track 3's A major enters as the relative major: the night ends and the sun comes up on an empty room. Hook cell on the same degrees in F# Dorian: C#–A–B–F#–G#. Risk: a minor-mode home can read as "sinister" to a casual ear even with the raised 6th, which the brief forbids. Reward: the jazziest, strangest, most "club inside a machine" version, and the biggest contrast with Track 3.

My recommendation: **Direction 2**. It satisfies every hard requirement, gives the two songs different homes, and makes the single biggest harmonic event of the album (the D natural that opens the floor) coincide with the single biggest visual event (the spotlight leaving the roof).

---

## 7. Questions whose answers change Step B

1. Direction 1, 2 or 3.
2. Who sings and their comfortable range (the hook sits D4–B4 in Direction 2; a baritone would sing it an octave down with a chopped high double).
3. Slide to 64 or to 80.
4. Ring on E (recommended) or keep the video's F#.
