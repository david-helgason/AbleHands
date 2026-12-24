# Ableton Live: sets, settings, ports and the set file, in detail

The long version behind [LEARNINGS.md](../LEARNINGS.md): what was measured, how, and the names of controls and fields. Seen on
Live 12.4.17 Suite on one Mac, December 2026. Paths are from the repository's root.

- [Making a set](#making-a-set)
- [Saving and opening](#saving-and-opening)
- [After a crash](#after-a-crash)
- [The seat plan and several tracks per seat](#the-seat-plan-and-several-tracks-per-seat)
- [The mixer in Live's window](#the-mixer-in-lives-window)
- [The settings window](#the-settings-window)
- [Notes with time stamp zero](#notes-with-time-stamp-zero)
- [How soon a new port is heard](#how-soon-a-new-port-is-heard)
- [The set file](#the-set-file)

## Making a set

- **From Live's own empty set:** a copy of `App-Resources/Builtin/Templates/DefaultLiveSet.als` opens with `open -g`, but its first
  save must be a Save As. Live refuses to save outside a project folder; a folder that holds an empty folder called "Ableton
  Project Info" counts as one. It then says the set was made with another version and offers Save As; the panel already points at the
  project folder. `live-save-as` does this, Live behind.
- **From a saved set:** a copy of an `.als` beside the first one opens as a normal set of the new name, with its samples and
  sounds, and needs no Save As. `live-open --new NAME` does this. Checked by changing the copy and opening the first again: unchanged.
- **Filling it:** fifteen seats made by the script in an empty set took 3 s, in two passes, because a new track offers its
  inputs only on the next look. `live-seats` rebuilds a whole set from the seat plan; `--look` only compares.

## Saving and opening

- `File > Save Live Set` writes a set that has a file: no dialog, Live behind.
- Opening another set takes about 1 s when nothing has changed. With changes Live asks 'Save changes to "NAME" before closing?'.
  Fifteen seats with Live's own Drift were ready 4.4 s after `open -g`.
- **Answering that question by script:** `Application.press_current_dialog_button(n)` with 0 for Don't Save, 1 for Cancel, 2 for
  Save. Found by pressing each and looking at the file's time and the set's contents.
- **With the screen locked:** `open -g` of the set that is already open brings the question up, the script answers Save, and Live
  loads the set again. The script is silent for 2 to 4 s; the whole takes 11 s. `live-save` does this. With no changes Live asks
  nothing and just loads the set.
- The script stays alive across all of this and reports the set's name and file.
- A set saved while its MIDI port was away keeps the tracks' inputs: they read empty and come back with the port.

## After a crash

Five forced quits on a scratch set:

- With unsaved changes, Live's first window at the next start is 'Live unexpectedly quit while you were working on the Live Set "NAME."
  Would you like to recover your work?' with No and Yes. It waits as long as nobody answers. No set is open and the script does
  not answer until then, so `live-ready` says "could not tell".
- It comes up also when Live is started by opening a set's file, and that file is then not opened.
- **No** gives an empty set, and the script answers 2 s later. Then open the set from its file.
- **Yes** is not dependable. After a track was renamed by script it gave "Untitled" without the change, and once it brought back
  another set, titled like the saved file. Do not save such a set over the real one.
- With nothing changed since the last save there is no question.
- `live-recover` reads the question, and `--no` or `--yes` answers it. The buttons are found by place, No first, in every language.

## The seat plan and several tracks per seat

- The plan lists each seat's channel, sound and fader, and the Mix track. Where it is looked for: [SKILL.md](../SKILL.md).
- **Why several tracks:** one rack does not hold every style. In the example plan each string seat has three tracks on one port and
  channel: "SEAT" with the section rack (style knob "Articulation"), "SEAT quartet" with the quartet's long notes (sul tasto, flautando,
  sul ponticello, tremolo, on the knob "Technique") and "SEAT short" with its short ones. One is unmuted at a time.
- **In the plan** a style table's key that itself holds a table is such a further track, "SEAT KEY". It has "sound", "volume", "knob"
  (Technique when absent), "floor" (the lowest key that sounds; 36 for the quartet racks) and its style positions.
- **The `style` question** takes `"track": {name, sound, port, channel, volume}`, makes the track if it is not there, sets the
  knob and mutes the seat's other tracks, which are those whose names start with "SEAT ".
- `render` plays a note below a track's "floor" on the seat's own sound and names its style in `styles_played_as_normal`.
- **A duplicated track keeps its MIDI input** even while the port does not exist. A new track gets one only while it does; a stand-in
  source of the same name is enough (`HANDS_MIDI_PORT="NAME" chsend 600`, from `apps/logic/tools/chsend.swift`).
- The quartet's long notes take their loudness from the knob "Dynamics", so whoever plays them live must send it.
- Checked by a real-time render, two notes per style on Violins I and basses at keys 31 and 43: every style sounded, and the low
  tremolo stayed on the section rack.

## The mixer in Live's window

The script comes first. The window is a second way to read a level in dB, Live behind, also for tracks scrolled out of view.

- Each track is a Group named after it (`--in "Group:Flute"`). In it: PopUpButtons "Input Type", "Input Channel" and "Output Type";
  RadioGroup "Monitoring" with "In", "Auto" and "Off"; Sliders for the sends, "Track Pan" and "Track Volume", which move by steps;
  CheckBoxes "Track Activator", "Solo/Cue" and "Arm Recording".
- One Button's name is the peak level: "Peak, −∞dB" before any sound, "Peak, -9.07dB" after.
- Clip slots are Groups "in track NAME, scene N".

## The settings window

- `Live > Settings...` opens the Window "Settings". Its pages are in the RadioGroup "Settings Page Chooser", with identifiers such as
  `midiTabButton`, `audioTabButton` and `DisplayLanguageInputTabButton`.
- **Control surface:** `midi.MidiRemoteScriptTable.MidiRemoteScriptRackEntry[0].ScriptNameEnum` is the type of the first one.
- **MIDI ports:** each input port has CheckBoxes "PORT: MIDI Input: Track", "… Sync", "… Remote Control" and "PORT: MPE Mode".
- **Audio:** `#audio.SampleRate` and `#audio.BufferSize`; the three latency lines go by their place. `live-audio --buffer N` refuses a
  size Live does not offer. On a MacBook's speakers at 48 kHz, 512 samples read 12.9 ms and 256 read 7.58 ms.
- **Language:** a change shows a notice (OK) and takes effect after Live is started again.
- `hands close --kind Window --name Settings --project Settings` closes the window.

## Notes with time stamp zero

Core MIDI allows the time stamp 0, meaning "now". Live often drops such notes, so always stamp the real time.

- **How it was measured:** one sender on an armed track, in three modes. Stamp 0 through the packet call and through the event-list
  call gave nothing; `mach_absolute_time()` through either sounded. The control bar's "MIDI Track In Indicator" moved each time.
- **One zero silences the sender.** After a single such note, a source's later, rightly stamped notes stayed unheard for the 60 s watched.
  A new source is heard at once. Stamps 0.05 to 2 s in the past and 0.3 s in the future did no harm.
- **It is not a fixed rule.** Over five more starts of Live most behaved like this, one played every zero-stamped note, and one played
  two before a later one silenced the source. Stamps from 60 s to 19 hours old were played in one run; in another a 19-hour-old one
  acted like a zero.
- **What decides it was not found.** Ruled out: a sender running or not when Live starts, the audio device, the control script, the set.

## How soon a new port is heard

- In five runs a track set to a port by name heard a brand-new source of that name 1.6 to 1.7 s after it appeared. Earlier notes are
  lost with no error. A sender that waited 2 s was heard from its first note.
- A track on "All Ins" hears any source, which suits test senders that come and go.
- **Checking what an app really sends:** `{"ask": "heard"}` lists the last 400 style, knob, sound and mute questions with their times. With a
  real app playing, style questions came only where the style changes, and the knob followed within 0.2 s.

## The set file

An `.als` is XML packed with gzip. `set-info` reads it without Live and changes nothing; `--brief` gives a line per track, and
`--notes` gives the Arrangement's notes in the form `render` takes. For a set of 28 tracks its names and devices matched what the script reported.

| What | Where in the file |
|---|---|
| Tracks, in order | `LiveSet/Tracks` |
| A track's name | `Name/EffectiveName` |
| Its MIDI input | `DeviceChain/MidiInputRouting`: `UpperDisplayString` is the port, `LowerDisplayString` the channel |
| Its devices | `DeviceChain/DeviceChain/Devices`; a rack's name in `UserName`, or the file name in `LastPresetRef` |
| Its fader | `DeviceChain/Mixer/Volume/Manual`, a plain factor: 1.0 is 0 dB, 1.9953 is +6 dB |
| Arrangement clips | `MainSequencer/ClipTimeable/ArrangerAutomation/Events` |
| A clip's loop | `Loop/LoopStart`, `LoopEnd` and `StartRelative` |
| Notes | `Notes/KeyTracks/KeyTrack`, one per pitch, the pitch in `MidiKey` |
| Time signature | one number: 99 × log2(lower figure) + upper figure − 1, so 201 is 4/4 |
| Tempo | the main track's `Mixer/Tempo/Manual`, and its automation envelope |

- **`--notes` unrolls looped clips.** Checked against an export: a clip of 8 beats looping from beat 1 to 3 played what `--notes` gives.
  Knob moves and Session clips are not included.
- **Writing into a file worked on copies.** Live opened them without a question and showed the new track name, fader and clip. The clip was
  one copied out of a saved set; one written from nothing was not tried.
- **For tempo the envelope decides:** the one whose `PointeeId` is the tempo's `AutomationTarget`, with one `FloatEvent`. Changing only
  `Manual` changes what `set-info` reads and nothing in Live.
- **Old notes can hide in a saved set.** Clips left by an earlier render stay silent while the tracks monitor In, but a plain `export`
  includes them. `render --fast` clears the seats first.
