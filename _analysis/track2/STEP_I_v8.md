# Track 2, v8: warm drums, the farewell, clean endings, the 13th floor

Snapshot: `2/Track2_Ardour/AIAYN_Track2_v8.ardour`, built from v7 as you saved it (20:03). v7 is untouched; to undo, open v7.
Nothing was exported. Built by `_analysis/track2/tools/v8_music.py`, `v8_audio.py`, `v8_snapshot.py`.
Every MIDI source of v8 is a `V8_` copy, so saving v8 cannot rewrite a file v7 uses.

Kept from your v7: the deleted chip-arp notes in the intro, the Voice region ending at bar 71, the Pad trim,
the Voice's mute and Helm-volume lanes, `11 Lead Synth` muted.
Changed back: both drum buses are un-muted, so the new drums can be heard.

## 1. Drums

Measured cause (each sample of the kit at five velocities): at equal velocity a hat or cymbal is as loud as the kick and snare,
sits at 5 to 7 kHz, and the half-open hat sizzles for 850 ms. v7 played half-open hats on every off-beat of the choruses.
The Drum Bus carried everything above 2 kHz in the whole mix.

- **Touch** (`touch()` in `v8_music.py`): hats under velocity 77 (the kit's third layer: 2 kHz, not 7), half-open hats rare and under 55,
  crashes under 81, rim under 63, no ride bell, kick and snare capped near 102. Ghost notes unchanged.
- **Choruses**: chorus 2 on closed hats, one half-open every two bars. Final chorus on the ride tip (the warm cymbal of this kit), foot on 2 and 4.
- **Chain** (Drum Bus, in order): CHOW Tape (treble tone down) > ACE EQ (+1.5 dB under 90 Hz, -2.5 at 380 Hz, -2 at 3.8 kHz, shelf -3 dB from 6 kHz)
  > Dragonfly room (dark, more early reflections) > ACE Compressor 3:1, attack 6 ms > fader.
- A v7 bug fixed: after a ghost note, the rest of that bar's backbeats moved to the snare edge.
- The Blonde Bop HotRod kit was tested and is brighter, not darker. Not used.

Measured, chorus 2, v7 then v8: Drum Bus RMS -26.3 / -30.4 dB, peak -4.9 / -11.9, 2-4 kHz -37 / -47, 4-8 kHz -36 / -48, 8-16 kHz -40 / -51,
60-120 Hz -32 / -34. Master above 4 kHz is 10 to 12 dB lower.

## 2. Endings

- **16 The Voice**: Helm itself had no delay or reverb. The sound after your trim was the Vocal Bus hall (2.4 s) and dotted echo,
  which sat after the fader. The fader is now the last processor of the Vocal Bus. The echo is off from bar 70;
  the bus closes between beat 1 and beat 2.5 of bar 71. Measured: digital silence on the Vocal Bus from 136 s (v7: audible to 149 s).
- **Bass Bus, Instruments**: closed at the cut (bar 72). The last bass note rang about half a second past it.
- After the cut: the E6 ring, then digital silence from 142 s (v7: Voice reverb until 149 s).

## 3. No drums from TARGET

- The last drum note is the pedal hat on beat 3 of bar 62. Beat 4 is air (the mirror of the beat of air before chorus 1).
- **The farewell** (bars 61-62): bars 5-8 backwards. Snare becomes rim, kick thins, hats fade, the foot closes the hat. The room grows as he leaves.
- Drum Bus fader automation closes the bus at bar 63; Distorted Drum Bus at bar 61. Measured: digital silence on the Drum Bus from 117 s to the end.
  A drum note written after bar 62 will not sound until that automation is edited.
- The typewriter region `CLICKS final+slide (bars 65-71)` is muted (percussion). Un-mute the region to bring it back.

## 4. Lift to Lights On

Worked back from the ending: the Voice tries Track 3's hook alone and cannot finish it. So the 13th floor now holds what it loses.

- **19 GHOST**: your own voice. The held B3 and B flat of Take424, cleaned, tuned, frozen by granular synthesis (140-240 ms grains, each a few cents apart,
  spread in stereo). It sings B in unison under the Voice, stays when the Voice leaves the note, leans to B flat over E flat major, returns,
  breathes in, and is cut off the instant the lights come on. It is never heard again. (The boot screen's hidden line: I AM NOT A MACHINE.)
- **18 Flute** (Helm: sine, breath noise, late vibrato), seven notes: F, F sharp into the light (F sharp against the F of the chord, half a beat),
  G, then Track 3's hook complete, 5-3-4-1 in G (D B C G), falling while the Voice rises. Both arrive on G5 together. Starts far, comes near.
- The Voice's echo opens in the dark (wet 27, feedback 40) and closes at Lights On.
- The Instruments hall now grows through the lift (0 to 7), so the last floor rings into the two beats of nobody.

Measured: flute pitches F5 F#5 G5 D6 B5 C6 G5 within 12 cents; ghost B3 / B flat 3 / B3 within 6 cents, no hiss above 4 kHz.

## 5. Not verified, check first

- Nothing was checked by ear. Listen to: chorus 2 drums, bars 51-56, bars 60-63, bar 70 to the end.
- Flute and ghost were levelled after the last capture (flute 5 dB, ghost 7 dB under the Voice, by calculation).
- Violin, sitar, music box (DecentSampler) cannot be measured headless.
- Whether Helm applies the flute's late vibrato exactly as written: pitch drift was seen, depth not measured.
- Ardour sets pan automation to Off when it loads a session. v7's "lights thrown left and right" never played. v8 uses no pan automation.
- The mix is darker above 4 kHz. If too dull: raise `gh` on Drum Bus > ACE EQ.
- `24 CROWD` is still empty, so the cheers are silent.
