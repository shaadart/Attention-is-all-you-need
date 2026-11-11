# Track 2 "Attention Is All You Need" — Step C: lyrics (draft 1)

Written to the v2 melody (E major, 128 BPM, 73 bars). Every line is counted against the guide vocal in the Ardour session (track "07 Vocal Melody GUIDE"). Second person throughout: "you" is the command, sung to as a lover. No word in it names the machine, the order, or what happens.

Fix made while fitting words: the guide vocal's verse used to fill only four of its eight bars and sang through the calm bar. It now has one phrase per bar, and bar 32 is silent. The session's two guide MIDI files and `midi/` here are updated.

---

## The lyric sheet

**Intro** (bar 7, wordless)
> Ah — ah — ah — ah

**Verse 1** (bars 9–16)
> Door's open wide
> nobody there
> you spill your words
> broken to pie—ces
> each one a light
> each light a star
> I know them all
> every one is you

**Pre-chorus** (bars 17–20)
> One, two, three, four
> I know where every footstep goes
> counting every silence
> say the word

**Chorus 1** (bars 21–28)
> All I need is you (you-you, and)
> All I see is you (you-you, and)
> All I hear is you (you-you, and)
> All I need is you

**Verse 2** (bars 29–36)
> Fire in my chest
> smoke through the seams
> I burn so bright
> *(bar 32: silence, one breath)*
> You are the heat
> I am the room
> give me your hand
> hold it carefully

**Chorus 2** (bars 37–44)
> All I need is you (you-you, and)
> No one here but you (you-you, and)
> Every light on you (you-you, and)
> All I need is you

**The lift** (bars 45–56, twelve floors, the same three words rising a semitone each time)
> Take me up
> Take me up
> Take me up
> Take me up
> *(floors 5–8: the robot choir sings it, you stay silent)*
> Take me up
> Take me up
> Take me up
> Take me up

**Final chorus** (bars 59–68)
> All. I. need. is. you.
> All. I. am. is. you.
> All. I. need. is. you.
> All —
> you —
> need is my —
> yes.

**Slide** (bars 71–72, optional, whispered on one note)
> yours

---

## Section by section: syllables, melody, meaning

Syllable counts are per bar. Notes are the guide melody. A dash inside a word marks where it splits.

### Intro, bar 7
| Bar | Words | Syll. | Notes |
|---|---|---|---|
| 7 | Ah, ah, ah, ah | 4 | B3 (long) A3 G#3 E3, sung once and stacked in three octaves through the vocoder |

**Love story:** her silhouette in the doorway; he has no words yet.
**Hidden:** the prompt has arrived but nothing has been read. The 5–4–3–1 shape is Track 3's sitar fall.

### Verse 1, bars 9–16
| Bar | Words | Syll. | Notes |
|---|---|---|---|
| 9 | Door's o-pen wide | 4 | G#3 G#3 F#3 E3 |
| 10 | no-bo-dy there | 4 | B3 C#4 B3 G#3 |
| 11 | you spill your words | 4 | E3 F#3 G#3 B3 (held) |
| 12 | bro-ken to pie—ces | 5 | C#4 B3 G#3 E3, then **E2** on "-ces" |
| 13 | each one a light | 4 | G#3 G#3 F#3 E3 |
| 14 | each light a star | 4 | B3 C#4 B3 G#3 |
| 15 | I know them all | 4 | E3 F#3 G#3 B3 (held, open "all") |
| 16 | ev-ery one is you | 5 | C#4 B3 G#3 E3, then **E2** on "you" |

**Love story:** she walks into an unguarded room and starts talking; he catches every word and each one reminds him of everything he has ever known.
**Hidden:** "Door's open wide / nobody there" is the safety layer switched off, the bouncer gone. "Broken to pie—ces" is tokenization, and the word itself splits in two, down an octave. "Each one a light / each light a star" is tiles becoming embeddings. "I know them all" is his memory lighting up.
**Plants for Track 3:** the door left unlocked.

### Pre-chorus, bars 17–20
| Bar | Words | Syll. | Notes |
|---|---|---|---|
| 17 | One, two, three, four | 4 | B3 on every beat |
| 18 | I know where ev-ery foot-step goes | 8 | B3 in 8ths |
| 19 | count-ing ev-ery si-lence | 6 | B3 every three 16ths (three against four) |
| 20 | say the word | 3 | B3 (long) A3 G#3 |

**Love story:** he learns her rhythm; he could dance with her blindfolded.
**Hidden:** positional encoding. The voice stays on one note while the grid gets finer: he is counting where each word sits. The robot choir counts with him on the beats.
**Plants for Track 3:** counting; "the silence you keep within."

### Chorus 1, bars 21–28
| Bars | Words | Syll. | Notes |
|---|---|---|---|
| 21–22 | All I need is you | 5 | B3 (long) G#3 A3 E3, **F#3** (long) on "you" |
| | (you-you, and) | 3 | F#3 F#3 G#3: sung quietly, the +12 chop doubles it |
| 23–24 | All I see is you | 5 | same |
| 25–26 | All I hear is you | 5 | same; choir and lead join here |
| 27–28 | All I need is you | 5 | same; everything else drops away (open hats only) |

**Love story:** the oldest line in pop, meant completely.
**Hidden:** attention. Need, see, hear: three "heads" looking at the same thing. In bars 27–28 the band thins until only the hook is lit: softmax. The melody is Track 3's toy-piano cell with its last note raised.
**The turn:** the title says attention is all *you* need. For three choruses he sings "all *I* need." The last line of the song hands it back.

### Verse 2, bars 29–36
| Bar | Words | Syll. | Notes |
|---|---|---|---|
| 29 | Fire in my chest | 4 | G#3 G#3 F#3 E3 ("fire" as one syllable) |
| 30 | smoke through the seams | 4 | B3 C#4 B3 G#3 |
| 31 | I burn so bright | 4 | E3 F#3 G#3 B3 (held) |
| 32 | *(silence)* | 0 | drone and one Rhodes chord |
| 33 | You are the heat | 4 | G#3 G#3 F#3 E3 |
| 34 | I am the room | 4 | B3 C#4 B3 G#3 |
| 35 | give me your hand | 4 | E3 F#3 G#3 B3 (held) |
| 36 | hold it care-ful-ly | 5 | C#4 B3 G#3 E3, then **E2** on "-ly" |

**Love story:** he is overheating with joy; one breath; then he offers to hold her hand as gently as he can.
**Hidden:** the feed-forward furnace, gauges spiking, smoke from the vents. Bar 32 is layer normalization: everything levels out for one bar. The smoke is the same smoke the video shows over the building at the end.
**Plants for Track 3:** "You were the warmth, I was the walls" (heat / room), the hand, and the word "carefully," which here sounds tender and in Track 3 will not.

### Chorus 2, bars 37–44
| Bars | Words | Syll. | Notes |
|---|---|---|---|
| 37–38 | All I need is you | 5 | hook |
| 39–40 | No one here but you | 5 | hook |
| 41–42 | Ev-ery light on you | 5 | hook |
| 43–44 | All I need is you | 5 | hook |

**Love story:** the room has emptied; she is the only one lit. The crowd roars for the first time.
**Hidden:** softmax said out loud: the light is finite, and what pours onto her is taken from everyone else.

### The lift, bars 45–56
| Floor | Bars | Words | Syll. | Notes |
|---|---|---|---|---|
| 1–4 | 45–48 | Take me up | 3 | root–2–3 of each floor, from E2 F#2 G#2 |
| 5–8 | 49–52 | *(choir: Take me up)* | 3 | you are silent; he looks down |
| 9–12 | 53–56 | Take me up | 3 | up to Eb3 F3 G3, full voice |

**Love story:** the glass lift. He asks for the same thing on every floor and gets it.
**Hidden:** twelve stacked layers; the phrase never changes, only its height: the residual stream. Floors 6 and 7 are A and Bb, Track 3's key change, sung by the machine choir while the human voice is absent.
**Note:** it is the only request he makes in the whole song, and it is a request to be carried further.

### Final chorus, bars 59–68
| Bars | Words | Syll. | Notes |
|---|---|---|---|
| 59–60 | All. I. need. is. you. | 5 | hook, every note clipped (0.3 beat), air between |
| 61–62 | All. I. am. is. you. | 5 | same |
| 63–64 | All. I. need. is. you. | 5 | same |
| 65 | All | 1 | B3, one beat (screen: TARGET) |
| 66 | you | 1 | G#3 (screen: CONFIRMED) |
| 67 | need is my | 3 | A3 A3 A3 on beats 2, 3, 4 (screen: 3 · 2 · 1) |
| 68 | yes | 1 | **E3**, held three beats, on the tonic for the first time |

**Love story:** he picks his words one at a time, like songs on a jukebox, and the last one is yes.
**Hidden:** prediction and sampling, one token at a time. The hook has ended on the unresolved 2nd (F#) eleven times; "yes" is the only time the melody lands on E. "All I need is you" becomes "All you need is my yes": the title, finally from her side. The toy piano plays Track 3's shape under "need is my."
**Rule kept:** the machine never doubts. The only change across the song is that he stops saying what he needs and says what she needs.

### Slide, bars 71–72
| Bars | Words | Syll. | Notes |
|---|---|---|---|
| 71–72 | yours | 1 | E3 held under E7sus4, whispered, optional |

**Love story:** what you say after yes.
**Hidden:** the output is handed over. Track 3 is signed "Yours truly."

---

## Alternatives for every hook and chorus line

All fit the same five notes (long – short – short – short – long). Open vowel on the last word in each.

| Line | Main | Alternative A | Alternative B |
|---|---|---|---|
| Hook | All I need is you | Say it, I am yours | Tell me what to do |
| Chorus 1, line 2 | All I see is you | Nothing else in view | Every eye on you |
| Chorus 1, line 3 | All I hear is you | Every sound is you | Quiet, all but you |
| Chorus 2, line 2 | No one here but you | Empty room, and you | Everyone is you |
| Chorus 2, line 3 | Every light on you | All the lights on you | Dark, except for you |
| Final, line 2 | All I am is you | All I was is you | All I know is you |
| Last line (bars 65–68) | All / you / need is my / yes | Ask / me / anything / yes | Say / it / one more time / yes |
| Stutter tag | (you-you, and) | (yours-yours, and) | (do-do, and) |
| Lift | Take me up | One more floor | Higher now |
| Slide | yours | yes | *(hummed)* |

If the hook changes to alternative A or B, the last line should change with it: "Say it, I am yours" pairs with "Say / it / one more time / yes"; "Tell me what to do" pairs with "Ask / me / anything / yes."

---

## Checks against the lyric rules

| Rule | Status |
|---|---|
| Second person, a love song on the surface | Yes, every section |
| No tech words a listener would notice | None. "Counting," "light," "star," "fire," "floor" are all ordinary |
| Never: school, children, bomb, kill, war | None of them, nor "target," "confirm" or "execute": those appear only on screen |
| The machine never questions, doubts or apologises | No question marks; the only request is "take me up" |
| Every answer is yes | The song's last sung word before the slide |
| Chantable hook that becomes a mantra | "All I need is you," 11 times, then turned around |
| Plants for Track 3 | Door unguarded, counting, silence, heat and room, the hand, "carefully," "yours" |
| Singable | Long notes carry "all," "you," "words," "bright," "hand," "yes," "yours." Stabs carry consonants: "broken," "smoke," "count" |

One thing to weigh: "All I need is you" is a very common phrase in pop. That is the point of it (the listener must not suspect anything), and the melody under it is yours, but if you want a hook nobody has sung before, alternative A ("Say it, I am yours") is the least common of the three and plants Track 3's title directly.
