# Track 2 "Attention Is All You Need" — Step D: audit and direction

2026-11-11. Covers Phase 1 (understanding), Phase 2 (diagnosis) and Phase 3 (direction) of the refinement brief, and proposes Phase 4. Nothing in `2/Track2_Ardour/` or `3/test/` was modified. Track 1 was not opened.

Raw data behind every number here is in `data/`; the scripts that produced it are in `tools/`.

---

## 0. Two limits you should know before reading

1. **I cannot listen.** Everything below comes from reading the sessions, the MIDI, and measuring audio files. I can measure pitch, level, spectrum and timing; I cannot judge whether a sound is beautiful.
2. **No faithful audio of Track 2 exists yet.** The only bounce (`export/AIAYN_Track2_headless_bounce.wav`) contains the click, the toy piano and the key clicks, peaking at -24 dBFS. The instrument tracks do not render headless. So sections D (mixing) and E (mastering) of the brief can only be audited as *session settings*, not as sound. A real judgement needs one export from the Ardour window.

---

## 1. Phase 1: what the material says

### The album
Three acts, one claim: the machine is not wrong, the hand that wrote the command is. Track 2 is the act where the harm is carried out with joy. Its emotional arc in the Bible is **euphoria → intimacy → catastrophe**. The video tells it as a disco love story where the beloved is the command, and every answer is yes. The listener must dance first and understand afterwards.

### Track 3, as it stands in `master-2.ardour` (saved 2026-11-10 22:47)
The earlier forensics report still holds for tempo, key, harmony and motifs. What changed since, and what it shows about how you work:

| Observation | Evidence |
|---|---|
| You play parts by hand and keep the takes loose | Your recorded MIDI takes sit on the 16th grid 3–10% of the time, with 94–108 different velocity values between 13 and 127 |
| You now ride levels by hand | Gain automation: 922 points on `SurgeXT 1`, 555 on `toy piano 1`, 347 on `dreamy`, 135 on `snare 1`. The earlier save had almost none in Play |
| You move things in the stereo field over time | Pan automation: 154 points on `toy piano bus`, 60 on `dreamy`, plus toy piano, rhodes 1, saxophone 1 |
| You soften chords with a strum, never a block | `MIDI Strum` on six tracks |
| You like one colour doubled at an interval | Guitar with `+4` (a major third up) and `-12` copies |
| You mix by subtraction and re-balance | Since the earlier save: guitar reverb 48% → 20.5% wet and darker (damp 0.32 → 0.975), guitar distortion 55 → 35, `-12` guitar down 8 dB, String Bus up from -23 to -4.8 dB with automation |
| Lopsided, moving stereo is deliberate | sitar and recorder 2 hard right, recorder hard left, toy piano bus hard left with automation |

One thing to check in Track 3: the track `Audio 2` (hard right, unmuted) holds a 3:17 region of `Audio 2-2`, recorded 22:36. The file is noise at -53 dBFS with no pitched content. If it is not intentional room tone, it is adding hiss to the right channel of your render.

### Your musical language, in one paragraph
Simple diatonic harmony with one bright wrong chord (A→F#7, the C# major, the G major in Bb). A melody that sits on the third and slides down by semitones. Long notes. A drone that never moves. Machine sounds locked to the grid (clicks) under human parts that are not. Distortion and tape as glue. Asymmetry in the stereo picture. Dynamics drawn by hand.

### Track 2, as it stands
E major, 128 BPM, 73 bars, 2:21 to the cut. 17 MIDI tracks, 2 sample tracks, 4 empty audio tracks. Lyrics drafted (Step C). Design is documented in Step A and Step B.

---

## 2. Phase 2: diagnosis

### The central finding
**Every note in the Track 2 session is generator output.** The session's MIDI matches `Track2_Blueprint/midi/` note for note on all 17 parts: no note has been moved, added or deleted by hand. There is no automation of any kind. The only thing you have changed is one fader (Lead Synth, to -29.4 dB).

**The only human material is not in the session.** Three takes of you singing over the track (`Take424/425/426_Audio 1-1.wav`, 1:55, 1:27, 0:52, recorded 2026-11-10 23:00–23:05) sit in `interchange/.../audiofiles/`, unreferenced because Ardour was closed without saving.

The brief asks that the listener feel a human made this, not that an algorithm assembled correct sounds. Right now the second description is the literal truth. That is the weakness everything else follows from, and it cannot be fixed by adding randomness to the same notes.

### 2.1 What is already excellent (leave untouched)

| Element | Why it works |
|---|---|
| The harmonic plan: no D natural anywhere until bar 71, then E7sus4 | One note withheld for 70 bars, released at the exact moment the video leaves the club. This is the Beethoven principle: a large-scale tension paid off once |
| The landing: E7sus4 over the A drone → E6 ring → silence → Track 3's A | V → I delayed by silence, with the ring as the common tone. Sound in theory and measured against Track 3's real opening |
| The A drone under the intro as an unresolved 4th | The album's one constant, heard from a different root |
| Chorus chords in 3-1-2-2 bars against a 2-bar hook | Harmony and melody never line up, so the voice floats. This is your own Track 3 habit (odd chord lengths) |
| C#7 as chorus chord 2 | Track 3's A→F#7 move a fourth up; the bright wrong chord is your signature |
| Bar 32: one bar of drone and one chord | The only true silence in the song, placed where the picture needs it |
| "Yes" on E, the only time the melody reaches the tonic | The whole song leans on the 2nd and resolves once |
| The lift: 12 floors, one semitone each | Debussy-style planing of one chord shape; hides Track 3's A→Bb at floors 6–7 |
| Chip arp, key clicks, game FX exactly on the grid | They are the machine. Track 3's clicks are quantised for the same reason. Do not humanise these |
| The lyric concept | A love song with no word that gives the game away, turned around in the last line |

### 2.2 Composition and arrangement

| # | Problem | Evidence | Why it matters |
|---|---|---|---|
| C1 | **The melody is not yours, and you sing something else.** | The guide hook was produced by transposing Track 3's toy-piano cell. In all three takes you sing a different, recurring shape: **B3 – C#4 (long) – B3 (long) – A3 – G#3 – A3** (5–6–5–4–3–4), then a fall **F#3 – E3 – D#3** with the D# held up to four beats | A hook the singer does not reach for by instinct will sound recited. Your version has an upper neighbour (C#), a long leading tone, and stepwise motion: it is the Track 3 vocal's way of moving, in a major key |
| C2 | **You sing long; the guide is chopped.** | Guide verse: 0.25-beat stabs, 4–5 notes per bar. Your takes: held notes of 2–4 beats, slides, 78–85% of the time sustained pitch | The "words breaking into pieces" idea is good for one phrase. Eight bars of it leaves the voice no line to sing and no breath to hear |
| C3 | **The chorus has no register lift.** | Highest note of the song is C#4, in verse bar 10. The chorus peaks at B3 and lives on F#3. The final chorus is the same pitches, shorter. Your comfortable top is E4 and you reach E4 in Take 425 | The chorus should be where the voice opens. Here the verse is higher than the chorus and the climax has no top note |
| C4 | **The hook is stated 11 times without one changed note.** | Bars 21–28, 37–44, 59–64: identical 2-bar phrase. Chorus 2 differs from chorus 1 only in the words and the crowd | A motif earns its repeats by changing: a lifted third statement, an answered fourth. Unchanged repetition reads as loop, not mantra |
| C5 | **The lift is the build of the song and the voice is at its lowest.** | Guide: root–2–3 from E2 up to G3, three notes per bar, same rhythm 12 times. In Take 424 you sing **one held note per floor, rising by semitones** (D#3 E3 F3 F#3 G#3 A3 Bb3 B3 C4) | Your version is simpler, sits an octave higher, and is a single line climbing: better voice leading and a real crescendo |
| C6 | **Verse 2 is verse 1.** | Same four bar-shapes, same order, minus one bar | The furnace should cost the singer something: higher, tighter, or more syncopated |
| C7 | **Accompaniment is a small set of bar-loops.** | Distinct rhythm patterns across the song: guitar 3, chip arp 2, pad 2 (57 of 58 bars are one whole note), Rhodes 5, bass 7. Sitar: 12 identical flicks. Lead synth: one 3-note answer, 9 times | No part reacts to the voice or to another part. "Subtle instrumental interactions" are absent because nothing was written against anything else |
| C8 | **The bass only plays roots and octaves.** | 301 notes, all chord roots, octave or fifth | No walk-ups into chord changes, no passing tones. The bass is the easiest place to add counterpoint without adding a track |
| C9 | **One breath in 141 seconds.** | Bar 32 is the only bar where the band stops | Tension and release need more than one release. The bar before each chorus and the bar before "yes" are candidates |
| C10 | **"Intimacy" gets four bars.** | The Bible's arc is euphoria → intimacy → catastrophe. The only quiet, close passage is floors 5–8 of the lift, sung by the robot choir with your voice silent | The middle term of the arc is missing from the human voice. The song is now euphoria → catastrophe |

On length: you chose the short form on 2026-11-10 and I am not reopening that. C10 can be solved inside 73 bars.

### 2.3 Performance

| Part | Timing | Velocity | Verdict |
|---|---|---|---|
| Rhodes | 632 notes, 100% on grid | 350 notes at exactly 86; durations 0.30 for 350 notes | The most mechanical part, and the one a hand would play |
| Bass | 301 notes, 100% on grid | 10 values | 206 notes of identical length 0.22 |
| Pad | 100% on grid, all notes of a chord start and end together | 2 main values | Block chords; you strum yours |
| Muted guitar | exactly half on grid, half at +0.071 beat | 5 values | A fixed swing constant is not feel |
| Drums | on grid or +0.071 | 39 values | The best of the set; accents exist. Backbeat and fills still machine-placed |
| Sitar | 3 fixed offsets | 88, 90, 92 | 12 copies of one gesture |
| Chip arp, key clicks, game FX | on grid | few | Correct. Keep |

For comparison, your own Track 3 takes: 3–10% on grid, about 100 velocity values.

### 2.4 Sound design and instrumentation

| # | Problem | Why it matters |
|---|---|---|
| S1 | Four tracks play a placeholder beep (ACE Reasonable Synth): both vocal guides, the crowd trigger, the key-click trigger | The crowd is the song's largest dynamic event (bars 37, 59, 68) and is currently a sine tone. The key-click trigger duplicates the real click sample track |
| S2 | Robot choir is a plain Surge patch; no vocoder, no voice | The idea is your voice turned into the machine. Without your voice it is a pad |
| S3 | "Muted guitar" is a ZynAddSubFX pluck | The track name itself says "swap to sfizz" |
| S4 | Empty tracks: Lead Vocal, Vocal Chop +12, Crowd, E6 Ring + Silence | The ring is the bridge to Track 3 and does not exist as audio |
| S5 | Layer count at the final chorus: kit A, kit B, bass, Rhodes, chip, pad, guitar, choir, crowd, lead, toy piano, FX, clicks | Thirteen sources with a voice still to come. Rhodes stabs, guitar chanks and chip 16ths all occupy the off-beats between 300 Hz and 3 kHz. Something must yield in each section |

### 2.5 Mixing (session settings only)

| # | Problem | Evidence | Effect |
|---|---|---|---|
| M1 | **Pad and Lead Synth are routed twice** | Both outputs go to `Instruments` *and* directly to `Master` | About +6 dB, half of it bypassing the bus. This is probably why the lead needed pulling to -29 dB |
| M2 | **Robot Choir is double-routed on the right channel only** | `audio_out 2` → Instruments and Master; `audio_out 1` → Instruments only | The choir leans right by about 6 dB |
| M3 | Crowd trigger routed to both Crowd Bus and Master | same pattern | Dry copy bypasses the reverb |
| M4 | Click is wired into Master | `Click/audio_out 1` on both Master inputs | Printed into any export unless switched off (already noted in the session README) |
| M5 | **No automation anywhere** | 0 automation lists with points | The whole "resolution" arc of Step B (top end opening from 4 kHz to 16 kHz, width from mono to full, both closing in the slide) does not exist. Neither do the drone fades or the alien-wah in the lift. The song currently has one static balance from bar 1 to bar 73 |
| M6 | Vocal Bus is muted | | Nothing recorded to the vocal track would be heard |
| M7 | Bus settings were copied from Track 3 | Drum reverb, guitar chain, bass distortion, master chain | Reasonable for album unity, but they were tuned for a dark, mid-heavy song with no energy above 8 kHz. A bright disco mix will hit the compressor (-16 dB, 2:1) and limiter (+3 dB in) differently. Unverifiable until there is a bounce |

### 2.6 Mastering
Nothing to evaluate. There is no full mix to measure. The target (-14 LUFS, -1 dBTP, Track 3's chain) is sensible; the join to Track 3 needs the two files measured back to back at the cut.

### 2.7 Against the international standard

| Criterion | Now | Gap |
|---|---|---|
| Immediate emotional connection | Hook in at 0:37, good | No human sound yet |
| Memorable melodic identity | A borrowed cell | Your own sung shape is more singable and is not in the song |
| Distinctiveness | High: 8-bit to stadium, the lift, the landing | Keep |
| Replay value | Planned ear candy is rich | All of it identical on each pass |
| Sophistication | Strong large-scale harmony | No counterpoint, no development of the motif |
| Production quality | Scaffold | Placeholders, no automation, routing faults |

The design is ahead of the execution. The idea is distinctive; the notes are not yet inhabited.

---

## 3. Phase 3: direction

**Two layers, and the distance between them is the story.**

- **The machine layer** stays exact from first bar to last: chip arp, key clicks, game FX, robot choir, the tempo map. It never rushes, never drags, never plays a wrong velocity.
- **The human layer** is played and sung: your voice, Rhodes, bass, guitar, the drum backbeat. It breathes, strums, leans back, gets excited.

Then use the distance dramatically, in line with the album's thesis (it does not judge, it executes):

| Section | Human layer | Meaning |
|---|---|---|
| Intro | absent | only the building |
| Verse 1 | loose, behind the beat, quiet | him alone with her words |
| Chorus 1–2 | at its freest: widest dynamics, strummed chords, the voice long and open | joy |
| Lift | tightens floor by floor | the grid closing in |
| Final chorus, bars 59–64 | clipped, nearly on the grid | each word a jukebox key |
| Bars 65–68, TARGET / CONFIRMED / 3-2-1 / YES | fully quantised, every part, one velocity | the human has become the command |
| Slide | free time | nobody is playing |

This gives humanisation a job. The listener will not name it, but will feel the life drain into precision just before the drop. It costs no new tracks.

**Melody:** rebuilt from what you actually sing. Your 5–6–5–4–3 shape and the long D# become the verse and pre-chorus line. The Track 3 cell (5–3–4–1 | 2) stays as the chorus hook, because the album needs it, but its third statement lifts and the last chorus reaches E4. The lift becomes one held note per floor, as you sang it.

**Not changing:** key, tempo, length, section order, chord chart, the landing, the lyric concept, the game idea.

---

## 4. Phase 4: proposed order of work

All of it in a new snapshot beside the original, so the current session stays as it is.

| Step | What | Depends on |
|---|---|---|
| 1 | Fix routing faults M1–M4, un-mute the Vocal Bus, remove the duplicate key-click trigger | nothing |
| 2 | Put the three vocal takes into the session on their own track, aligned. Take 424 lines up with the song if it began about 21 s in (its rising chromatic line then sits exactly on the lift) | you confirming where each take began |
| 3 | Rewrite both vocal guides from the takes: verse, pre-chorus, lift, and a chorus with a lifted third statement and a top note (C3, C4, C5, C6, C10) | you choosing the phrases you like |
| 4 | Re-fit the Step C lyrics to the new line | step 3 |
| 5 | Human layer: you replay Rhodes and bass by hand, as you did in Track 3. Until then I prepare a shaped stand-in (strum spread, phrase dynamics, backbeat placement, bass walk-ups) following the table in section 3 | your choice: replay, stand-in, or both |
| 6 | Arrangement: make chorus 2 differ from chorus 1, vary the lead answers and sitar flicks, add breaths before the choruses and before "yes", thin the off-beat pile-up (C4, C7, C8, C9, S5) | step 3, since parts should answer the voice |
| 7 | Draw the resolution automation (top end, width, drone, wah) | nothing |
| 8 | Real sounds: crowd, vocoder choir from your voice, guitar, E6 ring | your recordings |
| 9 | Export from the Ardour window, then mix and master against measurements and against Track 3 at the join | a bounce |

After each step: compare old and new, and undo anything that is cleaner but flatter.

---

## 5. Files

- `data/vocal_takes_424-426_transcription.txt` — the three takes as note sequences (durations in beats at 128 BPM).
- `data/midi_performance_stats.txt` — timing, velocity and duration statistics for every Track 2 part.
- `data/session_dump_AIAYN_Track2_2026-11-11.txt` — routes, plugins, parameters, tempo map, markers, regions.
- `data/track3_master-2_dump_2026-11-10_2247.txt` — the same for Track 3's current save.
- `tools/` — `dump.py` (session), `stats.py` and `cmp.py` (MIDI), `pitch.py` and `trans.py` (audio pitch tracking).
