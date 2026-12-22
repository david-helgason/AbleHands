# AbleHands

AbleHands lets an AI assistant, or a plain shell script, operate Mac apps that have no real
scripting interface. It presses the app's own buttons and menus through macOS Accessibility,
checks that each step did what it should, and refuses to act when it is not sure what it is
touching.

It grew up with Ableton Live and Logic Pro: another program sends the notes over MIDI, and
AbleHands does the setting up that MIDI cannot do (tracks, sounds, inputs, saving, rendering to a
file). The tool itself is not tied to music software: `--app` points it at any Mac app.

**Status: early.** It has been used on one Mac, in depth with Ableton Live 12.4.17 Suite and Logic
Pro 13.0.1, and briefly with WhatsApp. Expect rough edges anywhere else, and please report them.

Not affiliated with Apple, Ableton or WhatsApp. Logic Pro is a trademark of Apple Inc.; Ableton
and Live are trademarks of Ableton AG.

## What it can do today

**Ableton Live** ([`ableton/`](ableton/))

- Set Live up from nothing: install and switch on the control script, pick the audio device.
- Make a set match a seat plan (start from
  [`ableton/examples/simple-seats.json`](ableton/examples/simple-seats.json)): one track per seat
  with its sound, MIDI port and channel, fader and knobs; several tracks for a seat that needs
  more than one sound.
- Render a notes file to audio, in real time or many times faster through Live's own export,
  with one file per seat if wanted.
- While playing live: change a seat's sound or playing style, read meters, start and stop.
- Open and save sets with no screen at all.

**Logic Pro** ([`logic/`](logic/))

- Build a project: tracks, sounds, MIDI input port and channel per track, articulation sets.
- Render: a notes file in, a bounced audio file out, with tempo, time signature and playing
  styles per note.
- Get ready for live playing from another program over MIDI: one track per channel, loudness by
  controller, playing styles by key-switch notes, play and stop by MIDI Machine Control, shared
  tempo by Ableton Link (Logic's own setting; no Link code is in this repository).
- Mix: volume, pan, sends, mute, solo; read each strip's peak meter.
- Open, save and close projects, and answer the alerts Logic shows on the way.

**WhatsApp** ([`whatsapp/`](whatsapp/))

- Three recipes: open your own notes chat, export the open chat, and send a note to yourself
  (that one goes through the clipboard).

## How it works

There are two ways into an app, and AbleHands uses whichever the app allows.

**Through the screen, with `bin/hands`.** This works on any Mac app. It has three layers, each
cheaper and more predictable than the next:

1. **Primitives.** Look at an app (`where`, `see`, `menus`) and act on exactly one control, found
   by kind and name (`press`, `set`, `ensure`, `choose`, `menu`, …).
2. **Recipes.** JSON files of primitive steps that end in a check. A recipe records the app
   version it was verified on and what was seen there. Running one needs no AI at all.
3. **Repair.** Only when a recipe step fails does someone, a person or a model, look at the app
   again and rewrite the recipe.

**From inside the app, where the app has a door.** Ableton Live loads control scripts, so most
of the Live work is done by a small script of our own inside Live
([`ableton/remote-script/`](ableton/remote-script/)). It answers JSON questions on a local port,
needs no Accessibility permission and works with Live in the background. `bin/hands` is used in
Live only for what a script cannot reach: the Settings window, start-up notices, the export
dialog and pack downloads.

Each app's folder has a `SKILL.md`: everything learned about driving that app, written so that
an AI assistant can read it as a skill. The quirks, dead ends and things that only look like
they work are in there.

## Why it is built this way

The design rests on one idea: **an AI should work out how to do a thing in an app once, and
after that the thing should run without it.** What was worked out is kept as a recipe that names
the controls it uses, ends in a check, and records the app version it was proven on. The model
comes back only when a recipe stops working.

The other common ways to let an AI operate a Mac app each give up something this keeps:

| Approach | What goes wrong | What AbleHands does instead |
|---|---|---|
| **A model looks at screenshots and clicks**, every time | Slow and costly per step, and never the same twice. A click lands on a spot, whatever is there now. | Known tasks run as recipes in seconds, the same way each time, with no model. Controls are found by kind and name in what the app itself reports, never by position. |
| **A tool server with a model in the loop** that offers many app actions | The model picks and chains actions by guessing, and an action that "succeeded" may have done nothing. | Every recipe ends by reading the app back. A step that cannot prove what it did fails. |
| **UI scripting with keystrokes** (AppleScript and the like) | Keys go to whatever is in front. A script written for one app version breaks silently on the next. | No keystrokes. Acting needs the right document's window, and a recipe proven on another version will not run until someone looks again. |
| **Writing the app's project files directly** | The formats are undocumented and change; a wrong byte can cost a project. | The app writes its own files, through its own buttons. |
| **The app's own scripting interface**, where there is one | Nothing: this is the best way when it exists. | It is used first. In Ableton Live nearly everything goes through a script inside Live, and the screen is touched only for what that script cannot reach. |

Three more choices follow from the same idea:

- **Refusing is a result.** One match or none: the tool never picks among several controls, never
  acts under a dialog it does not know, and never acts on a locked screen. A refusal says why, so
  whoever repairs the recipe starts from a fact.
- **What was learned is written down.** Each app's `SKILL.md` records the quirks and the dead
  ends, including what was tried and did not work. The next person or model does not pay for
  them again.
- **Small and plain.** One Swift file, no packages, JSON recipes, shell and Python scripts
  around them. Everything it does is in a log.

What it costs: each app has to be learned, a recipe has to be proven again when the app changes,
and pressing an app's buttons is slower than a real interface. Where an app offers one, use it.

## Guards

The tool is meant to be safe to hand to an agent on a machine people also use.

- A find must match **exactly one** control. None or several is a failure, never a guess.
- Acting needs `--project TEXT`, which must be part of the window's title, so a command cannot
  land on a different document than the one it was written for.
- Acting is refused while the app shows a dialog or sheet (unless the step says it is meant for
  one), and while the Mac's screen is locked.
- **Look-only** is a switch for when you want to be sure nothing is touched. While the file
  `~/Library/Application Support/AbleHands/look-only` exists, or `HANDS_LOOK_ONLY=1` is set, the
  tool reads and never acts. There are no exceptions to it. It is off unless you turn it on.
- **No keystrokes are sent, with one exception:** `download-pack` sends the Enter key to Ableton
  Live's own process, only for a focused browser row that offers a pack download or install
  (Live has no other way to start one).
- Real mouse events are a last resort for controls that ignore an Accessibility press. They are
  sent only when the app is in front, its window is on top at that point, and the app itself
  reports that very control there.
- A recipe that was never verified, or was verified on another app version, runs only with
  `--first-run`. `--dry` finds every control and does nothing.
- A recipe whose risk is `final` (it deletes, sends, or closes without saving) runs only with
  `--allow-final`.
- Every act is logged to `~/Library/Logs/AbleHands/hands.log`.

## Build and try

Needs macOS with the Swift compiler (Xcode or its command-line tools). No packages.

```bash
./build
```

The program that runs it (your terminal app) needs the Accessibility permission in System
Settings > Privacy & Security. Reading a held-open menu from the screen, a fallback used in
Logic, also needs Screen Recording.

Then ask what stands between this Mac and a working tool. It only looks:

```bash
./doctor
```

It says whether the tool is built and allowed, which versions of the apps are here against the
versions the recipes were proven on, whether the Mac's language will get in the way (finds go by
the English names of controls), and, for Live, whether the control script is installed and
answering and where your seat plan is.

Look at an app. `--app` takes its bundle id; without it the tool looks at Logic Pro.

```bash
bin/hands --app com.apple.TextEdit where
```

```bash
bin/hands --app com.apple.TextEdit see --max 200
```

```bash
bin/hands --app com.apple.TextEdit menus --under Format
```

Act, here on a document whose window title contains "notes". `--dry` finds the menu row and
does nothing; leave it out to press.

```bash
bin/hands --app com.apple.TextEdit menu "Format > Make Plain Text" --project notes --dry
```

The top of [`Sources/hands.swift`](Sources/hands.swift) lists every command and option. For
Logic start at [`logic/SKILL.md`](logic/SKILL.md), for Live at
[`ableton/SKILL.md`](ableton/SKILL.md).

## As a Claude Code plugin

The repository is also a Claude Code plugin, and its own marketplace. Installing it gives Claude
the three skills (`ablehands:ableton`, `ablehands:logic`, `ablehands:whatsapp`) and puts `hands`
on its path.

```bash
claude plugin install ablehands --marketplace david-helgason/AbleHands
```

The tool is not shipped built. The plugin builds it at the start of a session when it is
missing or older than its source (`./build --if-needed`, which does nothing otherwise), so the
first session after an install or an update has it a minute later. That needs the Swift compiler
(`xcode-select --install`). The Accessibility permission is yours to give, to the app Claude Code
runs in.

Each skill is a short core that points to reference files, read only when their subject comes up.
Keep your own seat plan in `~/Library/Application Support/AbleHands/seats.json`: the plugin's
folder is replaced on every update.

Releases are tagged, and the plugin's version changes with them: see [`CHANGELOG.md`](CHANGELOG.md).

## Recipes

```json
{
  "name": "Mute a Mixer strip",
  "app": "com.apple.logic10",
  "risk": "changes",
  "needs": ["track"],
  "verified": [{"app": "13.0.1", "macos": "27.2", "date": "2026-12-22"}],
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

**Verified versions.** `verified` lists every app version the recipe was seen to work on, and it
runs on any of them. On another version it refuses until someone runs it with `--first-run`,
watching the app. Adding `--record` to a run that gets through writes this version into the list,
so proving a recipe on your version adds to it and takes nothing away. `--report FILE` writes what
each step found, as evidence.

**Writing one.** `hands see` shows the controls; `hands find-for PATH` prints a find that names
exactly the control at that path, by its identifier where it has one, else by its name and the
nearest place around it.

**Your own copies.** A recipe at `~/Library/Application Support/AbleHands/recipes/APP/NAME.json`
is used in place of the shipped `APP/recipes/NAME.json`, and the run says so. That is where a
repair lives until it is sent back, and it survives updates of the tool.

A find names a control by `kind` and `name` (or `name_has`, `value`), can be narrowed by where
it sits (`in`, `holds`, `right_of`, `below`), and by `nth` when several are alike. `"app"` is
optional and defaults to Logic Pro.

**Identifiers.** Many controls carry an identifier the app's makers gave them, which stays the
same when the label changes with state or language. `hands see --ids` shows them as `#text`.
A find with `"id"` must match that identifier. Its `name` is then asked only when several
controls share the id; a single control with the id is taken whatever it is labelled now, and
the tool says and logs the difference. It is still one control or a failure.

**Risk.** Every recipe says what running it risks:

| `"risk"` | Meaning | To run it |
|---|---|---|
| `reads` | leaves everything as it was | nothing extra |
| `changes` | alters the document in a way that can be put back (the default when nothing is said) | nothing extra |
| `final` | cannot be taken back: it deletes, sends, or closes without saving | `--allow-final` |

The risk is printed with the recipe's name on every run, dry runs included.

## What is general and what is not

- **General:** looking, finding, pressing, setting, choosing from pop-ups and menus, filling the
  text field that has the cursor, waiting and checking, recipes, all the guards.
- **Logic-only, and harmless elsewhere:** `select` (a Mixer strip), `--each-track`, the check
  that a project was saved, and two audio-device alerts the tool answers by itself.
- **Live-only:** `download-pack`, and the way the tool reads Live's pop-up menus.
- **How far it is tested:** Logic has 43 recipes, nearly all run live at least once. Live is
  driven mostly by its script, checked by renders and meter readings. WhatsApp has three
  recipes. On other apps only looking has been tried. Expect to learn each app's quirks the way
  the `SKILL.md` files record them.

## Layout

| Path | What |
|---|---|
| `Sources/hands.swift` | the tool, one file |
| `build` | builds `bin/hands`, and signs it if you name a signing identity; `--if-needed` builds only when the source is newer |
| `doctor` | checks this Mac: permission, apps and versions, language, Live's script (looks only) |
| `checks/recipes.py`, `.github/workflows/` | the form of every recipe, seat plan and manifest, checked on each push together with a build |
| `.claude-plugin/`, `hooks/` | the Claude Code plugin: manifest, marketplace entry, and the session-start build |
| `logic/SKILL.md`, `logic/reference/` | driving Logic Pro: the rules and the way in, then what was learned, by subject |
| `logic/recipes/` | verified recipes for Logic |
| `logic/render`, `seat-import`, `seat-add`, `seat-ports`, `walk-inputs`, `live-ready`, `live-save` | scripts that chain recipes: notes in, audio file out; set up and re-point tracks; check Logic is ready for live notes; save the project |
| `logic/tools/` | small helpers: notes to MIDI file, test MIDI senders, play and stop by MMC, level meter, patch readers |
| `logic/studies/` | testing only: open questions about Logic as ready-to-run experiments, and the aids they use. Not needed to use the tool. |
| `logic/examples/`, `ableton/examples/showpiece.json` | note files to render |
| `logic/settings.json` | names that differ per setup (project, MIDI port); override in `settings.local.json` |
| `ableton/SKILL.md`, `ableton/reference/` | driving Ableton Live: the commands and the seat plan, then what was learned, by subject |
| `ableton/remote-script/` | the control script that runs inside Live |
| `ableton/ask`, `reload` | one question to that script; load its new code without restarting Live |
| `ableton/live-setup`, `live-seats`, `live-ready`, `live-open`, `live-save` | set Live up, make the set match the seat plan, check it is listening, open and save sets |
| `ableton/live-sound`, `live-style` | change a seat's sound or playing style while it is played |
| `ableton/render`, `export` | notes in, audio file out; Live's own export dialog, driven by the tool |
| `ableton/examples/*seats*.json`, `ableton/plan.py` | seat plans to start from (a simple one, and a full orchestra that needs Live Suite's packs), and where your own plan is looked for |
| `whatsapp/` | three recipes and what was learned |

## More apps, recipes and learnings are welcome

Pull requests are welcome, and [`CONTRIBUTING.md`](CONTRIBUTING.md) has the steps. If you teach AbleHands another app, learn something new about one it
knows, or find it failing on your Mac or your version of an app, please send it back as a pull
request or an issue:

- **A new app**: a folder beside `logic/`, with its recipes and a `SKILL.md` that records what
  the app does that will trip the next person.
- **Recipes**: each ends in a check, and carries `risk`, `verified` (the app versions it was run
  on, written by `--record`) and `unsettled` (what you saw there).
- **A verification on your version** of an app is a contribution by itself: one line in a recipe.
- **Learnings**: quirks, dead ends and things that only look like they work are as useful as
  recipes. Add them to the app's `SKILL.md`.
- **The tool itself**: keep the guards. A change that makes it guess, or act where it used to
  refuse, needs a very good reason.

## Thanks

AbleHands was started after studying [logic-pro-mcp](https://github.com/koltyj/logic-pro-mcp)
by Kolton Jacobs (MIT licence), by way of the
[MongLong0214 fork](https://github.com/MongLong0214/logic-pro-mcp). No code was taken from
either, but they showed what Logic lets Accessibility reach and where it does not, and that
Logic 13 takes track selection only from the Mixer.

## Licence

MIT. See [`LICENSE`](LICENSE).
