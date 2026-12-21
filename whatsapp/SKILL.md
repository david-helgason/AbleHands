---
name: foohands-whatsapp
description: What FooHands knows about driving WhatsApp for Mac. Early: navigation works, sending is not solved.
---

# WhatsApp (Mac), seen on 26.49.75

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

## Not solved: sending text

`set` puts text into "Compose message" and it reads back, but WhatsApp does not notice: the
button beside it stays "Voice message" (no Send button appears) and Edit > Select All stays
greyed. FooHands sends no keystrokes, so Return is not an option. Untried: the same with
WhatsApp in front and the field focused; the Chat > Send submenu (photo, file, contact, poll)
for things that are not typed. Do not press "Voice message": it would start a recording.
