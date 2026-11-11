# Track 1 "Training Data" — Phase 1: autopsy, taste sheet, Track 2's expectations

10 November 2026. Everything here was read from the sessions and their MIDI; nothing was changed in `1/Track_1_Final`, `2/`, `3/` or the other tracks' analysis folders. Supporting data is in [data/](data/), the scripts that produced it in [tools/](tools/).

---

## 1. Autopsy of `Track_1_Final`

### The table in the brief holds. Seven additions

All eight rows of the brief's table are confirmed. What the closer look added:

1. **Tempo never moves.** 132 BPM from the first bar to the last, with no slowing anywhere, not even when the music box "winds down" (the notes are simply written further apart).
2. **The sung guide is 90% two note lengths.** Of 223 notes, 142 last exactly one beat and 59 last half a beat.
3. **The guide is exactly one octave too high, not unusable.** It runs Eb4–E5. Dropped an octave it runs Eb3–E4, which is inside your range with its top note on your ceiling.
4. **The "humanising" is about 15 ms of random scatter** on the notes of almost every part. Track 3's hand-played lines are three times looser than that and lean one way (see taste rule 7), which is why the sketch sounds nervous and Track 3 sounds played.
5. **The gold-stars section is already the only part on a perfect grid** (calliope and tuba, fixed loudness). That idea is already built in and works.
6. **There are two wrong notes, not one.** G# against E minor (the hum and the ending), and D# in the music box (bars 72, 78, 84, 90). Two dilute each other.
7. **The track called "Toy Piano" plays a General MIDI kalimba.** The music box and celesta are also stock GM patches. Three audio tracks exist and are empty.

### Keep, transform, drop

| | Idea in the old sketch | Verdict, in one line |
|---|---|---|
| **Keep** | "Maybe" falling B to G | Keep the notes: they are the first two notes of Track 3's hook (5 down to 3) |
| | Music box wound up, stopping one note short | Keep the gesture; it becomes the hook cell stopping before its last note |
| | Chorus logic: song / rhyme / picture, the third line changed | Keep: it is already "say it, say it again, change one thing" |
| | Gold stars on a perfect grid | Keep as the one machine-perfect section |
| | Projector click as a hard cut | Keep, as one real recorded click used everywhere |
| | Whispers overlapping in the outro | Keep, in your real voice |
| | Patter lyric "Count the faces, sort the names…" | Keep as raw material for the lyric step |
| **Transform** | Verse tune (E E F# G G F# E): small, stepwise | Keep the smallness, give it a rhythm of long and short notes |
| | Hook hum B–G–E–F#–A–B | Becomes B–G–A–(E): same first two notes, now the album's cell |
| | Wrong note G# | Keep one wrong note only; drop the D# |
| | Bass walking down in semitones (E–Eb–D–C#–C) | Save it for verse 2 only: it is the "something wrong underneath", and a cousin of Track 3's vocal sliding down in semitones |
| | "Robot hum" synth voice | Becomes the drone: the hum in the wall, born here |
| | 443 clicks | One click per slide in the verses; fast only in "Class is done" |
| | Ending: G# over an E major chord, then E | Keep "ends bright and unresolved"; the notes depend on the hand-off into Track 2 |
| | Sung guide Eb4–E5 | Rewritten inside C2–E4 |
| **Drop** | Ten movements in 2:21, chorus interrupted for 14 bars | Replaced by six or seven sections in 4s and 8s, chorus heard whole at least twice |
| | Stray 2/4 bars, 15-bar 2/4 march, the single 4/4 bar | Gone unless one picture truly needs one |
| | General MIDI soundfont on all 15 tracks | Gone; Track 3's own instruments instead |
| | Clarinet, muted trumpet, upright bass, brushes, tuba, calliope, choir, string section | A different band from Track 3; gone |
| | Random timing and loudness scatter | Gone; feel comes from hands (rule 7) |
| | Constant tempo | Gone; slows where a door opens (rule 10) |

---

## 2. The Track 3 taste sheet

Every later decision for Track 1 has to pass this page. Left: what Track 3 does, measured in `3/test/master-2.ardour`. Right: the test for Track 1.

| # | What Track 3 does | Test for Track 1 |
|---|---|---|
| **Instruments** | | |
| 1 | **One toy keyboard in disguise.** The tracks named sitar, recorder (×3), toy piano 1 and toy piano 1 riff all load the same sample library: a Panasonic Do-Re-Mi children's keyboard in DecentSampler. Only the settings differ. "Sitar" = filter closed to 905 Hz, dry, short. "Recorder" = filter 7.5 kHz, chorus 57%, reverb 25%, a 5-second fade. "Toy piano 1" = wide open, held like an organ. "Riff" = bright, plucked. | New colours come from re-setting an instrument already in the box, before adding a new one |
| 2 | **A small box.** Besides that keyboard: Resonator Glockenspiel V1 in three octaves, the Dexed FM toy piano (the hook), Surge XT pad, ZynAddSubFX bass, TyrellN6 ("dreamy"), Folk Art Violin. | Every pitched part in Track 1 uses one of these with its settings copied, or comes with a written reason |
| 3 | **Nothing is what its label says.** The "saxophone" is a harmonica; the "electric guitar" is a grand piano through a guitar amp. | No realistic orchestral or band instrument played straight |
| **Chords and tune** | | |
| 4 | **Chords are strummed, never struck.** MIDI Strum sits in front of the chord instruments; the voicing is stacked in layers (pad A3–E4, keys A4–C#5, bells A5–E6); the chord changes every two bars. | No block chords. Chord tracks carry MIDI Strum. Harmony moves slowly |
| 5 | **The hook is one dry voice, high up, starting on a long note:** E6 held about a beat and a half, then three short notes, then one long. Scale steps 5–3–4–1, then a semitone above home. | The hook is a single line, never harmonised, long–short–short–short–long |
| 6 | **Bell lines travel in octaves, loosely.** In the bridge the same rocking figure is played in three octaves, the second and third entering two and three bars after the first, like a round. | Doubling means octaves and a late entry, not thirds or pads |
| **Feel and time** | | |
| 7 | **The frame is on the grid; the tune is in the hands.** Strums, hook, key clicks and the two-note "call" sit exactly on the grid. The glockenspiel lines are played by hand: about 45 ms loose, on average 20–27 ms **ahead** of the beat, loud and soft notes ranging from about 50 to 127. | Accompaniment gridded. Melodic bell lines played in by you. No random scatter anywhere |
| 8 | **A rocking three-feel already lives inside the 4/4.** The bridge figure rocks between two neighbouring notes in dotted quarters (3+3+3+3+2+2 eighths every two bars), stepping down a note at a time. | Track 1's music-box figure is this rocking, in its natural three-time home |
| 9 | **No kick drum for the first 1:33.** Pulse comes from strums and clicks. | No drum kit at all in Track 1 |
| 10 | **Tempo is steady and only slows at doors:** 128 → 113 across two bars into the key change, 128 → 80 at the end, drawn one small step per beat. No wobble elsewhere. | Slowing only where a section ends or the music box runs down, drawn the same way |
| **Harmony** | | |
| 11 | **Home, then a bright wrong chord** (A → F#7). The sixth step of the scale is major where it "should" be minor. Things lift by a semitone: the hook ends a semitone above home, and the song moves up from A to Bb. | One bright wrong chord, one wrong note, one semitone lift. Each once |
| 12 | **The voice sits on the third and slides down in semitones,** in a small range (about Bb2–Eb4). | Sung line small and stepwise, inside C2–E4 |
| 13 | **The drone never stops:** A in three octaves, very quiet (about −40 dBFS), under everything. | The hum is present from before the first note to after the last |
| **Sound** | | |
| 14 | **Dirt on nearly every bus:** tape (CHOWTapeModel) or ZynDistortion. The bass runs through distortion at full drive, then is turned far down. | Every Track 1 bus passes through the same tape or distortion |
| 15 | **Dark top.** Almost nothing above 8 kHz in the mix; the 500–1000 Hz band carries about a third of the energy. | A Track 1 export shows the same picture on a spectrum |
| 16 | **Small rooms.** Reverbs are short (drum hall 0.4 s; glockenspiel reverb almost off; "sitar" fully dry). Depth comes from a dotted echo, not long tails. | No long, lush reverb |
| 17 | **Lopsided stereo.** One recorder hard left; pad, riff and the whole drum bus on the right; hook, bass and strummed chords in the middle. Nothing moves. | The room leans. Only two exceptions, both from the video: "Class is done" dead centre, and the bridge sliding side to side |
| 18 | **The mix is set, not ridden.** No sends, no fader automation. Parts enter and leave; that is the whole arrangement. | Dynamics come from who is playing, not from fader moves |
| 19 | **Master:** ACE EQ (−2 dB at 45 Hz, −1.5 at 280 Hz, +1 at 3 kHz, +2 shelf at 10 kHz) → ACE Compressor (2:1, −16 dB) → x42 limiter at −1 dBTP. | Same chain, copied |

**The short version:** a children's toy keyboard and three glockenspiels, strummed and played by hand over a steady grid, through tape, in a small dark room that leans to one side, with a hum underneath.

---

## 3. What Track 2's draft expects Track 1 to have started

Read from `_analysis/track2/STEP_A_blueprint.md` (last changed today, 16:21; I did not edit it). The whole file is a draft: its three key directions (A, E, F# Dorian) are still waiting for your choice there.

| What Track 2 plants | What it expects Track 1 to be the origin of | How settled |
|---|---|---|
| A music-box figure: the hook cell, **3 notes**, in dotted quarters over its 4/4, under the typing and in a four-bar "shadow" | Track 1's first melody | Firm in the draft, and it fits our plan exactly: four-note cell, stopping before the last = three notes sounded |
| A "3/4 ghost": hats in dotted eighths, bars 97–100 | Track 1's waltz | Loose. An arrangement detail that may move |
| One dry **projector click**, used as its Enter key and again in its last held bar | Track 1's slide projector | Firm, in all three directions. Track 1 has to supply the actual sound |
| The **A drone** as the first sound after Enter, in all three directions | Not listed as a seed, but it means Track 1's hum must be able to become that A | Firm |
| A "wrong note": a raised 4th in its intro chord | "Its G# against E minor" | **Not settled.** G# over E minor is a raised 3rd, and the raised 4th Track 2 uses is D# (in A) or A# (in E), so the two wrong notes match in idea but not in pitch. To sort out once Track 1's wrong note is chosen |

Assumed about Track 2, to be rechecked later: 128 BPM; opens with about 24 seconds of free-time typing, then Enter, then the drone.

---

## 4. Corrections to earlier documents

- **Track 3 report, bridge:** the Surge "riff" in bars 69–85 plays quarter-note broken chords. The chromatic eighth-note runs only begin in the Bb section (bar 89). The report's open question about which sample libraries are used is now answered ([data/track3_sampler_settings.txt](data/track3_sampler_settings.txt)).
- **The brief** said "a recorder is a primary-school instrument". True, but Track 3's recorder sound is the toy keyboard. The brief also asked for the tune to sit "a hair behind" the accompaniment; Track 3's hand-played lines sit a hair ahead. And it asked for a tempo map that breathes inside every line; Track 3's tempo is steady and only slows at doors. All three are corrected in the brief (marked "amended").
- **The brief** said 132 BPM "relates to nothing". It is close to 128, and 128 turns out to matter (next section).

---

## 5. What this already tells us about Checkpoint 2 (no decisions yet)

1. **Time feel.** Track 3's bridge and Track 2's draft both quote the music box in **dotted quarters at 128**. In three-time at 128, with the same eighth-note speed, that rocking is two notes per bar: a lullaby sway rather than an oom-pah-pah waltz. If Track 1 is written that way, Tracks 2 and 3 quote its tune at its true speed. A slower waltz at about 85 BPM, where each beat equals that dotted quarter, gives the same link. Both go into the sketches next to 96 and 192.
2. **Key.** In **A minor** the hook cell is E–C–D–A. Track 3's hook is E–C#–D–A. One note apart, and the hum (A) becomes the home note instead of a suspension. The "wrong note" would then be C#, which is Track 3's major third arriving early. Against it: A minor puts the cell at the top of your range (E4) or an octave down, and the Bible, the old sketch and Track 2's draft all say E minor. I will sketch both.
3. **The click is the most reused object on the album:** Track 1's slides, Track 2's Enter key and last bar, and it should be related to Track 3's key clicks. It should be one real recording.

---

## 6. Setup: what is settled, and what I still need

Settled from your answers: you have a MIDI keyboard and a microphone, you play piano, the song may run longer than the video's 90 seconds, and the report's section 13 stays.

Still open:

1. Has a direction (1, 2 or 3) been chosen for Track 2 in the other session? It changes Track 1's last ten seconds.
2. Is there anything in the "drop" list you want back?
3. Do you have anything real to record: a music box or anything with a wind-up key, a toy instrument, something that clicks like a slide projector, a fan?
