# Ableton Live: The orchestral sounds measured here: playing styles, loudness, knobs, stage layout (needs Live Suite's orchestral packs and the Spitfire quartet racks)

Part of the Ableton Live skill (`../SKILL.md`). Paths are as in that file.

## Playing styles on the Spitfire quartet racks (2026-12-22)

"Long All-in-one - String Quartet" and "... Brass Quartet" are racks with knobs "Dynamics",
"Technique", "Reverb Level", "Reverb Time", "Attack", "Release Level", "Tone", "Volume" (each 0 to
127). The script turns them: `{"ask": "macro", "track": "Violins I", "name": "Technique", "value": 64}`
(without name: lists the knobs). The String Quartet rack also holds five stored
variations that set Technique to 6, 32, 64, 96 and 127 and nothing else seen (`"variation": 0` to
`4`, script version 40; the brass rack not looked at). The same four notes rendered at five Technique positions, as the
listening tool described them (loose descriptions, not measurements, nobody has listened):
0 soft airy tremolo, perhaps sul ponticello; 32 flautando or sul tasto, breathy; 64 normal bowing
with vibrato; 96 normal bowing, short notes crisper; 127 bowed tremolo. So the knob runs through
the pack's long styles (its single presets are Flautando, Normale, Sul Pont, Super Sul Tasto,
Tremolo); which exact position is which is not settled. Loudness changes with it (0 is about 20 dB
quieter than 64). Dynamics 20 / 70 / 127 gave about −42 / −38 / −33 dB on the same note.
Short styles are their own rack, "Short All-in-one - ..." (Pizzicato, Spiccato, Staccato, Sul
Tasto for strings; Soft, Staccatissimo, Staccato for brass): not on a seat yet.
Not built yet: switching from the sending app while it plays. Two ways are open: the app asks the
script (about a tenth of a second late at worst, since Live calls the script ten times a second),
or the script listens to the app's MIDI port and turns controller moves into knob turns.

What the Technique knob really does (read from the racks themselves, 2026-12-22: inside each
all-in-one rack sits a second rack with one chain per style, and the knob crossfades the chains'
volumes, so positions between two styles play both at once). Purest positions:

| rack | positions |
|---|---|
| Long All-in-one - String Quartet | 2 super sul tasto, 32 flautando, 64 normal, 96 sul ponticello (tremolo already mixed in), 127 tremolo (some sul ponticello left) |
| Long All-in-one - Brass Quartet | 2 air, 32 hollow, 64 normal, 96 vibrato, 127 pitch bend and flutter-tongue together |
| Short All-in-one - String Quartet | 0 short sul tasto, 51 staccato, 77 spiccato, 119 to 127 pizzicato |
| Short All-in-one - Brass Quartet | 6 soft, 64 staccato, 127 staccatissimo |

The packs also hold one rack per style ("Long Tremolo - String Quartet", "Short Pizzicato - ...")
and MPE racks. How it was read: an `explore` ask listing `device.chains[0].devices` (the inner
rack) and each inner chain's `mixer_device.volume` while the knob was stepped from 0 to 127.

Short notes: a seat holds one rack, so a render puts notes with a short style on a second track
named after the seat with " short" added ("Violins I short"), made when first needed by the
`companion` ask: no MIDI input (it never doubles what is played live), the seat's fader, the
Short rack. Checked: violin groups Pizzicato, Spiccato, Staccato were told apart by the listening
tool; a passage mixing Sustain, Tremolo and short styles on violin, horn and cello rendered in order.

Styles while playing live: `ableton/live-style SEAT STYLE` (without STYLE: lists them). A long
style turns the seat's knob; a short one makes sure the second track listens on the seat's port
and channel, sets its knob, unmutes it and mutes the seat; "normal" goes back. One `style` ask,
about a tenth of a second. A second track is muted when made, so it never doubles its seat; a
render unmutes the tracks it has notes for and mutes the second tracks again afterwards. `state`
reports `mute`. Checked with notes arriving over a stand-in MIDI port and recorded silently
(the `record` ask): violin normal, then pizzicato, then tremolo, horn long then staccato, each
heard from the moment of its switch, no doubling. The switch lands between notes only if it is
sent between notes: a note that sounds while its track is muted is cut.

The Brass Quartet rack's Technique, same test on one held note (listening tool, loose): 0 soft and
hollow (the quietest), 32 warm, 64 bright and plain, 96 bold with some vibrato, 127 flutter-tongue
with a swell. A brass seat left at 0 is easily lost in a full texture: the orchestra plan sets Technique
64 and Dynamics 127 on every quartet seat (`"knobs"`), and lists these positions under `"styles"`.
A trumpet seat at B flat 4 was heard as a horn: the rack chooses the instrument by pitch, not by seat.

## Loudness on the quartet racks: the Dynamics knob, not velocity

Measured 2026-12-22 on one held note, Long All-in-one racks: velocity 20 to 127 changes nothing
(violin and horn the same level throughout), and neither does the mod wheel (controller 1) nor
controller 11 sent over MIDI. Only the knob "Dynamics" does: 0 / 32 / 64 / 96 / 127 gave peaks of
about −28 / −26 / −23 / −19 / −16 dBFS on the horn and −35 / −32 / −28 / −27 / −24 on the violin
(about 12 dB, with the tone changing too). The Short racks do follow velocity (knob "Velocity
Sens.").

The other seats' sounds, peak dBFS of one note at velocity 20 / 50 / 80 / 110 / 127, fader at
0 dB: Flute Mellow −22 −19 −16 −13 −12; Harp Concert −33 −28 −24 −21 −18; Drift (timpani
stand-in) −19 to −15; Flute Hard, Flute Basic, Flute Double and Warm Analog Pad within 4 dB
whatever the velocity. They are 8 to 12 dB louder than a quartet seat at full Dynamics (−24), so
the seat plan sets their faders to 0.7 (−6 dB). Live's load with 18 tracks: 5 % average.

So `ableton/render` turns each long note's velocity into the seat's Dynamics knob a little
before the note (the loudest note of a chord counts; `--plain-velocity` turns this off).
Knob moves that fall together travel in one `knobs` ask.

For live playing the script holds a controller map (`build_midi_map`, `Live.MidiMap.map_midi_cc`):
on each seat's own MIDI channel, controller 1 turns the seat's "Dynamics" and controller 16 its
"Technique". Live accepted the map for all nine quartet seats (`remap` ask lists it); the script
remembers each seat's channel while its port is away and builds the map again by itself when
seats or sounds change. **Not yet tried with real controllers:** Live sends controllers to a
script only from the port chosen as that control surface's Input (Settings > Link, Tempo & MIDI,
the "Input" pop-up in the AbleHands row), and choosing it needs the screen. Until then whoever
plays sends `{"ask": "knobs", "set": [["Violins I", "Dynamics", 90]]}`.

## Stage layout and hall

The orchestra plan (`ableton/examples/orchestra-seats.json`) gives each seat a place (`"pan"`, −1 left to 1 right: violins I −0.5, violins II
−0.25, violas 0.2, cellos 0.4, basses 0.55, harp −0.45, horn −0.3, other brass right of centre,
woodwinds near the centre) and the Mix track's Reverb its knobs. Asks: `pan`, and `device`
(`{"ask": "device", "track": "Mix", "device": "Reverb", "set": {"Dry/Wet": 0.4}}` sets and lists
any device's knobs; values are Live's own numbers between each knob's min and max, and the answer
gives what Live displays, so a wanted "3.00 s" is found by trying: Decay Time 0.44 → 2.46 s,
0.475 → 3.00 s; Predelay 0.6 → 20.8 ms; Density 3 → High).
Live's Reverb as it comes: 1.2 s decay, 55 % wet, and an input filter around 830 Hz that keeps
most of the orchestra out of it. The listening tool called that "bone-dry", and still "too
little" at 3 s and 45 % wet with the filter off; the plan stands at 3 s, 40 %, filter off, until
a person has listened. A second track for short notes takes its seat's place.

## The racks' Volume knob (for swells)

"Volume" on the quartet racks is a plain gain: 108 is 0.0 dB (where it stands), 127 is +6 dB,
96 about −4, 64 about −14, 32 about −28, 0 silence (violin and horn alike, one held note).
The seat plan balances with the track faders, so this knob is free for swells inside a note.
Stepped 8 times a second: about 1.5 dB a step was heard as stair-steps with faint clicks on the
horn (smooth on the violin, whose vibrato hides it); keep a step at 2 knob units (0.6 dB) or
less. A render puts every knob it moved back where it stood.

## Orchestral Brass (the pack's own racks)

The brass seats play "French Horn Section", "Trumpet Section", "Trombone Section" and "C Tuba Solo"
(Live 12.4.17, measured 2026-12-22). They differ from the Spitfire quartet racks:

- One knob, "Articulation", picks the style by switching (no crossfade, so no second track): on the
  sections 0-31 legato, 32-63 muted legato, 64-95 sforzando, 96-127 staccato; on the tuba 0-41 legato,
  42-84 sforzando (a short falling note), 85-127 staccato. The seat plan's style table carries
  `"knob": "Articulation"`; the `style` ask takes `knob` (default "Technique").
- Loudness follows note velocity (horn legato: velocity 20/50/80/110/127 gives about -31/-27/-20/-13/-3
  dBFS at fader +6 dB), so the seat plan lists the sound under `"velocity_sounds"`, the seat's `"knobs"` name no Dynamics, and render leaves velocity alone.
  There is no "Dynamics" knob: moves to it are left out and named under "knobs_not_there". "Volume"
  is a plain gain like the quartets' (measured on the horn: 108 = 0 dB, 127 = +5, 96 = -5, 64 = -15,
  32 = -29 dB), good for swells within a held note.
- They are loud: at velocity 127 a trumpet section reached 0 dBFS with the fader at +6 dB. The plan's
  faders are 1.0 (horn, +6 dB, the fader's top), 0.65 (trumpet), 0.72 (trombone), 0.85 (tuba): with them a key at
  velocity 50 gives about -25 to -30 dBFS on each, near the quartet brass at Dynamics 50; loud keys
  (velocity 110 and up) come out 6 to 12 dB hotter than the quartet did.
- Other knobs: Color (a filter, 127 = open), Motion and Motion Speed, Legato Attack and Release, Width.
- The pack has solo versions too (French Horn Solo, Trumpet Solo, Bass Trombone Solo: legato and
  staccato only).
- render looks for silent seats also while knob moves come close together (before 2026-12-22 it only
  looked in pauses of 1.5 s and could name a sounding seat as silent).

## Orchestral Strings (the pack's section racks)

"Violin Section", "Viola Section", "Cello Section", "Double Bass Section" (and Solo versions, and
"Strings Ensemble", the only one with Tremolo) are built like the brass racks: knob "Articulation"
0-41 legato, 42-84 staccato, 85-127 pizzicato; loudness by velocity (violins: velocity
20/50/80/110/127 gives about -28/-21/-16/-10/-7 dBFS); no Dynamics knob; the same other knobs.
They sound like sections where the Spitfire quartet racks sound like four players, but have no
tremolo, sul tasto, flautando, sul ponticello or spiccato. The seat plan still uses the quartets
for strings (2026-12-22): which is wanted is the user's choice.

The real "Timpani" follows velocity steeply: velocity 20/50/80/110/127 gave about -46/-41/-27/-20/-17
dBFS (half-second peaks, fader 0.7); the plan's fader is 0.85 since.

## Other sounds from the packs, for whoever picks sounds

Not used by the seat plan; found while looking. Orchestral Mallets: Glockenspiel (Plastic Hits,
Brass Hits, Brass Rolls), Xylophone (Hits, Rolls), Marimba (Cloth Hits, Rubber Hits, Rubber Rolls),
Vibraphone, Tubular Bells, Crotales, Timpani (one style): the ones with several styles have the
"Articulation" knob. Orchestral Strings: "Strings Ensemble" has Legato, Tremolo, Staccato,
Pizzicato. `ableton/examples/orchestra-seats-sections.json` is the seat plan with the five string seats on the
section racks, for `ableton/live-seats FILE` or `ableton/render --seats FILE`.

## Orchestral Woodwinds (2026-12-22)

The pack installed itself after `hands download-pack` resumed it (4.7 GB file). The woodwind seats
play "Concert Flute Solo", "Oboe Solo", "Bb Clarinet Solo", "Bassoon Solo" (Musicologist's choice).
The Solo racks have four chains on the knob "Articulation": 0-31 Legato Vibrato, 32-63 Legato,
64-95 Trills (half step), 96-127 Staccato (checked on the flute by a render: positions 16, 31
vibrato; 32, 48, 63 none; 64, 80, 95 trill; 96, 112 short). They have the same other knobs as the
brass racks, "Volume" included (108 = 0 dB). The Section racks hold Legato and Legato Vibrato only.
Also in the pack: Alto Flute, Piccolo, English Horn, Eb Clarinet, Bass Clarinet, Contra Bassoon.
Each such seat's "knobs" also name "Articulation" at its "normal" position, so live-seats puts
the rack at rest there (a freshly loaded rack stands at 0, which on the clarinet is vibrato).

Live does not save while recording ("Saving is not possible while recording.", one button; the
`dialog` ask with press 0 closes it and the recording goes on). `ableton/live-save` therefore
refuses while Live plays. Do not run live-seats or live-save while someone's render runs: check
`pgrep -f ableton/render` first.

Woodwind faders (Musicologist's levels, 2026-12-22): Flute -5.5 dB, Oboe -1.5, Clarinet -13,
Bassoon -5.5. Ranges it found on the solo racks: Flute up to key 100 (103 silent), Oboe up to 91
(93 silent), Clarinet 48 to 91 (47 and 92 silent), Bassoon up to 76 (77 silent).
