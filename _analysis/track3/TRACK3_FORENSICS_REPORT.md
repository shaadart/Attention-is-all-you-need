# Track 3 "Yours Truly, AI" — Forensics Report

Source of truth: `3/test/master-2.ardour` (Ardour 7, session format 7003) and `3/test/export/mastered.wav`.
Nothing in the original session was modified. All supporting data files are in this folder.

Where the Album Bible and the session disagree, the session wins. The disagreements are large (see section 9).

---

## 0. Headline facts

| Fact | Value |
|---|---|
| Tempo | **128 BPM**, constant, 4/4. Not 70. |
| Key | **A major** (0:00–2:37), pivot on **F7** with a ritardando (2:37–2:41), then **Bb major** (2:41–end). |
| Length of master | 3:44.78 (224.78 s) = session bars 3 → 122 |
| Opening sound | A-major stack already sounding at 0:00: sub A1 (55 Hz), drone A3 (220 Hz), C# and E above. Typewriter clicks on a 16th grid. |
| First struck chord | Bar 5 (0:03.75–0:04.06): strummed A major, wide voicing (A3–E4 pad, A4–C#5 keys, A5–C#6–E6 bells) |
| First melodic figure | Sitar pickup **E7–D7–C#7** (5–4–3) at ~0:01, then toy-piano hook **E–C#–D–A | Bb** at bar 6 (0:05.6) |
| Bass entry | Bar 9, 0:11.25, A1 |
| Kick entry | Bar 53, **1:33.75** (no kick for the first 1:33) |
| Last chord | Not Bb. **Eb in the bass (Eb2) under a Gm triad**, toy piano F–D–Eb–**A**, Rhodes F, with the **A3 drone still ringing** = an Eb-rooted Lydian smear. Master stops at about -25 dBFS with sound still present (no silence, no final decay). |
| Final tempo | Slide 128 → 80 over bars 118–121 (3:35.9 → 3:44.8). Ends at 80 BPM. |
| Loudness | -14.0 LUFS integrated, -0.84 dBTP true peak, -1.0 dBFS sample peak |
| Vocals | **No vocal in the export.** Both vocal audio tracks ("Apr 25 at 17-31", two routes) and "Audio 1" are muted in master-2. The mastered file is instrumental. |

---

## 1. Session map

**Format:** 48 kHz, native float RF64/WAV. Export `mastered.wav` is 48 kHz / 24-bit stereo. `session.wav` and `nearcome_session.wav` are 16-bit.

**Master chain** (fader at -3.3 dB):
1. ACE EQ (LV2): low shelf 45 Hz -2 dB; bell 280 Hz -1.5 dB (BW 1.2); bell 3 kHz +1 dB; high shelf 10 kHz +2 dB.
2. ACE Compressor stereo (LV2): threshold -16 dB, ratio 2:1, attack 30 ms, release 200 ms, knee 6 dB, makeup +2 dB.
3. x42 Digital Peak Limiter stereo (LV2): input gain +3 dB, threshold -1 dBTP, release 10 ms, true-peak on.

**Timeline markers:** `mark2` at bar 52|4.6 (1:33.6, the band entry), `end guitar` at bar 69|1.8 (2:03.8), `mark3` at bar 118|1.4 (3:35.9, start of the final slide).

### 1a. Tracks that sound in the export (unmuted, with notes)

Plugin type key: LV2 = free, reusable anywhere in Ardour. VST3 / VST2(lxvst) / LADSPA noted.

| Track | Instrument / chain | Out → bus | Fader | Pan | Plays |
|---|---|---|---|---|---|
| DRONE A | audio file `AI_drone_A` (229 s), pitched **A** (A3 fundamental 220 Hz + A4, A5 partials). File RMS -40 dBFS | Master | 0 dB | C | Whole song, never stops. Still audible in the last second. |
| KEY CLICKS | audio file `AI_keyclicks6`, typewriter clicks on an exact **16th-note grid** (median IOI 0.117 s = 1/16 at 128). Density: ~2/s in A section, 7–9/s at 2:06–2:26 and 2:36–3:20, then thinning. | Master | -14.7 dB | C | 0:06 → end |
| sitar (high ovtave) | DecentSampler (VST3) | Master | -6.4 dB | C | pickups bar 3, 7–10, 15–19, 23–52. Range E6–G7. |
| SurgeXT 1 | Surge XT (LV2) → Gxswitched_tremolo (LV2) | Instruments bus (ZynAlienWah LV2 active; Dragonfly Hall bypassed) | -12.9 dB | 0.65 R | Pad chords A3–E4, bars 5–53, 69–85 |
| dreamy | MIDI Strum (LV2) → TyrellN6 (VST2) | Intruments 2 (ACE EQ, high shelf +4 dB @ 6 kHz) | -5.0 dB | C | Strummed chord tones A5–E6, bars 5–52, 71–87 |
| toy piano 1 | MIDI Strum → DecentSampler | toy piano bus (CHOWTapeModel VST3) → Intruments 2 | -11.6 dB | C | Strummed chord voicing, bars 5–52, 68–87 |
| **toy piano** | **Dexed (VST3)** | Intruments 2 | -8.2 dB | C | **The hook**: bars 6, 10, 51, 72, 88, 104, 116, 120 |
| bass | ZynAddSubFX (LV2) | Bass Bus (ZynDistortion LV2 type 13, drive 127, level 127; bus fader **-59 dB**) | -0.1 dB | C | bars 9 → 121. Range Eb1–F2. Audible as sub (F#1 46 Hz, Bb1 58 Hz, Eb2 78 Hz measured in master) because the distortion adds huge gain before the fader. |
| recorder / recorder 2 | DecentSampler | Master | +0.9 / +0.7 dB | hard L / C | two-note call figure, bars 23–52 |
| recorder 1 | DecentSampler | Master | -12.2 dB | C | 5-note runs at bars 24, 36, 44 |
| Toms | Black Pearl Drumkit Multi (LV2) | Drum Bus | -2.0 dB | 0.83 R | bar 44|4 → 87 |
| Toms 1 | Black Pearl Drumkit Multi | Drum Bus | -2.6 dB | C | bars 67–86 |
| kick | Blonde Bop Drumkit (LV2) | Drum Bus | -3.8 dB | C | bars 53–86 |
| snare 1 / snare 2 | Blonde Bop Drumkit | Drum Bus | 0 / -0.3 dB | C / 0.12 L | bars 53–85 / 53–69 |
| Drum Bus | Dragonfly Hall (LV2): dry 67%, early 20%, late 8%, size 15.6 m, width 109%, predelay 19.6 ms, decay 0.41 s, low cut 58 Hz, high cut 13.3 kHz, modulation 46% → ZynDistortion (type 8, drive 81, level 83, LPF 101) → CHOWTapeModel (VST3) | Master | **-25.6 dB** | 0.99 R (!) | |
| main electric guitar | ZynAddSubFX → GxAmplifier-X (LV2) | Guitar Bus | +6.0 dB | C | bars 52|4 → 70 |
| +4 | MIDI Chromatic Transpose +4 → ZynAddSubFX → GxAmplifier-X | Guitar Bus | +4.1 dB | C | doubles the guitar a major third up |
| -12 semitone guitar | Transpose -12 → ZynAddSubFX → GxAmplifier-X | Guitar Bus | -3.8 dB | 0.84 R | bars 61–70 |
| Guitar Bus | GxReverb-Stereo (LV2): 33.5% wet, room 0.86, damp 0.5 → CHOWTapeModel | Master | -9.4 dB | | |
| main electric guitar 1 / 1 1 / 1 1 1 | MIDI Strum → sfizz (VST3) → Guitarix (VST3) | Guitar Chords Bus (ACE Delay LV2: tempo-synced, dotted, 32% wet, 76% feedback, LPF 11.3 kHz) | -20.9 / -13.2 / -12.1 dB | C | strummed chords bars 49–69 |
| Synth | Helm (LV2) | Guitar Chords Bus | -21.4 dB | C | bars 52–67 |
| Glok / Glok Low / Glok Highest | Transpose → DecentSampler | Glokenspeil Bus (ZynDistortion VST2; bus fader -21 dB) | -5.4 / -6.5 / -17 dB | C | bars 69–84 |
| riff | Surge XT (VST3) | Master | -12.2 dB | 0.68 R | chromatic 8th-note runs, bars 69–85 and 89–109 |
| toy piano 1 riff | DecentSampler | Master | -14.6 dB | C | bars 69–84 |
| rhodes | Surge XT (VST3) | Master | **-31 dB** | C | very high register F6–Bb7, bars 72–80, 89–120. Near-inaudible; check. |
| rhodes 1 | Surge XT → Dyson compressor (LADSPA) | Master | -10 dB | C | bars 75–76 only |
| saxophone 1 | sfizz | Instruments bus | -10.3 dB | C | bars 77–80 |
| Surge XT 2 (chorus) | Surge XT (LV2) → tremolo | Instruments bus | -18.8 dB | C | chord pad bars 84–120 |
| Surge XT 2 (chorus) 2 | MIDI Strum → DecentSampler | its own "Main Output" bus → Master | -0.3 dB | C | same chords, bars 84–120 |
| Surge XT 2 (chorus) 2 1 | DecentSampler → tremolo | same bus | +1.1 dB | C | same chords one octave down |
| String / String 1 | DecentSampler | String Bus (**fader -56 dB**, no plugins) | -8.3 / -6.6 dB | C | descending lines bars 86–120. Probably inaudible in the export. Check. |
| fill | Blonde Bop Drumkit | Distorted Drum Bus 1 | -0.8 dB | C | bars 86–87, 94–95, 98–100, 110–116 |
| fill 1 | Black Pearl Drumkit Multi | Distorted Drum Bus 1 | -0.8 dB | C | bars 89–93, 120 |
| semiopen hi hat 1 1 | Black Pearl Drumkit Multi (plays a full kit: kick C2, snare D2, ride Eb3, crash C#3) | Distorted Drum Bus 1 | -0.3 dB | C | **the Bb-section groove**, bars 88–120 |
| Distorted Drum Bus 1 | Guitarix (VST3) → CHOWTapeModel → ZynDistortion (type 9, drive 124, level 105, HPF 93) | Master | -11.8 dB | | |

### 1b. Tracks that exist but do not sound

Muted: HEAVEN (Helm, octave-down pad), Audio 1 (56 s mono audio), semiopen hi hat (Blonde Bop), electric guitar and electric guitar 2 (ZynAddSubFX + guitarix_distortion), **Apr 25 at 17-31 and Apr 25 at 17-31 1 (the vocal)**, MT-PowerDrumKit, string / string 1 (Surge), bass 1, semiclosed hi hat 1, saxophone, Surge XT 2 (chorus) 1, Domra (low), drum synth, semiopen hi hat 1.
Faders at or below -35 dB (effectively silent): clarinet (-35 dB), sitar (low octave) 1 (-53 dB), guitar prometo middle 1 (no notes).
No regions: Helm, Helm 1 1 (Surge XT), yiee, creepy ups and downs piano, sitar (low octave), sitar (low octave) 2, Toms 1 1, +8 semitone guitar.

No sends are used anywhere. All routing is direct track → bus → Master. No gain automation on any route.

### 1c. Plugins you can reuse for Track 2 (all present in this session)

- **LV2 (free):** ACE EQ, ACE Compressor, ACE Delay, x42 Digital Peak Limiter, Helm, Surge XT, ZynAddSubFX, ZynDistortion, ZynAlienWah, Dragonfly Hall Reverb, GxReverb-Stereo, GxAmplifier-X, Gxswitched_tremolo, MIDI Chromatic Transpose, MIDI Strum, Blonde Bop Drumkit, Black Pearl Drumkit Multi.
- **VST3:** DecentSampler, Dexed, sfizz, CHOWTapeModel, Guitarix, MT-PowerDrumKit.
- **VST2 (lxvst):** TyrellN6, ZynDistortion.
- **LADSPA:** AM pitchshifter, Dyson compressor, guitarix, guitarix_distortion.

---

## 2. Tempo and time

Tempo map (from the session XML):

| Bars | Tempo | Time in master |
|---|---|---|
| 1–86 | 128 constant | export begins at bar 3 = 0:00 |
| 87–88 | ritardando, one step per beat: 127, 125, 123, 121, 119, 117, 115, 113 | 2:37.50 → 2:41.51 |
| 89–117 | 128 | 2:41.51 → 3:35.88 |
| 118–121 | slide, one step per beat: 127.4, 126.2, 124.5, 122.4, 120.1, 117.4, 114.4, 111.2, 107.7, 104.0, 100, 95.8, 91.4, 86.8, 82.0 | 3:35.88 → 3:44.78 |
| 122 | 80 | end of session range |

Meter 4/4 throughout. The two tempo events are structural: the first ritardando is the door into Bb; the second is the ending.

### Section map (bar numbers are session bars; times are in `mastered.wav`)

| Time | Bars | Section | What happens |
|---|---|---|---|
| 0:00 | 3–4 | Pickup | Drone + clicks + A-major pad stack already sounding; sitar E7–D7–C#7 at ~0:01 |
| 0:03.75 | 5–22 | Verse 1 (18 bars) | Strummed A chord; toy-piano hook bars 6–7 and 10–11; bass bar 9. Harmony in 2-bar blocks: A A F#7 F#7 A A F#7 F#7/Bb A A Bm Bm F#7/Bb F#7 E E E E/G# |
| 0:37.5 | 23–38 | Verse 2 (16 bars) | Recorder two-note call figures every 2 bars; sitar; pads. A(4) D(4) Bm(4) E(4) |
| 1:07.5 | 39–52 | Chorus 1 (14 bars, still no kick) | A(3.5) F#7(4.5) Bm(1) D+(1) E(2) A(2). Toms enter bar 44|4. Guitar chords with delay from bar 49. Toy-piano hook bar 51. |
| 1:33.75 | 53–68 | Instrumental / guitar section (16 bars) | Kick + snares + electric guitar (with +4 and -12 doublings) + Helm synth. A(5) D(3) F#m(4) C#(2) D(1) E(1) |
| 2:03.75 | 69–85 | Music-box bridge (17 bars) | Glockenspiels, toy-piano riff, chromatic "riff" runs, Rhodes, sax. Harmony leaves home: A A C#m/G# A | Bbm Bm G#m E | Eb cluster Eb7 → F7 |
| 2:35.6 | 86–88 | Pivot | F7 held, drums thin, tempo sags 128 → 113 |
| 2:41.5 | 89–104 | Final section A, Bb major (16 bars) | New groove (Black Pearl kit on the distorted bus), strings, Surge chord pads, riff. Bb(4) Eb(4) Cm(4) F(4) |
| 3:11.5 | 105–117 | Final section B (13 bars) | Bb(4) G(5) F(3) Gm. Toy-piano hook in Bb at bars 104–105 and 116–117. Clicks densest 2:36–3:20. |
| 3:35.9 | 118–121 | Outro slide to 80 | Gm → Gm/Eb → [G Bb F D] → bass Eb2, toy piano F–D–Eb–A, Rhodes F. Drone A continues. |
| 3:44.78 | 122 | Cut | Master ends at -25 dBFS, no silence, no fade to nothing |

Vocal-free instrumental stretch (per the muted guide vocal): bars 53–68 (1:33–2:03) and from bar 117 to the end.

---

## 3. Harmony as it really is

Derived from the MIDI notes of every audible track, weighted toward the bass. Full half-bar chart: `data/chords_per_half_bar.txt`.

**Key centre 1: A major (bars 5–74).** The signature move is **A → F#7**: tonic to the dominant of ii, with A# (written Bb in the session) in the bass half the time. It is the chord that makes the toy-piano hook's last note (Bb) make sense. Other chords: Bm (ii), E (V, often E/G#), D (IV), F#m (vi), C#m/G#, one D augmented, one C# major (bars 63–64, the brightest wrong-note chord in the song).

- Verse 1 (bars 5–22): | A | A | F#7 | F#7 | A | A | F#7 | F#7/Bb | A | A | Bm | Bm | F#7/Bb | F#7 | E | E | E | E/G# |
- Verse 2 (bars 23–38): | A ×4 | D ×4 | Bm ×4 | E ×4 |
- Chorus 1 (bars 39–52): | A | A | A | A/F#7 | F#7 | F#7 | F#7/Bb | F#7/Bb | Bm | D+ | E | E | A | A |
- Guitar section (bars 53–68): | A ×5 | D ×3 | F#m ×4 | C# ×2 | D | E |
- Bridge (bars 69–85): | A | A | A | A | C#m/G# | C#m/G# | A | A | Bbm | Bb° | Bm | Bm | G#m | G#m | E | E/F# | Eb(+Db) | Eb7 | F7 |

**Pivot (bars 85–88):** F7 (F A C Eb), bass F then A, ritardando 128 → 113. This is the Bible's "F7 pivot" and it does exist, but it arrives from an Eb-rooted cluster, not from D#m7.

**Key centre 2: Bb major (bars 89–121).**
- | Bb ×4 | Eb ×4 | Cm ×4 | F ×4 | (bars 89–104)
- | Bb ×4 | G ×5 | F ×3 | Gm | (bars 105–117). The G major (bar 109–113) is the Bb-section equivalent of the C# major in the A section: VI as a bright major chord.
- Outro (118–121): Gm, Gm/Eb (= Ebmaj7 colour), then bass Eb2 under G–Bb–D–F and the toy piano's A: an Eb Lydian chord with the A3 drone adding the #11.

**Key relationship:** the semitone lift A → Bb. The drone stays on A through the Bb section, so the whole last third sits on a major-seventh rub (A against Bb) that never resolves.

### The first 10 seconds in detail (this is where Track 2 lands)

| Time | Event |
|---|---|
| 0:00.0 | Already sounding: sub A1 (55 Hz, strongest partial), drone A3 (220 Hz), C#3, E4, C#4, E2, E5, C#5, A4. RMS -19.7 dBFS. Reads as a wide, soft A-major pad with a sub. **Caveat:** no MIDI region in master-2 plays C# or E before bar 5, so this pad is either a synth note-on before the region start or the export came from a slightly different save. The pad is real in the audio; its source in the session is unconfirmed. |
| ~0:01.0 | Sitar (high) pickup E7–D7–C#7 (5–4–3), quiet, right at the top of the spectrum |
| 0:03.75–0:04.06 | Bar 5. A-major strum: SurgeXT 1 (A3 C#4 E4, long), dreamy (A5 C#6 E6), toy piano 1 (A4 C#5 E4). Onsets land 0.3 s late because of MIDI Strum spread. |
| 0:05.6 | Bar 6. **Toy-piano hook (Dexed): E6 (held 1.4 beats) – C#6 (8th, beat 2.5) – D6 (beat 3) – A5 (beat 4)** |
| 0:07.5 | Bar 7. Chord moves to **F#7** (F#3+Bb3 pad, F#5+Bb5 bells). Toy piano lands **Bb5**, held 3 beats. Sitar E7–D7–C#7–D7–C#7–B6–A6–G#6–F#6 descending run (bars 7–9). |
| 0:09.4 | Bar 8. Clicks and pads continue; onsets every 2 beats (half-bar pulse). |
| 0:11.25 | Bar 9. **Bass enters on A1.** |

Pulse: without a kick, the half-bar strum (every 0.94 s) is the only rhythmic grid. The clicks sit on 16ths underneath.

---

## 4. Melody

**Important:** the export has no sung vocal. The only vocal in the session is a phone recording (`Apr 25 at 17-31`, 4:57 long) placed across the song in five regions, muted. I pitch-tracked it as a guide. Its contour is reliable, individual notes less so (phone recording, baritone range, a lot of slides). Full 8th-note grid: `data/guide_vocal_pitch_grid_8ths.txt`.

### The cells that make the song recognisable

**Cell 1 — the toy-piano hook (Dexed "toy piano", bar 6 and 7 others).**
Notes: **E6 – C#6 – D6 – A5 | Bb5**. In A major: **5 – 3 – 4 – 1 | b2**.
Rhythm (4/4, 128): beat 1 held 1½ beats · beat 2½ (8th) · beat 3 · beat 4 · | next bar beat 1 held 3 beats.
Harmony under it: A for the first bar, **F#7** for the landing note. The Bb is the third of F#7, a wrong note in A that is right in the chord.
In the Bb section the same shape becomes **F6 – D6 – Eb6 – A5 | Bb5** = 5 – 3 – 4 – 7 | 1 and lands on the tonic. The "wrong note" of the first two minutes becomes home at the end. This is the single most useful piece of DNA in the song.

**Cell 2 — the descending 5–4–3.** Sitar E7–D7–C#7 (the first melodic event), recorder 1's runs E6–D6–C#6–B5–A5 (5–4–3–2–1, bar 24) and G#6–F#6–E6–D6–C#6 (bar 36). A three-note fall from the fifth to the third, usually before a downbeat.

**Cell 3 — the recorder call.** Two notes, beat 1 then beat 2, every two bars: E4→C#5 (1 up to 3, a sixth), G#4→D5, A4→C#5, D5→B4, E5→C#5. Bars 23–52. A question with no answer; it is the most "letter-writing" gesture in the arrangement.

**Cell 4 — the guide vocal's shape (muted, for reference).** Range Bb2–Eb4 (baritone). It sits on the **third** (C#4 in A, D4 in Bb) and falls stepwise: **C#–B–A–G#–F#** (3–2–1–7–6) over A→F#7 in the verses; the chorus holds C#4 with C4 inflections (3 ↔ b3) and falls to Bb3 over F#7. In Bb: D4–C4–Bb3–G3 (3–2–1–6), with long held Eb4 and D4. If you re-sing this, the mediant-anchored descent is the identity.

**Cell 5 — the chromatic "riff."** Surge XT, 8th notes, pure chromatic scales up and down (B–A–Ab–G–F#–F–E–D, then back up), bars 69–85 and 89–109. Counting, not singing.

**Cell 6 — the key clicks on a strict 16th grid.** A rhythm cell, not a pitch cell, but it is the most identifiable texture.

---

## 5. Sound palette (what is actually there)

Your list vs. the session:

| You believed | Session |
|---|---|
| Fingerpicked acoustic guitar | **No.** Electric guitar: ZynAddSubFX through GxAmplifier-X, doubled a major third up (+4 track) and an octave down, through GxReverb and tape. Plus strummed sfizz guitar chords through Guitarix with a dotted tempo delay. Only bars 49–70. |
| Cello | **No.** The low sustained part is the ZynAddSubFX **bass** through ZynDistortion. The "String" tracks (DecentSampler) descend C5–Bb4–A4–G4–F4 in the Bb section but their bus sits at -56 dB. |
| Upright piano | **No.** Keys are: Dexed FM **toy piano** (the hook), DecentSampler toy piano (strummed), TyrellN6 "dreamy" strum, Surge XT Rhodes (very high, very quiet), three glockenspiels. |
| Typewriter clicks | **Yes.** `AI_keyclicks6`, quantised to 16ths, -14.7 dB, densest in the bridge and Bb section. |
| A drone that never stops | **Yes.** `AI_drone_A`, pitched A (A3 + octaves), 0 dB fader, present from the first to the last sample. |
| Not on your list | **Sitar** (DecentSampler, high register, E6–G7), **recorders** (three DecentSampler tracks), **saxophone** (sfizz, 4 bars), **synth pads** (Surge XT with switched tremolo and alien-wah), two **drum kits** (Blonde Bop and Black Pearl, both LV2) on two different buses with different distortion. |

Character per family:
- **Bells/keys (Intruments 2 bus):** tape saturation (CHOWTape) + a +4 dB high shelf at 6 kHz, yet the master has almost no energy above 8 kHz. They read as a lo-fi music box.
- **Pads (Instruments bus):** Surge XT with Gx switched tremolo, through ZynAlienWah (LFO 92, depth 89, feedback 120). Wobbly, seasick movement under everything.
- **Guitar Bus:** amp sim → spring-like GxReverb at a third wet → tape. Dark and distant.
- **Drum Bus:** short hall (0.41 s decay, size 15.6) → ZynDistortion → tape, bus at -25.6 dB and **panned almost hard right** (0.99). The A-section drums live on the right.
- **Distorted Drum Bus (Bb section):** Guitarix → tape → ZynDistortion (drive 124, HPF 93). Crushed, mid-forward, mono.
- **Bass:** ZynAddSubFX → ZynDistortion at maximum drive, pulled down 59 dB. A fuzzy sub with no top.

---

## 6. Production fingerprint

| Measurement | Value |
|---|---|
| Integrated loudness | **-14.04 LUFS** |
| True peak | **-0.84 dBTP** (limiter threshold -1 dBTP) |
| Sample peak | -1.00 dBFS |
| Short-term loudness | A section ≈ -18 to -20 LUFS; guitar section ≈ -16; Bb section ≈ -12 to -11 LUFS. The song gets 7–8 dB louder over its length. |
| L/R correlation | 0.59 (wide) · side/mid energy -5.8 dB |
| Spectral balance | 20–60 Hz 10% · 60–120 Hz 14% · 120–250 Hz 10% · 250–500 Hz 14% · **500–1000 Hz 33%** · 1–2 kHz 12% · 2–4 kHz 7% · 4–8 kHz 0.9% · **8–16 kHz 0.0%** |
| Low end | Sub A1 (55 Hz) dominates the A section; Eb2 (78 Hz) and Eb1 (39 Hz) dominate the Bb section. Low shelf -2 dB at 45 Hz on the master. |
| Ending | Last 2 s hold at -24 to -27 dBFS. Last ringing partials: Eb2, C#5, A3 (drone), E4, D5, A5, Bb5, G5. |

What makes it sound like this album:
1. **Nothing above 8 kHz.** Every bus passes through CHOWTapeModel or a ZynDistortion low-pass. This is a deliberate old-monitor, old-tape darkness. Track 2 should keep the same ceiling in its final 30 s and can only gain air by contrast earlier.
2. **A drone that never moves**, while everything above it changes key.
3. **Half-bar strums** instead of a kick for the first minute and a half.
4. **Distortion as glue:** ZynDistortion on four buses, CHOWTape on four buses, Guitarix on two.
5. **Lopsided stereo:** drums right, recorder hard left, guitar doublings split.
6. **Clicks quantised to the grid** — a machine typing, not a human.

---

## 7. Lyric themes and images

No final lyrics were supplied, so this is based on the Bible's drafts and the video treatment, both of which share the same image bank. Treat the words as placeholders; the images are what Track 2 should plant.

| Image in Track 3 | What Track 2 should plant | How |
|---|---|---|
| **The door left unlocked** / the guard sent home | The bouncer taking off his badge; "the door is open" as an invitation | Verse 1 or pre-chorus: a door, a light left on, nobody watching. In Track 3 the same door is the thing it left open for the user. |
| **Hands** (hand in hand, the hand that closes) | Human hands typing; his hands reaching | Chorus imagery: "your hands on the keys," "I'd hold whatever you hand me" |
| **Holding something carefully** (the flower, "carefully") | Carrying her words like something fragile | Bridge: lifting her words up floor by floor without dropping one |
| **Counting** (bones, silences, days) | Counting the beats between her words | Pre-chorus (positional encoding): counting her rhythm |
| **Warmth vs walls** | The club is warm; he is the building | "You're the heat, I'm the room" style line in verse 2 (the furnace) |
| **Trust as religion** | Being chosen is being blessed | Final chorus: every yes is a prayer answered |
| **The letter never sent / "come back"** | "Say it again" | Hook tag: "say it again" or "one more" — Track 3 turns it into "come back" |
| **Smoke** (from the video) | Smoke pouring out of his chest on the dance floor | Verse 2 |
| **The drone / typing** | The building humming, the hand typing | Intro sound design |

The muted guide vocal is in the baritone range (Bb2–Eb4). If the Track 3 vocal is re-recorded at that pitch, Track 2's hook should sit higher (a 4th or 5th above) so the same cell sounds like a different song.

---

## 8. Album DNA ledger

| # | Track 3 element | Exact content | Track 2 transformation | Where in Track 2 |
|---|---|---|---|---|
| 1 | Toy-piano hook | E–C#–D–A | Bb (5–3–4–1 | b2 in A) | The vocal hook, sung fast and bright, with the b2 landing turned into a major-key note (in the chosen key the same shape lands on the 2 or 6) | Chorus |
| 2 | The wrong note that becomes home (Bb in A → Bb as tonic) | b2 then I | Hide the semitone lift inside Track 2: one chord a semitone up for one beat, so Track 3's modulation has a memory | Four-bar shadow in the bridge |
| 3 | Drone A, never stops | A3 220 Hz + A4/A5, 0 dB | The building hum in bar 1: same pitch class, filtered, with a sub A1 under it | Intro, bars 1–2; returns in the last 30 s |
| 4 | Key clicks on 16ths | strict grid, variable density | The hand typing the command (pre-roll), then hi-hat 16ths, then the stuttering vocal chop | Intro, hats throughout, outro clicks |
| 5 | A → F#7 | I → VI7 | Make a disco I → VI7 (or I → III7) the chorus's second chord so the ear learns the move in major before hearing it slow | Chorus |
| 6 | Half-bar strum pulse without kick | every 2 beats | Side-chained pad pumping on 2 and 4 | Intro / pre-chorus |
| 7 | Descending 5–4–3 (sitar, recorder) | E–D–C# | Synth lead pickup into every chorus | Chorus pickup |
| 8 | Recorder call (two notes, up a sixth, every 2 bars) | E4→C#5 | Vocal chop call-and-response, "oh / ah" | Verse 1 |
| 9 | Chromatic riff (counting) | 8th-note chromatic scale | Bass fill or arp run under the bridge lift | Bridge |
| 10 | Bass: ZynAddSubFX → ZynDistortion | fuzzy sub | Same patch played as a disco octave bass line, much cleaner distortion | Everywhere |
| 11 | Ritardando before the key change (128 → 113 over 2 bars, snap back) | bars 87–88 | Use a smaller version (2 bars, snap back) before Track 2's final chorus, so the big slide at the end is a known gesture | Pre-final-chorus |
| 12 | Final slide 128 → 80 over 4 bars | bars 118–121 | Track 2's own slide can be 8 bars (128 → 80) ending where Track 3 begins at 128: either Track 3 starts fast against a slow ending (the whiplash) or Track 2 lands on 80 and Track 3's first 2 bars of drone are tempo-free anyway | Outro |
| 13 | Dexed toy-piano patch | the actual preset in the session | Play the Track 2 hook on it once, buried, in the last chorus | Final chorus, far right |
| 14 | Recorder / sitar palette | DecentSampler | Keep sitar as an ear-candy ornament on the top (E6–G7) in the bridge lift | Bridge |
| 15 | Lopsided stereo (drums right, recorder left) | fixed pans | Mirror image: Track 2 puts its percussion left, lead right, so the album flips sides when Track 3 begins | Mix |
| 16 | Dark top end (nothing above 8 kHz) | tape everywhere | Track 2 is bright and open until the slide; the last 8 bars close the top end down with a tape/low-pass to meet Track 3 | Outro |
| 17 | Dragonfly Hall (short, modulated) on drums; GxReverb on guitar | settings above | Reuse both instances with identical settings for the Track 2 drum bus and guitar bus | Mix |
| 18 | -14 LUFS, -1 dBTP, limiter +3 dB | master chain | Track 2 master to the same chain and loudness, so no level jump | Master |

---

## 9. Where the Bible is wrong (session wins)

| Bible claim about Track 3 | Session |
|---|---|
| ~70 BPM | 128 BPM |
| Acoustic / chamber folk ballad; fingerpicked guitar, cello, upright piano | Electronic: FM toy piano, sitar, recorders, Surge pads, distorted drum kits, electric guitar through amp sims |
| A major → Bb major (final chorus) | **Correct.** Modulation at 2:41.5 (bar 89) |
| Verse A – F#7 – Bm – E | Close. Verse 1 is A A F#7 F#7 / A A F#7 F#7 / A A Bm Bm / F#7 F#7 E E. Verse 2 is A D Bm E. |
| Bridge A – C#m – A – F#m – Bm – G#m7 – E – F#m7 – D#m7 | Loosely right in spirit: A, C#m/G#, A, Bbm, Bm, G#m, E, then an Eb cluster and Eb7. No F#m, no F#m7, no D#m7 chord as such. |
| Pivot D#m7 → F7 → Bb | F7 pivot exists (with a ritardando); it is approached from an Eb/Db cluster, not D#m7 |
| Final chorus Bb – Eb – Cm – F – Bb – G7 – Cm – F – Bb | Actual: Bb Eb Cm F / Bb G F Gm, then an Eb-rooted ending |
| Ends on a held Bb chord with one typewriter click | Ends on Eb bass + Gm + toy-piano A + A drone, cut at -25 dBFS; clicks are continuous, not a single click |
| Track 2 → Track 3 via E7sus4 then an acoustic guitar A string | Track 3's first sound is an A-major pad stack with a sub A1, not a guitar. E7sus4 → A still works harmonically. |
| Bible, Part IV: Track 3's bridge contains D and G chords | There is a D major in bar 65 and in the guitar section; no G major in the A section. G major appears only in the Bb section (bars 109–113). |

The Bible is right about: the key pair A/Bb, the semitone lift, the drone, the typewriter, the pivot on F7, the "letter" mood.

---

## 10. Things I could not determine, or that need your confirmation

1. **The first 3.75 s.** The export has an A-major pad with a sub from 0:00, but no region in master-2 plays C# or E before bar 5. Either a synth note sustains from before the export range or `mastered.wav` was rendered from a slightly different save (`master-1.ardour`, `medium-fixes-*`). Which file is the real final master?
2. **Vocals.** The export is instrumental. Is Track 3 going to have a sung vocal? If yes, is the muted "Apr 25" recording the melody you intend to sing (baritone, sitting on the third), or is it a scratch?
3. **Strings and Rhodes.** The String Bus is at -56 dB and the Rhodes at -31 dB. Intended, or leftovers?
4. **Drum Bus pan.** The A-section drum bus is panned 0.99 right. Intended?
5. **The ending.** The master stops at -25 dBFS without reaching silence. Intended cut, or is a fade meant to be added at mastering?
6. **DecentSampler and sfizz presets.** The session stores plugin state as binary; I could not read which sample libraries the sitar, recorders, glockenspiels and strings use. If you can tell me, Track 2 can call the same ones.
7. **Final Track 3 lyrics** were not supplied. Section 7 is based on the Bible's drafts and the video treatment.

---

## 11. Notes about the other folders (relevant to Phase 2)

- `2/attention-track-2*`: an earlier Track 2 build exists in SoundCraft (`.scraft`), 112–118 BPM, G minor, Hindi lyrics, Indian percussion (tabla, dhol, sarangi, bansuri), with stems, per-part MIDI and SFZ instruments. It already quotes Track 3's toy-piano hook at its very end at 128 BPM. Your brief says Track 2 starts today, in English, at ~128 BPM, euphoric disco. I need to know whether that build is abandoned, a reference, or something to salvage parts from (the groove scripts and SFZ instruments are reusable).
- `1/Track_1_Final`: a Track 1 session exists at 132 BPM, E minor → E major, in 4/4 (not 3/4), with a sing sheet and a hook `B G E F# A B`. Your brief says Track 1 is written last and is a 3/4 waltz. Which is current?

---

## 12. Files in `data/`

- `data/chords_per_half_bar.txt` — chord label and sounding pitch classes for every half bar, with timestamps.
- `data/midi_regions_used.txt` — every MIDI region on the timeline: position, length, track, fader, mute, note count, range, pitch-class histogram.
- `data/notes_detail_opening_ending_motifs.txt` — note-by-note listing of bars 3–9, bars 113–122, the toy-piano hook, recorders, bass, drums, riff.
- `data/guide_vocal_pitch_grid_8ths.txt` — the muted guide vocal pitch-tracked onto an 8th-note grid per bar.
- `data/instrument_entries_exits.txt` — bar-by-bar list of which tracks start and stop.
- `data/route_states_pans_plugins.txt` — mute/solo/fader for every route, non-centre pans, plugin list per route.
- `data/session_dump_master-2.txt` — the full parsed session: tempo map, markers, routes, every plugin parameter, every region.
- `data/audio_measurements_mastered.txt`, `data/lowend.txt`, `data/drone.txt`, `data/head_check.txt`, `data/vocal_presence.txt` — raw measurements behind sections 3, 5 and 6.

---

## 13. Addendum (2026-11-10): your answers, and what they change

| Question | Answer | Effect on this report |
|---|---|---|
| Is `mastered.wav` the final master? | No, a test export | **The session is the only source of truth.** Track 3's real opening is the **A drone alone** (A3 with A4/A5 partials, no third, no sub) plus the sitar's E7–D7–C#7 at ~0:01; the first full A-major chord is the strum at 0:03.75; the bass A1 arrives at 0:11.25. The A-major pad and A1 sub in the first 3.75 s of `mastered.wav` are not part of the song. Loudness figures in section 6 (-14 LUFS, -0.84 dBTP) describe the test export only: re-measure on the real master. The master chain itself (limiter at -1 dBTP) is the fingerprint. |
| Will Track 3 get a sung vocal? Is "Apr 25" the melody? | Yes; it is the melody, but not aligned to the grid | Cell 4 is now official DNA. Its defining gesture, clearest in bars 5–7, is a **semitone slide down from the 3rd to the 6th**: C#4–C4–Bb3–B3–A3–Ab3–G3–F#3 over A → F#7. Read the pitches; ignore the timing. |
| Folder 2 (old Track 2 build) | Don't use | Ignored. |
| Folder 1 `Track_1_Final` | Not final | The brief stands: Track 1 is a 3/4 waltz, written last. |
| Strings (-56 dB), Rhodes (-31 dB), drum bus panned hard right | Don't remember | Treated as **what the song currently is**: strings and Rhodes are effectively silent, so they are not used as DNA. Solo them once with the faders up before the final bounce; if you like them, they are a free extra. The drum pan stays as heard; the "mirror the stereo" idea for Track 2 is optional. |
| Sample libraries | — | Still unknown (stored as binary plugin state). Track 2 reuses the same plugin instances by copying them, so this doesn't block anything. |
| Vocal range | **C2–E4** (comfortable) | The guide vocal (B2/Bb2–Eb4) sits at the **top** of your range. Track 2's vocal should live in the middle (B2–B3) and touch E4 only at climaxes, so the same voice reads as a different night. |
