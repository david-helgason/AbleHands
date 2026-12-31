# Ableton Live: the orchestral sounds, measured

The long version behind [LEARNINGS.md](../LEARNINGS.md). It needs Live Suite's orchestral packs and the Spitfire quartet racks. Seen on Live 12.4.17
on one Mac, December 2026. What each seat plays now, with its fader, place and knobs, is in the seat plan,
[`examples/orchestra-seats.json`](../examples/orchestra-seats.json); this page says why, and what else there is.

- [Two kinds of rack](#two-kinds-of-rack)
- [Section and solo racks: strings, brass, woodwinds](#section-and-solo-racks-strings-brass-woodwinds)
- [Quartet racks](#quartet-racks)
- [Playing styles while notes play](#playing-styles-while-notes-play)
- [Other sounds](#other-sounds)
- [Stage and hall](#stage-and-hall)
- [How it was measured](#how-it-was-measured)

## Two kinds of rack

| | Section and solo racks (Orchestral Strings, Brass, Woodwinds) | Quartet racks (Spitfire String and Brass Quartet) |
|---|---|---|
| Style | knob "Articulation", switches | knob "Technique", crossfades: between two places both sound |
| Loudness | follows note velocity | follows the knob "Dynamics"; velocity does nothing on the long racks |
| Short styles | in the same rack | in a rack of their own |
| Sounds like | a section, or one player | four players |

Both have the knob **"Volume"**, a plain gain, free for swells inside a note because the seat plan balances with the track faders:

| Volume | 127 | 108 | 96 | 64 | 32 | 0 |
|---|---|---|---|---|---|---|
| Quartets (horn and violin alike) | +6 dB | 0 dB | -4 | -14 | -28 | silence |
| Section horn | +5 dB | 0 dB | -5 | -15 | -29 | |

Move it by 2 or less at a time (0.6 dB). Steps of about 1.5 dB, eight a second, were heard as stairs with faint clicks on the horn; the
violin's vibrato hid them.

## Section and solo racks: strings, brass, woodwinds

**Places of "Articulation"**

| Rack | Places |
|---|---|
| Violin, Viola, Cello, Double Bass Section | 0-41 legato, 42-84 staccato, 85-127 pizzicato |
| Horn, Trumpet, Trombone Section | 0-31 legato, 32-63 muted legato, 64-95 sforzando, 96-127 staccato |
| C Tuba Solo | 0-41 legato, 42-84 sforzando (a short falling note), 85-127 staccato |
| Flute, Oboe, Clarinet, Bassoon Solo | 0-31 legato with vibrato, 32-63 legato, 64-95 trill (half step), 96-127 staccato |

- A freshly loaded rack stands at 0, which on the clarinet is vibrato. The seat plan names a resting place for each seat, and `live-seats` puts the rack there.
- The strings have no tremolo, sul tasto, flautando, sul ponticello or spiccato. For those the quartet racks stand on further tracks.
  Only "Strings Ensemble" has a tremolo (legato, tremolo, staccato, pizzicato).
- French Horn, Trumpet and Bass Trombone Solo have legato and staccato only. The woodwind Section racks have the two legatos only.
- Other knobs: Color (a filter, 127 is open), Motion, Motion Speed, Legato Attack, Release, Width. There is no "Dynamics": moves to it are left
  out and named under `knobs_not_there`.

**Loudness by velocity**, peak dBFS of one note:

| Velocity | 20 | 50 | 80 | 110 | 127 | Fader |
|---|---|---|---|---|---|---|
| Violins, legato | -28 | -21 | -16 | -10 | -7 | |
| Horns, legato | -31 | -27 | -20 | -13 | -3 | +6 dB |
| Timpani (half-second peaks) | -46 | -41 | -27 | -20 | -17 | 0.7 |

A trumpet section reached 0 dBFS at velocity 127 with the fader at +6 dB. Loud keys (110 and up) come out 6 to 12 dB above the quartets.
The seat plan lists these sounds under `velocity_sounds`, for the program that writes the notes.

**Ranges of the woodwind solos:** Flute up to key 100 (103 silent), Oboe up to 91 (93 silent), Clarinet 48 to 91 (47 and 92 silent), Bassoon up to 76 (77 silent).

## Quartet racks

**Places of "Technique"**, where one style is purest. Read from the racks themselves: inside each sits a second rack with one chain per style, and the
knob moves the chains' volumes.

| Rack | Places |
|---|---|
| Long All-in-one, String Quartet | 2 super sul tasto, 32 flautando, 64 normal, 96 sul ponticello (some tremolo in it), 127 tremolo (some sul ponticello left) |
| Long All-in-one, Brass Quartet | 2 air, 32 hollow, 64 normal, 96 vibrato, 127 pitch bend and flutter-tongue together |
| Short All-in-one, String Quartet | 0 short sul tasto, 51 staccato, 77 spiccato, 119 to 127 pizzicato |
| Short All-in-one, Brass Quartet | 6 soft, 64 staccato, 127 staccatissimo |

- The strings at 0 are about 20 dB quieter than at 64, and a brass seat left at 0 is easily lost. The plan rests at 64, with Dynamics at 127.
- The long string rack holds five stored variations that set Technique to 6, 32, 64, 96 and 127 (`"variation"` 0 to 4 in the `macro` question).
- **The rack picks the instrument by pitch,** not by seat: a trumpet at B flat 4 was heard as a horn.
- The packs also hold a rack for each single style ("Long Tremolo - String Quartet") and MPE racks.
- Other knobs: Reverb Level, Reverb Time, Attack, Release Level, Tone.

**Loudness by "Dynamics"**, long racks, peak dBFS of one held note, with the tone changing too:

| Dynamics | 0 | 32 | 64 | 96 | 127 |
|---|---|---|---|---|---|
| Horn | -28 | -26 | -23 | -19 | -16 |
| Violin | -35 | -32 | -28 | -27 | -24 |

Velocity 20 to 127, controller 1 and controller 11 change nothing. The short racks do follow velocity (knob "Velocity Sens.").
So whoever writes the notes also sends the loudness as moves of that knob. A move 0.12 s before the note was early enough.

**From a MIDI keyboard:** the script maps controller 1 to "Dynamics" and controller 16 to "Technique" on each quartet seat's channel, and builds the
map again when seats or sounds change (the `remap` question lists it). Live accepted the map. **Not tried with real controllers:** Live sends
them to the script only from the port chosen as its Input in Settings > Link, Tempo & MIDI. Until then send
`{"ask": "knobs", "set": [["Violins I", "Dynamics", 90]]}`.
Other knobs, of any one device, are tied to controllers with the `tie` question (LEARNINGS.md, "Knobs that a hand turns").

## Playing styles while notes play

`live-style SEAT STYLE` switches a seat, in about a tenth of a second (without STYLE it lists them); "normal" goes back.

- **A style in the seat's own rack** is a turn of the knob.
- **A style in another rack** has a track of its own ("Violins I short", "Violins I quartet"), made when first needed, on the seat's port and channel, in its
  place, with the fader the seat plan's style table gives. It is muted until its style is asked for, and the seat is muted then, so nothing sounds twice.
- **Send the switch between notes.** A note that sounds while its track is muted is cut.
- `render` puts notes in such a style on that track, unmutes the tracks it has notes for, and mutes them again. Every knob it moved goes back.
- Checked over a MIDI port, recorded silently: violin normal, pizzicato, tremolo; horn long, staccato. Each was heard from the moment of its switch.

## Other sounds

- **Harp Concert,** peak dBFS at velocity 20 / 50 / 80 / 110 / 127, fader at 0 dB: -33, -28, -24, -21, -18.
- **Live's own flutes** (Flute Mellow -22 to -12; Hard, Basic and Double within 4 dB at any velocity) and Warm Analog Pad (within 4 dB) are 8 to 12 dB
  louder than a quartet seat at full Dynamics.
- **Orchestral Mallets:** Timpani (one style), Glockenspiel (plastic hits, brass hits, brass rolls), Xylophone (hits, rolls), Marimba (cloth hits, rubber
  hits, rubber rolls), Vibraphone, Tubular Bells, Crotales, Suspended Cymbal (hits, rolls). Those with several styles have "Articulation".
- **Orchestral Woodwinds** also has Alto Flute, Piccolo, English Horn, Eb Clarinet, Bass Clarinet and Contra Bassoon.
- 18 tracks of these took 5 % of the processor on average.

## Stage and hall

- `"pan"` in the seat plan goes from -1 (left) to 1 (right). A seat's further tracks take its place.
- The hall is Live's Reverb on the track "Mix". As it comes it lasts 1.2 s at 55 % wet, with an input filter around 830 Hz that keeps most of an
  orchestra out: heard as "bone-dry". The plan has 3 s, 40 % wet, filter off.
- `{"ask": "device", "track": "Mix", "device": "Reverb", "set": {"Dry/Wet": 0.4}}` sets and lists any device's knobs. The values are Live's own
  between each knob's lowest and highest, and the answer says what Live displays, so a wanted value is found by trying:

| Knob | Value | Live shows |
|---|---|---|
| Decay Time | 0.44 | 2.46 s |
| Decay Time | 0.475 | 3.00 s |
| Predelay | 0.6 | 20.8 ms |
| Density | 3 | High |

## How it was measured

- Levels are peaks of one note rendered to a file. The seats' faders were set by them and by ear, and have been changed since: the plan counts.
- What a style sounds like was described by a listening program, loosely, and mostly heard by nobody. Which style a place gives was read from the
  racks (quartets) or checked by a render (woodwinds: 16 and 31 vibrato, 32 to 63 none, 64 to 95 trill, 96 and 112 short).
