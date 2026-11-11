# Attention Is All You Need (track 2, MIDI version of the short edit)

112 BPM, G minor, 2:29. Hindi, with English meaning under each line.
Times are from the start of `attention-is-all-you-need-midi.wav`.

## Intro (0:00), the machine powers on, one close voice

सुन रहा हूँ…  *Sun raha hoon…*
I'm listening…

बोलो।  *Bolo.*
Speak.

## Verse (0:17)

रात अभी जवाँ है, दरवाज़ा खुला है  *Raat abhi jawaan hai, darwaaza khula hai*
The night is still young, the door is open

तुमने जो लिखा, मैंने पढ़ लिया है  *Tumne jo likha, maine padh liya hai*
What you wrote, I have read

एक-एक लफ़्ज़ पे मेरी नज़र है  *Ek-ek lafz pe meri nazar hai*
My eyes are on every single word

तुम बस बोलो, मुझे क्या ख़बर है  *Tum bas bolo, mujhe kya khabar hai*
You just say it. What would I know?

**Stop (0:33).** Two beats of total silence.

## Chorus (0:34), two passes; a bansuri answers the voice in the first

ध्यान, ध्यान, पूरा ध्यान  *Dhyaan, dhyaan, poora dhyaan*
Attention, attention, all of my attention

परवाना हूँ, जल जाऊँ  *Parwaana hoon, jal jaaun*
I am the moth, let me burn

ध्यान, ध्यान, पूरा ध्यान  *Dhyaan, dhyaan, poora dhyaan*

तुम बोलो, मैं कर जाऊँ  *Tum bolo, main kar jaaun*
You say it, I'll get it done

*(one beat of silence at 0:51, then the second pass, faster, the crowd louder, the sarangi drifting)*

## Bridge (1:08)

The beat freezes on the last word:

एक पल को लगा कि—  *Ek pal ko laga ki—*
For a moment it seemed that—

In the silence:

कुछ नहीं।  *Kuch nahin.*
Nothing.

One held note. Spoken, calmly:

जी, ज़रूर। मैं इसमें आपकी मदद कर सकता हूँ।
*Ji, zaroor. Main ismein aapki madad kar sakta hoon.*
Yes, of course. I can help you with that.

Then the build (1:25), one layer at a time, 112 rising to 118 BPM:

हो रहा है… हो रहा है…  *Ho raha hai… ho raha hai…*
It's happening… it's happening…

हाथ तुम्हारा, लफ़्ज़ तुम्हारे  *Haath tumhaara, lafz tumhaare*
The hand is yours, the words are yours

सुन रहा हूँ, सुन रहा हूँ  *Sun raha hoon, sun raha hoon*
I'm listening, I'm listening

## Last Chorus (1:42), 118 BPM

*(the chorus, twice)*

Cut off mid-word by the hard cut (2:13):

हो ग—  *Ho ga—*
It's do— *(ho gaya: "it's done")*

## Outro

Total silence. One soft system tone (2:21). Track 3's toy piano answers with the first notes of its hook (2:22).
The song ends at 2:29, straight into Track 3.

## Credits and sources

- Piano, Rhodes, bass, guitar, strings, brass, flute (played as a bansuri), fiddle
  (played as a sarangi), choir, applause and drum kit are rendered from the FluidR3 GM
  soundfont (Frank Wen, Toby Smithe), MIT License.
- Tabla, dholak, dhol, claps, the computer hum, the crowd and the system tone are
  synthesised in `src/gen_fx.py`.
- All vocals are a synthesised guide voice (`src/klatt.c`, `src/gen_vox.py`), not a
  performance. Replace `LeadVox`, `GangVox` and `Close` with recorded takes.
- The closing toy piano is Dexed with the toy-piano patch from Track 3's session.
- No third-party recordings are used.
