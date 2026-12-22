---
name: ableton
description: Control Ableton Live with AbleHands - a control script inside Live plus bin/hands for the screen. Set Live up, make a set match a seat plan (tracks, sounds, MIDI port and channel), render notes to audio, change sounds and playing styles while playing, open and save sets. Use when asked to make Ableton Live do something.
---

# Ableton Live (12.4.17, Suite) — what AbleHands knows

**Where things are.** The repository root is `${CLAUDE_SKILL_DIR}/..` (also when this is installed as a
Claude Code plugin), and paths in this file that start with a script name (`ask`, `render`, `live-seats`, …) are in `ableton/`. The tool is
`bin/hands`; if it is not there yet, build it once with `./build` in the root (needs the Swift
compiler). The program that runs it needs the Accessibility permission (System Settings > Privacy
& Security); never grant it yourself.

Two ways in, used together:

1. **A script of our own inside Live** (`remote-script/AbleHands/`, a control surface script in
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
- `ableton/live-seats [FILE] [--look]` makes the open set match the seat plan `ableton/seats.json`:
  tracks, port and channels, sounds, faders, knobs, the Mix track.
- `ableton/live-style SEAT [STYLE]` changes how a seat plays while it is played live (tremolo,
  pizzicato, ...), or lists its styles.
- `ableton/render NOTES.json|SONG.mid OUT.wav [--tail S]` plays notes through the seats into an
  audio file, in real time, with no sound in the room and no screen control.
- `ableton/live-save` saves the set with no screen: it has Live open the set it already has open
  and lets the script answer "Save" (see "Saving with the screen locked").
- `ableton/live-open SET.als [--discard]` opens another set in the running Live;
  `ableton/live-open --new NAME` makes a set of its own for a song (a copy of the open set's file
  beside it) and opens it. Unsaved changes of the set being left are saved (or dropped with
  --discard). About 11 s.
- `ableton/live-sound --find WORDS...` lists instruments and presets in Live's browser by name;
  `ableton/live-sound SEAT NAME|PATH` loads one on a seat's track (input, channel, fader kept);
  `ableton/live-sound SEAT` says what the seat holds. Never installs or downloads.
- `ableton/ask '{"ask": ...}'` one question to the script; `ableton/reload` loads the script's
  code again into the running Live.
All but `live-setup` work with Live behind other apps and with the screen locked.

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
- Measured: `open -g` of a saved set with fifteen seats (Drift on each) to "all fifteen ready" by
  the script: 4.4 s. Making the fifteen seats in an empty set by script: 3 s, in two passes (the
  first pass makes the tracks, the second sets the inputs of all but the first: a new track
  offers its input list only on the next look).
- This Mac's set: `~/Music/Ableton/AbleHands/AbleHands orchestra Project/Orchestra seats.als`.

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
seat that `seats.json` gives that channel (channels with no seat are named in the answer as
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

## (older note, kept for the record) Waiting in the script for the next start of Live

`dialog` (read what Live asks and press its button from inside: `Application.current_dialog_message`,
`press_current_dialog_button`, both in the official reference), `monitor`, `arrange` (notes into
the Arrangement, needed for export), `sound` and `browse` (pack sounds through the browser),
`delete`. Written, not yet run: Live reads a script only when it starts, and it is busy downloading.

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

## Playing styles on the Spitfire quartet racks (2026-12-22)

"Long All-in-one - String Quartet" and "... Brass Quartet" are racks with knobs "Dynamics",
"Technique", "Reverb Level", "Reverb Time", "Attack", "Release Level", "Tone", "Volume" (each 0 to
127). The script turns them: `{"ask": "macro", "track": "Violins I", "name": "Technique", "value": 64}`
(without name: lists the knobs). The same four notes rendered at five Technique positions, as the
listening tool described them (loose descriptions, not measurements, nobody has listened):
0 soft airy tremolo, perhaps sul ponticello; 32 flautando or sul tasto, breathy; 64 normal bowing
with vibrato; 96 normal bowing, short notes crisper; 127 bowed tremolo. So the knob runs through
the pack's long styles (its single presets are Flautando, Normale, Sul Pont, Super Sul Tasto,
Tremolo); which exact position is which is not settled. Loudness changes with it (0 is about 20 dB
quieter than 64). Dynamics 20 / 70 / 127 gave about −42 / −38 / −33 dB on the same note.
Short styles are their own rack, "Short All-in-one - ..." (Pizzicato, Spiccato, Staccato, Sul
Tasto for strings; Soft, Staccatissimo, Staccato for brass): not on a seat yet.
Not built yet: switching from the sending app while it plays. Two ways are open: the app asks the
script (about a tenth of a second late at worst, since Live calls the script ten times a second),
or the script listens to the app's MIDI port and turns controller moves into knob turns.

What the Technique knob really does (read from the racks themselves, 2026-12-22: inside each
all-in-one rack sits a second rack with one chain per style, and the knob crossfades the chains'
volumes, so positions between two styles play both at once). Purest positions:

| rack | positions |
|---|---|
| Long All-in-one - String Quartet | 2 super sul tasto, 32 flautando, 64 normal, 96 sul ponticello (tremolo already mixed in), 127 tremolo (some sul ponticello left) |
| Long All-in-one - Brass Quartet | 2 air, 32 hollow, 64 normal, 96 vibrato, 127 pitch bend and flutter-tongue together |
| Short All-in-one - String Quartet | 0 short sul tasto, 51 staccato, 77 spiccato, 119 to 127 pizzicato |
| Short All-in-one - Brass Quartet | 6 soft, 64 staccato, 127 staccatissimo |

The packs also hold one rack per style ("Long Tremolo - String Quartet", "Short Pizzicato - ...")
and MPE racks. How it was read: an `explore` ask listing `device.chains[0].devices` (the inner
rack) and each inner chain's `mixer_device.volume` while the knob was stepped from 0 to 127.

Short notes: a seat holds one rack, so a render puts notes with a short style on a second track
named after the seat with " short" added ("Violins I short"), made when first needed by the
`companion` ask: no MIDI input (it never doubles what is played live), the seat's fader, the
Short rack. Checked: violin groups Pizzicato, Spiccato, Staccato were told apart by the listening
tool; a passage mixing Sustain, Tremolo and short styles on violin, horn and cello rendered in order.

Styles while playing live: `ableton/live-style SEAT STYLE` (without STYLE: lists them). A long
style turns the seat's knob; a short one makes sure the second track listens on the seat's port
and channel, sets its knob, unmutes it and mutes the seat; "normal" goes back. One `style` ask,
about a tenth of a second. A second track is muted when made, so it never doubles its seat; a
render unmutes the tracks it has notes for and mutes the second tracks again afterwards. `state`
reports `mute`. Checked with notes arriving over a stand-in MIDI port and recorded silently
(the `record` ask): violin normal, then pizzicato, then tremolo, horn long then staccato, each
heard from the moment of its switch, no doubling. The switch lands between notes only if it is
sent between notes: a note that sounds while its track is muted is cut.

The Brass Quartet rack's Technique, same test on one held note (listening tool, loose): 0 soft and
hollow (the quietest), 32 warm, 64 bright and plain, 96 bold with some vibrato, 127 flutter-tongue
with a swell. A brass seat left at 0 is easily lost in a full texture: `seats.json` sets Technique
64 and Dynamics 127 on every quartet seat (`"knobs"`), and lists these positions under `"styles"`.
A trumpet seat at B flat 4 was heard as a horn: the rack chooses the instrument by pitch, not by seat.

## The seat plan as a file

`ableton/seats.json` lists each seat's channel, sound and fader, and the Mix track;
`ableton/live-seats` makes the open set match it by script alone (`--look` only compares,
`--port NAME` overrides the port). With it the whole set can be rebuilt from an empty one, which
matters because saving still needs the screen: Live has no call for it.

## Messages longer than about 8000 bytes

One UDP message on this Mac carries at most 9216 bytes: a long answer made Live log "could not
answer: OSError(40, 'Message too long')" and the asker saw silence; a long question (the notes of
a whole piece for one seat) would not have left at all. Since script version 9, `ableton/ask`
and the script pass anything over 8000 bytes through a file under
`~/Library/Application Support/AbleHands/long` (`question_in_file` / `answer_in_file`), removed
after reading. Checked with a 900-note `arrange` question.

## Installing a downloaded pack with the screen locked

A pack file that has finished downloading (`~/Library/Caches/Ableton/PackDownloads/NAME.alp`, no
longer growing) installs without any press: `open -g -a "Ableton Live 12 Suite" FILE.alp`. Live
stays behind, shows "Installing NAME:" (readable with the `dialog` ask) for a few seconds, and the
pack is in `~/Music/Ableton/Factory Packs`. Checked with Grand Piano, screen locked. Starting or
resuming a download still needs `hands download-pack` and the screen.

## Loudness on the quartet racks: the Dynamics knob, not velocity

Measured 2026-12-22 on one held note, Long All-in-one racks: velocity 20 to 127 changes nothing
(violin and horn the same level throughout), and neither does the mod wheel (controller 1) nor
controller 11 sent over MIDI. Only the knob "Dynamics" does: 0 / 32 / 64 / 96 / 127 gave peaks of
about −28 / −26 / −23 / −19 / −16 dBFS on the horn and −35 / −32 / −28 / −27 / −24 on the violin
(about 12 dB, with the tone changing too). The Short racks do follow velocity (knob "Velocity
Sens.").

The other seats' sounds, peak dBFS of one note at velocity 20 / 50 / 80 / 110 / 127, fader at
0 dB: Flute Mellow −22 −19 −16 −13 −12; Harp Concert −33 −28 −24 −21 −18; Drift (timpani
stand-in) −19 to −15; Flute Hard, Flute Basic, Flute Double and Warm Analog Pad within 4 dB
whatever the velocity. They are 8 to 12 dB louder than a quartet seat at full Dynamics (−24), so
the seat plan sets their faders to 0.7 (−6 dB). Live's load with 18 tracks: 5 % average.

So `ableton/render` turns each long note's velocity into the seat's Dynamics knob a little
before the note (the loudest note of a chord counts; `--plain-velocity` turns this off).
Knob moves that fall together travel in one `knobs` ask.

For live playing the script holds a controller map (`build_midi_map`, `Live.MidiMap.map_midi_cc`):
on each seat's own MIDI channel, controller 1 turns the seat's "Dynamics" and controller 16 its
"Technique". Live accepted the map for all nine quartet seats (`remap` ask lists it); the script
remembers each seat's channel while its port is away and builds the map again by itself when
seats or sounds change. **Not yet tried with real controllers:** Live sends controllers to a
script only from the port chosen as that control surface's Input (Settings > Link, Tempo & MIDI,
the "Input" pop-up in the AbleHands row), and choosing it needs the screen. Until then whoever
plays sends `{"ask": "knobs", "set": [["Violins I", "Dynamics", 90]]}`.

## Recording writes automation unless Automation Arm is off

With Live's Automation Arm on (`Song.session_automation_record`, on by default), every knob or
mute changed while the Arrangement records is written into the set as automation and replayed by
every later playback: renders after a "moves" test had whole notes missing, and a seat muted
itself at the same bar each time. The script has no call that deletes Arrangement automation.
Now: the `record` ask switches Automation Arm off first; `{"ask": "automated"}` lists knobs that
carry automation. The only cure found for a track that has it: delete the track and let
`ableton/live-seats` make it again (the MIDI port must exist at that moment, or the new track's
input cannot be chosen; a stand-in source of the same name does).

## An armed seat is silent in a render

Live arms the track that was selected last (loading a sound selects its track). While the
Arrangement records, an armed MIDI track records a new, empty clip over its own notes and plays
nothing: a freshly made seat gave pure silence in render after render, with no error, until
another track happened to be selected. First taken for slow sample loading; it was not (a test
track stayed silent for five minutes and sounded at once when disarmed). Now the `record` ask
disarms every other track first, and `ableton/render` names every seat that had notes and never
sounded under `silent_seats` (it watches the meters with the `meters` ask).

## An example that uses everything

`ableton/examples/showpiece.json` (Logic notes format, 296 notes, 38 s): pizzicato strings with
harp and flute, a violin tune over tremolo with horn, staccato brass over spiccato strings, and a
held chord faded out by controller 11 (which the render turns into Dynamics moves).
`ableton/render ableton/examples/showpiece.json OUT.wav --tail 3` makes the second tracks it
needs and takes about 45 s. What balancing it taught: short notes follow velocity and are far
louder than long ones at the same velocity (pizzicato at velocity 100 peaked 15 dB over a full
tremolo section; about 60 to 75 sits right), harp about 40, a flute tune about 45, brass
staccato about 60 to 75, and a horn line needs to lie above the string pad to be heard.

## Saving with the screen locked

`open -g -a "Ableton Live 12 Suite" SET.als` for the set that is already open makes Live ask
'Save changes to "NAME" before closing?' when it has changes (readable with the `dialog` ask).
`Application.press_current_dialog_button(n)`: **0 is Don't Save, 1 is Cancel, 2 is Save** (found
by pressing each and watching the file's time and the set's contents). After Save or Don't Save
Live loads the set again (the script is silent for 2 to 4 s and comes back). With no changes Live
asks nothing and just loads it again. `ableton/live-save` does this: 11 s with changes.
A set saved while its MIDI port was away keeps the seats' inputs (they read empty, and come back
with the port). Live's main volume is saved in the set: a set saved while it stood at silence
opens silent.

A new set without Save As: copy an existing `.als` inside its project folder under a new name
and open the copy (`ableton/live-open --new NAME`). Live takes it as a normal saved set of that
name, samples and sounds resolve as before, and later saves are dialog-free. Checked: copy made
and opened, a fader changed, the first set opened again (the copy was saved on the way out and
the first set came back unchanged).

## Stage layout and hall

`seats.json` gives each seat a place (`"pan"`, −1 left to 1 right: violins I −0.5, violins II
−0.25, violas 0.2, cellos 0.4, basses 0.55, harp −0.45, horn −0.3, other brass right of centre,
woodwinds near the centre) and the Mix track's Reverb its knobs. Asks: `pan`, and `device`
(`{"ask": "device", "track": "Mix", "device": "Reverb", "set": {"Dry/Wet": 0.4}}` sets and lists
any device's knobs; values are Live's own numbers between each knob's min and max, and the answer
gives what Live displays, so a wanted "3.00 s" is found by trying: Decay Time 0.44 → 2.46 s,
0.475 → 3.00 s; Predelay 0.6 → 20.8 ms; Density 3 → High).
Live's Reverb as it comes: 1.2 s decay, 55 % wet, and an input filter around 830 Hz that keeps
most of the orchestra out of it. The listening tool called that "bone-dry", and still "too
little" at 3 s and 45 % wet with the filter off; the plan stands at 3 s, 40 %, filter off, until
a person has listened. A second track for short notes takes its seat's place.

## Packs: what the sizes mean, and the mallets

The size Live's browser shows for a pack is its size unpacked; the downloaded `.alp` is about
half (Orchestral Mallets: shown 2.9 GB, file 1285 MB, 2.8 GB installed). "No longer growing" at
half the shown size is therefore finished, not stalled. Orchestral Mallets holds Timpani,
Glockenspiel, Marimba, Xylophone, Vibraphone, Tubular Bells, Crotales, Suspended Cymbal (hits and
rolls); the Timpani seat now uses "Timpani". A pack installed while a render was recording did
the render no harm (levels unbroken).

The script remembers the last 400 `style`, `knobs`, `macro`, `sound` and `mute` asks with their
arrival time (`heard` ask; `clear` empties it): for checking what another program really sent.

## The racks' Volume knob (for swells)

"Volume" on the quartet racks is a plain gain: 108 is 0.0 dB (where it stands), 127 is +6 dB,
96 about −4, 64 about −14, 32 about −28, 0 silence (violin and horn alike, one held note).
The seat plan balances with the track faders, so this knob is free for swells inside a note.
Stepped 8 times a second: about 1.5 dB a step was heard as stair-steps with faint clicks on the
horn (smooth on the violin, whose vibrato hides it); keep a step at 2 knob units (0.6 dB) or
less. A render puts every knob it moved back where it stood.

## Orchestral Brass (the pack's own racks)

The brass seats play "French Horn Section", "Trumpet Section", "Trombone Section" and "C Tuba Solo"
(Live 12.4.17, measured 2026-12-22). They differ from the Spitfire quartet racks:

- One knob, "Articulation", picks the style by switching (no crossfade, so no second track): on the
  sections 0-31 legato, 32-63 muted legato, 64-95 sforzando, 96-127 staccato; on the tuba 0-41 legato,
  42-84 sforzando (a short falling note), 85-127 staccato. The seat plan's style table carries
  `"knob": "Articulation"`; the `style` ask takes `knob` (default "Technique").
- Loudness follows note velocity (horn legato: velocity 20/50/80/110/127 gives about -31/-27/-20/-13/-3
  dBFS at fader +6 dB), so the seat plan lists the sound under `"velocity_sounds"`, the seat's `"knobs"` name no Dynamics, and render leaves velocity alone.
  There is no "Dynamics" knob: moves to it are left out and named under "knobs_not_there". "Volume"
  is a plain gain like the quartets' (measured on the horn: 108 = 0 dB, 127 = +5, 96 = -5, 64 = -15,
  32 = -29 dB), good for swells within a held note.
- They are loud: at velocity 127 a trumpet section reached 0 dBFS with the fader at +6 dB. The plan's
  faders are 1.0 (horn, +6 dB, the fader's top), 0.65 (trumpet), 0.72 (trombone), 0.85 (tuba): with them a key at
  velocity 50 gives about -25 to -30 dBFS on each, near the quartet brass at Dynamics 50; loud keys
  (velocity 110 and up) come out 6 to 12 dB hotter than the quartet did.
- Other knobs: Color (a filter, 127 = open), Motion and Motion Speed, Legato Attack and Release, Width.
- The pack has solo versions too (French Horn Solo, Trumpet Solo, Bass Trombone Solo: legato and
  staccato only).
- render looks for silent seats also while knob moves come close together (before 2026-12-22 it only
  looked in pauses of 1.5 s and could name a sounding seat as silent).

## Orchestral Strings (the pack's section racks)

"Violin Section", "Viola Section", "Cello Section", "Double Bass Section" (and Solo versions, and
"Strings Ensemble", the only one with Tremolo) are built like the brass racks: knob "Articulation"
0-41 legato, 42-84 staccato, 85-127 pizzicato; loudness by velocity (violins: velocity
20/50/80/110/127 gives about -28/-21/-16/-10/-7 dBFS); no Dynamics knob; the same other knobs.
They sound like sections where the Spitfire quartet racks sound like four players, but have no
tremolo, sul tasto, flautando, sul ponticello or spiccato. The seat plan still uses the quartets
for strings (2026-12-22): which is wanted is the user's choice.

The real "Timpani" follows velocity steeply: velocity 20/50/80/110/127 gave about -46/-41/-27/-20/-17
dBFS (half-second peaks, fader 0.7); the plan's fader is 0.85 since.

## Reaching a pack row (2026-12-22)

`hands download-pack` finds the row only when the browser's packs list shows it: put the pack's
name in Search (`hands set --kind TextField --name Search --to Woodwinds --confirm`). If the list
then reads "Searching and filtering Packs List, 0 Items", a filter is on: press the button
"Clear Filters" (it also empties Search, so set Search again). A paused pack's row reads "press
Enter to continue downloading".

## Other sounds from the packs, for whoever picks sounds

Not used by the seat plan; found while looking. Orchestral Mallets: Glockenspiel (Plastic Hits,
Brass Hits, Brass Rolls), Xylophone (Hits, Rolls), Marimba (Cloth Hits, Rubber Hits, Rubber Rolls),
Vibraphone, Tubular Bells, Crotales, Timpani (one style): the ones with several styles have the
"Articulation" knob. Orchestral Strings: "Strings Ensemble" has Legato, Tremolo, Staccato,
Pizzicato. `ableton/seats-sections.json` is the seat plan with the five string seats on the
section racks, for `ableton/live-seats FILE` or `ableton/render --seats FILE`.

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

## Orchestral Woodwinds (2026-12-22)

The pack installed itself after `hands download-pack` resumed it (4.7 GB file). The woodwind seats
play "Concert Flute Solo", "Oboe Solo", "Bb Clarinet Solo", "Bassoon Solo" (Musicologist's choice).
The Solo racks have four chains on the knob "Articulation": 0-31 Legato Vibrato, 32-63 Legato,
64-95 Trills (half step), 96-127 Staccato (checked on the flute by a render: positions 16, 31
vibrato; 32, 48, 63 none; 64, 80, 95 trill; 96, 112 short). They have the same other knobs as the
brass racks, "Volume" included (108 = 0 dB). The Section racks hold Legato and Legato Vibrato only.
Also in the pack: Alto Flute, Piccolo, English Horn, Eb Clarinet, Bass Clarinet, Contra Bassoon.
Each such seat's "knobs" also name "Articulation" at its "normal" position, so live-seats puts
the rack at rest there (a freshly loaded rack stands at 0, which on the clarinet is vibrato).

Live does not save while recording ("Saving is not possible while recording.", one button; the
`dialog` ask with press 0 closes it and the recording goes on). `ableton/live-save` therefore
refuses while Live plays. Do not run live-seats or live-save while someone's render runs: check
`pgrep -f ableton/render` first.

Woodwind faders (Musicologist's levels, 2026-12-22): Flute -5.5 dB, Oboe -1.5, Clarinet -13,
Bassoon -5.5. Ranges it found on the solo racks: Flute up to key 100 (103 silent), Oboe up to 91
(93 silent), Clarinet 48 to 91 (47 and 92 silent), Bassoon up to 76 (77 silent).

## Several tracks for one seat: sections with the quartet for special bowings (2026-12-22)

The user's pick for the strings: section racks for normal, staccato and pizzicato, the Spitfire
quartet for the bowings only it has. One rack cannot hold both, so each string seat has three
tracks on the same port and channel: "SEAT" (the section rack, style knob Articulation), "SEAT
quartet" (Long All-in-one: sul tasto, flautando, sul ponticello, tremolo on Technique) and "SEAT
short" (Short All-in-one: spiccato). Only one is unmuted at a time.

- In `seats.json` a style table's key that holds a table is such a further track, "SEAT KEY":
  its "sound", fader "volume", style knob "knob" (Technique when absent), "floor" (lowest key
  that sounds; the quartet racks are silent below 36) and its style positions.
- The `style` ask takes `"track": {name, sound, port, channel, volume}` for the track to play
  (the older `"short"` still works), makes it when it is not there, sets the knob, and mutes
  every other track of the seat (the tracks whose names start with "SEAT "). All of them keep
  receiving the notes while muted, so nothing has to be re-sent when the style changes.
- `ableton/live-style SEAT STYLE` and `ableton/render` read the same tables; a render keeps a
  note under a track's "floor" on the seat's own sound and names its style in
  `styles_played_as_normal`.
- The quartet tracks were made by duplicating the old quartet seats (a duplicate keeps the MIDI
  input even while the port does not exist) and loading the section sound on the original.
  A track made new gets its input only while the port exists: a stand-in source of the same
  name (`HANDS_MIDI_PORT="NAME" chsend 600`, built from `logic/tools/chsend.swift`) is enough.
- Checked by a real-time render (two notes per style on Violins I, basses at keys 31 and 43
  with tremolo): every style sounded, the low bass tremolo stayed on the section; and by
  `live-style` for tremolo, spiccato, pizzicato, normal with the mutes read back. Not checked: a
  style change in the middle of a held note, by ear.
- The quartet's long notes take their loudness from its Dynamics knob (set to 127 on these
  tracks), not from velocity: whoever plays it live sends Dynamics to "SEAT quartet".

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
