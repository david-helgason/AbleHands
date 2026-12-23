---
name: whatsapp
description: What AbleHands knows about driving WhatsApp for Mac. Early: navigation works; sending text is proven once, to the chat with yourself.
---

# WhatsApp (Mac), seen on 26.49.75

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/..` (also when this is installed as a
Claude Code plugin), and the paths in this file are from there unless they say otherwise. The tool is
`bin/hands`; if it is not there yet, build it once with `./build` in the root (needs the Swift
compiler). The program that runs it needs the Accessibility permission (System Settings > Privacy
& Security); never grant it yourself.

Bundle id `net.whatsapp.WhatsApp`. Give it with `--app`, or put `"app"` in the recipe.
The window title is "WhatsApp", so acting needs `--project WhatsApp`.

## Rules

- **A message is sent only on the owner's word, for that message and that recipient.** Never as
  a test, never to "see if it works", except into the chat with yourself.
- **Opening a chat with unread messages marks them as read.** Do not open chats to look around.
  The chat with yourself (recipe `open-own-notes`) is the place to try things.
- **Looking reads private text.** Every chat row is a Button whose name is the chat's name and
  whose value is a preview of the last message. Filter what you print, and copy none of it into
  files, notes or commit messages.
- Leave the Call menu and "New Call" alone.

## What works (all of it with WhatsApp behind another app)

- `where`, `see`, `menus`: the whole window is readable. Sidebar items (Chats, Updates,
  Communities, Calls, Archived, Starred) are StaticTexts that take a press; chat rows are
  Buttons in Group "List of chats".
- Menu rows take a press: `File > New Chat` opens a sheet (steps there need `in_dialog`).
- A text field takes `set`: the New chat sheet's search field filters the list at once.
- `open-own-notes`: opens the chat with yourself in about a second.
- The open chat shows Button "<name>", Button "More", Group "Messages in chat with <name>",
  Button "Share media", TextArea "Compose message", Button "Emoji picker", Button "Voice message".

## What will trip you

- Names start with an invisible left-to-right mark (U+200E), menu rows too. Use `name_has`
  for controls; for menus copy the row from `hands menus` (the mark comes along).
- Pressing the Button "New Chat" in the window did nothing visible while WhatsApp was behind;
  the menu row did. Prefer menus.
- Search results are in the tree twice. Use `nth: 1`.
- `fill` reports that the field "cannot do that" (there is no confirm action) although the text
  went in. Use `set`.

## Getting a chat's history

- On screen only the messages in view are in the tree (six or so), and nothing in the tree
  scrolls, so reading history off the screen is a dead end.
- **Chat > Export chat works and is the way** (recipe `export-open-chat`, text only): a zip
  lands in Downloads with one `_chat.txt`, a line per message with date, time and sender.
  Tried once on a long chat: 34,737 messages in a few seconds. Opening the chat and exporting
  both worked with WhatsApp behind, but the export brings WhatsApp to the front by itself.
- The Mac app holds only what the phone synced to it, so an export may start later than the
  chat did. The one tried reached back 16 months; whether that was the chat's beginning or the
  sync limit is not known.
- Opening the chat to export it marks its unread messages as read.
- The export is the owner's private data: keep it out of the repository, and do not print it.

## Sending text (proven once, to the chat with yourself)

Setting the message field by Accessibility puts text in, but WhatsApp does not notice it: the
button beside the field stays "Voice message". What works, with no keystroke sent:

1. One guarded real click in TextArea "Compose message" (needs WhatsApp in front) gives it the
   cursor; Edit > Paste is greyed until then.
2. Put the text on the clipboard and press the menu row Edit > Paste. WhatsApp now shows
   Button "Send" in place of "Voice message".
3. Press it by its exact name (it starts with U+200E; `name_has: Send` also matches the banner
   "Send messages, photos…"). The sent message shows as StaticText "Your message, <text>,
   <time>, Sent to You, …".

The recipe is `paste-and-send-to-self`; `whatsapp/note-to-self` runs it.

**This route uses the clipboard.** It reads what is on it, replaces it with the message, and
puts the old text back. The clipboard may hold a secret (a password, a key): never print, log
or save what was read, keep it in memory only, and do not use this route unasked. Anything on
the clipboard that is not text is lost.

`whatsapp/note-to-self "TEXT"` does this for the chat with yourself. Its second recipe was written from the steps above and has not been run as a whole.
There is no recipe for sending to anyone else, on purpose. Never press "Voice message": it
would start a recording.

- A press on a search result straight after `set` is swallowed; `open-own-notes` waits for the
  heading "Contacts on WhatsApp" first.

## What a text export holds, and media (2026-12-21)

- The text export keeps links as plain text in the message. Each picture, video, voice note, video note,
  sticker, document and contact card is one line saying it was left out ("image omitted", "audio omitted",
  "document omitted" ...), with its date and sender, so you can count them but not open them.
- "With all media" did not produce a file here: WhatsApp says the chat was saved to Downloads, and nothing
  is written (tried three times on a chat with about 5,000 media items, WhatsApp behind). The text export
  run straight after worked. Untried: WhatsApp in front, "With selected media...", a small chat.
- After every export a sheet with an "OK" button stays up until pressed.
- macOS does not let other programs read WhatsApp's own storage folder, so the media files cannot simply
  be copied from disk. Do not try to get around that.

## The iCloud backup, as seen from a Mac (2026-12-21)

A Mac signed in to the same iCloud account shows the iPhone's WhatsApp backup as files, at
`~/Library/Mobile Documents/57T9237FN3~net~whatsapp~WhatsApp/Accounts/<phone number>/backup/`.
The files are placeholders until asked for: `brctl download FILE` fetches one, `brctl evict FILE`
releases it again, and `ls -lO` shows `dataless` and the real size. Looked at one backup only.

- Media sits in plain tar archives: `Media.tar`, `Video.tar`, `Document.tar`, `GIFs.tar`,
  `Stickers.tar`, `Thumbnail.tar`, each with a small `_1` companion holding the newest items. Inside:
  `/Media/<chat id>/<x>/<y>/<id>.jpg|.opus|.pdf|.thumb`. The pictures, voice notes and documents in
  the `_1` archives were ordinary, unencrypted files. The big archives were not opened (tens of GB).
- Every database is encrypted: `ChatStorage.sqlite.enc` (the messages) and a dozen smaller `.enc`
  files. They look like random bytes after a short header. No open tool was found that opens them;
  the exporter people use (WhatsApp-Chat-Exporter) reads a local phone backup instead.
- `Backup.plist` is readable: version, date, and a size per archive.
- So: media can be had from here without the phone; which message a file belongs to cannot, since
  that link is in the encrypted database. The folder per chat id is the only clue.
