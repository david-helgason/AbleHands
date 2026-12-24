<!-- Written by checks/abilities.py. Do not edit: change abilities.json, or the recipe, command or question itself. -->
# TextEdit: what AbleHands can do

The practice app. Every Mac has it and nothing in it matters, so it is the place to try the tool and the pattern for teaching it a new app. TextEdit can stay behind other windows throughout.

Seen on TextEdit 1.21, on one Mac. All 7 recipes were run and checked. What was learned about the app, and where it stops, is in [LEARNINGS.md](LEARNINGS.md).

⚠️ deletes, sends, or closes without saving. It runs only with `--allow-final`, on the owner's word.

## What you can ask for

### Documents

- **Open a new, empty document**<br>[`new-document`](recipes/new-document.json)
- **Save a new document under a name and close it**<br>[`save-new-document`](recipes/save-new-document.json)
- **Close a document that has a file, and save it**<br>[`close-saving`](recipes/close-saving.json)
- **Close a document and throw away what was typed**<br>[`close-without-saving`](recipes/close-without-saving.json)&nbsp;⚠️

### Text

- **Put text into the document, in place of what is there**<br>[`set-text`](recipes/set-text.json)
- **Read the document's text**<br>[`read-text`](recipes/read-text.json)
- **Turn bold on or off**<br>[`bold`](recipes/bold.json)

## Recipes

`bin/hands run textedit/recipes/NAME.json --project "text in the window title" --arg name=value`

| Recipe | Arguments | Does | Proven on |
|---|---|---|---|
| [`bold`](recipes/bold.json) | `state` | Sets the bold box of the formatting bar to `state` (1 on, 0 off) for what is typed next or selected. A rich text document only: a plain text one has no formatting bar. | 1.21 |
| [`close-saving`](recipes/close-saving.json) | `title` | Closes the document window whose title contains `title`. A document that already has a file is saved by TextEdit on the way out, without a question: what the window held is then in the file. (File > Save is greyed while TextEdit is not the front app, so this is how a change gets to the file with TextEdit behind.) For a new document with no file use save-new-document or close-without-saving: this recipe stops at TextEdit's question and leaves it open. | 1.21 |
| [`close-without-saving`](recipes/close-without-saving.json)&nbsp;⚠️ | `title` | Closes the document window whose title contains `title` and, if TextEdit asks whether to keep it, answers Delete: what was typed into a new document is gone, and changes to a saved one are dropped. The window's own close button is pressed, because File > Close is greyed while TextEdit is not the front app. | 1.21 |
| [`new-document`](recipes/new-document.json) |  | Opens a new, empty, untitled document window in TextEdit. Nothing is saved. Two starting points: TextEdit with no window at all (run it with no --project), or TextEdit showing its own Open window, as it does when started with iCloud on (run it with --project Open, or that window's title in your language): its New Document button is pressed, found by identifier. | 1.21 |
| [`read-text`](recipes/read-text.json) |  | Prints what the front document's text area holds. Changes nothing. | 1.21 |
| [`save-new-document`](recipes/save-new-document.json) | `title` `name` | For a new document that has text and no file yet (title contains `title`): asks the window to close, and in the sheet TextEdit then shows, puts `name` into the name field and presses Save. The file lands in the folder the sheet's 'Where' pop-up shows (the recipe prints it; it is the folder of the last save, TextEdit's iCloud folder on a fresh Mac). The recipe does not change that folder. A rich text document only (it presses the bold box twice so that TextEdit takes the document as changed). The sheet's controls are found by the system's identifiers, the same in every language. | 1.21 |
| [`set-text`](recipes/set-text.json) | `text` | Replaces everything in the front document's text area with `text`. No key is sent and the clipboard is not used: the text area takes the value directly. The document is not saved. | 1.21 |
