# Ableton Live: The control script inside Live: what it can and cannot do, its asks, long messages

Part of the Ableton Live skill (`../SKILL.md`). Paths are as in that file.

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

## The script grew (2026-12-22, night)

All of these are in use now: `dialog` (reads what Live asks and can press its button from inside;
seen: "Installing Brass Quartet by Spitfire Audio:" while a pack installed), `monitor`, `arrange`,
`sound` and `browse` (Live's browser: sounds, packs), `delete`, `bus`, `record`, `main`, `version`,
and `explore` (runs Python inside Live; only while the marker file
`~/Library/Application Support/AbleHands/ableton-explore` exists).

- **New code without restarting Live:** `ableton/reload` copies the script and reloads the module
  inside the running Live through `explore`, then swaps the running object's class. Restarting
  Live also works (2 s to the script answering on a saved set) but pauses pack downloads.
- **Quitting** with the set saved: `Live > Quit Live` asks nothing, even with downloads running.
  Paused downloads then read "press Enter to continue downloading", finished ones "press Enter
  to install"; `hands download-pack` does all three.
- **Sounds by script:** `{"ask": "sound", "track": "Harp", "name": "Harp Concert"}` finds a
  browser sound by name and replaces the track's devices (0.2 to 1.7 s each). Tonight's seats:
  strings on "Long All-in-one - String Quartet", brass on "Long All-in-one - Brass Quartet"
  (both Spitfire packs), flutes from the Core Library for the four woodwinds (no oboe, clarinet
  or bassoon there), "Harp Concert", Drift on Timpani, "Warm Analog Pad" on a sixteenth seat
  "Synth" (channel 16).
- **A port that does not exist yet:** Live offers a MIDI input only while its source exists, but
  keeps a track's choice by name afterwards. The seats were pointed at "Musicologist orchestra
  Live" while a stand-in source of that name existed; after it was gone they still read that input.
  Later the same tracks showed an empty input; when a source of that name came back they read it
  again at once, channel kept. So: an absent port reads as no input, and comes back by itself.

## Messages longer than about 8000 bytes

One UDP message on this Mac carries at most 9216 bytes: a long answer made Live log "could not
answer: OSError(40, 'Message too long')" and the asker saw silence; a long question (the notes of
a whole piece for one seat) would not have left at all. Since script version 9, `ableton/ask`
and the script pass anything over 8000 bytes through a file under
`~/Library/Application Support/AbleHands/long` (`question_in_file` / `answer_in_file`), removed
after reading. Checked with a 900-note `arrange` question.

## (older note, kept for the record) Waiting in the script for the next start of Live

`dialog` (read what Live asks and press its button from inside: `Application.current_dialog_message`,
`press_current_dialog_button`, both in the official reference), `monitor`, `arrange` (notes into
the Arrangement, needed for export), `sound` and `browse` (pack sounds through the browser),
`delete`. Written, not yet run: Live reads a script only when it starts, and it is busy downloading.

## Measured

Two tracks (Drift on channel 11, Analog on channel 14), monitoring In, one note each over a test
port: both meters rose (0.71 and 0.74 of full) and fell when the notes ended. No track has to be
selected for this, unlike Logic's stack.
