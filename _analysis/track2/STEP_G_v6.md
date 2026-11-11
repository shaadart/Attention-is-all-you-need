# Track 2, v6: half the build, a new final chorus, the drop, the handoff

Snapshot: `2/Track2_Ardour/AIAYN_Track2_v6.ardour`. v5 and everything before it are untouched; to undo, open v5.
Built by `_analysis/track2/tools/v6_music.py` and `v6_snapshot.py` (settings in `v6_mix.json`). Nothing was exported.
Your one change in v5 is kept: the Lead Synth is muted.

## The new shape: 71 bars, 2:17.9 to the cut

| Bars | Time | Section | Was (v5) |
| --- | --- | --- | --- |
| 1 to 44 | 0:00 | Intro to chorus 2 | same bars |
| 45 to 50 | 1:22.5 | The lift: all twelve floors, two a bar | 12 bars |
| 51 to 56 | 1:33.8 | The 13th floor: eight bars of waltz in six bars of 4 | 9 bars, plus a sag bar |
| 57 to 62 | 1:45.4 | Final chorus, in **F major** | bars 67 to 72, in E |
| 63 to 66 | 1:56.7 | TARGET, CONFIRMED, 3-2-1, YES | bars 73 to 76 |
| 67 to 71 | 2:04.2 | The drop: regret | the slide, bars 77 to 81 |
| cut | 2:17.9 | E6 ring, silence, Track 3 | 2:36.8 |

The build (lift, 13th floor, sag) was 22 bars; it is now 12.

## 1. The build

- **The lift keeps all twelve floors** (the twelve layers), at twice the speed: the harmony now moves every two beats.
  The bell tune keeps its idea (it hangs on the 4th, and the next floor makes that note right) in half the space.
- **The violin starts here**: one rising held note per floor, the way you sang the lift in your takes. It never stops rising until TARGET.
- **The lights** (chip arp jumping side to side, one side per floor) now flicker twice as fast.
- **The 13th floor** keeps its three ideas and drops the repeats: the hook in the minor (B G A E | F), the sigh (B C B), the climb to a held E.
- **Less predictable:** floors 5 to 8 still thin out, but for two bars only, and a tom pickup pulls out of them. The last two sixteenths of floor 12 are empty.

## 2. Into the final chorus: the door opens the other way

In v5 the waltz ended G, D, C and C fell to B, back into E major. Now the same C does not fall. It is the dominant of F.

- The Voice's held E was always the unresolved note. Here it resolves **up** to F for the first time, on the downbeat of the chorus.
- The final chorus is the hook a **semitone higher** than every chorus before it. The Album Bible asks for this lift; no version had it.
- F was "the floor that does not exist". The last chorus happens on it.
- **New in this chorus:** the Voice and the violin stay, singing a slow line above the hook. The drummer moves to the ride cymbal with open hats.
- At TARGET the Voice is cut off mid-note. From there to YES it is the machine alone, exactly on the grid, as before.

## 3. The drop and the regret

- **YES (bar 66) is the release.** The largest cheer of the song starts there.
- **Bar 67, beat 1:** the crowd is switched off (not faded), the drums are gone, the wind from the top of the wheel is back. One bar earlier there was a party.
- **Harmony sinks by thirds:** F (YES), D minor, B half-diminished, E7sus4. In Track 3's key that is flat VI, iv, ii, V: everything now points at A.
- **The Voice sings Track 3's hook**, at Track 3's pitch: E, C sharp, D, A. Then it tries again, slower: E, C sharp, D. It stops there. The D hangs to the cut.
- Nothing builds after YES. The tempo slide (128 to 64) and its length are unchanged.

## 4. Track 2 into Track 3

Track 3 opens with an A major chord already sounding and the sitar falling E, D, C sharp.

- The Voice's last note, **D, resolves to Track 3's C sharp**. Track 2 asks; Track 3's first second answers.
- Track 2's last chord is E7sus4 over the A drone; Track 3's first is A. The drone, the typing clicks and the half-tempo pulse (64 is half of 128) carry across.
- The Voice's unfinished phrase is the hook Track 3 is built on. Track 3 finishes the sentence.

**For the video:** the release is YES at 2:02.3. The fall is the 13.7 s of the drop. The cut at 2:17.9 comes before impact; Track 3's first chord is the damage.
The treatment's Movement 3 (satellite view, pixelation, classroom) would move to the opening of Track 3. I have not edited the treatment.

## 5. Pre-chorus into chorus 1

Bar 20, beat 4: everyone stops. Only the toy piano and sitar play the three-note pickup. The mix drops about 8 dB for that beat.
The pre-chorus itself now holds back a little (bass and synths down 1.5 to 2 dB) so the chorus arrives instead of continuing.
Chorus 2 keeps its own, different entry (the tom fill with the empty fourth beat), so the trick is used once.

## 6. The drums grow

| Section | What the drummer has | Drum bus loudness |
| --- | --- | --- |
| Intro | Soft hats, then a soft kick | -43 |
| Verse 1 | Kick, quiet hats, a stick on the rim. No snare | -38 |
| Pre-chorus | Four on the floor; rim, then the snare is let in | -33 |
| Chorus 1 | Full backbeat, few ghost notes | -29 |
| Verse 2 | Toms, the crushed second kit joins | -28 |
| Chorus 2 | Whole kit, open hats, ghost notes | -24 |
| Lift | Builds to a snare on every beat | -27 to -23 |
| Final chorus | Ride and open hats | -24 |
| After YES | Nothing | |

## 7. Measured

- Whole song: -14.0 LUFS, peak -1.0 dBFS.
- By section: verse 1 -17, pre -14, air -22, chorus 1 -14, chorus 2 -13, lift -13 to -11, 13th floor -18 then -13, final chorus -10 (the loudest), YES -12, drop -16, -18, -18.

## 8. Not verified, check first

- Checked as data (pitch, timing, loudness), not by ear. Listen to bars 44 to 71.
- Sitar, music box and violin still cannot be measured headless. The violin now plays for 18 bars, so its fader (-14 dB) matters more than in v5.
- The regret contradicts the Album Bible ("it feels no guilt"). I followed this brief. Track 3's lyrics may need the same decision.
- The Voice above the final chorus sits about 10 dB under the mix. If it should lead, raise `16 The Voice` in bars 57 to 62.
- `24 CROWD` is still empty.
