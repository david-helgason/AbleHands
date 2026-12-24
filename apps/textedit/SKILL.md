---
name: textedit
description: A small worked example for AbleHands - seven proven recipes for TextEdit (new document, put text in, read it, bold, save under a name, close saving, close without saving). Use to try the tool on an app every Mac has, or as the pattern for teaching it a new app.
---

# TextEdit with AbleHands: the starter

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/../..` (also when this is installed as a
Claude Code plugin). The tool is `bin/hands` there; the recipes are in `apps/textedit/recipes/`. Every
command needs `--app com.apple.TextEdit`, except `run`: the recipes name the app themselves.

An app every Mac has, nothing in it that matters, and each recipe made the way a new one should be made.
Read the root `README.md` ("Recipes") and `CONTRIBUTING.md` for the rules.

- **[`ABILITIES.md`](ABILITIES.md): what can be done**, with each recipe's arguments.
- **[`LEARNINGS.md`](LEARNINGS.md): what TextEdit does**, and what holds in every app.

## Try it

```bash
open -g -a TextEdit
bin/hands run apps/textedit/recipes/new-document.json
bin/hands run apps/textedit/recipes/set-text.json --project Untitled --arg "text=Hello from AbleHands"
bin/hands run apps/textedit/recipes/read-text.json --project Untitled
bin/hands run apps/textedit/recipes/close-without-saving.json --project Untitled --arg title=Untitled --allow-final
```

TextEdit may stay behind the other windows the whole time. No key is sent and the clipboard is not touched.
`new-document` runs without `--project` while TextEdit has no window; `--project` is otherwise "Untitled" or the file's name.

## How each one was made (do the same for a new app)

1. `bin/hands --app com.apple.TextEdit see --ids` listed the window's controls. The text area shows
   `#First Text View`: it has an identifier.
2. `bin/hands --app com.apple.TextEdit find-for w0/0/0` printed the find for it:
   `{"kind": "TextArea", "id": "First Text View"}`. For the bold box it gave
   `{"kind": "CheckBox", "name": "bold"}`: no identifier there, so the find goes by name.
3. The steps were written to end in an `expect` that proves the result (the text area holds the
   text; the box shows the state; the window is gone).
4. `--dry` first, then one run with `--first-run --record --report FILE`: the tool wrote
   `"verified": [{"app": "1.21", …}]` into the recipe itself.


## After you learn something

What a recipe does is written in it, and `checks/abilities.py` then rewrites `ABILITIES.md`; a new one also needs its line in
`apps/textedit/abilities.json`. What the app does goes into `LEARNINGS.md`. A new app gets the same files: copy this folder's form.
