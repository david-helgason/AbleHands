# Ableton Live: Packs: downloading, installing, sizes, reaching a pack row

Part of the Ableton Live skill (`../SKILL.md`). Paths are as in that file.

## Packs

Browser > Places > Packs > "N Available Packs" (`hands unfold`). The list holds only the rows in
view; put a word into the browser's Search field (`hands set ... --confirm`) to bring the wanted
packs into view. A pack row says "press Enter to start downloading"; a click only selects it and
its own menu (`hands showmenu`) holds only "Refresh". So:

    hands download-pack --kind Row --name-has "Orchestral Strings" --project Untitled --app com.ableton.live

gives that row the keyboard focus (Live lets the focus be set directly, and it need not be in
front), checks it, and sends Enter to Live's process only. This is the tool's one keystroke, by
the user's ruling of 2026-12-22. The row then reads "press Enter to pause downloading".
Sizes seen: Orchestral Brass 3.1 GB, Mallets 2.9 GB, Strings 4.4 GB, Woodwinds 7.6 GB, Brass
Quartet by Spitfire Audio 729.3 MB, String Quartet by Spitfire Audio 1 GB.

## Installing a downloaded pack with the screen locked

A pack file that has finished downloading (`~/Library/Caches/Ableton/PackDownloads/NAME.alp`, no
longer growing) installs without any press: `open -g -a "Ableton Live 12 Suite" FILE.alp`. Live
stays behind, shows "Installing NAME:" (readable with the `dialog` ask) for a few seconds, and the
pack is in `~/Music/Ableton/Factory Packs`. Checked with Grand Piano, screen locked. Starting or
resuming a download still needs `hands download-pack` and the screen.

## Packs: what the sizes mean, and the mallets

The size Live's browser shows for a pack is its size unpacked; the downloaded `.alp` is about
half (Orchestral Mallets: shown 2.9 GB, file 1285 MB, 2.8 GB installed). "No longer growing" at
half the shown size is therefore finished, not stalled. Orchestral Mallets holds Timpani,
Glockenspiel, Marimba, Xylophone, Vibraphone, Tubular Bells, Crotales, Suspended Cymbal (hits and
rolls); the Timpani seat now uses "Timpani". A pack installed while a render was recording did
the render no harm (levels unbroken).

The script remembers the last 400 `style`, `knobs`, `macro`, `sound` and `mute` asks with their
arrival time (`heard` ask; `clear` empties it): for checking what another program really sent.

## Reaching a pack row (2026-12-22)

`hands download-pack` finds the row only when the browser's packs list shows it: put the pack's
name in Search (`hands set --kind TextField --name Search --to Woodwinds --confirm`). If the list
then reads "Searching and filtering Packs List, 0 Items", a filter is on: press the button
"Clear Filters" (it also empties Search, so set Search again). A paused pack's row reads "press
Enter to continue downloading".
