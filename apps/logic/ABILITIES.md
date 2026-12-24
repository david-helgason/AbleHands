<!-- Written by checks/abilities.py. Do not edit: change abilities.json, or the recipe, command or question itself. -->
# Logic Pro: what AbleHands can do

Logic has no script to talk to, so everything here presses Logic's own controls and checks the result. Each step finds exactly one control or stops.

Seen on Logic Pro 13.0.1, on one Mac. All 96 recipes were run and checked. What was learned about the app, and where it stops, is in [LEARNINGS.md](LEARNINGS.md).

⚠️ deletes, sends, or closes without saving. It runs only with `--allow-final`, on the owner's word.

## What you can ask for

### Projects

- **Make a new project with software instrument tracks**<br>[`new-project`](recipes/new-project.json)
- **Open a recent project, save it, close it**<br>[`open-recent`](recipes/open-recent.json) · [`save-project`](recipes/save-project.json) · [`live-save`](commands/live-save) · [`close-project`](recipes/close-project.json)&nbsp;⚠️
- **Keep a version of the project before changing it**<br>[`new-alternative`](recipes/new-alternative.json)
- **Say whether Logic is ready to play live notes, and put it right**<br>[`live-ready`](commands/live-ready)
- **Read the output device, buffer size and latency**<br>[`read-audio-settings`](recipes/read-audio-settings.json)

### Tracks and sounds

- **Add, rename and delete tracks**<br>[`new-track`](recipes/new-track.json) · [`rename-track`](recipes/rename-track.json) · [`delete-track`](recipes/delete-track.json)&nbsp;⚠️ · [`delete-tracks`](recipes/delete-tracks.json)&nbsp;⚠️
- **Make a second track with the same sound and mixer settings**<br>[`duplicate-track`](recipes/duplicate-track.json)
- **Load a sound by name, from the Library or the strip's own menu**<br>[`load-patch`](recipes/load-patch.json) · [`load-setting`](recipes/load-setting.json) · [`close-library`](recipes/close-library.json)
- **Add a seat to the orchestra: track, sound, channel and port**<br>[`seat-add`](commands/seat-add)
- **Read and set a track's MIDI port and channel, or every seat's at once**<br>[`midi-input`](recipes/midi-input.json) · [`read-midi-input`](recipes/read-midi-input.json) · [`seat-ports`](commands/seat-ports) · [`walk-inputs`](commands/walk-inputs)
- **Give a track an articulation set, and let live notes switch it**<br>[`articulation-set`](recipes/articulation-set.json) · [`articulation-remote`](recipes/articulation-remote.json)

### Mixer

- **Set a track's volume, in decibels or as a fader value**<br>[`strip-volume-db`](recipes/strip-volume-db.json) · [`strip-volume`](recipes/strip-volume.json)
- **Make a set fader, pan or send hold on a track that has automation**<br>[`strip-automation`](recipes/strip-automation.json)
- **Set pan and the amount sent to a reverb**<br>[`strip-pan`](recipes/strip-pan.json) · [`strip-send`](recipes/strip-send.json)
- **Give a track a send to a bus, or take it off**<br>[`add-send`](recipes/add-send.json) · [`remove-send`](recipes/remove-send.json)
- **Switch a send off and on, point it at another bus, or take it before the fader**<br>[`send-bypass`](recipes/send-bypass.json) · [`send-to-other-bus`](recipes/send-to-other-bus.json) · [`send-position`](recipes/send-position.json)
- **List a track's plug-ins; add one, take one off, switch one off or on**<br>[`plug-ins`](commands/plug-ins) · [`add-plug-in`](recipes/add-plug-in.json) · [`remove-plug-in`](recipes/remove-plug-in.json) · [`plug-in-bypass`](recipes/plug-in-bypass.json)
- **Put a plug-in between two others; put a MIDI plug-in (arpeggiator, transposer) before the instrument**<br>[`plug-ins`](commands/plug-ins) · [`insert-plug-in`](recipes/insert-plug-in.json) · [`add-midi-plug-in`](recipes/add-midi-plug-in.json)
- **Read all of a plug-in's own settings, and set any of them: numbers, lists, boxes**<br>[`plug-ins`](commands/plug-ins) · [`plug-in-open`](recipes/plug-in-open.json) · [`plug-in-number`](recipes/plug-in-number.json) · [`plug-in-choice`](recipes/plug-in-choice.json) · [`plug-in-switch`](recipes/plug-in-switch.json) · [`plug-in-either-or`](recipes/plug-in-either-or.json) · [`plug-in-close`](recipes/plug-in-close.json)
- **Set up the plug-ins of several tracks with all their settings in one go**<br>[`plug-in-chains`](recipes/plug-in-chains.json) · [`plug-in-with-settings`](recipes/plug-in-with-settings.json)
- **Load a plug-in's preset; choose what its side chain listens to**<br>[`plug-ins`](commands/plug-ins) · [`plug-in-preset`](recipes/plug-in-preset.json) · [`plug-in-side-chain`](recipes/plug-in-side-chain.json)
- **Give an aux strip a track of its own, so that it can be renamed and automated**<br>[`aux-track`](recipes/aux-track.json)
- **Send a whole track to a bus, to the main output or nowhere**<br>[`track-output`](recipes/track-output.json)
- **Automate a track's volume or pan, or a plug-in's setting, bar by bar and without playing**<br>[`automate`](commands/automate) · [`automation-show`](recipes/automation-show.json) · [`automation-point`](recipes/automation-point.json) · [`automation-hide`](recipes/automation-hide.json)
- **Delete a track's automation**<br>[`delete-automation`](recipes/delete-automation.json)
- **Fade the whole piece out at its end**<br>[`main-fade-out`](recipes/main-fade-out.json)
- **Mute or solo a track; mute the main output**<br>[`strip-mute`](recipes/strip-mute.json) · [`strip-solo`](recipes/strip-solo.json) · [`output-mute`](recipes/output-mute.json) · [`solo-mode`](recipes/solo-mode.json)

### Regions

- **Move a region to another track and bar**<br>[`move-region`](recipes/move-region.json)
- **Quantize, transpose, loop, mute or rename one region**<br>[`region-quantize`](recipes/region-quantize.json) · [`region-transpose`](recipes/region-transpose.json) · [`region-loop`](recipes/region-loop.json) · [`rename-region`](recipes/rename-region.json)
- **Set how a region is played: staccato, pizzicato, tremolo**<br>[`region-articulation`](recipes/region-articulation.json)
- **Delete one region, or all of them**<br>[`delete-region`](recipes/delete-region.json)&nbsp;⚠️ · [`clear-regions`](recipes/clear-regions.json)&nbsp;⚠️
- **Check that a track holds exactly one region**<br>[`has-region`](recipes/has-region.json)
- **Bring regions back into view when automation hides them**<br>[`show-regions`](recipes/show-regions.json)
- **Choose whether a region put on another replaces it**<br>[`drag-mode`](recipes/drag-mode.json)
- **Take back or redo the last change, only if it is the one you name**<br>[`undo`](recipes/undo.json) · [`redo`](recipes/redo.json)

### Tempo, bars and markers

- **Set the tempo, key and time signature**<br>[`tempo`](recipes/tempo.json) · [`key-signature`](recipes/key-signature.json) · [`time-signature`](recipes/time-signature.json)
- **Move the playhead to a bar or beat, or to the next marker**<br>[`go-to-bar`](recipes/go-to-bar.json) · [`playhead`](recipes/playhead.json) · [`go-to-marker`](recipes/go-to-marker.json)
- **Make a named marker**<br>[`name-marker`](recipes/name-marker.json)
- **List the markers, go to one by its name, delete one**<br>[`markers`](commands/markers) · [`read-markers`](recipes/read-markers.json) · [`go-to-marker-number`](recipes/go-to-marker-number.json) · [`delete-marker`](recipes/delete-marker.json)
- **Loop some bars, or what is selected**<br>[`cycle`](recipes/cycle.json) · [`cycle-selection`](recipes/cycle-selection.json)
- **Read the lists of markers, tempos, signatures or events**<br>[`read-list`](recipes/read-list.json)

### Play and record

- **Play and stop**<br>[`play`](recipes/play.json) · [`stop`](recipes/stop.json)
- **Record onto a track from a bar**<br>[`record-track`](recipes/record-track.json) · [`record`](recipes/record.json)
- **Keep each take on a track of its own, or let it merge**<br>[`overlapping-takes`](recipes/overlapping-takes.json)
- **Keep what was just played, though nobody pressed record**<br>[`flashback-capture`](recipes/flashback-capture.json)
- **Switch metronome, count-in and replace on or off**<br>[`metronome`](recipes/metronome.json) · [`count-in`](recipes/count-in.json) · [`replace-mode`](recipes/replace-mode.json)
- **Choose how long the count-in is**<br>[`count-in-length`](recipes/count-in-length.json)
- **Follow another program's tempo, or its play and stop**<br>[`sync-mode`](recipes/sync-mode.json) · [`mmc-listen`](recipes/mmc-listen.json)

### In and out

- **Turn a notes file into audio played by the orchestra**<br>[`render`](commands/render)
- **Import a MIDI file, and put each part on its seat**<br>[`import-midi`](recipes/import-midi.json) · [`seat-import`](commands/seat-import)
- **Bounce some bars to a WAVE file**<br>[`bounce`](recipes/bounce.json)
- **Write every track to its own file**<br>[`export-tracks`](recipes/export-tracks.json)
- **Export the selected regions as MIDI**<br>[`export-selection-midi`](recipes/export-selection-midi.json)

`qualify` proves the recipes again on a throwaway project when Logic has a new version. `setting` prints which project and port are in use.

## Commands

Run from the repository's root. The rest of what each one takes and answers is at the top of its file.

| Command | Does | Call |
|---|---|---|
| [`apps/logic/commands/automate`](commands/automate) | Writes automation without playing: a point at each bar, with a straight line between two points | `automate "text in window title" TRACK WHAT BAR=VALUE [BAR=VALUE ...]` |
| [`apps/logic/commands/live-ready`](commands/live-ready) | Is Logic ready to play live notes from PORT? | `live-ready "text in project window title" PORT [--file PROJECT.logicx] [--fix [--user-pressed]] [--seats]` |
| [`apps/logic/commands/live-save`](commands/live-save) | Saves the open Logic project (File > Save) and checks its data file was written just now | `live-save "text in project window title" [--file PROJECT.logicx] [--app]` |
| [`apps/logic/commands/markers`](commands/markers) | Lists the project's markers with their bars, or moves the playhead to the marker called NAME, or deletes that marker | `markers "text in window title" [go NAME \| delete NAME]` |
| [`apps/logic/commands/plug-ins`](commands/plug-ins) | Lists what stands in a track's plug-in slots in the order of the sound (MIDI plug-ins, instrument, effects), or adds, removes or switches one off or on, lists a plug-in's own settings, or sets some of them, any number in one go: a number ("-30", "1.2 s"), a row of a list, or on and off | `plug-ins "text in window title" TRACK [add "MENU > PATH" [before NAME] \| add-midi NAME \| remove NAME \| off NAME \| on NAME \| settings NAME \| set NAME SETTING VALUE ... \| preset NAME PATH \| side-chain NAME PATH]` |
| [`apps/logic/commands/qualify`](commands/qualify) | Qualify the Logic recipes for this Logic version, on a throwaway project | `qualify` |
| [`apps/logic/commands/render`](commands/render) | From a notes file to an audio file played by the seats, with no real-time playback: writes ~/Music/Logic/MIDI in/NAME.mid, clears the regions already in the project, imports the file onto the seats (seat-import), and bounces from bar 1 to the end as ~/Music/Logic/Bounces/NAME.wav | `render "text in window title" NOTES.json NAME [BPM]` |
| [`apps/logic/commands/seat-add`](commands/seat-add) | Adds a seat at the end of the orchestra: a new software instrument track below the last track (new-track selects it, so the seat lands inside the stack), listening to CHANNEL on PORT (default: the midi_port setting), carrying the channel strip setting at the end of the path, e.g. "Orchestral > Woodwinds > Piccolo" (the strip's setting menu) | `seat-add "text in window title" NAME CHANNEL "SETTING > PATH" [PORT]` |
| [`apps/logic/commands/seat-import`](commands/seat-import) | Imports a MIDI file made by tools/notes2mid.py and puts each part on its seat: the region "Channel N" goes to track N+OFFSET (default 1: track 1 is the stack) at bar 1 (a region "Channel N Pizzicato" too, and all its notes get that articulation), and the tracks the import made are deleted again | `seat-import "text in window title" FOLDER FILE.mid [OFFSET] [TEMPO]` |
| [`apps/logic/commands/seat-ports`](commands/seat-ports) | Points every seat of the open project at the MIDI port called PORT, keeping each seat's channel | `seat-ports "text in window title" PORT [--save]` |
| [`apps/logic/commands/setting`](commands/setting) | Prints one setting | `setting KEY` |
| [`apps/logic/commands/walk-inputs`](commands/walk-inputs) | Walks the tracks of the open project and prints each one's MIDI input port and channel. apps/logic/commands/walk-inputs "text in the window title" It changes nothing but which track is selected (the last track stays selected) | `walk-inputs` |

## Recipes

`bin/hands run logic/recipes/NAME.json --project "text in the window title" --arg name=value`

| Recipe | Arguments | Does | Proven on |
|---|---|---|---|
| [`add-midi-plug-in`](recipes/add-midi-plug-in.json) | `track` `number` `path` `plug_in` | Puts a MIDI plug-in, such as Arpeggiator or Transposer, before the instrument of track 'track' (strip number 'number'). 'path' is its row in the menu, 'plug_in' its full name, checked in the window that opens, which is closed again. | 13.0.1 |
| [`add-plug-in`](recipes/add-plug-in.json) | `track` `number` `path` `plug_in` | Adds an audio plug-in to track 'track' (its strip is number 'number'), checks in the window it opens that it is 'plug_in' (its full name, such as Compressor), and closes that window. 'path' is its place in the slot's menu down to the channel format: Dynamics > Compressor > Stereo. It goes after the last plug-in, or into an empty slot left between two. | 13.0.1 |
| [`add-send`](recipes/add-send.json) | `track` `number` `bus` | Adds a send from track 'track' (its strip is number 'number', counted from 1 in the Mixer) to bus 'bus' (a number). The new send stands at its lowest level until strip-send sets it. Refuses when the strip has a send to that bus already. | 13.0.1 |
| [`articulation-remote`](recipes/articulation-remote.json) | `track` `number` `state` `octave` `then` | Turns 'MIDI Remote' on or off (state 1 or 0) in the articulation set of a Studio Strings or Studio Horns track, and sets the octave offset of its switch notes. With it on, a low note sent live on the track's channel switches the articulation for the notes that follow (and is not played). Factory switch notes start at 24 (C0); octave -2 moves them to 0-17, below every instrument's range. Afterwards track number 'then' is selected again (the Orchestra stack). | 13.0.1 |
| [`articulation-set`](recipes/articulation-set.json) | `track` `number` `set` | Selects track number `number` (named `track`) and picks `set` in the Inspector's Articulation Set pop-up, so the track's notes can be given the playing styles of that set. | 13.0.1 |
| [`automation-hide`](recipes/automation-hide.json) |  | Puts the automation lanes away, so that the regions can be found again. | 13.0.1 |
| [`automation-point`](recipes/automation-point.json) | `track` `parameter` | Writes the value that the visible automation parameter of the selected track 'track' has now as a point at the playhead. 'parameter' is what the pop-up on the track header must read (Volume, Pan, 2 Compressor: Threshold): anything else is refused. The lanes must show (automation-show). Nothing is played. | 13.0.1 |
| [`automation-show`](recipes/automation-show.json) |  | Shows the automation lanes on the tracks. While they show no region can be found; automation-hide puts them away. | 13.0.1 |
| [`aux-track`](recipes/aux-track.json) | `strip` | Makes a track for the Mixer strip 'strip' that has none, such as an aux made by a send (Aux 1). It can then be renamed with rename-track and carry automation. | 13.0.1 |
| [`bounce`](recipes/bounce.json) | `from_bar` `to_bar` `name` `if_exists` | Opens File > Bounce > Project or Section, sets Start to the beginning of bar `from_bar` and End to the beginning of bar `to_bar`, chooses an uncompressed WAVE file, and saves it as `name`.wav in the folder the save panel offers (Logic's Bounces folder, ~/Music/Logic/Bounces, unless someone changed it). Other settings (bit depth, sample rate, mode, normalize) are left as they are. | 13.0.1 |
| [`clear-regions`](recipes/clear-regions.json)&nbsp;⚠️ |  | Selects all regions (Edit > Select > All) and deletes them (Edit > Delete), then checks that no track has a region left. Tracks, sounds, mixer settings and track automation stay. | 13.0.1 |
| [`close-library`](recipes/close-library.json) |  | Closes the Library (Browser) pane if it is open. With it open, its list of about 2,000 patches makes every find take half a minute. | 13.0.1 |
| [`close-project`](recipes/close-project.json)&nbsp;⚠️ | `changes` | Closes the open project. changes = Don’t Save or Save answers the Save question, which comes up only when the project has unsaved changes. | 13.0.1 |
| [`count-in`](recipes/count-in.json) | `state` | The control bar's Count In button: state 1 (on) or 0 (off). With it on, Record waits a bar before recording starts. | 13.0.1 |
| [`count-in-length`](recipes/count-in-length.json) | `length` | Record > Count-in: 'length' is a row of that menu: None, 1 Bar, 2 Bars … 6 Bars, or beats such as 3/4. | 13.0.1 |
| [`cycle`](recipes/cycle.json) | `from_bar` `to_bar` `state` | Sets the left locator to the start of from_bar and the right locator to the start of to_bar, and turns Cycle on (state 1) or off (0). With Cycle on, Play loops that range. | 13.0.1 |
| [`cycle-selection`](recipes/cycle-selection.json) |  | Navigate > Set Locators by Selection and Enable Cycle: the cycle range becomes the selected regions' span and Cycle is on. Select the regions first; the check is only that Cycle is on. | 13.0.1 |
| [`delete-automation`](recipes/delete-automation.json) | `track` `number` | Deletes the volume, pan, send and other automation of track number 'number' called 'track' (Mix > Delete Automation > Delete All Automation on Selected Tracks). Faders and knobs stay where the automation had them at the playhead, and a value set afterwards holds. Logic does not ask. undo with what="Delete All Automation on Selected Tracks" brings it back. On a track without automation Logic does nothing, and the closing check then fails unless the same was undoable before. | 13.0.1 |
| [`delete-marker`](recipes/delete-marker.json) |  | Navigate > Delete Marker at Playhead Position. Go to the marker first (go-to-marker-number). The command `markers` does both, by name, and reads the list again. undo with what="Delete Marker" brings it back. | 13.0.1 |
| [`delete-region`](recipes/delete-region.json)&nbsp;⚠️ | `region` `number` `track` | Deletes the region of that name on track 'number' (named 'track'). Nothing else is touched. | 13.0.1 |
| [`delete-track`](recipes/delete-track.json)&nbsp;⚠️ | `number` `track` | Selects track `number` (it must be named `track`) and deletes it with Track > Delete Track. Meant for empty tracks: if the track holds regions Logic may ask first, and the recipe then stops at its check. | 13.0.1 |
| [`delete-tracks`](recipes/delete-tracks.json)&nbsp;⚠️ | `first` `last` `before` | Selects tracks `first` to `last` together and deletes them with one Track > Delete Track. `last` must be the project's last track (`last_track`). Meant for empty tracks, such as those a MIDI import leaves behind. | 13.0.1 |
| [`drag-mode`](recipes/drag-mode.json) | `mode` | mode = Overlap keeps a region when another is pasted or moved over it (both stay and play); No Overlap is Logic's usual way, where the covered region is cut or deleted. Needed before putting several articulation regions of one part on the same seat. | 13.0.1 |
| [`duplicate-track`](recipes/duplicate-track.json) | `track` `number` `name` | Copies track number 'number' called 'track' without its regions: the new track has the same instrument, plug-ins, fader and sends, stands just below it, is named 'name' and ends up selected. The tracks after it are numbered one higher. | 13.0.1 |
| [`export-selection-midi`](recipes/export-selection-midi.json) | `name` `if_exists` | File > Export > Selection as MIDI File: saves what is selected in the Tracks area as `name`.mid in ~/Music/Logic (the panel must show that folder; it stops if not). if_exists = Replace overwrites a file of that name. Read the notes with apps/logic/tools/mid2notes.py. Select the regions first: an import leaves its own selected. | 13.0.1 |
| [`export-tracks`](recipes/export-tracks.json) | `name` `bits` | File > Export > All Tracks as Audio Files: makes a new folder `name` inside whatever folder the panel opens in (where it was last used: ~/Music/Logic at first, but after an export it opens inside that export's folder) and exports one WAVE file per track into it, all starting together, each cut where its sound ends, not normalized, `bits` bits (16 or 24). Other choices (tail, effects, volume and pan automation) are left as they are. Stops if a folder of that name exists. | 13.0.1 |
| [`flashback-capture`](recipes/flashback-capture.json) | `number` `track` | Presses the control bar's Flashback Capture button: the notes just played into the selected track while Logic was stopped become a region on it. Select track `number` (named `track`) first; the recipe ends by checking that this track holds exactly one region. | 13.0.1 |
| [`go-to-bar`](recipes/go-to-bar.json) | `bar` | Sets the playhead's bar, and its beat to 1. | 13.0.1 |
| [`go-to-marker`](recipes/go-to-marker.json) | `which` `bar` | Navigate > Go To > `which` Marker (`which` is Next or Previous), then checks the playhead is in bar `bar`, where that marker is expected. | 13.0.1 |
| [`go-to-marker-number`](recipes/go-to-marker-number.json) | `number` `bar` | Navigate > Go To > Marker Number…: 'number' counts the markers from the left, from 1. Logic ignores a number that does not exist, without a word. Then checks that the playhead is in bar 'bar'. The command `markers` finds the number and bar from a name. | 13.0.1 |
| [`has-region`](recipes/has-region.json) | `number` `track` | Passes if track number `number`, named `track`, holds exactly one region in the Tracks area. Changes nothing. | 13.0.1 |
| [`import-midi`](recipes/import-midi.json) | `folder` `file` `tempo` | File > Import > MIDI File, goes to the home folder in the panel's sidebar, opens Music > Logic > `folder` in the list, selects `file` and presses Import: keep MIDI files in ~/Music/Logic/`folder`. Then answers Logic's tempo question with `tempo`: No keeps the project's tempo, Import Tempo takes the file's. | 13.0.1 |
| [`insert-plug-in`](recipes/insert-plug-in.json) | `track` `number` `before` `path` `plug_in` | Puts an audio plug-in on track 'track' (strip number 'number') right before the plug-in 'before', as its slot shows it. 'path' is the way through the menu (Dynamics > Limiter > Stereo), 'plug_in' the full name, checked in the window that opens, which is closed again. | 13.0.1 |
| [`key-signature`](recipes/key-signature.json) | `key` | Chooses `key` (as the pop-up words it: "C Major", "D Minor") in the control bar and reads it back: the project's key signature at the playhead. | 13.0.1 |
| [`load-patch`](recipes/load-patch.json) | `track` `patch` | Selects the track, finds the patch in the Browser by name and picks it, so the patch replaces the track's sound. | 13.0.1 |
| [`load-setting`](recipes/load-setting.json) | `number` `track` `was` `path` `sound` | Selects track number N (named `track`), opens the setting menu of its strip in the Inspector, chooses the row at the end of a path such as Orchestral > Woodwinds > Flute Solo, and renames the track back, since Logic renames it after the sound. | 13.0.1 |
| [`main-fade-out`](recipes/main-fade-out.json) |  | Draws a volume fade-out on the main output over the last five bars, down to silence where the last region ends (seen on a piece of seven bars). Adds a track "Stereo Out" that carries it, and refuses when there is one. The project needs at least one region. To take it back, go to bar 1 first, then undo with what="Create Volume Fade-Out on Main Output": undone with the playhead in the silence, the main fader stays at -∞ (strip-volume-db with track="Stereo Out" repairs that). The track "Stereo Out" stays. | 13.0.1 |
| [`metronome`](recipes/metronome.json) | `state` | The control bar's Metronome button: state 1 (on) or 0 (off). A metronome that is on is heard in playback and is rendered into bounces. | 13.0.1 |
| [`midi-input`](recipes/midi-input.json) | `track` `port` `channel` | Selects the track, opens the Track part of the Inspector and sets MIDI In Port and MIDI In Channel. | 13.0.1 |
| [`mmc-listen`](recipes/mmc-listen.json) | `state` | Sets the project's 'Listen to MIDI Machine Control (MMC) input' to `state` (1 or 0). With it on, Logic plays and stops when an MMC play or stop message arrives on any MIDI port (tools/mmc.swift sends them). The setting belongs to the project: save the project to keep it. | 13.0.1 |
| [`move-region`](recipes/move-region.json) | `region` `from_number` `from_track` `to_number` `to_track` `bar` | Moves the region `region` from track `from_number` (`from_track`) to track `to_number` (`to_track`), its start at bar `bar`. The region must be the only one of that name on its track, and the target track must not already have one of that name. Leaves the playhead at that bar. Nothing is cut and the clipboard is not used. Automation of the tracks stays where it is. | 13.0.1 |
| [`name-marker`](recipes/name-marker.json) | `name` | Navigate > Create Marker at the playhead (move it first: go-to-bar), then writes `name` into the marker's text in the Marker List. The list is closed again. Sends keystrokes to Logic (select all and the name), into the marker's own text editor only. | 13.0.1 |
| [`new-alternative`](recipes/new-alternative.json) | `name` `changes` | File > Project Alternatives > New Alternative, named `name`: the project as it is now is kept, and work goes on in the new alternative (Logic saves it). When the present alternative has unsaved changes Logic asks about them: changes = Save writes them into the present alternative, Don’t Save leaves that one as it was last saved, Cancel makes no new alternative. Use before changing a project; File > Project Alternatives switches back. | 13.0.1 |
| [`new-project`](recipes/new-project.json) | `tracks` `name` | Only while Logic has no project open: File > New, creates `tracks` software instrument tracks in the New Track sheet, then saves the project as `name` in Logic's default folder (~/Music/Logic). Run with --project Untitled. | 13.0.1 |
| [`new-track`](recipes/new-track.json) | `name` | Creates a new software instrument track from the Track menu and gives it a name. The new track ends up selected. | 13.0.1 |
| [`open-recent`](recipes/open-recent.json) | `name` | Only while Logic has no project open: File > Open Recent > `name`, then waits for its window. Run with --project `name`. | 13.0.1 |
| [`output-mute`](recipes/output-mute.json) | `state` | Presses mute on the Stereo Out strip the Inspector shows beside the selected track's strip. That second strip is the selected track's output: it is Stereo Out only when the selected track plays straight to Stereo Out (a stack's main track does; a seat inside a stack shows the stack instead, and the recipe then fails at its find, changing nothing). | 13.0.1 |
| [`overlapping-takes`](recipes/overlapping-takes.json) | `into` | Record > Overlapping MIDI Recordings, for recording with Cycle off. 'into' is a row of that menu: Merge (into the old region; Logic's usual), Create Track (the new take on a track of its own), Create Take Folder, Overlap, Overlap/Merge Selected Regions or Create Track Alternative. | 13.0.1 |
| [`play`](recipes/play.json) |  | Presses Play unless Logic is already playing. | 13.0.1 |
| [`playhead`](recipes/playhead.json) | `bar` `beat` | Sets the control bar's playhead position to bar `bar`, beat `beat` and reads both back. | 13.0.1 |
| [`plug-in-bypass`](recipes/plug-in-bypass.json) | `track` `number` `plug_in` `state` | Bypasses (state 1) or lets work again (state 0) the plug-in 'plug_in' on track 'track', strip number 'number'. 'plug_in' is the name its slot shows; the instrument's slot counts too. | 13.0.1 |
| [`plug-in-chains`](recipes/plug-in-chains.json) | `tracks` | Gives every track in the list 'tracks' its plug-ins, each with its settings, in one go. An item is {"track": "Bass", "number": 2, "plug_ins": [...]}, and a plug-in is {"path": ..., "plug_in": ..., "slot": ..., "settings": [...]} as in plug-in-with-settings. The whole list is checked before the first plug-in is added. | 13.0.1 |
| [`plug-in-choice`](recipes/plug-in-choice.json) | `track` `setting` `nth` `to` | Sets a setting of a plug-in that is a pop-up list, such as a Compressor's Circuit Type, to its row 'to'. | 13.0.1 |
| [`plug-in-close`](recipes/plug-in-close.json) | `track` | Turns the open plug-in window of track 'track' back to the plug-in's own picture and closes it. | 13.0.1 |
| [`plug-in-either-or`](recipes/plug-in-either-or.json) | `track` `setting` `nth` `to` | Sets a setting of a plug-in that is a row of buttons of which one is on, such as a Compressor's Peak/RMS, to the button 'to'. | 13.0.1 |
| [`plug-in-number`](recipes/plug-in-number.json) | `track` `setting` `nth` `to` | Sets a setting of an open plug-in that is a number, such as a Compressor's Threshold, to 'to' (-30, 1.2 s, 3 kHz), or as near as the knob goes, reading back what it says. A knob that speaks in words (a Tremolo Rate of 1/8, Off) is gone through until it says 'to'. A value outside the knob's range is refused. | 13.0.1 |
| [`plug-in-open`](recipes/plug-in-open.json) | `track` `number` `plug_in` | Opens plug-in 'plug_in' of track 'track', strip number 'number', in the view where every setting is a row with its name, and leaves it open to be read (hands see --under w0). Close it with plug-in-close: while it is open Logic counts it as a dialog and nothing else can be done. | 13.0.1 |
| [`plug-in-preset`](recipes/plug-in-preset.json) | `track` `path` `preset` | Loads a preset into the open plug-in on track 'track'. 'path' is its place in the preset menu (02 Keyboards > Electric Piano), 'preset' its last part, which the menu button then shows. A wrong path is refused with the rows there are. | 13.0.1 |
| [`plug-in-side-chain`](recipes/plug-in-side-chain.json) | `track` `path` `shows` | Chooses what an open plug-in on track 'track' listens to: 'path' is the place in its Side Chain menu (Internal, or Inst > the track), 'shows' its last part, which is then ticked in the menu itself. A wrong path is refused with the rows there are. | 13.0.1 |
| [`plug-in-switch`](recipes/plug-in-switch.json) | `track` `setting` `nth` `to` | Sets a setting of a plug-in that is a box, such as a Compressor's Limiter On, to 'to' (1 or 0). | 13.0.1 |
| [`plug-in-with-settings`](recipes/plug-in-with-settings.json) | `track` `number` `path` `plug_in` `slot` `settings` | Adds a plug-in to track 'track' (strip number 'number'), opens it, makes every setting in the list 'settings' and closes it. 'path' and 'plug_in' are as in add-plug-in, 'slot' is what its slot shows then (Space D for Space Designer). A setting is {"kind": "number", "setting": "Threshold", "nth": 1, "to": -20}; kind is number, choice, switch or either-or. | 13.0.1 |
| [`read-audio-settings`](recipes/read-audio-settings.json) |  | Opens Settings > Audio, reads the output device, the I/O buffer size and the resulting latency, and closes the window. Changes nothing. | 13.0.1 |
| [`read-list`](recipes/read-list.json) | `list` | Opens the List Editors, chooses `list` (Marker, Tempo, Signature or Event) and prints the table's controls: each row's cells and values. Changes nothing in the project; the list editor stays open on that tab. | 13.0.1 |
| [`read-markers`](recipes/read-markers.json) |  | Opens the Marker List in a window of its own, prints it (each marker's position as bar beat division tick, and its name, in order) and closes it again. The command `markers` prints it readably. Changes nothing. | 13.0.1 |
| [`read-midi-input`](recipes/read-midi-input.json) | `track` | Selects the track, opens the Track part of the Inspector and prints MIDI Input and MIDI In Channel. Changes nothing but which track is selected and which panels are open. | 13.0.1 |
| [`record`](recipes/record.json) | `bar` | Moves the playhead to bar `bar` and starts recording into the selected track (Logic records what arrives on that track's MIDI input, after its count-in). End it with the stop recipe, then check with has-region (delete an old region there first, or turn Replace on: a new take merges into it, unless overlapping-takes says otherwise). | 13.0.1 |
| [`record-track`](recipes/record-track.json) | `number` `track` `bar` | Checks that track number `number`, named `track`, has the focus (select its Mixer strip first), moves the playhead to bar `bar` and starts recording; passes only if that track reports that it is recording. End it with the stop recipe, then check with has-region (delete an old region there first, or turn Replace on: a new take merges into it, unless overlapping-takes says otherwise). | 13.0.1 |
| [`redo`](recipes/redo.json) | `what` | Edit > Redo `what`: only if that is what Logic would redo now. `what` is the word the menu shows after Redo (Renaming, Set Mute...); any other word stops it, with nothing done. | 13.0.1 |
| [`region-articulation`](recipes/region-articulation.json) | `region` `number` `track` `articulation` | Gives all notes of one region a playing style (Sustain, Staccato, Spiccato, Pizzicato, Tremolo...; the names the track's instrument offers). Selects the region, opens the Piano Roll, selects all its notes and picks the articulation in the Piano Roll's inspector. Works for Studio Strings and Studio Horns tracks. This is what bounces and playback follow; the pop-up in the instrument's own window is not kept. | 13.0.1 |
| [`region-loop`](recipes/region-loop.json) | `number` `track` `region` `loop` `mute` | Selects the region `region` on track `number` “`track`” alone and sets Loop to `loop` and Mute to `mute` (1 or 0 each). | 13.0.1 |
| [`region-quantize`](recipes/region-quantize.json) | `number` `track` `region` `grid` | Selects the region `region` on track `number` “`track`” alone and sets its Quantize to `grid`, as the menu names it ("1/8 Note", "1/16 Note", "Off"). | 13.0.1 |
| [`region-transpose`](recipes/region-transpose.json) | `number` `track` `region` `semitones` `shown` | Selects the region `region` on track `number` “`track`” alone and sets its Transpose to `semitones`, an octave step as the menu names it ("+12", "-24", "0"), with `shown` the same number as the stepper beside it holds it ("12", "-24", "0"). The menu offers octaves only. `semitones` is the menu row as written (+12, 0, -24); `shown` is what the field then reads (12, 0, -24). | 13.0.1 |
| [`remove-plug-in`](recipes/remove-plug-in.json) | `track` `number` `plug_in` | Removes the plug-in 'plug_in' (the name its slot shows) from track 'track', strip number 'number', with its settings. One undo step brings it back. The instrument's slot counts too: without it the track is silent. | 13.0.1 |
| [`remove-send`](recipes/remove-send.json) | `track` `number` `bus` | Removes the send to bus 'bus' (a number) from track 'track', strip number 'number'. The other sends keep their places and levels. One undo step (Change Send in Channel Strip) brings it back. | 13.0.1 |
| [`rename-region`](recipes/rename-region.json) | `number` `track` `region` `to` | Selects the region `region` on track `number` “`track`” alone and names it `to`. Sends keystrokes to Logic (select all, the name, Return), into the region's own name field only. | 13.0.1 |
| [`rename-track`](recipes/rename-track.json) | `number` `name` | Selects track number N through its Mixer strip, checks that header N is the selected one, then renames it. | 13.0.1 |
| [`replace-mode`](recipes/replace-mode.json) | `state` | The control bar's Replace button: state 1 (on) or 0 (off). While it is on, recording erases what it records over. | 13.0.1 |
| [`save-project`](recipes/save-project.json) |  | Makes the project's window Logic's main one, presses File > Save, and checks that the project's data file was written just now. | 13.0.1 |
| [`send-bypass`](recipes/send-bypass.json) | `track` `number` `bus` `state` | Bypasses (state 1) or lets sound again (state 0) the send to bus 'bus' (a number) of track 'track', strip number 'number'. The send keeps its level. | 13.0.1 |
| [`send-position`](recipes/send-position.json) | `track` `number` `bus` `position` | Sets where the send to bus 'bus' (a number) of track 'track', strip number 'number', takes its signal: 'position' is Pre Fader (the fader no longer changes it), Post Fader or Post Pan. | 13.0.1 |
| [`send-to-other-bus`](recipes/send-to-other-bus.json) | `track` `number` `bus` `to_bus` | Moves the send of track 'track' (strip number 'number') from bus 'bus' to bus 'to_bus' (numbers), in the same place and with its level. Refuses when the strip already has a send to that bus. | 13.0.1 |
| [`show-regions`](recipes/show-regions.json) |  | Turns Logic's automation view off when it hides the regions. With automation showing, the Tracks area lists no lanes and no regions to this tool, so a region looks absent though it is there. Does nothing when the lanes are listed. No automation is changed. | 13.0.1 |
| [`solo-mode`](recipes/solo-mode.json) | `state` | The control bar's Solo button: state 1 (on) or 0 (off). While it is on only the selected regions play. | 13.0.1 |
| [`stop`](recipes/stop.json) |  | Presses Stop unless Logic is already stopped. | 13.0.1 |
| [`strip-automation`](recipes/strip-automation.json) | `track` `state` | The automation button on the track's Mixer strip: state 1 (on, Read) or 0 (off). With it on, a track that has automation puts its fader, pan and sends back as soon as the playhead moves, whatever strip-volume-db, strip-pan or strip-send set; with it off they stay as set. The automation itself is kept, except where a lane has a single point: the value set while automation is off replaces the point. | 13.0.1 |
| [`strip-mute`](recipes/strip-mute.json) | `track` `state` | Presses the mute button on the track's Mixer strip unless it already says the wanted state (on or off). | 13.0.1 |
| [`strip-pan`](recipes/strip-pan.json) | `track` `value` | Moves the pan on the track's Mixer strip to a value. On a track with automation this lasts only until the playhead moves: switch it off first with strip-automation. | 13.0.1 |
| [`strip-send`](recipes/strip-send.json) | `track` `number` `send` `db` `then` | Sets send number 'send' (1 = the upper knob on the strip, 2 = the one below) of the track's Mixer strip to 'db' decibels (0 is the knob's unity; about -12 is a normal amount; lower is drier). The knob has fixed places about 1 dB apart; the nearest one within 1 dB is taken and the result line says which. Afterwards track number 'then' is selected again. | 13.0.1 |
| [`strip-solo`](recipes/strip-solo.json) | `track` `state` | Presses the solo button on the track's Mixer strip unless it already says the wanted state (on or off). | 13.0.1 |
| [`strip-volume`](recipes/strip-volume.json) | `track` `value` | Moves the volume fader on the track's Mixer strip to a value. On a track with automation this lasts only until the playhead moves: switch it off first with strip-automation. | 13.0.1 |
| [`strip-volume-db`](recipes/strip-volume-db.json) | `track` `db` | Moves the volume fader on the track's Mixer strip until it says 'db' (0 is the default; -6 is half as loud to the meter; the top is +6). The nearest fader place within 0.3 dB is taken. On a track with automation this lasts only until the playhead moves: switch it off first with strip-automation. | 13.0.1 |
| [`sync-mode`](recipes/sync-mode.json) | `mode` | Sets Project Settings > Synchronization > General > Sync Mode to `mode` (Ableton Link, MTC or Manual) and turns the control bar's Sync button on, then opens the settings again to read the mode back. With Ableton Link, Logic shares its tempo with every Link program on the network, both ways. The setting belongs to the project: save the project to keep it. To go back, press the control bar's Sync button off (the mode then reads Internal). | 13.0.1 |
| [`tempo`](recipes/tempo.json) | `bpm` | Sets the control bar's tempo to `bpm` beats per minute (a whole number) and reads it back. | 13.0.1 |
| [`time-signature`](recipes/time-signature.json) | `signature` | Moves the playhead to bar 1, chooses `signature` (3/4, 4/4, 5/4, 6/8, 7/8 or 12/8) in the control bar and reads it back: the whole project's time signature. | 13.0.1 |
| [`track-output`](recipes/track-output.json) | `track` `number` `was` `to` `shows` | Changes the output of track 'track' (strip number 'number') from 'was', what its output slot shows now (Stereo Out), to the menu row 'to': Bus > Bus 11, Output > Stereo Output or No Output. 'shows' is what the slot reads afterwards: Bus 11, Stereo Out, No Output. For a bus Logic makes an aux strip, when there is none. | 13.0.1 |
| [`undo`](recipes/undo.json) | `what` | Edit > Undo `what`: only if that is what Logic would undo now. `what` is the word the menu shows after Undo (Renaming, Set Mute...); any other word stops it, with nothing done. | 13.0.1 |
