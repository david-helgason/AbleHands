# WhatsApp for Mac: what was learned

What is true about WhatsApp for Mac as far as this project knows. Everything was seen on 26.49.75, on one Mac, in
December 2026. When something turns out different, change the entry; do not add a second one. What each recipe does is in
[ABILITIES.md](ABILITIES.md).

## Where it stops

- **It writes to the owner's own chat only.** Nothing is sent to anyone else, on purpose.
- **Export with media made no file:** WhatsApp says the chat was saved to Downloads, and nothing is written (three
  times, on a chat with about 5,000 media items, WhatsApp behind). The text export run straight after worked. Not tried: WhatsApp in
  front, "With selected media...", a small chat.
- **WhatsApp's own storage folder is closed to other programs** by macOS, so media cannot be copied from disk. Do not try to
  get around that.

## Reading the window

- **The whole window can be read with WhatsApp behind another app.** Sidebar items (Chats, Updates, Communities, Calls,
  Archived, Starred) are StaticTexts that take a press; chat rows are Buttons in Group "List of chats", named after
  the chat, with a preview of the last message as value.
- The open chat shows Button "<name>", Button "More", Group "Messages in chat with <name>", Button "Share media",
  TextArea "Compose message", Button "Emoji picker", Button "Voice message".
- **Names start with an invisible left-to-right mark** (U+200E), menu rows too. Use `name_has` for controls; for menus copy the
  row from `hands menus`, and the mark comes along.
- Search results are in the tree twice: use `nth: 1`.
- Only the six or so messages in view are in the tree, and nothing in it scrolls.

## Pressing and writing

- **Prefer menus.** Button "New Chat" did nothing visible while WhatsApp was behind; File > New Chat did. It opens a sheet, so steps
  there need `in_dialog`.
- A text field takes `set`: the New Chat sheet's search filters at once. `fill` reports that the field "cannot do that",
  since there is no confirm action, although the text went in.
- **A press on a search result straight after `set` is swallowed.** Wait for the heading "Contacts on WhatsApp" first.
- **Text set into the message field is not noticed:** the button beside it stays "Voice message". What works, with no
  keystroke, proven once by hand:
  1. One guarded real click in TextArea "Compose message" gives it the cursor. WhatsApp must be in front; Edit > Paste
     is greyed until then.
  2. The text goes on the clipboard, and the menu row Edit > Paste is pressed. Button "Send" now stands where "Voice message" was.
  3. "Send" is pressed by its exact name, with the invisible mark: `name_has: Send` also matches the banner "Send messages, photos…". The
     sent message shows as StaticText "Your message, <text>, <time>, Sent to You, …".

## Getting a chat's history

- **Chat > Export chat is the way,** text only: a zip in Downloads with one `_chat.txt`, a line per message with date, time and
  sender. Tried once on a chat of about 35,000 messages: a few seconds. It works with WhatsApp behind, but brings itself to the
  front. A sheet with "OK" stays up afterwards until pressed.
- **The Mac holds only what the phone synced to it.** The export tried reached back 16 months; whether that was the chat's beginning or
  the sync limit is not known.
- **Opening the chat marks its unread messages as read.**
- **Links are kept as text. Each picture, video, voice note, video note, sticker, document and contact card is one line** saying it was left out ("image
  omitted", "audio omitted"), with date and sender: they can be counted, not opened.

## The iCloud backup, seen from a Mac

A Mac signed in to the same iCloud account shows the iPhone's backup as files, at
`~/Library/Mobile Documents/57T9237FN3~net~whatsapp~WhatsApp/Accounts/<phone number>/backup/`. They are placeholders until asked for:
`brctl download FILE` fetches one, `brctl evict FILE` releases it, and `ls -lO` shows `dataless` and the real size. One backup was looked at.

- **Media is in plain tar archives:** `Media.tar`, `Video.tar`, `Document.tar`, `GIFs.tar`, `Stickers.tar`, `Thumbnail.tar`, each
  with a small `_1` companion holding the newest items, as `/Media/<chat id>/<x>/<y>/<id>.jpg|.opus|.pdf|.thumb`. The files in the
  `_1` archives were ordinary and unencrypted. The big ones, tens of GB, were not opened.
- **Every database is encrypted:** `ChatStorage.sqlite.enc` (the messages) and a dozen smaller `.enc` files. No open tool was found that opens
  them; WhatsApp-Chat-Exporter reads a local phone backup instead.
- `Backup.plist` is readable: version, date, and a size per archive.
- So media can be had without the phone, but not which message a file belongs to. The folder per chat id is the only clue.
