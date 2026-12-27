---
name: ableton
description: Control Ableton Live with AbleHands - a control script inside Live plus bin/hands for the screen. Set Live up, make a set match a seat plan (tracks, sounds, MIDI port and channel), render notes to audio, change sounds and playing styles while playing, open and save sets. Use when asked to make Ableton Live do something.
---

# Ableton Live with AbleHands

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/../..` (also when this is installed as a
Claude Code plugin), and paths in this file that start with a script name (`ask`, `render`, `live-seats`, …) are in
`apps/ableton/commands/`. The tool is `bin/hands`; if it is not there yet, build it once with `./build` in the root (needs the Swift
compiler). The program that runs it needs the Accessibility permission (System Settings > Privacy
& Security); never grant it yourself.

This file is how to work. The rest is in two places; read them when you need them:

- **[`ABILITIES.md`](ABILITIES.md): what can be done.** Every command and every question to the script inside Live, grouped by
  what a person would ask for. Look here before writing anything new. It is long: search it for the word you need.
- **[`LEARNINGS.md`](LEARNINGS.md): what Live does.** What will trip you, by subject. Read the section that fits before you touch that
  part of Live, and "Why something is silent" first when there is no sound.

Two ways in, used together:

1. **A script of our own inside Live** (`remote-script/AbleHands/`, a control surface script in
   Live's own Python 3.11). It answers questions on 127.0.0.1 (UDP 19741): what tracks there are,
   whether the seats are listening; and it makes tracks, sets their MIDI input, channel and
   monitoring, loads built-in instruments, writes notes into clips, starts and stops. No screen
   control, no Accessibility permission, Live need not be in front.
2. **`bin/hands --app com.ableton.live`** for the few things a script cannot do: Live's Settings
   (switching the script on, the audio device), start-up notices, quitting, the browser's packs.
   Live 12 describes nearly all of its window to Accessibility (control bar, browser, tracks,
   clip slots, Settings).

## How to work

- **Nothing set up yet:** `apps/ableton/commands/live-setup PORT NAME:CHANNEL[:INSTRUMENT] ...` does everything: installs the script, starts Live,
  switches the script on, makes the tracks. With a seat plan, `apps/ableton/commands/live-seats` then makes the set match it.
- **Is Live listening?** `apps/ableton/commands/live-ready PORT NAME:CHANNEL ...` looks; `--fix` puts it right by script only.
- **One thing in the open set:** `apps/ableton/commands/ask '{"ask": ...}'`. Prefer it to anything on screen.
- **Notes to an audio file:** `apps/ableton/commands/render NOTES.json|SONG.mid OUT.wav`, in real time with no sound in the room, or
  with `--fast` through Live's own export. Read `"set_aside"`, `"silent_seats"`, `"all_silent"` and `"automation_ignored"` in the answer.
- **The whole piece at once:** `read-notes --all`, `edit-notes`, `import-midi`, `export-midi`, `fade-out`. Before a large change keep a version of the
  set with `set-versions --keep LABEL` (as it was last saved).
- **Changes over time:** `automate` draws them on a track without playing. Main (its tempo too), groups and returns need `--play`: Live plays the stretch
  aloud once. To take that back undo as many steps as `"undo_steps"` says; one alone can leave Main silent.
- **How a command is called** and what it answers is at the top of its file. Each prints one JSON line; the exit code is 0 done, 1 not, 2 Live does not answer.

Before you act:

- **Claim the app** for work that takes several commands: `./busy.py take live "what" --minutes 10`, and `./busy.py
  release live` after. Commands that change the set or press things on screen claim it themselves, and refuse while
  another program holds it.
- **Tracks ending in "(yours)" belong to the user:** nothing writes to them (`apps/ableton/commands/yours`). Every other track may be rewritten. Do not send
  `anyway=true` unless the user asked for that change to that track.
- **Look at what is open:** is it playing, whose set is it, does it have unsaved work? Try things in a scratch set
  (`live-open --new NAME`).
- Do not pick sounds for the user unless asked. Say what is missing.
- Every pack download needs the user's yes. Never click Allow on a permission prompt.

## On another Mac, another app version or another language

This was made on one Mac. Before the first act anywhere else:

1. Run `./doctor` in the repository root (or `bin/hands doctor`). It only looks. It says whether
   the tool is built, whether Accessibility is allowed, which app versions are here against the
   versions the recipes were proven on, and whether the Mac's language will get in the way.
2. **Dry first.** Most of the work in Live goes through the script inside it, which has no dry
   mode: use `--look` where a command has it (`live-seats --look`) and work in a scratch set. Where
   `bin/hands` is used, run a recipe or command with `--dry` before running it for real: it finds every control and
   does nothing. A control it cannot find is where the app differs here.
3. **The version wall.** A recipe proven on another version of the app refuses to run. That is on
   purpose. To prove it again: run it with `--dry`, repair any find that fails, run it once with `--first-run --record` on a scratch document while watching the app. `--record`
   adds this app version to the recipe's `verified` list after a run that got through; it never
   takes another version out. Note what you saw in `unsettled`. In an installed plugin the record
   goes to your own copy in `~/Library/Application Support/AbleHands/recipes/`, which is then used
   in place of the shipped one and survives updates. `CONTRIBUTING.md` says how to send it back.
4. **Language.** Live has its own language setting (Settings > Display & Input). Everything done
   by the script inside Live works in any language. The two commands that press things on screen,
   `export` (so `render --fast`) and `live-setup`, find their controls by Live's identifiers and
   open their dialogs by the shortcut of the menu row (`key:⇧⌘R`, `key:⌘,`), so they work whatever
   Live shows: proven by a whole fast export with seat files in each of Live's seven languages
   (German 2026-12-22; French, Spanish, Italian, Japanese, Chinese 2026-12-23). What a switch *shows* is
   still a word in Live's language ("Aus" for "Off"); `export` knows the words of all seven
   languages Live 12.4.17 offers, each read from the dialog (French and Spanish show "Off"/"On";
   German Aus/An, Italian No/Sì, Japanese オフ/オン, Chinese 关/开), and stops at a word it does not know. For your own finds:
   `bin/hands see --ids` shows the identifiers, `hands menus` the shortcuts.
5. Never add `--allow-final` to make an error go away: say what would be lost and ask.

## The seat plan

A seat plan is a JSON file that says which seats there are: name, MIDI channel, sound and fader
each, the MIDI port the notes arrive on, and optionally knobs, playing styles and a reverb bus.
`live-seats`, `live-style` and `render` look for it in this order: the file named on the command
line; the file named by `HANDS_SEATS`; `~/Library/Application Support/AbleHands/seats.json`;
`apps/ableton/seats.json` (not shipped). With none they stop and say so.

Start from `apps/ableton/examples/simple-seats.json`: three seats on Drift, an instrument every edition
of Live 12 has. `apps/ableton/examples/orchestra-seats.json` is a full orchestra and needs Live Suite's
orchestral packs and the Spitfire quartet racks. A sound the plan names that this Live does not
have is reported by name; `apps/ableton/commands/live-sound` finds what is there, and what `save-sound` kept.

## After you learn something

What a command or question does is written at its top or beside it in the script, and `checks/abilities.py` then rewrites `ABILITIES.md`;
a new one also needs its line in `apps/ableton/abilities.json`. What Live does goes into `LEARNINGS.md`: change the entry that is there
rather than adding a second one. Long measurements go to `reference/`, with one line in `LEARNINGS.md` that says what they showed.

## Reference: the evidence behind the learnings

- [`reference/script.md`](reference/script.md): what a script inside Live can and cannot do, a whole request from start to end, what was tried.
- [`reference/rendering.md`](reference/rendering.md): both ways of rendering, the export dialog, levels, what a render leaves, what was left on.
- [`reference/sets-and-settings.md`](reference/sets-and-settings.md): sets, several tracks per seat, the settings window, ports, crashes, the set file.
- [`reference/orchestra-sounds.md`](reference/orchestra-sounds.md): the orchestral sounds measured: styles, loudness, knobs, stage layout.
- [`reference/packs.md`](reference/packs.md): finding, downloading and installing packs.
- [`reference/effect-controls.json`](reference/effect-controls.json): the controls of 14 of Live's own effects: names, first values, choices, ranges.
