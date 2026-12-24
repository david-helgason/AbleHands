# Ableton Live: Rendering notes to audio: Live's own export, the real-time way, stopping, what goes silent

Part of the Ableton Live skill (`../SKILL.md`). Paths are as in that file.

## Export: Live's own, many times faster than real time (run 2026-12-22)

`ableton/export OUT.wav --beats N [--track NAME] [--start-bar N]` drives `File > Export
Audio/Video...` through `bin/hands`. Live need not be in front; the screen must be unlocked (and
look-only off, as it is as a rule). 16 s of one seat is written in 0.4 s (3.4 s with the dialog work); a 41 s piece on
sixteen tracks in 4.5 s.

- The dialog "Export Audio/Video": PopUpButton "Rendered Track Chooser" (Main, All Individual
  Tracks, Selected Tracks Only, then every track by name), number boxes "Start of Rendered Audio
  File (Bar|Beat|Sixteenths)" and "Length of ... (Bar|Beat|Sixteenths)", On/Off Buttons ("Render
  as Loop", "Normalize", "Create Analysis File", "Encode PCM", "Encode MP3" ...), PopUpButtons
  "File Type" (WAV, AIFF, FLAC), "Sample Rate", "Recording Bit Depth" (16, 24, 32), "Export", "Cancel".
- **The number boxes take no value, only steps up and down.** `hands set` now steps such a box
  to the number and reads it back (400 steps in under a tenth of a second). A length is a count:
  8 bars, 0 beats, 0 sixteenths (the sixteenths box stood at 1 and added an eighth of a second).
- The start and length do not follow the loop or anything a script can set, and the length goes
  back to its own default each time the dialog opens: set all six boxes every time. File type,
  sample rate and bit depth are remembered.
- **Live's pop-up menus** open on a plain press, Live behind, as a window of their own with no
  title that holds MenuItems; the chosen row's title starts with "✔ ". They take no cancel: a
  second press on the pop-up closes them. `hands choose` and `hands rows` know this now.
- "Export" answers the press with an Accessibility error (-25204) because the save panel is
  already up: the tool takes that as done. The save panel is the system's: an unnamed TextField
  (the first) for the name, Button "Save". It points at the project folder. A single track's
  file is named "NAME TRACK.wav".
- **An export plays the Arrangement clips of a track on monitoring In; playing in real time does
  not.** Seats that still hold the notes of an earlier render sound in an export.
- A track chosen by name gives that track after its own devices: "Mix" is all seats after the
  shared reverb, before the main volume.

### Knob moves in an export: copies of the seats

A script can write automation only into a Session clip (`clip.create_automation_envelope`,
`envelope.insert_step(beat, length, value)`; on an Arrangement clip it raises "Not a session
clip"). `track.duplicate_clip_to_arrangement(clip, 0.0)` carries the envelope into the
Arrangement as automation. That automation then stays on the track: deleting the clip does not
remove it, a later clip without an envelope plays under the old moves, and only a clip that
brings an envelope for the same knob writes over it. So the seats themselves never get any:

`ableton/render NOTES OUT.wav --fast` asks the script to `stage` every seat that has notes: a
copy of the track called "NAME ~export" (0.3 to 1.1 s each, sound and knobs included) gets the
notes and one envelope per moved knob; then "Mix" is exported and `unstage` deletes the copies,
automation and all. The seats' own Arrangement is emptied first (see above).

- Unmuting the copy in the same ask as the copying does not hold (a muted second track for
  short notes gave a silent copy): the render unmutes it with a separate `mute` ask.
- Checked on the example piece (41 s, sixteen tracks, 113 knob moves): the fast file and the
  real-time file agree second by second within 1 dB; two fast runs are the same. 32 s in all,
  of which 16 s copying tracks and 4.5 s the export.
- With look-only on it fails with "export: refused: look-only is on" and removes its copies; a
  stop (SIGTERM) midway leaves no copy, no file and no dialog.
- "silent_seats" is null in a plain fast render (there are no meters to read). With
  `--seat-files` the export is of "All Individual Tracks" instead: the Mix file becomes OUT.wav,
  each copy's file goes to the folder "OUT seats" (OUT without .wav) as "SEAT.wav", the other
  tracks' files are removed, and "silent_seats" names every seat with notes whose file stays
  under -80 dBFS. Checked: a note under the quartet's range was named, the mix is the same as
  without, The example (41 s, now 19 tracks with notes) took 44 s in all this way: 21 s copying
  tracks, 9 s the all-tracks export (4.5 s for the Mix alone). The copying is a fixed cost per
  track, so the fast render pays off on long songs, not on short tests. Measured on long ones:
  a 7-minute song on 8 tracks with 341 knob moves, 74 s with `--seat-files` (12 s copying, 55 s
  export); a 7-minute song on one track, 41 s.
- A knob set by hand while the Arrangement plays holds against automation (the knob reads
  "overridden") until someone presses Re-Enable Automation.
- `Song.loop` read in the same ask that set it gives the old value; ask again to see it.

### Other file types and sizes (2026-12-23)

`ableton/export` takes `--rate`, `--bits`, `--type WAV|AIFF|FLAC`, `--mono` and `--normalize`;
every one is a control with an identifier in the dialog (`Base.SampleRateBox.SampleRate`,
`Base.FileTypeBox.FileType`, `…BitDepthBox.BitDepth`, `Base.ConvertToMonoBox.ConvertToMono`).
Checked by reading the files back: WAV 48 kHz 24 bit stereo (the default), FLAC 44.1 kHz 16 bit
mono normalized, AIFF 96 kHz 32 bit float. Each took 2.5 s for 4 s of music. Live remembers the
dialog's last choices, so the command sets every one each time.

## Rendering to a file with no export dialog

`ableton/render NOTES.json OUT.wav`: the script writes the notes into the Arrangement, every seat
plays into an audio track "Mix" (with Live's Reverb on it), and "Mix" is recorded into the track
"Render" (`Song.record_mode`, real time). The file lands in the project's `Samples/Recorded`
and is copied out. Learned on the way:

- An input of "Resampling" records Live's main output after the main volume: with the main volume
  down the file is silent. Recording from a track ("Mix", "Post Mixer") is independent of it,
  so a render can run with the room silent.
- A track on monitoring In does not play its clips: the render switches seats to Auto and back.
- A Session clip on a track plays instead of its Arrangement: the render removes them
  (`back_to_arranger` is also set false).
- Live names the recorded file a moment after stopping: ask again until it is there.
- Checked: six seats, 8 beats at 90, file 8.45 s, 48 kHz 24 bit stereo, sound from second 0 to 6
  (peaks −14 to −23 dBFS), then the tail falls to −80. Not checked by ear.

`ableton/render SONG.mid OUT.wav` takes a standard MIDI file instead: each MIDI channel goes to the
seat that the seat plan gives that channel (channels with no seat are named in the answer as
`unplaced_channels`). Live's script interface has no tempo changes over time, so the render keeps
the file's own timing another way: every note is placed by its real time in seconds and Live runs
at a fixed 120. Checked: a file with 4 beats at 120 then 4 beats at 60 and a 3 s tail gave a file
of 9.09 s (6 + 3 expected).

A notes file in the format of `logic/render` (`{"notes": [[start s, pitch, velocity, length s,
channel, style], ...]}`) is taken as it is: one file serves both apps. A style name becomes the
Technique knob of a quartet seat ("Tremolo" 127, "Sustain" 64, ...), short styles go to the
seat's second track (see above); a style the sound has nothing for (col legno) is played as
normal and named in the answer under `styles_played_as_normal`.
A seat has one style at a time. Checked on three violin notes Sustain, Tremolo, Sustain over a
horn: the listening tool, asked directly, heard the tremolo on the second only.

`"moves": [[beat, "Violins I", "Technique", 127], ...]` in NOTES.json turns a knob of a seat's
first device while the recording runs (the render sleeps until each beat and sends the `macro`
ask; about a tenth of a second exact), and puts every moved knob back afterwards. Checked with
three long notes and Technique 64, 127, 0: the listening tool heard sustained with vibrato, then
bowed tremolo, then a soft, airy note. The same ask works while playing live: whoever sends the
notes can send `{"ask": "macro", ...}` to the script just before a phrase.

The knob name `"Track Volume"` is the track's own fader (0 to 1), on any track, also one with no
rack. Each value holds until the next, so a curve is several moves per beat. Measured 2026-12-24
on a pad and on a second track for short notes, recorded and with `--fast`: 0.85, 0.55, 0.4 gave
0, -12 and -18 dB in both. The values as Live shows them, within 0.05 dB:

| dB | +6 | 0 | -6 | -12 | -18 | -24 | -30 | -36 | -42 | -48 | -54 | -60 | silence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 1.0 | 0.85 | 0.700 | 0.550 | 0.400 | 0.3024 | 0.2384 | 0.1870 | 0.1429 | 0.1035 | 0.0678 | 0.0346 | 0 |

A render that names a companion track sets that track's fader (the job's "volume", or the seat's
own fader), and it stays so afterwards.

## Stopping a render; what a render leaves (2026-12-22)

Send `ableton/render` SIGTERM or SIGINT: it stops Live's recording and playing, puts monitoring,
mutes and knobs back, writes no file and exits 3 (checked: stopped after 9 s, the next render ran).
SIGKILL leaves Live recording with seats on monitoring Auto: do not use it.
A render leaves in the set: its notes as Arrangement clips on the seat tracks (replaced by the next
render), a new audio clip on the "Render" track and a file under the project's Samples/Recorded,
and any "SEAT short" track it had to make. None of it is heard when the seats are played live
(monitoring In). The set then counts as changed; `ableton/live-save` keeps it, nothing breaks if
it is not saved. One render at a time: two at once would share the tracks.

The Spitfire String Quartet racks are silent below key 36 (Musicologist's measurement,
2026-12-22: keys 28 to 35 gave nothing on Double basses and Cellos). The Double basses seat plays
"Double Bass Section" since.

## An armed seat is silent in a render

Live arms the track that was selected last (loading a sound selects its track). While the
Arrangement records, an armed MIDI track records a new, empty clip over its own notes and plays
nothing: a freshly made seat gave pure silence in render after render, with no error, until
another track happened to be selected. First taken for slow sample loading; it was not (a test
track stayed silent for five minutes and sounded at once when disarmed). Now the `record` ask
disarms every other track first, and `ableton/render` names every seat that had notes and never
sounded under `silent_seats` (it watches the meters with the `meters` ask).

## Recording writes automation unless Automation Arm is off

With Live's Automation Arm on (`Song.session_automation_record`, on by default), every knob or
mute changed while the Arrangement records is written into the set as automation and replayed by
every later playback: renders after a "moves" test had whole notes missing, and a seat muted
itself at the same bar each time. The script has no call that deletes Arrangement automation.
Now: the `record` ask switches Automation Arm off first; `{"ask": "automated"}` lists knobs that
carry automation. The only cure found for a track that has it: delete the track and let
`ableton/live-seats` make it again (the MIDI port must exist at that moment, or the new track's
input cannot be chosen; a stand-in source of the same name does).

## An example that uses everything

`ableton/examples/showpiece.json` (Logic notes format, 296 notes, 38 s): pizzicato strings with
harp and flute, a violin tune over tremolo with horn, staccato brass over spiccato strings, and a
held chord faded out by controller 11 (which the render turns into Dynamics moves).
`ableton/render ableton/examples/showpiece.json OUT.wav --tail 3` makes the second tracks it
needs and takes about 45 s. What balancing it taught: short notes follow velocity and are far
louder than long ones at the same velocity (pizzicato at velocity 100 peaked 15 dB over a full
tremolo section; about 60 to 75 sits right), harp about 40, a flute tune about 45, brass
staccato about 60 to 75, and a horn line needs to lie above the string pad to be heard.

## Where the export lands, and other sets (2026-12-22)

- Live's save panel does not point at the open set's project folder but at the folder of the
  **last export**, which may be another project's. `export` looks for its file in the set's
  folder, then in every folder an earlier export landed in (remembered in
  `~/Library/Application Support/AbleHands/export-folders`), then in `~/Music/Ableton` two folders
  deep, and moves it from there. Seen when a scratch set exported right after the orchestra set.
- A render used to fail in a set that has a MIDI track without an instrument ("the Mix track could
  not be set up: not routed: 1-MIDI"): such a track makes no sound and cannot play into Mix.
  `render` now leaves those tracks alone. Live's own empty set starts with two of them.
- Proven on a new empty set (a copy of Live's `DefaultLiveSet.als` in a folder that holds an
  "Ableton Project Info" folder): `live-seats ableton/examples/simple-seats.json` made Keys, Bass
  and Pad with Drift on channels 1 to 3 in 4 s, and `render` wrote audio both in real time and
  with `--fast --seat-files`. With no sender running the answer says "Live offers no MIDI input
  called AbleHands": the tracks then stay on "All Ins" and are put right on the next run while the port exists.
- The export dialog's controls all carry identifiers (`Base.RenderedTrack`,
  `Base.FinalButtonsBox.ExportButton`, …) and so does the system's save panel
  (`saveAsNameTextField`, `OKButton`). The rows of the track chooser are, in every language:
  Main, all individual tracks, selected tracks only, then the tracks.

## A recording beside the seats: do they line up? (measured 2026-12-23)

Four short clicks at 1.0, 2.5, 4.2 and 7.75 s in an audio file, put into the Arrangement at beat 0
with `"warp": false` (`audio` ask), and Drift notes placed at the same times (beat = seconds x 2,
the set at 120), each track exported alone: the recording's clicks came out at exactly those times,
the notes within 0.4 ms of them. So an unwarped recording at beat 0 and notes placed by real time,
as `render` places them, stay together with no tempo map and no warping. The two other
questions are measured below.

**A long recording at another sample rate:** a five-minute 44.1 kHz mono file, unwarped in the
48 kHz set, exported: its clicks at 1, 150 and 299 s came out at 1.0, 150.0 and 299.0 s. No drift.

## How late each seat's sound starts (measured 2026-12-23)

One note per seat at velocity 90, rendered with `--fast --seat-files`; the time after the note's
place at which the sound's level first reached a tenth (-20 dB) and a half (-6 dB) of its own
peak, in steps of 5 ms. One pitch per seat: other registers and velocities may differ.

| Seat | a tenth | a half |
|---|---|---|
| Harp, Timpani | 0 ms | 5 ms |
| Clarinet | 10 | 35 |
| Flute | 25 | 50 |
| Bassoon, Tuba | 5 | 50 |
| Trombone | 5 | 65 |
| Trumpet | 10 | 70 |
| Cellos | 10 | 80 |
| Horn | 25 | 90 |
| Oboe | 15 | 120 |
| Violins I | 25 | 155 |
| Violins II | 25 | 190 |
| Double basses | 10 | 205 |
| Violas | 15 | 325 |
| Synth (Warm Analog Pad) | 455 | 625 |

So against a piano, every sampled seat begins within 25 ms of its note, but several take 0.1 to
0.3 s to bloom; the pad is half a second late by nature. To make entries land, a note can be
placed early by its seat's figure (not tried by ear).

## What somebody left on in the set (2026-12-24)

One setting at a time switched on in a scratch set, then rendered both ways and compared with a clean render:

| Left on | Recorded | `--fast` |
|---|---|---|
| a solo on any track, also a return | silent | silent |
| "Mix" muted | silent | silent |
| the Arrangement loop | silent | right |
| a crossfader fully to the other side of a seat | that seat silent | the same |
| punch in/out, metronome, overdub, groove amount, 3/4, another tempo, Follow, a seat muted | right | right |

`render` now takes solos, the muted Mix and the loop off while it works, names them in `"set_aside"` and puts them back, also when it is
stopped. `"all_silent": true` says that the file holds no sound at all. The crossfader is left alone: it is part of the mix.

The other ways out of Live, tried the same day: `export` (the main output or one track) is silent under a solo elsewhere, and for a
muted track; it respects both and says `"all_silent": true` with the reason under `"perhaps"`. The loop makes no difference to it.
`bounce-track` gives the track's full sound whatever is on solo, muted or looped.
