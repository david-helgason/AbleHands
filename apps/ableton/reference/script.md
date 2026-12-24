# Ableton Live: the control script inside Live: what it can and cannot do, a whole request, long messages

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

## A whole request: record, loop, try it on another sound (2026-12-23)

"Record what I play, loop it, try it on tremolo strings, send me the audio", run from start to end:
`new` a MIDI track, `route` its input, `take` on and off, then

    apps/ableton/commands/loop-take "Keys" "Violins I quartet" --knob Technique=127 --play --render loop.wav

which writes the take as a looping Session clip on the other track, turns the knob, starts the loop
and records four times round into a file. The knob stays where it was put, and the loop plays until
it is stopped (`launch` with `stop`). A test sender must stamp its notes with the real time (see
"MIDI ports and senders" in ../LEARNINGS.md).

## Messages longer than about 8000 bytes

One UDP message on this Mac carries at most 9216 bytes: a long answer made Live log "could not
answer: OSError(40, 'Message too long')" and the asker saw silence; a long question (the notes of
a whole piece for one seat) would not have left at all. Since script version 9, `apps/ableton/commands/ask`
and the script pass anything over 8000 bytes through a file under
`~/Library/Application Support/AbleHands/long` (`question_in_file` / `answer_in_file`), removed
after reading. Checked with a 900-note `arrange` question.

## Measured

Two tracks (Drift on channel 11, Analog on channel 14), monitoring In, one note each over a test
port: both meters rose (0.71 and 0.74 of full) and fell when the notes ended. No track has to be
selected for this, unlike Logic's stack.

Playing live: one `style` or `knobs` question takes about a tenth of a second. Making fifteen seats in an empty set takes
3 s; `sound` replaces a track's devices in 0.2 to 1.7 s. Restarting Live on a saved set takes 2 s until the script answers,
but pauses pack downloads; paused ones then read "press Enter to continue downloading", finished ones "press Enter to
install", and `hands download-pack` does all three.

`explore` runs Python inside Live. It answers only while the marker file
`~/Library/Application Support/AbleHands/ableton-explore` exists; `apps/ableton/commands/reload` needs it too.

## What was tried of the questions

- **Capture**, Live stopped: three notes 0.6 s apart became a looping 4-beat clip in the track's first Session slot, notes on
  beats 0, 1.00 and 2.00, length 0.66, velocities as sent. Live started playing it at once.
- **Take**: notes played at beats 0, 1, 4, 7.5 and 10 by another track came back exactly there. The start marker stood
  0.19 to 0.21 beat into the clip. Other tracks are disarmed for the take and armed again after. It refuses while Live plays,
  and over Arrangement material unless `"over": true`.
- **Params**: tried on Reverb, Auto Filter, Compressor, Utility and EQ Eight. ms and s, Hz and kHz are understood, and a
  choice is given by its name ("Bell"). A value outside the range is refused and nothing in that message is changed.
- **Automate**: a filter ramp of 200 Hz to 5 kHz and back moved the Frequency knob that way with the clip playing. A volume
  swell copied with `place` came out in `apps/ableton/commands/export`.
- **Warp**: Live refuses a marker out of order with its neighbours and always keeps one, so the question slides the last old
  one out of the way first. It replaces the clip's markers.
- **Audio**: a 2 s tone at 120 came in as 4 beats and sounded when launched. Gain 0.3 reads -6.2 dB.
- **Route**: the target's meter follows the source, and Live shows "Track In" as the channel. Muting the source with a Utility silenced both.
- **Undo**: two locators and a clip, asked for within a few seconds, came back as one step.
