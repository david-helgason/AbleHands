# Ableton Live: Sets (making, opening, saving), the seat plan, several tracks per seat, Live's Settings window, the window's track controls

Part of the Ableton Live skill (`../SKILL.md`). Paths are as in that file.

## Sets: making, saving, opening (2026-12-22)

Aim: as little screen pressing as possible. What it takes:

- **A new set needs one Save As, once.** A copy of Live's own empty set
  (`App-Resources/Builtin/Templates/DefaultLiveSet.als`) opens with `open -g file.als`, but Live
  will not save over it: first "The Live Set you are about to save is located outside of a Project
  folder" (cure: put the file in a folder that holds a folder called "Ableton Project Info"; an
  empty one is enough), then "... was created with a version ..." with Cancel / Save As.... The
  save panel then already points at the project folder: set the name field, press Save. All of it
  worked with Live behind.
- **After that, saving is one menu row**, `File > Save Live Set`: no dialog, Live behind, file
  written (checked by its time and size after a tempo change made by the script).
- **Opening** a set while another is open and unchanged: no question, 1 s to the window. With
  unsaved changes Live asks "Save changes to "NAME" before closing?" (Don’t Save / Cancel / Save).
- The script stays alive across set changes and reports the set's name and file path.
- **Settings by identifier.** The pages of Live's Settings are `midiTabButton`, `audioTabButton`,
  `DisplayLanguageInputTabButton` …; the first control surface's type is
  `midi.MidiRemoteScriptTable.MidiRemoteScriptRackEntry[0].ScriptNameEnum`. The audio device
  pop-ups and the language pop-up have none. In a pop-up list the row that is chosen now is named
  with a tick ("✔ AbleHands"). `live-setup` uses all of this. Changing the language shows a
  notice (OK) and takes effect after Live is started again.
- Measured: `open -g` of a saved set with fifteen seats (Drift on each) to "all fifteen ready" by
  the script: 4.4 s. Making the fifteen seats in an empty set by script: 3 s, in two passes (the
  first pass makes the tracks, the second sets the inputs of all but the first: a new track
  offers its input list only on the next look).
- This Mac's set: `~/Music/Ableton/AbleHands/AbleHands orchestra Project/Orchestra seats.als`.

## Saving with the screen locked

`open -g -a "Ableton Live 12 Suite" SET.als` for the set that is already open makes Live ask
'Save changes to "NAME" before closing?' when it has changes (readable with the `dialog` ask).
`Application.press_current_dialog_button(n)`: **0 is Don't Save, 1 is Cancel, 2 is Save** (found
by pressing each and watching the file's time and the set's contents). After Save or Don't Save
Live loads the set again (the script is silent for 2 to 4 s and comes back). With no changes Live
asks nothing and just loads it again. `apps/ableton/commands/live-save` does this: 11 s with changes.
A set saved while its MIDI port was away keeps the seats' inputs (they read empty, and come back
with the port). Live's main volume is saved in the set: a set saved while it stood at silence
opens silent.

A new set without Save As: copy an existing `.als` inside its project folder under a new name
and open the copy (`apps/ableton/commands/live-open --new NAME`). Live takes it as a normal saved set of that
name, samples and sounds resolve as before, and later saves are dialog-free. Checked: copy made
and opened, a fader changed, the first set opened again (the copy was saved on the way out and
the first set came back unchanged).

## The seat plan as a file

The seat plan (see the skill's "The seat plan" for where it is looked for) lists each seat's
channel, sound and fader, and the Mix track;
`apps/ableton/commands/live-seats` makes the open set match it by script alone (`--look` only compares,
`--port NAME` overrides the port). With it the whole set can be rebuilt from an empty one, which
matters because saving still needs the screen: Live has no call for it.

## Several tracks for one seat: sections with the quartet for special bowings (2026-12-22)

The user's pick for the strings: section racks for normal, staccato and pizzicato, the Spitfire
quartet for the bowings only it has. One rack cannot hold both, so each string seat has three
tracks on the same port and channel: "SEAT" (the section rack, style knob Articulation), "SEAT
quartet" (Long All-in-one: sul tasto, flautando, sul ponticello, tremolo on Technique) and "SEAT
short" (Short All-in-one: spiccato). Only one is unmuted at a time.

- In the seat plan a style table's key that holds a table is such a further track, "SEAT KEY":
  its "sound", fader "volume", style knob "knob" (Technique when absent), "floor" (lowest key
  that sounds; the quartet racks are silent below 36) and its style positions.
- The `style` ask takes `"track": {name, sound, port, channel, volume}` for the track to play
  (the older `"short"` still works), makes it when it is not there, sets the knob, and mutes
  every other track of the seat (the tracks whose names start with "SEAT "). All of them keep
  receiving the notes while muted, so nothing has to be re-sent when the style changes.
- `apps/ableton/commands/live-style SEAT STYLE` and `apps/ableton/commands/render` read the same tables; a render keeps a
  note under a track's "floor" on the seat's own sound and names its style in
  `styles_played_as_normal`.
- The quartet tracks were made by duplicating the old quartet seats (a duplicate keeps the MIDI
  input even while the port does not exist) and loading the section sound on the original.
  A track made new gets its input only while the port exists: a stand-in source of the same
  name (`HANDS_MIDI_PORT="NAME" chsend 600`, built from `apps/logic/tools/chsend.swift`) is enough.
- Checked by a real-time render (two notes per style on Violins I, basses at keys 31 and 43
  with tremolo): every style sounded, the low bass tremolo stayed on the section; and by
  `live-style` for tremolo, spiccato, pizzicato, normal with the mutes read back. Not checked: a
  style change in the middle of a held note, by ear.
- The quartet's long notes take their loudness from its Dynamics knob (set to 127 on these
  tracks), not from velocity: whoever plays it live sends Dynamics to "SEAT quartet".

## The window's track controls (2026-12-22)

Each track is a Group named after it in the Session mixer (`--in "Group:Flute"`), readable and
pressable with Live behind and even when the track is scrolled out of view:
PopUpButton "Input Type" / "Input Channel", RadioGroup "Monitoring" with RadioButtons "In", "Auto",
"Off", PopUpButton "Output Type", Sliders for the sends, "Track Pan", "Track Volume" (up/down steps),
CheckBoxes "Track Activator", "Solo/Cue", "Arm Recording", and a Button whose name is the peak
level: "Peak, −∞dB" before any sound, "Peak, -9.07dB" after. Clip slots are Groups
"in track NAME, scene N". The script is the first choice for all of this; the window is the second
way to read a level in dB.

Checked: Flute set to Auto by its RadioButton, a clip of three notes written and started by the
script: meter 0.72, peak button -9.07dB, song playing. Set back to In afterwards.

Heard by the user (2026-12-22): notes from the sending app's own port "Musicologist orchestra"
sound on the tracks.

## Live's Settings window, and why Live ignored test notes (2026-12-22)

- `Live > Settings...` (three dots, not "…") opens a window "Settings": RadioGroup "Settings Page
  Chooser" (Audio, Link, Tempo & MIDI, ...). On "Tempo & MIDI": PopUpButtons "Remote Script N
  Type / Input Device / Output Device" (ours is Remote Script 1, Input None), and per input port
  CheckBoxes "PORT: MIDI Input: Track / Sync / Remote Control" and "PORT: MPE Mode". `hands close
  --kind Window --name Settings --project Settings` closes it. All with Live behind.
- Button "MIDI Track In Indicator, N seconds since last message" in the main window's control
  bar tells whether track MIDI has arrived.
- Never make a stand-in source named like the app's port while the app runs: check the track's
  offered inputs first. To send test notes then, use a port of another name and put the tracks'
  input back afterwards (the port must exist at that moment).
- **Solved: Live drops live notes stamped with time zero.** A sender that hands Core MIDI a
  packet with time stamp 0 (allowed, it means "now") moves Live's "MIDI Track In Indicator" but no
  track hears or records the note. Measured with one sender in three modes on an armed track:
  stamp 0 through the packet call: meter 0; stamp 0 through the event-list call: meter 0; stamp
  `mach_absolute_time()` through either call: the track sounds. It held after restarting Live, in a
  new empty set, with the control script off and with another audio device. Why stamp 0 worked the
  night before is not known. `chsend`, `playnotes`, `mcu` and `mmc` now stamp the real time. Any
  app that sends to Live must do the same.
- **One zero stamp silences the sender for good (2026-12-22).** Measured with one long-lived
  source sending a note every 1.5 s: after a single note stamped 0, Live played none of that
  source's later notes although they carried the real time, for the 60 s watched. A new source
  (the sender started again) is heard at once. Only 0 does this: notes stamped 0.05 s, 0.5 s and
  2 s in the past and 0.3 s in the future were all played, and so were the notes after them. So
  a sender must never let a single 0 through, and after one, the port has to be made anew.
- **It is not a fixed rule (later the same day).** Across five more starts of Live the same
  sender gave different results: mostly as above, but in one run every zero-stamped note was
  played and silenced nothing, and in another the first two were played and a later one silenced
  the source. Notes stamped 60 s to 19 hours in the past were played in one run; in a later one a
  19-hour-old stamp was not, and silenced the source like a zero. What decides it was not found:
  not whether a sender was running when Live started (tried with none, with a zero-stamping one,
  with a correctly stamping one), and not the audio device. This is the likely reason zero stamps
  "worked the night before". The rule for senders stands: stamp the real time, always.
- A track whose input is a named port did not hear a new source of that name made a few seconds
  earlier (four notes over 6 s, all missed); on "All Ins" the same notes were played. Test senders
  that come and go should be listened to on "All Ins".
- **How soon a named port is heard (measured 2026-12-23, five runs).** A seat whose input is a
  port by name hears a brand-new source of that name 1.6 to 1.7 s after the source appears; notes
  sent before that are lost, with no error. A sender that waited 2 s before its first note was
  heard from that first note. So a sender that makes its own port waits 2 s before it plays.
  (The four notes missed over 6 s above were probably the zero-stamp trouble, not this.)
- **The app's asks while it plays (2026-12-22, real Musicologist app into "Orchestra seats").**
  Style asks arrive only where the song changes style and the knob follows within 0.2 s; knobs
  asks arrive about every 0.3 s while a line with a swell plays (Volume on the long tracks,
  Dynamics and Volume on the quartet tracks), every one answered true, and the knobs in Live move
  in the steps asked. `{"ask": "heard"}` lists the last 400 asks with their times; reading knobs
  with the macro ask fills the same list.

## After a crash: Live's recovery question (2026-12-23, five forced quits on a scratch set)

- When Live starts after it was killed or crashed with unsaved changes, it shows one question
  before anything else: 'Live unexpectedly quit while you were working on the Live Set "NAME."
  Would you like to recover your work?', buttons No and Yes. It waits there for as long as nobody
  answers (watched for 20 s). Until then no set is open and the script inside Live does not
  answer, so `live-ready` says "could not tell".
- The question comes even when Live is started by opening a set's file; that file is not opened.
- **No** gives an empty set "Untitled" and the script answers 2 s later. Open your set from its
  file afterwards (`apps/ableton/commands/live-open`).
- **Yes** was not dependable: after a change made through the script (a track renamed) it gave
  "Untitled" without the change, and once it brought back the orchestra set that had been open
  before the scratch set, titled like the saved file. A set that came back this way should not be
  saved over the real one.
- `apps/ableton/commands/live-recover` says whether the question is up and what it asks; `--no` or `--yes`
  answers it. The buttons are found by their place (first No, second Yes), the same in every
  language (the quit question's first button was "Don't Save" in all seven).
- A crash with nothing changed since the last save asks nothing.

## Audio settings: buffer size and latency (2026-12-23)

`apps/ableton/commands/live-audio` reads Live's sample rate, buffer size and latency from Settings > Audio
(`#audio.SampleRate`, `#audio.BufferSize`; the three latency lines by their place) and
`--buffer N` picks another buffer size. On this Mac's own speakers at 48 kHz: 512 samples read
12.9 ms, 256 samples 7.58 ms. A size Live does not offer is refused and nothing changes. The
audio device pop-ups have no identifier (see above).

## Reading a set file without Live (2026-12-23)

A `.als` file is XML packed with gzip; `apps/ableton/commands/set-info SET.als` reads it (`--brief` for one line
per track) and changes nothing. It gives which Live wrote the file, tempo, time signature, each
track's kind, name, devices, MIDI input and channel, monitoring, fader, mute, its Session and
Arrangement clips and automated knobs, the return tracks and the locators. Where things are in the
file (Live 12.4.17): tracks under `LiveSet/Tracks` in order; a track's name in
`Name/EffectiveName`; input in `DeviceChain/MidiInputRouting` (`UpperDisplayString` is the port,
`LowerDisplayString` the channel); devices under `DeviceChain/DeviceChain/Devices`, a rack's name
in `UserName` or else in the file name of `LastPresetRef`; fader in
`DeviceChain/Mixer/Volume/Manual` (1.0 is 0 dB, 1.9953 is +6 dB: a plain factor, not the 0-to-1
figure the script reports); tempo in the main track's mixer; the time signature as one number
(99 x log2 of the lower figure + upper figure - 1; 201 is 4/4).

What it showed at once: the saved orchestra set still carried Arrangement clips on nine tracks
from an earlier render that was saved with the set. They stay silent while the seats are on
monitoring In, and `render --fast` clears the seats' Arrangement before it exports; a bare
`apps/ableton/commands/export` of such a set would include them.

`--notes` gives the Arrangement's notes as the NOTES.json that `apps/ableton/commands/render` takes, so what a
set holds can be rendered again. A looped clip is unrolled from `Loop/LoopStart`, `LoopEnd` and
`StartRelative`; notes are under `Notes/KeyTracks/KeyTrack` (one per pitch, the pitch in
`MidiKey`). Track names and devices read from the orchestra set's file matched what the script reported for
all 28 tracks. The unrolling of a looped clip was compared with Live (below). Knob moves and Session clips are not included.

## Writing into a set file (tried once, 2026-12-23)

A copy of a scratch set was unpacked, edited as text and packed again. Live opened it without a
question, and the script then reported the new track name, the new fader value (0.5012 in the file
is -6.0 dB) and, on a second try, the new tempo. **Tempo has two places**: the main track's
`Mixer/Tempo/Manual` and the tempo's automation envelope on the main track (the envelope whose
`PointeeId` is the tempo's `AutomationTarget`, with one `FloatEvent`). Editing only the first
changes what `set-info` reads and nothing in Live; the envelope decides. So do not trust an edit
until Live has reported it, and write only into copies. Adding tracks, clips or devices by file is
not tried.

**A looped clip, checked against Live (2026-12-23).** A clip was written into a copy of a set (the
Harp track, 8 beats long, loop from beat 1 to 3, started at its beat 2, one note on each of beats
0 to 3) and the track exported. Live played E, D, E, D … on the eight beats and neither of the two
notes outside the loop, which is what `--notes` gives for that file. So the unrolling holds, and
Live plays clips that were written into the file from outside. Such a clip was made from one copied
out of a saved set (its other fields left as they were), put inside
`MainSequencer/ClipTimeable/ArrangerAutomation/Events`; a clip written from nothing is not tried.
