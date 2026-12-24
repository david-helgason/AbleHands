# Logic Pro: What Logic does that will trip you, and what is still open

Part of the Logic Pro skill (`../SKILL.md`). Paths are as in that file.

## What Logic does that will trip you

**Finding things**
- Mixer strips are found by the name field they hold (`holds`), not their own description.
- A strip scrolled out of sight ignores presses and shows its plug-in slots as "audio plug-in".
  Select a strip (Logic scrolls to it) before reading or pressing its slots. The tool does this for
  plain presses on a strip.
- Labels and their fields: use `right_of` (same row) or `below` (label above the field).
- Two Groups are called "Piano Roll"; the one holding CheckBox "Collapse Mode" has the editor's menus.
- An unnamed control is found with `"name": ""`. Several alike (send knobs, locator fields): `"nth"`
  picks by place on screen, top to bottom, then left to right.
- The cycle range is only readable with the transport display in Custom mode (`cycle` recipe sets it).
  Custom mode pushes Metronome and Count In off the control bar.
- The Library (Browser) pane, while open, lists about 2,000 patches and makes every find take half
  a minute. Close it (`close-library`; `load-patch` now does so itself). For a sound, prefer the
  strip's own setting menu (`load-setting`, about a second).
- Panes rebuild for a moment when another pane opens or closes: put a `wait` before the next find.
- **Identifiers: only the control bar has them** (surveyed 2026-12-22 on the orchestra project
  with Mixer and Inspector open: 23 of 1,283 controls). The 21 control bar buttons are
  `controlBar/libraryButton`, `…/inspectorButton`, `…/mixerButton`, `…/playButton`,
  `…/recordButton`, `…/stopButton`, `…/cycleButton`, `…/captureRecordingButton`,
  `…/metronomeButton`, `…/countInButton`, `…/soloButton`, `…/replaceButton`, `…/tunerButton`, …
  Nothing in the Mixer, the Inspector, the track headers or the Library has one, and menu rows
  have none that mean anything. So Logic recipes stay tied to English names; the shortcut form
  of a menu row (`"row": "key:⌘S"`) is the one language-proof handle besides the control bar.
  The recipes' control bar finds carry the identifier since 0.3.1 (57 finds in 30 recipes; each
  of the nine buttons read by its new find, `close-library` run; the other recipes not run again).
  The Stop button (`controlBar/stopButton`) is left by name on purpose: it is called "Stop" while
  Logic plays and "Go to Beginning" when it does not, and recipes use that to tell the two apart.
  The finds still name their place as Toolbar "Control Bar", an English name.
- `load-patch` picks a row of the Library by its exact name as listed ("Flute Solo", not "Flute"),
  and the row must be in the list the Library shows for the selected track.
- After the articulation settings folder was renamed (to `…/Articulation Settings/AbleHands/`)
  and Logic started again, the template's seats kept their sets and `articulation-set` picked
  other sets from the folder: Logic lists them by file name, wherever the folder is.

**Menus**
- The main Edit menu acts on whichever pane has the keyboard focus. With the Mixer open, Cut and Paste
  are greyed; with an editor open, Cut and Deselect All act on notes. Use the pane's own menu button
  (Tracks area: Group "Tracks" holding Button "Leave Folder" > MenuButton "Edit") and close editors
  before region edits.
- Menu rows are refreshed only when the menu is opened, and all read greyed with Logic in the
  background. The tool opens the menu to refresh when Logic is in front.
  After a start, File > Project Alternatives has no rows at all until File has been opened once.
- Some pop-ups (the Piano Roll's Articulation) keep a copy of their menu in the tree with size 0×0. Its
  rows can be pressed, but a cancel on it does nothing: the menu on screen is the one Logic reports at
  the pop-up's place. A menu left open keeps every other menu from opening.
- Logic's Import panel greys a file that was deleted and made again under the same name a moment before,
  so it cannot be chosen. Overwrite the file instead; the panel takes that every time.
- What acts at the playhead (paste, import, time signature) is off while Logic plays; stop it first.
  Other edits (tempo, transpose, rename, articulations, tracks) were seen to work during playback.
- A press on a menu button while the last menu is still fading (about half a second) is lost.
- File > Save never greys out. Proof of a save is the date of the project's data file (`saved_within`).

**Values**
- Never set a slider to the value it already has: the tempo field then falls to 5 bpm. The tool skips
  such sets.
- Sliders move one step per set; the tool repeats. Fader 173 = 0 dB.
- Knobs and faders whose numbers mean nothing (send knobs, faders) are set by what they say:
  `set` with `"by_description": true` searches for the place that reads the wanted dB
  (`strip-volume-db` lands exactly, `strip-send` within 1 dB; a send knob has 127 places).
- The playhead's bar and beat fields leave division and tick alone. Go to the beginning first
  (Button "Go to Beginning", which reads "Stop" when already there), then set the bar.
- Bounce dialog Start/End are four sliders each (bar, beat, division, tick); set all four.
- The metronome is rendered into bounces while it is on; `logic/render` turns it off before bouncing.

**Regions and tracks**
- The MIDI import panel opens in the folder of the last finished import, so `import-midi` goes
  to the home folder by the panel's sidebar first and opens Music > Logic from there.
- To move an imported region to an orchestra track: `move-region` (the Tracks area's own Edit > Move rows, no
  clipboard). Regions on tracks below the window's edge are still found.
- A MIDI import makes new tracks with Logic's own sounds; regions are named after the file's tracks and
  start at their first event (hence the silent controller-110 anchor at tick 0).
- Pasting a region over another deletes the earlier one unless the Tracks area's Drag mode is
  Overlap (`drag-mode` recipe).
- Imported parts of the same MIDI channel share one Mixer strip and one track name; they cannot be
  picked by strip number except the first.
- A new track is inserted below the selected track.
- Bouncing over an existing file raises a Replace question (`if_exists=Replace`).
- Closing a changed project raises the Save question (`close-project` takes `changes`).

**Sound**
- Reverb: on the seats, send 1 goes to a short room (hardly heard on a short note), send 2 to the
  long hall (a short note rings about 3 s with the send at 0 dB). `strip-send` sets either.
- Loudness: controller 7 works on every seat. Controller 11 only on the eight sampler seats.
  Controller 1 shapes nothing. Trumpet and Trombone answer velocity with tone, barely with loudness.
  Live controller 7 does not move the Mixer faders.
  Measured from renders (dB, rough): velocity 40 against 115 gives 13-19 on woodwinds, Horn,
  Tuba, Timpani, Harp; 8-18 on strings; 3 on Trumpet, 1 on Trombone. Controller 7 at 70
  against 127 gives 7-16 on all seats but the strings (the usual 40·log law says 10) and 24-31
  on the strings, which are far steeper. With nothing sent, strings sit 5-9 dB below their
  level at 127; the other seats sit at or near it. Not measured: the exact rest value, whether
  a sent value stays after the sender stops, whether it is saved.
- Articulation: only per-note articulation set in the Piano Roll is followed by playback and bounces
  (`region-articulation`). The pop-up in the instrument's own window resets on the next note, and
  key-switch notes (24 and up) inside an imported region do nothing.
- What a patch can do is on disk: `logic/tools/patch-articulations.py` lists, for every orchestral
  patch in the Logic app, its articulations (ID and name) and factory switch notes.
- A sound loaded as a channel strip setting (`load-setting`, `seat-add`) arrives with Articulation
  Set "None": its notes cannot be given a style, and `region-articulation` stops at a missing
  "Articulation" label. Fix: `logic/tools/patch-articulation-set.py "Flute Solo"` copies the set
  out of the patch into `~/Music/Audio Music Apps/Articulation Settings/AbleHands/`; **restart
  Logic** (it lists new sets only at launch); then `articulation-set` picks it on the track.
- Heard in a render: Flute, Clarinet, Horn and Tuba then play a clearly short Staccato (the
  template has their sets). Oboe and Bassoon ignore every marking: their seats load
  the one-style instruments "Oboe Solo.exs" and "Bassoon Solo.exs", while the seats that follow
  markings load a "+" instrument ("Flute Solo+.exs") that holds all styles; no "+" Oboe or
  Bassoon is installed on this Mac. Harp, Timpani and other percussion have
  no articulations.
- Live key switches also work on the Sampler seats that have a set (Flute, Clarinet, Horn, Tuba),
  proven by sound: with `articulation-remote` at octave -2, note 2 = Staccato, note 0 = Legato
  (Oboe and Bassoon have three styles in their set but one-style sounds, so nothing changes).
- Playing from outside, no clicks: `mmc-listen` turns on the project's "Listen to MMC input";
  then `logic/tools/mmc.swift play|stop` on any virtual port starts and stops Logic, also with
  Logic behind another app. Tempo: the `tempo` recipe takes 0.2 s as a command, works while
  playing and with Logic behind; whole numbers only.
- Shared tempo: recipe `sync-mode` with mode "Ableton Link" makes Logic a Link peer (3.6 s).
  Then any Link program on the network sets Logic's tempo, fractions included, and a tempo set
  in Logic reaches the others. Proven with a small test peer built on Ableton's Link
  library. That library is GPL, so neither it nor the peer is in this repository, on purpose. Not saved in the
  template. While in Link mode the `tempo` recipe's read-back can fail on a half step.
  The first time Link is switched on, macOS asks whether Logic may find devices on the local
  network; only a person at the Mac can answer that.
- The inspector's MIDI In Channel pop-up opens its menu on an ordinary press, but Accessibility
  never sees it: the menu is a window of its own, read from the picture and clicked. Its window
  has a wide clear margin through which the panel behind reads, so rows are taken from the middle.
  Clicking the control's own place closes it unchanged (a second press does not). A held press
  on top of the open menu only takes it away.
- Renaming a region: Functions > Rename Regions/Cells/Scenes opens a text field over it. The
  field has the keyboard and names "Tracks contents" as its parent, but that group does not list it
  among its children, so no find reaches it: a `key` or `type` step names the group instead.
- A pop-up shows a new choice before Logic has taken it: closing the window within a few
  milliseconds lost the choice (Octave Offset, Sync Mode). The tool now waits 0.3 s after
  every choose; if a setting still does not hold, open the window again and read it.
- `logic/seat-ports "project" PORT [--save]` points every seat at a port, keeping channels
  (15 seats in 15 s). The port must exist then; if not, the first seat fails and nothing changes.
  Logic keeps dead rows "⚠️ (port)" in the MIDI Input menu for ports it once knew.
- Bounce needs Logic in front (its menus are greyed otherwise), so a render cannot run behind.
- Is a seat sounding right now? Each mixer strip has Button "peak level meter, -14.6 dB" (no
  number = nothing since the last clear); readable with look-only on and Logic behind. The value
  is a held peak: one press on any strip's peak meter clears them all, then read again.
- A seat whose port is absent reads MIDI Input "⚠️ (port name)"; the mark goes when any program
  makes a port of that name again (matched by name, seen with three different senders).
- To hear what loudness cannot show, `logic/studies/listen.py FILE.wav` asks a listening model
  (Gemini; key from the keychain; the audio leaves this Mac). Tested: it names the playing style
  right (staccato, pizzicato, sustained) but often the wrong instrument. See `logic/studies/README.md`.
- Live articulation: key-switch notes work only when "MIDI Remote" is on in the track's articulation
  set (off as shipped). The `articulation-remote` recipe turns it on and moves the switch notes two
  octaves down, to notes 0-17, clear of every instrument's range. The orchestra template has this on
  for Trumpet, Trombone and the five string seats. Strings: 0 Sustain, 1 Tremolo, 2 Accented Sustain,
  3 Fortepiano Slow, 4 Fortepiano Fast, 5 Spiccato, 6 Staccato, 7 Pizzicato, 8 Trill Semi,
  9 Trill Whole. Brass: 0 Sustain, 1 Growl, 2-4 Expressive Medium/Long/Short, 5 Staccato,
  6 Marcato Short, 7 Fall Long, 8 Marcato Long, 9 Fall Medium, 10 Passionate, 11 Fall Short, 12 Doit,
  13 Scoop, 14 Shake. A switch stays until the next one. Switch notes inside an imported region are
  still ignored: renders use `region-articulation`.
- Recording live notes onto a seat: start the sender a few seconds first (a track listening to a
  port that does not exist cannot be armed), select the seat's Mixer strip, then `record-track`
  (it checks the track has the focus and reports "recording"), `stop`, `has-region`. Plain `record`
  sometimes recorded nothing for no reason found. Track header buttons (Record Enable, Has Focus)
  ignore presses but read true. Recorded key switches are kept as articulations and play back.
- Live key switches proven by sound on Trumpet, Trombone and all five string seats (short style
  short, sustain full length). If a switch does nothing and the switch note itself is heard as a
  low note, the seat's Octave Offset is not what you think: the editor can show -2 and still
  hold 0 after it is closed. `articulation-remote` now switches tabs after choosing and opens
  the editor a second time to read the offset back.
- Pan proven by sound: hard left leaves the right side about 11 dB down, not silent (the reverb
  returns stay in the middle).
- Live delay: `read-audio-settings` prints output device, buffer size and latency (seen: 128
  samples, 4.9 ms output). The Settings window is a dialog, so its steps need `in_dialog`.
- While bouncing, Logic shows a progress dialog titled just "Logic Pro"; the file is whole only when
  it has closed (`bounce` waits for that).

## Open questions

`logic/studies/` holds ready-to-run scripts for what is not yet known, one question each, and a
README with the ones still to explore by hand. `logic/tools/level.py FILE.wav` prints a bounce's
loudness per quarter second, the usual proof by sound.

## The Region inspector's narrow pop-ups (2026-12-23)

- Quantize and Transpose are pop-ups a few points wide. A press opens their menu; the rows are not
  in the tree under the pop-up, but Logic reports them when asked what is at its middle.
- They have no value: the name carries it ("Quantize, 1/8 Note"), and after a Transpose it is
  empty; the stepper beside it holds the number ("12 semitones").
- Logic renames a muted region "NAME, muted", also when only its track is muted or another track is on solo. A find for "NAME" matches it.
- A menu left open by a failed step keeps the next one from opening any menu ("no menu opened at
  its place"). Press one of its rows (the ticked one changes nothing).

## Named markers (2026-12-23)

- Navigate > Create Marker works at the playhead. Its name takes neither a value nor `fill` through
  Accessibility; `name-marker` types it instead. The Marker List's editor needs both "Edit Marker"
  and its own "Edit" button on, then a click in the text.
- **Opening** a MIDI file as a new project (`open -a "Logic Pro" FILE.mid`) brings its markers in
  with their names, non-English letters included, along with its tempo and tracks. **Importing**
  the same file into a project that is already open brings no markers. Logic asks first whether to
  save the project that was open, and names the new one "Untitled N".
- `tools/notes2mid.py` writes them from `"markers": [[seconds, "name"]]`.
- Navigate > Open Marker List shows them in a window of their own: each name is a `Cell`, each
  position four sliders (bar, beat, division, tick).

**Menu commands read from the menu tree, not yet recipes** (Logic 13.0.1, 2026-12-23; `bin/hands --app com.apple.logic10 menus` lists all)
- `Record > Count-in > 1 Bar … 6 Bars`, and time-signature counts: how long the count-in is (the `count-in` recipe only switches it).
- `Record > Overlapping MIDI Recordings > …`: what a second take does to the first (Merge is ticked by default here).
- `Navigate > Go To > Marker Number…`.
- `Mix > Create Track Automation > …`, `Mix > Delete Automation > …`.
- `Track > Other > New Track With Duplicate Settings (and Content)`.

## Automation gets in the way of regions (2026-12-24, Logic 13.0.1)

- **With automation showing (Mix > Show Automation, key A) the Tracks area lists no lanes and no regions.**
  They are there and cannot be found, so "this region is gone" is true of every region. `show-regions`
  turns the view off; the region recipes, `render` and `seat-import` do so first. The menu row's check
  mark does not follow the button above the tracks. The headers do: each has a pop-up "Automation Parameter".
- Moving a region **along** a track that has automation asks "Do you want to move the Track Automation
  data?" after the region has moved (Mix > Move Track Automation with Regions: Ask is the default).
  Moving it to **another** track asked nothing and left the automation behind.
  `move-region` answers Don’t Move.
- Deleting a region with automation under it asks "Do you want to erase the automation data?" **before**
  anything is deleted. `clear-regions` and `delete-region` answer Don’t Erase. Deleting the whole track asks nothing.
- A Mixer strip whose track has automation shows its "Read" filled in; the text the tool reads is the same.

## What else hides regions, and what Delete then does (2026-12-24, Logic 13.0.1)

- **Edit > Delete with no region selected deletes the selected track.** Select > All selects nothing in a
  project without regions. Always wait for a selected region before that row.
- Regions on a **hidden track** (Track > Hide Selected Track) are not listed, not selected by Select > All, and
  survive a Delete. The other tracks keep their numbers (1, 2, 4), but the Mixer's strips close up, so
  a recipe that picks a strip by number stops at its check. `Track > Unhide All Tracks` is greyed when none is hidden.
- The global tracks, the Mixer or an editor can leave the lanes no room: then neither lanes nor headers are listed.
- The Live Loops grid moves the lanes to another place in the window (`w0/8/1/0/1/2/…`): find a lane by its
  name, "Track 3 “Horn”". Flex showing changes nothing.
- A track stack cannot be folded or opened from outside: its triangle takes a press and does nothing.
  Its tracks are numbered on like all others; making one adds the stack as a track before them.

## What somebody left on in the project, and a bounce (2026-12-24)

| Left on | What `render` did before |
|---|---|
| a solo on another track | stopped halfway: every imported region was called "Channel N, muted" |
| the control bar's Solo | stopped halfway |
| Stereo Out muted | said it was done, over a file with no sound |
| a seat muted | stopped halfway |
| Cycle on, a track record enabled | right: `bounce` sets its own range |

`render` now looks first (`left_on` in `logic/tools/lanes.py`) and refuses before anything is changed, except for a muted seat: that is
rendered without it, and named. A file with no sound at all is an error. The track headers show Mute and Solo truly
(`CheckBox "Solo" =1`), but a press on them does nothing: use the Mixer strip (`strip-mute`, `strip-solo`).

Exporting every track (`export-tracks`) is different: solos, mutes and a muted Stereo Out make no difference to it, each
track's file has its full sound.
