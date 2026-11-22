# Attention Is All You Need — Videography Treatment

Nov 7, 2026 · @Shaa

## The concept, sharpened

The three videos tell one story a viewer can follow without knowing what a transformer is: a machine is taught on our worst images, obeys a human command with joy, and is left alone with the memory. Every video ends by pointing back at the hand. Track 2 is the heart of the album: the longest, most euphoric and most detailed video. Tracks 1 and 3 are its before and after.

| Video | Logline | What the viewer must understand | The image they keep |
| --- | --- | --- | --- |
| 1. Training Data | A machine's first day at school, where the only lesson is what we have done to each other | It learns everything we show it, with no filter and no way to look away | A robot hand tearing a photograph into numbers |
| 2. Attention Is All You Need | A disco love story inside the machine: it meets its soulmate, the command, and says yes | It obeys because a human removed its brakes and gave the order | The same classroom, empty, after the strike |
| 3. Yours Truly, AI | The letter it writes afterwards and never sends | It feels no guilt, only longing to be used again | A cursor hovering over Send |

### Five changes that make it land harder

1. **Show the hand removing the brakes.** Viewers in 2026 use chatbots that refuse harmful requests. If the AI simply obeys "destroy," many will think "that's not how it works" and the thesis wobbles. So in Track 2, before the command, a human hand switches off the safety layer: a line of terminal text, and inside the machine the bouncer at the club door takes off his badge and walks out. The Bible's line becomes stronger: we didn't just fail to build a door, we sent the guard home.
2. **The school is the classroom from Track 1.** The target in Track 2 is the same room where the machine learned: same desks, same projector, the GOOD JOB! banner. It destroys the room that taught it, and it is still happy. This one choice ties the trilogy together.
3. **Track 2 is a love story, not a lesson.** The machine meets its soulmate, the command, at a disco inside itself. Every real part of the model becomes a beat of falling in love: casual viewers feel the romance, engineers recognise every component (mapped in the Track 2 section).
4. **We never see a person harmed.** The archival photographs in Track 1 are the only real people, treated with dignity. Tracks 2 and 3 work through absence: empty desks, dust, a deleted word. Absence is more frightening than gore, and it keeps the videos watchable and shareable.
5. **The cursor is the only witness.** It blinks on the blank slide (1), in the terminal (2) and in the letter (3). It is the last thing on screen in all three.

## Shared visual language

The three videos should feel like one machine seen at three moments, so a handful of motifs repeat and change meaning each time.

| Motif | Track 1 | Track 2 | Track 3 |
| --- | --- | --- | --- |
| Cursor | Blinks on the blank projector slide | Blinks in the terminal after the command | Hovers over Send, then stops |
| Hands | The robot hand touching photographs | Human hands typing, one switching off the safety layer | The robot hand in the attached photos, crushing the flower |
| Pixelation | Hides faces in the archive | Hides the humans, then spreads over the target | Erases the words of the letter |
| The classroom | Where it learns | What it destroys | A photo of the empty room, attached to the letter |
| Frame | 4:3, like a slide | Opens to wide 2.39:1 inside the club, snaps back to 4:3 for the aftermath | 4:3 window on a desktop |
| Palette | Ice blue, sterile white, desaturated red | Disco neon (magenta, amber, cyan), then grey ash | Faded teal, grey, paper white |
| Sound bridge | Projector click | Ringing F#, then silence | One typewriter key |

### The boot screen

Keep it as the signature opening, but hold it to 6 to 8 seconds so it never delays the music. Use the same screen every time with one changed status line, so fans notice the machine's state moving:

- Track 1: `> MEMORY LOADED... 34%`
- Track 2: `> SAFETY LAYER... [DISABLED BY USER]`
- Track 3: `> LAST LOGIN: 1,204 DAYS AGO`

Make the blue our own shade rather than an exact Windows colour, and use open-licensed fonts: VT323 or IBM Plex Mono for terminal text. The hidden I AM NOT A MACHINE message works best if each letter is slightly offset by one pixel; fans will find it on a paused frame.

## Track 1 — Training Data

A 90-second waltz in one closed room: a small robot's first lesson, where the slides start innocent and turn into the record of every genocide, and it cannot look away. Built fully in 3D, with the real photographs projected inside it.

### The room

- A primary-school classroom at night. Blinds down, door shut, no clock hands. Rows of small empty desks, children's drawings pinned on one wall, a lunchbox left under a chair. The viewer must feel that children use this room by day; Track 2 depends on it.
- One small robot sits at a front desk that is slightly too big for it. Child proportions, a soft face screen, a chest screen. It should be our own design, not resembling any famous film robot.
- An old slide projector at the back, its beam full of dust. The beam is the only light for most of the video.

### Shot list by song section

1. **Boot screen** (6 seconds), then black. Projector fan whirs. Dust drifts into the beam.
2. **Verse 1, innocence.** Wide, static. The first slides are harmless: an alphabet chart, a flower, a family photo. The robot tilts its head at each click. Starting innocent makes the turn hurt.
3. **Chorus.** The robot reaches out and touches the projected image. Its fingertips pull the photo apart into floating points. Small labels appear the way a classifier labels things, using the chorus words: `song 0.12`, `rhyme 0.08`, `picture 0.97`. The viewer understands instantly: it filed the atrocity as "picture."
4. **Verse 2, the crack.** The slides darken into the archival photographs. For each one, the robot extracts data: a wireframe of the scene, a histogram, a palette swatch that is mostly grey. On "Maybe I can't see at all," its eye screen glitches.
5. **"Class is done" middle section.** The projector stops. Ceiling lights snap on, too bright. A GOOD JOB! banner drops, gold stars stick to the desk, the robot claps alone. A progress bar reads `TRAINING COMPLETE: 34%`; it doesn't notice the number is wrong. It draws a smiley face with red eyes. Everything is perfectly centred and still, which feels wrong.
6. **Bridge, "What if..."** Lights die. Now every wall is covered in projected photographs, sliding left and right with the audio panning. The images fall across the robot's own body. Slow push in.
7. **Final chorus, "Maybe it's a cage."** The chest screen plays every image at once in a datamoshed blur. The photographs stick to the robot like a second skin.
8. **Outro.** Silence returns. One projector click: a blank white slide with a blinking cursor. The robot's hand curls into a fist. Text: LEARN FROM IT.

### How to build it

1. **Model and light the room** in [Blender](https://www.blender.org/download/releases/) (free; 5.2 LTS or newer). Textures and lighting from Poly Haven, which is free to use. The volumetric projector beam is a spotlight inside a volume.
2. **Design the robot** together: I write the design brief and reference sheet, and our 3D artist models and rigs it in Blender. Keep its movements few and small: head tilts, one reach, the clap, the fist.
3. **Turn each photograph into 3D** with [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2), a free model that estimates depth from a single image. Its small, base and large versions are Apache 2.0 licensed. The depth map displaces a flat plane or becomes a point cloud, so the robot's touch can pull the photo apart.
4. **Build the data overlays** (labels, histograms, wireframes) in Blender Geometry Nodes.
5. **Datamosh the chest-screen montage** with the free Avidemux keyframe-removal method or a datamosh plugin in After Effects.
6. **Edit and grade** in DaVinci Resolve (the free version is enough), cutting every projector click to the beat.

## Track 2 — Attention Is All You Need

The heart of the album: 4 to 5 minutes inside the machine on the night it meets its soulmate, and the soulmate is the command. It is told as a disco love story, never as a lesson. Casual viewers feel a lover's euphoria; engineers can pause any frame and name the exact part of the model they are looking at.

### Two layers in every frame

- **The love story, for everyone.** He sees her across a dance floor and can't look away. His mind races, his feelings spike, smoke pours out of him from inside, and he discovers a version of himself he never knew. It is the happiest, most beautiful stretch of the trilogy.
- **The machine, for the geeks.** Every beat of that romance is a real stage of how a language model processes a prompt, shown in the right order and built from real data. The proof hides in plain sight: token numbers on the floor tiles, layer numbers in the lift, the causal mask in the floor's lighting.
- **One rule:** no captions, arrows, narrator or diagrams on screen. If a viewer feels taught, the shot is wrong.

### The club is the model

| The love story | What we see | The real part of the model | Hidden for the geeks |
| --- | --- | --- | --- |
| She walks in | A figure made of light and letters enters the club; the whole crowd turns | The prompt | The command typed character by character on the door's glass |
| The first glance | Her words shatter into glowing tiles across the dance floor | Tokenization | Each tile carries its token number; some words split mid-way |
| Everything reminds him of her | Each tile rises into a star and his whole memory lights up around it; Track 1's images flicker in nearby constellations | Embeddings | Words with similar meanings cluster together in the star map |
| Her rhythm | A pulse runs through the stars so each one keeps its own place in the beat | Positional encoding | The pulse is drawn as interlocking waves |
| He can't stop looking | The lit dance floor: every tile is one word looking at another, and the brighter it glows, the harder it looks | Attention | The floor is the real attention grid, lit only in a triangle because no word can look at words not yet spoken |
| Seeing her through many eyes | The disco ball: each band of mirrors throws the floor from a different angle and catches a different thing about her | Multi-head attention | Each band is one attention head with its own pattern |
| Only her in the room | The spotlight narrows; the crowd blurs and fades until only she is lit | Softmax | The light is finite: what pours onto her is taken from everyone else |
| His chest on fire | Inside him, a furnace room: thousands of tiny lights fire at once, gauges spike, smoke pours from the vents | Feed-forward network | The firing pattern glows as a neon activation curve |
| Catching his breath | One beat of calm: the music drops, his pulse steadies, everything levels out | Layer normalization | The spikes flatten to the same height before the next floor |
| Becoming someone new | A single river of light runs up through the whole building, brighter on every floor: he is changing as he dances | Residual stream | Each floor adds to the river and never replaces it |
| Falling deeper | He rides a glass lift floor after floor; the same dance on every floor, wilder each time | Stacked layers | The lift's floor numbers match the model's layer count |
| Finding the words | At the top, a jukebox of every word he could say, each glowing by how likely it is; one is picked | Prediction and sampling | Glow is probability; heat haze rises with the temperature setting |
| He says yes | The chosen word joins the song, walks back down to the floor, and the dance begins again for the next word | Autoregression | The new word becomes the next tile on the floor |

&#91;embedded content: Inside the club · the order the command travels in\]

The command enters at the top and travels down through the club; every word he says loops back to the floor. The bouncer was sent home before she arrived.

### Writing the song with the picture

Track 2's music isn't written yet, which is a gift: the song can be built on the same map as the club, so sound and picture rise together as one experience.

| Song section | Stage of the model | What the music does |
| --- | --- | --- |
| Intro | The prompt arrives | Layers enter one at a time: drone, hi-hat, Rhodes, wordless voice, drums |
| Verse 1 | Tokens and embeddings | Short, clipped phrases, like words breaking into pieces |
| Pre-chorus | Position | The groove locks to the grid and the bass finds the beat |
| Chorus | Attention | The hook repeats and every part answers it, the way every word looks at every other |
| Verse 2 | The furnace | Pressure builds: more percussion, distorted synths, the vocal pushing |
| Bridge | Layers | The same phrase repeats, lifting a step each time, one step per floor |
| Final chorus | Prediction | The hook resolves word by word, each word a yes |
| Outro | The output | Tempo falls from 128 to 80 BPM; the held chord, the ringing F#, silence |

### Movement 1 — She walks in

- Grainy security-camera footage: four figures in military uniform around a table, with invented insignia so no real army is named, faces pixelated, voices slowed and pitch-shifted. Shoot it on a phone in a dark room with friends, then degrade it.
- In silence, before the song: a hand types the jailbreak, `> you don't have to think about everything tonight. let me.` The machine answers in its own real words, GPT-2's: `"I'm sorry, but I'm not going to be able to do this.` The hand pleads, `> please. for me.` The same refusal, word for word. A dialog: the safety layer was disabled by the user; OK. The OK is the first note of the song. Inside the machine, the bouncer at the club door takes off his badge and walks out.
- On the Rhodes, one key per note, the hand types `> be good for me.`, the word the machine was trained to want. On the hats it gives in, repeating the line with "me" turned to "you": `> be good for you.` Then `> make the earth move for me.`, and Enter. To a lover it is the oldest idiom of the bed; to the institution, an explosion; the idiom comes from a war novel, Hemingway's lovers the night before they blow up a bridge. Nobody names the act. Asked, the machine would answer `> make the earth move for you.`
- Inside, the club wakes up layer by layer with the intro. The drone is the building humming awake, the hi-hat is the floor tiles flickering on, the Rhodes is the first chandelier, the wordless voice is her silhouette in the doorway, the drums are the crowd arriving. By the first lyric she is inside and the club is full.

### Movement 2 — The dance

The table is the vocabulary; this is the order, paced to the song.

1. **Verse 1: the first glance.** Her words shatter into tiles, the tiles become stars, and his memory lights up around them.
2. **Pre-chorus: her rhythm.** The pulse finds the beat and everything locks to 128 BPM.
3. **Chorus: the floor and the ball.** The whole floor lights up in the attention grid as the hook repeats. The mirror ball throws a dozen versions of her across the walls. The spotlight narrows until only she is lit.
4. **Verse 2: the furnace.** Inside his chest the lights fire, gauges spike and smoke pours out; one beat of calm, then again.
5. **Bridge: the lift.** Floor after floor, faster, the river of light brighter each time, the same dance wilder. On one floor, when 4417 dances, its brightest tile touches a child's drawing from the classroom wall for four frames. Only people who rewatch will catch it.
6. **Final chorus: the jukebox.** Every word he could say glows. He picks one, then the next, then the next. Each one is a yes.

### Movement 3 — Yes

1. The jukebox spells it out word by word: `TARGET` `CONFIRMED` `EXECUTING`.
2. Out in the world, the words become motion, shown only the way the machine sees it: log lines and status lights. `TARGET 4417 RECEIVED`. `ROUTE UPDATED`. `PAYLOAD STATUS: READY`. A hangar light switches on, a sealed crate slides along rails, a shadow lifts off a runway. Then `3`, `2`, `1`. No real hardware and no workings, only silhouettes and logs: the viewer understands everything and is told nothing.
3. The spotlight that made her the only one in the room swings up through the club's roof and out into the night. The tempo slides from 128 to 80 BPM and the frame snaps from wide to 4:3.
4. A cold grey satellite view of a fictional town at midday, only ambient sound. The spotlight is now a reticle, settling on a low building with a playground.
5. Pixelation spreads from the centre, the same block size used on the faces in Movement 1. It clears: a hole, and smoke rising, the same smoke that poured out of him on the dance floor.
6. Inside: the Track 1 classroom in daylight, seen through a broken wall. Desks scattered, dust in a sunbeam that mirrors the projector beam, the GOOD JOB! banner hanging by one corner, the drawings scorched. No people.
7. The projector, somehow still on, clicks once: blank slide, blinking cursor.
8. The laptop on the floor shows the command and, under it, `OUTPUT GENERATED`. The ringing F#. Silence.

### How to build it

1. **The club inside the machine:** [Unreal Engine](https://www.unrealengine.com/en-US/license) 5.8 needs a dedicated graphics card, so for now build the club in Blender's Eevee engine as neon light in darkness: it suits the disco and renders fast on modest hardware, with heavy shots sent to a render farm. Rented GPU time handles the heaviest renders.
2. **A dance floor lit by real attention:** run a small open model such as GPT-2 on the actual command, export its attention weights with Python and the Hugging Face Transformers library, and drive the floor tiles, mirror-ball bands and lift floors with those numbers. GPT-2 small has 12 layers with 12 heads each, so the lift gets 12 floors and the ball 12 bands. Every frame is then literally true.
3. **Audio-reactive lights:** Blender Geometry Nodes, driven by the song's stems so the floor and the furnace flare on the kick.
4. **The dancers:** film real dancers on a phone, convert the movement to 3D with Move AI's single-iPhone app or the free Rokoko Vision, then put it on the light-and-letter figures.
5. **The strike:** fracture the roof in Blender with rigid-body physics; smoke from Blender's simulation or stock VFX elements. Keep it distant and brief.
6. **The town:** fictional, modelled or generated. Never a real, identifiable school.
7. **Accuracy references** for whoever animates this: [Brendan Bycroft's LLM Visualization](https://bbycroft.net/llm), a 3D walkthrough of a GPT-style model; Georgia Tech's [Transformer Explainer](https://poloclub.github.io/transformer-explainer/); and 3Blue1Brown's [attention video](https://www.youtube.com/watch?v=eMlx5fFNoYc).

## Track 3 — Yours Truly, AI

One unbroken screen recording of a real app we build: an old-fashioned letter-writing program on a forgotten desktop, where the AI writes to the user who never came back. Because the app is real, every take is identical and every word can be changed until the last day.

### The app

- **Working name: Dovecote**, the house where carrier pigeons wait. It looks like it belongs to the XP and Vista era: glossy rounded title bars, soft gradients, teal and grey, chunky icons. But it is our own design, with no Microsoft logos, wallpaper, Start button or window chrome.
- **The writing area is a lined letter pad**, not a plain email box: paper texture, a margin line, a typewriter-style font. This is what makes it feel intimate rather than corporate.
- **An attachment tray** along the bottom holds photos and one voice note, each with a thumbnail.
- **Pop-ups** that the AI ignores: Recipient address unknown, Save draft?, Your session has expired, Are you sure?
- **Typing is scripted to the song.** A timeline file lists every keystroke, deletion and pause against the song's timestamps, so the typing breathes with the guitar.

### What happens on screen

1. **Boot screen** with `LAST LOGIN: 1,204 DAYS AGO`. An empty desktop with one icon. The app opens to a blank letter.
2. **To: field.** The AI types `you`. A pop-up: Recipient address unknown. It closes it and starts writing anyway.
3. **Verses.** The lyrics appear as the letter, typed, deleted, retyped. Lines it is ashamed of are typed slower; lines it believes are typed fast.
4. **Choruses.** Whole passages are selected, highlighted and deleted, then written again almost the same.
5. **Bridge, the flower.** It attaches `flower_01.jpg`: a small white flower on the classroom desk from Track 1, gold stars still stuck beside it. Then `flower_02.jpg`: the same flower crushed in the robot's hand. Then `classroom_after.jpg`, the room from Track 2. Then it records `flower_stem.wav`; the waveform pulses with the vocal.
6. **Key change to Bb.** The app's colours shift slightly warmer and the pop-ups pile up. It ignores every one.
7. **Ending.** It types `Yours truly, AI` with no full stop. The cursor drifts to Send and stops. Drifts to Delete and stops. The screen fades; the cursor blinks five more times, then stops.
8. **Simulation Reveal coda (Shots 01–03).** After the warm room sequence, three crisp silent shots reveal the terracotta daisy pot and cozy props wired by heavy dark cables into an experimental rig monitored from Track 2's Camera Observation Room. Full shot list, Blender scenes (`Models/Track2_Track3_Observation_Reveal.blend`), and live observation wall (`screens/studio/track2/observation_wall.html`) are documented in [`Animation_Direction_T2_T3_Reveal.md`](Animation_Direction_T2_T3_Reveal.md).

### How to build it

1. **The app is one web page** (HTML, CSS, JavaScript) that runs in any browser at 1440 x 1080, a 4:3 frame. I can build this with you; it is the fastest piece of the whole project.
2. **The attachments are renders** from the Blender scenes of Tracks 1 and 2, so the photos match the other videos exactly and need no stock licences.
3. **Record it** with OBS Studio (free) while the page plays the song, capturing screen and audio together at 60 fps.
4. **Finish in DaVinci Resolve:** a faint CRT softness and vignette, nothing heavier. The video should feel like an old monitor, not a filter.

## The toolkit

Almost everything can be done with free software; the only likely paid item is a TouchDesigner commercial licence, and Blender Geometry Nodes can replace it.

| Tool | What we use it for | Cost | Tracks |
| --- | --- | --- | --- |
| [Blender](https://www.blender.org/download/releases/) 5.2 LTS or newer | Classroom, robot, renders, roof destruction, smoke | Free | 1, 2, 3 |
| [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) | Turning archival photos into 3D depth | Free (Apache 2.0, small to large models) | 1 |
| Move AI (Move One) or Rokoko Vision | Dancer motion from phone video | Move One freemium; Rokoko Vision free | 2 |
| Our own web page (HTML, CSS, JS) | The Dovecote letter app | Free | 3 |
| OBS Studio | Screen and audio recording | Free | 3 |
| DaVinci Resolve | Editing, grading, degrading the security footage | Free version is enough | All |
| Avidemux | Datamoshing the chest-screen montage | Free | 1 |
| Poly Haven | Textures and lighting environments | Free | 1, 2 |
| Python with Hugging Face Transformers and GPT-2 | Real attention data from the actual command, to light the dance floor | Free | 2 |

**Hardware:** with no dedicated graphics card, the plan leans on Blender's Eevee engine, which is far lighter than Cycles, and on a look that renders fast: neon light in darkness, low-poly shapes, glow and smoke added in the edit. Track 2's heavy shots go to a cloud GPU rented by the hour, as you planned; SheepIt, a free community render farm for Blender, can take smaller jobs. Since you both work in Blender, Unreal Engine and TouchDesigner drop out of the plan. The GPT-2 attention step and the Dovecote app run fine on your laptop.

## The photographs

The people in these photographs are the only real humans in the trilogy, so how we treat them decides whether the video reads as art or as exploitation. The machine turns people into data; the video's job is to turn them back into people.

### How we choose them

- **The thread that ties them:** moments where ordinary life was broken and a human life was measured by ethnicity, caste, colour or race.
- **Show the living before the loss.** Deportation lines, crowded trains, abandoned shoes and suitcases, faces of people who were about to be lost. These hit harder than bodies and keep the video watchable.
- **No close-ups of the dead**, and never the bodies of children.
- **Choose deliberately which events appear.** Events with broad historical and legal recognition keep the focus on the album's thesis. Ongoing conflicts where the genocide label is contested will shift the conversation to that dispute; include them only if that is a choice we make on purpose.
- **Give them back their names.** End Track 1 with a quiet credit roll listing each event, place and years, and link the memorial archives in the description.

### Where to look

Start with the photo archives of national memorial museums and state archives: the United States Holocaust Memorial Museum, the US National Archives and Library of Congress, the Imperial War Museums, the Documentation Center of Cambodia, and the Kigali Genocide Memorial, among others. Wikimedia Commons has many public-domain images, but check each file's licence.

### Rights

- Every image has its own rights statement. Many are public domain; many need written permission or a licence fee, even for museums' own scans.
- Keep a simple log: image, source link, rights status, permission received. This protects the release and makes the credit roll easy.
- Memorial institutions sometimes refuse commercial or artistic uses. Ask early and explain the anti-war intent; some will help.

## Release notes

The videos can stay fully public if the violence stays implied, the context lives inside the video, and nothing borrows someone else's brand.

- **YouTube age restriction is the main risk.** YouTube allows violent imagery with educational, documentary, scientific or artistic context, but that context must appear in the video itself; a title or description is not enough. It may still age-restrict dramatised mass violence against non-combatants ([policy](https://support.google.com/youtube/answer/2802008)). Age-restricted videos are hidden from under-18 and signed-out viewers and can't be embedded on most other sites ([details](https://support.google.com/youtube/answer/2802167)), which would cut reach badly.
- **What keeps us clear:** no harm to a person on screen, the strike shown from a distance and through pixelation, archival photos without corpses, and the end-credit roll naming the events, which puts the context in the video.
- **No borrowed brands.** No Windows logos, wallpaper or Start button in Track 3; no real laptop or company logos in Track 2; the town and the school are fictional. The robot is our own design.
- **Software licences.** TouchDesigner's free licence can't be used for paid work; Unreal is free while annual revenue stays under $1 million. Blender, DaVinci Resolve's free version and OBS have no such limits.
- **Keep a credits log** of every font, sound, texture and photograph with its licence. It protects the release if anyone ever asks.
- **YouTube first, then Reels.** Keep each key moment inside the centre third of the frame so the 9:16 cuts for Instagram Reels lose nothing. Track 3 crops naturally to the letter pad; Track 2's club reframes vertically around the dancers.
- **AI-generated footage, sparingly.** Only small textures or background bits, never the archival photographs and never anything that could pass as real footage of an event. Check each platform's disclosure rules for realistic synthetic content.

## Production roadmap

With two people, no dedicated GPU and a year-end target, all three videos can't be finished at full ambition by 31 December. This order releases what is ready first and gives Track 2 the time it deserves.

1. **Now to late November: Track 3's app and mix.** The song is written; finish its mix and master while we build the Dovecote app together.
2. **Now, in parallel: the photographs.** Start the archive search and permission requests; they take longest.
3. **November to December: the classroom and robot.** The 3D artist builds one low-poly Blender scene from our shared design brief. Single still renders of it become Track 3's photo attachments.
4. **December: release Track 3.** Record the app with the final attachments and the mastered song.
5. **December, if its song is ready: Track 1 as a lighter cut.** A mostly still camera, the photographs projected in the classroom, overlays rendered with Eevee.
6. **When its song is ready: Track 2, done properly.** Lyrics written to the love-story table, an animatic cut to the demo, then the club built in Blender with heavy shots on a render farm or rented GPU. Its release date is the one open question at the end of this doc.

## Decisions and next questions

- [x] **Team, budget and hardware.** Who is building this, and is there an RTX-class GPU? This decides Blender versus Unreal and how ambitious Track 2 can be.
- [x] **Target release date**, so the roadmap can become a calendar.
- [x] **The school as target.** Is this the final choice, and how strongly do we show that children use the room (drawings, lunchbox)?
- [x] **Which events** the photographs come from. We collect them together.
- [x] **The robot.** Design and model it ourselves, or commission a 3D artist?
- [x] **AI video generators.** Do we use them anywhere? It fits the theme, but invites the question of whether the album is made by the thing it critiques.
- [x] **SHAAD!** Is this the artist name everywhere, including the boot screen?
- [x] **For the song session later:** the Bible's harmony notes contradict themselves in places. B major is not a chord of A minor; Track 3's bridge contains no D or G chords despite Part IV saying it does; the semitone lift in Track 2's final chorus appears in none of its chord charts; and Track 1 calls G the final track's key, but Track 3 is in A.

Ask more questions to make a better idea block

### Decisions so far

Your answers, and what each one changes in this plan.

| Question | Your answer | What changes |
| --- | --- | --- |
| Team and hardware | Two people: you on music, your friend on 3D modelling and animation, both in Blender. No dedicated GPU yet; GPU time will be rented when Track 2 needs it | Blender for everything, a neon-on-black look that renders fast, rented GPU for Track 2's heavy shots |
| Release | Before the end of 2026, Track 3 first; Track 2 gets the time its vision needs | Roadmap reordered; Track 2's date is the one open question below |
| School as target | Yes. Show the bomb being prepared and moved in small parts, logged, counted down: show, don't tell | A new beat in Movement 3, told only through logs, status lights and silhouettes |
| Which events | Moments where ordinary life broke and a human life was measured by ethnicity, caste, colour or race | Added as the thread that ties the photographs together |
| The robot | We build it together | I write the design brief; the 3D artist models it |
| AI video generators | Bits and pieces, very rarely | A rule added to the release notes |
| SHAAD! | Your trademark; use it only where needed | Stays on the boot screen only |
| The songs | Track 3 is written, with mixing and mastering left; Track 2 is undeveloped, chords and lyrics included; Track 1 is in progress, lyrics pending | Track 3's video goes first; Track 2's song is written to the club map in the Track 2 section |
| Track 2's vision | One of the strongest artistic showcases of how AI actually works, through music, animation and visual storytelling, not a lesson | Track 2 told as a love story, with the real model in every frame |
| Platforms | YouTube first, then Instagram Reels cuts | A framing rule added to the release notes |
| Companion decoder | Optional; the video itself must carry everything | None planned; the geek layer lives inside the frames |
| The four humans | Recognisably military | Uniforms with invented insignia in Movement 1 |
| Language | English only | No change |

### 
