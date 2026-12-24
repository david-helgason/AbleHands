# TextEdit: what was learned

What is true about TextEdit as far as this project knows. Everything was seen on 1.21 (macOS 27.2), on one Mac, in December
2026. When something turns out different, change the entry; do not add a second one. What each recipe does is in
[ABILITIES.md](ABILITIES.md).

## Where it stops

- **It does not choose the folder when saving.** The file lands in the folder the sheet's "Where" pop-up shows: the last save's.
- **Rich text only for `bold` and `save-new-document`:** a plain text document has no formatting bar. Such documents were not tried.
- **`bold` goes by its English name.** The others are found by identifier.

## Saving and closing

- **Text put in through Accessibility is not a change for TextEdit.** A new document whose text was only `set` closes without a question
  and the text is gone. `save-new-document` therefore presses the bold box on and off first, which counts.
- **A document that has a file is saved when its window closes,** with no question, also with TextEdit behind (File > Save is
  greyed there). `close-saving` relies on it; the file was read back.
- **An untitled document with text is kept in TextEdit's iCloud folder** until it is closed with Delete.
  `close-without-saving` leaves nothing behind.
- **Started with iCloud on, TextEdit shows its own Open window** instead of none. `new-document` presses that window's
  New Document button (`#NewDocumentButton`) when it is there, and File > New otherwise.

## True in every app

- **File > Close is greyed while the app is not in front.** The window's own close button works (`"do": "close"` with `"may_ask": true`).
- **The system's save sheet has the same identifiers everywhere,** in every language: `DontSaveButton` (Delete), `CancelButton`,
  `OKButton` (Save), `saveAsNameTextField`. `apps/ableton/commands/export` uses two of them.
- **A menu row can be named by its shortcut:** `"row": "key:⌘N"` is File > New in every language. The row is pressed; no key is sent.
- **Opening a file needs no recipe:** `open -g -a TextEdit FILE` opens it behind the other windows.
