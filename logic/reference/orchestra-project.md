# Logic Pro: The orchestra project, a project per song, readiness for live playing, saving

Part of the Logic Pro skill (`../SKILL.md`). Paths are as in that file.

## The orchestra project

Two names are settings, not fixed: the project (text in its window title) and the MIDI port the
seats listen to. `logic/setting project` and `logic/setting midi_port` print them; put your own in
`logic/settings.local.json` (not in the repository) or in `HANDS_PROJECT` / `HANDS_MIDI_PORT`.

The orchestra project: track 1 is the summing stack "Orchestra" (fader at
-10 dB), tracks 2-16 are the seats, each listening on the `midi_port` setting, channels 1-15:
Flute, Oboe, Clarinet, Bassoon, Horn, Trumpet, Trombone, Tuba, Timpani, Harp, Violins I, Violins II,
Violas, Cellos, Double basses. Select the stack and every seat sounds from live MIDI on its channel.
The saved file is the clean template: after rendering, close with "Don’t Save" and reopen.

Adding a seat: `logic/seat-add "$(logic/setting project)" Piccolo 16 "Orchestral > Woodwinds > Piccolo"`
(new track at the end of the stack, sound, port and channel; 7 s; the port must exist, so the app or
a sender must be running; not saved).

## Only one seat sounds live: the stack is not selected (2026-12-21)

After Logic was restarted on the saved project, the app's notes arrived but the orchestra was
silent except one seat: the selection was a single seat (Violins I), not the "Orchestra" stack.
Live MIDI reaches every seat only while the stack is selected. Check the inspector's first strip
(`w0/7/0/1/0/0 LayoutItem "<name>"`): it must read "Orchestra". Select it with
`hands select --kind LayoutArea --name Mixer --in Group:Mixer --number 1`.
While Logic is HIDDEN (`where` says "hidden") a select is accepted and does nothing, and
`open -g` does not unhide it: Logic has to be brought forward once (`open -b com.apple.logic10`).
Any study that selects a seat should select the stack again when it ends.

## Is Logic ready for live playing: `live-ready` (2026-12-21)

`logic/live-ready "project" PORT` answers with one line of JSON and an exit code (0 ready, 1 not
ready, 2 could not tell, 3 a fix was refused). It only looks: Logic runs, the project is open, no
dialog is up, a MIDI source called PORT exists, and the "Orchestra" stack is the selected track.
It works with Logic behind or hidden and with look-only on, and takes 2 to 4 s (the first run
builds a small helper and takes longer). `--fix` opens the project in the background and selects
the stack, bringing Logic forward once when it is hidden or a select does not take; it obeys
look-only. `--fix --seats` also reads all seats' MIDI Input (about 15 s). Every step has a time
limit, so a frozen Logic gives exit 2 within seconds.
Tested live: ready; missing port; other project; stack not selected, with and without look-only;
Logic hidden; the seat check. NOT tested: the branch that starts Logic and opens the project.

`--fix --user-pressed` (2026-12-21, the user's ruling: "Yes, add the flag") is for an app whose own
user has just pressed a "set up Logic" button: the two acts then also happen while look-only is
on. In the tool this is `HANDS_USER_PRESSED=1`, which lets through only `select` and `ensure` on
the control named "Mixer", and logs each use; press, set, menus, other ensures and whole recipes
stay refused (checked: play and Cycle are refused, a recipe stops at its first step). It does not
cover `--seats`. The first version let every `ensure` through, and a test started playback with
look-only on: when widening a guard, test what must still be refused, not only what must work.

## A project per song: `--file`, `live-save`, and what a copy does (2026-12-22)

- `hands where` now prints each document window's file path (`file /path/X.logicx`).
- `live-ready TITLE PORT --file X.logicx`: "open" means a window shows that very file; `--fix`
  opens that file. A file that iCloud holds but this Mac does not (`dataless`) is never opened.
- Starting Logic from nothing: the audio-device alert can come up BEFORE the project window and
  hold the project back until it is answered (seen once; another time both appeared together).
  `--fix` answers it on the way (any allowed act answers a known alert first); under look-only
  that needs `--user-pressed`, whose exception now also covers the known alerts. Cold start to
  ready through `--fix --user-pressed`, look-only on: 9.7 s.
- `live-save TITLE [--file X.logicx]`: saves the open project and checks the data file was just
  written; Logic comes forward for it and the app that had the front gets it back; about 2.5 s.
  It obeys look-only (exit 3) and refuses a wrong project or an open dialog.
- A copy of the project made with `rsync -a` opened with the title "Name.logicx - Tracks"; a copy
  made with `cp -R` opened as "Name - Tracks". (Likely the hidden-extension mark, an extended
  attribute rsync drops without -E; not checked further.) Either way the title contains the
  name, the copy without "Project File Backups" is about 5 MB, and it opens with the stack
  selected when the original was saved so.
- Not tried: a project inside iCloud Drive. Logic freezes on files iCloud has taken off the Mac
  (see above), and a project is many small files that Logic rewrites on save.
Tested live: cold start with --file and the flag under look-only; match by path (right and wrong
file); live-save refused under look-only, refused for the wrong file, saved after a change.

## The app may save, and its button may answer "save the changes?" (2026-12-22)

The user's rulings, in their words: "Yes to both", "I never edit my own Logic files",
"(they're all generated)". So for the app that owns these projects, Save is always the right
answer; nothing of the user's own hand can be overwritten.
- `live-ready ... --fix --user-pressed`: when another project is open with changes and Logic asks
  "Do you want to save the changes made to the document ...?", it presses Save and goes on.
  Without the flag it reports the question and stops (exit 1, or 3 under look-only).
- `live-save TITLE [--file X] --app`: the save also happens while look-only is on.
- In the tool: `HANDS_USER_PRESSED=1` additionally lets `press` on a button named "Save" through,
  and only while that save question is up; `HANDS_APP_SAVE=1` lets through `raise` and the one
  menu row "File > Save". Checked as still refused under look-only: File > Close Project and a
  Cycle press with HANDS_APP_SAVE; a Save press with no question up and File > Save with
  HANDS_USER_PRESSED.
- This rule is for the generated per-song projects. Scripts here that render or study keep
  answering "Don’t Save": the saved orchestra project is the clean template.
Tested under look-only: cold start to ready (9.8 s, alert answered); app save; changed copy open,
button asks for another file: Save pressed, switched in 9.1 s, and the copy reopened with its
changed tempo, so the Save was real.
