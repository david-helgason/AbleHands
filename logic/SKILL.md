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
   `attrs`, `rows`) and rewrite the recipe. Every recipe carries `verified` (the app versions it was proven on) and an
   `unsettled` field that says what was seen there. Read it before changing a recipe; update it after.

**A new Logic version.** Recipes refuse a version they were not proven on. `logic/qualify` proves
those that work on an empty project, on a throwaway one, and records them (start with no project
open, and leave the Mac alone while it runs).

## On another Mac, another app version or another language

This was made on one Mac. Before the first act anywhere else:

1. Run `./doctor` in the repository root (or `bin/hands doctor`). It only looks. It says whether
   the tool is built, whether Accessibility is allowed, which app versions are here against the
   versions the recipes were proven on, and whether the Mac's language will get in the way.
2. **Dry first.** Run a recipe with `--dry` before running it for real: it finds every control and
   does nothing. A control it cannot find is where the app differs here.
3. **The version wall.** A recipe proven on another version of the app refuses to run. That is on
   purpose. To prove it again: run it with `--dry`, repair any find that fails (see "When a recipe
   fails"), run it once with `--first-run --record` on a scratch document while watching the app. `--record`
   adds this app version to the recipe's `verified` list after a run that got through; it never
   takes another version out. Note what you saw in `unsettled`. In an installed plugin the record
   goes to your own copy in `~/Library/Application Support/AbleHands/recipes/`, which is then used
   in place of the shipped one and survives updates. `CONTRIBUTING.md` says how to send it back.
4. **Language.** Finds go by the English names of controls. In an app shown in another language
   they find nothing. Give the app English (System Settings > General > Language & Region >
   Applications). In Logic only the control bar's buttons have identifiers (`see --ids`); a menu
   row can be named by its shortcut instead of its path (`"row": "key:⌘S"`), which is the same in
   every language.
5. A `final` recipe (it deletes, sends, or closes without saving) needs `--allow-final`. Never
   add that flag to make an error go away: say what would be lost and ask.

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
- Keystrokes go to Logic only from a recipe's `type` and `key` steps (README, Guards), where no control
  can do the job: `name-marker` is one. Prefer a control whenever there is one. Real mouse events exist only in `aimedClick`, `heldMenu` and `openMenu`.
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

A small Logic window hides control bar buttons behind "more toolbar items", and recipes then find 0 controls:
at about 1,425 points wide every recipe ran, narrower hides more and more of them. The display in the control bar can also show
two "Playhead Position" groups (bars and time); the bars one holds a slider named `bar`.

In full screen the recipes work too, while Logic's own desktop is on screen: macOS lists an app's windows only for the
desktop that shows, so from another desktop Logic reads as having no windows. `read-audio-settings`, `sync-mode` and
`mmc-listen` refuse in full screen, since the settings open on the ordinary desktop and the project's window is then gone.

## Rendering a passage

`logic/render "$(logic/setting project)" NOTES.json NAME [BPM]` writes `~/Music/Logic/Bounces/NAME.wav`.
Notes are `[start s, pitch, velocity, length s, channel 1-16]`, with an optional sixth item, an
articulation name. Optional `"controls": [[s, controller, value, channel]]`. Steps inside:
`logic/tools/notes2mid.py` (one MIDI track per channel and articulation, named "Channel N" or
"Channel N Pizzicato"), `seat-import` (import, move each region to its seat at bar 1, set
articulations, delete the imported tracks), `bounce`; `export-tracks` writes every track with regions to its own WAVE file; `region-quantize`, `region-transpose` (octaves) and `region-loop` (loop, mute) change one region, `rename-region` names it. `undo` and `redo` take the word the menu shows (Renaming) and do nothing if Logic would undo something else; `go-to-marker` jumps to the next or previous marker. `metronome` and `count-in` switch those two (`state` 1 or 0). Another metre: `"signature": "3/4"` in the notes
file; Logic takes it from the imported file.

A second render into the same, untouched project re-imports only the parts whose notes changed
(state in `out/render-state.json`, checked against the regions actually on the seats). Seen: 38 s
for all 15 parts, 12 s with one part changed, 5 s with none. Reopening the project makes the next
render a full one. Moving a part costs about 1.5 s and cannot be made cheaper: Logic ignores the
vertical part of a region's position when it is set, and a track cannot be selected from its header
(only from its Mixer strip, which deselects the regions: the track first, then the region).

After a crash Logic asks at the next opening whether to open the "Auto-saved" or the "Saved" version
(two buttons of the alert). The auto-saved one held everything up to seconds before the crash.

## Recipes for the mixer, tracks and projects

| Recipe | Does | `--arg` |
|---|---|---|
| `strip-volume`, `strip-pan` | a Mixer strip's fader or pan to a value | `track`, `value` |
| `strip-volume-db` | a strip's fader to a value in dB | `track`, `db` |
| `strip-send` | a send knob on a strip that already has that send, in dB | `track`, `number`, `send`, `db`, `then` |
| `strip-mute`, `strip-solo` | a strip's mute or solo, on or off | `track`, `state` |
| `output-mute` | mute on the output strip beside the selected track's (Stereo Out if the track plays into it) | `state` |
| `rename-track` | renames track N | `number`, `name` |
| `delete-track`, `delete-tracks` | delete one empty track, or the last few (`--allow-final`) | `number`, `track`; `first`, `last`, `before` |
| `show-regions` | turns the automation view off when it hides the regions (the region recipes do this themselves) | |
| `move-region` | moves a region to another track, its start at a bar; nothing is cut, the clipboard is not used | `region`, `from_number`, `from_track`, `to_number`, `to_track`, `bar` |
| `tempo`, `cycle` | the tempo (whole bpm); Cycle from one bar to another, on or off | `bpm`; `from_bar`, `to_bar`, `state` |
| `record-track` | records on a track whose Mixer strip is selected; end with `stop` | `number`, `track`, `bar` |
| `import-midi` | a MIDI file from `~/Music/Logic/FOLDER` onto new tracks (Logic in front) | `folder`, `file`, `tempo` (`No` or `Import Tempo`) |
| `drag-mode` | whether a pasted region may overlap another (`Overlap`) or replaces it (`No Overlap`) | `mode` |
| `has-region` | checks a track holds exactly one region; it does not look at the name | `number`, `track` |
| `delete-region`, `clear-regions` | one region by name, or all regions (`--allow-final`) | `region`, `number`, `track`; none |
| `load-patch` | a sound from the Library, by name | `track`, `patch` |
| `articulation-set`, `articulation-remote`, `region-articulation` | playing styles of Studio Strings and Studio Horns tracks | see each recipe's `needs` |
| `close-library` | closes the Library pane, which makes every find slow while open | |
| `read-audio-settings` | output device, buffer size, latency | |
| `mmc-listen`, `sync-mode` | whether Logic follows MIDI Machine Control; the sync mode | `state`; `mode` |
| `close-project` | closes the project, answering the Save question (`--allow-final`) | `changes` (`Save` or `Don’t Save`) |
| `time-signature` | the project's time signature (3/4, 4/4, 5/4, 6/8, 7/8, 12/8) | `signature` |
| `metronome`, `count-in`, `solo-mode`, `replace-mode` | the control bar's buttons, on or off | `state` |
| `read-list` | prints a list editor: `Tempo` shows each change's position and BPM, `Signature` time and key, `Marker` positions, names and lengths | `list` |
| `export-selection-midi` | the selected regions to `~/Music/Logic/NAME.mid`; `logic/tools/mid2notes.py` prints its notes (tried: an import came back note for note) | `name`, `if_exists` |
| `go-to-bar` | the playhead to the start of a bar | `bar` |
| `key-signature` | the key signature, as the control bar words it ("D Minor") | `key` |
| `new-alternative` | keeps the project as it is in a new alternative before changing it; `changes` (`Save`, `Don’t Save`, `Cancel`) answers for unsaved changes in the present one | `name`, `changes` |
| `cycle-selection` | Cycle over the selected regions | |
| `read-midi-input` | prints a track's MIDI input and channel | `track` |
| `save-project` | File > Save, checked by the file's date | |
| `open-recent` | File > Open Recent, only with no project open (`--project NAME`) | `name` |
| `flashback-capture` | what was just played while stopped becomes a region on the selected track (give a new MIDI port some seconds first) | `number`, `track` |

## When a recipe fails

1. Read the failure line: it names the step and what matched (0 or several controls).
2. `bin/hands where`, then `bin/hands see --max 30000 | grep …` around the control. Is a dialog open?
   Did a pane close? Did the name change?
   If the name changes with state or language, `see --ids` shows whether the control has an
   identifier (`#text`): a find with `"id"` keeps working when the label changes.
3. Fix the find or add a `wait`, `unless`, or `only_if` step. Keep the final `expect` meaningful: it
   must prove the thing happened, by a value read back, a file date, or a measured bounce.
4. Run with `--first-run --record` (the tool then writes this version into the recipe), and note
   what was learned in the recipe's `unsettled` field. `bin/hands find-for PATH` prints a ready
   find for a control picked from `see`, by its identifier where it has one.
5. Prove sound by measuring a bounce (level per quarter second), not by assuming.

## Reference: read the file when the subject comes up

These are in `reference/` beside this file. Each records what was measured or learned the hard way,
including what did not work. Read the one that fits before you try something it covers.

- **`reference/quirks.md`**: what Logic does that will trip you, and what is still open.
  - What Logic does that will trip you
  - Open questions
- **`reference/orchestra-project.md`**: the orchestra project, a project per song, readiness for live playing, saving.
  - The orchestra project
  - Only one seat sounds live: the stack is not selected (2026-12-21)
  - Is Logic ready for live playing: `live-ready` (2026-12-21)
  - A project per song: `--file`, `live-save`, and what a copy does (2026-12-22)
  - The app may save, and its button may answer "save the changes?" (2026-12-22)
- **`reference/live-midi.md`**: what live MIDI does in Logic: key switches, controllers 7, 11 and 1, hold-only styles, the playhead.
  - Live key switches: timing does not matter much (2026-12-21)
  - MIDI volume (controller 7), measured by meter (2026-12-21)
  - Hold-only ("momentary") styles, measured (2026-12-21)
  - Expression and mod wheel (controllers 11 and 1), measured by meter (2026-12-21)
  - Playhead, Flashback Capture, and what needs the front (2026-12-21)
- **`reference/starting-and-permission.md`**: starting Logic, opening projects, its alerts, and whose Accessibility permission counts.
  - Logic frozen at start: files that are only in iCloud (2026-12-21)
  - Opening and switching projects: timings and dialogs (2026-12-22)
  - The start-up alert can come late (2026-12-22)
  - Whose Accessibility permission counts (2026-12-22)
  - After look-only lost its exceptions (2026-12-22)
