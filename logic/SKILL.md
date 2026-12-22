---
name: logic
description: Control Logic Pro with the AbleHands tool (bin/hands) and the recipes in logic/ - set up tracks and sounds, import MIDI onto orchestral seats, set articulations, bounce audio. Use when asked to make Logic do something, to render a passage through the orchestra project, or when a recipe fails and must be repaired.
---

# AbleHands: controlling Logic Pro

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/..` (also when this is installed as a
Claude Code plugin), and the paths in this file are from there unless they say otherwise. The tool is
`bin/hands`; if it is not there yet, build it once with `./build` in the root (needs the Swift
compiler). The program that runs it needs the Accessibility permission (System Settings > Privacy
& Security); never grant it yourself.

AbleHands is a general tool for touching Mac apps; this
folder is what it knows about Logic Pro. Here it does the Logic setup that MIDI cannot. It works through macOS Accessibility: it finds one
control by kind and name, acts on it, and checks the result. Three layers:

1. **Primitives** in `bin/hands` (source `Sources/hands.swift`, build with `./build`, then
   `bin/hands read-selftest` must say "19 of 19").
2. **Recipes** in `logic/recipes/*.json`: steps of primitives ending in a check (`expect`). They run with no
   model in the loop: `bin/hands run logic/recipes/NAME.json --project "text in window title" --arg key=value`.
3. **Repair**: only when a recipe step fails does a model look at Logic (`bin/hands see`, `where`,
   `attrs`, `rows`) and rewrite the recipe. Every recipe carries `verified_on` and an `unsettled` field
   that says what was seen on that Logic version. Read it before changing a recipe; update it after.

## Rules that are not negotiable

- A find must match exactly one control. None or several is a failure, never a guess.
- Acting needs `--project TEXT` (contained in the window title) or `--no-project` (Logic has no window).
- Acting is refused while `~/Library/Application Support/AbleHands/look-only` exists (or
  `HANDS_LOOK_ONLY=1`). Since 2026-12-22 it is off as a rule and has no exceptions (the user:
  "look only should only look... instead of us creating all sorts of exceptions"): make the file
  when nothing may be touched. The paragraphs further down about `HANDS_USER_PRESSED` and
  `HANDS_APP_SAVE` letting acts through under look-only describe what was removed that day;
  `--user-pressed` now only decides whether the save question may be answered with Save.
- Acting is refused while Logic shows a dialog or sheet, except steps marked `in_dialog` and the two
  known audio alerts, which the tool answers itself.
- No keystrokes are ever sent to Logic (the tool's one keystroke is `download-pack`, for Ableton Live only). Real mouse events exist only in `aimedClick` and `heldMenu`.
- Never click Allow on a permission prompt. Downloads need the user's yes each time.
- Every act is logged to `~/Library/Logs/AbleHands/hands.log`. Read its tail first when something is odd.
- A new or changed recipe runs only with `--first-run` until it has passed live; `--dry` finds
  everything and does nothing.
- Every recipe carries `"risk"`: `reads`, `changes` or `final`. A `final` one (it deletes, sends,
  or closes without saving) runs only with `--allow-final`. Mark a new recipe honestly.
- Work on scratch projects or the orchestra template. If the open project is anything else, ask.

## Before any live step

- `bin/hands where`. If it lists only `Application "Logic Pro"` and no window, the display is off or the
  screen is locked. Stop and ask; do not debug.
- If anything is slow or fails strangely, suspect the audio-device alert first (`where` shows it).
- Most menu and pop-up steps need Logic in front. If another app takes the front mid-run (the user
  typing), the recipe stops; that is not a bug. Clean up what was left and run again.

`bin/hands where` says so when the Mac's screen is locked: Logic then reports no windows at all,
and the tool refuses to act. Nothing can be done about it from here; ask for it to be unlocked.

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

## Rendering a passage

`logic/render "$(logic/setting project)" NOTES.json NAME [BPM]` writes `~/Music/Logic/Bounces/NAME.wav`.
Notes are `[start s, pitch, velocity, length s, channel 1-16]`, with an optional sixth item, an
articulation name. Optional `"controls": [[s, controller, value, channel]]`. Steps inside:
`logic/tools/notes2mid.py` (one MIDI track per channel and articulation, named "Channel N" or
"Channel N Pizzicato"), `seat-import` (import, move each region to its seat at bar 1, set
articulations, delete the imported tracks), `bounce`. Another metre: `"signature": "3/4"` in the notes
file; Logic takes it from the imported file.

A second render into the same, untouched project re-imports only the parts whose notes changed
(state in `out/render-state.json`, checked against the regions actually on the seats). Seen: 38 s
for all 15 parts, 12 s with one part changed, 5 s with none. Reopening the project makes the next
render a full one. Moving a part costs about 1.5 s and cannot be made cheaper: Logic ignores the
vertical part of a region's position when it is set, a track cannot be selected from its header
(only from its Mixer strip), and the Tracks area's own Edit menu has no Cut or Paste.

## What Logic does that will trip you

**Finding things**
- Mixer strips are found by the name field they hold (`holds`), not their own description.
- A strip scrolled out of sight ignores presses and shows its plug-in slots as "audio plug-in".
  Select a strip (Logic scrolls to it) before reading or pressing its slots. The tool does this for
  plain presses on a strip.
- Labels and their fields: use `right_of` (same row) or `below` (label above the field).
- Two Groups are called "Piano Roll"; the one holding CheckBox "Collapse Mode" has the editor's menus.
- An unnamed control is found with `"name": ""`. Several alike (send knobs, locator fields): `"nth"`
  picks by place on screen, top to bottom, then left to right.
- The cycle range is only readable with the transport display in Custom mode (`cycle` recipe sets it).
  Custom mode pushes Metronome and Count In off the control bar.
- The Library (Browser) pane, while open, lists about 2,000 patches and makes every find take half
  a minute. Close it (`close-library`; `load-patch` now does so itself). For a sound, prefer the
  strip's own setting menu (`load-setting`, about a second).
- Panes rebuild for a moment when another pane opens or closes: put a `wait` before the next find.

**Menus**
- The main Edit menu acts on whichever pane has the keyboard focus. With the Mixer open, Cut and Paste
  are greyed; with an editor open, Cut and Deselect All act on notes. Use the pane's own menu button
  (Tracks area: Group "Tracks" holding Button "Leave Folder" > MenuButton "Edit") and close editors
  before region edits.
- Menu rows are refreshed only when the menu is opened, and all read greyed with Logic in the
  background. The tool opens the menu to refresh when Logic is in front.
- File > Save never greys out. Proof of a save is the date of the project's data file (`saved_within`).

**Values**
- Never set a slider to the value it already has: the tempo field then falls to 5 bpm. The tool skips
  such sets.
- Sliders move one step per set; the tool repeats. Fader 173 = 0 dB.
- Knobs and faders whose numbers mean nothing (send knobs, faders) are set by what they say:
  `set` with `"by_description": true` searches for the place that reads the wanted dB
  (`strip-volume-db` lands exactly, `strip-send` within 1 dB; a send knob has 127 places).
- The playhead's bar and beat fields leave division and tick alone. Go to the beginning first
  (Button "Go to Beginning", which reads "Stop" when already there), then set the bar.
- Bounce dialog Start/End are four sliders each (bar, beat, division, tick); set all four.
- The metronome is rendered into bounces while it is on.

**Regions and tracks**
- A MIDI import makes new tracks with Logic's own sounds; regions are named after the file's tracks and
  start at their first event (hence the silent controller-110 anchor at tick 0).
- Pasting a region over another deletes the earlier one unless the Tracks area's Drag mode is
  Overlap (`drag-mode` recipe).
- Imported parts of the same MIDI channel share one Mixer strip and one track name; they cannot be
  picked by strip number except the first.
- A new track is inserted below the selected track.
- Bouncing over an existing file raises a Replace question (`if_exists=Replace`).
- Closing a changed project raises the Save question (`close-project` takes `changes`).

**Sound**
- Reverb: on the seats, send 1 goes to a short room (hardly heard on a short note), send 2 to the
  long hall (a short note rings about 3 s with the send at 0 dB). `strip-send` sets either.
- Loudness: controller 7 works on every seat. Controller 11 only on the eight sampler seats.
  Controller 1 shapes nothing. Trumpet and Trombone answer velocity with tone, barely with loudness.
  Live controller 7 does not move the Mixer faders.
  Measured from renders (dB, rough): velocity 40 against 115 gives 13-19 on woodwinds, Horn,
  Tuba, Timpani, Harp; 8-18 on strings; 3 on Trumpet, 1 on Trombone. Controller 7 at 70
  against 127 gives 7-16 on all seats but the strings (the usual 40·log law says 10) and 24-31
  on the strings, which are far steeper. With nothing sent, strings sit 5-9 dB below their
  level at 127; the other seats sit at or near it. Not measured: the exact rest value, whether
  a sent value stays after the sender stops, whether it is saved.
- Articulation: only per-note articulation set in the Piano Roll is followed by playback and bounces
  (`region-articulation`). The pop-up in the instrument's own window resets on the next note, and
  key-switch notes (24 and up) inside an imported region do nothing.
- What a patch can do is on disk: `logic/tools/patch-articulations.py` lists, for every orchestral
  patch in the Logic app, its articulations (ID and name) and factory switch notes.
- A sound loaded as a channel strip setting (`load-setting`, `seat-add`) arrives with Articulation
  Set "None": its notes cannot be given a style, and `region-articulation` stops at a missing
  "Articulation" label. Fix: `logic/tools/patch-articulation-set.py "Flute Solo"` copies the set
  out of the patch into `~/Music/Audio Music Apps/Articulation Settings/AbleHands/`; **restart
  Logic** (it lists new sets only at launch); then `articulation-set` picks it on the track.
- Heard in a render: Flute, Clarinet, Horn and Tuba then play a clearly short Staccato (the
  template has their sets). Oboe and Bassoon ignore every marking: their seats load
  the one-style instruments "Oboe Solo.exs" and "Bassoon Solo.exs", while the seats that follow
  markings load a "+" instrument ("Flute Solo+.exs") that holds all styles; no "+" Oboe or
  Bassoon is installed on this Mac. Harp, Timpani and other percussion have
  no articulations.
- Live key switches also work on the Sampler seats that have a set (Flute, Clarinet, Horn, Tuba),
  proven by sound: with `articulation-remote` at octave -2, note 2 = Staccato, note 0 = Legato
  (Oboe and Bassoon have three styles in their set but one-style sounds, so nothing changes).
- Playing from outside, no clicks: `mmc-listen` turns on the project's "Listen to MMC input";
  then `logic/tools/mmc.swift play|stop` on any virtual port starts and stops Logic, also with
  Logic behind another app. Tempo: the `tempo` recipe takes 0.2 s as a command, works while
  playing and with Logic behind; whole numbers only.
- Shared tempo: recipe `sync-mode` with mode "Ableton Link" makes Logic a Link peer (3.6 s).
  Then any Link program on the network sets Logic's tempo, fractions included, and a tempo set
  in Logic reaches the others. Proven with a small test peer built on Ableton's Link
  library. That library is GPL, so neither it nor the peer is in this repository, on purpose. Not saved in the
  template. While in Link mode the `tempo` recipe's read-back can fail on a half step.
  The first time Link is switched on, macOS asks whether Logic may find devices on the local
  network; only a person at the Mac can answer that.
- A pop-up shows a new choice before Logic has taken it: closing the window within a few
  milliseconds lost the choice (Octave Offset, Sync Mode). The tool now waits 0.3 s after
  every choose; if a setting still does not hold, open the window again and read it.
- `logic/seat-ports "project" PORT [--save]` points every seat at a port, keeping channels
  (15 seats in 15 s). The port must exist then; if not, the first seat fails and nothing changes.
  Logic keeps dead rows "⚠️ (port)" in the MIDI Input menu for ports it once knew.
- Bounce needs Logic in front (its menus are greyed otherwise), so a render cannot run behind.
- Is a seat sounding right now? Each mixer strip has Button "peak level meter, -14.6 dB" (no
  number = nothing since the last clear); readable with look-only on and Logic behind. The value
  is a held peak: one press on any strip's peak meter clears them all, then read again.
- A seat whose port is absent reads MIDI Input "⚠️ (port name)"; the mark goes when any program
  makes a port of that name again (matched by name, seen with three different senders).
- To hear what loudness cannot show, `logic/studies/listen.py FILE.wav` asks a listening model
  (Gemini; key from the keychain; the audio leaves this Mac). Tested: it names the playing style
  right (staccato, pizzicato, sustained) but often the wrong instrument. See `logic/studies/README.md`.
- Live articulation: key-switch notes work only when "MIDI Remote" is on in the track's articulation
  set (off as shipped). The `articulation-remote` recipe turns it on and moves the switch notes two
  octaves down, to notes 0-17, clear of every instrument's range. The orchestra template has this on
  for Trumpet, Trombone and the five string seats. Strings: 0 Sustain, 1 Tremolo, 2 Accented Sustain,
  3 Fortepiano Slow, 4 Fortepiano Fast, 5 Spiccato, 6 Staccato, 7 Pizzicato, 8 Trill Semi,
  9 Trill Whole. Brass: 0 Sustain, 1 Growl, 2-4 Expressive Medium/Long/Short, 5 Staccato,
  6 Marcato Short, 7 Fall Long, 8 Marcato Long, 9 Fall Medium, 10 Passionate, 11 Fall Short, 12 Doit,
  13 Scoop, 14 Shake. A switch stays until the next one. Switch notes inside an imported region are
  still ignored: renders use `region-articulation`.
- Recording live notes onto a seat: start the sender a few seconds first (a track listening to a
  port that does not exist cannot be armed), select the seat's Mixer strip, then `record-track`
  (it checks the track has the focus and reports "recording"), `stop`, `has-region`. Plain `record`
  sometimes recorded nothing for no reason found. Track header buttons (Record Enable, Has Focus)
  ignore presses but read true. Recorded key switches are kept as articulations and play back.
- Live key switches proven by sound on Trumpet, Trombone and all five string seats (short style
  short, sustain full length). If a switch does nothing and the switch note itself is heard as a
  low note, the seat's Octave Offset is not what you think: the editor can show -2 and still
  hold 0 after it is closed. `articulation-remote` now switches tabs after choosing and opens
  the editor a second time to read the offset back.
- Pan proven by sound: hard left leaves the right side about 11 dB down, not silent (the reverb
  returns stay in the middle).
- Live delay: `read-audio-settings` prints output device, buffer size and latency (seen: 128
  samples, 4.9 ms output). The Settings window is a dialog, so its steps need `in_dialog`.
- While bouncing, Logic shows a progress dialog titled just "Logic Pro"; the file is whole only when
  it has closed (`bounce` waits for that).

## Open questions

`logic/studies/` holds ready-to-run scripts for what is not yet known, one question each, and a
README with the ones still to explore by hand. `logic/tools/level.py FILE.wav` prints a bounce's
loudness per quarter second, the usual proof by sound.

## When a recipe fails

1. Read the failure line: it names the step and what matched (0 or several controls).
2. `bin/hands where`, then `bin/hands see --max 30000 | grep …` around the control. Is a dialog open?
   Did a pane close? Did the name change?
   If the name changes with state or language, `see --ids` shows whether the control has an
   identifier (`#text`): a find with `"id"` keeps working when the label changes.
3. Fix the find or add a `wait`, `unless`, or `only_if` step. Keep the final `expect` meaningful: it
   must prove the thing happened, by a value read back, a file date, or a measured bounce.
4. Run with `--first-run`, then note what was learned in the recipe's `unsettled` field.
5. Prove sound by measuring a bounce (level per quarter second), not by assuming.

## Live key switches: timing does not matter much (2026-12-21)

Measured on Violins I (pizzicato) and Trumpet (staccato) with `studies/05-switch-timing-by-meter`,
one run per case, each case after a reset to sustain one second earlier. Every way of sending the
switch gave the short style: 0.1 s long or as good as no length (1 ms), and sent 0.4, 0.2, 0.1,
0.05 or 0.002 s before the note, also when the switch was still held as the note began. So a key
switch can go out right before its note; 2 ms of lead was enough. Not measured: switch and note at
the very same instant, chords, or a switch arriving after the note-on.

Two things learned on the way:
- A study can be judged without a bounce and with Logic behind: select the seat, press the peak
  meter in the inspector to clear it part way into a long note, read it a second later. A short
  style reads empty, a sustained note reads its level. The tool needs 0.5 to 1.5 s per look, so
  use notes of 8 s.
- Two MIDI sources with the same name: while the app's own source of that name existed, the seats
  heard only it and not a second source of the same name made by the test sender (recording ran,
  no notes arrived). With the app quit, the test sender was heard again. Run one sender at a time.

## MIDI volume (controller 7), measured by meter (2026-12-21)

`studies/06-cc7-by-fader`, Logic behind, peak meter read part way into an 8 s note.
- CC7 never moves the channel strip's fader (it stayed at 0.0 dB for every value): the instrument
  itself gets quieter. So the mixer does not show what CC7 did.
- CC7 sticks: a later note without a CC7 message plays at the last value sent. A sender should
  set CC7 at the start of a passage and not assume full volume.
- Flute (a Sampler seat) follows 40·log10(value/127) dB closely: 110 −2.5, 90 −5.9, 70 −10.3,
  50 −17, 30 −25, 10 −45 dB.
- Violins I (Studio Strings), relative to 127: 120 0, 110 −1.5, 100 −5.6, 90 −9.2, 80 −14.8,
  70 −19.5, 50 −29.7, 30 −40.6, 10 −50 dB. That is flat at the top, then about 0.5 dB per step:
  much steeper than the Flute. Repeats agreed within 0.1 dB.
- Trumpet (Studio Horns) has the same shape: 120 −0.7, 110 −4.9, 100 −10.5, 90 −14.4, 70 −25,
  50 −35, 30 −46, 10 −56 dB. At 127 its peak read 0.0 dB (velocity 100), so full CC7 on the
  Trumpet is at the edge of clipping. Some Trumpet repeats disagreed (see below).
- So one CC7 number does not mean the same loudness on every seat: 70 is −10 dB on the Flute and
  about −20 to −25 dB on strings and brass.
- Method limit: with someone using the Mac the tool is slow, and now and then a reading is empty
  or is the previous case's value (the clear came too late). Repeat each value and trust values
  that agree.
- Not measured: the value a seat has when the project is freshly opened, and whether a saved
  project keeps a CC7 value.

## Hold-only ("momentary") styles, measured (2026-12-21)

`studies/07-momentary-styles`, Trumpet, two rounds that agreed exactly:
- Key 7 (Fall Long) held from 0.2 s before the note to 0.5 s after its start: the note is a fall.
- Key 7 pressed and let go 0.4 s before the note: the note is an ordinary sustain. So a
  hold-only style must still be down when its note starts; the next note without the key is back
  in the style that was set before (no reset needed).
- Key 5 (Staccato, permanent) let go before the note: short, and the following note without any
  key is short too, until another permanent key is sent.
Only key 7 was tried; 9, 11, 12, 13, 14 are marked the same way in the set and were not tested.

## Playhead, Flashback Capture, and what needs the front (2026-12-21)

- The playhead moves by setting the control bar's sliders "bar" and "beat" (Group "Playhead
  Position"), with Logic behind: recipe `playhead`.
- Flashback Capture works with Logic behind: notes played into the selected seat while stopped
  become a region when the button is pressed: recipe `flashback-capture`. A way to get notes into
  a region without recording.
- Edit > Delete is greyed while Logic is behind, so `delete-region` needs the front, like import,
  bounce and save. Recording, capture, playhead, tempo, seat ports, meters and faders do not.

## Expression and mod wheel (controllers 11 and 1), measured by meter (2026-12-21)

Same method as for CC7 (`CC_NUMBER=11 studies/06-cc7-by-fader`), CC7 at 127, repeats agreed exactly.
- CC11 (expression): the Flute (Sampler seat) follows it on the same curve as CC7 (90 −5.9,
  50 −16.2, 10 −44.1 dB). Violins I and Trumpet (Studio Strings, Studio Horns) ignore it: every
  value from 127 to 10 read the same level. So CC11 is not a loudness control for the whole
  orchestra; only CC7 and velocity reach every seat.
- CC1 (mod wheel): no change in level on Violins I for any value. Whether it changes the tone
  (vibrato, for one) cannot be told from a meter. Trumpet and Flute were not measured: the
  screen locked part way.
- Like CC7, assume a controller sticks at its last value.

## Logic frozen at start: files that are only in iCloud (2026-12-21)

Seen once: Logic froze at its project chooser, whichever button of the audio alert was pressed,
with no crash report. A `sample` of the process showed the main thread inside one `open()` call,
reading the preview picture of a project package for the chooser. That project sat in an iCloud
Drive folder and was not on the Mac ("dataless": `ls -lO` shows the flag); opening such a file
waits for the download, and Logic does it on its main thread. That evening macOS had taken many
iCloud files off the Mac at once.
- Check with `sample PID 2` and look at the main thread before blaming Logic or the audio alert.
- Do not walk such folders with `find` or `ls` inside packages to investigate: that hangs the
  same way. `brctl status` (with a time limit) lists pending downloads without touching files.
- Keep the working project outside iCloud-synced folders (the Music folder is), and open it
  directly so the chooser is not shown.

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

## Opening and switching projects: timings and dialogs (2026-12-22)

Measured with the orchestra project (43 MB on disk) and a copy of it, opened with
`open -g <project>.logicx`, one or two runs each:
- Logic not running: project window readable after about 6.5 s. Logic takes the FRONT on a cold
  start even with `-g`, and the audio-interface alert is up (the tool answers it on its next act).
- Logic running, open project unchanged: the other project replaces it in 1 to 4 s, no question
  asked, and Logic stays behind.
- Logic running, open project changed (a tempo change is enough): at once a dialog "Do you want
  to save the changes made to the document ...?" with Save / Don’t Save / Cancel. Nothing
  proceeds until it is answered. Pressed "Don’t Save" from the tool with Logic behind
  (`press --kind Button --name "Don’t Save" --in-dialog`): the other project was open 1.3 s after
  the `open`. So switching can be automatic only if the caller answers this question, and the
  answer has to be decided beforehand (throw away or keep).
- After every open the selected track is the one saved in the file (a seat, not the stack in the
  template as it was then), so `live-ready --fix` was needed each time (about 3 s). On 2026-12-22
  the orchestra project was saved with the stack selected (the user's word), and it now reopens
  ready: closed, reopened, read back. Save any per-song project the same way.
- `live-ready` now names a dialog that is in the way, with its text.
Not measured: how long until the first note sounds after opening (samples loading), and projects
with more or different instruments.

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

## The start-up alert can come late (2026-12-22)

First real press of the app's button on a cold start: the project window came up, the command
finished, and Logic's audio-interface alert appeared only afterwards and stood there. Since then
`live-ready --fix`, whenever it opened the project itself, watches up to 8 s for the alert and
answers it, and every form looks once more for a dialog before it says "ready". Tested against a
standing alert (answered, logged); the late-arriving case itself has not been reproduced since.
Also seen: a project inside iCloud Drive (in a song bundle, 4.9 MB, files on this Mac) opened in
Logic normally. The freeze risk is only for files iCloud has taken off the Mac.

### Cold start tested for real (2026-12-22, 00:43)

Logic was quit with a kill signal while the song project had unsaved changes, then started through
`live-ready --fix`. The audio alert came within 4 s and was answered (logged). Then a second
question stood in the way: "Logic Pro has auto-saved a version of project ... Do you want to open
the auto-saved version ... or the last version you saved?" with buttons "Saved" and "Auto-saved".
The tool does not answer it; the run waited its full 45 s. Since then the run stops after three
looks at an unknown question and quotes its text. Lessons: do not kill Logic while a project has
changes (quit it through its menu, or save first); a killed Logic with an unchanged project
leaves no such question (earlier cold-start tests). The alert arriving after the project window
was again not seen: here it came before.

## Whose Accessibility permission counts (2026-12-22)

macOS counts a command-line program under the permission of the app that started it. Run from a
terminal or an editor that has the permission, `bin/hands` works; run from an app that has none it
was refused, and `live-ready` used to turn that into "the project is not open". Now:

- `live-ready` and `live-save` answer exit 2 with "Accessibility" in "why" (tested with a stand-in
  tool that refuses).
- When the calling app has no permission, `bin/hands` starts itself again as a program that answers
  for itself, so a permission given to `bin/hands` itself counts for every caller.
  `HANDS_OWN_PERMISSION=1` does that at once. Tested: with it, and no grant to `bin/hands` yet, the
  tool is refused, where the same call without it works: so the responsibility does move.
  Not tested: the call succeeding after a grant.
- The grant is the user's step: System Settings > Privacy & Security > Accessibility, "+", choose
  `bin/hands`. A build without a signing identity changes the program's identity, and macOS then
  drops the grant: sign the build with a stable identity, or grant again after each build.
  `./build` signs when `.sign-identity` (git-ignored) or `HANDS_SIGN_IDENTITY` names an identity;
  on this Mac it does, with a Developer ID identity.

## After look-only lost its exceptions (2026-12-22)

Run again with look-only off: `live-ready ... --file F --fix --user-pressed` from Logic not
running to ready in 21 s (project opened, start-up alert answered); `live-save ... --app` saved;
with `HANDS_LOOK_ONLY=1` the save is refused (exit 3) and a plain `live-ready` look still works.
`clear-regions` needs Logic in front: one `open -a "Logic Pro"` before it and `open -b` of the
app that was in front after it.
