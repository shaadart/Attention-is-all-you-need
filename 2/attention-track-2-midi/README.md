# Attention Is All You Need (track 2), MIDI version

This is the short edit, rebuilt so the pitched parts are MIDI you can edit.
The bounce `attention-is-all-you-need-midi.wav` matches the short edit's mix.
Every section is within 0.25 dB in level and within 0.9 dB in each frequency band.
The silences, the crack, the hard cut and the system tone are the same.
The short edit itself (`../attention-track-2-short`) was not changed.

Open `attention-is-all-you-need-midi.scraft` in SoundCraft.

## Which tracks are MIDI and which are audio

MIDI (each plays an SFZ instrument in sfizz):
Bass, Rhodes, Piano, Guitar Clean, Guitar Mutes, Strings, Trumpet, Tenor, Trombone, Sarangi, Bansuri, Choir.

Audio, unchanged from the short edit:
Kick, Snare, Hats, Tabla, Dhol, Claps, LeadVox, Close (breaths and "kuch nahin"), GangVox, Crowd, Applause, Hum, Tone.

Also:

- **Crack Print** (audio) plays only during the crack and the five small glitches in the second chorus pass.
  The MIDI tracks drop out for exactly those moments.
- **Track 3 Toy Piano** (MIDI, Dexed) plays after the system tone. It uses the toy-piano patch from Track 3
  (`test.ardour`) and the first four notes of that track's toy-piano hook, at Track 3's 128 BPM.
  The song ends on its tail, so Track 3 can start straight after.

## If a MIDI track is silent

SoundCraft stores every parameter of a hosted plug-in when you pick it as a track's instrument. sfizz, Surge XT,
Dexed and other JUCE plug-ins expose MIDI controllers as parameters, which get stored at 0. The engine then sends
volume (CC7) and expression (CC11) = 0 to the plug-in, and it goes quiet.

This session has those stored values cleared. If a track goes silent after you change its instrument:

1. Save, then close SoundCraft.
2. Run `python3 src/fix_params.py attention-is-all-you-need-midi.scraft` from this folder.
3. Reopen the session.

Or avoid it: make a new instrument track with the plug-in picked when you create it, move the clip onto it, and set its
output to the same bus as the old track (`Inst` for most parts, `Gtr` for the two guitar tracks).

## Things to keep when you edit

- The **trim** on each MIDI track matches that sfizz instrument to the level the original soundfont gave the same notes.
  Leave it as it is.
- The **volume automation** on each MIDI track makes the stops, the crack and the hard cut silent.
  If you move a stop, move its points too.
- The tempo map has one tempo per beat. It follows the band's real, slightly drifting tempo (112, rising to 115 in the
  second chorus pass, 112 to 118 through the build, 118 in the last chorus). Notes sit in the right bar and beat and keep
  their human timing.

## If you change notes inside the crack (bars 33 to 34) or at the glitches

The Crack Print is a stutter of what the instruments played there. To make a new one:

1. Bounce the instrument bus: File > Bounce Mix with source `Inst` (or `file.bounce_mix {"path": ".../inst_bus.wav", "source": "Inst"}`).
2. Save it as `tmp/inst_bus.wav` in this folder and run `python3 src/make_print.py` from this folder's `src`.
   It writes `stems/CrackPrint.wav` with the same edits as before.
3. Re-import that file on the Crack Print track.

## Using the parts in another DAW (for example Ardour)

- `midi/attention-is-all-you-need-band.mid` has every part as its own track, plus the tempo map and section markers.
  `midi/parts/` has each part on its own.
- Load each part's instrument in sfizz from `sfz/<instrument>/<instrument>.sfz`.
- To match the levels, use these trims (dB): Bass +0.65, Rhodes −3.84, Piano −4.09, Guitar Clean and Guitar Mutes −0.89,
  Strings −3.92, Trumpet +0.21, Tenor −3.67, Trombone +0.47, Sarangi −7.47, Bansuri −3.64, Choir −4.30.
- Strings, Sarangi and Bansuri follow CC11 (their swells). The other instruments ignore it.

## Sources and licences

- The SFZ instruments are converted from the FluidR3 GM soundfont (Frank Wen, Toby Smithe), MIT License.
  The samples are the soundfont's own.
- The toy-piano patch comes from Track 3's own session.
- `src/` holds the scripts that made everything. `src/sf2sfz.py` is the converter.
  `src/validate.py` compares each sfizz part with the original render.
