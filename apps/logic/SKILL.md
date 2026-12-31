---
name: logic
description: Control Logic Pro with the AbleHands tool (bin/hands) and the recipes in apps/logic/ - set up tracks and sounds, import MIDI onto orchestral seats, set articulations, bounce audio. Use when asked to make Logic do something, to render a passage through the orchestra project, or when a recipe fails and must be repaired.
---

# Logic Pro with AbleHands

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/../..` (also when this is installed as a
Claude Code plugin), and the paths in this file are from there unless they say otherwise. The tool is
`bin/hands`; if it is not there yet, build it once with `./build` in the root (needs the Swift
compiler; `bin/hands read-selftest` then says "19 of 19"). The program that runs it needs the Accessibility permission (System Settings > Privacy
& Security); never grant it yourself.

Here AbleHands does the Logic setup that MIDI cannot: it finds one control by kind and name, acts on it, and checks
the result. This file is how to work. The rest is in two places; read them when you need them:

- **[`ABILITIES.md`](ABILITIES.md): what can be done.** Every recipe with its arguments and every command, grouped by what
  a person would ask for. Look here before writing anything new. It is long: search it for the word you need.
- **Tracks ending in "(yours)" belong to the user:** do not change them. Mark one with `rename-track` ("Violins I" to "Violins I (yours)"), take it back by
  renaming it again. Finding a track by its plain name then fails, which is meant; do not go round it by the number.
- **[`LEARNINGS.md`](LEARNINGS.md): what Logic does.** What will trip you, by subject. Read the section that fits before you touch
  that part of Logic, and first when something behaves strangely.

## How to work

1. **Run a recipe** when there is one; no model is in the loop:
   `bin/hands run apps/logic/recipes/NAME.json --project "text in window title" --arg key=value`. A step `"do": "use"` stands for a shared block
   in `apps/logic/blocks/`; `bin/hands steps FILE` prints the recipe in full.
   A recipe can also run others (`run`) and repeat steps over a list (`each`); `bin/hands plan FILE --arg key=value` prints all it would do, without Logic.
   For plug-ins on several tracks use one `plug-in-chains` with the whole list instead of many single runs.
2. **Chain recipes with the commands** in `apps/logic/commands/` (`render`, `seat-add`, `live-ready` …).
3. **Repair** only when a recipe step fails: look at Logic (`bin/hands see`, `where`, `attrs`, `rows`) and rewrite the
   recipe. Each carries `verified` (the versions it was proven on) and `unsettled` (what was seen there): read it before a
   change, update it after.

Before a long stretch of work with plug-ins in a Logic that has run for hours: `apps/logic/commands/wear`.

Before a live step:

- `bin/hands where`. If it lists only `Application "Logic Pro"` and no window, the display is off or the screen is
  locked: stop and ask, do not debug.
- If anything is slow or fails strangely, suspect the audio-device alert first (`where` shows it).
- Most menu and pop-up steps need Logic in front. If the user starts typing elsewhere, the recipe stops; that is not a
  bug. Clean up what was left and run again.
- Before work that takes several commands, claim the app: `./busy.py take logic "what" --minutes 10`, and
  `./busy.py release logic` after.

## Rules that are not negotiable

- A find must match exactly one control. None or several is a failure, never a guess.
- Acting needs `--project TEXT` (contained in the window title) or `--no-project` (Logic has no window).
- Acting is refused while `~/Library/Application Support/AbleHands/look-only` exists (or `HANDS_LOOK_ONLY=1`). It is
  off as a rule and has no exceptions: make the file when nothing may be touched.
- Acting is refused while Logic shows a dialog or sheet, except steps marked `in_dialog` and the two known audio
  alerts, which the tool answers itself.
- Keystrokes go to Logic only from a recipe's `type` and `key` steps, where no control can do the job. Real mouse
  events exist only in `aimedClick`, `heldMenu` and `openMenu`.
- Never click Allow on a permission prompt. Downloads need the user's yes each time.
- A new or changed recipe runs only with `--first-run` until it has passed live; `--dry` finds everything and does nothing.
- Every recipe carries `"risk"`: `reads`, `changes` or `final`. A `final` one (it deletes, sends, or closes without
  saving) needs `--allow-final`. Mark a new recipe honestly.
- Work on scratch projects or the orchestra template. If the open project is anything else, ask.
- Every act is logged to `~/Library/Logs/AbleHands/hands.log`. Read its tail first when something is odd.

## Rendering a passage

`apps/logic/commands/render "$(apps/logic/commands/setting project)" NOTES.json NAME [BPM]` writes `~/Music/Logic/Bounces/NAME.wav`.
Notes are `[start s, pitch, velocity, length s, channel 1-16]`, with an optional sixth item, an articulation name.
Optional: `"controls": [[s, controller, value, channel]]`, `"signature": "3/4"`, `"markers": [[seconds, "name"]]`.
Inside: `apps/logic/tools/notes2mid.py` (one MIDI track per channel and articulation, named "Channel N" or "Channel N
Pizzicato"), `seat-import` (import, move each region to its seat at bar 1, set articulations, delete the imported
tracks), `bounce`. The project it plays on: [`reference/orchestra-project.md`](reference/orchestra-project.md).

## On another Mac, another app version or another language

This was made on one Mac. Before the first act anywhere else:

1. Run `./doctor` in the repository root (or `bin/hands doctor`). It only looks. It says whether
   the tool is built, whether Accessibility is allowed, which app versions are here against the
   versions the recipes were proven on, and whether the Mac's language will get in the way.
2. **Dry first.** Run a recipe with `--dry` before running it for real: it finds every control and
   does nothing. A control it cannot find is where the app differs here.
3. **The version wall.** `apps/logic/commands/qualify` proves the recipes that work on an empty project, on a throwaway one, and records
   them (start with no project open, and leave the Mac alone while it runs). For the others: a recipe proven on another version refuses to run. That is on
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
5. Never add `--allow-final` to make an error go away: say what would be lost and ask.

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

## After you learn something

What a recipe or command does is written in it, and `checks/abilities.py` then rewrites `ABILITIES.md`; a new one also
needs its line in `apps/logic/abilities.json`. What Logic does goes into `LEARNINGS.md`: change the entry that is there rather than
adding a second one. Long measurements go to `reference/`, with one line in `LEARNINGS.md` that says what they showed.

## Reference: the evidence behind the learnings

- [`reference/orchestra-project.md`](reference/orchestra-project.md): the orchestra project, a project per song, `live-ready`, `live-save` and `live-quit`.
- [`reference/live-midi.md`](reference/live-midi.md): measurements of key switches, controllers 7, 11 and 1, and hold-only styles.
- [`reference/starting-and-permission.md`](reference/starting-and-permission.md): starting and switching projects, timed; the start-up alerts; the permission.
