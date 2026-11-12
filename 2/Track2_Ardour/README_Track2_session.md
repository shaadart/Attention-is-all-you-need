
## Notes after first use (2026-11-11)

- The metronome click is connected to the Master inputs (`Click/audio_out 1`), as in the Track 3 session. Turn the click off before exporting, or it is printed into the bounce (beeps near 1037 Hz and 1420 Hz on every beat).
- "05 Pad (Surge saw)" was left soloed in the last save. Un-solo it to hear the band.
- `ardour9-export` (headless) does not render the instrument tracks of this session correctly: only the click, the Dexed toy piano and the key-click trigger come through. Small test sessions with the same plugins and routing export fine, so the cause is unknown. Export from the Ardour window instead.
- The takes recorded on 2026-11-10 (`Audio 1-1.wav`, `Take424`, `Take425`, `Take426_Audio 1-1.wav` in `interchange/Track2_Ardour/audiofiles/`) are not referenced by the session, because Ardour was closed without saving. Re-import them with Session > Import.

## v5 (2026-11-11)

- Latest snapshot: `AIAYN_Track2_v5` (81 bars; 8 bars inserted after bar 57). Notes: `_analysis/track2/STEP_F_v5.md`.
- In every snapshot before v5 the sitar and music-box samplers are empty (silent) and the bass and guitar are the ZynAddSubFX default sine.
- Headless listening works through `_analysis/track2/tools/measure/cap.sh` (Lua shell, real-time record on a copy). DecentSampler tracks stay silent there.

## v6 (2026-11-11)

- Latest snapshot: `AIAYN_Track2_v6` (71 bars, 2:17.9 to the cut). Notes: `_analysis/track2/STEP_G_v6.md`.
- Lift 45-50, 13th floor 51-56, final chorus in F major 57-62, TARGET to YES 63-66, the drop 67-71.

## v7 (2026-11-11)

- Latest snapshot: `AIAYN_Track2_v7` (same 71 bars as v6). Notes: `_analysis/track2/STEP_H_v7.md`.
- Drums re-performed on the kit's real note map (note 50 is a choked crash, not a tom). Lights Out at bars 51-53. No drum after bar 66.
- New plugins: ACE EQ on the Drum Bus; ACE EQ and Dragonfly Hall on Instruments (both silent outside bars 51-56). Each changed route has a comment.

## v8 (2026-11-12)

- Latest snapshot: `AIAYN_Track2_v8` (same 71 bars). Notes: `_analysis/track2/STEP_I_v8.md`. v7 is untouched.
- Drums warm (soft cymbal touch, new Drum Bus chain). Last drum note: beat 3 of bar 62. Both drum buses close by automation before TARGET.
- The fader is the last processor on Drum Bus, Distorted Drum Bus and Vocal Bus, so it also closes reverb and delay.
- New tracks: `18 Flute (Helm, finishes the phrase)`, `19 GHOST (your voice, granular)`. Key-click region after TARGET is muted.
