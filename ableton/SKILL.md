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

## On another Mac, another app version or another language

This was made on one Mac. Before the first act anywhere else:

1. Run `./doctor` in the repository root (or `bin/hands doctor`). It only looks. It says whether
   the tool is built, whether Accessibility is allowed, which app versions are here against the
   versions the recipes were proven on, and whether the Mac's language will get in the way.
2. **Dry first.** Most of the work in Live goes through the script inside it, which has no dry
   mode: use `--look` where a command has it (`live-seats --look`) and work in a scratch set. Where
   `bin/hands` is used, run a recipe or command with `--dry` before running it for real: it finds every control and
   does nothing. A control it cannot find is where the app differs here.
3. **The version wall.** A recipe proven on another version of the app refuses to run. That is on
   purpose. To prove it again: run it with `--dry`, repair any find that fails, run it once with `--first-run --record` on a scratch document while watching the app. `--record`
   adds this app version to the recipe's `verified` list after a run that got through; it never
   takes another version out. Note what you saw in `unsettled`. In an installed plugin the record
   goes to your own copy in `~/Library/Application Support/AbleHands/recipes/`, which is then used
   in place of the shipped one and survives updates. `CONTRIBUTING.md` says how to send it back.
4. **Language.** Live has its own language setting (Settings > Display & Input). Everything done
   by the script inside Live works in any language. The two commands that press things on screen,
   `export` (so `render --fast`) and `live-setup`, find their controls by Live's identifiers and
   open their dialogs by the shortcut of the menu row (`key:⇧⌘R`, `key:⌘,`), so they work whatever
   Live shows: proven by a whole fast export with seat files in each of Live's seven languages
   (German 2026-12-22; French, Spanish, Italian, Japanese, Chinese 2026-12-23). What a switch *shows* is
   still a word in Live's language ("Aus" for "Off"); `export` knows the words of all seven
   languages Live 12.4.17 offers, each read from the dialog (French and Spanish show "Off"/"On";
   German Aus/An, Italian No/Sì, Japanese オフ/オン, Chinese 关/开), and stops at a word it does not know. For your own finds:
   `bin/hands see --ids` shows the identifiers, `hands menus` the shortcuts.
5. A `final` recipe (it deletes, sends, or closes without saving) needs `--allow-final`. Never
   add that flag to make an error go away: say what would be lost and ask.

## The seat plan

A seat plan is a JSON file that says which seats there are: name, MIDI channel, sound and fader
each, the MIDI port the notes arrive on, and optionally knobs, playing styles and a reverb bus.
`live-seats`, `live-style` and `render` look for it in this order: the file named on the command
line; the file named by `HANDS_SEATS`; `~/Library/Application Support/AbleHands/seats.json`;
`ableton/seats.json` (not shipped). With none they stop and say so.

Start from `ableton/examples/simple-seats.json`: three seats on Drift, an instrument every edition
of Live 12 has. `ableton/examples/orchestra-seats.json` is a full orchestra and needs Live Suite's
orchestral packs and the Spitfire quartet racks. A sound the plan names that this Live does not
have is reported by name; `ableton/live-sound` finds what is there. Do not pick sounds for the
user unless asked: say what is missing.

## Commands

- `ableton/live-setup PORT NAME:CHANNEL[:INSTRUMENT] ...` does everything: installs the script,
  starts Live, answers the audio notice, switches the script on (first time only), sets the audio
  output to "Use System Device" when none is set, makes the tracks. Measured: Live not running to
  two ready tracks in 9.5 s, with no screen control once the script had been switched on before.
- `ableton/live-ready PORT NAME:CHANNEL ... [--fix]` is the look (and the fix by script only).
  `--state` lists the set. One JSON line; exit 0 ready, 1 not ready, 2 could not tell.
- `ableton/live-seats [FILE] [--look]` makes the open set match the seat plan:
  tracks, port and channels, sounds, faders, knobs, the Mix track.
- `ableton/live-style SEAT [STYLE]` changes how a seat plays while it is played live (tremolo,
  pizzicato, ...), or lists its styles.
- `ableton/render NOTES.json|SONG.mid OUT.wav [--tail S]` plays notes through the seats into an
  audio file, in real time, with no sound in the room and no screen control.
- `ableton/bounce-track TRACK OUT.wav` gives one track of the Arrangement as an audio file, the
  set left as it was. No export dialog, not in real time.
- `ableton/collect` copies the files the set refers to into its project folder (to move or share
  it). Factory pack files stay out. It can take some minutes (seen: 4.5 minutes once, 5 s after).
- `ableton/stems FILE FOLDER [--only vocals,drums,bass,others]` splits a recording into stem files
  with Live's own separation (12.3 Suite or newer): about 18 s for 36 s of audio on an M-series
  MacBook Air. Tried on an orchestral render only, so how clean the stems are is not judged.
- `ableton/read-notes [--out FILE]` gives the notes as they now stand in the Arrangement, per seat,
  in the form `render` takes (to bring edits made in Live back).
- `ableton/sounds-ready [TRACK ...]` waits until the sounds really sound, with the main volume at zero.
- `ableton/live-save-as FOLDER/NAME.als` puts the open set, also a never-saved one, at that path.
- `ableton/live-port PORT [--enable]` reads or turns on the port's "Track" switch in Live's settings.
- Before work that takes several commands, claim the app: `./busy.py take live "what" --minutes 10`,
  and `./busy.py release live` after. The commands that change the set or press things on screen
  claim it themselves and refuse while another program holds it (`logic` likewise).
- `ableton/loop-take FROM TO [--knob Technique=127] [--quantize 0.5] [--play] [--render OUT.wav]` loops what was just
  recorded on track FROM on track TO ("record what I play, loop it, try it on tremolo strings").
- `ableton/audio-to-notes FILE [--tempo BPM] [--kind melody|harmony|drums]` turns a recording into
  notes with Live's own conversion (an estimate: tried on one clean solo flute line, pitches and
  onsets right, long notes split; harmony found only one note per harp chord; drums finds hits,
  as kick, snare and hat). Uses the Accessibility menu, with Live behind other apps.
- `ableton/live-save` saves the set with no screen: it has Live open the set it already has open
  and lets the script answer "Save" (see "Saving with the screen locked").
- `ableton/live-open SET.als [--discard]` opens another set in the running Live;
  `ableton/live-open --new NAME` makes a set of its own for a song (a copy of the open set's file
  beside it) and opens it. Unsaved changes of the set being left are saved (or dropped with
  --discard). About 11 s.
- `ableton/set-info SET.als [--brief|--notes]` reads a set's file without Live: tracks, sounds, inputs,
  faders, clips and automation left in it, locators. Changes nothing.
- `ableton/live-recover [--no|--yes]` says whether Live is asking to recover a set after a crash,
  and answers; until it is answered the script does not answer. `--no`, then open the set again.
- `ableton/live-audio [--output TEXT] [--buffer N]` reads output and input device, sample rate,
  buffer size and latency; sets the output device or the buffer.
- `ableton/export … --type FLAC --rate 44100 --bits 16 --mono --normalize` for other file types.
- `ableton/live-sound --find WORDS...` lists instruments and presets in Live's browser by name;
  `ableton/live-sound SEAT NAME|PATH` loads one on a seat's track (input, channel, fader kept);
  `ableton/live-sound SEAT` says what the seat holds. Never installs or downloads.
- Transport and window by script (`reference/script.md` has the table): `where` (playhead, loop,
  time signature, metronome), `play` from a beat, `marks` (named locators), `solo`, `arm`, `show`
  (select a track, show a view), `launch` (Session clips), `capture`, `undo`, `load`, `sends`, `bypass`, `rename`, `duplicate`, `scenes`, `new`, `notes` and `edit` (read, quantize, transpose a clip), `insert`, `remove` (Live's devices), `route`, `audio` (put a recording in a set), `take` (record what is played), `params` (any control of any device), `automate` (changes over a Session clip), `place` (copy a clip into the Arrangement), `warp` (pin a recording to the grid).
- `ableton/ask '{"ask": ...}'` one question to the script; `ableton/reload` loads the script's
  code again into the running Live.
All work with Live behind other apps; `live-setup` and changing something with `live-audio` bring Live forward for a moment
and then put back the app that was in front. Those that press things in Live's window (`export`, `audio-to-notes`, `live-audio`,
`live-setup`, `collect`, `bounce-track`, `stems`, `live-save-as` on a set never saved) need the screen unlocked. The first three were tried with the window small, minimized, hidden or in
full screen, and work; only a full-screen Live on a desktop that is not showing cannot be reached, and they then stop and say so.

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
- Live gives nearly every control in its window an identifier that does not change with the label
  (`bin/hands --app com.ableton.live see --ids` shows them: `#Transport.TapTempo`,
  `#Transport.AbletonLink`, `#ContentBrowser…`). In finds for Live prefer `"id"` (`--id`) over the name.

## Reference: read the file when the subject comes up

These are in `reference/` beside this file. Each records what was measured or learned the hard way,
including what did not work. Read the one that fits before you try something it covers.

- **`reference/script.md`**: the control script inside Live: what it can and cannot do, its asks, long messages.
  - What a script can and cannot do (read from the documentation, 2026-12-22)
  - The script grew (2026-12-22, night)
  - Transport, locators, views, clips (script version 24, 2026-12-23)
  - Messages longer than about 8000 bytes
  - (older note, kept for the record) Waiting in the script for the next start of Live
  - Measured
- **`reference/sets-and-settings.md`**: sets (making, opening, saving), the seat plan, several tracks per seat, Live's Settings window, the window's track controls.
  - Sets: making, saving, opening (2026-12-22)
  - Saving with the screen locked
  - The seat plan as a file
  - Several tracks for one seat: sections with the quartet for special bowings (2026-12-22)
  - The window's track controls (2026-12-22)
  - Live's Settings window, and why Live ignored test notes (2026-12-22)
- **`reference/rendering.md`**: rendering notes to audio: Live's own export, the real-time way, stopping, what goes silent.
  - Export: Live's own, many times faster than real time (run 2026-12-22)
  - Rendering to a file with no export dialog
  - Stopping a render; what a render leaves (2026-12-22)
  - An armed seat is silent in a render
  - Recording writes automation unless Automation Arm is off
  - An example that uses everything
- **`reference/packs.md`**: packs: downloading, installing, sizes, reaching a pack row.
  - Packs
  - Installing a downloaded pack with the screen locked
  - Packs: what the sizes mean, and the mallets
  - Reaching a pack row (2026-12-22)
- **`reference/orchestra-sounds.md`**: the orchestral sounds measured here: playing styles, loudness, knobs, stage layout (needs Live Suite's orchestral packs and the Spitfire quartet racks).
  - Playing styles on the Spitfire quartet racks (2026-12-22)
  - Loudness on the quartet racks: the Dynamics knob, not velocity
  - Stage layout and hall
  - The racks' Volume knob (for swells)
  - Orchestral Brass (the pack's own racks)
  - Orchestral Strings (the pack's section racks)
  - Other sounds from the packs, for whoever picks sounds
  - Orchestral Woodwinds (2026-12-22)
