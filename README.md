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
- [Recipes](#recipes): finds, verified versions, risk, shared blocks, actions made of actions, your own copies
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
start at [`apps/ableton/SKILL.md`](apps/ableton/SKILL.md), for Logic at [`apps/logic/SKILL.md`](apps/logic/SKILL.md).

## What it can do today

Each app has a list of what can be done with it, and a file with what was learned about it, including where it stops:

| App | What can be done | What was learned | In short |
|---|---|---|---|
| **Ableton Live** | [abilities](apps/ableton/ABILITIES.md) | [learnings](apps/ableton/LEARNINGS.md) | set it up from nothing, make a set match a [seat plan](#seat-plans-ableton-live), change sounds and playing styles while it plays, turn notes into audio |
| **Logic Pro** | [abilities](apps/logic/ABILITIES.md) | [learnings](apps/logic/LEARNINGS.md) | build a project, mix, edit regions, turn notes into audio with playing styles, get ready for live MIDI |
| **WhatsApp** | [abilities](apps/whatsapp/ABILITIES.md) | [learnings](apps/whatsapp/LEARNINGS.md) | export a chat as text, send a note to yourself |
| **TextEdit** | [abilities](apps/textedit/ABILITIES.md) | [learnings](apps/textedit/LEARNINGS.md) | the starter: seven small recipes on an app every Mac has. Try the tool here first, and copy the pattern for a new app |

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
([`apps/ableton/remote-script/`](apps/ableton/remote-script/)). It answers JSON questions on a local port,
needs no Accessibility permission and works with Live in the background. `bin/hands` is used in
Live only for what a script cannot reach: the Settings window, start-up notices, the export
dialog and pack downloads.

**Each fact has one home.** Every app's folder is laid out the same way:

- `SKILL.md`: how to work with the app and the rules. Short, because an AI assistant reads it whole, as a skill.
- `ABILITIES.md`: everything that can be done. Written by [`checks/abilities.py`](checks/abilities.py) from what each recipe,
  command and script says about itself, so it cannot fall behind.
- `LEARNINGS.md`: what is true about the app, by subject, including the dead ends and the things that only look like they
  work. Written by hand, one entry per fact, corrected in place.
- `reference/`, where there is one: longer measurements and how they were made.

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

### Measured against screen viewing

The same five tasks in Ableton Live, done both ways on 2026-12-24: make a MIDI track, put Drift on it, set its volume to -6 dB and
its reverb send to -12 dB, set Drift's filter to 1 kHz. Each run had a fresh agent on the same model.

| | AbleHands, finding out how | Screenshots and clicks, finding out how | AbleHands, once the commands are known |
|---|---|---|---|
| Time | 23 s | 94 s | 1.3 s |
| Tokens added to the agent's context | about 22,000 | about 28,000 | about 300 (estimated from the text's length) |
| Tokens the agent wrote | about 2,000 | about 3,900 | the five commands, or none when a script runs them |
| Filter, asked for 1 kHz | 1.00 kHz | 1.03 kHz | 1.00 kHz |
| Live | stays behind other windows | in front, with the mouse taken | stays behind other windows |

- **The first time, the gain is speed, not tokens.** Most of the AbleHands agent's tokens went on reading the guide and the script.
- **The gain in tokens comes with repetition.** A known task is one short call; an agent that works by sight has to look again.
- **The screen column is the third try.** In the first, the new track's name was typed while Live's browser had the keyboard: the
  letters became shortcuts, soloed the track and started playback. The second was stopped by a fault in the test's own
  mouse helper. The third agent was told about both. It turned controls by dragging and with arrow keys, because typing numbers into them
  did not work through that helper; with typed numbers it would probably have been faster and more exact.
- One run of each on one Mac shows the size of the difference, not more. Live is also AbleHands' best case, because
  a script inside Live answers; an app driven only through its buttons is slower.

Four more choices follow from the same idea:

- **Refusing is a result.** One match or none: the tool never picks among several controls, never
  acts under a dialog it does not know, and never acts on a locked screen. A refusal says why, so
  whoever repairs the recipe starts from a fact.
- **Proof is recorded, not claimed.** The tool itself writes "verified on this version" into a
  recipe, and only after a run that reached its closing check.
- **What was learned is written down.** Each app's `LEARNINGS.md` records the quirks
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
sits (`in`, `holds`, `right_of`, `below`, `above`), and by `nth` when several are alike.

**Identifiers.** Many controls carry an identifier the app's makers gave them, which stays the
same when the label changes with state or language. `hands see --ids` shows them as `#text`; Live
gives nearly every control one. A find with `"id"` must match that identifier. Its `name` is then
asked only when several controls share the id; a single control with the id is taken whatever it
is labelled now, and the tool says and logs the difference. It is still one control or a failure.

**Menu rows by shortcut.** A menu row is named by its path (`"row": "File > New"`) or by its
shortcut (`"row": "key:⌘N"`, on the command line `hands menu "key:⇧⌘R"`). The shortcut is the same
in every language; `hands menus` shows it for each row. The row is pressed through Accessibility
like any other: no key is sent. One row must carry the shortcut, or the step fails.

**Checking a tick in a menu.** `{"do": "expect", "row": "Mix > …", "is": "ticked"}` reads a row of the menu bar (also `unticked`, `enabled`,
`greyed`). With `"find"` and `"in_menu": "Pre Fader"` it reads a row of the menu that button opens, and closes the menu again.

**What this buys in another language.** Proven by switching Live to German and back: with
identifiers and shortcuts, `apps/ableton/commands/export` and `apps/ableton/commands/live-setup` found every control. What
stays in the app's language is what a control *shows*: a switch reads "Aus" where it read "Off".
A check on such a value needs the word in that language; `apps/ableton/commands/export` carries the words of all
seven languages Live offers.

**Let the tool write the find.** Pick a control from `hands see` and ask:

```bash
bin/hands --app com.ableton.live find-for w0/0/0/0/2
```

It prints a find that names exactly that control, as JSON for a recipe and as flags for the
command line: by its identifier where it has one, else by its name, else with the nearest place
around it that tells it apart, else by its number among the look-alikes.

**Knobs that say something.** `{"do": "set", "by_description": true, "to": "1.2 s"}` moves a knob until it says that, and reads it back. `"within": 0.5`
is how far off still counts; `"within": "nearest"` takes the closest place the knob has and refuses what lies outside its range.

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

### Shared blocks

Steps that many recipes need, and that break first when an app changes, are kept once, in `apps/APP/blocks/NAME.json`
(`name`, `what`, `needs`, `steps`). A recipe puts them in with one step:

```json
{"do": "use", "block": "select-track", "with": {"number": "{{to_number}}", "track": "{{to_track}}"}}
```

`with` can be left out: an argument it does not name is the recipe's argument of the same name.

- **Blocks can use blocks.** `select-track` starts with `show-mixer`. A block that ends up using itself is refused.
- **Nothing is hidden.** The dry run, the run and the report list every step, with its block's name in brackets (`[select-track > show-mixer]`).
  `bin/hands steps RECIPE.json` prints them without the app.
- **A changed block has to be proven again.** `--record` writes a mark of each block's steps beside the version. When a
  block's steps change, or those of a block inside it, every recipe that uses it needs `--first-run` again, and `checks/recipes.py` lists them.
  Changing a note does not count.

Logic has eleven, used by 43 of its recipes: `show-mixer`, `show-strip`, `show-regions` and `show-track-panel` bring a part of the window up;
`select-track`, `select-track-named` and `select-region` select one thing and nothing else; `type-track-name`, `open-plug-in`, `close-plug-in` and
`plug-in-added` do one small thing. The other apps have none yet.
Your own copy of a block goes to `~/Library/Application Support/AbleHands/recipes/APP/blocks/`.

### Actions made of actions

A block is a piece of a recipe. A whole recipe can be used too, and repeated over a list, to any depth. This is all of `plug-in-chains`,
which sets up the plug-ins of several tracks:

```json
{"do": "each", "of": "{{tracks}}", "gives": ["track", "number", "plug_ins"], "steps": [
  {"do": "each", "of": "{{plug_ins}}", "gives": ["path", "plug_in", "slot", "settings"], "steps": [
    {"do": "run", "recipe": "plug-in-with-settings"}]}]}
```

and `plug-in-with-settings` runs `add-plug-in`, `plug-in-open`, one recipe for every setting, and `plug-in-close`.

- **`run`** runs another recipe of the same app whole, with its own guards, checks and clean-up. `with` works as for a block. The name may hold an
  argument (`"plug-in-{{kind}}"`) when `one_of` lists the recipes it can be; any other is refused.
- **`each`** does its steps once for every item of a list, written in the recipe or given as an argument in JSON. Every item gives
  exactly the values named in `gives`, and a value may be a list again.
- **All of it is checked before the first step.** A missing argument, an odd item, an unknown recipe, one that runs itself, one that is not
  proven or needs `--allow-final`: nothing is done.
- **A failure stops every level.** Each recipe on the way up runs its own `if_it_fails`. What was finished before stays done.
- **A piece or a whole?** Steps that end in a check of their own result are a recipe, and others `run` it (`record-track` runs `record`, which runs
  `go-to-bar`). Steps that make sense only inside something else are a block.
- **`bin/hands plan RECIPE.json --arg key=value`** prints everything it would do, without the app.
- A recipe's risk is at least the highest of those it runs (`checks/recipes.py` sees to it), and each keeps its own proof.

### Your own copies

A recipe at `~/Library/Application Support/AbleHands/recipes/APP/NAME.json` is used in place of
the shipped `APP/recipes/NAME.json`, and the run says so. That is where a repair lives until it
is sent back, and it survives updates of the tool. `--record` on a recipe inside an installed
plugin makes that copy for you. `./doctor` lists your copies; `HANDS_SHIPPED_RECIPES=1` ignores
them for one run.

## Seat plans (Ableton Live)

A seat plan is a JSON file that says which seats there are: name, MIDI channel, sound and fader
each, the MIDI port the notes arrive on, and optionally knobs, playing styles and a reverb bus.
`apps/ableton/commands/live-seats` makes the open set match it.

- **Start from** [`apps/ableton/examples/simple-seats.json`](apps/ableton/examples/simple-seats.json):
  three seats on Drift, an instrument that comes with Live 12.
- **A full orchestra** is in
  [`apps/ableton/examples/orchestra-seats.json`](apps/ableton/examples/orchestra-seats.json). It needs Live
  Suite's orchestral packs and the Spitfire quartet racks.
- **Where yours is looked for,** in this order: the file named on the command line; the file
  named by `HANDS_SEATS`; `~/Library/Application Support/AbleHands/seats.json`;
  `apps/ableton/seats.json` (not shipped). With none, the scripts stop and say how to start.
- **A sound this Live does not have** is named in the answer; `apps/ableton/commands/live-sound` finds what is
  there.

## Sending something back

Pull requests are welcome, and [`CONTRIBUTING.md`](CONTRIBUTING.md) has the steps and the exact
commands. From small to large:

- **A verification on your version** of an app is a contribution by itself: run the recipe with
  `--first-run --record --report report.txt`, and send the one changed line with the report.
- **A repaired or new recipe**: it ends in a check, and carries `risk`, `verified` (written by
  `--record`) and `unsettled` (what you saw).
- **Learnings**: quirks, dead ends and things that only look like they work are as useful as
  recipes. They go into the app's `LEARNINGS.md`.
- **A new app**: a folder like `apps/textedit/`, with its recipes, `SKILL.md`, `LEARNINGS.md` and `abilities.json`.
- **The tool itself**: keep the guards. A change that makes it guess, or act where it used to
  refuse, needs a very good reason.

Each push and pull request is checked on GitHub: the tool must build, and every recipe, seat plan
and manifest must have the right form ([`checks/recipes.py`](checks/recipes.py)). The check
cannot drive Logic or Live, so whether a recipe works is proven on a Mac with the app and shown
by the report.

## What is general and what is not

- **General:** looking, finding, pressing, setting, choosing from pop-ups and menus, filling the
  text field that has the cursor, waiting and checking, recipes, all the guards.
- **Logic-only, and harmless elsewhere:** `select` for a Mixer strip, `--each-track`, the check
  that a project was saved, and two audio-device alerts the tool answers by itself.
- **Live-only:** `download-pack`, the way `select` picks a row, and the way the tool reads Live's pop-up menus.
- **How far it is tested:** Logic has 136 recipes, each run live at least once. Live is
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
| `checks/abilities.py` | writes every `ABILITIES.md`, and fails when one is out of date |
| `checks/units.py` | the parts that can be tested with no app: every Python script compiles; pedal, note reading, claims |
| `.claude-plugin/`, `hooks/` | the Claude Code plugin: manifest, marketplace entry, and the session-start build |
| `CHANGELOG.md` | what changed in each version |
| `apps/` | one folder per app (`ableton`, `logic`, `whatsapp`, `textedit`), each with `SKILL.md` (how to work), `ABILITIES.md` (what can be done, generated), `LEARNINGS.md` (what the app does); `abilities.json` groups the abilities |
| `apps/*/blocks/` | steps that several recipes share |
| `apps/*/commands/`, `apps/*/recipes/` | the scripts to run, and the recipes: one JSON file per thing an app can be made to do |
| `apps/ableton/reference/`, `apps/logic/reference/` | the longer measurements behind the learnings |
| `apps/ableton/remote-script/` | the control script that runs inside Live |
| `busy.py` | who is using Live or Logic now, so a long job is not walked into |
| `apps/ableton/examples/*seats*.json`, `apps/ableton/commands/plan.py` | seat plans to start from, and where your own plan is looked for |
| `apps/logic/tools/` | small helpers: notes to MIDI file, test MIDI senders, play and stop by MMC, level meter, patch readers |
| `apps/logic/studies/` | testing only: open questions about Logic as ready-to-run experiments, and the aids they use. Not needed to use the tool. |
| `apps/logic/examples/`, `apps/ableton/examples/showpiece.json` | note files to render |
| `apps/logic/settings.json` | names that differ per setup (project, MIDI port); override in `settings.local.json` |

## Thanks

AbleHands was started after studying [logic-pro-mcp](https://github.com/koltyj/logic-pro-mcp)
by Kolton Jacobs (MIT licence), by way of the
[MongLong0214 fork](https://github.com/MongLong0214/logic-pro-mcp). No code was taken from
either, but they showed what Logic lets Accessibility reach and where it does not, and that
Logic 13 takes track selection only from the Mixer.

## Licence

MIT. See [`LICENSE`](LICENSE).
