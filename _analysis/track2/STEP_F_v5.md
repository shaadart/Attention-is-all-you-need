# Track 2, v5: real instruments, the 13th floor, a measured mix

Snapshot: `2/Track2_Ardour/AIAYN_Track2_v5.ardour`. Open it from Ardour's snapshot list.
v4 and every earlier snapshot are untouched; to undo everything, open v4. Nothing was exported.

Built by three scripts in `_analysis/track2/tools/`: `v5_audio.py`, `v5_music.py`, `v5_snapshot.py` (settings in `v5_mix.json`).

## 1. What was wrong before any music was changed

I found a way to play the session without the Ardour window and record each bus, so this time the mix was measured, not guessed.
Four instruments were not what their track names said:

| Track | What it really was in v4 | Now |
| --- | --- | --- |
| 12 Sitar | An empty sampler. No library loaded. Silent | Track 3's sitar (the Do-Re-Mi toy keyboard patch) |
| 14 Music Box | An empty sampler. Silent. So v4's bell tune in the lift was never heard | Track 3's glockenspiel |
| 02 Bass | The ZynAddSubFX default sound: a plain sine. Nothing above 250 Hz | Track 3's bass patch |
| 06 Muted Guitar | The same default sine, 18 dB under the drums | Track 3's main electric guitar patch |

So v4 was drums plus one loud, dull Rhodes. In chorus 2 the Rhodes alone was as loud as the whole mix,
and everything above 2 kHz came from the drum kit. That is the "drums with instruments attached" sound.

## 2. The world (unchanged from v4)

A travelling fair on the school playground, one night, after rain. The lift is the giant wheel. v5 adds what is at the top.

## 3. The 13th floor: bars 57 to 65 (new)

Eight bars are inserted after bar 57. The song is now 81 bars, 2:36.8 to the cut (it was 73 bars, 2:21.5).
Everything from the old bar 58 onward sits 8 bars later: the sag is bar 66, the final chorus bar 67, YES bar 76, the slide bar 77.

**Why here.** The lift climbs twelve floors and the old song then gave one quiet bar on Fmaj7, "the floor that does not exist", and moved on.
That bar was the door. The new passage is the room behind it: the wheel stops at the top, and the machine looks down at the place it was taught.

**A different universe, the same album.**

- **Meter.** A waltz. Nine bars of 4 hold exactly twelve bars of 3 (36 beats). Twelve again: floors, layers, heads.
  The kick keeps counting in 4 under the waltz; the two meet every twelve beats. Track 1 is a waltz.
- **Tempo.** The wheel slows to 122, then creeps back: 124, 126, 128.
- **New lead: the Voice.** One voice, gliding between notes, vibrato that arrives late and is never quite regular.
  The song has no singer; this is the first time anything sings. Its shadow is a violin (Track 3's Folk Art Violin) on the long notes.
- **The tune.**
  1. Waltz bars 1 to 4: the hook in the minor, **B G A E | F**. That is Track 1's and Track 3's form of the cell (5 3 4 1 | flat 2).
  2. Bars 5 to 8, an octave higher: the shape you sang in your takes (5 6 5 4 3 4), with the sixth flattened.
  3. Bars 9 to 12: it climbs B, D, F sharp, G and then holds **E**. E is the 3rd of C, the 4th of B7sus4 and the root of the final chorus.
     The tune holds one note while the floor goes: the release is the harmony arriving under it.
- **The harmony.** The bass falls a semitone a bar: F, F, E, E flat, D, C sharp, C, B.
  Fmaj7#11, Cmaj7/E, E flat maj9, Bm7b5/D, A/C sharp (Track 3's key, one bar), C7, Em/B.
  The C7 is a German sixth: its B flat (toy piano) opens outward to B. Then the lights come on: **G, D/F sharp, C, C**, which is
  Track 1's "class is done" progression, and it ends the way Track 1 says: C falls to B (bar 66), and B7sus4 falls into E.
- **The conversation.** Rhodes rolls one chord a bar. Music box, the lead of the lift, now only accompanies (beats 2 and 3).
  Sitar answers the phrase ends with the 5 4 3 fall. Toy piano plays Track 3's hook at Track 3's own pitch (E C sharp D A | B flat) over the A chord.
  Choir comes in under the second phrase. Pad, guitar, ride cymbal and chip arp arrive only when the lights come on.
- **The air.** Wind (synthesised, different in each ear) fades in at the top and thins as the lights come on. The crowd is almost gone until bar 63.

## 4. The drummer

Rewritten bar by bar as one person with two hands and two feet. The written parts keep v3's identity; the playing changed.

- The snare sits behind the beat (8 ms in verse 1, 3 to 4 ms in choruses) and starts to rush on floors 9 to 12.
- The kick pushes 2 ms ahead in the choruses.
- Timing drifts slowly per limb; it does not jitter note by note.
- When the hats are sixteenths the hat hand is missing on the backbeat. After a crash the next hat is softer.
- An opened hat is closed by the foot.
- Ghost notes move from bar to bar. Fills run slightly downhill and three of them end with a flam.
- Bars 73 to 76 (TARGET to YES) stay exactly on the grid, as before: that is the machine.

Other players: chip arp stays on the grid but accents every third note (3 against 4). Choir entries and releases are staggered.

## 5. The mix, measured

Chorus 2, RMS of each bus, before the master:

| | v4 | v5 |
| --- | --- | --- |
| Drums | -25 dB | -27 dB |
| Rhodes and synths | -24 dB (Rhodes -22 alone) | -28 dB |
| Bass | -32 dB, sine only | -28 dB, with harmonics to 500 Hz |
| Guitar | -40 dB | -32 dB, with content to 2 kHz |
| Whole song | -20.7 LUFS, peak -4.3 dBFS | -14.2 LUFS, peak -1.0 dBFS (Track 3's master: -14) |

Changes:

- **Rhodes** -4 to -9 dB, panned left (0.34). **Guitar Bus** -9.4 to -3 dB (stays right). **Drum Bus** 0 to -1.5 dB.
- **Pans** opened: sitar left (0.22), lead just left (0.42), chip right (0.62), toy piano right (0.8). Before, everything leaned right.
- **Master.** The fader was -3.3 dB after the limiter, so the ceiling meant nothing. Fader now 0 dB, limiter input +7 dB, ceiling -1 dB.
- **Vocal Bus** (un-muted; it carries the Voice and violin): a hall (2.4 s) and a dotted delay added after its EQ.
- **Tried and removed:** tape saturation on the drum bus. It cost 2 dB of top end and did not tame the peaks.
- No other plugin was added.

Loudness by section (higher is louder): chorus 2 -13, floors 9 to 12 -12, 13th floor -18, -17, -13, sag -11, final chorus -12.

## 6. Automation

| Lane | What it does |
| --- | --- |
| Crowd Bus fader (cheers) | As v4, moved. Nearly gone at the top; they look up from bar 63; the largest cheer at bar 67 |
| 16 The Voice fader | Small at first, full for the second phrase, dissolves into the first half-bar of the final chorus |
| Bass Bus fader | Half level under the first eight waltz bars: the ground is far below |
| 05 Pad, 08 Choir faders | As v4, plus a slow rise under "lights on" |
| 14 Music Box fader and pan | Lead level in the lift with the sway; accompaniment level at the top |
| 04 Chip Arp pan | In the lift it jumps side to side, one side per floor |
| Drum Bus reverb depth | The room opens at bar 57 (the kit is far away) and closes at bar 66 |
| 25 AIR fader | Wind in at bar 57, out by bar 67; open again for the E6 ring after the cut |
| 11 Lead fader | +2 dB for the final chorus |

## 7. Not verified, and what to check first

- **DecentSampler does not load its samples without the window**, so sitar, music box and violin could not be measured.
  Their faders (-9, -14, -14 dB) are set from Track 3's own levels. Balance these three by ear first.
- **The tune and the drum feel were checked as data** (pitch, timing, level), not by ear. Listen to bars 57 to 67 before anything else.
- The Voice patch is built in Helm from numbers. If it is too plain, the patch is on track 16; the notes will work with any mono lead.
- `24 CROWD` is still empty. The cheers automation shapes whatever you record there.
- Track names changed: 15 is now `16 The Voice (Helm)`, 09 is `17 Violin (shadow of the Voice)`, 25 is `25 AIR`.
- The video timings after 1:45 move 15.3 s later. Final chorus 2:04.3, TARGET 2:15.5, YES 2:21.1, slide 2:23.0, cut 2:36.8.
- If eight extra bars are too long, say so: the passage can be cut to six bars of 4 (eight of waltz) without losing the tune's ending.

## 8. How the measuring works

`tools/measure/cap.sh` plays a copy of the session in Ardour's Lua shell and records up to three buses into the copy's empty audio tracks.
The copy and the recordings live in a temporary folder, not in the project. `ardour9-export` still fails on this session; this route does not.
