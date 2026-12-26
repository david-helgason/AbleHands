# Changes

## 0.3.168 (2026-12-26)

- Ableton Live, control script 86: `ask params default=` puts one control, or all of a device's, back to default and says what changed.
- Ableton Live, `ask rack`: stores, recalls, replaces and deletes a rack's macro variations; shows more or fewer macros.
- Ableton Live, `ask pad`: copies or empties a drum pad, or gives it another key. `ask sampler` moves, takes out and resets single slices.
- Ableton Live: `ask pan` places left and right separately; `ask main cue=` sets the level of the metronome and of previews.
- Ableton Live: `automate` no longer calls a correct line on a device's control wrong.

## 0.3.167 (2026-12-26)

- Ableton Live, control script 85: `automate --play` notices when playback, playhead, loop, recording or the control is touched meanwhile: it ends and says why, or sets the value right. In 0.3.166 it could then record over earlier bars, or never end. Corners of a line are exact.
- Ableton Live: `import-midi --tempo --play` records the file's later tempo changes too.
- Ableton Live: `live-save` and `live-open` no longer leave Live waiting at its question about a set from another version.
- Measured on captured sound: tempo steps moved no click (24 of 24 within 0.1 ms); a volume ramp on Main within 0.1 dB of the control.

## 0.3.166 (2026-12-26)

- Ableton Live, `automate --play`: some bars get a tempo of their own, or slow down or speed up, and Main or a return can be automated. Live plays the stretch once, out loud, while it is recorded. Taking it back needs as many undos as `undo_steps` says. Not tried on a group.
- Ableton Live, control script 84: `ask settings` reads and sets what devices keep beside their knobs (Hybrid Reverb's rooms, wavetables, modulation sources, routing, voices).
- Ableton Live: `ask latency` names the devices that delay their track; `ask scenes` gives a scene its own tempo and time signature.

## 0.3.165 (2026-12-26)

- Ableton Live, control script 83: `ask levels` gives the highest level every track, return and Main has reached, in dB, and names those that went over 0 dB.
- Ableton Live: `ask clips` with `act=unloop` writes the repeats of a looped MIDI clip out into one clip; `edit-notes --unloop` does it where a change is meant for only some of the repeats.
- Ableton Live, new command `set-versions`: keeps a version of the set before a change, and lists the kept ones and Live's own backups.
- Ableton Live: `import-midi` onto a track that is there no longer stops because some other track is frozen.

## 0.3.164 (2026-12-26)

- Logic, new command `project-info PROJECT.logicx [--files]`: tempo, key, signature, number of tracks, alternatives and the files a saved project needs, with what is missing on this Mac. Logic need not run.
- Ableton Live, new commands `import-midi` and `export-midi`: a MIDI file into the Arrangement, each part on a new track or on the one you name; all tracks, some of them or some bars out to one file. `read-notes --all` reads every MIDI track without a seat plan.
- Ableton Live, new command `edit-notes`: transposes, shapes or loosens the notes of one, several or all tracks over some beats, across clips; a crescendo runs on from clip to clip, and drum kits are not transposed.
- Ableton Live, control script 82: `ask compare` keeps two settings of a device and says what differs (Live's A/B); `ask edit` sets how likely a note is to play (`chance`) and how far its velocity varies (`vary`); `ask scenes` with `song` lays scenes out in the Arrangement.
- Ableton Live: an edit made right after another one no longer leaves the playhead at the new clip.

## 0.3.163 (2026-12-26)

- Logic: `save-project-copy` writes the project as it is now under another name and goes on in the open one; `project-alternative` goes to another alternative of the project.
- Ableton Live, control script 80, new command `automate`: draws a fader's, a send's or any device control's changes over a track in the Arrangement, without playing and with the clips left as they are, and reads them back.
- Ableton Live, control script 81, new command `fade-out FROM TO`: draws every track that sounds at the end down to silence.
- Ableton Live: after a deletion that made the song shorter the playhead is put back at its end (that was an error in Live's log).
- Logic: `import-track` brings a track of another project into the open one: its regions, its instrument and plug-ins, or both.
- Logic: `read-notes` lists every track's notes as they now stand, in the form Live's `read-notes` gives; `export-project-midi` writes them all to one MIDI file.
- Logic: `region-loop`, `region-transpose` and the other recipes that set a region's own controls look for them in the Inspector only. With the track list scrolled down, muting a region pressed a track's Mute button.
- A step `ensure` may say `"error_ok": true`: Logic ticks a box in its Browser and reports the press as failed. What the box then shows decides.
- When an app shows no windows because macOS is asking whether it may read a folder, `where`, `see` and every refusal now say so, with the question's own words. The tool never answers such a question: that is for the person at the Mac.

## 0.3.162 (2026-12-26)

- Logic: `plug-ins … copy NAME TO_TRACK` and `move NAME TO_TRACK` bring an effect with all its settings to another track, and compare the settings afterwards.
- Logic: `plug-ins … add` takes a plug-in by its name alone, Audio Units and mono tracks included. In a recipe a menu path may start with `*`: any submenu.
- Logic: `plug-ins … save-preset` works for a plug-in whose slot shows a shortened name (Space D), and an Audio Unit's window is closed properly.
- Logic: `region-humanize` moves the notes of a region a little by chance: place, velocity and length.
- Logic: `project-end`, `region-velocity-ramp` and `region-reverse` work in any time signature a song keeps throughout, not only in 4/4.
- Recipes can use `{{X_length}}` for an argument X that ends in "ticks".
- Ableton Live, control script 79: `clip-audio stretch TRACK BEAT` makes a recording longer or shorter at the same pitch.
- Ableton Live, control script 78: `ask edit` with `humanize` loosens the notes of a clip by chance, in time, velocity and length; with a `seed` it does the same again.
- Ableton Live, control script 77: `ask move_device` with `copy=true` brings a copy of a device, instruments included, and leaves the first where it is.
- A menu step may say `"if_there": true`: a menu without that row is left as it was. Selecting a Mixer strip while Logic redraws the Mixer looks once more.

## 0.3.161 (2026-12-26)

- Logic: `levels` lists the highest level every Mixer strip has reached, its fader, and what is muted, soloed or went over 0 dB; `--clear` sets the meters back. Works while Logic plays behind other windows.
- Ableton Live, control script 76: `ask split` puts a track's notes below or above a note on a track of their own with the same sound, or gives every note or drum pad a track.
- Ableton Live: `set-info SET.als --files` lists the samples, recordings, Max devices and packs a set needs, and what is missing on this Mac. Live need not run.

## 0.3.160 (2026-12-26)

- Logic: `region-quantize-number` (swing, strength and range of a region's quantize), `region-groove-template` (the feel of one region for others), `region-dynamics` (velocities closer together or further apart, notes shorter or up to the next), `region-lock` (a region stays where it is).
- Logic: `move-region` checks at which bar the region ended up, and refuses a locked one before anything is moved. It used to call a locked region moved that had only changed its track.
- Ableton Live, control script 75: the same for the notes of a clip (`ask edit` with `swing`, `spread` and `length`, a factor or `legato`).
- Ableton Live: `clip-audio reverse TRACK BEAT` plays a recording backwards, and a second time forwards again; `commit-groove` writes a clip's groove into its notes, or into a recording's warp markers.
- Recipes can list the words an argument may be (`"choices"`): a wrong one is refused before the first step. 24 recipes do.
- The step `rows` can check that a list has a row, or has it not.

## 0.3.159 (2026-12-26)

- Ableton Live: `save-sound TRACK NAME` keeps what a track plays through, one device or several, as a sound of your own in Live's user library. Control script 74.
- `live-sound` also finds and loads the sounds you saved.

## 0.3.158 (2026-12-26)

- Logic: `region-transform` (one velocity for all notes, a loudest one, transpose, upside down), `region-velocity-ramp` and `region-reverse`, through Logic's MIDI Transform window.
- Logic: `export-region` also works once Logic has renamed its menu row to "1 Region as Audio File…".
- Ableton Live, control script 73: the same changes to the notes of a clip (`ask edit` with `fix`, `ramp`, `limit`, `flip`, `reverse`), and `from`/`to` to change only the notes of a stretch.
- Recipes can use `{{X_last_tick}}`, the last place before bar X.

## 0.3.157 (2026-12-26)

- Ableton Live, control script 72: a render hears seats that stand in a group through the group, with its fader and devices, and leaves them playing into it. It used to send them past the group and leave them so.
- `render` unmutes a muted group for the render and mutes it again; `set_aside` names it.
- `group-tracks` also finds tracks that are muted, soloed or armed.

## 0.3.156 (2026-12-26)

- Logic: `new-audio-track`; `import-audio` brings a recording in at a bar; `export-region` writes one region to an audio file.
- Logic: `export-tracks` puts its folder in `~/Music/Logic` every time. It used to put it inside the folder of the export before.
- Ableton Live: `bounce-track --clip BEAT` gives one clip as an audio file.
- `qualify` also sees when a recipe inside another is not yet proven.
- New step `open`: what a double click does, for controls that offer it (a folder in a file panel).
- Four more shared blocks: `add-track`, `file-from-panel`, `panel-logic-folder`, `export-panel`.

## 0.3.155 (2026-12-26)

- Ableton Live, control script 71: `clip-audio fade TRACK BEAT --in MS --out MS` fades a recording in the Arrangement in and out. It plays a faded copy of the file; the recording stays as it is, and 0 and 0 gives it back.
- `clip-audio level` and `strip` take the right part of the file for clips that are not warped.

## 0.3.154 (2026-12-25)

- Ableton Live: long answers that nobody waited for are cleared away after an hour; they used to pile up in `~/Library/Application Support/AbleHands/long`.
- The guards around groups of tracks have checks that need no Live.
- The check that only one of several programs can claim an app no longer fails on a busy Mac.

## 0.3.153 (2026-12-25)

- Ableton Live, control script 70: new command `extract-groove` takes the timing and accents of a clip as a groove for other clips. `groove` renames one in the pool (`to`).
- New question `crossfade`: puts tracks on side A or B of Live's crossfader and moves it.

## 0.3.152 (2026-12-25)

- Ableton Live, control script 67: new command `group-tracks` puts tracks into a named group, takes a group apart, folds and unfolds it; the question `groups` lists them.
- A group marked "(yours)" now makes every track in it the user's, and a group that holds such a track cannot be deleted. Listing what the user changed no longer fails when a group is marked.
- `duplicate` refuses a group, whose copy would hold a second track of every name in it.
- The step `pick` takes `"too": true` (`--too`) to add a row to those selected, and `"keyboard": true` (`--keyboard`) to give the row the app's keyboard without bringing the app forward.

## 0.3.151 (2026-12-25)

- Ableton Live, control script 66: new command `freeze-track` freezes a track, so that it costs no computing, and unfreezes it; the question `frozen` lists them.
- Changing the notes or devices of a frozen track is refused with the reason. Live used to take the change, and nothing of it was heard.

## 0.3.150 (2026-12-25)

- Ableton Live, control script 65: `layers` puts several instruments on one track, sets each one's volume and pan, and takes one out onto its own track again.
- `bounce-track` tries again when Live gives a bounce up, which it does whenever a MIDI port comes or goes meanwhile. It used to report the bounce as done.
- `export` and `live-save-as` refuse, with the reason, while macOS is asking a question on the screen: the file panel would hang Live.
- Fixed: `params` with `to` could turn a knob on a track marked "(yours)".

## 0.3.149 (2026-12-25)

- Ableton Live, control script 64: new command `sidechain` lets one track duck another. It points a Compressor at a track, a return or a single pad of a drum
  kit, as `plug-in-side-chain` does in Logic.

## 0.3.148 (2026-12-25)

- Logic: `region-process` puts a recording through one plug-in into a new file, with its settings, tail and level, and the old sound kept as a take if asked.
- Ableton Live, control script 63: `groove` finds, loads and sets grooves and says which clips carry them; `pad_to_track` puts one pad of a Drum Rack on a track
  of its own, with its sound and its notes.
- The tool: a wrong plug-in name left Logic's plug-in menu open, after which no other menu opened. The menu is now closed, and the message says if it could not be.

## 0.3.147 (2026-12-25)

- Logic: `stem-splitter` splits a recording into vocals, drums, bass, guitar, piano and the rest, on new tracks, as `stems` does in Ableton Live.

## 0.3.146 (2026-12-25)

- Ableton Live, control script 62: `versions` keeps several versions of a MIDI track's part on Live's silent take lanes and puts any of them back; `move_device`
  moves a device along its track or to another one, with its settings.
- Ableton Live: `bounce-track` says so at once when all of a track's clips are muted; it used to wait ten minutes.

## 0.3.145 (2026-12-25)

- Logic: `region-to-sampler` puts a recording on the keys of a new Sampler track, in tune from note 60; `region-slices-to-sampler` cuts it at its attacks and puts
  one piece on each key from note 36. The same as `sampler` does in Ableton Live. New shared blocks `new-sampler-sheet`, `new-sampler-track`.

## 0.3.144 (2026-12-25)

- Ableton Live: new command `sampler` makes a recording playable from notes: whole, or cut at its attacks, in equal parts or at given seconds, also as drum pads.
- Ableton Live: `audio-to-notes` works without the window, so also with the screen locked. Control script 61 (`sampler`, `to_notes`).

## 0.3.143 (2026-12-25)

- Ableton Live, control script 60: `clips` can make an empty MIDI clip (`act=new`) and delete one clip (`act=delete`). `edit` can add to all velocities (`louder`)
  and move all notes earlier or later (`shift`), and says when quantizing made notes fall together and Live kept only one.

## 0.3.142 (2026-12-25)

- Logic: `empty-region` makes an empty MIDI region over given bars, `region-alias` puts a linked copy of a MIDI region on another track or at another bar; the
  copy follows later changes of the original's notes.

## 0.3.141 (2026-12-25)

- Ableton Live: `clip-audio level` brings a recording in the Arrangement to a peak, `clip-audio strip` cuts the silence out of it, as `region-normalize` and
  `region-remove-silence` do in Logic. Control script 59: `clips act=keep` leaves only given parts of a clip; `act=set` also says a recording's file and which
  second of it each beat plays.

## 0.3.140 (2026-12-25)

- Logic: `region-normalize` brings a recording to a peak or a loudness, `region-remove-silence` cuts the silence out of it.
- The tool's `set` takes a value as reached when the control holds it with a rounding error (-1.0000000015 for -1) and no longer steps past it.

## 0.3.139 (2026-12-25)

- Ableton Live, control script 58: `clips act=set` sets one Arrangement clip's name, color and groove, and a recording's gain (dB), transpose, tuning and warp
  mode. Without `set` it says how they are.

## 0.3.138 (2026-12-25)

- The tool's `set` takes many steps at once when a stepped number is far away and moves evenly, and reads where that led: 30 dB of gain in Logic takes 2.4 s
  instead of 11, a fade of several seconds about 15 s instead of minutes. Near the goal it goes step by step as before.
- Logic: three more shared blocks (`show-articulation-set`, `open-articulation-editor`, `show-region-panel`) take over what seven recipes each spelled out.

## 0.3.137 (2026-12-25)

- Ableton Live, control script 57: `clips` can `stretch` a MIDI clip to a new length and `copy_notes` of some beats to another place or track. Editing clips no
  longer moves the playhead.
- Ableton Live: `reference/effect-controls.json` lists the controls of 14 of Live's own effects with their first values, choices and ranges.
- Logic: `region-fades` fades an audio region in and out; `region-number` is proven for audio regions too (Gain, Fine Tune, Transpose, Delay).
- Logic: seven region recipes also work on an audio region that has a fade-in; they take their row from the Edit or Functions menu above the tracks.

## 0.3.136 (2026-12-25)

- Logic: `region-stretch` stretches a region over a given number of bars (half speed, double speed or anything between), notes or audio.

## 0.3.135 (2026-12-25)

- Logic: `region-number` sets a MIDI region's Transpose (any number of semitones), Velocity Offset or Delay. The notes stay as they are.
- The tool's `set` steps a control whose text carries a unit ("12 semitones"), and waits for a number that shows late, so it no longer steps one too far.

## 0.3.134 (2026-12-25)

- Ableton Live: `render` plays the notes as given. It no longer turns velocity into moves of the knob "Dynamics", nor style names into knob positions: that is
  music, and belongs to the program that writes the notes. Files with `"seats"` and `"moves"` render as before (compared: no difference). The notes format of
  Logic's `render` is refused with a word on what to send. `--plain-velocity` is still accepted and does nothing.
- The example `showpiece.json` carries its knob moves itself now.

## 0.3.133 (2026-12-25)

- Ableton Live: `arrange-time delete` also says that it worked when it takes away the last clip and the song then ends earlier (0.3.132 missed that case).

## 0.3.132 (2026-12-25)

- Ableton Live: `arrange-time delete` no longer reports a failure when it takes away the end of the song; the time was removed all along.

## 0.3.131 (2026-12-25)

- Ableton Live: `arrange-time` adds empty beats anywhere in the Arrangement, removes or repeats a stretch of it, and sets or removes a time signature change, as
  `insert-bars` and `signature-at` do in Logic. Live does it for all tracks at once; clips are cut, locators and automation move along. It stops when a track
  marked "(yours)" would change.

## 0.3.130 (2026-12-25)

- Ableton Live: tracks the user edits. `yours mark TRACK` puts " (yours)" at the end of a track's name; from then on every question that would change its clips,
  notes, sounds, fader or controls is refused, with `"yours": true` in the answer. The user can also type or remove the mark in Live. Programs go on using the
  name without the mark. Playing the track (mute, solo, style, starting clips) stays possible.
- `yours changes` says what the user changed on those tracks since the last look: notes added and removed, clips moved, sounds, fader, controls.
- `render` in real time refuses while a track is marked, since it would replace its clips; `--fast` leaves them and names them under `yours_not_heard`.
- Logic Pro: the same mark. `rename-track` a track to "NAME (yours)": recipes and commands that find a track by its name no longer find it, and `clear-regions`,
  which deletes the regions of the whole project, stops before doing anything.
- The control script is version 56: run `apps/ableton/commands/reload`, or restart Live after installing it.

## 0.3.129 (2026-12-25)

- Ableton Live: `render --fast` keeps the clips that lie on the instrument tracks. Before, it deleted them all, in the Arrangement and in Session slots. Now it
  mutes them for the export and unmutes exactly those afterwards, also when it is stopped halfway. It needs control script 55.
- Not changed: `render` in real time still replaces the clips on those tracks, and its help now says so.

## 0.3.128 (2026-12-25)

- Ableton Live: `clips` moves, copies, splits, trims, joins and mutes clips in the Arrangement, as the region recipes do in Logic. It refuses what Live lets no
  script do: cutting a recording that is not warped or a clip that repeats its loop, and joining recordings.
- Ableton Live: `unused` lists the tracks without clips and deletes the ones you name.
- Ableton Live: each question that edits tracks or clips is one step of Live's undo. Before, one undo could take back a whole run of them.
- The control script is version 55: run `apps/ableton/commands/reload`, or restart Live after installing it.

## 0.3.127 (2026-12-25)

- Logic: steps that several recipes repeated are shared blocks now: `select-tracks`, `region-menu`, `tracks-menu`, `save-panel`, `bounce-sheet`, `tempo-window`
  and `tempo-window-apply`. The recipes do the same steps as before; each changed one was run again. When Logic changes such a part, one file is repaired.
- Fixed: `delete-tracks` stopped at once with "last_track and last are whole numbers" since 0.3.120.
- `qualify` also tries `delete-tracks`, `export-selection-midi`, `region-separate` and `region-loops-to-copies`.

## 0.3.126 (2026-12-25)

- Logic: `region-settings-to-notes` writes a region's quantize and transpose into its notes; what is heard stays the same.
- Logic: `region-delete-doubles` deletes notes that stand twice.
- Logic: `delete-unused-tracks` deletes every track without a region, and asks you to say what happens to tracks that hold only automation.
- Logic: `bounce-in-place` finds its menu row whether Logic calls it "Track in Place…" or "Tracks in Place…"; it stopped there with one track selected.

## 0.3.125 (2026-12-25)

- Logic: `bounce` renders the right bars in any time signature. It counted in 4/4 before, so two bars of 3/4 came out a second too long and in the wrong
  place. In 4/4 its files are the same as before, byte for byte. The locators now stay at the bounced bars, and Cycle is off afterwards.
- Logic: when `cycle` stops because the project ends too early, it puts the control bar's display back, so that later recipes find their buttons.
- Logic: the two recipes share a new block, `locators`.

## 0.3.124 (2026-12-25)

- Logic: new recipe `signature-at` changes the time signature from a bar on.
- Logic: `copy-notes`, `tempo-bars` and `tempo-curve` work in songs with any time signatures; `project-end` notices when it does not fit the song.
- Logic: `qualify` now also tries the recipes that need notes, plug-ins, sends or several tracks, on a small MIDI file it writes itself: 73 recipes instead
  of 26, in about three minutes. `--short` leaves these out.

## 0.3.123 (2026-12-25)

- Logic: new recipes `tempo-bars` (some bars get a tempo of their own, fractions included) and `tempo-curve` (slow down or speed up over some bars).
- Logic: `tempo` says so when a song with several tempos refuses the change. Before, it reported success and left Logic's alert standing. It takes 0.3 s longer.
- Setting a number whose control goes away on the way is no longer taken for done, and one that swings around its goal is left at once.
- Logic: `insert-bars` is tried with audio regions and tempo changes; both move along.

## 0.3.122 (2026-12-25)

- Logic: new recipe `insert-bars` puts empty bars into the song; regions on every track, markers and automation move on together.
- Logic: new recipe `copy-notes` copies the notes of some bars to another bar, as often as asked, without the clipboard.

## 0.3.121 (2026-12-25)

- Logic: new recipe `project-end` moves the end of the project to a bar. The playhead and an import go no further than that.
- A number that a control only takes in small steps is followed to the end. The tool gave up after 400 steps, a hundred bars on Logic's ruler.

## 0.3.120 (2026-12-25)

- Logic: new recipe `import-midi-at`: the import starts exactly at the bar you name.
- Logic: `region-split` also cuts audio regions, whose second part Logic names itself.
- Logic: `regions-join` is tried with audio regions; its text says what comes back when a piece between them was deleted.
- A recipe run inside another gets the values the tool works out itself, such as the number of a new track or the place of a bar. Before, the inner
  recipe stopped at the step that used one.

## 0.3.119 (2026-12-25)

- Logic: `playhead` lands exactly on the beat. It used to keep the fraction of a beat the playhead stood on, so a cut by `region-split` or a point by
  `automate` could land beside it.
- Logic: the region recipes work on looped regions and on regions longer than the window, and are up to four times as fast (joining: 2 seconds instead of 9).
- Logic: new recipes `region-loops-to-copies`, `region-name-by-track` and `sort-tracks`.
- A control in a long list is scrolled to directly instead of by trying five places.

## 0.3.118 (2026-12-25)

- Logic: new recipes `region-crop` (keep only some bars), `region-separate` (one track for each note or MIDI channel) and `bounce-region` (one region to
  audio inside the project).
- Logic: `bounce-in-place` no longer calls a short bounce a failure, and says more about why none was made.

## 0.3.117 (2026-12-25)

- Logic: new recipes `region-split` (cut a region in two at a bar and beat, and name the second part), `regions-join` and `region-repeat`.
- Logic: `hide-tracks` works again once Logic's Track menu has been opened (the row then has another name).

## 0.3.116 (2026-12-25)

- Logic: new recipes `track-stack` and `flatten-stack` (put tracks into a stack, take it apart), `hide-tracks` and `unhide-tracks`, and `bounce-in-place`
  (a track to audio inside the project, on a new track or in its place).
- Logic: renaming a track works again after several tracks were selected together (Logic's menu kept saying "Rename 2 Tracks").
- Logic: a track is found by its number also when a stack above it is folded or tracks are hidden.
- A menu row can be given in two forms, with # for a number: `"Track > Delete Track|Delete # Tracks"`.

## 0.3.115 (2026-12-25)

- Logic: `plug-ins "song" Bass save-preset Compressor "My name"` keeps a plug-in's settings as a preset of your own, and `preset` loads it on any track. A preset
  of that name is left alone unless you add `replace`. New recipe `plug-in-preset-save`.
- Logic: `plug-in-preset` works again when the window's power button shows as a plain button.

## 0.3.114 (2026-12-25)

- Logic: `strip-send` lands on the knob's nearest place every time (0 gives 0.0, not 0.2) in about a second instead of two.
- Logic: `strip-volume-db` and `strip-send` take -∞ (silence), and `strip-volume-db` takes the nearest place at low levels, where it used to refuse (-45).

## 0.3.113 (2026-12-25)

- Logic: new recipe `save-patch` keeps a track's whole sound as a patch under a name of your own; `load-patch` puts it on any track.
- Logic: `load-patch` works for the same patch on one track after another (before, the second track kept its old sound and the recipe stopped).
  It takes 4 to 10 seconds instead of 11 to 15.
- Logic: `export-selection-midi` closes its panel when you answer Cancel about a file of the same name.
- `pick` can select the row beside the one named (`"beside": true`), and looks at the rows on screen first in a long sorted list.

## 0.3.112 (2026-12-25)

- Logic: `automate` also writes a send's level: `automate "song" Bass "send 1" 1=-20 5=-6`. Volume and pan are read back from the track's header now, like
  a plug-in's setting.

## 0.3.111 (2026-12-25)

- Logic: `automate` on a plug-in's setting is four times as fast: three points took 20 seconds instead of 90, part of it because Logic was fresh. It opens the plug-in
  once for each point and reads the points back from the track's header. New recipes `automate-plug-in`, `plug-in-touch` and `automation-read`.
- Logic: new command `wear` says how worn a long-running Logic is and when a restart is due. Logic keeps everything it draws a plug-in's settings
  with; after a day of that it gets slow and crashes.
- `automate` and `plug-ins` say why something stopped, not only that it did.

## 0.3.110 (2026-12-25)

- `checks/recipes.py` runs again: 0.3.109 went out with a typing error in it. The tool and the recipes are the same.

## 0.3.109 (2026-12-25)

- **An open Library no longer hangs Logic.** Of a list with more than 500 rows only the rows on screen are read, and the answer says so. A look at the
  whole window with the Library open takes half a second; before, Logic could answer nothing for minutes.
- `pick` goes through such a long list by itself, page by page; with `"sorted": true` it halves a list sorted by name. A name that stands in two rows is
  refused as before.
- Logic: `load-patch` sorts the Library by name and takes 11 to 15 seconds instead of about 40, for any patch in the list. When it fails it closes the Library.
- `ensure`: when the app is too busy to answer the press, what the control shows afterwards decides.
- `if_it_fails` may also press or close in the project's own window.
- Logic: four new shared blocks, `select-track-named`, `show-track-panel`, `type-track-name` and `plug-in-added`; `record-track` now runs `record`, and `record` and
  `move-region` run `go-to-bar`.

## 0.3.108 (2026-12-24)

- Recipes can be made of recipes, to any depth: `"do": "run"` runs another recipe whole, `"do": "each"` repeats steps over a list, and lists may
  hold lists. The whole tree is checked before the first step. README, "Actions made of actions".
- New command `bin/hands plan RECIPE.json --arg …` prints everything a recipe would do, the recipes inside it too, without the app.
- Logic: new recipes `plug-in-with-settings` (add a plug-in and make all its settings) and `plug-in-chains` (the same for several tracks and
  plug-ins in one go: two tracks, three plug-ins and six settings took 73 seconds).
- Logic: `plug-in-switch` takes `to` instead of `state`, like the other three recipes for a plug-in's settings. **If you run it yourself, change the argument.**

## 0.3.107 (2026-12-24)

- Logic: new command `automate` writes automation without playing, for volume, pan or a plug-in's setting, and reads it back:
  `automate "song" Bass volume 1=-12 5=0`, `automate "song" Bass "Compressor: Threshold" 1=-30 5=-10`. A plug-in's point takes 10 to 20 seconds.
  New recipes `automation-show`, `automation-point` and `automation-hide`.

## 0.3.106 (2026-12-24)

- Logic: new recipe `aux-track` gives an aux strip a track of its own, so that `rename-track` can name it and it can be automated.
- `choose-path` with `"own_menu": true` chooses from the menu a right-click shows.

## 0.3.105 (2026-12-24)

- Logic: `plug-ins … add "Dynamics > Limiter > Stereo" before Compressor` puts a plug-in between others, and `add-midi Arpeggiator` puts one before the
  instrument. New recipes `insert-plug-in` and `add-midi-plug-in`. Slots that the Mixer is too low to show are named as such.
- Finds can say `above`, next to `below`.
- `choose-path` finds a menu that opens beside its button, never leaves one open that it did not find at first, and takes a row that has " > " in its own name.
- Corrected: the sound goes down the strip, not up.

## 0.3.104 (2026-12-24)

- Logic: `plug-ins` also loads a plug-in's preset and chooses what its side chain listens to: `plug-ins "song" Bass preset Compressor "02 Keyboards > Piano"`,
  `plug-ins "song" Bass side-chain Compressor "Inst > Drums (Inst 2)"`. New recipes `plug-in-preset` and `plug-in-side-chain`.
- `choose-path` finds the menu of a button that was still moving when it was pressed (a Mixer scrolling to its strip).

## 0.3.103 (2026-12-24)

- Logic: `plug-ins` also lists a plug-in's own settings by name and sets them, any number in one go: `plug-ins "song" Bass set Compressor Threshold -20 Ratio 4`.
  New recipes `plug-in-open`, `plug-in-number`, `plug-in-choice`, `plug-in-switch`, `plug-in-either-or` and `plug-in-close`; new blocks `open-plug-in`, `close-plug-in`.
- `set` with `"by_description"`: `"within": "nearest"` takes the closest place a knob has; units are understood ("1.2 s", "3 kHz"); knobs that speak in words
  ("1/8", "Off") work too. A knob that says nothing is refused before it is moved.
- `choose-path` scrolls to its button first, reads a menu that hangs under its own button, and uses a menu that is already open.
- The label in `right_of` may carry `nth`.

## 0.3.102 (2026-12-24)

- Logic: new command `plug-ins` lists a track's plug-ins, adds one, removes one, or switches one off or on (recipes `add-plug-in`, `remove-plug-in`,
  `plug-in-bypass`).
- Logic: new recipe `track-output` sends a whole track to a bus, the main output or nowhere.
- The clean-up steps of a failed recipe (`if_it_fails`) can use the recipe's arguments, and `--record` works when they stand before the steps.

## 0.3.101 (2026-12-24)

- Logic: new recipes `remove-send`, `send-bypass`, `send-position` (pre or post fader) and `send-to-other-bus`, and the shared block `show-strip`.
- A recipe can check a tick in the menu a button opens (`"in_menu"`).

## 0.3.100 (2026-12-24)

- Reference pages on Live's orchestral sounds, on packs, and on starting Logic are rewritten by subject, with the measurements as tables.

## 0.3.99 (2026-12-24)

- Shared blocks can use other blocks. A change deep inside still makes every recipe above it unproven, and a loop is refused.

## 0.3.98 (2026-12-24)

- Logic: `add-send` works for all 256 buses, for a bus that is already in use, and on a second track once any track has a send. Before, it
  only worked for the first send in a project, to one of the first buses.

## 0.3.97 (2026-12-24)

- Recipes can share blocks of steps (`"do": "use"`), kept once per app in `blocks/`. A changed block makes every recipe that uses it
  unproven until it is run again. `bin/hands steps RECIPE.json` prints a recipe in full.
- Logic: blocks `select-track`, `select-region`, `show-mixer` and `show-regions`; 29 recipes use them, each run again on Logic 13.0.1.

## 0.3.96 (2026-12-24)

- Logic: new command `markers`: lists a project's markers, goes to one by its name, or deletes it. It uses three new recipes, `read-markers`,
  `go-to-marker-number` and `delete-marker`.
- Logic: the reference page on live MIDI is rewritten, with the volume curves as a table.

## 0.3.95 (2026-12-24)

- Logic: new recipes `duplicate-track` (a second track with the same sound and mixer settings) and `main-fade-out`.
- Live: the reference page on the script is rewritten by subject.

## 0.3.94 (2026-12-24)

- Logic: new recipe `overlapping-takes`: a second take over an old one goes to a track of its own, into a take folder, or merges.
- A menu row whose name stands twice in its menu can be named by the heading above it: "… > Cycle Off: Merge".
- Live: the reference page on rendering is rewritten by subject.

## 0.3.93 (2026-12-24)

- Logic: new recipes `delete-automation` (all automation of one track, one undo step) and `count-in-length`.
- Recipes can check that a menu row is `ticked` or `unticked`, beside `enabled` and `greyed`.
- Live: the reference page on sets, settings and the set file is rewritten by subject.

## 0.3.92 (2026-12-24)

- README: the same five tasks in Live measured with AbleHands and by screenshots and clicks.

## 0.3.91 (2026-12-24)

- Live: a volume, pan, send, knob or device switch set by the script while Live is stopped now holds when the control has
  automation; it used to fall back as soon as the playhead moved. `where` with `reenable` gives the automation back. Answers for
  volume, pan and macros say `automated`, and the `automated` question lists sends too. Script version 54: run `reload`.
- Logic: new recipe `add-send`, a send from a track to a bus.
- Logic: `strip-automation` says what happens to a single automation point: a value set while automation is off replaces it.

## 0.3.90 (2026-12-24)

- Logic: new recipe `strip-automation`, a track's automation on or off. On a track with automation a fader or pan set by recipe
  went back as soon as the playhead moved, although the recipe had succeeded; with automation off it holds.

## 0.3.89 (2026-12-24)

- Live: a slot number a track does not have is answered with the slots it has, for every question, not with a Python error.
  `clip` with `delete` says in `deleted` whether there was a clip. Script version 52.
- Logic: `record-track` and `record` stop when Cycle is on, before anything is recorded: the take would be folded into the cycle.
- Logic learnings: a second take merges into the old region unless Replace is on; Solo and Count In do no harm.

## 0.3.88 (2026-12-24)

- `collect` and `loop-take` (Live) and `qualify` (Logic) start again: the move in 0.3.87 left them looking for `busy.py` in the
  wrong folder. `checks/units.py` now tests that every script finds the files it names by place.

## 0.3.87 (2026-12-24)

- Every app folder has the same shape: its notes on top, and `commands/`, `recipes/`, `examples/`, `reference/` and `tools/` below,
  as far as the app has them. The scripts that lay loose moved into `commands/`: `apps/ableton/render` is now
  `apps/ableton/commands/render`. If you have scripts that call them, change the paths.

## 0.3.86 (2026-12-24)

- The app folders moved one folder down, into `apps/`: `apps/ableton`, `apps/logic`, `apps/textedit`, `apps/whatsapp`.
  A command that was `ableton/render` is now `apps/ableton/render`. If you have scripts that call the old paths, change them.
  Your own recipe copies and seat plan in `~/Library/Application Support/AbleHands` stay where they are.
- Live: `take` sets the loop, punch in and out and record quantization aside while it records, and puts them back. Each of them
  doubled, dropped or moved notes. The answer names them in `set_aside`. Script version 51: `apps/ableton/live-setup` installs it.
- Logic: recording with Cycle on folds the notes into the cycle; the learnings say so.

## 0.3.85 (2026-12-24)

- The notes are laid out anew, each fact in one place. Every app has `ABILITIES.md` (what can be done, written by `checks/abilities.py`
  from the recipes, commands and Live's script themselves), `LEARNINGS.md` (what is true about the app, by subject) and a much
  shorter `SKILL.md` (how to work). `reference/` keeps the longer measurements. The `abilities.html` pages of 0.3.84 are gone.
- Outdated notes were dropped, among them those on the exceptions to look-only that were removed on 2026-12-22.
- Each question to Live's script is now described in full beside its code. The code is unchanged.

## 0.3.84 (2026-12-24)

- A page for each app, `abilities.html` in its folder: what it can do, where it stops and what was learned. `checks/abilities.py`
  writes them from `abilities.json` and the recipes, and fails when a recipe, command or question to Live's script is missing.

## 0.3.83 (2026-12-24)

- With Python 3.13 or newer, `render` (Live and Logic, from 0.3.80) and `export` (0.3.82) stopped with an error after the file was made: the check for
  a silent file used a module that Python no longer has. It is now plain Python, and reads only up to the first sound.

## 0.3.82 (2026-12-24)

- `ableton/export` says `"all_silent": true` when the file holds no sound, and names the solo or mute that is probably behind it.
  It used to say only that it was done.
- Tried and right with a solo, a mute or the loop left on: `ableton/bounce-track`, and Logic's `export-tracks` (it ignores them all).

## 0.3.81 (2026-12-24)

- **`logic/render` said it was done over a silent file** when Stereo Out was muted. With a solo on, or the control bar's Solo, it stopped halfway
  with the old passage cleared and extra tracks left. It now looks first and refuses, naming what to switch off. A file with no sound is an error.
- A muted seat no longer stops `render` and `seat-import`; `render` names it as not heard.
- A find for a Logic region also matches it when Logic calls it "NAME, muted", as it already did for tracks.

## 0.3.80 (2026-12-24)

The script inside Live is now version 50: run `ableton/live-setup` once.

- **`ableton/render` said "done" over a silent file** when a solo was on anywhere in the set, when the track "Mix" was muted, or, recorded, when
  the Arrangement loop was on. These are now taken off for the render and put back afterwards, also when it is stopped; `"set_aside"` names them.
- `render` answers `"all_silent": true` when the file holds no sound.
- The `solo` ask also knows return tracks: a solo there silences every other track too.

## 0.3.79 (2026-12-24)

- **With several documents open, a menu row could act on the wrong one.** Menu rows act on the app's main window; `--project` only had
  to match some window. In TextEdit, a command for one file converted the other. A `menu` step or command is now refused while
  another document's window is the main one, and says to raise the right window first.
- Tried and right: `ableton/collect` with Live minimized.

## 0.3.78 (2026-12-24)

What hides regions in Logic, and what went wrong then.

- **`clear-regions` deleted the selected track in a project that had no regions.** Logic's Edit > Delete does that when no region is
  selected. It is now pressed only once a region is selected. (`render` ran it only with regions there.)
- `clear-regions` said every region was gone while those on hidden tracks stayed and still sounded. It now refuses and says so.
- With the Live Loops grid showing, `render` and `seat-import` saw no regions. Lanes are now found by name (`logic/tools/lanes.py`).
- The step added in 0.3.77 could turn automation on when the lanes were missing for another reason. It now looks at the track
  headers, and when there is no room for the lanes it says what to close.

## 0.3.77 (2026-12-24)

Logic projects with track automation.

- With automation showing, Logic lists no regions: recipes could not find them, and `logic/render` would have imported on top of
  regions it did not see. New recipe `show-regions`; the nine region recipes, `render` and `seat-import` do the same first.
- `move-region` said "done" while Logic was asking whether to move the automation too. It answers Don’t Move.
- `clear-regions` and `delete-region` stopped at Logic's question about erasing automation. They answer Don’t Erase.

## 0.3.76 (2026-12-24)

The script inside Live is now version 49: run `ableton/live-setup` once.

- `logic/tools/notes2mid.py` refuses notes that do not fit in a MIDI file: channel 17 became channel 1, a pitch of 200 broke the file.
  `logic/render` looks at the notes before it clears the project.
- `ableton/render`: a move of the knob `"Track Volume"` moves the track's own fader, on any track, recorded or with `--fast`.
  The `macro` and `knobs` asks take that name too. The fader's values in dB are in `ableton/reference/rendering.md`.
- `ableton/render` stopped halfway no longer leaves its half recording in the set and in the project folder.
- `live-sound --find` and loading by name also look among Live's drum kits.
- `ableton/loop-take` checks its options before it writes a clip: a knob that is not there used to leave a clip behind, and
  `--bar 0` ended in an error from Python.

## 0.3.75 (2026-12-24)

Ableton Live's scripts given wrong values on purpose. The script inside Live is now version 47: run `ableton/live-setup` once.

- `ableton/bounce-track` works on seats. Live bounces no track whose monitoring is In, as every seat's is, and said so in an alert
  that silenced the script; the command waited for minutes. The copy it bounces is now on Auto, and an alert is read, closed and reported.
- Text in place of true or false: `"on": "off"` switched mute, solo, the metronome or recording **on**. It now does what it says,
  and other words are refused.
- Refused before anything changes: a slot below 0 (it took the last one), a clip of no length (in the Arrangement Live keeps it
  for good, and the track was silent afterwards), an empty track name, a pan or send out of range, `times` below 1, a locator before beat 0,
  a seat without its port or channel (its track was made first). A missing argument is named.
- `render` looks at all notes before it touches the set. A bad one used to stop it halfway.
- `render`, `export`, `bounce-track`, `read-notes`, `live-save-as` check before the work that the file can be written.
  `export` refuses a file ending that is not the type's (`o.wav` with `--type FLAC`).
- `live-open --new ""` made a set called ".als". `live-seats --port NAME` without a file took the name for the file.
- Files that are missing or hold no JSON are answered in one line.

## 0.3.74 (2026-12-24)

Recipes given wrong values on purpose.

- `move-region` no longer cuts and pastes: it uses Logic's own Edit > Move rows. Cut and Paste **replaced whatever was on the
  clipboard**, which the recipe did not say, and Logic crashed once when something asked it for the cut region. A bar the
  project does not have now stops it with the region still in place.
- `delete-tracks` took tracks from the middle of a project: its check that the run ends at the last track could never fail.
- `new-alternative` with a name already taken said "done" while Logic's panel stood open and greyed the menus for everything
  after it. It now says so and closes the panel. New argument `changes` (`Save`, `Don’t Save`, `Cancel`) for the
  question Logic asks when the present alternative has unsaved changes; without an answer it got stuck there.
- A value a control does not take is put back: a volume of 99 dB, a tempo of 5000 or bar 0 used to leave the control at its limit.
- Refused before the first step: a word where a number belongs, an on/off argument that is neither, `from_bar` after `to_bar`,
  a row that only opens a window (`time-signature` with `Custom…` said "done" and changed nothing), and `/` or `:` in
  the name of a file (Logic wrote `a:b.wav` for `a/b`).
- A menu row that is greyed because a window waits for an answer: the message names that window.
- Recipes can compare arguments (`"check": ["from_bar < to_bar"]`), and `"if_it_fails"` may close a window it names.

## 0.3.73 (2026-12-24)

- A recipe that fails closes the panel it had opened (`"if_it_fails"` in the recipe): `import-midi`, `bounce`,
  `export-tracks`, `export-selection-midi`, `read-audio-settings`, `mmc-listen`, `sync-mode`. A file that was not there left
  Logic's Import panel open, and everything after it was refused. A panel somebody else had open is left alone.
- `articulation-set` and `articulation-remote` check that track number and name belong together. With a wrong number they
  could change the track with that number: the Inspector went on showing the track before for a moment.
- Tried and right: Logic minimized and hidden (recipes that need Logic in front bring a minimized window back), and Live's
  `bounce-track` and `stems` with Live minimized and hidden.

## 0.3.72 (2026-12-24)

- `ableton/export` with Live minimized: it exported, waited over a minute, then said there was no file and left it in the
  project folder. A minimized Live calls its set's window a dialog; the window is now known by its file. `live-audio`,
  `live-setup` and `live-recover` had the same mistake.
- `live-audio` puts the app that was in front back after a change, as `live-setup` does.
- Tried and right with Live's window small, minimized, hidden and in full screen: `export`, `live-audio`, `audio-to-notes`.

## 0.3.71 (2026-12-24)

- Logic in full screen: the recipes work while its desktop is on screen. From another desktop macOS shows no window
  of it at all, and the message now says so. Three recipes that open the settings refuse in full screen
  (`"not_full_screen": true` in a recipe): the Mac went to another desktop halfway and the settings stayed open.
- A recipe step whose control is not there yet looks again for up to 1.5 s before it fails, and a field that does not
  take a value yet is given the same. An app draws its panes anew when one opens or the window changes size.
- `delete-tracks` and `delete-track` answer Logic's question about regions on the tracks with Cancel and stop, saying why.
  The question used to stay open and block everything after it.
- Live: `live-ready --fix` stops when somebody else is using Live and there is something to make. `live-setup` puts
  the app that was in front back after it needed Live there.

## 0.3.70 (2026-12-24)

- Logic in a small window: a toolbar hides the buttons that do not fit, and most recipes then found "0 controls".
  The message now says that the button may be hidden and that a wider window brings it back.
- The recipes that need Logic's main window name it by "- Tracks", so an open list or Mixer window of the
  same project no longer stops them. The region recipes make it the main window first: the inspector went on
  showing the old selection behind a list window, and they refused.
- `name-marker` closes the Marker List it opened, and works with the List Editors open.
- The playhead recipes find the bars display when Logic shows the time display too.
- `seat-add` and `seat-ports` check that the MIDI port exists before they touch anything, and `seat-add` takes
  its new track away again when it cannot finish it.
- A find whose `in`, `holds`, `right_of` or `below` is written the wrong way is refused. It was dropped without
  a word, and the find then matched more than was meant.

## 0.3.69 (2026-12-24)

- Nine more commands stop when somebody else is using the app (`busy.py`): `ableton/export`, `live-audio`,
  `live-save`, `live-open`, `live-setup`, and `logic/live-save`, `seat-add`, `seat-import`, `seat-ports`.
  Opening a set in the middle of another program's render would have ended it, and a save would have kept
  the render's own copies of tracks in the set. `checks/units.py` holds them to it.

## 0.3.68 (2026-12-24)

- A file in an open panel that does not take the selection is reported as probably greyed, with what
  helps. It used to read "Accessibility error 0".

## 0.3.67 (2026-12-24)

- `move-region`, `import-midi` and `time-signature` refuse while Logic plays. They act at the playhead,
  which had moved on by then: a region moved to bar 5 landed almost half a beat late, and it said done.
- `choose-path` says when the row named is a submenu, and lists what is in it, as `choose` does.

## 0.3.66 (2026-12-24)

- An argument that says which control or track by number must be a whole number, checked before step 1.
  Other text was dropped without a word: `strip-send` with `send="Bus 4"` would have set the strip's
  only send, whatever its bus.

## 0.3.65 (2026-12-24)

- `choose` closes the menu when a row is not found. In Logic it could cancel an invisible copy of the
  menu and leave the real one open, and then no other menu opened until someone closed it.
- `choose` says when the name given is a submenu, and lists its rows, instead of pressing it. It also
  finds rows two submenus down (Articulation Set: Logic > Studio Strings > Studio Violins).
- `articulation-set` and `articulation-remote` work with the Inspector's Region panel open.
- `region-articulation` names Select > All by its full path; it could stop with "0 rows" or "2 rows".
- `choose` first scrolls a pop-up into sight when it is out of view in its panel (the Piano Roll's
  Articulation in a low window), and `choose-path` waits until its menu has faded: Logic ignores a
  press on the next menu before that.
- `menu` opens the menu once when a submenu has no rows yet, as after Logic has just started
  (`new-alternative`).
- A recipe that stops while the app shows a dialog now says so.

## 0.3.64 (2026-12-24)

- Live's script (46): `edit` checks the loop and the grid before it changes any note. With a bad loop
  it used to transpose the notes and then answer that it had failed, so a second try did it twice.

## 0.3.63 (2026-12-24)

After a review of the versions since 0.3.54:

- `ableton/audio-to-notes` presses a row for a clip, as `stems` does, and now puts Live's keyboard on
  it first too.
- Live's script (45): `show` with `focus` goes by way of the browser by itself, and hides a browser
  that was hidden. `stems` and `audio-to-notes` say so when the script in Live is too old for them.
- `ableton/export` takes the documented `--app` again (0.3.58 refused it).
- `busy.py take` extends a claim in one step, so nobody can slip in between.
- Only arguments called `bar` or ending in `_bar` must be whole numbers, not any name ending in "bar".

## 0.3.62 (2026-12-24)

- `ableton/stems` failed with "Separate Stems ... is greyed" when Live's keyboard was on the browser
  or, after a start, nowhere. It now sends the keyboard to the browser and back to the Session before
  pressing the row; Live stays behind. Live's script (44): `show` takes `focus`. Tried on a
  4 min 50 s song: 46 s.

## 0.3.61 (2026-12-24)

- `logic/render` checks that the notes file holds notes and that every channel has a seat before
  it clears the project's regions.

## 0.3.60 (2026-12-24)

- `run` refuses a bar that is not a whole number before the first step, so `move-region` cannot
  cut a region and then stop at the paste position.

## 0.3.59 (2026-12-24)

- Live's script (43): `clip`, `arrange` with `replace`, and `stage` read the whole ask before they
  remove or copy anything. A missing `length` or `notes` used to leave the old clips deleted.

## 0.3.58 (2026-12-24)

- The Live and Logic commands and `doctor` stop at an option they do not know, before doing
  anything. A misspelled one used to be passed over: `live-seats --lok` made the seats when it was
  meant to only look, and `render --fats` rendered in real time.

## 0.3.57 (2026-12-24)

- `run` asks for every `--arg` a recipe needs before its first step. A missing one used to be
  noticed only at the step that used it, with the earlier steps done (`move-region` could leave a
  region cut). `checks/recipes.py` now holds each recipe's `needs` to what its steps use.

## 0.3.56 (2026-12-23)

- The Logic guide's recipe table now names every Logic recipe (19 were missing).

## 0.3.55 (2026-12-23)

- `run` refuses an `--arg` the recipe never uses, before any step. It used to pass it over, so
  `has-region --arg region=X` looked as if it had checked the name.
- `move-region` checks that the target track is there under the given name before it cuts. A wrong
  name used to leave the region cut.
- `import-midi` waits for a folder's rows to arrive before opening the next one.

## 0.3.54 (2026-12-23)

- Two callers taking over a stale "who is using Live or Logic" claim at the same moment could both
  get it. Taking and releasing a claim now happens under a file lock.
- New `checks/units.py`, run on each push: compiles every Python script and tests the parts that
  need no app (pedal in renders, note reading, the claims).

## 0.3.53 (2026-12-23)

- Logic with Cycle on renames "Go to Beginning" to "Go to Left Locator": `go-to-bar`, `move-region`,
  `record` and `record-track` find it either way (they then start from the left locator).
- `name-marker`, `go-to-marker`, `undo` and `redo` work on a project that has alternatives, whose
  window title carries the alternative's name.

## 0.3.52 (2026-12-23)

- Reference: thirteen asks of the Live script that were not listed, and the recipe `go-to-bar`.

## 0.3.51 (2026-12-23)

- `ableton/bounce-track`: one track as an audio file by Live's Bounce Track in Place, leaving the set
  as it was.
- `ableton/collect`: Collect All and Save.

## 0.3.50 (2026-12-23)

- `ableton/stems`: split a recording into stems with Live's own separation.

## 0.3.49 (2026-12-23)

- Nor on one without the control script.

## 0.3.48 (2026-12-23)

- `doctor` no longer stops on a bundle that has the built tool but not its source.

## 0.3.47 (2026-12-23)

- `ableton/read-notes`: the Arrangement's notes per seat, so edits made in Live can come back. A
  render now leaves the Arrangement holding the passage from beat 0.
- `ableton/live-seats` makes the seats' further tracks ("short", "quartet") itself.
- `ableton/sounds-ready`: wait until freshly loaded sounds sound (silently).
- `ableton/live-save-as`: the open set, also a never-saved one, at a path of your choosing.
- `ableton/live-port`: read or turn on a MIDI port's Track switch.
- `logic/qualify`: prove the recipes on a new Logic version on a throwaway project.

## 0.3.46 (2026-12-23)

- `doctor` also checks the open Live set: saved, and each seat of the plan present, sounding and
  listening, with what to do. `doctor --json` gives the same for another program to show.

## 0.3.45 (2026-12-23)

- `ableton/live-audio` also reports the output and input device, and `--output TEXT` picks one.
  For Logic, the recipe `read-audio-settings` already reports the output device.

## 0.3.44 (2026-12-23)

- `ableton/render` hears the sustain pedal (controller 64, or "pedal" in the notes file).

## 0.3.43 (2026-12-23)

- `busy.py`: a claim on Live or Logic that other programs can read and write. The renders,
  `live-seats`, `audio-to-notes` and `loop-take` hold it while they run and refuse when it is taken.

## 0.3.42 (2026-12-23)

- `ableton/loop-take --quantize BEATS` tightens the take's timing before looping it.

## 0.3.41 (2026-12-23)

- A muted or soloed Logic track is still found by its name (Logic adds ", mute" to it), so renaming
  and region recipes work on it.
- "0"/"1" and "off"/"on" mean the same, and `ensure` presses nothing when the wanted state is one the
  control can never show (before, it pressed the button and so flipped it).

## 0.3.40 (2026-12-23)

- `ableton/loop-take`: what was just recorded on one track becomes a loop on another, with a knob
  turned, and optionally an audio file of it.

## 0.3.39 (2026-12-23)

- Logic: `new-alternative` keeps a version of the project before changes; `cycle-selection`
  loops the selected regions.

## 0.3.38 (2026-12-23)

- Logic: `flashback-capture` is proven (a port made only seconds earlier was why it failed
  before); `key-signature` sets the project's key.

## 0.3.37 (2026-12-23)

- Logic: `export-selection-midi` saves the selected regions as a MIDI file and
  `logic/tools/mid2notes.py` prints its notes: a way to read notes out of Logic.
- Logic: `import-midi` no longer depends on which folder the panel opens in (`{{home_folder}}` is a
  new recipe word for the home folder's name).

## 0.3.36 (2026-12-23)

- `audio-to-notes --kind drums` leaves out Live's velocity-1 placeholder notes. Harmony and drums
  tried; see the script's help for how good they were.

## 0.3.35 (2026-12-23)

- Live: `ableton/audio-to-notes` turns an audio file into notes (melody, harmony or drums) with
  Live's own conversion. Tried: melody.

## 0.3.34 (2026-12-23)

- Live: `ableton/render` records 3 s of silence before the music and cuts it off again. On a busy
  Mac the first 1 to 2 seconds after Live started playing could be missing from the file.
- Live: `scenes` keeps what is playing as a new scene; `notes` shows which notes have a chance of
  playing (script version 41).

## 0.3.33 (2026-12-23)

- Logic: `read-list` reads the Tempo, Signature, Marker and Event lists; `solo-mode` and
  `replace-mode`.

## 0.3.32 (2026-12-23)

- Live: `where` also sets punch in and out and Arrangement overdub and re-enables overridden
  automation; `macro` recalls a rack's stored variation; `zoom` (effect not looked at) (script
  version 40).
- Docs: recipes and asks that were not listed.

## 0.3.31 (2026-12-23)

- Live: `ableton/render` no longer leaves a take behind: after copying the result it remakes the
  "Render" track and moves the recorded file to the Trash (script version 39). Before, every
  render added a recording to the set's project folder.

## 0.3.30 (2026-12-23)

- Logic: `metronome` and `count-in` recipes; `logic/render` turns the metronome off before bouncing.
- Checked: the Intel half of `./build --ship` runs under Rosetta on this Mac; editing a Live clip
  keeps each note's probability, velocity spread and release velocity.

## 0.3.29 (2026-12-23)

- Live: `show` opens a clip in the clip editor; `edit` doubles a clip's loop or crops a clip to
  it; `load` can list what each track costs (script version 38).

## 0.3.28 (2026-12-23)

- `./build --ship DIR` builds `hands` and `midi-sources` for another Mac (Apple silicon and Intel,
  macOS 14.0 and later; compiled, not yet run on another Mac).

## 0.3.27 (2026-12-23)

- Live: `clipset` reads and sets a Session clip's colour, launch mode and quantization, legato,
  mute, loop, velocity amount and groove, or a track's colour (script version 37).
- Checked: `region-articulation`; keys are refused with a password field focused or the keyboard
  elsewhere; a value a pop-up does not offer leaves no menu open.

## 0.3.26 (2026-12-23)

- Logic: `region-quantize`, `region-transpose` and `region-loop` work when the Region inspector
  is closed or when both Transpose fields show.
- A menu that does not open (another still fading) is pressed once more.

## 0.3.25 (2026-12-23)

- Live: `where` also reads and sets the launch grid, record quantization, scale and swing;
  `clip` removes one Arrangement clip (script version 36).

## 0.3.24 (2026-12-23)

- Logic: `undo`, `redo` and `go-to-marker` recipes.

## 0.3.23 (2026-12-23)

- Logic: a `rename-region` recipe.

## 0.3.22 (2026-12-23)

- Logic: a pop-up whose menu Accessibility cannot see (MIDI In Channel) is now chosen from the
  menu the ordinary press opens. Before, choosing any channel failed when the track was on 1.

## 0.3.21 (2026-12-23)

- Recipes can send keystrokes (`type`, `key`), aimed and checked: only to the app, only into the
  named field, never passwords, never a Return that sends or answers a dialog.
- Logic: a `name-marker` recipe.

## 0.3.20 (2026-12-23)

- Live: a `warp` ask pins a recording to the grid from the times where its beats fall (script
  version 35).

## 0.3.19 (2026-12-23)

- Logic: `notes2mid.py` writes named markers; opening the file as a new project brings them in.

## 0.3.18 (2026-12-23)

- Logic: recipes to quantize, transpose (by octaves), loop and mute one region.
- The tool finds the menu of a narrow pop-up, and `choose` can read a pop-up's value from its
  name (`"shows": "name"`).

## 0.3.17 (2026-12-23)

- Logic: an `export-tracks` recipe writes every track that has regions to its own WAVE file in a
  new folder.

## 0.3.16 (2026-12-23)

- Live: a `place` ask copies a Session clip into the Arrangement, automation included (which then
  stays on the track; it has to be asked for).
- Fixed: `play` with a beat started from the old start, not the beat (script version 34).

## 0.3.15 (2026-12-23)

- Live: an `automate` ask writes, reads and clears a control's changes over a Session clip
  (script version 32).

## 0.3.14 (2026-12-23)

- Live: a `params` ask reads and sets any control of any device, also by the value Live shows
  ("2.5 s", "1.2 kHz", "Bell") (script version 31).

## 0.3.13 (2026-12-23)

- Live: a `take` ask records what is played into a MIDI track and gives back the notes with their
  Arrangement beats (script version 30).

## 0.3.12 (2026-12-23)

- Measured: no drift in a five-minute 44.1 kHz recording played in a 48 kHz set; how late each
  seat's sound starts (`ableton/reference/rendering.md`).

## 0.3.11 (2026-12-23)

- Measured: an unwarped audio file at beat 0 and seat notes placed by real time line up (within
  0.4 ms over 8 s).

## 0.3.10 (2026-12-23)

- The script in Live (version 29): `audio` puts an audio file into a Session slot or the
  Arrangement, lists a track's audio clips and removes them. Tried with a test tone on a
  temporary track.

## 0.3.9 (2026-12-23)

- The script in Live (version 28, in the 0.3.8 commit): `insert` and `remove` Live's own devices;
  `route` reads and sets a track's input and output. Tried on temporary tracks, with sound routed
  from one into another. 0.3.9 adds the write-up and the version number.

## 0.3.7 (2026-12-23)

- The script in Live (version 27): `notes` reads a track's MIDI clips; `edit` quantizes,
  transposes, scales velocity, renames or re-loops one clip. Each tried on a temporary track.
- Learned: Capture with Live stopped changes the set's tempo.

## 0.3.6 (2026-12-23)

- The script in Live (version 26): `scenes` (list, add, fire, remove), `new` (MIDI, audio or return
  track); `delete` also removes return tracks. Each tried in the running Live.
- Tried: a set file edited outside Live opens (name, fader, tempo); tempo needs its envelope edited too.

## 0.3.5 (2026-12-23)

- `ableton/set-info`: reads a set file without Live (tracks, sounds, MIDI inputs, faders, clips,
  automation, locators; `--notes` gives the Arrangement's notes for `ableton/render`).

## 0.3.4 (2026-12-23)

- `ableton/live-recover`: says whether Live is asking to recover a set after a crash, and answers
  it (learned from five forced quits: No is dependable, Yes is not).
- `ableton/live-audio`: reads Live's sample rate, buffer size and latency; `--buffer N` sets the buffer.
- `ableton/export` takes `--rate`, `--bits`, `--type WAV|AIFF|FLAC`, `--mono`, `--normalize`.
- `hands read` prints a control's whole value (it stopped at 40 characters).

## 0.3.3 (2026-12-23)

- The script in Live (version 25): `sends` (a track's sends by return name), `bypass` (a device on
  or off), `rename` and `duplicate` for tracks. Each tried in the running Live and put back.

## 0.3.2 (2026-12-23)

More of Live by script, with no clicks.

- The script in Live (version 24) has asks for the transport and the window: `where` (playhead, loop,
  time signature, metronome), `play` from a beat, `marks` (named locators: add, remove, go), `solo`,
  `arm`, `show` (select a track, show or hide a view), `launch` (Session clips), `capture` (Capture
  MIDI), `undo`, `redo`, `load` (audio engine load), and `clip` with `delete`. Each was tried in the
  running Live; `ableton/reference/script.md` has the table and what was learned.
- A whole fast export with seat files passed in all seven of Live's languages.
- Measured: Live hears a new source on a named port after 1.6 to 1.7 s; senders wait 2 s.
- Logic: 28 of the 30 recipes that find the control bar by identifier were run live and passed;
  `flashback-capture` now ends in a check and is still unproven (three runs, no region).

## 0.3.1 (2026-12-22)

- `ableton/export` knows the switch words of all seven languages Live offers (read from the dialog in each);
  `live-setup --reload` picks the pop-up's first row by position, not by the word "None".
- Logic: 57 control bar finds in 30 recipes carry the button's identifier (the Stop button stays by
  name: its label says whether Logic plays). Each of the nine buttons was read by its new find.
- TextEdit: `save-new-document` and `close-saving`; `new-document` also starts from TextEdit's Open window.
- Written down: text set through Accessibility is not a change for TextEdit; the app's style and knob asks
  reach Live while it plays; zero MIDI time stamps are not a fixed rule in Live.

## 0.3.0 (2026-12-22)

Less tied to one language, one set and one app.

- A menu row can be named by its shortcut: `hands menu "key:⇧⌘R"`, `"row": "key:⌘N"`. The row is
  pressed through Accessibility; no key is sent. `hands menus` shows each row's full shortcut.
- App versions are compared by release number alone: a build stamp in brackets (Live's
  "12.4.17 (2026-11-19_…)") is left out.
- `"do": "close"` takes `"may_ask": true` for a window whose app may first ask about changes.
- `ableton/export` and `ableton/live-setup` find Live's controls by identifier and open their
  dialogs by shortcut. Proven with Live in German. `export` finds its file when the save panel
  points at another project's folder. `render` works in a set that has MIDI tracks without an instrument.
- New folder `textedit/`: five proven recipes on an app every Mac has, as a starter and a pattern.
- Learned and written down: one MIDI note with time stamp 0 makes Live ignore that sender from
  then on; in Logic only the control bar has identifiers.

## 0.2.0 (2026-12-22)

Made for people sending recipes and verifications back.

- A recipe lists every app version it was proven on (`"verified": [{"app", "macos", "date"}]`)
  and runs on any of them. The older `"verified_on"` is still read.
- `hands run … --record` writes this app version into the recipe after a run that got through.
- `hands run … --report FILE` writes what each step found, to attach to a pull request.
- `hands find-for PATH` prints a find that names exactly one control.
- Your own copy of a recipe, in `~/Library/Application Support/AbleHands/recipes/APP/`, is used
  in place of the shipped one and survives updates. `./doctor` lists such copies.
- `CONTRIBUTING.md` and a pull request template.

## 0.1.1 (2026-12-22)

- An unsigned build now carries the tool's own name (`ablehands.hands`), not the name of a
  temporary file.
- Finds by identifier were run on a real window (Ableton Live): a control whose label differs
  from the recipe's is found by its identifier, and the difference is said and logged.
- The Ableton skill says that Live gives its controls identifiers and to prefer them.

## 0.1.0 (2026-12-22)

The first numbered version: the state in which the tool was packaged as a Claude Code plugin.

- The tool (`bin/hands`): looking, finding one control by kind and name or by identifier,
  acting under the guards, recipes that end in a check and carry a risk (`reads`, `changes`,
  `final`); a final recipe needs `--allow-final`.
- Ableton Live 12.4.17: a control script inside Live, set-up, seat plans, rendering in real time
  and through Live's own export, sounds and playing styles while playing.
- Logic Pro 13.0.1: 43 recipes and the scripts that chain them.
- WhatsApp: three recipes.
- For other Macs: `./doctor`, `./build --if-needed`, a neutral seat plan to start from, skills
  split into a short core and reference files, and a check of every recipe's form on each push.

Not proven anywhere but on one Mac. Recipes say which app version they were proven on and refuse
to run on another without `--first-run`.
