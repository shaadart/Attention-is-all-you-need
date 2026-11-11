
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
