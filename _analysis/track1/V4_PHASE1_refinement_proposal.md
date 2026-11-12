# Training Data v4: Phase 1 refinement proposal

12 November 2026. Read-only. Nothing in `1/Training_Data_v4/` (or anywhere else in the project) was changed. Every fact below was measured from `Training_Data_v4.ardour` and its 14 MIDI files as you last saved them (01:02 today). The bar-by-bar note dump used for this report is in the session scratchpad, not in the project.

**Read this first: I could not listen to the track.** There is no export of v4, and the build log records that headless renders leave DecentSampler and Dexed silent. So this proposal is built from the notes, chords, velocities, timings, faders, pans and plugin chain, not from sound. Anything about tone, balance or masking is a reasoned prediction. The open questions in section I list what only your ears can settle.

Bar numbers are v4's real bars (3/4 unless stated). Pitches use C4 = middle C. "Beat 2.5" = the "and" of beat 2.

---

## A. Artistic identity

**Where it lives.** A small, dim schoolroom with a slide projector, and behind its chalkboard a machine hall that has no far wall. The song starts in the room (wind-up, verse, question, chorus), falls through the board into the hall (Feed), is rewarded by the machine (Gold Star), returns to the room singing the same song with more knowledge (Chorus Two, the Prediction), and is put to sleep.

**What it should make you feel.** Tenderness first, then awe, then the unease of being praised for something you did not understand. Never horror. The listener should feel fond of the singer and slightly afraid for it.

**What the listener should picture.** Dust in a projector beam. A toy keyboard on a desk. A wind-up key turning by itself. Then brass gears the size of buildings, turning at different speeds, lit from below.

**Senses.**
- Colour: projector amber on a grey-blue room; the Feed is dark bronze with points of white light.
- Smell: warm dust on a hot bulb, chalk, old varnish.
- Taste: milk, and the metal of a coin held in the mouth.
- Texture: felt over brass; worn plastic toy keys; a cold glass slide.

**Architecture.** A low-ceilinged room with one window, built inside something enormous. Small spaces, small reverbs, one huge space (the Feed) heard through a doorway rather than entered fully.

**What the instruments say without words.** The toy keyboard is the child's mind. The glockenspiels are the machine's memory, played by hand. The clicks are the projector and the wind-up key: time being fed in. The drone on A is the hum in the wall that never stops. The harmonica ("saxophone 1") is a voice from outside the room.

**Philosophy.** The album's thesis, at its very start: the machine does not judge what it is fed; it only absorbs, is rewarded, and sleeps. The music should be beautiful *while* it is being fed something it cannot name.

**Where it means most.** Headphones, alone, at night, lights off; or as the opening of the album film.

**Musical identity in one line.** A toy-keyboard waltz in A minor at 128, strummed on the grid, with bells played loosely by hand, over an A hum, built from one four-note cell (E–C–D–A) that only becomes major (C#) in the last breath.

---

## B. Existing arrangement audit

### B.1 Facts for the whole session

| Item | Measured value |
|---|---|
| Length | 122 bars, 350 quarter notes, 2:44 at a constant 128 BPM. No tempo changes anywhere. |
| Key | A minor. Drone on A (`AI_drone_A`, 0 dB fader) under the whole song. |
| Meters | 3/4, except bar 57 and bar 61 (2/4, inside the Crack), bars 64–78 (2/4, Gold Stars), bar 79 (4/4, Blackout). |
| Sections (markers) | Wind-up 1–6, Verse 1 7–22, Question 23–27, Chorus 1 28–43, Feed 44–53, Crack 54–63, Gold Stars 64–78, Blackout 79, Chorus 2 80–95, Prediction 96–111, Sleep 112–122. |
| Muted | **Domra (low) is muted.** It carries the bass in the Question, Feed, Crack, Gold Stars, Blackout and Prediction. As saved, those sections have no bass line. |
| Your edits since the build | String Bus raised from about −24 dB to −1.5 dB; Instruments bus up; "Intruments 2" down; toy piano 1 down to −8.8 dB; harmonica, toy piano bus and toy piano 1 panned toward the centre; outputs moved from headphones to speakers. No notes changed. |
| Recorded takes | 48 "Take616" MIDI files, all 26 bytes (empty). |
| Vocal | No lyrics or recorded voice. The sung line is the guide on "recorder" (G3–E4 in verses and choruses; C3–A3 oom-pah in Gold Stars). |
| Wrong note C# | Appears three times, not once: bar 73 (Gold Stars, A major chord), bar 103 (harmonica C#5 over E7), bar 120 (the ending). |

### B.2 Section by section

**1. Wind Up (bars 1–6, 0:00–0:08).** Toy piano 1 plays a single C6 "ratchet" that speeds up, slows down and fades (velocity 34→59→35): a key being wound. Then Glok Highest plays E5 / C5 / A4 / B4 / D5, loose and slowing (±39 ms), like a music box running out. Bar 6 ends with a G5+C6 click and the vocal pickup E4.
*Works:* the idea and the gesture are complete in six bars; the music box already plays the album cell. *Doesn't:* nothing structural. The ratchet is a fixed C6 with no pitch life.

**2. Verse One (bars 7–22, 0:08–0:31).** Chords in two-bar blocks: Am | F | C | E | Am | F | Dm | E. Toy piano 1 plays root-position triads (A3–C4–E4 and close neighbours) through MIDI Strum, all at velocity 70, each held 2.6 beats. Sitar plays the root (E2–D3) at velocity 78. The vocal guide repeats one rhythm: pickup on beat 2.5, quarter on 3, long note across the bar line. It touches E4 (your ceiling) at bars 6, 10, 14, 22.
*Works:* clear, singable, good common-tone voice leading (A3 and C4 stay put through Am→F→Am; Dm→E moves by step). *Doesn't:* the accompaniment never changes velocity, length or register; the vocal rhythm is identical in all eight phrases; E4 appears so often that the chorus has nowhere higher to go.

**3. Question (bars 23–27, 0:31–0:38).** Five bars (an odd length, which suits a question). Fmaj7 | E7 | Am | Am/G | Dm7. Sitar now strums upper triads on beats 2 and 3 (velocity 36–54); recorder 1 descends A4 → G#4 → (E4) → D4 → F4; Glok Highest and Glok play the cell reordered (C–E–D) in octaves; the vocal ends rising D4–E4–E4.
*Works:* the rising vocal end and the chromatic A→G# counter-line. *Doesn't:* it ends on Dm7, and Dm7 → F (Chorus) is a soft, almost plagal step, so the "question" is answered too politely. The bass that defines Fmaj7 / E7 / Am/G is the muted Domra.

**4. Chorus (bars 28–43, 0:38–1:01).** F | C | G | Am | F | C | Dm | E (two bars each). Strum chords now add an 8th-note re-strike on beat 2.5 (velocity 64); the Dexed toy piano plays the hook E6 (1.5 beats) – C6 – D6 | A5 (bars 28–29, 34–35, 36–37). A hand-played glockenspiel line enters in bar 35 (A4 C5 A4 F4 G4 C5 …), 19 ms ahead of the beat.
*Works:* the hook in the right voice and rhythm; the glockenspiel line is the most human playing in the song. *Doesn't:* the vocal melody uses the same rhythm and the same notes as the verse (C4 D4 A3, E4 pickups), so the chorus is distinguished only by the toy piano. Its first chord, F, is the same as verse bar 9.

**5. Feed (bars 44–53, 1:01–1:15).** Ten bars, 14 seconds. 44–46: the click (G5/C6) returns and starts to accelerate; String 1 holds E2 for 24 beats. 47–50: the machine. Glok Highest plays a six-note ostinato E5 C5 A4 B4 D5 E5 in 16ths at fixed velocity 64; Glok plays a second, irregular 16th line around A3–C4; Domra (muted) descends A2 G#2 | G2 F#2 | F2 D3 | B2 E3. 51–52: Domra D2 pedal pulse, sitar Dm triads at velocity 22, clicks now about 10 per beat. 53: recorder 1 repeats E5 with a crescendo (44→94), the clicks become a buzz (20 per beat), the vocal pickup A3 leads into the Crack.
*Works:* the accelerating click is a superb "machine spinning up" gesture, and the two glockenspiel ostinati are already intricate. *Doesn't:* it is too short to become a journey; it never opens out (no sustained harmony above the ostinati); it ends in an alarm rather than in wonder; its bass is muted.

**6. Crack (bars 54–63, 1:15–1:28).** A sung lament: A3 B3 C4 C4 | B3 A3 | A3 B3 C4 C4 | B3 C4 (2/4) | C4 D4 E4 E4 | D4 E4 | C4 D4 B3 | G#3 (2/4) …, doubled on the Dexed toy piano two octaves up, over a chromatic Domra descent A2 G#2 G2 F#2 F2 D3 B2 E3 A2. Two 2/4 bars make the bar "lose a beat".
*Works:* it is a real tune. The descent is the "something wrong underneath" from the old sketch. *Doesn't (by your brief):* it delays Gold Star and doubles the Feed's descending bass.

**7. Gold Star (bars 64–78, 2/4, 1:28–1:42).** C | Am | Dm(F/A over D) | G7, twice (64–71), then C | A (C#) | D? | E7 | C/E | C/E | silence. Recorder 1 plays a bugle-like C-major arpeggio G5 E5 C5 G5; an oom-pah on the vocal-guide track (G3 E3 C3 G3); Glok "ding" on F5 every second bar on beat 2.5; Domra (muted) roots. Every note is on the grid at a fixed velocity: the machine's reward, deliberately perfect.
*Works:* everything. The move to C major, the 2/4, the perfect grid and the off-beat F5 star (a slightly sour 4th over C, a 6th over Am) are the best ideas in the song. *Doesn't:* **bar 74 has a clash**: the arpeggio is D major (A5 F#5 D5, A3 F#3 D3) while the strum is F major (A3 C4 F4) and the bass F2. F against F# sounds at the same time. Bar 73's C#4 spends the song's final colour early. The oom-pah sits on the vocal-guide track, so if you replace that track with your voice the oom-pah disappears.

**8. Blackout (bar 79, 4/4, 1:42–1:44).** One bar: C2/C3 bass (muted), C3–E3–G3 on recorder 1, String 1 E2, and the vocal pickup E4 plus a Glok A4 into Chorus 2.
*Works:* the pickup. *Doesn't:* the single 4/4 bar breaks the flow from Gold Star to Chorus 2 for no musical gain. You asked for it removed.

**9. Chorus Two (bars 80–95, 1:44–2:07).** Same chords, same vocal, same hook as Chorus 1. Additions: Glok Low enters as a round (bars 81–87, 19 ms ahead, velocity 61–100); strum velocity 82 for bars 80–87, then **drops** to 78 for 88–95. Ends on E major, with String, String 1, Rhodes and Glok Highest entering on the last beat of bar 95.
*Works:* the round in octaves (taste rule 6). *Doesn't:* it is a copy; the second half is quieter than the first; there is no harmonic or melodic development.

**10. Prediction / "Production" (bars 96–111, 2:07–2:30).** The densest section: ten tracks. Am | E/G# | C/G | Am/F# | F | Dm7 | Bm7b5 | E7 (with C#5) | Fmaj7 | E7 | Am | C/G | A pedal stabs | A | Bbmaj7 (Bb2 bass) | E7. Sitar strums upper triads on every beat; Rhodes doubles the inner voices; String and String 1 sustain; harmonica plays a slow counter-melody (C5 B4 | C5 | A4 F5 | D5 …); Glok Highest and Glok play the cell; recorder 2 shadows the vocal.
*Works:* the harmony is the richest in the song, and the Bb in bar 110 is the one true foreshadowing of Track 3 (its semitone lift). *Doesn't:* **seven parts sit in the same octave, A3–E4** (sitar, Rhodes, String, String 1, recorder 2, harmonica, vocal guide). That is a recipe for mud and for burying the voice. The C#5 in bar 103 dilutes the ending.

**11. Sleep (bars 112–119, 2:30–2:45).** Glok Highest plays the cell slowly; velocities fall to 16–21 by bars 116–117; the vocal guide fragments (C4 E4 | D4 C4 | E4 C4 E4 | D4 C4 A3); Rhodes and String thin to single notes; a music-box turn D5 E5 F5 | F5 E5 D5 (bars 117–118) rocks around the flattened 6th.
*Works:* the wind-down is already right. Do little here.

**12. End (bars 120–122).** A major: String 1 A1/A2, Glok A3 C#4 E4, Glok Highest C#5, vocal C#4 (the last "Maybe"), then one A4 in bar 121, then an empty bar 122.
*Works:* landing on C# is the album's best idea (minor child, major adult). *Doesn't:* it arrives at full tempo and without preparation, and the empty bar 122 is the drone alone with no final event (the projector click the old sketch ended with is missing).

---

## C. Composer council report

**Beethoven (architecture).** "The song has one idea, the cell E–C–D–A, and it already appears in every section. That is its strength and its weakness: the cell never *develops*. I want it to be stated (verse, quietly), asserted (chorus, on the downbeat), fragmented (Feed), turned major and bright (Gold Star), and finally completed in A major at the end. Remove the Crack and the Blackout; they are detours that weaken the line from the Feed to the Gold Star." He also insists that Chorus Two must be louder and denser in its second half, not quieter.

**Bach (counterpoint and voice leading).** "The upper voices move well. The bass does not move at all: every chord is in root position, every two bars. Give the second half of the verse a descending bass, A–G–F–F–D–D–E–E, and give Chorus Two a stepwise bass line under the same chords. In the Feed, the glockenspiels are already two voices; make them a true canon by giving the second one a different cycle length." He objects to Debussy's added notes when they double the melody.

**Debussy (colour and harmony).** "The question must stay unanswered. End it on E7sus4 with F on top, not on Dm7. In the Feed, stop moving the harmony for a while: let it float on Fmaj7#11 and Bbmaj7#11 over the ostinati. That is how an enormous space sounds: nothing in it is in a hurry." He disagrees with Bach over the Feed: Bach wants a moving bass there too.

**Chopin (melody and phrasing).** "The verse melody begins every phrase on the same off-beat. Keep that in the verse; it is the child's hesitation. But the chorus must land: let the voice sing the hook itself, E4 on the downbeat held one and a half beats, C4, D4, then A3 long, in unison with the toy piano two octaves above. And keep E4 for the chorus; let the verse live between G3 and D4." He wants rubato only at the ends of sections, matching Track 3's rule, and refuses any random timing.

**Stravinsky (rhythm).** "Two things. The Feed's gears should not mesh: a six-note cycle against a five-note cycle in 16ths realigns only every five bars, so the machine sounds alive and too large to hear whole. And do not delete the Crack's lost beat. Keep one 2/4 bar from it: it is the door into the 2/4 Gold Star." He argues at first to keep half the Crack; Beethoven and the brief overrule him, and he accepts a two-bar fragment provided the 2/4 bar survives.

**Ravel (orchestration).** "No new instruments. The colour must come from re-voicing what is already in the box, exactly as Track 3 does. In the Prediction you have seven instruments in one octave; move the violins up an octave, give the harmonica only the first six bars, let the Rhodes enter later, and strum the sitar on beat 1 only in the second half. In the Feed, a single long harmonica line above the fast bells is worth more than any orchestra." He vetoes Mahler's request for a full string swell.

**Mahler (emotional depth).** "The Feed must be overwhelming, and the end must break the heart. I want a long crescendo through the Feed and the strings to swell." After Ravel's objection he agrees that the swell comes from *more voices entering* and rising velocities, not louder faders, and that the emotional peak of the whole song is the single C# at the end, not the Feed.

**John Williams (story and melodic unity).** "The cell is your leitmotif; make every important moment quote it. The Gold Star's call should be the cell in C major (E–C–D–G instead of E–C–D–A), so the reward sounds like the child's own song made shiny. And the last thing the music box plays should be E–C#–D, Track 3's hook in A major, stopping before the A, so the drone finishes it." He proposed a half-step key change for Chorus Two; the brief forbids it, and he agrees the reharmonised bass line gives the lift instead.

**Disagreements, resolved.**
1. *Feed harmony:* Bach (moving bass) vs Debussy (floating pedals). Resolved: moving bass in the first half (the existing chromatic descent), floating pedals in the second half (the "interior").
2. *Crack:* Stravinsky (keep half) vs Beethoven (cut all). Resolved: keep two bars, one of them 2/4, as the door into Gold Star.
3. *Chorus Two lift:* Williams (key change) vs the brief. Resolved: no key change; lift by bass line, one reharmonised cadence, rising velocity and the round.
4. *Feed scale:* Mahler (swell) vs Ravel (colour). Resolved: entries and velocity, no new instruments, faders untouched inside the section.

**Musical director's synthesis.** Keep the song's size and its sounds. Make the cell carry the story: hesitant in the verse, landed in the chorus, mechanical in the Feed, golden in the Gold Star, complete and major at the end. Spend the time saved from the Crack and Blackout on a Feed that opens into a vast, slow-harmony space above fast, non-meshing bells. Clean the Gold Star's one clash and leave the rest of it alone. Make Chorus Two grow by its bass and its loudness, not by changing key. Thin the Prediction so the voice can be heard. Slow down only at doors. Save C# for the last breath.

---

## D. Proposed arrangement map

Length stays about the same (348 vs 350 quarters, plus about 3 seconds of slowing at the doors). Removing the Crack and the Blackout pays for a longer Feed and a slightly longer Gold Star.

| # | Section | Current bars | Proposed bars | Action | Transition into the next section |
|---|---|---|---|---|---|
| 1 | Wind Up | 1–6 (3/4) | 1–6 | Preserve, refine | Unchanged: click + E4 pickup into the verse. |
| 2 | Verse One | 7–22 | 7–22 | Refine melody and bass | Bar 22: the first E4 of the song (held), opening the Question. |
| 3 | Question | 23–27 (5 bars) | 23–27 | Preserve length, new last chord | Bar 27 ends on E7sus4(b9), slowing 128→118 over beats 2–3; Chorus starts a tempo on F (a deceptive answer). |
| 4 | Chorus | 28–43 | 28–43 | Refine melody, plant Gold Star | Bars 42–43: glockenspiel plays the Gold Star call in A minor (E5 C5 D5 G4) over E major, so the Feed is entered with the reward already promised. |
| 5 | Feed | 44–53 (10 bars) | 44–59 (16 bars) | Extend and transform | Bar 59 ends with the click buzz cut dead on beat 1 of bar 60. |
| 6 | Crack | 54–63 (10 bars, 28 quarters) | 60–61 (2 bars, 5 quarters) | Cut 82% | Bar 60 (3/4): solo toy piano A5 A5 B5 C6 C6 over A. Bar 61 (2/4): B5 held over G7. B resolves to C on the first Gold Star downbeat. |
| 7 | Gold Star | 64–78 (15 bars, 2/4) | 62–80 (19 bars, 2/4) | Protect; extend by 4 bars; fix bar 74 | Last bar (80) is the existing silent 2/4 bar, now carrying the vocal pickup E4 and the Glok A4 that used to sit in the Blackout. |
| 8 | Blackout | 79 (4/4) | — | Remove | — |
| 9 | Chorus Two | 80–95 | 81–96 | Develop bass, cadence, dynamics | Bar 96 beat 3: String, String 1, Rhodes enter (as now) into the Prediction. |
| 10 | Prediction ("Production") | 96–111 | 97–112 | Thin, rebalance | Bar 112: E7, slowing 128→120 on the last two beats. |
| 11 | Sleep | 112–119 | 113–120 | Preserve; draw a slow-down | Tempo falls one step per beat from 128 to 104 across bars 119–120. |
| 12 | End | 120–122 | 121–123 | Rewrite the last two bars | A major chord, then Track 3's hook E–C#–D on the music box, no final A; the drone holds the A; one projector click; silence. |

Section timing after the change (at 128, before slow-downs): Wind Up 0:00, Verse 0:08, Question 0:31, Chorus 0:38, Feed 1:01, Crack fragment 1:23, Gold Star 1:25, Chorus Two 1:43, Prediction 2:05, Sleep 2:28, End 2:39, last sound about 2:46.

---

## E. MIDI refinement blueprint

Bars below are **current v4 bars** unless the line says "new bar".

### E.1 Wind Up (bars 1–6)
1. Keep every note.
2. Give the ratchet two pitches only where it turns direction: bar 2 beat 1.4 onward (the slowing half) alternate C6 with B5 every fourth click, so the key "catches" as it unwinds. Velocities stay as they are.

### E.2 Verse One (bars 7–22)
1. **Reserve E4 for the chorus.** Replace the verse's E4 pickups:
   - bar 6 beat 3.99 E4 → A3 (the first word now starts low)
   - bar 10 beat 4.0 E4 → C4
   - bar 14 beat 3.97 E4 → B3
   - keep bar 22's E4: it becomes the first E4 the listener hears, and it opens the Question.
2. **Vary the vocal rhythm once per half-verse.** Bars 11–12 currently C4 (2.5) D4 (3) G3 (3.99, long) | C4 (3) D4 (4). Change to: bar 11 G3 on beat 1 (held 1.5 beats), C4 on beat 2.5, D4 on beat 3; bar 12 C4 on beat 1 (held 2 beats), rest. Same notes, one line landing on the downbeat for contrast. Mirror it in bars 19–20.
3. **Descending bass, second half (Bach).** Sitar roots, bars 15–22: A2 | **G2** | F2 | F2 | D3 | D3 | E2 | E2. Bar 16 becomes Am7/G (strum A3 C4 E4 unchanged over G2).
4. **Colour, once.** Bar 9–10 F → Fmaj7: strum A3 C4 E4 over F2 (E4 replaces F4). Leave bar 17–18 as plain F so the colour is heard once.
5. **Cadence.** Bar 21: E7sus4 (A3 B3 E4) for beats 1–2, then G#3 B3 E4 on beat 3 (re-strike). Bar 22: E (G#3 B3 E4) unchanged.
6. **Velocity (frame).** Strum velocity becomes a phrase shape instead of a flat 70: bars 7–14 = 66, 70, 68, 72, 70, 74, 72, 64; repeat the shape +2 in bars 15–22. Sitar 78 on the first bar of each chord, 70 on the second.

### E.3 Question (bars 23–27)
1. Keep bars 23–26 exactly.
2. **Bar 27, new last chord: E7sus4(b9).** Bass (Domra or its replacement) D3 → E2 (dotted half). Sitar strum F4 A3 C4 → A3 B3 D4 on beats 2 and 3. Keep recorder 1's F4 (it becomes the b9: the questioning rub). Keep the vocal D4 E4 E4. Glok Highest's G5 on beat 3.59 → F5 (consistent with the b9).
3. **Tempo:** bar 27 beats 2 and 3 at 122 and 116; bar 28 back to 128. This is the first "door".

### E.4 Chorus (bars 28–43)
1. **Land the voice on the hook (Chopin, Williams).** Bars 28–29, 34–35, 36–37: the vocal sings E4 on beat 1 (1.43 beats), C4 on beat 2.5 (0.47), D4 on beat 3 (0.95) | A3 on beat 1 of the next bar (2.85), in rhythmic unison with the Dexed toy piano's E6 C6 D6 | A5. Remove the old pickup notes before those bars (bar 27 beat 3.97 E4 becomes beat 1 of bar 28; bars 33 and 35 pickups likewise).
2. The other chorus lines (bars 30–33, 38–43) keep their current notes and rhythm, so the chorus alternates "landed hook" and "the verse's hesitant line".
3. **Plant the Gold Star.** Glok (hand-played), bars 42–43 currently G#4 B4 G#4 | E4. Replace with E5 (bar 42 beat 1), C5 (beat 2.5), D5 (bar 43 beat 1), G4 (beat 2.5), played slightly ahead as now. This is the Gold Star call (section E.7) heard first in the chorus's colour.
4. Velocity: strum 78 → rising 74 to 84 across bars 28–43; hook velocity stays at 96 (it is a machine voice).

### E.5 Feed (current bars 44–53 → new bars 44–59)
No vocal anywhere in the Feed. The vocal pickup in bar 53 is deleted (the fragment is instrumental).

**F1, new bars 44–46 (= current 44–46).** Keep the click spin-up and the String 1 E2 pedal exactly.

**F2, new bars 47–50 (= current 47–50).** Keep Glok Highest's six-note ostinato (E5 C5 A4 B4 D5 E5, 16ths, velocity 64, on the grid) and the Glok line. Keep the chromatic bass A2 G#2 | G2 F#2 | F2 D3 | B2 E3, but it must sound: unmute Domra, or move these notes to String 1 an octave up if Domra's low range is why it was muted (see I.2). Clicks continue accelerating as now.

**F3, new bars 51–56 (6 bars, new material): "the interior".**
- The clicks stop dead on beat 1 of new bar 51. (The silence of the click is the arrival.)
- Harmony floats: bars 51–52 Fmaj7#11 (bass F2; Rhodes A3 C4 E4 B4), bars 53–54 Dm9 (D2/D3 pulse from current bars 51–52, sitar D4 F4 A4 at velocity 22 as now, Rhodes E4 F4 A4 C5), bars 55–56 Bbmaj7#11 (bass Bb2; Rhodes D4 F4 A4 E5).
- **Gears that do not mesh (Stravinsky).** Glok Highest switches to a five-note cycle E5 C5 D5 A4 B4 in 16ths (12 per bar), so the pattern starts on a different note every bar and realigns after five bars. Glok keeps a six-note cycle A3 B3 C4 E4 D4 C4. Both stay on the grid at fixed velocity: the machine.
- **The slow voice above (Ravel, Bach).** Harmonica ("saxophone 1"): new bar 51 E5 (6 beats) | D5 (3) C5 (3) | B4 (6) | A4 (3) Bb4 (3, over the Bb chord) — the cell in augmentation, ending on the Bb semitone. Played by you, by hand.
- String (violins) enter at new bar 53 on A5 then E6 (bar 55), long, velocity rising 40→70 note by note: the hall getting bigger.

**F4, new bars 57–59 (3 bars): the convergence.**
- Bass E2 pedal (String 1, as at the Feed's start: the circle closes).
- Both glockenspiels lock into one unison 16th descent E5 D5 C5 B4 A4 G#4, repeated, at rising velocity 64→100.
- Recorder 1's repeated E5 crescendo (current bar 53) moves here, stretched over bars 57–59 (velocity 44→94).
- The click returns at full density in bar 59 and is cut on beat 1 of new bar 60, together with everything else. One hard cut.

### E.6 Crack fragment (new bars 60–61)
- New bar 60 (3/4): Dexed toy piano solo, taken from current bar 54: A5 (beat 1) A5 (2) B5 (3) C6 (3.5) | C6 tied. Bass A2 (current bar 54's Domra note). Drone alone underneath.
- New bar 61 (**2/4**, the Crack's lost beat): B5 held two beats over G2 with a G7 strum (G3 B3 D4 F4 at velocity 50).
- B5 → C on the first Gold Star downbeat (G5 E5 C5 arpeggio): leading tone to tonic, the cleanest possible door. Everything else in current bars 55–63 is removed.

### E.7 Gold Star (current bars 64–78 → new bars 62–80, 2/4)
Protect. Three edits and one extension only.
1. **Fix bar 74's clash.** Make the whole bar D/F#: bass F2 → F#2; strum A3 C4 F4 → A3 D4 F#4. The arpeggio (A5 F#5 D5, A3 F#3 D3) stays. Bar 75's E7 then follows by a step down in the bass (F#→E).
2. **Bar 73, keep the C# for the ending.** Strum C#4 E4 G4 → C4 E4 G4 (A minor 7 colour). If you love the bright A major here, keep it and drop the C# from bar 103 instead (I.4).
3. **Move the oom-pah off the vocal-guide track** (recorder → recorder 2 or toy piano 1) so it survives when you record your voice. Notes unchanged.
4. **Extension: four new bars after current bar 71** (one more C | Am | Dm | G7 cycle). Recorder 1 and the oom-pah repeat bars 64–67 exactly; the Dexed toy piano adds the Gold Star call on top: E6 (beat 1) C6 (beat 2) | D6 (beat 1) G5 (beat 2) | E6 C6 | D6 — the chorus hook in C major, with G replacing A. Velocity fixed at 96, on the grid (the machine praising the child with its own song). This is the "beautiful connection" between the Chorus and the Gold Star.
5. Current bar 78 (silent 2/4 bar) stays silent except for the two pickups moved from the Blackout: vocal E4 on beat 1.98 and Glok A4 on beat 1.89.

### E.8 Blackout (bar 79)
Remove the bar and all its notes. Its pickups move into the last Gold Star bar (E.7.5).

### E.9 Chorus Two (current 80–95 → new 81–96)
Melody and hook unchanged. Development by bass, one cadence and dynamics.
1. **Stepwise bass (Bach), sitar:** F2 | F2 | **E2** (C/E) | E2 | **D3** (G/D) | D3 | **C3** (Am/C) | A2 | F2 | F2 | **E2** (C/E) | E2 | D3 | D3 | E2 | E2. The upper strums are unchanged; only the bass moves.
2. **Dm becomes Dm7** in current bars 92–93: strum A3 C4 D4 F4 (add C4).
3. **E7sus4 → E** in current bar 94 (A3 B3 E4 for beats 1–2.5, then G#3 B3 E4 on the 8th re-strike); bar 95 E as now.
4. **Velocity rises instead of falling:** strum 80 → 90 across the 16 bars (currently 82 then 78). Sitar 78 → 86.
5. The Glok Low round stays. Glok (current bar 82–83) quotes the Gold Star call once: C5 on beat 2.5 → E5, G4 on beat 3.9 → C5 (a fragment, not the whole call).

### E.10 Prediction ("Production", current 96–111 → new 97–112)
Thin the A3–E4 octave so the voice is heard. No notes added.
1. **Harmonica:** keep current bars 96–101 (its counter-melody), delete 102–111. In bar 103 its C#5 → C5 (E7b13, darker, and the C# is saved). See I.4.
2. **Rhodes:** silent in bars 96–103; enters at 104.
3. **String (violins):** current bars 104–107 move up an octave (A4–E5 region instead of A3–E4).
4. **Sitar:** bars 96–103 keep the beat-2 and beat-3 strums; bars 104–107 strum on beat 1 only.
5. **Recorder 2** (the vocal shadow): keep only bars 104–107, an octave below the vocal is not possible (out of range), so leave it at pitch but drop velocity by about 15.
6. Keep bars 108–111 (the A-pedal stabs, the Bb flash in 110, E7 in 111) exactly. Bar 111 gets the slow-down (section E.12).

### E.11 Sleep (current 112–119 → new 113–120)
Keep every note. Only the tempo changes (E.12) and velocities in bars 112–115 drop by about 8 to make room for the end.

### E.12 End (current 120–122 → new 121–123)
1. Current bar 120 unchanged (A major: A1/A2, A3 C#4 E4, C#5, vocal C#4 "Maybe").
2. Current bar 121, new music-box line on Glok Highest, slow and loose (played by hand): E5 (beat 1), C#5 (beat 2), D5 (beat 3, held). **No A.** That is Track 3's hook in A major, stopping one note short; the drone supplies the A.
3. Current bar 122: drone alone for two beats, then one dry projector click on beat 3, then the drone fades with the session end.

### E.13 Tempo doors (the only tempo changes in the song)
| Where (current bars) | Change |
|---|---|
| 27, beats 2–3 | 128 → 122 → 116, a tempo at 28 |
| 53 / new Feed | none: the machine stays on the grid |
| 61 (crack fragment, 2/4) | 128 → 124 on beat 2 only, a tempo at the Gold Star |
| 111, beats 2–3 | 128 → 124 → 120 |
| 118–121 | one step per beat, 128 down to 104 |
| Gold Star | none: perfectly metronomic, as now |

---

## F. Instrumentation blueprint

No new instruments. Every sound already in the session, re-voiced where needed.

| Track | What it is | Plays where | Purpose | Articulation and dynamics | Relationship |
|---|---|---|---|---|---|
| DRONE A | the hum in the wall | everywhere | the album's spine | constant, very quiet | everything sits on it; the end uses it to complete the cell |
| toy piano 1 (Do-Re-Mi, MIDI Strum) | the child's hands | Wind Up and Feed clicks; verse, chorus strums | the frame | strummed, on the grid, phrase-shaped velocity (E.2.6) | under the voice; never doubles the melody |
| recorder (Do-Re-Mi) | vocal guide, later your voice | verse, question, chorus, chorus 2, prediction, sleep, end | the singer | by hand, 10–15 ms ahead, velocity follows the words | in unison with the toy piano hook in the chorus |
| toy piano (Dexed) | the hook voice | chorus hook, crack fragment, Gold Star extension | the leitmotif in its purest form | dry, on the grid, fixed velocity | two octaves above the voice |
| sitar (Do-Re-Mi, closed filter) | the bass in songs, the strum in question/prediction | verse, choruses, question, prediction | roots and the new stepwise bass | short, on the grid | the floor; should be centred (G.2) |
| Domra (low) | bass of the "machine" sections | question, feed, gold star, prediction | chromatic descents and roots | on the grid | currently muted (I.2) |
| Glok Highest | the music box | wind up, question, feed, sleep, end | the cell as memory | by hand and loose in wind up/sleep/end; mechanical in the Feed | the round with Glok and Glok Low |
| Glok / Glok Low | the memory in two lower octaves | chorus, chorus 2, feed, prediction | counter-lines, the round | by hand, ahead of the beat, wide velocity | octaves and late entries, never thirds |
| recorder 1 | the Gold Star bugle; the Feed alarm | question, feed (end), gold star | the reward; the alarm | on the grid, fixed velocity | the only fixed-velocity melody |
| recorder 2 | the vocal shadow; the oom-pah (proposed) | gold star, prediction, sleep, end | support | soft | must not compete with the voice |
| saxophone 1 (harmonica, sfizz, via ZynAlienWah) | the outside voice | Feed (new), prediction 96–101 | the long slow line above fast bells | by hand, long notes | the only sustained melody that is not the singer |
| String / String 1 (folk violins) | air and size | feed (new entries), prediction, sleep, end | depth | long, velocity swells note by note | high register only, away from the voice |
| rhodes (Surge XT) | the hall's air | feed interior, prediction from 104, sleep | harmony pad | soft, sustained | below the bells, above the bass, never doubling the voice |

---

## G. Production blueprint

Predictions from the session data; confirm by ear.

### G.1 Low end
- **Domra is muted**, so six sections have no bass at all. Decide (I.2): unmute and check C2–F2 for sample quality, or move its part an octave up to String 1 / sitar.
- **Stacked lows in the Feed:** String 1 E2 held for 24 beats, Domra, and the A drone. E against A is a 4th; fine, but keep String 1's E2 at its current low velocity (60).
- **Bb2 in bar 110 against the A drone** is a deliberate semitone rub. Keep, but keep it short (as now, 0.46 beats).
- Master EQ already cuts 2 dB at 45 Hz (copied from Track 3). Keep.

### G.2 Stereo
- **The sitar, which plays the bass in every verse and chorus, is panned hard right (1.0).** That puts the song's floor in one ear. Move it to the centre, or no further than 0.6. Track 3 keeps its bass centred.
- **The vocal guide (recorder) is hard left (0.0).** Fine as a guide copied from Track 3, but your real voice should be centred.
- Keep the room leaning (taste rule 17): glockenspiel bus right (0.81), Glok Low left inside it, recorder 2 right (0.74), toy piano bus left (0.26). Gold Star centred is already the case for its main parts.

### G.3 Balance
- **The music box may be inaudible.** Glok Highest −17.1 dB into a Glokenspeil Bus at −21.1 dB is about −38 dB before ZynDistortion. It carries the Wind Up and the End. Check by ear first; if it disappears, raise Glok Highest by about 6 dB rather than the bus.
- **String Bus at −1.5 dB** (you raised it about 22 dB): with the Feed and Prediction changes adding violin entries, recheck it; it may now be too loud.
- Rhodes at −24.4 dB is right for an air pad; leave it.
- Vocal guide at +0.9 dB and recorder 2 at +0.7 dB are the two hottest faders; recorder 2 should sit well under the voice.
- Mix stays set, not ridden (rule 18). All dynamics come from entries and velocities, as proposed above.

### G.4 Masking
- **Prediction:** seven parts in A3–E4. Section E.10 removes or moves four of them.
- **Chorus:** the strum (G3–F4) and the voice (G3–E4) share an octave. In the chorus only, open the strum voicing: drop the root an octave in the toy piano 1 part (e.g. F3 A3 C4 instead of A3 C4 F4) when the voice sings E4.

### G.5 Space and colour
- Instruments bus: Dragonfly Hall Reverb is off; keep it off. Small rooms (rule 16). The Feed's sense of size comes from the dotted echo (if you add one) and register, not a long tail.
- Keep tape (CHOWTape on the toy piano bus) and ZynDistortion (glockenspiel bus).
- If you want one effect for the Feed's interior: a dotted-8th echo on the Glok Highest send, only in new bars 51–59.

### G.6 Master and loudness
- Chain: ACE EQ → ACE Compressor (2:1) → x42 limiter at −1 dBTP, copied from Track 3. Keep it so Tracks 1 and 3 match.
- Master fader −3.3 dB. Fine.
- Natural dynamics: the Sleep and End should be about 10 dB quieter than Chorus Two. Do not let the limiter flatten that; check gain reduction stays under 2 dB in the choruses.

---

## H. Before-and-after change log

| # | Where | Before | After | Why | Benefit |
|---|---|---|---|---|---|
| 1 | Wind Up b2–3 | ratchet on C6 only | C6 with B5 every 4th click in the unwind | the key "catches" | life without changing the gesture |
| 2 | Verse b6, 10, 14 | E4 pickups | A3, C4, B3 | save E4 for the chorus | the chorus becomes the high point |
| 3 | Verse b11–12, 19–20 | same off-beat rhythm | one line on the downbeat | variety | the verse breathes |
| 4 | Verse b15–22 bass | A F F F D D E E | A G F F D D E E | descending bass | gentle motion |
| 5 | Verse b9–10 | F | Fmaj7 | colour once | warmth |
| 6 | Verse b21 | E | E7sus4 → E | ripen the cadence | a sense of arrival |
| 7 | Verse velocities | flat 70 / 78 | phrase-shaped | human dynamics | life on the grid |
| 8 | Question b27 | Dm7 | E7sus4(b9), slowing | an open question | Chorus F becomes a deceptive answer |
| 9 | Chorus hook lines | voice on old pickup rhythm | voice on E4 downbeat, unison with toy piano | the chorus lands | catchiness, unity |
| 10 | Chorus b42–43 | glock G#4 B4 G#4 E4 | E5 C5 D5 G4 | plant the Gold Star call | thematic link Chorus → Gold Star |
| 11 | Feed | 10 bars, clicks + ostinati + alarm | 16 bars: spin-up, gears, floating interior, convergence, hard cut | journey inside the machine | immersion and awe |
| 12 | Feed gears | one 6-note ostinato | 6-note against 5-note | non-meshing machinery | intricacy, scale |
| 13 | Feed slow line | none | harmonica cell in augmentation | slow above fast | transcendence |
| 14 | Crack | 10 bars | 2 bars (3/4 + 2/4) | brief | Feed meets Gold Star; lost-beat idea kept |
| 15 | Gold Star b74 | F major strum against D major arpeggio | D/F# throughout | remove an accidental clash | clarity |
| 16 | Gold Star b73 | A major (C#) | A minor 7 (C) | save C# | the ending keeps its power |
| 17 | Gold Star oom-pah | on vocal-guide track | on recorder 2 / toy piano 1 | survive the vocal recording | nothing lost later |
| 18 | Gold Star | 15 bars | 19 bars, hook in C major on Dexed | justified extension | the reward quotes the child's song |
| 19 | Blackout | 1 bar 4/4 | removed; pickups moved | brief | flow |
| 20 | Chorus Two bass | same as chorus 1 | stepwise F E D C A … | develop without key change | a lift that feels natural |
| 21 | Chorus Two b92–95 | Dm, E | Dm7, E7sus4 → E | richer cadence | growth |
| 22 | Chorus Two dynamics | 82 then 78 | 80 rising to 90 | grow, not shrink | arc |
| 23 | Prediction | 7 parts in A3–E4 | 3–4 parts there | masking | the voice is heard |
| 24 | Prediction b103 | harmonica C#5 | C5 | save C# | the ending keeps its power |
| 25 | Sleep/End tempo | constant 128 | 128 → 104 across bars 118–121 | slow only at doors | a felt ending |
| 26 | End | A major, A4, empty bar | A major, E–C#–D music box, drone A, one click | complete the album cell; Track 3's hook | a satisfying, open end |
| 27 | Mix | sitar bass hard right; vocal hard left | sitar centred; voice centred when recorded | balance | a stable floor |
| 28 | Mix | Domra muted | unmuted or re-voiced | bass returns in six sections | foundation |

---

## I. Outstanding questions

1. **"Production" (section 10 in your list).** v4 has no section with that name; its 10th section is "The prediction: build + now I know". I assumed you mean the Prediction, and also gave whole-song production notes in section G. Is that right?
2. **Domra is muted.** Was that deliberate (bad low samples?) or accidental? It removes the bass from the Question, Feed, Crack, Gold Star, Blackout and Prediction.
3. **Listening.** I could not hear the track. Please play it once in Ardour and tell me where it actually sounds muddy, too quiet (especially the music box) or too loud (the String Bus).
4. **C# rule.** C# appears in bars 73, 103 and 120. I propose keeping it only in the ending. Do you want the bright A major in the Gold Star (bar 73) more than a single C# at the end?
5. **Bar 74 clash.** Is the F against F# in the Gold Star intentional? I treated it as an error from the key transposition.
6. **Your voice and lyrics.** Will the "recorder" guide be replaced by your recorded voice? Which lyric goes where (the Bible's lyric is for an E-minor, 1:30 version)? This affects syllable rhythm in the verse and chorus.
7. **The click.** There is still no real recorded projector click. The ending and the Feed's hard cut depend on it.
8. **End vs Sleep.** v4 has no separate "End" marker. I treated bars 120–122 as the End. Correct?
9. **Track 2 hand-off.** The ending (drone A, click) assumes Track 2 opens on the A drone, as its draft says. Has its direction changed?
10. **Feed length.** I propose 16 bars (22 seconds). If you want the journey longer, the floating "interior" (new bars 51–56) is the part to extend, in 2-bar steps.
