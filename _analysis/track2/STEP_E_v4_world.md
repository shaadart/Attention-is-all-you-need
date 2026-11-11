# Track 2, v4: the world, the wheel tune, the automation

Snapshot: `2/Track2_Ardour/AIAYN_Track2_v4.ardour` (built from v3 by `_analysis/track2/tools/v4_snapshot.py`).
v3 and every earlier session are untouched. To undo, open v3. Nothing was exported.

## The world

A travelling fair set up for one night on a primary-school playground, at the edge of a small town, an hour after rain.

- **Place.** Wet ground, tarpaulins, strings of bulbs. The classroom from Track 1 is the dark building behind the stalls.
- **Air.** Warm, humid, still. Sound carries far and comes back soft off the school wall.
- **People.** Families, children up too late, a boy winning at the ring toss. Nobody is thinking about anything.
- **What each sound is.** The drone is the diesel generator. The chip arp and game FX are the arcade cabinets.
  The toy piano and music box are the prize stall. The sitar is the one musician the fair hired. The crowd is the crowd.
- **The lift is the giant wheel.** Twelve floors are twelve cars going up. Bar 57 is the top: the wheel stops,
  the fair is small and far below, and for one bar there is only wind. Then it comes down into the last chorus.
- **Why this place.** It is the happiest picture the song can hold, and it stands on the target.

## The tension section: bars 45 to 56 (the lift)

New lead: the music box (bells). Before this it played nine quiet notes in the whole song, so here it is a new voice.

- **The tune** is the shape you sang in your takes: 5 6 5 4 3 4. It always stops on the 4th, a note outside the chord.
- **It never resolves. The building does.** The 4th of one floor is the major 3rd of the next floor.
  Each bar the harmony rises a semitone and makes the hanging note right, and the tune hangs a new one.
- **Floors 1 to 4:** the tune grows: 1 note, 3 notes, 5 notes, all 6.
- **Floors 5 to 8** (drums small, choir in front): only the pivot note, then the tune comes back at half speed.
- **Floors 9 to 12:** eighths, then 3 against 4, then sixteenths, then one note struck faster and faster. Beat 4 of floor 12 is left to the snare.
- **Sitar** adds jhala (fast drone strokes on the root) on floors 11 and 12 only.
- **Release:** bar 57 is nearly silent (existing parts), and bar 59 gets the largest cheer of the song.

## Automation written

| Where | What | Why |
| --- | --- | --- |
| Crowd Bus fader (the cheers) | Each cheer rises fast and dies slowly, each a different size. One long rise over floors 9 to 12, a drop to almost nothing at bar 57, the biggest at bar 59, a fade to nothing through the slide | A real crowd breathes; the top of the wheel is far from it |
| 14 Music Box fader | -20 dB before the lift, -12 dB at floor 1, -8 dB at floor 12, back down at bar 57 | Lets the new lead speak without touching bar 3 |
| 14 Music Box pan | Sways left and right, a little wider on every floor, centred at bar 57 | The car swings more as it climbs |
| 05 Pad fader | Dips in the softmax bars 27 to 28; swells through the lift | The room empties, then fills |
| 08 Robot Choir fader | Leans in over floors 5 to 8 | Those four floors are the choir's |
| 11 Lead Synth fader | +2 dB from bar 59 | The last chorus is the lead's |

All are fader or pan curves in Play mode. Switch a lane to Manual in Ardour to bypass it.

## Not done, and why

- **Nobody has heard v4.** Headless export does not render this session, so no mix or master setting was changed.
  EQ, compression, saturation, reverb depth and limiter decisions need a bounce or a listen from the Ardour window.
- **The cheers are still an empty track.** `24 CROWD` has no audio; `09 Crowd trigger` is muted beeps. The automation shapes whatever is recorded there.
- **No field recordings were added.** To record: a generator or fridge hum, rain dripping off a roof, a real small crowd, a bicycle bell.
- **Filter, reverb and delay automation** were left out: they cannot be judged without hearing them.
- **Check first when opening:** the bells read as the lead in bars 45 to 56; the sitar strokes on floors 11 and 12 do not machine-gun;
  the music box sampler plays up to C7 (floor 12).
