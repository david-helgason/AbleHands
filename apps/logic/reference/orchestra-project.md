# Logic Pro: the orchestra project, a project per song, readiness for live playing, saving

Part of the Logic Pro skill (`../SKILL.md`). Paths are as in that file.

## The orchestra project

Two names are settings, not fixed: the project (text in its window title) and the MIDI port the
seats listen to. `apps/logic/commands/setting project` and `apps/logic/commands/setting midi_port` print them; put your own in
`apps/logic/settings.local.json` (not in the repository) or in `HANDS_PROJECT` / `HANDS_MIDI_PORT`.

Track 1 is the summing stack "Orchestra" (fader at -10 dB), tracks 2-16 are the seats, each listening on the
`midi_port` setting, channels 1-15: Flute, Oboe, Clarinet, Bassoon, Horn, Trumpet, Trombone, Tuba, Timpani, Harp,
Violins I, Violins II, Violas, Cellos, Double basses. Select the stack and every seat sounds from live MIDI on its channel
(and answers key switches, since Scripter stands on the seats that have styles: `apps/logic/commands/seat-styles`; see [live-midi.md](live-midi.md#key-switches)).
Flute, Oboe, Clarinet, Bassoon, Horn, Tuba, Timpani and Harp are Sampler instruments; Trumpet and
Trombone are Studio Horns; the five strings are Studio Strings.
The saved file is the clean template: after rendering, close with "Don’t Save" and reopen.

Adding a seat: `apps/logic/commands/seat-add "$(apps/logic/commands/setting project)" Piccolo 16 "Orchestral > Woodwinds > Piccolo"` (7 s).
Pointing every seat at another port: `apps/logic/commands/seat-ports` (15 seats in 15 s); if the port does not exist, the first seat fails and nothing changes.

The stack is the inspector's first strip (`w0/7/0/1/0/0 LayoutItem "<name>"`), which must read "Orchestra". By hand:
`hands select --kind LayoutArea --name Mixer --in Group:Mixer --number 1`.

## `live-ready`: is Logic ready for live playing

It takes 2 to 4 s and works with Logic behind or hidden (the first run builds a small helper and takes longer). What it checks and its options are
at the top of the file. What was tried:

- Ready; a missing port; another project; the stack not selected, with and without look-only; Logic hidden; the seat check.
- A cold start with `--file` and `--fix`: 9.7 s to ready the first times, 21 s once with look-only off.
- Another project open with changes: with `--user-pressed` Save was pressed and the switch took 9.1 s. The copy reopened
  with its changed tempo, so the save was real. Without the flag it reports the question and stops.

`--user-pressed` is for an app whose own user has just pressed a "set up Logic" button. It decides one thing: whether the question
"save the changes?" may be answered with Save. It is right only where the projects are the app's own generated copies.
Scripts here that render or study answer "Don’t Save" instead, to keep the template clean.

When testing a guard, test what must still be refused, not only what must work: an early version let a test start
playback with look-only on.

## A project per song

- `hands where` prints each document window's file path (`file /path/X.logicx`), and `--file X.logicx` matches by it.
- `live-quit` saves and quits Logic in about 3 s and stays behind the other apps: it lets Logic ask "save the changes?" as it quits and presses Save.
  Tried with changes, without, while Logic was still opening the project, and with Logic not running; the MIDI port going away meanwhile does no harm.
- `live-save` takes about 2.5 s; Logic comes forward and the app that had the front gets it back. It refuses a wrong
  project or an open dialog.
- A copy made with `rsync -a` opened with the title "Name.logicx - Tracks", one made with `cp -R` as "Name - Tracks"
  (likely the hidden-extension mark, which rsync drops without -E). Either way the title contains the name.
- A copy without "Project File Backups" is about 5 MB, and opens with the stack selected when the original was saved so.
