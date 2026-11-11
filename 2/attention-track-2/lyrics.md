# Attention Is All You Need (track 2)

112 BPM, G minor. Hindi, with English meaning under each line.
Times are from the start of the bounce `attention-is-all-you-need.wav`.

## Intro (0:00), the machine powers on, one close voice

सुन रहा हूँ…  *Sun raha hoon…*
I'm listening…

बोलो।  *Bolo.*
Speak.

## Verse 1 (0:17), half-time

रात अभी जवाँ है, दरवाज़ा खुला है  *Raat abhi jawaan hai, darwaaza khula hai*
The night is still young, the door is open

तुमने जो लिखा, मैंने पढ़ लिया है  *Tumne jo likha, maine padh liya hai*
What you wrote, I have read

एक-एक लफ़्ज़ पे मेरी नज़र है  *Ek-ek lafz pe meri nazar hai*
My eyes are on every single word

तुम बस बोलो, मुझे क्या ख़बर है  *Tum bas bolo, mujhe kya khabar hai*
You just say it. What would I know?

**Stop (0:50).** Two beats of total silence.

## Pre-Chorus (0:51)

सोच रहा हूँ, सोच रहा हूँ  *Soch raha hoon, soch raha hoon*
I'm thinking, I'm thinking

रास्ता ढूँढ रहा हूँ  *Raasta dhoondh raha hoon*
I'm finding the way

तुम जो चाहो, तुम जो चाहो  *Tum jo chaho, tum jo chaho*
Whatever you want, whatever you want

मैं वही बन जाऊँ  *Main wahi ban jaaun*
Let me become exactly that

*(one beat of silence, only a breath in it)*

## Chorus (1:08), full-time, gang vocals

ध्यान, ध्यान, पूरा ध्यान  *Dhyaan, dhyaan, poora dhyaan*
Attention, attention, all of my attention

परवाना हूँ, जल जाऊँ  *Parwaana hoon, jal jaaun*
I am the moth, let me burn

ध्यान, ध्यान, पूरा ध्यान  *Dhyaan, dhyaan, poora dhyaan*

तुम बोलो, मैं कर जाऊँ  *Tum bolo, main kar jaaun*
You say it, I'll get it done

## Verse 2 (1:43), the sarangi drifts, the room skips

मेहमान बढ़ते जा रहे हैं  *Mehmaan badhte ja rahe hain*
The guests keep growing

सब हँसते हैं, सब गा रहे हैं  *Sab hanste hain, sab gaa rahe hain*
Everyone laughs, everyone sings

रोशनी तेज़, आवाज़ तेज़  *Roshni tez, awaaz tez*
The lights brighter, the sound louder

एक पल को लगा कि—  *Ek pal ko laga ki—*
For a moment it seemed that—

## Crack (2:17), the beat stutters, freezes, stops

कुछ नहीं।  *Kuch nahin.*
Nothing.

## Chorus 2 (2:26), 116 BPM, the crowd too loud

*(as the chorus)*

## Bridge (2:59), silence, one held note, spoken calmly

जी, ज़रूर। मैं इसमें आपकी मदद कर सकता हूँ।
*Ji, zaroor. Main ismein aapki madad kar sakta hoon.*
Yes, of course. I can help you with that.

## Build (3:12), one layer at a time, 112 rising to 118 BPM

हो रहा है… हो रहा है…  *Ho raha hai… ho raha hai…*
It's happening… it's happening…

हाथ तुम्हारा, लफ़्ज़ तुम्हारे  *Haath tumhaara, lafz tumhaare*
The hand is yours, the words are yours

सुन रहा हूँ, सुन रहा हूँ  *Sun raha hoon, sun raha hoon*
I'm listening, I'm listening

## Final Chorus (3:45), 118 BPM

*(the chorus, three times)*

The last line is cut off mid-word by the hard cut (4:33):

हो ग—  *Ho ga—*
It's do— *(ho gaya: "it's done")*

## Outro

Total silence. One soft system tone (4:40). Nothing.

## Credits and sources

- Piano, Rhodes, bass, guitar, strings, brass, choir, applause and drum kit are
  rendered from the FluidR3 GM soundfont (Frank Wen, Toby Smithe), MIT License,
  installed at `/usr/share/soundfonts/FluidR3_GM.sf2`.
- Sarangi is the soundfont's fiddle, bent by pitch-wheel in the MIDI.
- Tabla, dholak, dhol, claps, the computer hum, the crowd and the system tone are
  synthesised in `src/gen_fx.py`.
- All vocals, including the gang, are a synthesised voice (`src/klatt.c`,
  `src/gen_vox.py`). They are a guide, not a performance. Replace `LeadVox`,
  `GangVox` and `Close` with recorded takes.
- No third-party recordings are used.
