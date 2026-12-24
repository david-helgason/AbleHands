# Ableton Live: packs

Finding, downloading and installing packs. Seen on Live 12.4.17 on one Mac, December 2026. Each download needs the user's yes: packs are large.

## Finding the row

Browser > Places > Packs > "N Available Packs" (open it with `hands unfold`). The list holds only the rows in view, so search for the pack:

```bash
bin/hands --app com.ableton.live set --kind TextField --name Search --to Woodwinds --confirm --project Untitled
```

If the list then reads "Searching and filtering Packs List, 0 Items", a filter is on. Press "Clear Filters", and set Search again: the button
empties that too.

## Downloading

```bash
bin/hands --app com.ableton.live download-pack --kind Row --name-has "Orchestral Strings" --project Untitled
```

A click only selects a pack row, and its own menu holds only "Refresh"; the row wants Enter. The command gives the row the keyboard, which works
with Live behind, checks that it has it, and sends Enter to Live alone. What the row says tells where it stands:

| The row reads "press Enter to…" | |
|---|---|
| start downloading | not begun |
| pause downloading | under way |
| continue downloading | paused; the same command goes on |

Starting or resuming needs the screen unlocked.

## Installing

- A finished download is a file `~/Library/Caches/Ableton/PackDownloads/NAME.alp` that no longer grows.
- `open -g -a "Ableton Live 12 Suite" FILE.alp` installs it with no press, also with the screen locked. Live stays behind and shows
  "Installing NAME:" for a few seconds (the `dialog` question reads it). Checked with Grand Piano. Orchestral Woodwinds installed itself.
- The pack is then in `~/Music/Ableton/Factory Packs`.
- Installing one while a render was recording did the render no harm.

## Sizes

**The size shown is the size unpacked; the download is about half.** A file that stops growing at half the shown size is finished, not stalled.

| Pack | Shown | Download |
|---|---|---|
| Orchestral Woodwinds | 7.6 GB | 4.7 GB |
| Orchestral Strings | 4.4 GB | |
| Orchestral Brass | 3.1 GB | |
| Orchestral Mallets | 2.9 GB | 1.3 GB |
| String Quartet by Spitfire Audio | 1 GB | |
| Brass Quartet by Spitfire Audio | 729 MB | |
