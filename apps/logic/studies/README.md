# Studies: questions about Logic still to be answered

Each numbered script asks one question, runs by itself, and prints what to look at. They need
the orchestra project open, the screen unlocked, and Logic free to take the front. Run one with

    apps/logic/studies/live apps/logic/studies/01-woodwind-staccato

`live` turns look-only off for the run and back on afterwards, and refuses when the
screen is locked. Afterwards put the project back with `apps/logic/studies/live apps/logic/studies/reset`. When a
study is answered, write the answer into `apps/logic/LEARNINGS.md` (and fix or add the recipe), then
delete the study.

## Ready to run

| Study | Question | Why it matters |
|---|---|---|
| `02-live-keyswitch-seats` | Do live key switches work by sound on every seat set up for them? | Answered 2026-12-21: yes on all seven. Trombone and Double basses first failed because their octave offset had silently stayed 0; fixed in `articulation-remote`. Keep as a check after changing the template. |
| `03-recording-reliability` | How often does a take record nothing? | Run 2026-12-21: 10 of 10 takes recorded with `record-track`. (The bounces after takes 5-10 were skipped because Logic was no longer in front; the count is of regions, not of sound.) |
| `04-styles-by-ear` | Do the rarer live styles (tremolo, trill, growl, shake…) sound, and can the listening model name them? | Prepared 2026-12-21, not yet run. |
| `05-switch-timing` | Does a key switch of no length work, and with almost no lead before the note? | Prepared 2026-12-21 for the live player, not yet run. Only 0.1 s long, 0.4 s ahead is proven. |

## A second pair of ears

`apps/logic/studies/listen.py FILE.wav` sends a render to a listening model (Gemini) and prints what it
hears. Tried 2026-12-21 with gemini-4-carbon on five renders whose answer was known (33 notes):

- **Playing style: right every time.** Pizzicato against bowed, staccato against sustained, and
  the two seats known to ignore staccato (Oboe, Bassoon) heard as sustained both times.
- **Note times and count: right.**
- **Which instrument: not reliable.** Horn heard as trumpet, Oboe heard as trumpet in one file
  and as oboe in another, low brass and low strings named with doubt.

So use it to check a playing style; do not use it to check that the right sound is loaded.
**A full orchestra (tried 2026-12-21 on a 30 s passage of all 15 seats): the big picture only.**
It heard strings and harp for certain, flute as likely, horns as a guess, and it noticed the
moment the brass came in (12 s) as "the texture thickens". It did not name oboe, clarinet,
bassoon, trumpet, trombone or tuba, and said there was no percussion although the timpani
played. The loudness shape was right. So it cannot confirm that a given seat sounds inside a
full mix; for that, read the seat's peak meter or render the seat alone.

Not yet tried: trill, tremolo, growl, vibrato (study 4 is ready for the first three).

## To explore by hand (no script yet)

- **Oboe and Bassoon ignore articulations.** Cause found 2026-12-21: the seats load the one-style
  instruments "Oboe Solo.exs" and "Bassoon Solo.exs"; the seats that work load a "+" instrument
  holding all styles. To fix, find out whether Logic's sound library offers a fuller Oboe and
  Bassoon (a download, so ask first) and load those.

- **Controller 7 properly.** Per seat: hold values 127, 100, 80, 64, 40 on one long note and
  read the level at each; compare with no controller sent (the rest value); then stop the sender,
  render again without controllers and see whether the last value stayed; save, reopen, again.
  Wanted by the live player, above all for the strings, whose curve is steep.
- **Momentary styles.** Falls, doit, scoop, shake: held through the note, or struck before it?
  (Timing of the ordinary switches is study 5.)
- **Capture what was just played.** The control bar has Button "Flashback Capture" (Logic keeps
  the MIDI that came in while it was not recording). Try: play notes into a selected seat with
  the transport stopped, press it, and see whether a region appears. If yes, a live performance
  can be kept after the fact, with no record step to get wrong.
- **Jump to a bar from outside.** Group "Playhead Position" holds Slider "bar" and Slider "beat",
  both settable. Try setting bar to 5 with Logic behind and read it back; compare with the
  `go-to-bar` recipe and with an MMC locate message.

- **Transpose and quantize a region.** Open a region in the Piano Roll and read the editor's own
  Edit and Functions menu buttons (Group "Piano Roll" holding CheckBox "Collapse Mode"). The main
  menu acts on whichever pane has focus, so use the pane's menus. Low value: notes arrive already
  transposed and timed from the notes file.
- **Mackie Control.** `apps/logic/tools/mcu.swift` poses as a Mackie Control on a virtual port. It needs a
  Mackie Control installed in Logic Pro > Control Surfaces > Setup… (New > Install…, both ports
  "AbleHands MCU"): a lasting Logic setting, so only with the owner's yes. Then: does `mcu press
  select 3` select a track, does `mcu press rec 3` arm it, does `mcu listen` print lamps, faders
  and track names? If yes, track select and record arm no longer need the Mixer on screen.
- **Which patches the strip's setting menu offers.** `seat-add` takes a menu path such as
  "Orchestral > Woodwinds > Piccolo". The legacy orchestral patches on disk are listed by
  `apps/logic/tools/patch-articulations.py`; check that each name is also the menu row's name (seen so far:
  Flute Solo, Piccolo).

`05-switch-timing-by-meter` answers the switch-timing question from the level meter, with Logic behind and no bounce; run on 2026-12-21, result in `../reference/live-midi.md` (all timings worked). `05-switch-timing` (by bounce) was not completed.
