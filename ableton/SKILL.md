# Ableton Live (12.4.17, Suite) — what FooHands knows

Two ways in, used together:

1. **A script of our own inside Live** (`remote-script/FooHands/`, a control surface script in
   Live's own Python 3.11). It answers questions on 127.0.0.1 (UDP 19741): what tracks there are,
   whether the seats are listening; and it makes tracks, sets their MIDI input, channel and
   monitoring, loads built-in instruments, writes notes into clips, starts and stops. No screen
   control, no Accessibility permission, Live need not be in front.
2. **`bin/hands --app com.ableton.live`** for the few things a script cannot do: Live's Settings
   (switching the script on, the audio device), start-up notices, quitting, the browser's packs.
   Live 12 describes nearly all of its window to Accessibility (control bar, browser, tracks,
   clip slots, Settings).

## Commands

- `ableton/live-setup PORT NAME:CHANNEL[:INSTRUMENT] ...` does everything: installs the script,
  starts Live, answers the audio notice, switches the script on (first time only), sets the audio
  output to "Use System Device" when none is set, makes the tracks. Measured: Live not running to
  two ready tracks in 9.5 s, with no screen control once the script had been switched on before.
- `ableton/live-ready PORT NAME:CHANNEL ... [--fix]` is the look (and the fix by script only).
  `--state` lists the set. One JSON line; exit 0 ready, 1 not ready, 2 could not tell.

## What a script can and cannot do (read from the documentation, 2026-12-22)

Official reference: the Live Object Model at docs.cycling74.com/apiref/lom (it documents Live
12.4.5). The Python control surface interface itself has no official reference from Ableton; the
names are the same as the Live Object Model's, plus a few more.

- Official: `Song.tracks`, `create_midi_track`, `delete_track`, `Track.name`;
  `Track.input_routing_type` / `input_routing_channel` with their `available_...` lists; `Track.arm`;
  `Track.insert_device(name)` for built-in devices (Live 12.3 and later; no plug-ins, no Max
  devices); `ClipSlot.create_clip`, `Clip.add_new_notes`; `Song.start_playing`, `stop_playing`,
  `tempo`, `is_playing`.
- Works here, but not in the official reference: `Track.current_monitoring_state` (0 In, 1 Auto,
  2 Off, as observed), `Application.browser` with `load_item` (presets and pack sounds),
  opening a UDP socket in the script.
- No call found: saving the set, exporting audio to a file, opening a given set. (Opening works
  from outside with `open file.als`. Saving and export are menu rows: `bin/hands` territory.)

## Learned the hard way

- A script is read when Live starts. Choosing "None" and the script again starts it anew but with
  the old code: after changing the script, quit and start Live.
- Monitoring "In" makes a track play what arrives live and silences its own clips. For clips to
  sound, the track needs Auto.
- A second freshly made track offered its input list only a moment later: the fix runs twice.
- Two MIDI sources with one name: while the sending app's source exists, a test sender with the
  same name is not heard (same as in Logic). Test with a port name of your own.
- Live's pop-up lists (Settings) are windows of their own, with MenuItem rows, and they close as
  soon as Live is not in front: bring Live forward, press the pop-up, press the row, in one breath.
- Live calls its main window a dialog while it starts; the tool's guard knows.
- A new set has no file and the title "Untitled". Quitting asks "Save changes to "Untitled" before
  closing?" (Don’t Save / Cancel / Save).
- Browser: Places > Packs lists "N Available Packs"; `hands unfold` opens the row. Each pack row
  shows its size; the list only holds the rows in view.
- "Use System Device" as audio output follows the Mac's output, so Live has no equal to Logic's
  "audio interface is not available" alert when headphones come and go (not yet seen over a
  device change).

## Measured

Two tracks (Drift on channel 11, Analog on channel 14), monitoring In, one note each over a test
port: both meters rose (0.71 and 0.74 of full) and fell when the notes ended. No track has to be
selected for this, unlike Logic's stack.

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
