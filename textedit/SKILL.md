---
name: textedit
description: A small worked example for AbleHands - five proven recipes for TextEdit (new document, put text in, read it, bold, close without saving). Use to try the tool on an app every Mac has, or as the pattern for teaching it a new app.
---

# TextEdit, seen on 1.21 (macOS 27.2)

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/..` (also when this is installed as a
Claude Code plugin). The tool is `bin/hands` there; the recipes are in `textedit/recipes/`. Every
command needs `--app com.apple.TextEdit`, except `run`: the recipes name the app themselves.

This folder is the starter: an app every Mac has, nothing in it that matters, and each recipe made
the way a new one should be made. Read the root `README.md` ("Recipes") and `CONTRIBUTING.md` for the rules.

## The recipes

| Recipe | Risk | Run it with |
|---|---|---|
| `new-document` | changes | nothing more, while TextEdit has no document open |
| `set-text` | changes | `--project Untitled --arg "text=Hello"` |
| `read-text` | reads | `--project Untitled` |
| `bold` | changes | `--project Untitled --arg state=1` (or 0) |
| `close-without-saving` | final | `--project Untitled --arg title=Untitled --allow-final` |

```bash
open -g -a TextEdit
bin/hands run textedit/recipes/new-document.json
bin/hands run textedit/recipes/set-text.json --project Untitled --arg "text=Hello from AbleHands"
bin/hands run textedit/recipes/read-text.json --project Untitled
bin/hands run textedit/recipes/close-without-saving.json --project Untitled --arg title=Untitled --allow-final
```

TextEdit may stay behind the other windows the whole time. No key is sent and the clipboard is not touched.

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

## What was learned

- **File > Close is greyed while TextEdit is not the front app**, so `close-without-saving` presses
  the window's own close button (`"do": "close"` with `"may_ask": true`) and then answers the question.
- **The system's save sheet has identifiers**: `DontSaveButton` (Delete), `CancelButton`, `OKButton`
  (Save), `saveAsNameTextField`. They are the same in every app that uses the system's sheet and in
  every language. `ableton/export` uses two of them for Live's save panel.
- **A menu row can be named by its shortcut**: `"row": "key:⌘N"` is File > New in every language.
  The row is pressed like any other menu row: no key is sent.
- An untitled document with text is kept by TextEdit in its iCloud folder until it is closed with
  Delete. `close-without-saving` leaves nothing behind (checked).
- `new-document` is marked `no_project`: the tool allows that only while the app has no window.
  With a document already open, open another through the Dock or write a second recipe that names
  the open window.
- Not tried: saving to a file, opening a file, plain text documents (they have no formatting bar,
  so `bold` finds nothing there), TextEdit in another language (the `bold` find goes by its English name).
