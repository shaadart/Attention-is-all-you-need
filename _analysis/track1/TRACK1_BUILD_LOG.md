# Track 1 "Training Data": build log

Everything done on Track 1 in this session, in order, with the reason behind each decision.
Date: 2026-11-10. Album: *Attention Is All You Need* (Track 1 Training Data → Track 2 → Track 3 Yours Truly, AI).

> **Next model or session: read §7 first.** It is the hand-over: what the artist loves and hates, the hard rules, and how to continue without repeating mistakes.

---

## 0. Ground rules

| Rule | Why |
|---|---|
| This session works on **Track 1 only**. `2/` and `_analysis/track2/` are read-only. | You asked me to revert an early edit to Track 2 ("You are specifically doing for the Track 1"). Track 2 has its own session. |
| Never modify original files. Every build is a new folder. | Your brief: "Do not modify my original files. Work on copies." |
| `3/`, `_analysis/track3/` and the old sessions in `1/` (`Track_1`, `Track1`, `Track1_Extended`, `Track_1_Final`) are read-only. | Track 3 is finished and is the album's fixed reference. The old sessions are your sketchbook. |
| Report facts only when measured. Guesses are labelled as guesses. | Your brief: "Don't guess and present it as fact." |
| Everything is original: no borrowed melodies, lyrics or samples from other artists. | Album requirement. |

**About you (shapes every musical decision):** you sing everything, comfortably **C2–E4**. You play piano and have a MIDI keyboard and a microphone. Ardour 9.8 on Linux.

---

## 1. The brief

**File:** [TRACK1_BRIEF.md](TRACK1_BRIEF.md)

**What you asked for:** `Track_1_Final` "is not professional, structured, does not have taste like how I incorporated in Track 3". You wanted Track 1 to borrow Track 3's taste "so it won't look like it is created by other entity", and to be highly melodic, catchy and human-sounding.

**What I did:** wrote a phased brief with checkpoints, the same shape as your Track 2 brief.

**Your answers, added to the brief:**
- You play piano.
- The song may run longer than the video's 90 seconds.
- Keep section 13 of the Track 3 forensics report.

---

## 2. Phase 1: autopsy of the old sketch and Track 3's taste

**File:** [PHASE1_autopsy_and_taste_sheet.md](PHASE1_autopsy_and_taste_sheet.md)

**Supporting data:**
- [data/track1_final_old_sketch_notes.txt](data/track1_final_old_sketch_notes.txt): every part of `Track_1_Final`, bar by bar.
- [data/track1_final_old_sketch_summary.txt](data/track1_final_old_sketch_summary.txt): per-file stats, meters and markers.
- [data/track3_bridge_notes.txt](data/track3_bridge_notes.txt): Track 3 bars 66–88, note by note.
- [data/track3_sampler_settings.txt](data/track3_sampler_settings.txt): which sample library and settings each Track 3 track really uses.

### What I found in Track 3 (measured from `3/test/master-2.ardour`)

- **One toy keyboard in disguise.** "sitar (high ovtave)", the three "recorder" tracks and both toy pianos all load one DecentSampler library, the **Panasonic Do-Re-Mi** children's keyboard. Only the filter, chorus and fade settings differ. That is why Track 3 sounds like one small world.
- **The glockenspiels** are Resonator Glockenspiel V1, played by hand in three octaves, entering one after another like a round.
- **The human feel can be measured:**
  - Strums, the hook and the key clicks are exactly on the grid.
  - The hand-played bell lines are about **45 ms loose** and sit **20–27 ms ahead of the beat**.
- **The bridge already rocks in three.** The toy-piano riff in bars 69–85 moves in dotted quarters inside 4/4.
- **The hook:** E–C#–D–A, then B♭ (scale degrees 5–3–4–1 | ♭2). It is played on Dexed as a dry toy piano.
- **The mix:**
  - Tape or distortion on nearly every bus.
  - A dark top end: almost nothing above 8 kHz.
  - Lopsided stereo and small rooms.
  - Levels are set once and never ridden; there is no fader automation.

### What I found in `Track_1_Final`

- It is 132 BPM, mostly 3/4, with ten movements and stray 2/4 and 4/4 bars.
- All parts use General MIDI sounds through ACE Fluid Synth, with no mix: faders at 0 dB and every pan centred.
- The sung guide is an octave too high for you: Eb4–E5.
- Every part's timing is scattered at random by about 15 ms. Random scatter sounds nervous, not played.
- It has two "wrong notes" (G# and D#), which weaken each other.
- **Worth keeping:**
  - The falling "Maybe".
  - The music box that stops one note short.
  - Gold stars on the grid.
  - The click as a hard cut.
  - The whispers and the patter lyric.

### The 19-rule taste sheet

These are the rules Track 1 must follow to sound like the same author as Track 3; the full table is in the Phase 1 file. In short: a small toy band, chords strummed, a hook in one dry voice, bells played loosely by hand slightly ahead of the beat, a frame on the grid, the A drone that never stops, dirt on every bus, a dark top, and one bright wrong note used once.

### What Track 2's draft expects from Track 1 (read only, not changed)

- A three-note music-box figure.
- One dry projector click.
- A hum that becomes Track 2's A drone.
- A "wrong note" link. Its label doesn't match yet: G# over E minor is a raised 3rd, not a raised 4th.

### Your Checkpoint 1 answers

1. A Track 2 direction has been chosen. Which one was not stated.
2. Nothing from the drop list comes back.
3. Nothing real to record for now.

You then asked me to generate the Ardour file fast. So the remaining checkpoints were skipped and I made the musical choices myself.

---

## 3. The four Ardour sessions

All of them are built by scripts in [tools/](tools/). Every build starts from a **stripped copy of Track 3's session**. That gives your real instruments, plugin settings, buses and master chain (EQ → compressor → limiter), plus the A drone. The new notes are written in as MIDI files. Delete a session folder and re-run its script to rebuild it.

### v1: `1/Training_Data_v1/` ✅ you loved it ("it was so good")

**Script:** [tools/build_v1.py](tools/build_v1.py), plus [tools/clean_connections.py](tools/clean_connections.py)

| Choice | Why |
|---|---|
| **A minor** | The hook becomes E–C–D–A, one note away from Track 3's E–C#–D–A. The album hum (A) becomes home. Track 3 then sounds like Track 1 "growing up": minor turns major. |
| **3/4 at 128 BPM** | Same tempo as Track 3. Three-time is the old sketch's waltz feel, and it matches the dotted-quarter rocking in Track 3's bridge and Track 2's music box. |
| **92 bars, 2:09** | You said the song may run past 90 seconds. |
| **Hook E4–C4–D4 \| A3, long–short–short \| long** | The same rhythm as Track 3's hook, inside your range. |
| **Vocal guide G3–E4** on the "recorder" track | Your comfortable range. |
| **One wrong note: C#**, at the end of the last chorus and as the music box's final note | The note that turns A minor into Track 3's A major, used once so it hits. |
| **Form:** hum + music box → verse 1 → chorus 1 → gold stars → verse 2 (chromatic bass walk) → chorus 2 (bells in three octaves) → wind-down outro | Sections in 8s and 16s, and each chorus heard whole. That fixes the old sketch's interrupted chorus. |
| **Feel:** chords, bass and hook on the grid; bells and voice slightly ahead of the beat with small variation | Copies what was measured in Track 3, instead of random scatter. |
| **Sounds:** Do-Re-Mi toy keyboard (chords, bass, guide), Dexed toy piano (hook), three glockenspiels, A drone | All taken from Track 3, so it is one author. |

**Fix made during the build:** the "Glok Low" track transposes up an octave inside Ardour, so its notes are written an octave lower.

### v2: `1/Training_Data_v2/` ❌ rejected

**Script:** [tools/build_v2.py](tools/build_v2.py)

**What you asked for:**
- A circus feel, but not horror.
- Track 3's instruments turned down.
- A great "Goldfish" section.
- Rare instruments that appear once or twice with melodic "messages".
- Smooth technique changes.
- Sound candies, some hidden for the 2nd–5th listen.

**What I built:** a General MIDI circus band (calliope, tuba, accordion, circus drums) in front, an oom-pah-pah waltz, a slide whistle, a vibraslap, an underwater Goldfish section, and hidden candies (bird calls, "A I" tapped in Morse, a bottle playing Track 3's hook).

**Your verdict:** too happy, "just a generic circus beat", no drums wanted.

**Lessons:**
- **No drum kit.** Percussion must come only from the instruments themselves.
- "Circus" did not mean a circus *genre*. It meant the *character* already in `Track_1_Final`.

### v3: `1/Training_Data_v3/` ✅ "great job", but "you just fixed Track_1_Final"

**Script:** [tools/build_v3.py](tools/build_v3.py)

**Why:** you said what you like is `Track_1_Final`'s own sections and ideas, "genuinely new and great". Its only problems were that it drifts from the album's instruments and aesthetic, and that it has no melody to sing on.

**What I built:**
- The old sketch with all ten movements, its markers and meter changes (3/4 with 2/4 cuts, the 2/4 Gold Stars march, the 4/4 Blackout bar).
- Moved to **A minor at 128**, for the same reasons as v1.
- **No drums:** the brush kit was dropped.
- **Clicks kept only where they mean something:** Wind-up, The Feed, Blackout.
- **Frame on the grid, bells ahead, music-box timing untouched.** Its slowing gaps are the wind-up running down.
- **Each old General MIDI part moved onto an album sound:**

| Old part | Album sound in v3 |
|---|---|
| Music box | Glok Highest |
| Celesta | Glok |
| Toy piano | Dexed toy piano |
| Upright piano | Do-Re-Mi "sitar" |
| Bass and tuba | Domra |
| Clarinet and calliope | Do-Re-Mi recorders |
| Muted trumpet | harmonica |
| Cello and strings | folk violins |
| Choir | Rhodes pad |

- **A new singable melody** on "toy piano 1 riff", around G#3–E4:
  - The Prediction is built on the E–C–D–A cell.
  - The Question ends rising.
  - The Answer passes through B♭, Track 3's dark note.
  - The last "Maybe" lands on C#.

### v4: `1/Training_Data_v4/` ⏳ current version, not yet heard by you

**Script:** [tools/build_v4.py](tools/build_v4.py)

**Why:** "in Training Data v1 incorporate Training_Data_v3 by 55%. I love the v1." v1 is kept untouched; v4 is the blend.

**How:** whole sections are taken from v1 and v3 and alternated. Every v1 section keeps v1's notes, sounds, faders and pans exactly. Only the tracks that are new from v3 get v3's levels. By length it is **58% v3 and 41% v1**, 2:44, 122 bars.

| # | Section | From | Bars |
|---|---|---|---|
| 1 | Wind-up | v3 | 1–6 |
| 2 | Verse 1 | v1 | 7–22 |
| 3 | The question | v3 | 23–27 |
| 4 | Chorus 1 | v1 | 28–43 |
| 5 | The Feed (click cut) | v3 | 44–53 |
| 6 | The crack | v3 | 54–63 |
| 7 | Gold stars (2/4 march) | v3 | 64–78 |
| 8 | Blackout (4/4) | v3 | 79 |
| 9 | Chorus 2 with bells | v1 | 80–95 |
| 10 | The prediction: final build + "now I know" | v3 | 96–111 |
| 11 | Sleep, last "Maybe" on C# | v3 | 112–122 |

**Choices you may want different:**
- **Left out of v1:** verse 2, the short gold-stars interlude and the outro. The Crack, the v3 march and Sleep do those jobs.
- **Left out of v3:** First Light, The Answer and the first half of The Prediction. v1's verse and choruses replace them.
- **The Feed is trimmed** from 14 to 10 bars by cutting the empty bars at its end.
- **Chorus 2 no longer ends on the wrong note.** It ends on E so it lifts into The Prediction; the C# is saved for the very end.
- **One vocal guide track:** all sung lines are on "recorder", the voice v1 used.

---

## 4. Important technical notes

- **Headless renders can't be trusted.** `ardour9-export` from the command line leaves the DecentSampler and Dexed tracks silent. So the v1 and v2 "preview" WAVs were missing most of the instruments. They only prove the session loads and has the right length. **Balance and sound must be judged in the Ardour window.**
- **Exporter crash:** `ardour9-export` crashes on exit after a complete render. The written file is fine.
- **Dangling connections:** the session copies had connections to Track 3 tracks that were removed. `clean_connections.py` (and the same step inside v2–v4) removes them.
- **The tempo map is constant 128.** There are no ritardandos at section ends yet, though the taste sheet asks for them.
- **v3 and v4 low notes:** the cello and bass parts go down to A1 and C2, which may be below the range of the violin and domra samples. Check them by ear.

---

## 5. Open items

1. **Listen to v4 in Ardour** and decide what to keep, swap or drop. The section order is one list (`SEG`) at the top of `build_v4.py`.
2. Balance the tracks that came from v3: Domra, the violins, harmonica, Rhodes, recorder 1 and 2.
3. Write the lyrics and record your vocal over the guide (the "recorder" track in v4).
4. Record or choose one real projector-style click. Tracks 1 and 2 both use it as a hard cut.
5. Add slow-downs only at the doors (section ends), as Track 3 does.
6. Tailor the ending to the chosen Track 2 direction once you share which one it is.
7. Sort out the "wrong note" link with the Track 2 session. Track 1's wrong note is now **C#** over A minor.

---

## 6. File map

```
1/Training_Data_v1/   v1 session (you loved it)        export/T1_v1_preview.wav (incomplete, see §4)
1/Training_Data_v2/   v2 circus (rejected)             export/T1_v2_circus_preview.wav (incomplete)
1/Training_Data_v3/   v3 old sketch on album sounds
1/Training_Data_v4/   v4 blend, 55% v3 into v1 (current)
_analysis/track1/
  TRACK1_BRIEF.md                     the brief (amended after Phase 1, marked)
  PHASE1_autopsy_and_taste_sheet.md   autopsy + 19-rule taste sheet
  TRACK1_BUILD_LOG.md                 this file
  data/                               note dumps and sampler settings
  tools/  smf.py sess.py dump.py t3bridge.py               analysis
          build_v1.py build_v2.py build_v3.py build_v4.py  session builders
          clean_connections.py
```

---

## 7. Hand-over for the next model or session

### Read in this order
1. This file (§0 rules, §3 the versions and verdicts).
2. [PHASE1_autopsy_and_taste_sheet.md](PHASE1_autopsy_and_taste_sheet.md): the 19 taste rules and the old sketch's keep/drop list.
3. [tools/build_v4.py](tools/build_v4.py): the current version. It imports the note material from `build_v1.py` and `build_v3.py`, so read those for the actual melodies.
4. Only if needed: [TRACK1_BRIEF.md](TRACK1_BRIEF.md) and `_analysis/track3/TRACK3_FORENSICS_REPORT.md`, which is read-only. Its section 13 stays.

### The artist's taste, learned the hard way
| Loved | Hated or rejected |
|---|---|
| **v1**: a clear, singable song in A minor 3/4 at 128 on Track 3's own sounds | **v2**: a generic, too-happy circus beat with a drum kit |
| `Track_1_Final`'s *ideas*: its ten named movements, the wind-up music box, the click cut, the Feed, the crack (bars losing a beat), the 2/4 Gold Stars march, the Blackout, Sleep | The old sketch's General MIDI sound and its lack of a melody to sing |
| Track 3's instruments and aesthetic as the album's identity | Anything that "looks like it is created by another entity" |
| Melodic, catchy, human-feeling, deep | Drums. **Percussion only from instruments** (clicks, plucks, bells) |
| "Circus" as a *character*: odd, wind-up, toy-like, a little dark, not horror | "Circus" as a *genre*: oom-pah and calliope in front |

### Hard rules (don't break these)
- Write only to `1/` (new folders) and `_analysis/track1/`. **Never edit Track 2 or Track 3 files**, the old sessions, or v1–v4. Make v5 as a new folder with a new `build_v5.py`.
- Keep the vocal line inside **C2–E4**.
- Keep A as the tonal centre (the drone), the hook cell **E–C–D–A** (long–short–short | long), and **one** wrong note, C#, used at the very end.
- Use only sounds that exist in Track 3's session (route list in §3 and `data/track3_sampler_settings.txt`).
- Feel: the frame (chords, bass, hook) on the grid; bells and voice by hand, 20–27 ms **ahead**, loosely. Never random scatter.
- Don't present a guess as fact. Label what wasn't heard or measured.

### Working method that worked
- Build sessions with a script: copy Track 3's `.ardour`, strip routes, write MIDI files, then rebuild the tempo map and markers, as `build_v1.py` does. This keeps the real plugin states. Copy each route's plugin folders and the drone WAVs.
- Glok tracks transpose **+12** inside Ardour; write their notes 12 lower.
- Check a build by loading it with `ardour9-export` (exit crash is normal). **Don't use that render to judge sound**: the samplers are silent headless. Ask the artist to listen in Ardour.
- The artist is short on time and tokens: deliver a working session first, then explain briefly. Offer choices only when they change the music.

### Most valuable next steps
1. Get the artist's ears on **v4**, then make v5 from their notes. The section order is the `SEG` list.
2. Write lyrics with the artist. The old sketch's lyric ideas are in [data/track1_final_old_sketch_notes.txt](data/track1_final_old_sketch_notes.txt) and Phase 1's keep list.
3. Add slow-downs at section doors and one real recorded click.
4. Align the ending and the wrong-note link with the Track 2 session (read its files; don't write to them).

---

## 8. Phase 2 (2026-11-12): the Phase 1 proposal, executed

**Script:** [tools/build_phase2.py](tools/build_phase2.py). **Output:** a new snapshot `1/Training_Data_v4/Training_Data_v4_phase2.ardour` with new MIDI files `T1p2_*.mid` in the same session folder. `Training_Data_v4.ardour` and `T1_*.mid` are untouched. Full copy of the folder before any change: `1/Training_Data_v4_BACKUP_2026-11-12_pre-phase2/`.

**Why a snapshot and not an overwrite:** Ardour was running with v4 open. A file overwritten underneath it would be lost on its next save.

**Result:** 121 bars, 347 quarters, 2:44.1. Feed 18 bars (spin-up 44–46, gears 47–50, interior 51–58, convergence 59–61), Crack reduced to bars 62–63, Gold Star 64–78, Chorus 2 79–94, Prediction 95–110, Sleep 111–118, End 119–121.

**Correction to the Phase 1 proposal:** it read hand-played notes that sit 10–20 ms before a bar line as pickups. The voice already lands on the hook in the chorus, and the verse already sang E–C–D–A. Glockenspiel pitches in the proposal are file pitches; they sound an octave higher.

**Not auditioned.** The headless render carries the drone only (samplers are silent headless), so it proves the snapshot loads and has the right length, nothing more. Balance, the unmuted Domra and the Glok Highest level must be judged in Ardour.

## 9. Phase 3 (2026-11-12): the Feed gets a tune, the Gold Star doubles

**Script:** [tools/build_phase3.py](tools/build_phase3.py). **Input:** `T1p2_*.mid` and `Training_Data_v4_phase2.pending` (the artist's unsaved mix at 10:02; Ardour had Phase 2 open). **Output:** a new snapshot `1/Training_Data_v4/Training_Data_v4_phase3.ardour` with `T1p3_*.mid`. Phase 2 and v4 are untouched. Full copy of the folder before any change: `1/Training_Data_v4_BACKUP_2026-11-12_pre-phase3/`.

**Result:** 141 bars, 392 quarters, 3:05.7 (Phase 2 was 2:44.1). Bars: Wind-up 1–6, Verse 7–22, Question 23–27, Chorus 28–43, Feed 44–66 (spin-up 44–46, gears 47–50, tune on harmonica 51–58, tune on violins with harmonica descant 59–64, convergence 65–66), Crack 67–68, Gold Star 69–98 (2/4), Chorus 2 99–114, Prediction 115–130, Sleep 131–138, End 139–141.

**The Feed tune** (3/4, one chord a bar): `E— C | D— B | G B D | E— c d | F— D | E— C | G C E | A——` over F maj7 | G6 | Em7 | Am | Dm7 | F/G | C maj7 | Bb maj7#11, then again on violins over F maj7 | G6 | E7/G# | Am | Dm7 | F/G | Am/E | E7, rising to A5 and falling E D C | B into the cut. The fixed 16th ostinati are gone; the music box moves when the tune holds and rings when the tune moves. Kept from Phase 2: the click spin-up, the chromatic bass, the artist's own Glok line in bars 47–50, the toll every 4 beats, the click swell and hard cut.

**Gold Star, 30 bars:** A (bars 69–72, untouched) | A' with the hook in C (73–76) | B on the chorus's own chords F C G Am F C/E Dm G7 with a new toy-piano tune (77–84) | A'' with hook plus answer over C G/B Am G7 (85–92) | wind-down: two C/E bars, the bugle runs down G E | C, the wind-up key from bar 1 catches, do-re into the chorus (93–98). All on the grid at fixed velocities.

**Smaller changes:** verse strums breathe on every second bar; the Question's last two sung notes lean in; the oom-pah lingers four bars under Chorus 2 and fades; the Feed tune is remembered once in the Prediction (harmonica, bars 123–124) and once in the Sleep (lowest bells, bars 135–136); Sleep stays at 120 after the Prediction's slow-down instead of jumping back to 124; the last low A rings to the click. Mix: Glok Highest +6 dB, nothing else.

**Checked:** every note before bar 47 and after the Gold Star survives (script asserts); semitone-clash scan of the new bars; the snapshot loads in `ardour9-export` on a scratch copy and renders 185.7 s. **Not auditioned:** samplers are silent headless. Nobody has heard Phase 2 or Phase 3.

## 10. Phase 4 (2026-11-12): Feed and Crack halved, a solo, three Helm tracks

**Script:** [tools/build_phase4.py](tools/build_phase4.py). **Input:** `T1p3_*.mid` and `Training_Data_v4_phase3.pending` (Ardour had Phase 3 open), plus the Helm LV2 processor XML and state file from `2/Track2_Ardour/AIAYN_Track2.ardour` as a template. **Output:** snapshot `1/Training_Data_v4/Training_Data_v4_phase4.ardour`, `T1p4_*.mid` (17 files), and `plugins/8096422|8096745|8097068/state1/` (the three Helm patches). Phase 3 is untouched. Backup before any change: `1/Training_Data_v4_BACKUP_2026-11-12_pre-phase4/`.

**Result:** 128 bars, 353 quarters, 2:47.5 (Phase 3 was 3:05.7). Feed + Crack went from 74 quarters to 35. Bars: Feed 44–53 (spin-up 44–45, solo 46–51, convergence 52–53), Crack 54–55, Gold Star 56–85, Chorus 2 86–101, Prediction 102–117, Sleep 118–125, End 126–128. Everything outside bars 44–53 is Phase 3 note for note (script asserts).

**New tracks (Helm, `http://tytel.org/helm`), notes only in bars 44–53:** `Helm far voice` (the solo: mono, legato glide, vibrato, echo), `Helm far choir` (slow detuned pad), `Helm far stars` (FM bell with echo). All three: Helm's own reverb, mostly wet, low-passed. Routes are clones of `rhodes` (straight to Master) with the instrument swapped. Patch values are written twice, as JSON state and as LV2 port values, with the raw-to-port ranges in the script.

**The solo** (8 bars over F maj7 | G6 | E7/G# | Am | Dm7 | F/G | Am/E | E7): opens on the cell (E, up to C, D), runs up the E7 to E6, peaks on F6 in bar 50, falls E D C | B with everyone into the cut.

**Cut from Phase 3:** the seven-bar click spin-up (now two bars), the artist's own Glok line in old bars 47–50, the harmonica and violin statements of the 16-bar tune (its second half survives as the harmony and descant under the solo). All of it is still in the Phase 3 snapshot.

**Checked:** loads in `ardour9-export` on a scratch copy, 167.5 s. Helm does render headless: the Feed sits about 13 dB above the drone-only level, the strongest pitches follow the solo, and the level is back to the drone one second after the cut. **Not auditioned by ear;** samplers are still silent headless, so the Helm-to-sampler balance is a guess.

## 11. Phase 5 (2026-11-12): the bass, "the electricity that powers the robot"

**Script:** [tools/build_phase5.py](tools/build_phase5.py). **Input:** `T1p4_*.mid` and `Training_Data_v4_phase4.pending` (the artist's unsaved state at 13:58: a duplicated Domra track "Domra (low) 1" at -10.5 dB and some pan/gain moves, all kept). **Output:** snapshot `1/Training_Data_v4/Training_Data_v4_phase5.ardour`, `T1p5_*.mid` (copies of all 18 Phase 4 sources plus `T1p5_Bass (Zyn).mid`), and the Zyn patch in `plugins/8208115/state1/`. Phase 4 is untouched. Backup before any change: `1/Training_Data_v4_BACKUP_2026-11-12_pre-phase5/`.

**The instrument is the album's own bass:** the ZynAddSubFX patch from Track 3's `bass` route (byte-identical to Track 2's `02 Bass (Zyn)`): a near-sine additive voice with a little vibrato. On the track after it: ZynDistortion at Track 2's cleaner setting (drive 40, level 100, not Track 3's 127) and Track 2's Bass Bus ACE EQ. New route `Bass (Zyn)`, cloned from `rhodes`, centre pan, fader -6 dB. Glides use the patch's own portamento (about 0.2 s, only on leaps of 3+ semitones), switched on per note with CC65.

**The story it tells:**

| Section | Bars | What the bass does |
|---|---|---|
| Wind-up | 1–6 | Off. One sub A0 on bar 6 beat 3. |
| Verse 1 | 7–22 | Power-on glide A0 to A1. Long roots while the voice sings; small answers in its long notes (the lick F A C D \| C; the half-step F to E into every E chord; the lament A G F). |
| Question | 23–27 | Opens with "the dive" (D2 slides down to F1); root and fifth with the Domra; the last bar hangs. |
| Chorus 1 | 28–43 | The heartbeat: low root on 1, octave on 2-and, locked to the sitar. Fills in the voice's long notes. |
| Feed | 44–53 | Spin-up doubles the Domra's chromatic floor an octave down (the surge). Solo: long rising floor F G G# A, slid into. Convergence: E1 8ths crescendo with the Domra. |
| Crack | 54–55 | Bar 54 dark (power cut). Bar 55: a small slide up E1 to G1 (reboot). |
| Gold Star | 56–85 | Regulated current: staccato, one velocity. Roots only in 56–63, then a walking second beat into each next root (G7's F resolves to E at bar 80). Wind-down slows with the key. |
| Chorus 2 | 86–101 | Full current. The dive again, then the pulse follows the falling line F E D C A F E D E. Bar 92 plays the hook E C D \| A under the voice. |
| Prediction | 102–117 | The chromatic fall alternates rolling bars and held bars (no notes against the Domra's beat-3 anticipations). Bb1 (Track 3's measured low Bb) sags down to E1. |
| Sleep / End | 118–128 | Fewer notes, softer; sags E1 at 122 and 126; the last A1, then power-off glide A1 to A0. |

**Rules kept:** no C# (saved for the voice), Bb once, nothing held across the cut at bar 54, everything on the grid, no notes in the Wind-up beyond the power-on, range A0–D3. Script asserts all of these.

**Checked:** the snapshot loads and renders in `ardour9-export` (scratch copy, bass solo): 254 of 262 notes measured on pitch (the rest are the tracker failing on A0 and short 8ths), all glides traced (for example D2 to F1 in about 0.2 s at bars 23 and 86). The spectrum is a strong fundamental with the 2nd/3rd harmonic 7–17 dB down, which is Track 3's patch, not Zyn's default. Bass solo RMS -25 to -29 dBFS by section; 11–14 dB above the drone, about 4 dB above drone plus Helm in the Feed. Consonance scan against every low part and the vocal guide: the remaining flags are the song's own Fmaj7 (F under E4), E7b9 (Rhodes F3) and the Domra's F2 against the String 1 E2 pedal in bar 45. Re-running the script gives a byte-identical snapshot.

**Not checked:** the balance against the toy band. Headless tools don't load the VST3 samplers ("plugin … unknown"), including `ardour9-lua` capture. The fader is the one knob to set by ear.

## 12. Phase 6 (2026-11-19): two inner voices, a robot Omnichord and a robot sarangi

**Script:** [tools/build_phase6.py](tools/build_phase6.py). **Input:** `Training_Data_v4_phase5.ardour` exactly as the artist saved it at 14:14, with their tracks `Helm far voice 1`, `Helm far voice 1 1`, `Helm far voice 2`, their takes and their mix. The script checks that all 29 Phase 5 routes come through with the same gain, pan, mute and plugins. **Output:** snapshot `1/Training_Data_v4/Training_Data_v4_phase6.ardour`, `T1p6_*.mid` (copies of all 28 MIDI sources plus the two new ones), and two Helm states in `plugins/8346562|8346885/state1/`. Phase 5 is untouched. Backup before any change: `1/Training_Data_v4_BACKUP_2026-11-19_pre-phase6/`.

**The brief:** two subtle inner tracks that move very differently from the rest but complement it. Robotic, Omnichord-like, very melodious, with the feel of soulful Bollywood or Punjabi music.

**The register:** the voice sits at G3–E4. The bells, the toy-piano top and Helm stars sit at E5 and above. Both new tracks live in the gap between them, about G4–A5.

**No Omnichord samples are installed on this machine,** so both new tracks are Helm (LV2), cloned from the `Helm far stars` route. Helm renders headless, so both tracks could be measured.

| Track | Sound | How it moves |
|---|---|---|
| `Omnichord` (pan 0.36, fader -17 dB) | Strum-plate "sonic strings": a plucked triangle, an 8-step octave wave (the robot), a detuned pair (the chorus), constant vibrato, a dotted-8th echo, no sustain | Up-sweeps of 4 chord tones, one string every 1/12 quarter, at fixed velocities. The sweeps run on a 3+3+2 eighth grid (the bhangra *chaal*). Over 3/4 this grid takes 4 bars to come round, so it floats across the waltz and lands with it on every 4th downbeat. In the 2/4 Gold Star it fits into 2 bars, where it becomes the march's own bhangra. Each group of three sweeps climbs (low, mid, high). A sweep on the last eighth of a bar takes the next bar's chord. |
| `Robo sarangi` (pan 0.64, fader -11 dB, Helm volume 0.3) | A thin saw plus square through Helm's formant filter, mono, legato | Written by hand in A harmonic minor (G# on E chords: the Kirwani colour). It sings in the bars where the voice holds a long note and holds where the voice moves. *Meend* = a legato glide (auto portamento, so only overlapping notes glide). *Murki* = quick 16th-note turns before a long note. In the Question it sinks while the voice's question rises. In the Prediction it climbs while the bass falls chromatically. In the End it holds the home A under the voice's C#. |

**Where they play:**

| Section | Bars | Omnichord | Robo sarangi |
|---|---|---|---|
| Verse 1, first half | 7–14 | — | — |
| Verse 1, second half | 15–22 | One sweep every 8 eighths | Sighs, from bar 16 |
| Question | 23–27 | — | Long falling line |
| Chorus 1 | 28–43 | Full 3+3+2 | Its own hook |
| Feed, Crack, Gold Star A | 44–63 | — | — |
| Gold Star B + A'' | 64–79 | 3+3+2 | — |
| Chorus 2 | 86–101 | Full 3+3+2 | Its own hook |
| Prediction | 102–117 | Full 3+3+2 | Rising line |
| Sleep | 118–121 | Sweeps that slow down | Fading |
| Sleep, End | 122–127 | — | Fading; last held A |

Neither track plays a C#.

**Checked:**
- **Clash scan** against every unmuted part, including the artist's takes, with Glok tracks raised 12: 40 of 456 Omnichord strings were dropped for a minor 2nd or 9th against another part. The sarangi has 0 such overlaps after the line was rewritten in 14 places.
- **Re-run:** the script produces a byte-identical snapshot.
- **Load:** the snapshot loads and renders in `ardour9-export` on a scratch copy.
- **Pitch:** an FFT of the sarangi's long notes is on pitch (C5 at 522.7 Hz, B4 at 494.2 Hz). The YIN tracker is fooled by the echo tails, so don't use it on this track.
- **Levels:** solo renders were measured against the artist's own GUI mixdown `export/nearcome_session.wav` (14:02, same length and sample-aligned). By section, the Omnichord sits 20–22 dB under the mix and the sarangi 17–20 dB under it (15 dB in the sparse Sleep and End).
- **Preview:** `export/T1_phase6_preview_your_mix_plus_inner.wav` is that mixdown plus the two solo renders. It is an approximation: each part went through the master limiter on its own.

**Not checked:**
- Nobody has heard it.
- The formant vowel (x 0.35, y 0.6) was not tuned by ear.
- The 14:02 mixdown is 12 minutes older than the snapshot.
