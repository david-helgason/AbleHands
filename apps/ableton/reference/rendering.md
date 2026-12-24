# Ableton Live: rendering and export, in detail

The long version behind [LEARNINGS.md](../LEARNINGS.md): how each way of making a file works, what was measured and how. Seen on
Live 12.4.17 Suite on one Mac, December 2026. Paths are from the repository's root.

- [Which way to use](#which-way-to-use)
- [The export dialog](#the-export-dialog)
- [The real-time render](#the-real-time-render)
- [The fast render](#the-fast-render)
- [What goes into a render](#what-goes-into-a-render)
- [Fader values in dB](#fader-values-in-db)
- [Stopping, and what is left behind](#stopping-and-what-is-left-behind)
- [Settings left on in the set](#settings-left-on-in-the-set)
- [Timing](#timing)
- [Balancing an example](#balancing-an-example)

## Which way to use

| | What it does | Time | Screen |
|---|---|---|---|
| `render` | records the seats through "Mix" in real time | the length of the piece | may be locked |
| `render --fast` | copies the seats, exports "Mix" | 32 s for a 41 s piece on 16 tracks | must be unlocked |
| `render --fast --seat-files` | the same, and a file per seat | 44 s for that piece with 19 tracks | must be unlocked |
| `export` | exports the set as it stands | 4.5 s for that piece | must be unlocked |

- Copying the tracks is a fixed cost: 0.3 to 1.1 s each. So `--fast` pays off on long songs, not on short tests. A 7-minute song on 8 tracks
  with 341 knob moves took 74 s with `--seat-files` (12 s copying, 55 s export); one on a single track took 41 s.
- The fast and the recorded file of the 41 s piece, with 113 knob moves, agree second by second within 1 dB. Two fast runs are the same.

## The export dialog

`File > Export Audio/Video...`, driven with Live behind.

- **What to export** is a PopUpButton whose rows are, in every language: Main, all individual tracks, selected tracks only, then each
  track. A track chosen by name comes after its own devices, so "Mix" is all seats after the shared reverb and before the main volume.
- **Start and length** are six number boxes (bar, beat, sixteenths) that take steps, not values; `hands set` does 400 steps in under a
  tenth of a second. Length is a count: 8 bars, 0 beats, 0 sixteenths. The boxes follow nothing a script can set, and the length goes back
  to its own default each time, so all six are set every time.
- **Remembered from last time:** file type, sample rate and bit depth. `export` sets every one regardless.
- **Identifiers:** `Base.RenderedTrack`, `Base.SampleRateBox.SampleRate`, `Base.FileTypeBox.FileType`, `…BitDepthBox.BitDepth`,
  `Base.ConvertToMonoBox.ConvertToMono`, `Base.FinalButtonsBox.ExportButton`. The system's save panel has `saveAsNameTextField` and `OKButton`.
- "Export" answers the press with error -25204, because the save panel is already up. The tool takes that as done.
- **Where the file lands:** in the folder of the last export, which may be another project's. `export` looks in the set's folder, then in
  every folder an earlier export used (kept in `~/Library/Application Support/AbleHands/export-folders`), then two folders deep in
  `~/Music/Ableton`, and moves the file. A single track's file is named "NAME TRACK.wav".
- **File types read back:** WAV 48 kHz 24 bit stereo (the default), FLAC 44.1 kHz 16 bit mono normalized, AIFF 96 kHz 32 bit float. Each took
  2.5 s for 4 s of music.

## The real-time render

The script writes the notes into the Arrangement, every seat plays into the audio track "Mix", which has Live's Reverb, and "Mix" is
recorded into the track "Render". The file lands in the project's `Samples/Recorded` and is copied out.

- Seats are switched from monitoring In to Auto and back, since a track on In does not play its clips.
- Session clips on the seats are removed, and the Arrangement is given back its tracks.
- "Render" records from "Mix", not from "Resampling", so the main volume may be at silence.
- Live names the recorded file a moment after stopping, so the script is asked until it is there.

## The fast render

A script can write automation only into a Session clip. Copying that clip into the Arrangement (`duplicate_clip_to_arrangement`) takes it
along, and then it stays on the track whatever happens to the clip. So the seats never get any:

1. `stage` copies each seat that has notes to "NAME ~export", with its sound and knobs, and writes the notes and one envelope per moved knob.
2. The seats' own Arrangement is emptied, because an export plays a track's clips even with monitoring on In.
3. "Mix" is exported. With `--seat-files` all individual tracks are, and each copy's file goes to the folder "OUT seats" as "SEAT.wav".
4. `unstage` deletes the copies, automation and all.

- A copy is unmuted by a question of its own: unmuting it in the same question as the copying does not hold.
- `"silent_seats"` names seats whose file stays under -80 dBFS. Without `--seat-files` there is nothing to read, and it is null.

## What goes into a render

- **Notes** as JSON, in the same form as `apps/logic/commands/render` takes (`{"notes": [[start s, pitch, velocity, length s, channel, style], …]}`),
  so one file serves both apps.
- **A style** becomes the knob position the seat plan gives it, and short styles go to the seat's second track. A style the sound has
  nothing for is played as normal and named under `styles_played_as_normal`. A seat has one style at a time.
- **A MIDI file:** each channel goes to the seat the plan gives it; the others are named under `unplaced_channels`. Live's script
  interface has no tempo changes over time, so every note is placed by its real time in seconds and Live runs at 120. Checked: 4 beats at 120,
  4 beats at 60 and a 3 s tail gave 9.09 s.
- **Knob moves:** `"moves": [[beat, "Violins I", "Technique", 127], …]`. Real time turns them within about a tenth of a second and puts the
  knobs back at the end. Each value holds until the next, so a curve is several moves a beat.
- **`"Track Volume"`** as a knob is the track's own fader, on any track. Values of 0.85, 0.55 and 0.4 gave 0, -12 and -18 dB both ways.
- A render that names a companion track sets that track's fader, and it stays so afterwards.
- **A new set works too:** `live-seats` with `examples/simple-seats.json` made three seats in an empty set in 4 s, and both renders wrote audio.

## Fader values in dB

As Live shows them, within 0.05 dB:

| dB | +6 | 0 | -6 | -12 | -18 | -24 | -30 | -36 | -42 | -48 | -54 | -60 | silence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 1.0 | 0.85 | 0.700 | 0.550 | 0.400 | 0.3024 | 0.2384 | 0.1870 | 0.1429 | 0.1035 | 0.0678 | 0.0346 | 0 |

## Stopping, and what is left behind

- **SIGTERM or SIGINT** stops Live, puts monitoring, mutes and knobs back, writes no file and exits 3. A fast render also removes its copies
  and closes the dialog. SIGKILL leaves Live recording with the seats on Auto.
- **A finished render leaves** its notes on the seats until the next one, a clip on "Render" with its file in `Samples/Recorded`, and any "SEAT
  short" track it made. None of it is heard live. The set counts as changed.

## Settings left on in the set

One at a time in a scratch set, compared with a clean render:

| Left on | Real time | `--fast` |
|---|---|---|
| a solo on any track, also a return | silent | silent |
| "Mix" muted | silent | silent |
| the Arrangement loop | silent | right |
| a crossfader fully to the other side of a seat | that seat silent | that seat silent |
| punch in or out, metronome, overdub, groove amount, 3/4, another tempo, Follow, a seat muted | right | right |

- That was before `render` took care of the first three. It now sets them aside while it works, names them in `"set_aside"` and puts them back, also when
  stopped. The crossfader is part of the mix and left alone. `"all_silent": true` means that the file holds no sound.
- `export` is silent under a solo elsewhere and for a muted track, and gives the reason under `"perhaps"`. The loop makes no difference to it.
- `bounce-track` gives the track's full sound whatever is soloed, muted or looped.

## Timing

**A recording beside the seats.** Clicks at 1.0, 2.5, 4.2 and 7.75 s in an audio file, put unwarped at beat 0, came out at exactly those times. Notes
placed at the same seconds came within 0.4 ms of them. In a five-minute 44.1 kHz file in the 48 kHz set, the clicks at 1, 150 and 299 s did not drift.

**How late each sound starts.** One note per seat at velocity 90, one pitch each, in steps of 5 ms: the time until the level reached a tenth
(-20 dB) and a half (-6 dB) of its own peak. Other registers and velocities may differ.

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

To make entries land together, a note could be placed early by its seat's figure. That was not tried by ear.

## Balancing an example

`apps/ableton/examples/showpiece.json` (296 notes, 38 s) uses most of this: pizzicato, tremolo, staccato, spiccato, and a chord faded out by
controller 11, which the render turns into moves of the knob "Dynamics". It takes about 45 s with `render … --tail 3`.

Short notes are far louder than long ones at the same velocity. What sat right there: pizzicato and brass staccato at 60 to 75, harp about 40, a flute
tune about 45. A horn line had to lie above the string pad to be heard.
