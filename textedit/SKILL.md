---
name: textedit
description: A small worked example for AbleHands - seven proven recipes for TextEdit (new document, put text in, read it, bold, save under a name, close saving, close without saving). Use to try the tool on an app every Mac has, or as the pattern for teaching it a new app.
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
| `new-document` | changes | nothing more while TextEdit has no window; `--project Open` while it shows its Open window |
| `set-text` | changes | `--project Untitled --arg "text=Hello"` |
| `read-text` | reads | `--project Untitled` |
| `bold` | changes | `--project Untitled --arg state=1` (or 0) |
| `save-new-document` | changes | `--project Untitled --arg title=Untitled --arg "name=My note"` |
| `close-saving` | changes | `--project "My note" --arg "title=My note"` (a document that has a file) |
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
- **Text put in through Accessibility is not a change for TextEdit.** A new document whose text was
  only `set` closes without a question and the text is gone. `save-new-document` therefore presses
  the bold box on and off first: that counts as a change, and the save sheet then comes up.
- **A document that has a file is saved when its window closes**, with no question, also with
  TextEdit behind (File > Save is greyed there). `close-saving` relies on it; the file was read back.
- **Opening a file** needs no recipe: `open -g -a TextEdit FILE` opens it behind the other windows,
  and the recipes then take `--project` with the file's name.
- The save sheet lands in the folder its "Where" pop-up shows (the folder of the last save;
  "Documents" here). `save-new-document` prints it and does not change it.
- Started with iCloud on, TextEdit shows its own Open window instead of no window. `new-document`
  presses that window's New Document button (`#NewDocumentButton`) when it is there, and File > New
  (`key:⌘N`, marked `no_project`: allowed only while the app has no window) otherwise.
- Not tried: choosing the folder in the save sheet, plain text documents (they have no formatting bar,
  so `bold` finds nothing there), TextEdit in another language (the `bold` find goes by its English name).
