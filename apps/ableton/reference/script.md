# Ableton Live: the script inside Live, in detail

The long version behind [LEARNINGS.md](../LEARNINGS.md): what a script inside Live can reach, how long things take, and what was tried of
each question. Seen on Live 12.4.17 Suite on one Mac, December 2026. Every question is listed in [ABILITIES.md](../ABILITIES.md).

- [What a script can reach](#what-a-script-can-reach)
- [How long things take](#how-long-things-take)
- [Long messages](#long-messages)
- [Running Python inside Live](#running-python-inside-live)
- [A whole request](#a-whole-request)
- [What was tried of the questions](#what-was-tried-of-the-questions)

## What a script can reach

Ableton has no official reference for the Python interface itself. Its names are those of the Live Object Model
(docs.cycling74.com/apiref/lom, written for Live 12.4.5), plus a few more.

- **In the reference:** `Song.tracks`, `create_midi_track`, `delete_track`, `Track.name`, `Track.arm`; `Track.input_routing_type` and
  `input_routing_channel` with their `available_…` lists; `ClipSlot.create_clip`, `Clip.add_new_notes`; `Song.start_playing`,
  `stop_playing`, `tempo`, `is_playing`; `Track.insert_device(name)` for Live's own devices (Live 12.3 and later).
- **Works, but is not in it:** `Track.current_monitoring_state` (0 In, 1 Auto, 2 Off), `Application.browser` with `load_item` for presets and pack
  sounds, and opening a UDP socket.
- **No call found:** saving the set, exporting audio, opening a given set. Opening works from outside with `open FILE.als`; saving and
  exporting are menu rows.

## How long things take

| What | Time |
|---|---|
| one `style` or `knobs` question | about 0.1 s |
| a new track with Drift, volume, a send and a filter set: five questions | 1.3 s |
| `sound`, which replaces a track's devices | 0.2 to 1.7 s |
| fifteen seats in an empty set | 3 s |
| Live started again on a saved set, until the script answers | 2 s |

Starting Live again pauses pack downloads. A paused one then reads "press Enter to continue downloading" and a finished one "press Enter to
install"; `hands download-pack` starts, continues and installs.

## Long messages

One UDP message on this Mac carries at most 9216 bytes. A longer answer made Live log `OSError(40, 'Message too long')`, and the asker saw
silence. So `ask` and the script pass anything over 8000 bytes through a file in `~/Library/Application Support/AbleHands/long`
(`question_in_file`, `answer_in_file`), removed after reading. Checked with an `arrange` question of 900 notes.

## Running Python inside Live

`explore` runs Python given in the question. It answers only while the file `~/Library/Application Support/AbleHands/ableton-explore`
exists. `apps/ableton/commands/reload` needs it too.

## A whole request

"Record what I play, loop it, try it on tremolo strings, send me the audio" was run from start to end: `new` for a MIDI track, `route` for its
input, `take` on and off, then

    apps/ableton/commands/loop-take "Keys" "Violins I quartet" --knob Technique=127 --play --render loop.wav

This writes the take as a looping Session clip on the other track, turns the knob, starts the loop and records four times round into a
file. The knob stays where it was put, and the loop plays until `launch` with `stop`.

## What was tried of the questions

- **Playing live:** two tracks on channels 11 and 14, monitoring In, one note each: both meters rose and fell. Neither was selected.
- **Capture,** Live stopped: three notes 0.6 s apart became a looping 4-beat clip in the track's first slot, on beats 0, 1.00 and 2.00, with their
  velocities. Live started playing it at once.
- **Take:** notes played by another track at beats 0, 1, 4, 7.5 and 10 came back exactly there. The start marker stood 0.19 to 0.21 beat into the
  clip. Other tracks are disarmed meanwhile and armed again. It refuses while Live plays, and over Arrangement material unless `"over": true`.
- **Params:** Reverb, Auto Filter, Compressor, Utility and EQ Eight. ms and s, Hz and kHz are understood; a choice goes by its name ("Bell"). If one
  value is out of range, nothing in the message is changed.
- **Automate:** a filter ramp from 200 Hz to 5 kHz and back moved the knob that way with the clip playing. A volume swell copied with `place` came
  out in an export.
- **Warp** replaces the clip's markers. Live refuses one out of order and always keeps one, so the last old one is moved out of the way first.
- **Audio:** a 2 s tone at 120 came in as 4 beats and sounded when launched. Gain 0.3 reads -6.2 dB.
- **Route:** the target's meter follows the source, and Live shows "Track In" as the channel. Muting the source with a Utility silenced both.
- **Undo:** two locators and a clip, asked for within a few seconds, came back as one step.
