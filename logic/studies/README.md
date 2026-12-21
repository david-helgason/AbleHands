# Studies: questions about Logic still to be answered

Each numbered script asks one question, runs by itself, and prints what to look at. They need
the orchestra project open, the screen unlocked, and Logic free to take the front. Run one with

    logic/studies/live logic/studies/01-woodwind-staccato

`live` turns look-only off for the run and back on afterwards, and refuses when the
screen is locked. Afterwards put the project back with `logic/studies/live logic/studies/reset`. When a
study is answered, write the answer into `logic/SKILL.md` (and fix or add the recipe), then
delete the study.

## Ready to run

| Study | Question | Why it matters |
|---|---|---|
| `02-live-keyswitch-seats` | Why do live key switches fail on Trombone and Double basses? | Run 2026-12-21: Violins II, Violas, Cellos pass; on Trombone (switch 5) and Double basses (switch 7) both notes come out equally long, with MIDI Remote on and offset -2 chosen again. Check which articulation set and patch each of the two seats really carries, and try other switch numbers. |
| `03-recording-reliability` | How often does a take record nothing? | Plain `record` failed silently now and then; `record-track` is 3 of 3 so far. |

## To explore by hand (no script yet)

- **Oboe and Bassoon ignore articulations.** With their set picked and notes marked Staccato,
  Vibrato or Legato, all sound the same (Flute, Clarinet, Horn, Tuba do follow Staccato). Their
  patches are the two with three articulations. Ideas: load the full patch instead of the strip
  setting (the Library does not list the legacy patches; try opening the `.patch` another way),
  or compare the seat's Sampler instrument name with the patch's ("Oboe Solo+.exs").

- **Live key switches on the Sampler seats.** Their switch notes are 24, 26 (28) inside the patch.
  Try `articulation-remote` on Flute; the recipe was written for Studio Strings and Studio Horns
  and its window may differ for a Sampler patch. If it works, move the switches to notes 0-17 as
  on the other seats, then save the template.
- **Transpose and quantize a region.** Open a region in the Piano Roll and read the editor's own
  Edit and Functions menu buttons (Group "Piano Roll" holding CheckBox "Collapse Mode"). The main
  menu acts on whichever pane has focus, so use the pane's menus. Low value: notes arrive already
  transposed and timed from the notes file.
- **Mackie Control.** `logic/tools/mcu.swift` poses as a Mackie Control on a virtual port. It needs a
  Mackie Control installed in Logic Pro > Control Surfaces > Setup… (New > Install…, both ports
  "fooHands MCU"): a lasting Logic setting, so only with the owner's yes. Then: does `mcu press
  select 3` select a track, does `mcu press rec 3` arm it, does `mcu listen` print lamps, faders
  and track names? If yes, track select and record arm no longer need the Mixer on screen.
- **Which patches the strip's setting menu offers.** `seat-add` takes a menu path such as
  "Orchestral > Woodwinds > Piccolo". The legacy orchestral patches on disk are listed by
  `logic/tools/patch-articulations.py`; check that each name is also the menu row's name (seen so far:
  Flute Solo, Piccolo).
