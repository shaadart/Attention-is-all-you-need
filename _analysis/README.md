# Analysis, build logs and tools

Track 2 has been through eighteen versions. One was rejected whole, and a few bars from version 8 are still the measure for the rest. This folder remembers why: what was asked, what the meters said, what changed, and what is still unheard.

Each track keeps its notes in markdown at the top, raw dumps in `data/`, and Python, Lua and shell scripts in `tools/`. To pick up the work, read the newest note first: [`TRACK1_BUILD_LOG.md`](track1/TRACK1_BUILD_LOG.md) for Track 1, [`STEP_R_v18.md`](track2/STEP_R_v18.md) for Track 2, and the [forensics report](track3/TRACK3_FORENSICS_REPORT.md) for Track 3.

## Track 1 (`track1/`)

- [`track1/TRACK1_BRIEF.md`](track1/TRACK1_BRIEF.md): Creative brief and target constraints
- [`track1/PHASE1_autopsy_and_taste_sheet.md`](track1/PHASE1_autopsy_and_taste_sheet.md): Review of the early sketch vs Track 3
- [`track1/V4_PHASE1_refinement_proposal.md`](track1/V4_PHASE1_refinement_proposal.md): Phase 1–5 refinement plan
- [`track1/TRACK1_BUILD_LOG.md`](track1/TRACK1_BUILD_LOG.md): Full build log and handover notes
- `track1/data/`: Sampler settings, bridge notes, sketch dumps
- `track1/tools/`: `build_v1.py`–`build_v4.py`, `build_phase2.py`–`build_phase8.py` (phase 8 keeps its notes in `phase8_music.py` and its levels in `phase8_mix.json`), `hidden_render.py`, `measure8/` (measurements on its stems), helpers

## Track 2 (`track2/`)

Chronological step notes (Steps B and C live in [`../2/blueprint/`](../2/blueprint/)):

1. [`track2/STEP_A_blueprint.md`](track2/STEP_A_blueprint.md): Initial arrangement blueprint
2. [`STEP_B_music.md`](../2/blueprint/STEP_B_music.md): Music structure and MIDI generator notes
3. [`STEP_C_lyrics.md`](../2/blueprint/STEP_C_lyrics.md): Lyric draft 1
4. [`track2/STEP_D_audit_and_direction.md`](track2/STEP_D_audit_and_direction.md): Audit and revision plan
5. [`track2/STEP_E_v4_world.md`](track2/STEP_E_v4_world.md): v4 world-building pass
6. [`track2/STEP_F_v5.md`](track2/STEP_F_v5.md): v5 snapshot notes
7. [`track2/STEP_G_v6.md`](track2/STEP_G_v6.md): v6 snapshot notes
8. [`track2/STEP_H_v7.md`](track2/STEP_H_v7.md): v7 drum remap & EQ/reverb notes
9. [`track2/STEP_I_v8.md`](track2/STEP_I_v8.md): v8 warm drums, farewell & clean endings
10. `track2/STEP_J_v9.md` to [`track2/STEP_O_v15.md`](track2/STEP_O_v15.md): v9 to v15 snapshot notes
11. [`track2/STEP_P_v16.md`](track2/STEP_P_v16.md): v16: a whistled tune from start to end, every zone its own place (rejected by the artist)
12. [`track2/STEP_Q_v17.md`](track2/STEP_Q_v17.md): v17: four hook tunes, the ending into Track 3, the research behind them, and the whole song, "it finishes your sentences"
13. [`track2/STEP_R_v18.md`](track2/STEP_R_v18.md): v18: the groove that does not stop, a second chorus with the chip arp of v12, claps from ear to ear, and how the drums go at CONFIRMED
- `track2/data/`: Session dumps, MIDI stats, vocal takes transcription
- `track2/tools/`: Snapshot builders (`v3`–`v18`), mix JSONs, `measure*/` capture and measurement scripts (`measure16/`: balance, arc, audibility, clashes)

## Track 3 (`track3/`)

- [`track3/TRACK3_FORENSICS_REPORT.md`](track3/TRACK3_FORENSICS_REPORT.md): Complete session forensics and addendum
- `track3/data/`: Parsed session dump, chord chart, MIDI region usage, pitch grids, audio measurements
- `track3/tools/`: `build_master3.py`, which writes `master-3.ardour` from `master-2.ardour`
