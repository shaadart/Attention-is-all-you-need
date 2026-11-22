# Track 1 — *Training Data* (Act I: Cause)

3/4 waltz, A minor, 128 BPM, the opening lullaby before Track 2.

## What's here

- [`Training_Data_v4/`](Training_Data_v4/) — Current Ardour session folder.
  - `Training_Data_v4_phase6.ardour` — **Latest snapshot** (Phase 6, built by `build_phase6.py` from the saved Phase 5).
  - `Training_Data_v4_phase5.ardour`, `_phase4.ardour`, `_phase3.ardour`, `_phase2.ardour`, `Training_Data_v4.ardour` — Earlier phase snapshots kept inside the same session.
  - `export/nearcome_session.wav` — GUI mixdown of Phase 5.
  - `export/T1_phase6_preview_your_mix_plus_inner.wav` — That mixdown plus the two Phase 6 solo renders (an approximation, see the build log). **Read by `screens/studio/` and `video/track1/build_track1_blend.py`; don't rename or move it.**

## Notes & build scripts

- [`../_analysis/track1/TRACK1_BUILD_LOG.md`](../_analysis/track1/TRACK1_BUILD_LOG.md) — Chronological build log for phases 1–6.
- [`../_analysis/track1/TRACK1_BRIEF.md`](../_analysis/track1/TRACK1_BRIEF.md) — Musical brief and constraints.
- [`../_analysis/track1/tools/`](../_analysis/track1/tools/) — Python builders (`build_phase2.py`–`build_phase6.py`) and session helpers.

## Video & 3D

- [`../Models/Track1_Training_Data.blend`](../Models/Track1_Training_Data.blend) & [`../video/track1/`](../video/track1/) — Track 1 film scene, builder, and dataset, synced to Phase 6. See [`../video/README.md`](../video/README.md).
