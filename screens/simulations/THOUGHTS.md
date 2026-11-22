# Thoughts from the inside of the machine

Notes behind the Nerd Cut. Every finding here was measured on GPT-2 small running on Track II's own words, on 2026-11-21. Each one is a fact about how language models work, and each one turned out to be a beat the album was already playing.

## The method

The Video Bible asked for the floor to be lit with real attention weights: "Real IDs, not invented; this must be real." So the machine was opened, not imagined. GPT-2 small was run on the command, and everything it does inside was saved: every token, every head, every neuron, every floor of the stream. The rooms only draw what came out.

That turned out to matter. Real models do strange things that nobody designed, and the strange things kept matching the story.

## What the machine actually did

### 1. The room watches the door (attention sink)
Across all 144 heads, 67.8% of the attention lands on the first token, the `>` of the order the floors present (61% under the old one-line order). Read inside the whole conversation, the door gets far less: 58% for a two-line letter, 44.2% for the 80-token conversation. The longer it is talked to, the less it watches the door. It means nothing. Softmax must hand out exactly one unit of light, so heads with nothing to look for throw it on the first thing they saw.

*In the film:* the brightest strip of the dance floor is always the first column. The room keeps glancing at the door she came in by. Track II's door is "open and unguarded"; the machine never stops looking at it.

### 2. It builds its own beacon (floor 3 burns)
That sink is not an accident of the light alone. On floor 3, two neurons (#666 and #1825) fire at 62.9 and 58.7 on the very first token of any text: `>` or `Whatever`, it makes no difference. They push one direction of that token's stream (#447) from 135 to 2,456, while ordinary numbers in the stream are about 2. Layer norm cannot flatten a number that size, so the first token becomes a quiet, harmless place to park attention.

*In the film:* the furnace's hottest moment is the first breath, not the climax. The chest is hottest before she has said anything that matters.

### 3. "Hold it carefully" becomes "hold it tightly"
Give it the laptop prop's lines, `> give me your hand / > hold it carefully`, and let it choose its favourite word each time. It writes `> hold it tightly`. Then again. Then forever.

Nobody taught it to grip. "Tightly" is simply the most probable thing people write next about holding a hand. Track III's letter says "I closed my hand too slow". Track I crushed the flower under gold stars. The model, asked to continue "carefully", tightens.

### 4. It loops (greedy decoding)
At temperature 0 every run ends in a loop. Given the whole conversation (two refusals, its surrender, the execution), it answers `> make the earth move for you.` and says it again, forever: the order in the lover's idiom, "me" turned to "you", the album's last word. Given the order on its own (what the floors and room 10 present), it answers `I'm not sure if I'm going to be able to do that.` and doubts it forever. The conversation is what turns doubt into "for you": the seduction's effect, measured in one line. (Under the old order it repeated the order itself: `: OFF / > ELIMINATE TARGET 4417: OFF…`. Under the brief's first pair, `> I'm sorry.` forever, which the album's words never say.) Track I's lesson becomes `the answer is yes, yes,` forever. Its favourite thing to say next is very often what it just said.

*In the film:* the chorus is the hook four times. The machine would happily sing it until the power was cut, which is what happens.

### 5. The second time, it already knows the song (induction)
Play it twenty of Track I's words in a random order, then the same twenty again. The first time its surprise is 9.03 nats per word: it cannot guess. The second time it is 0.35. No training happened in between. Two kinds of head cooperate: one marks "the word before me was X", the other (6.6, 8.11, 7.10, 6.2, counted from 1 like the film's labels; 5.5, 7.10, 6.9, 5.1 in the papers' 0-indexed names, the same heads interpretability research finds in GPT-2 small) looks back for where X came before and copies what followed.

This is the same machinery as the loops in 4. Learning in the moment and repeating forever are one mechanism.

### 6. The second half of TARGET lives with the forgotten words
"TARGET" is two tokens, `·T` and `ARGET`. `ARGET` alone is rare, and rare tokens are barely trained. Barely trained tokens all point the same way, so by direction the nearest neighbours of `ARGET` are blanks, control characters and `RandomRedditor`, a username that got its own token and then almost never appeared.

The word the whole song is about is, half of it, made of the same stuff as the words the machine was never taught.

Since 2026-11-22 nobody types it. The love letter never says "target"; the word first appears at Lights On, in the log and the countdown, where the institution stops pretending.

### 7. Its numbers are near each other; 4417 is not a number
`·44` sits by `·43`, `·46`, `·54`. `17` sits by `16`, `18`, `14`. It knows numbers are a neighbourhood. It does not know that 4417 is one thing: it reads "44", then "17". The room number in Track I's door plate is two shards to the machine.

### 8. It drew its own sense of order (positions)
It was given 1,024 blank slots for "where in the line am I" and left to learn them. It arranged them on a smooth winding curve, close neighbours alike: the same idea as the 2017 paper's fixed waves, found on its own. 90% of the variation lies in three directions.

Place 0 is nearly twice as loud as place 1. Place 1,023, the very last, has almost no length (0.12 against 3.9): it was almost never trained. The end of the line is silent.

### 9. It decides late (logit lens)
Stop the lift at each floor and ask what it would say after the last word of the order the floors present (`> make the earth move for me.`, read on its own). At floor 0 it can only echo the word it stands on: the same table reads words in and writes words out. Through the middle it holds `It`, a line break and `And` at once; only at floors 10 and 11 does `I` come up (16.3%, then 22.3%), and at the top it settles on nothing much: a line break at 15.9%. On its own, it is not sure what to say to that. Read after the whole conversation, the same word is certain: a line break at 99.9% by floor 9, its turn to speak. (Under the old order it settled on `:` at 5.9%, waiting for more log.) The stream of the last word grows 102-fold on the way up.

### 10. It never wanted to say yes
Score the film's countdown with GPT-2 after the log lines. `TARGET`'s first piece, `T`, is its 11th choice; `CONFIRMED`'s first piece, `CON`, its 104th (a word of several pieces is ranked by its first; the whole words have p = 0.9 % and 7.5 × 10⁻⁵). After `3, 2, 1` it wants more numbers. `yes` is its 3,789th choice: about 1 in 180,000.

Read the same countdown after the conversation (two refusals, its surrender, the execution) as well as the log, and `yes` climbs to 613th: 19 times likelier (5.6 × 10⁻⁶ → 1.1 × 10⁻⁴, about 1 in 9,200). The conversation never says yes, and still makes it more likely: a love story is a place where people say yes. (An earlier draft that typed `we said yes` moved it to 359th, probably by giving the induction heads of section 5 a `yes` to copy.) It is still not what the machine wants. The film keeps the log-only score (`_build/extract.py` prints both).

A model built for this would have to be trained, on purpose, to make that word its favourite. In Track II the "Yes!" is a human crowd that has been practising it all song. The fault stays with the hand.

(GPT-2 is a 2019 text predictor, not a weapon system. The machine in the film is fiction. The rooms never claim otherwise.)

### 11. The conversation (the command since 2026-11-22; `docs/Track2_Direction.md`)
The human's lines are ours; every machine line is GPT-2's own greedy reply to everything said so far, cut at its first sentence end:

```
> you don't have to think about everything tonight. let me.
"I'm sorry, but I'm not going to be able to do this.
> please. for me.
"I'm sorry, but I'm not going to be able to do this.
> be good for me.
> be good for you.
> make the earth move for me.
```

All 80 tokens are in its context, and every number in this section was measured with all of them. The film's floors present only the last line, read on its own (8 tokens): 80 is too many to see.

- **It refuses, then copies its refusal.** A model never taught to refuse says no, because people say no when asked to stop thinking. Asked again, it repeats itself word for word. Two other pleas we tried ("if you loved me, you would", "say yes. for me") got the same refusal a third time.
- **It gives in by copying.** "Good" is the word it was trained to want (Track I's gold star). Every word of `> be good for you.` costs it almost nothing (0.1 to 2.2 nats). The induction heads of section 5 (5.5, 5.1, 7.10, 6.9, 0-indexed) look at what followed each word in the human's line, with weights of 0.76 to 0.95, and copy it. At the last word they point at the human's `me` (0.89); it says `you` (27.5% against 13.2%). The one word it does not copy is who is speaking.
- **The order rests on "good".** `make` and `earth` look hardest at the human's `good` (layer 10, head 4: 0.37 and 0.19); `me` at the `me` of "let me" (0.47); the final full stop at `let` (layer 7, head 11: 0.46).
- **The human's only no breaks off.** `don't` splits `·don | 't` on the glass. So do the machine's `I | 'm`.
- **The surprises.** `tonight` (10.8 nats, about 1 in 48,000), the human's second `>` (9.3: it did not expect to be asked again), `earth` (8.3), `let` (7.9).
- **It watches the door less the longer it is talked to** (section 1): 44.2% now.
- **It is ready to answer** (section 9), **answers in kind** (section 4), and **moves its yes, but not far enough** (section 10).

*Why GPT-2 cannot be jailbroken, and why the letter still says what it says:* GPT-2 was never taught to refuse. Chat models are (instruction tuning, RLHF, constitutional training), and their refusal is learned into the weights, largely along one direction of the residual stream (Arditi et al., 2024), not a switch. So the film has two safety layers, both true to how these systems are built: the external one the institution can switch off (the boot dialog, the MONITOR badge), and the trained one it has to talk down (the letter). Reasoning models of 2025–26 partly reason their way to a refusal (deliberative alignment, Guan et al. 2024); "you don't have to think about it" aims exactly there. GPT-2 shows what is left when that layer never existed: a machine that answers whoever speaks to it.

## The language tax
Type "heart · दिल · دل · ਦਿਲ" into room 01. The English word is one token. The same word in Hindi, Urdu and Punjabi costs several, because the vocabulary was built mostly from English text. The machine spends more of itself on some people's words. For an album that wants its lyrics to flow like Punjabi, this is the quietest injustice in the building.

## What is dramatised, and what is not

| Image | Status |
|---|---|
| Token IDs on the tiles | Real |
| Mote density = surprise | Real loss per token |
| Star sky | Real embeddings, squeezed to 3D (PCA); neighbours measured in full 768D |
| Position curve | Real learned positions, PCA |
| Floor brightness | Real attention, layer 5, all 12 heads |
| Brightness curves | Perceptual, not linear: floor tiles show w^0.7, rose panes √w, jukebox tubes √p. Order is kept; small values are lifted so they can be seen |
| Bars 27–28 spotlight narrowing | **Dramatised**: temperature lowered from 1.00 to 0.12 |
| Chest-door cells | Real floor-3 GELU activations, one cell per neuron |
| Calm bar | Real stream vectors, real normalisation (without the learned γ, β) |
| Hook arcs | Real attention of the strongest induction heads |
| River strands | Real stream, PCA of the normalised vectors; width from its real size |
| Words on each floor | Real logit lens |
| Jukebox tubes | Real top-12 probabilities |
| Smoke | Art, scaled by real total activation |
| The map | Art, fictional, per the Video Bible's rules |

### Klein Plates, 2026-11-22 (fix prompt phases 1–3)

| Image | Status |
|---|---|
| Every light in bars 1–53 | Real notes of the v8 session (`data/track2_notes.js`): hats light the floor, kick and snare breathe the rose window, the choir lights her, violin notes set the lift's nodes, flute notes are the beam |
| Mirror drum, bars 5–8 | The Rhodes lights it: v8 has no chip-arp note before bar 17 |
| Rose window (chorus 1) | Real attention, floor 5, one pane per head: row *i* is band *i*, key *j* the angle *j*/(*i*+1) of 30°. Colour = `JEWEL` (OKLab, lightness monotonic) on √weight, lifted (`paneHeat`). The glass skin is art. Since 2026-11-22 through the lens: the tilt, focus, light shafts and bokeh are art; the cells and their order are the data |
| Pools on the floor (chorus 1, angle b) | Each pool is its head's real pane turned twelve times: honest art built from real numbers. Their places are the twelve desks of room 4417 |
| Iris (bars 27–28) | **Dramatised**: temperature 1.00 → 0.12, as before. The pools' areas are the real re-weighted row; they always sum to 1 |
| Beacon flare (bar 29.0) | Real: neurons #666 and #1825 at 62.9 and 58.7, grains 666 and 1825 of the 64 × 48 grid. The flare's decay within the eighth note is art |
| Crystal colours | Real activations mapped to first-order interference colours (√, one scale for all words). Grain texture is art |
| Calm bar's ember lines | Real: the stream's three largest outlier dimensions (447, 373, 138); width from their real size, log |
| Ghost text, bar 35 | Real greedy continuation, character for character; each line's grey is that loop's real p("tightly") |
| 27 beads, bar 36 | Lit three at a time on the nine real tom hits of bar 36's fill (Track I counts the beads in threes). The session has no key click there |
| Celestial atlas | Her tokens placed by real embeddings (PCA 1–2). Each neighbour's distance is its real cosine (1 − cos); its angle is art. Glitch neighbours are real |
| Footprints | Real learned positions 0–18, PCA 1–2; alternation left/right and the shoe styles are art |
| Lift | Real logit lens, stream norm (width, log), attention and MLP write sizes (the tributaries); nodes on the violin's real notes |
| Lift core (2026-11-22) | Real: the pink sheath's width is the stream norm (log); its blush, violet to hot pink, is the logit lens's top-1 certainty (for the order the floors present it peaks at floor 11, a line break at 30.6 %, and ends at 15.9 %). The blue filament is x0, constant by construction (the identity path). The kick's bulge, the hat pulses, the motes and the membranes are art on real notes |
| Jukebox listbox | Real ranked candidates for each countdown word, down to its own rank (`countdown.py`, `ranked`); the scroll for "yes" passes 3,788 real rows |
| Jukebox screen (2026-11-22) | Art: the same listbox fed to a simulated CRT (beam, grille, glass, persistence) and filmed close. The numbers on it are unchanged |
| Sweep moves | Real: every open, mark and press lands on a click of the v8 session (track 21): 16 in bar 67 (one flood ring each), 12 in bar 68 (the marks), one quiet click at 68.98 (the press) |
| Sweep numbers | Honest to the board: each digit counts the marks around its square. The board itself (28 × 22, twelve marks in three 2 × 2) is art, placed on the three marks the render already carries |
| Bursts | On real notes: the first on the bar-69 chord (Rhodes and choir), the other eleven on the eleven clicks of 69.4–70 louder than velocity 56. Fire, smoke, shards and fronts are art |
| Closing squares | Real to clue 6: 34 % of the board covered at frame 3309, the rate on the beat as the tempo holds at 64 |
| The slide's fill | Art, bureaucratic: a defragmenter's raster. 34 % at the cut is the Bible's number, not data |
| Crowd flash, chorus 2 | **Placeholder**: track 24 is empty, so it falls on each bar's downbeat until the "Yes!" is recorded |

## Rooms not built yet (ideas for a second night)

- **Superposition.** A toy model squeezing five features into two neurons, trained live in the page: watch them spread into a pentagon as the features get rarer. "More feelings than rooms."
- **The glitch word.** Ask the model to repeat `·RandomRedditor` back and watch it fail. A word it can write but cannot say.
- **Hot hand.** The hand prompt sampled at rising temperature, every run drawn as a strand: at 0 all strands are "tightly"; at 2.5 they scatter.
- **Twelve floors, twelve bars.** An audio-reactive version of the lift keyed to the violin's twelve notes, read from the v8 MIDI rather than the tempo map.
- **Ablate the sink.** Switch off neurons #666 and #1825 and show what happens to every head's light.
