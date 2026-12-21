# FooHands

A small command-line tool for touching Mac apps through Accessibility, built so that an AI
assistant (or a shell script) can operate an app that has no real scripting interface, without
guessing and without a model in the loop for things that are already known to work.

It grew up controlling Logic Pro, and everything it has learned about Logic lives in
[`logic/`](logic/). The tool itself is not tied to Logic: `--app` points it at any app. A second
app, WhatsApp, has a first small folder in [`whatsapp/`](whatsapp/). A third, Ableton Live, is in
[`ableton/`](ableton/): there most of the work is done by a small script of our own inside Live, and
the tool only does what a script cannot (Live's settings and start-up notices).

**Status: early, and not broadly tested.** It has been used on one Mac, in depth with one app
(Logic Pro 13.0.1) and briefly with a second (WhatsApp: finding and opening things, and one message sent to
the owner's own notes). Expect rough edges anywhere else, and please report them.

Not affiliated with Apple. Logic Pro is a trademark of Apple Inc.

## The idea

Three layers, each cheaper and more predictable than the one below it:

1. **Primitives** (`bin/hands`). Look at an app (`where`, `see`, `menus`) and act on exactly one
   control found by kind and name (`press`, `set`, `ensure`, `choose`, `menu`, …).
2. **Recipes**. JSON files of primitive steps that end in a check. A recipe records the app
   version it was verified on and what was seen there. Running one needs no AI at all.
3. **Repair**. Only when a recipe step fails does someone (a person or a model) look at the app
   again and rewrite the recipe.

## Guards

The tool is meant to be safe to hand to an agent on a machine people also use.

- A find must match **exactly one** control. None or several is a failure, never a guess.
- Acting needs `--project TEXT`, which must be part of the window's title, so a command cannot
  land on a different document than the one it was written for.
- **Look-only**: while `~/Library/Application Support/FooHands/look-only` exists (or
  `HANDS_LOOK_ONLY=1`), the tool reads and never acts. Two narrow, logged exceptions, both for
  an app that owns the documents it works on: `HANDS_USER_PRESSED=1` (its "set up" button: choose
  a strip, show the Mixer, answer known alerts and the save question) and `HANDS_APP_SAVE=1`
  (File > Save). See `logic/live-ready` and `logic/live-save`.
- Acting is refused while the app shows a dialog or sheet (unless the step says it is meant for
  one), and while the Mac's screen is locked.
- **No keystrokes are sent, with one exception:** `download-pack` sends the Enter key to Ableton Live's
  own process, only for a browser row that says "press Enter to start downloading" and only when
  that row has the focus (Live offers no other way to start a pack download). Real mouse events are a last resort for controls that ignore
  an Accessibility press, and are sent only when the app is in front, its window is on top at
  that point, and the app itself reports that very control there.
- A recipe that was never verified, or was verified on another app version, runs only with
  `--first-run`. `--dry` finds every control and does nothing.
- Every act is logged to `~/Library/Logs/FooHands/hands.log`.

## Build and try

Needs macOS with the Swift compiler (Xcode or its command-line tools). No packages.

```bash
./build
```

The program that runs it (your terminal app) needs the Accessibility permission in System
Settings > Privacy & Security. Reading a held-open menu from the screen, a fallback used in
Logic, also needs Screen Recording.

```bash
bin/hands --app com.apple.TextEdit where
```

```bash
bin/hands --app com.apple.TextEdit see --max 200
```

```bash
bin/hands --app com.apple.TextEdit menus --under Format
```

Acting, once you have turned look-only off, for a document whose window title contains "notes":

```bash
bin/hands --app com.apple.TextEdit menu "Format > Make Plain Text" --project notes --dry
```

The top of [`Sources/hands.swift`](Sources/hands.swift) lists every command and option.

## Recipes

```json
{
  "name": "Mute a Mixer strip",
  "app": "com.apple.logic10",
  "needs": ["track"],
  "verified_on": "13.0.1",
  "unsettled": "what was seen on that version, for whoever repairs this later",
  "steps": [
    {"do": "ensure", "find": {"kind": "Button", "name": "mute",
       "in": [{"kind": "LayoutItem", "holds": [{"kind": "TextField", "name": "name", "value": "{{track}}"}]}]},
     "is": "on"},
    {"do": "expect", "find": {"kind": "Button", "name": "mute", "value": "on"}}
  ]
}
```

```bash
bin/hands run RECIPE.json --project "text in the window title" --arg track=Flute
```

A find names a control by `kind` and `name` (or `name_has`, `value`), can be narrowed by where
it sits (`in`, `holds`, `right_of`, `below`), and by `nth` when several are alike. `"app"` is
optional and defaults to Logic Pro.

## What is general and what is not

- General: looking, finding, pressing, setting, choosing from pop-ups and menus, filling the
  text field that has the cursor, waiting and checking, recipes, all the guards.
- Logic-only, and harmless elsewhere: `select` (a Mixer strip), `--each-track`, the check that
  a project was saved, and two audio-device alerts the tool answers by itself.
- **Tested in depth only on Logic Pro 13.0.1, on one Mac** (43 recipes, nearly all run live at least
  once). WhatsApp has three recipes; on other apps only looking has been tried. Expect to learn each app's quirks the way
  `logic/SKILL.md` records Logic's; that file is the best guide to what such quirks look like.

## What it can do in Logic Pro today

- Build a project: tracks, sounds, MIDI input port and channel per track, articulation sets.
- Render: a notes file in, a bounced audio file out, with tempo, time signature and playing
  styles per note.
- Play live from another program over MIDI: one track per channel, loudness by controller,
  playing styles by key-switch notes, play and stop by MIDI Machine Control, shared tempo by
  Ableton Link (Logic's own setting; no Link code is in this repository).
- Mix: volume, pan, sends, mute, solo; read each strip's peak meter.

Details, limits and the many things Logic does that will trip you are in
[`logic/SKILL.md`](logic/SKILL.md).

## More apps, recipes and learnings are welcome

Pull requests are welcome. Logic Pro is only the first app: if you teach FooHands another one,
learn something new about Logic, or find it failing on your Mac or your version of an app,
please send it back as a pull request or an issue:

- **A new app**: a folder beside `logic/`, with its recipes and a `SKILL.md` that records what
  the app does that will trip the next person.
- **Recipes**: each ends in a check, and carries `verified_on` (the app version you ran it on)
  and `unsettled` (what you saw there).
- **Learnings**: quirks, dead ends and things that only look like they work are as useful as
  recipes. Add them to the app's `SKILL.md`.
- **The tool itself**: keep the guards. A change that makes it guess, or act where it used to
  refuse, needs a very good reason.

## Thanks

FooHands was started after studying [logic-pro-mcp](https://github.com/koltyj/logic-pro-mcp)
by Kolton Jacobs (MIT licence), by way of the
[MongLong0214 fork](https://github.com/MongLong0214/logic-pro-mcp). No code was taken from
either, but they showed what Logic lets Accessibility reach and where it does not, and that
Logic 13 takes track selection only from the Mixer.

## Licence

MIT. See [`LICENSE`](LICENSE).

## Layout

| Path | What |
|---|---|
| `Sources/hands.swift` | the tool, one file |
| `build` | builds `bin/hands` |
| `logic/SKILL.md` | everything learned about driving Logic Pro, written as an agent skill |
| `logic/recipes/` | verified recipes for Logic |
| `logic/render`, `seat-import`, `seat-add`, `seat-ports`, `walk-inputs`, `live-ready`, `live-save` | scripts that chain recipes: notes in, audio file out; set up and re-point tracks; check Logic is ready for live notes, save the project |
| `logic/tools/` | small helpers: notes to MIDI file, live MIDI senders, play and stop by MMC, level meter, patch readers |
| `logic/studies/` | testing: open questions about Logic as ready-to-run experiments, and the aids they use (a wrapper for live runs, a script that asks a listening model what a render sounds like). Not needed to use the tool. |
| `logic/examples/` | note files to render |
| `whatsapp/` | a first look at a second app: one recipe and what was learned |
| `logic/settings.json` | names that differ per setup (project, MIDI port); override in `settings.local.json` |
