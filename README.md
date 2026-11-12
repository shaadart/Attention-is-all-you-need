# Attention Is All You Need

A three-track album. One song per numbered folder; each holds only the current Ardour session.

| # | Song | Session (open this) | Latest snapshot | Bounce | Notes |
|---|---|---|---|---|---|
| 1 | Training Data | `1/Training_Data_v4/` | `Training_Data_v4_phase5.ardour` (phase 2–4 snapshots kept beside it) | none yet | `_analysis/track1/TRACK1_BUILD_LOG.md` |
| 2 | Attention Is All You Need | `2/Track2_Ardour/` | `AIAYN_Track2_v8.ardour` (script-built, not yet opened in Ardour); `AIAYN_Track2_v7.ardour` is the last one opened and saved | `export/session.wav` (bounced from v7) | `2/Track2_Ardour/README_Track2_session.md`, `_analysis/track2/STEP_*.md` |
| 3 | Yours Truly, AI | `3/test/` | `master-2.ardour` (`test.ardour` kept: original, Track 2 borrows its toy piano) | `export/mastered.wav` | `_analysis/track3/TRACK3_FORENSICS_REPORT.md` |

```
docs/        Album Bible.md (concept, lyrics), Videography.md (video treatment)
1/ 2/ 3/     Ardour sessions, one per song
2/Track2_Blueprint/   Track 2 blueprint, music and lyrics steps, MIDI, rough mockup
_analysis/   build logs, briefs, data dumps and the Python tools that built the sessions
```

- Where the Album Bible and a session disagree, the session wins.
- Unimported vocal takes for Track 2 (`Take424`–`Take426`, `Audio 1-1.wav`) sit in `2/Track2_Ardour/interchange/Track2_Ardour/audiofiles/`. Do not delete them.
- Older drafts (Track 1 sketches and v1–v3, Track 2 SoundCraft versions, old Track 3 snapshots, session backups) were deleted on 2026-11-12. They remain in git history; logs in `_analysis/` that mention them are historical.
- `*.wav` and `*.sf2` are stored with Git LFS.
