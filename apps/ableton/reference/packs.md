# Ableton Live: packs

Finding, downloading and installing packs. Seen on Live 12.4.17 on one Mac, December 2026. Each download needs the user's yes: packs are large.

## With one command

```bash
apps/ableton/commands/fetch-pack --list
apps/ableton/commands/fetch-pack --look "Drum Essentials"
apps/ableton/commands/fetch-pack "Drum Essentials"
```

The first two only look; the list of 43 packs took 12 seconds. The third downloads and installs, so it is for a pack the user has said yes to.
Live stays behind, hidden even, and its browser is put back. The rest of this page is what the command does, by hand.

## Finding the row

- **Opening the Packs section:** `hands select --in "Outline:Browser Sidebar" --kind Row --name Packs`. No click. Live takes a row's own "selected" and
  does nothing with it; the list has to be told which row is selected, and `select` does that for Live. The content follows after about 0.4 s and
  reads "0 Items" until then.
- **Every name at once** is in Live's own library database (`~/Library/Application Support/Ableton/Live Database/Live-files-*.db`, table `files`, the
  children of `<packs>`), installed ones too. Open it read-only. Sizes and states are only in the browser.
- **"N Available Packs" stays folded in a search:** the list then reads "1 Available Pack" with nothing under it until it is unfolded.
- **The filter view** ("Show Filter View") is kept per section, and with it a small browser may have no room for the rows.
- **What is installed** the script answers: `{"ask": "browse", "in": "packs"}`.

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

**A hidden Live (Cmd+H) loses the Enter,** though the row says it has the focus: Live must be showing, behind other windows is enough.
`download-pack` shows a hidden Live for that moment and hides it again.

## Installing

- A finished download is a file `~/Library/Caches/Ableton/PackDownloads/NAME.alp` that no longer grows.
- `open -g -a "Ableton Live 12 Suite" FILE.alp` installs it with no press, also with the screen locked. Live stays behind and shows
  "Installing NAME:" for a few seconds (the `dialog` question reads it). Checked with Grand Piano. Orchestral Woodwinds installed itself.
- The pack is then in `~/Music/Ableton/Factory Packs`.
- Installing one while a render was recording did the render no harm.
- **Do not hide Live while it installs.** Hidden two seconds into an install, and another time during the "Rescanning files..." that can follow it, it
  finished the pack and left its small "Preparing installation... 0 %" window standing, also after it was shown again. The script's `dialog` question says nothing is open, Live's menus work, and `hands` refuses to act
  because a dialog shows; starting Live again cleared it. With Live showing, the window of the next pack came and went as it should.
- Live lets go of the download's file (`lsof`) when it is whole. 335 MB unpacked installed in 6 seconds, 663 MB in 8.

## Sizes

**The size shown is the size unpacked; the download is about half.** A file that stops growing at half the shown size is finished, not stalled.

| Pack | Shown | Download |
|---|---|---|
| Orchestral Woodwinds | 7.6 GB | 4.7 GB |
| Punch and Tilt (came without a Push) | 663 MB | 417 MB |
| Drum Essentials | 345 MB | 213 MB |
| Orchestral Strings | 4.4 GB | |
| Orchestral Brass | 3.1 GB | |
| Orchestral Mallets | 2.9 GB | 1.3 GB |
| String Quartet by Spitfire Audio | 1 GB | |
| Brass Quartet by Spitfire Audio | 729 MB | |
