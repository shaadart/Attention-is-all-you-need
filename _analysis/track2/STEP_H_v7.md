# Track 2, v7: a real drummer, Lights Out, the drummer's last bar

Snapshot: `2/Track2_Ardour/AIAYN_Track2_v7.ardour`, built from v6 as you last saved it (19:01).
v6 and everything before it are untouched; to undo, open v6. Nothing was exported.
Built by `_analysis/track2/tools/v7_music.py` and `v7_snapshot.py` (settings in `v7_mix.json`).

Ardour was open on v6 while this was built. To hear v7: Session > Open, choose the snapshot `AIAYN_Track2_v7`.
Anything you change in v6 after 19:01 is not in v7.

Same song: 71 bars, same tempo map, same keys, same fader balance. Six MIDI files changed
(drums A and B, bass, Rhodes, chip arp, violin), two buses got plugins, four automation lanes changed.

## 1. The drums

**A fault in v6, now fixed.** v6 wrote its "high tom" on note 50. On the Blonde Bop kit note 50 is a *choked crash*.
Thirteen hits, in verse 2 and in three fills, were a choked cymbal instead of a tom. Read from the kit's sound file:
toms are 45 (rack) and 41 (floor); 43 and 47 are their edges; 40 is the snare edge; 46 is a half-open hat, 48 fully open.

**The performance.** The written part is v6's, bar for bar. What plays it is new:

| What a drummer does | How it is played now |
| --- | --- |
| One body, four limbs | One slow clock drifts for the whole player; hits on the same beat move together and flam by a few ms |
| Hands are not equal | In fills and sixteenths the weaker hand is about 5 softer |
| Ghost notes | Wander between snare centre and edge, land 5 to 10 ms late, sit 17 to 22 dB under the backbeat (measured on this kit; v6's were 23 to 29 under, close to inaudible) |
| Flams and drags | A grace note before the last hit of the big fills; a two-stroke drag into the backbeat every fourth bar of chorus 2 and the final chorus |
| Fills | Rush slightly, crescendo; the downbeat after a fill lands 7 ms late (the arm has to travel) |
| Hats | A loud hat is sometimes not fully shut; about 3 strokes in 100 do not quite land; the foot closes what the hand opened |
| Toms | Verse 2 is on the floor tom, centre and edge alternating |
| Final chorus | Ride tip, then the ride bell for the last two bars before TARGET: the most the kit ever plays |
| No machine-gun | The same sample is never fired twice at the same level; velocities are spread over all five sample layers |

**The sound.** I audited what is installed (AVL kits, Calf, LSP, Dragonfly, CHOW tape, Guitarix, x42, Zyn). Nothing new was needed.
Drum Bus chain, in order (also written in the bus's comment field):

1. CHOW Tape, before the fader: saturation and a little wow. Unchanged.
2. **ACE EQ (new):** -2.5 dB at 380 Hz, +2 dB at 1.6 kHz. Measured, not guessed: the bus had a box at 250 to 500 Hz and a hole at 1 to 2 kHz, where the stick sound lives.
3. Dragonfly Hall set as a small room (0.4 s). Its level now follows the story: normal; large at Lights Out; almost dry for the machine's count at TARGET; open on YES.
4. ACE Compressor 4:1. Unchanged.

The crushed second kit (Distorted Drum Bus) is unchanged.

## 2. Lift into Lights Out (bars 50 to 53)

I read "Lights Out" as the dark half of the 13th floor: bar 51 to the "lights on" marker at bar 54. The marker now says LIGHTS OUT.

1. **The breath.** The lift cuts off. For two beats nobody in the band plays. The Voice enters alone on B.
   The floor (bass F, then the Rhodes chord, rolled slowly) arrives two beats late, a tritone under the note already sounding. The room is revealed after you are in it.
2. **The violin's thirteenth note.** In the lift it rose one note per floor, B to A sharp. Now it goes one further, to B, and that note is the only thing that crosses the silence. Then it falls to A, the sharp 11th of the E flat chord under it.
3. **Twelve lights go out.** The chip arp was the lights of the wheel. Here it plays twelve single notes, all twelve pitch classes, each one a tone of the chord under it (E A B, G F sharp C, B flat E flat A flat, D F C sharp). Each note sags two semitones as it dies. They fall at irregular sixteenths, thrown left and right, narrowing.
4. **The heartbeat.** The kick plays lub-dub every two beats. Half of the song's tempo is about 62 a minute, a resting pulse. The foot keeps three against it. This pulse does not come back after YES.
5. **The room changes, not the players.** The Instruments bus (Rhodes, chip, pad, choir) loses its top end at bar 51 (shelf -14 dB from 1.8 kHz) and stands in a 5 second hall. The Voice and violin stay close and clear. At bar 54 the top end returns in one step: lights on.

No flute: the violin and the Voice already do that job, and a third thin voice there would crowd them.

## 3. The drummer's story and its end

Growth is as in v6 (hats, kick, rim, snare, toms, whole kit, ride). New:

- **Lights Out:** he is only a pulse and a foot.
- **TARGET to YES (bars 63 to 66):** his hands, the machine's clock. Exactly on the grid, room almost dry.
- **YES, bar 66 beat 1:** the last hit. The room opens. The crash is left to ring out on its own.
- **Bar 66, beats 2 to 4:** he lets go of the stick. It bounces on the snare like a dropped ball, each gap and each hit 0.74 of the one before, seven bounces, to rest. It is the only human-timed thing in the TARGET section, and it falls while the bomb falls.
- **Bar 66, beat 4:** one rim click. It is the same sound on the same beat as his first backbeat (bar 8).
- **After bar 66: no drum note, on either kit.** The generator refuses to write one. Only the crash tail decays into the drop.

## 4. Measured (headless, on a copy; v6 against v7)

- Whole song: -14.0 LUFS, peak -1.0 dBFS. Same as v6.
- Drum bus by section, v6 then v7 (dB RMS): verse 1 -39.0 / -40.1, pre -33.9 / -35.2, chorus 1 -30.0 / -30.3, verse 2 -29.4 / -30.0, chorus 2 -26.3 / -26.2, lift -27.7 / -28.9, final -26.0 / -26.5, TARGET -27.6 / -27.3.
  The growth from section to section is kept. Verse 1, the pre-chorus and the lift are about 1 dB quieter. Repeat captures differ by up to 1 dB (the tape's wow and chew are random).
- Drum bus 250 to 500 Hz: down 2.4 dB in chorus 2, 3.1 dB in the final chorus. 1 to 2 kHz: up 1.5 and 1.3 dB.
- The new plugins on Instruments change nothing outside bars 51 to 56 (chorus 1: -27.4 before, -27.3 after).
- Heartbeat: 6 to 8 dB above the bass in the 35 to 110 Hz band on the master. Felt more than heard.
- The last rim click peaks 16 dB under the YES hit and 8 dB above the crash tail it sits in.
- The lights do fall in pitch (E6: 1320 Hz at the start, 1247 Hz and falling late in the note).

## 5. Not verified, check first

- Checked as data (pitch, timing, level, spectrum), not by ear. Listen to bars 44 to 57 and 63 to 67 first.
- Violin, sitar and music box cannot be measured headless. The violin's two new notes are soft (velocity 56 and 47); if they are lost, raise `17 Violin`.
- The stick bounce is the boldest thing here. To remove it: delete the eight notes after beat 1 of bar 66 in `01 Drums A`.
- If the dark is too dark: raise the `gh` automation on Instruments > ACE EQ, or bypass that EQ.
- The Crowd Bus still has no input (`24 CROWD` is empty), so the cheers written into its automation are silent, YES included.
- Region gain, pan and every fader are as in v6.
