---
name: whatsapp
description: What AbleHands knows about driving WhatsApp for Mac. Early: navigation works; sending text is proven once, to the chat with yourself.
---

# WhatsApp for Mac with AbleHands

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/../..` (also when this is installed as a
Claude Code plugin), and the paths in this file are from there unless they say otherwise. The tool is
`bin/hands`; if it is not there yet, build it once with `./build` in the root (needs the Swift
compiler). The program that runs it needs the Accessibility permission (System Settings > Privacy
& Security); never grant it yourself.

Bundle id `net.whatsapp.WhatsApp`. Give it with `--app`, or put `"app"` in the recipe.
The window title is "WhatsApp", so acting needs `--project WhatsApp`.

- **[`ABILITIES.md`](ABILITIES.md): what can be done.** Three recipes and a command, and which of them have been run.
- **[`LEARNINGS.md`](LEARNINGS.md): what WhatsApp does.** Read it before anything that goes beyond them.

## Rules

- **A message is sent only on the owner's word, for that message and that recipient.** Never as
  a test, never to "see if it works", except into the chat with yourself.
- **Opening a chat with unread messages marks them as read.** Do not open chats to look around.
  The chat with yourself (recipe `open-own-notes`) is the place to try things.
- **Looking reads private text.** Every chat row is a Button whose name is the chat's name and
  whose value is a preview of the last message. Filter what you print, and copy none of it into
  files, notes or commit messages.
- Leave the Call menu and "New Call" alone.

- **`note-to-self` uses the clipboard.** It reads what is on it, replaces it with the message, and puts the old text
  back. It may hold a secret (a password, a key): never print, log or save what was read, keep it in memory only, and
  do not use this route unasked. Anything on the clipboard that is not text is lost.
- **There is no recipe for sending to anyone else, on purpose.** Never press "Voice message": it would start a recording.
- **An export is the owner's private data:** keep it out of the repository, and do not print it.

## After you learn something

What a recipe does is written in it, and `checks/abilities.py` then rewrites `ABILITIES.md`; a new one also needs its line in
`apps/whatsapp/abilities.json`. What WhatsApp does goes into `LEARNINGS.md`: change the entry that is there rather than adding a second one.
