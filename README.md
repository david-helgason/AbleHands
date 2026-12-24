# AbleHands

AbleHands lets an AI assistant, or a plain shell script, operate Mac apps that have no real
scripting interface. It presses the app's own buttons and menus through macOS Accessibility,
checks that each step did what it should, and refuses to act when it is not sure what it is
touching.

It grew up with Ableton Live and Logic Pro: another program sends the notes over MIDI, and
AbleHands does the setting up that MIDI cannot do (tracks, sounds, inputs, saving, rendering to a
file). The tool itself is not tied to music software: `--app` points it at any Mac app.

**Status: early.** It has been used on one Mac, in depth with Ableton Live 12.4.17 Suite and Logic
Pro 13.0.1, and briefly with WhatsApp. Every recipe says which app versions it was proven on and
refuses to run on any other until someone proves it there. Expect rough edges, and please send
back what you find: [`CONTRIBUTING.md`](CONTRIBUTING.md).

Not affiliated with Apple, Ableton or WhatsApp. Logic Pro is a trademark of Apple Inc.; Ableton
and Live are trademarks of Ableton AG.

## Contents

- [Get it](#get-it): as a Claude Code plugin, or as a folder
- [What it can do today](#what-it-can-do-today)
- [How it works](#how-it-works) and [why it is built this way](#why-it-is-built-this-way)
- [Guards](#guards)
- [Recipes](#recipes): finds, verified versions, risk, your own copies
- [Seat plans](#seat-plans-ableton-live) for Ableton Live
- [Sending something back](#sending-something-back)
- [Layout](#layout)

## Get it

Needs macOS and the Swift compiler (`xcode-select --install`). There are no packages.

### As a Claude Code plugin

```bash
claude plugin install ablehands --marketplace david-helgason/AbleHands
```

That gives Claude four skills (`ablehands:ableton`, `ablehands:logic`, `ablehands:whatsapp`,
`ablehands:textedit`) and
puts `hands` on its path.

- **It builds itself.** The tool is shipped as source. At the start of a session the plugin
  builds it if it is missing or older than its source, and does nothing otherwise. The first
  session after an install or an update has the tool about a minute later.
- **The skills are short.** Each is a core of a few pages that points to reference files, read
  only when their subject comes up.
- **Your things live outside the plugin**, because its folder is replaced on every update: your
  seat plan, your own copies of recipes, the log and the look-only switch are all under
  `~/Library/Application Support/AbleHands/` and `~/Library/Logs/AbleHands/`.
- **Versions.** Releases are tagged and listed in [`CHANGELOG.md`](CHANGELOG.md); the plugin
  updates when the version changes.

### As a folder

```bash
git clone https://github.com/david-helgason/AbleHands.git
```

```bash
./build
```

`./build --if-needed` builds only when the source is newer than the tool. If you name a signing
identity (see the top of [`build`](build)), the tool is signed with it, and an Accessibility
permission given to `bin/hands` itself survives the next build.

### Then, either way

**Give the permission.** The app that runs the tool (your terminal, or Claude) needs
Accessibility in System Settings > Privacy & Security. Only you can give it. Reading a held-open
menu from the screen, a fallback used in Logic, also needs Screen Recording.

**Ask the doctor.** It only looks, and says what stands between this Mac and a working tool:

```bash
./doctor
```

It reports whether the tool is built and allowed, whether the screen is locked or look-only is
on, whether the Mac's language will get in the way (finds go by the English names of controls),
which app versions are here against the versions the recipes were proven on, which recipes you
have your own copies of, and for Live whether the control script is installed and answering and
where your seat plan is. `bin/hands doctor` runs the same.

**Look at an app.** `--app` takes a bundle id; without it the tool looks at Logic Pro.

```bash
bin/hands --app com.apple.TextEdit where
```

```bash
bin/hands --app com.apple.TextEdit see --max 200
```

```bash
bin/hands --app com.apple.TextEdit menus --under Format
```

**Act**, here on a document whose window title contains "notes". `--dry` finds the menu row and
does nothing; leave it out to press.

```bash
bin/hands --app com.apple.TextEdit menu "Format > Make Plain Text" --project notes --dry
```

The top of [`Sources/hands.swift`](Sources/hands.swift) lists every command and option. For Live
start at [`ableton/SKILL.md`](ableton/SKILL.md), for Logic at [`logic/SKILL.md`](logic/SKILL.md).

## What it can do today

Each app has a page that lists everything it can do, where it stops and what was learned:
[Ableton Live](ableton/abilities.html), [Logic Pro](logic/abilities.html), [WhatsApp](whatsapp/abilities.html) and
[TextEdit](textedit/abilities.html). Open them in a browser from your copy of the folder. The words are in each app's
`abilities.json`; `checks/abilities.py` writes the pages. In short:

**Ableton Live** ([`ableton/`](ableton/))

- Set Live up from nothing: install and switch on the control script, pick the audio device.
- Make a set match a [seat plan](#seat-plans-ableton-live): one track per seat with its sound,
  MIDI port and channel, fader and knobs; several tracks for a seat that needs more than one
  sound.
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

**TextEdit** ([`textedit/`](textedit/))

- The starter: seven small recipes (new document, put text in, read it, bold, save under a name,
  close saving, close without saving)
  on an app every Mac has, with how each was made. Try the tool here first, and copy the pattern
  for a new app.

## How it works

There are two ways into an app, and AbleHands uses whichever the app allows.

**Through the screen, with `bin/hands`.** This works on any Mac app. It has three layers, each
cheaper and more predictable than the next:

1. **Primitives.** Look at an app (`where`, `see`, `menus`) and act on exactly one control, found
   by its kind and its name or identifier (`press`, `set`, `ensure`, `choose`, `menu`, …).
2. **Recipes.** JSON files of primitive steps that end in a check. A recipe lists the app
   versions it was proven on and what was seen there. Running one needs no AI at all.
3. **Repair.** Only when a recipe step fails does someone, a person or a model, look at the app
   again and rewrite the recipe.

**From inside the app, where the app has a door.** Ableton Live loads control scripts, so most
of the Live work is done by a small script of our own inside Live
([`ableton/remote-script/`](ableton/remote-script/)). It answers JSON questions on a local port,
needs no Accessibility permission and works with Live in the background. `bin/hands` is used in
Live only for what a script cannot reach: the Settings window, start-up notices, the export
dialog and pack downloads.

**What was learned is kept as skills.** Each app's folder has a `SKILL.md`, written so that an AI
assistant can read it as a skill: the rules and the way in. Beside it, `reference/` holds what
was measured or learned the hard way, by subject, including the dead ends and the things that
only look like they work.

## Why it is built this way

The design rests on one idea: **an AI should work out how to do a thing in an app once, and
after that the thing should run without it.** What was worked out is kept as a recipe that names
the controls it uses, ends in a check, and lists the app versions it was proven on. The model
comes back only when a recipe stops working.

The other common ways to let an AI operate a Mac app each give up something this keeps:

| Approach | What goes wrong | What AbleHands does instead |
|---|---|---|
| **A model looks at screenshots and clicks**, every time | Slow and costly per step, and never the same twice. A click lands on a spot, whatever is there now. | Known tasks run as recipes in seconds, the same way each time, with no model. Controls are found by kind, name or identifier in what the app itself reports, never by position. |
| **A tool server with a model in the loop** that offers many app actions | The model picks and chains actions by guessing, and an action that "succeeded" may have done nothing. | Every recipe ends by reading the app back. A step that cannot prove what it did fails. |
| **UI scripting with keystrokes** (AppleScript and the like) | Keys go to whatever is in front. A script written for one app version breaks silently on the next. | Keys only where no control can do it, aimed and checked (see Guards). Acting needs the right document's window, and a recipe will not run on an app version nobody has proven it on. |
| **Writing the app's project files directly** | The formats are undocumented and change; a wrong byte can cost a project. | The app writes its own files, through its own buttons. |
| **The app's own scripting interface**, where there is one | Nothing: this is the best way when it exists. | It is used first. In Ableton Live nearly everything goes through a script inside Live, and the screen is touched only for what that script cannot reach. |

Four more choices follow from the same idea:

- **Refusing is a result.** One match or none: the tool never picks among several controls, never
  acts under a dialog it does not know, and never acts on a locked screen. A refusal says why, so
  whoever repairs the recipe starts from a fact.
- **Proof is recorded, not claimed.** The tool itself writes "verified on this version" into a
  recipe, and only after a run that reached its closing check.
- **What was learned is written down.** The skills and their reference files record the quirks
  and the dead ends. The next person or model does not pay for them again.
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
- **Keystrokes are a last resort,** for what no control can do (typing a marker's name). Only a
  recipe's `type` and `key` steps send them, and only:
  - to the controlled app's own process, with that app in front;
  - when the keyboard is in the very field or control the step names (letters elsewhere would be
    shortcuts), and the recipe goes on to read the app back;
  - as text without line breaks, or one of Escape, Return, Tab, Delete and select-all;
  - never into a password field or while a password prompt is up, never Return to a dialog, and
    never Return in a messaging app, where it sends.
  Each is logged, text included. Apart from those steps, `download-pack` sends Enter to Ableton
  Live for a browser row that offers a pack download.
- Real mouse events are a last resort for controls that ignore an Accessibility press. They are
  sent only when the app is in front, its window is on top at that point, and the app itself
  reports that very control there.
- A recipe that was never verified, or not on this version of the app, runs only with
  `--first-run`. `--dry` finds every control and does nothing.
- A recipe whose risk is `final` (it deletes, sends, or closes without saving) runs only with
  `--allow-final`.
- Every act is logged to `~/Library/Logs/AbleHands/hands.log`.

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

`"app"` is optional and defaults to Logic Pro. The options of `run`:

| Option | What it does |
|---|---|
| `--arg key=value` | fills `{{key}}` in the steps |
| `--dry` | finds every control and does nothing |
| `--first-run` | lets a recipe run that was never proven on this app version; watch the app |
| `--record` | after a run that reached its closing check, writes this app version into `verified` |
| `--report FILE` | also writes what each step found to FILE, as evidence |
| `--allow-final` | lets a recipe run whose risk is `final` |

### Finds

A find names a control by `kind` and `name` (or `name_has`, `value`), can be narrowed by where it
sits (`in`, `holds`, `right_of`, `below`), and by `nth` when several are alike.

**Identifiers.** Many controls carry an identifier the app's makers gave them, which stays the
same when the label changes with state or language. `hands see --ids` shows them as `#text`; Live
gives nearly every control one. A find with `"id"` must match that identifier. Its `name` is then
asked only when several controls share the id; a single control with the id is taken whatever it
is labelled now, and the tool says and logs the difference. It is still one control or a failure.

**Menu rows by shortcut.** A menu row is named by its path (`"row": "File > New"`) or by its
shortcut (`"row": "key:⌘N"`, on the command line `hands menu "key:⇧⌘R"`). The shortcut is the same
in every language; `hands menus` shows it for each row. The row is pressed through Accessibility
like any other: no key is sent. One row must carry the shortcut, or the step fails.

**What this buys in another language.** Proven by switching Live to German and back: with
identifiers and shortcuts, `ableton/export` and `ableton/live-setup` found every control. What
stays in the app's language is what a control *shows*: a switch reads "Aus" where it read "Off".
A check on such a value needs the word in that language; `ableton/export` carries the words of all
seven languages Live offers.

**Let the tool write the find.** Pick a control from `hands see` and ask:

```bash
bin/hands --app com.ableton.live find-for w0/0/0/0/2
```

It prints a find that names exactly that control, as JSON for a recipe and as flags for the
command line: by its identifier where it has one, else by its name, else with the nearest place
around it that tells it apart, else by its number among the look-alikes.

### Verified versions

`verified` lists every app version the recipe was seen to work on, and it runs on any of them.
On another version it refuses until someone runs it with `--first-run`, watching the app. Adding
`--record` writes this version into the list after the run got through. It adds and never takes a
version out, so proving a recipe on your version costs nobody else theirs. `--record` refuses a
recipe that does not end in a check: only a check proves it worked. The older single
`"verified_on": "13.0.1"` is still read.

Versions are compared by release number alone: Live calls itself "12.4.17 (2026-11-19_19ef3b958b)", and
a recipe verified on 12.4.17 runs on every build with that number.

### Risk

Every recipe says what running it risks:

| `"risk"` | Meaning | To run it |
|---|---|---|
| `reads` | leaves everything as it was | nothing extra |
| `changes` | alters the document in a way that can be put back (the default when nothing is said) | nothing extra |
| `final` | cannot be taken back: it deletes, sends, or closes without saving | `--allow-final` |

The risk is printed with the recipe's name on every run, dry runs included.

### Your own copies

A recipe at `~/Library/Application Support/AbleHands/recipes/APP/NAME.json` is used in place of
the shipped `APP/recipes/NAME.json`, and the run says so. That is where a repair lives until it
is sent back, and it survives updates of the tool. `--record` on a recipe inside an installed
plugin makes that copy for you. `./doctor` lists your copies; `HANDS_SHIPPED_RECIPES=1` ignores
them for one run.

## Seat plans (Ableton Live)

A seat plan is a JSON file that says which seats there are: name, MIDI channel, sound and fader
each, the MIDI port the notes arrive on, and optionally knobs, playing styles and a reverb bus.
`ableton/live-seats` makes the open set match it.

- **Start from** [`ableton/examples/simple-seats.json`](ableton/examples/simple-seats.json):
  three seats on Drift, an instrument that comes with Live 12.
- **A full orchestra** is in
  [`ableton/examples/orchestra-seats.json`](ableton/examples/orchestra-seats.json). It needs Live
  Suite's orchestral packs and the Spitfire quartet racks.
- **Where yours is looked for,** in this order: the file named on the command line; the file
  named by `HANDS_SEATS`; `~/Library/Application Support/AbleHands/seats.json`;
  `ableton/seats.json` (not shipped). With none, the scripts stop and say how to start.
- **A sound this Live does not have** is named in the answer; `ableton/live-sound` finds what is
  there.

## Sending something back

Pull requests are welcome, and [`CONTRIBUTING.md`](CONTRIBUTING.md) has the steps and the exact
commands. From small to large:

- **A verification on your version** of an app is a contribution by itself: run the recipe with
  `--first-run --record --report report.txt`, and send the one changed line with the report.
- **A repaired or new recipe**: it ends in a check, and carries `risk`, `verified` (written by
  `--record`) and `unsettled` (what you saw).
- **Learnings**: quirks, dead ends and things that only look like they work are as useful as
  recipes. Add them to the app's `SKILL.md` or its `reference/` files.
- **A new app**: a folder beside `logic/`, with its recipes and a `SKILL.md`.
- **The tool itself**: keep the guards. A change that makes it guess, or act where it used to
  refuse, needs a very good reason.

Each push and pull request is checked on GitHub: the tool must build, and every recipe, seat plan
and manifest must have the right form ([`checks/recipes.py`](checks/recipes.py)). The check
cannot drive Logic or Live, so whether a recipe works is proven on a Mac with the app and shown
by the report.

## What is general and what is not

- **General:** looking, finding, pressing, setting, choosing from pop-ups and menus, filling the
  text field that has the cursor, waiting and checking, recipes, all the guards.
- **Logic-only, and harmless elsewhere:** `select` (a Mixer strip), `--each-track`, the check
  that a project was saved, and two audio-device alerts the tool answers by itself.
- **Live-only:** `download-pack`, and the way the tool reads Live's pop-up menus.
- **How far it is tested:** Logic has 61 recipes, each run live at least once. Live is
  driven mostly by its script, checked by renders and meter readings. WhatsApp has three
  recipes. On other apps only looking has been tried. Nobody but the author has yet installed the
  plugin, sent a recipe back, or proven a recipe on a second version of an app.

## Layout

| Path | What |
|---|---|
| `Sources/hands.swift` | the tool, one file |
| `build` | builds `bin/hands`, and signs it if you name a signing identity; `--if-needed` builds only when the source is newer |
| `doctor` | checks this Mac: permission, apps and versions, language, your recipe copies, Live's script (looks only) |
| `CONTRIBUTING.md`, `.github/pull_request_template.md` | how to send recipes, verifications and notes back |
| `checks/recipes.py`, `.github/workflows/` | the form of every recipe, seat plan and manifest, checked on each push together with a build |
| `checks/units.py` | the parts that can be tested with no app: every Python script compiles; pedal, note reading, claims |
| `.claude-plugin/`, `hooks/` | the Claude Code plugin: manifest, marketplace entry, and the session-start build |
| `CHANGELOG.md` | what changed in each version |
| `ableton/SKILL.md`, `ableton/reference/` | driving Ableton Live: the commands and the seat plan, then what was learned, by subject |
| `ableton/remote-script/` | the control script that runs inside Live |
| `ableton/ask`, `reload` | one question to that script; load its new code without restarting Live |
| `ableton/live-setup`, `live-seats`, `live-ready`, `live-open`, `live-save`, `live-recover`, `live-audio`, `set-info` | set Live up, make the set match the seat plan, check it is listening, open and save sets, answer the recovery question after a crash, read and set the output device and audio buffer |
| `ableton/live-sound`, `live-style` | change a seat's sound or playing style while it is played |
| `ableton/bounce-track`, `collect` | one track as an audio file; gather a set's files into its project folder |
| `ableton/stems` | a recording in, vocals, drums, bass and other out, by Live's own separation |
| `ableton/read-notes` | the notes as edited in Live, per seat, ready to render or take back |
| `ableton/sounds-ready`, `live-save-as`, `live-port` | wait until sounds sound; put a set at a path; check the port's Track switch |
| `logic/qualify` | prove the recipes on a new Logic version, on a throwaway project |
| `busy.py` | who is using Live or Logic now, so a long job is not walked into |
| `ableton/loop-take` | what was just played in, looped on another sound, and as an audio file |
| `ableton/audio-to-notes` | a recording in, notes out, by Live's own audio-to-MIDI conversion |
| `ableton/render`, `export` | notes in, audio file out; Live's own export dialog, driven by the tool |
| `ableton/examples/*seats*.json`, `ableton/plan.py` | seat plans to start from, and where your own plan is looked for |
| `logic/SKILL.md`, `logic/reference/` | driving Logic Pro: the rules and the way in, then what was learned, by subject |
| `logic/recipes/` | recipes for Logic |
| `logic/render`, `seat-import`, `seat-add`, `seat-ports`, `walk-inputs`, `live-ready`, `live-save` | scripts that chain recipes: notes in, audio file out; set up and re-point tracks; check Logic is ready for live notes; save the project |
| `logic/tools/` | small helpers: notes to MIDI file, test MIDI senders, play and stop by MMC, level meter, patch readers |
| `logic/studies/` | testing only: open questions about Logic as ready-to-run experiments, and the aids they use. Not needed to use the tool. |
| `logic/examples/`, `ableton/examples/showpiece.json` | note files to render |
| `logic/settings.json` | names that differ per setup (project, MIDI port); override in `settings.local.json` |
| `whatsapp/` | three recipes and what was learned |
| `textedit/` | the starter: seven recipes on an app every Mac has, and how each was made |

## Thanks

AbleHands was started after studying [logic-pro-mcp](https://github.com/koltyj/logic-pro-mcp)
by Kolton Jacobs (MIT licence), by way of the
[MongLong0214 fork](https://github.com/MongLong0214/logic-pro-mcp). No code was taken from
either, but they showed what Logic lets Accessibility reach and where it does not, and that
Logic 13 takes track selection only from the Mixer.

## Licence

MIT. See [`LICENSE`](LICENSE).
