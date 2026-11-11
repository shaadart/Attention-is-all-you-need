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
