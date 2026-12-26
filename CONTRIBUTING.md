# Sending something back

Three things are worth a pull request, from small to large: a verification, a repaired or new
recipe, and what you learned about an app. All of them need a Mac with the app; the check that
runs on GitHub can only look at a recipe's form.

Start with `./doctor`. It only looks, and says what this Mac has.

New to the tool? [`apps/textedit/`](apps/textedit/) is the starter: seven small recipes on an app every Mac
has, with how each was made, step by step.

## 1. A verification: "this recipe works on my version"

The smallest useful contribution. A recipe refuses to run on an app version nobody has proven it
on. If it works on yours, say so:

```bash
bin/hands run apps/logic/recipes/strip-mute.json --project "text in the window title" --arg track=Flute --arg state=on --dry
```

`--dry` finds every control and does nothing. If every step is found, run it for real on a
scratch document, watching the app:

```bash
bin/hands run apps/logic/recipes/strip-mute.json --project "text in the window title" --arg track=Flute --arg state=on --first-run --record --report report.txt
```

`--record` adds your app version to the recipe's `verified` list, and only after the run got
through to its closing check. `--report` writes what each step found to `report.txt`. Paste that
file into the pull request: it is the evidence. Read it first: it holds the names of controls and
tracks on your screen.

A recipe marked `"risk": "final"` deletes, sends or closes without saving, and needs
`--allow-final`. Only ever on a scratch document.

## 2. A repaired or new recipe

1. Find the control. `bin/hands see` lists what the app shows (`--ids` adds identifiers, `--name`
   and `--kind` narrow it). Then let the tool write the find:

   ```bash
   bin/hands find-for w0/3/1
   ```

   It prints a find that names exactly that control, by its identifier where it has one.
2. Write the steps. A recipe from `apps/logic/recipes/` is the best model. Every recipe needs:
   - `name`, and `what` in a sentence;
   - `risk`: `reads`, `changes` or `final`, honestly;
   - `steps` that **end in an `expect`**: a check that proves the thing happened, by a value read
     back, not by the absence of an error;
   - `unsettled`: what you saw on your version that the next person repairing it should know.
3. Run it with `--dry`, then with `--first-run --record --report report.txt` as above.
   A recipe that opens a panel should close it again when it fails, or the panel blocks everything after it:
   `"if_it_fails": {"from": 4, "to": 13, "steps": [...]}` runs its steps (only `press` or `close`, in the project's window, in the dialog, or with `any_window` in a window the step names)
   when step 4 to 13 fails. `apps/logic/recipes/import-midi.json` has one. `"check": ["from_bar < to_bar"]` compares
   two whole-number arguments (also `last_track`) before the first step.
   `"choices": {"tempo": ["No", "Import Tempo"]}` lists the words an argument can be: anything else is refused before the first step.
   Give it wherever an argument answers an app's question or picks from a fixed list.
   When your steps start by selecting a track or a region, use the app's shared block for it (`apps/logic/blocks/`; README, "Shared
   blocks"). Make a new block only for steps that several recipes need. If you repair a block, run every recipe that uses it again
   with `--first-run --record`; the check lists them.
   When your action is several recipes in a row, or one repeated, do not copy their steps: use `run` and `each` (README, "Actions made of
   actions") and look at it with `bin/hands plan`.
4. `checks/recipes.py` checks the form of every recipe; it must say `0 wrong`. If you touched a
   Python script, `checks/units.py` must say `0 wrong` too.

**If you use the Claude Code plugin**, the plugin's folder is replaced on every update, so the
tool keeps your work outside it: a recorded or repaired recipe lives in
`~/Library/Application Support/AbleHands/recipes/APP/NAME.json` and is used in place of the
shipped one. To send it back, fork the repository, copy that file over `APP/recipes/NAME.json` in
your fork, and open the pull request from there.

## 3. What you learned

Quirks, dead ends and things that only look like they work are as useful as recipes. Add them to
the app's `LEARNINGS.md`, under the subject they belong to, with the app version if it is not the one
the file names. If an entry is wrong, correct it instead of adding a second one. Long measurements go to
`reference/`: say what you measured and how, and say plainly what you did not test.

A new app gets a folder in `apps/` like [`apps/textedit/`](apps/textedit/): its recipes, a `SKILL.md` with a `name` and `description` at the
top, a `LEARNINGS.md`, and an `abilities.json` that groups the recipes. Scripts that chain recipes go in its `commands/`. Add its name to `APPS` in `checks/abilities.py` and its folder to `skills` in `.claude-plugin/plugin.json`.

`ABILITIES.md` is written for you: say what a recipe does in its `what`, name it in the app's `abilities.json`, and run
`checks/abilities.py`. Do not edit the file itself.

## The tool itself

Keep the guards. A change that makes the tool guess, or act where it used to refuse, needs a very
good reason, stated in the pull request. `./build` builds it; there are no packages.

## Before you push

- No names of people, chats, projects or paths from your Mac in recipes, notes or reports.
- `checks/recipes.py` and `checks/abilities.py` say `0 wrong`, and `./build` builds.

## Recipes that send keys

Use `type` or `key` only when no control takes a value, a press or `fill`, and say in the recipe's
`what` that it sends keystrokes. Each needs a `find` naming where they land, and the recipe must
check the app after the last one. `checks/recipes.py` holds you to both.
