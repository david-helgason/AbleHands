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
- **A brand-new virtual port** (2026-12-23, Live 12.4.17): a source created while Live was running
  was in a track's offered inputs within 3 seconds, with nothing set in Live's preferences.

## A whole request: record, loop, try it on another sound (2026-12-23)

"Record what I play, loop it, try it on tremolo strings, send me the audio", run from start to end:
`new` a MIDI track, `route` its input, `take` on and off, then

    ableton/loop-take "Keys" "Violins I quartet" --knob Technique=127 --play --render loop.wav

which writes the take as a looping Session clip on the other track, turns the knob, starts the loop
and records four times round into a file. The knob stays where it was put, and the loop plays until
it is stopped (`launch` with `stop`). A test sender must stamp its notes with the real time (see
"Live drops live notes stamped with time zero" in sets-and-settings.md).

## Transport, locators, views, clips (script version 24, 2026-12-23)

All tried in the running Live, with Live behind other apps. One line each; `track` is a track's name.

| Ask | Does |
|---|---|
| `{"ask": "clipset", "track": …, "slot": 0}` | (script version 37) a Session clip: colour, launch mode (Trigger, Gate, Toggle, Repeat), launch quantization (Global, None, "8 Bars" to "1/32"), legato, muted, looping, velocity amount, groove and the pool's grooves. `set: {…}` changes any of these after checking all of them. Without `slot`, `color` of the track. A groove can be changed but not removed (no call found); follow actions are not offered to scripts |
| `{"ask": "where"}` | reads playhead (beats), playing, loop, loop start and length, song length, last event, time signature, metronome, tempo. Sets what is given: `beat`, `loop`, `loop_start`, `loop_length`, `signature: [3, 4]`, `metronome`, and (script version 36) `launch: "1 bar"` (Session launch grid, `"none"` to `"1/32"`), `record_quantize: "1/16"`, `scale: ["D", "Minor"]`, `swing: 0.3`, `punch_in`, `punch_out`, `overdub`, `reenable: true` (overridden automation takes over again); also reads `count_in` (script version 40) |
| `{"ask": "play", "beat": 32}` | plays from a beat; `"arrangement": true` first gives the Arrangement back the tracks that Session clips took over |
| `{"ask": "marks"}` | lists the Arrangement's locators; `"add": {"beat": 32, "name": "passage B"}`, `"remove": NAME`, `"go": NAME` |
| `{"ask": "solo", "track": T, "on": true}` | solo; `"only": true` takes every other solo off. `arm` is the same for record arm |
| `{"ask": "show", "track": T}` | selects a track; with `slot` or `at` also opens that clip in the clip editor (script version 38). `"view": "Arranger"` shows a part of the window, `"hide": "Browser"` hides one. The answer lists the views and which are showing `"focus": "Session"` puts Live's keyboard there (version 45): menu rows for a clip are greyed while it is elsewhere |
| `{"ask": "launch", "track": T, "slot": 0}` | starts a Session clip; `"stop": true` stops the track's clip, with `"all": true` every clip. The answer gives `playing_slot` (-2: stopped by a stop, -1: none) |
| `{"ask": "clip", …, "delete": true}` | empties a Session slot |
| `{"ask": "clip", "track": T, "at": 8, "delete": true}` | removes the Arrangement clip that starts at that beat |
| `{"ask": "capture", "do": true}` | Live's Capture MIDI: what was just played into a monitored track becomes a clip. Without `do` it only says whether Live has anything |
| `{"ask": "undo", "do": true}` | one step of Live's undo history (`redo` likewise); without `do` only says whether there is one |
| `{"ask": "take", "track": T, "on": true}` | records what is played into one armable MIDI track, in the Arrangement, from `beat` (0); `"on": false` stops; asked again without `on`, a moment later, it gives the notes `[pitch, beat, length, velocity]` in Arrangement beats and the tempo (script version 30) |
| `{"ask": "zoom", "direction": "right", "steps": 2}` | zooms the Arrangement (`view` for another); `scroll: true` moves instead. Live accepts it; the effect has not been looked at (script version 40) |
| `{"ask": "stop"}`, `{"ask": "tempo", "bpm": 96}` | stops playback; sets the tempo |
| `{"ask": "volume", "track": T, "value": 0.85}` | a track's fader (0.85 is 0 dB, 1.0 is +6 dB); without `value` reads it |
| `{"ask": "find", "words": ["cello", "section"]}` | instruments, instrument presets and drum kits in the browser whose name holds every word (`max`, default 40) |
| `{"ask": "ready", "seats": [...]}` | changes nothing: how the set measures against a seat plan (used by `ableton/live-ready`) |
| `{"ask": "load"}` | the audio engine's average and peak load, in percent; `"tracks": true` adds each track's share by Live's own measure, heaviest first (script version 38) |
| `{"ask": "sends", "track": T}` | the track's sends by return track name, as value (0 to 1) and what Live shows; `"set": {"A-Reverb": 0.5}` sets first (0.5 shows -20.0 dB) |
| `{"ask": "bypass", "track": T, "on": false}` | switches a device off or on (`"device"`: number or name, default the first); the answer lists the track's devices and which are on |
| `{"ask": "rename", "track": T, "to": NEW}` | renames a track; refused when a track of the new name exists |
| `{"ask": "duplicate", "track": T, "name": NEW}` | a copy right after the track, with devices, clips and settings (script version 25) |
| `{"ask": "scenes"}` | lists the Session rows with their clip counts; `"add": NAME`, `"fire": NAME or number`, `"remove": NAME or number` (script version 26), `"keep": NAME` makes a new scene of the clips playing now (script version 41) |
| `{"ask": "notes", "track": T}` | the track's MIDI clips, Session (`slot`) and Arrangement (`at`), each with its loop and notes `[pitch, start, length, velocity]`; `slot` or `at` picks one (script version 27); `chance` lists notes that play only sometimes (version 41) |
| `{"ask": "edit", "track": T, "slot": 0, "quantize": 1}` | changes one clip's notes: `quantize` (grid in beats, `amount` 0 to 1), `transpose`, `velocity` (a factor); also `name`, `loop: [start, end]`, `double: true` (the loop twice as long, notes repeated), `crop: true` (cut to the loop, after `loop`; script version 38). A note's probability, velocity spread and release velocity survive these changes |
| `{"ask": "insert", "track": T, "device": "Utility"}` | adds one of Live's own devices (name as in the browser; `"at"`: its place). `remove` takes one out by number or name (script version 28) |
| `{"ask": "params", "track": T, "device": "Reverb"}` | every control of one device (number or name, default the first) with value, range, what Live shows and any choices; `match` narrows by name. `"set": {NAME: VALUE}` sets raw values, `"to": {"Decay Time": "2.5 s"}` sets what Live shows. `track` may be a return or `"Main"` (script version 31) |
| `{"ask": "automate", "track": T, "slot": 0, "control": "Volume", "points": [[0, "-24 dB"], [8, "0 dB"]]}` | a control's changes over a Session clip. `device`: a number or name, or `"mixer"` (default: `Volume`, `Pan`, a return's name for its send). Values raw or as Live shows them; ramps between points, `"step": true` holds each; `"clear": true` removes; without `points` reads at the beats in `at` (script version 32) |
| `{"ask": "place", "track": T, "slot": 0, "at": 32, "times": 4}` | copies a Session clip into the Arrangement, end to end; refused over clips already there unless `"over": true`, and for a clip with automation unless `"automation": true` (script version 34) |
| `{"ask": "warp", "track": T, "slot": 0, "points": [[0.5, 0], [1.9, 4]]}` | pins a Session audio clip to the grid: each point is a time in the file (seconds) and the beat it falls on; without `points` reads them. The clip then starts at the first beat, unlooped (script version 35) |
| `{"ask": "route", "track": T}` | a track's input, input channel, output and output channel by name; give any of `input`, `input_channel`, `output`, `output_channel` to set, `"offered": true` to list the choices |
| `{"ask": "audio", "track": T, "path": FILE, "slot": 0}` | puts an audio file on an audio track, in a Session slot or (`"at": beat`) the Arrangement; `warp`, `gain`, `name`; without `path` lists the audio clips; `"delete": true` removes one (script version 29) |
| `{"ask": "new", "kind": "midi", "name": NAME}` | a new track at the end; `kind` midi, audio or return. Live puts a letter before a return's name ("C-NAME"); `delete` takes that full name |

Learned while trying them:

- **Live moves the playhead between calls, not inside one.** A script that sets `current_song_time`
  and reads it back in the same call sees the old place, and `set_or_delete_cue` right after it
  sets the locator at the old place. So `marks` queues its steps (move, set, name, move back), one
  per tick of a tenth of a second, and answers `"queued": true`: ask `marks` again half a second
  later. For the same reason `where` answers with the playhead and loop as they were before its
  own change.
- **Undo steps are Live's, not the script's.** Two locators and a clip, asked for within a few
  seconds, came back as one step; four undo asks went back past things asked minutes before. Do
  not use undo to take back one thing: remove it by its own ask.
- **Capture** with Live stopped: three notes played 0.6 s apart into a seat on monitoring In
  became a looping 4-beat clip in the track's first Session slot, with the notes on beats 0, 1
  and 2; Live started playing it at once. (Live worked the beat out from the notes: 0.6 s is one
  beat at the set's tempo of 100.) `can_capture_midi` stays true after music has been played, so
  "could" does not say that anything new is waiting.
- **Capture with Live stopped changes the set's tempo.** Notes played one per 0.6 s turned a set
  at 120 into 100.5. Read the tempo before `capture` and put it back if the set's tempo matters.
  `capture` then `notes` reads back what was played: three notes came back on beats 0, 1.00, 2.00
  with length 0.66 and the velocity sent.
- **Audio files** (tried with a 2 s tone at 120): the Session clip came in warped, 4 beats long,
  looping, at gain 0.4 (0 dB; 0.3 reads -6.2 dB), and sounded when launched. Live writes a
  `FILE.asd` analysis file beside the source file. So a recording can be played along with the
  seats; whether warping keeps a free-tempo recording in time was not tried (`"warp": false`
  plays it as recorded).
- **Routing one track into another** (tried): `route` the source's `output` to the target audio
  track's name (Live then shows "Track In" as the channel) and set the target's monitoring to In;
  the target's meter then follows the source. Muting the source with a Utility silenced both.
- A Utility inserted after an instrument gives a track its own `Output`, `Mute` and width knobs,
  reachable by the `device` ask.
- A track on monitoring In does not sound its Session clip, though `playing_slot` says it plays
  (the same rule as for Arrangement clips).
- **Recording (`take`)**: the input is whatever the track is set to (`setup` or `route`); the other
  tracks are disarmed for the take and re-armed after. It refuses while Live plays, and over
  Arrangement material unless `"over": true`. Live finishes the recorded clip only after the stop
  call has returned, so the notes need a second ask. The clip's start marker is not 0 (0.19 to 0.21
  beat seen): a note's Arrangement beat is clip start + note start - start marker. Measured with one
  track playing into the recorded one: notes at beats 0, 1, 4, 7.5 and 10 came back exactly there.
  A note sounding at the take's first beat also gets a short copy that ends at that beat; the ask
  leaves it out. So does anything played wholly before the first beat.
- **Device controls (`params`)**: tried on Reverb, Auto Filter, Compressor, Utility and EQ Eight.
  Live has no call from a shown value back to the number, so `to` halves the range until Live shows
  what was asked; ms and s, Hz and kHz are understood, and a choice is given by its name ("Bell").
  A value outside the range is refused and nothing in that message is changed. Not reachable by
  `to`: controls shown as something other than a number, such as Balance ("25L"); give `set`.
  Tried with Live in English only.
- **Automation (`automate`)**: Session clips only; Live's script refuses an Arrangement clip ("Not a
  session clip"). New points replace what lay between the first and last of them; what lies outside
  stays, so `clear` first to start over. A ramp is straight in the control's own raw value, not in
  dB or Hz. Heard by Live's numbers, not by ear: with the clip playing, a filter ramp of 200 Hz to
  5 kHz and back moved the Frequency knob that way. Checked: a volume swell copied with `place` came out in `ableton/export` (the exported level rose with
  it, about 5 s for 8 beats). Not tried: what `render` does with it.
- **Into the Arrangement (`place`)**: the copy takes the clip's automation with it and the control
  follows it on playback. **It then stays on the track**: deleting the Arrangement clips leaves it,
  a clip without automation put over it leaves it, and Live's script has no way to delete it (by
  hand in Live: the control's automation lane). Use a track you can delete, or undo at once.
- **`play` with a beat** (fixed in script version 33): Live starts from `song.start_time`, not from
  the playhead just set, so before this it played from the old start. `where` with `beat` now sets
  both while stopped.
- **Warping (`warp`)**: for a free-tempo recording, give the times where beats fall; Live
  stretches each stretch between them to the set's grid, and `place` puts the clip in the
  Arrangement. Checked by export: six clicks at uneven times came out exactly 2 s apart (4 beats at
  120). Live refuses a marker out of order with its neighbours and always keeps one, so the ask
  slides the last old one out of the way first. Between two points the tempo must be 20 to 999.
  It replaces the clip's markers; finding the beat times in a recording is not part of it.
- `show` with `"view": "Session"` or `"Arranger"` switches the main view without bringing Live forward.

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

## Asks the commands use (also usable by hand)

| Ask | What it does |
|---|---|
| `{"ask": "state"}` | tempo, playing, main volume, the set's name and file, and every track with devices, input, monitoring, mute, arm and meter |
| `{"ask": "mute", "track": T, "on": true}` | mutes or unmutes; without `on` reads |
| `{"ask": "pan", "track": T, "value": -0.5}` | left (-1) to right (1); without `value` reads |
| `{"ask": "macro", "track": T, "name": "Technique", "value": 127}` | a knob of the track's first device, or with `"name": "Track Volume"` the fader of any track (also in `knobs`); `"variation": N` recalls a rack's stored settings |
| `{"ask": "knobs", "set": [[T, KNOB, VALUE], ...]}` | several knobs in one message |
| `{"ask": "meters"}` | how loud each track is right now (0 to 1) |
| `{"ask": "style", "seat": T, "position": N}` | turns the seat's style knob, or (with `track`) unmutes its further track and mutes the others (used by `ableton/live-style`) |
| `{"ask": "companion", "seat": T, "name": NAME, "sound": S}` | makes a seat's further track, muted (used by `ableton/live-seats` and `render`) |
| `{"ask": "stage", "track": T, "length": BEATS, "notes": [...]}` | a copy "T ~export" carrying notes and knob moves, for an export; `{"ask": "unstage"}` removes all copies |
| `{"ask": "automated"}` | which knobs carry automation (a script cannot delete it) |
| `{"ask": "heard"}` | the last style, knob, sound and mute asks that arrived, with their times; `"clear": true` empties the list |
| `{"ask": "remap"}` | rebuilds the controller map after tracks or sounds changed |
