# Track 1: *Training Data* (Act I: Cause)

"Who's at the window?" the child asks in bar 23. "Will you come in?" For seven phases of this session, the room stayed empty. In Phase 8 a harmonium plays outside the door, dull and far away, and by the last chorus there are hands clapping, a mandolin on the child's tune, and new chords climbing under it.

This is the first song on the album and the smallest: one room, one child, a slide projector. A small robot is being taught. The first slide it keeps is a flower, and it sings with the same sweetness when the slides turn to war, because it has no word for what it sees. The song never says what is on the screen. The horror stays in the pictures, and the tune is meant to be hummed.

It is a waltz in A minor, 128 bars at 128 BPM. In Gold Star, bars 55 to 85, the metre narrows from 3/4 to 2/4 and the lesson turns into clockwork. A grown voice in the lyric says "Good. That's right." The child will spend Track 3 asking to hear it again.

The words are a draft in [`../docs/album/Lyrics.md`](../docs/album/Lyrics.md), and they have not been sung yet.

## What's here

- [`Training_Data_v4/`](Training_Data_v4/): The current Ardour session folder.
  - `Training_Data_v4_phase8.ardour`: **Latest snapshot** (Phase 8, "someone comes in": hands, harmonium, mandolin, new chords in bars 94–117, repairs and a full mix; built by `build_phase8.py` from the saved Phase 7).
  - `Training_Data_v4_phase7.ardour`: Phase 7 as the artist saved it on 2026-11-28.
  - `Training_Data_v4_phase6.ardour`, `_phase5.ardour`, `_phase4.ardour`, `_phase3.ardour`, `_phase2.ardour`, `Training_Data_v4.ardour`: Earlier phase snapshots kept inside the same session.
  - `export/Training_Data_v4_phase8_preview.wav` / `.mp3`: Phase 8, rendered with every plugin by `hidden_render.py`.
  - `export/nearcome_session.wav`: GUI mixdown of Phase 5.
  - `export/T1_phase6_preview_your_mix_plus_inner.wav`: That mixdown plus the two Phase 6 solo renders (an approximation, see the build log). **Read by `screens/studio/` and `video/track1/build_track1_blend.py`; don't rename or move it.**

## Notes and build scripts

- [`../_analysis/track1/TRACK1_BUILD_LOG.md`](../_analysis/track1/TRACK1_BUILD_LOG.md): Chronological build log for phases 1–8.
- [`../_analysis/track1/TRACK1_BRIEF.md`](../_analysis/track1/TRACK1_BRIEF.md): Musical brief and constraints.
- [`../_analysis/track1/tools/`](../_analysis/track1/tools/): Python builders (`build_phase2.py`–`build_phase8.py`), session helpers, and `hidden_render.py`, which renders a snapshot with all its plugins without opening a window.

## Video and 3D

- [`../Models/Track1_Training_Data.blend`](../Models/Track1_Training_Data.blend) & [`../video/track1/`](../video/track1/): Track 1 film scene, builder, and dataset, synced to Phase 6. See [`../video/README.md`](../video/README.md).
