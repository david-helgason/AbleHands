<!-- Written by checks/abilities.py. Do not edit: change abilities.json, or the recipe, command or question itself. -->
# WhatsApp: what AbleHands can do

Early days. It finds its way around, exports a chat as text, and can write to one person only: the owner of the Mac.

Seen on WhatsApp for Mac 26.49.75, on one Mac. 1 of 3 recipes were run and checked. What was learned about the app, and where it stops, is in [LEARNINGS.md](LEARNINGS.md).

⚠️ deletes, sends, or closes without saving. It runs only with `--allow-final`, on the owner's word.

## What you can ask for

### Find your way

- **Open the chat with yourself**<br>[`open-own-notes`](recipes/open-own-notes.json)

### Get text out

- **Export the open chat as text, without pictures or voice notes** (Worked by hand on a chat of about 35,000 messages. The recipe itself has not been run)<br>[`export-open-chat`](recipes/export-open-chat.json)

### Write

- **Send a note to yourself** (Worked by hand once. The recipe has not been run as a whole. It uses the clipboard)<br>[`note-to-self`](commands/note-to-self) · [`paste-and-send-to-self`](recipes/paste-and-send-to-self.json)&nbsp;⚠️

## Commands

Run from the repository's root. The rest of what each one takes and answers is at the top of its file.

| Command | Does | Call |
|---|---|---|
| [`apps/whatsapp/commands/note-to-self`](commands/note-to-self) | Apps/whatsapp/commands/note-to-self "TEXT" sends TEXT to your own WhatsApp notes chat ("My notes") | `note-to-self` |

## Recipes

`bin/hands run whatsapp/recipes/NAME.json --project "text in the window title" --arg name=value`

| Recipe | Arguments | Does | Proven on |
|---|---|---|---|
| [`export-open-chat`](recipes/export-open-chat.json) |  | Exports the chat that is open, without media, through WhatsApp's own Chat > Export chat. WhatsApp writes '~/Downloads/WhatsApp Chat - &lt;chat name>.zip' holding one file, _chat.txt, with a line per message: [dd/mm/yyyy, hh.mm.ss] sender: text. It holds what this Mac has of the chat, which may be less than the phone has. | **never run as a whole** |
| [`open-own-notes`](recipes/open-own-notes.json) |  | Opens WhatsApp's own-notes chat (the chat with yourself, 'My notes'), found through File > New Chat and its search field. Nothing is sent. A safe place to try things: nobody else sees it. | 26.49.75 |
| [`paste-and-send-to-self`](recipes/paste-and-send-to-self.json)&nbsp;⚠️ | `text` | USES THE CLIPBOARD (the caller must save and restore it; it may hold a secret, so never print or store it). With the chat with yourself open (recipe open-own-notes) and WhatsApp in front: pastes the clipboard into the message field through the Edit menu, presses Send, and checks that a sent message containing `text` is in the chat. The script apps/whatsapp/commands/note-to-self puts the text on the clipboard, runs both recipes and puts the clipboard back. | **never run as a whole** |
