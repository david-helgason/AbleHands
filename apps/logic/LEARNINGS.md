# Logic Pro: what was learned

What is true about Logic Pro as far as this project knows, by subject. Everything was seen on Logic Pro 13.0.1
in English, on one Mac, in December 2026, unless an entry says otherwise. When something turns out
different, change the entry; do not add a second one. What each recipe does is in [ABILITIES.md](ABILITIES.md).
Longer measurements and how they were made are in `reference/`.

- [Where it stops](#where-it-stops)
- [Regions that seem to be gone](#regions-that-seem-to-be-gone)
- [Regions and automation](#regions-and-automation)
- [Tracks and the Mixer](#tracks-and-the-mixer)
- [Sound and loudness](#sound-and-loudness)
- [Playing styles](#playing-styles)
- [Rendering and bouncing](#rendering-and-bouncing)
- [Playing live from another program](#playing-live-from-another-program)
- [MIDI files and markers](#midi-files-and-markers)
- [Starting, opening, saving](#starting-opening-saving)
- [Finding controls](#finding-controls)
- [Menus and pop-ups](#menus-and-pop-ups)
- [Setting values](#setting-values)
- [Permission](#permission)
- [Not known yet](#not-known-yet)

## Where it stops

- **Screen locked or display off:** Logic then reports no windows at all. Nothing can be done until it is unlocked.
- **Logic must be in front** for importing, bouncing, saving, Edit > Delete and most menus and pop-ups: they are greyed
  or empty otherwise. Recording, Flashback Capture, the playhead, tempo, seat ports, meters and faders work with Logic behind.
- **A narrow window hides control bar buttons** behind "more toolbar items", and recipes then find 0 controls. At
  about 1,425 points wide every recipe ran.
- **Full screen works while Logic's own desktop is showing.** From another desktop Logic reads as having no windows.
  `read-audio-settings`, `sync-mode` and `mmc-listen` refuse in full screen, since the settings open on the ordinary desktop.
- **English only.** Nearly every control is found by its English name.
- **Whole tempos only** through the control bar. Ableton Link brings fractions.

## Regions that seem to be gone

- **With automation showing (Mix > Show Automation, key A) no lanes and no regions are listed.** They are there and
  cannot be found, so "this region is gone" is true of every region. `show-regions` turns the view off; the region
  recipes, `render` and `seat-import` do so first. The menu row's tick does not follow the button above the tracks. The
  track headers do: each then has a pop-up "Automation Parameter".
- **Regions on a hidden track** (Track > Hide Selected Track) are not listed, not selected by Select > All, survive a
  Delete, and still sound. `clear-regions` refuses while there are hidden tracks. The other tracks keep their numbers
  (1, 2, 4), but the Mixer's strips close up, so a recipe that picks a strip by number stops at its check.
  Track > Unhide All Tracks is greyed when none is hidden.
- **No room:** the global tracks, the Mixer or an editor can squeeze the lanes out; then neither lanes nor headers are listed.
- **The Live Loops grid moves the lanes** to another place in the window: find a lane by its name, "Track 3 “Horn”".
  Flex showing changes nothing.
- **A muted region is called "NAME, muted"**, also when only its track is muted or another track is on solo. A find for
  "NAME" matches it.

## Regions and automation

- **Normalize Region Gain and Remove Silence** open a window of their own, not a dialog (steps need `any_window`), which greys Close Project while it is open. Both
  keep the values last used. Normalizing changes the region's Gain and nothing else (peak -6.5 asked, -6.53 dB rendered). Removing silence is "Strip" in Undo.
- **Those windows' numbers are sliders, one per digit** ("Segment 0" is the ones, "Segment 2" the hundredths): the slider of the finest digit wanted takes the whole number.
- **An audio region with a fade-in shows the fade's menu, not its own,** when its menu is asked for ("Fade-In, Speed Up, Remove Fades…"). The rows
  of a region's menu are all in the Edit and Functions menus above the tracks, some under other names; the recipes take them there (block `region-menu`).
- **An audio region's inspector** takes the same steps as a MIDI region's: Gain in tenths of a dB (-30 to 30), Transpose (-36 to 36), Fine Tune (-50 to
  50 cents), Fade-In Time and Fade-Out Time in milliseconds, one at a time (a fade of 7 s takes about 15 s to set). Transposing turns the track's Flex mode on.
- **Longer or shorter: two different things.** Edit > Length > Double, Halve or Change… moves the region's end: notes past it are out, and a longer
  region is filled by repeating what is there. A factor that is no number still did something: it left a copy of the region. Edit > Time Stretch >
  Time Stretch Region Length to Locators stretches notes and sound (`region-stretch`). The region stays where it starts; only the distance between the
  locators counts. For audio Logic writes a new file, gives the region a new name (".1", ".2") and refuses more than 4 times the length with an alert.

- **An empty region** comes from Functions > Create MIDI Region: one bar, at the playhead, on the selected track, named after the track ("Insert" in Undo).
  Edit > Trim > Fill within Locators then gives it its length. On bars that hold a region already the new one lies over it.
- **After a start of Logic, Stem Splitter… in the Functions menu does nothing** until the same row in the region's own menu (Processing) has been used once; tried after
  a restart too. `stem-splitter` takes the region's own menu, which a fade-in hides. The region is muted at the moment the stems appear, which tells the end. A find
  for "NAME" also takes "NAME, muted".
- **Functions > Selection-Based Processing…** is a floating window, and its menu row is a switch: with the window open it closes it. It keeps the plug-ins of the last
  time, so `region-process` first takes "Remove All Effect Plug-ins" from the button above the slots (the same menu copies and pastes settings with the clipboard:
  not used). A plug-in put there opens in a dialog of its own, "Selection-based Processing A", where the usual `plug-in-…` recipes work. The region is done when it
  has the new file's name. With no recording selected the window never says "1 region selected".
- **The plug-in menu, the one with a search field, answers a cancel and stays open,** and while it is open no other menu opens ("was pressed but no menu opened at its
  place"). A wrong plug-in name used to leave Logic like that. The tool now closes it by opening the app's menu bar, and says so when a menu would not close.
- **Track > Convert Regions to New Sampler Track…** opens a sheet that remembers every choice, so the block `new-sampler-track` makes each of them. With "Map evenly" one piece
  covers the whole key range and keeps its own pitch at the middle of it: keys 0 to 120 put that on note 60. The sheet's labels beside its boxes are not all found by
  their text ("Create '1Shot' Zones"), so the boxes are counted. Copies of the sound go to the project's Media/Samples and stay there after an undo.
- **An alias** (Functions > Region Alias > Make Alias) is put at the playhead on the selected track, which may be another than the original's. It follows the
  original's notes; the inspector's Transpose on the original reaches it only when written into the notes (`region-settings-to-notes`). Recordings have none.
- **Edit > Delete with no region selected deletes the selected track.** Select > All selects nothing in a project
  without regions. Always wait for a selected region before that row.
- **Moving a region along a track that has automation** asks "Do you want to move the Track Automation data?" after the
  region has moved (Mix > Move Track Automation with Regions: Ask is the default). Moving it to another track asked
  nothing and left the automation behind. `move-region` answers Don’t Move.
- **Deleting a region with automation under it** asks "Do you want to erase the automation data?" before anything is
  deleted. `clear-regions` and `delete-region` answer Don’t Erase. Deleting the whole track asks nothing.
- **Pasting or moving a region over another deletes the earlier one** unless the Tracks area's Drag mode is Overlap (`drag-mode`).
- **Moving a region costs about 1.5 s** and cannot be made cheaper: Logic ignores the vertical part of a region's
  position when it is set. `move-region` uses the Tracks area's own Edit > Move rows, not the clipboard. Regions on tracks
  below the window's edge are still found.
- **Track first, then region.** A track can be selected only from its Mixer strip, and that deselects the regions.
- **Renaming:** Functions > Rename Regions/Cells/Scenes opens a text field over the region. The field has the keyboard
  and names "Tracks contents" as its parent, but that group does not list it, so no find reaches it: a `key` or `type`
  step names the group instead.
- **What acts at the playhead** (paste, import, time signature) is off while Logic plays. Tempo, transpose, rename,
  articulations and track edits were seen to work during playback.

## Tracks and the Mixer

- A strip is found by the name field it holds (`holds`), not by its own description. An imported track's strip shares its
  name with every other part on the same MIDI channel, and only the first can be picked by number.
- **A strip scrolled out of sight ignores presses** and shows its plug-in slots as "audio plug-in". Select it first
  (Logic scrolls to it); the tool does this for plain presses on a strip.
- **With Logic behind, a strip's bypass and mute can read the old state after a press that worked** (January 1, 2027: 40 presses said "was pressed but did
  not become 1", and all had taken). Do not press again: that switches it back. Select strips at both ends of the Mixer so that it scrolls away and
  back, then read. For a render without reverb, read the aux strips' mutes this way before and after.
- **Track headers tell the truth but take no press:** Mute, Solo, Record Enable and Has Focus read right
  (`CheckBox "Solo" =1`) and do nothing when pressed. Use the Mixer strip (`strip-mute`, `strip-solo`).
- A new track is inserted below the selected one.
- **Rows of the Track, View and Window menus change their names when the menu is opened:** "Hide/Show Selected Tracks" becomes "Hide Selected Track",
  "View > Mixer" becomes "Hide Mixer". A recipe that uses one names every form.
- **Logic can lock a track:** Track > Configure Track Header… has a box Protect, which puts a lock button ("Track Protect") into every header. The box
  takes a press; the lock button itself did not turn on when pressed on a track without regions, as other header buttons. Not used.
- **Sort Tracks by Instrument Name is the A to Z order of the names on the headers.** Track Name, in the same menu, did nothing.
- **A looped region is millions of points wide.** Its menu opens at its start, not at its middle, and so does that of any region longer than the window.
- **A region's right-click menu** (`choose-path` with `"own_menu": true`) holds what the menu bar does not: Split at Playhead, Join, Repeat, Trim, Convert.
  Notes across a cut are asked about in a window of its own, which is no dialog ("Notes Crossing Split Point").
- **Only the mouse can do these:** a track's color (the squares have no names, take a press and ignore it), a track's icon (every picture has a name, the
  choice moves to it and is not taken) and track alternatives (their button on the header takes no press).
- **A menu row that counts keeps its old name.** After work with two tracks it says "Rename 2 Tracks" and "Delete 2 Tracks" for a single one, even in
  the next project, until the Track menu is opened. A row that is not found is therefore looked for again with the menu opened, and a recipe can name
  both forms: `"Track > Delete Track|Delete # Tracks"`.
- **Strips are not counted like tracks.** Tracks in a folded stack and hidden tracks have no strip in the Mixer but keep their numbers. The tool takes
  the strip at the place where that track's header stands. A folder stack arrives folded, a summing stack open.
- **The buttons for hidden tracks take no press**, neither the one over the headers nor those on them: `hide-tracks` uses the menu.
- **Bounce in place skips muted regions and says nothing when nothing is left.** After a bounce to a new track the old regions are muted, so a second
  bounce of that track gives no track. The audio file stays in the project's Media folder even when the project is closed without saving. While it works, a window called "Logic Pro" shows, but
  a short bounce is over before it can be seen. A track that a region bounce made cannot be bounced as a track either (seen each time, no reason
  found): `bounce-region` works on it.
- **Tracks that "Separate by Note Pitch" makes share one strip in the Mixer,** so the Mixer has fewer strips than there are tracks: selecting by number
  stops for them and for the tracks below. Regions on them can still be selected.
- **A track stack cannot be folded or opened from outside:** its triangle takes a press and does nothing. Its tracks are
  numbered on like all others; making one adds the stack as a track before them.
- **Plug-ins** (`plug-ins` lists and changes them) stand on the strip in the order of the sound, from the top down: MIDI plug-ins, the instrument, then
  the effects. A new one takes the uppermost empty slot, which is the one after the last unless one was removed from between. The thin "insert bar" over a
  filled slot puts one before it. Slots shorten names (Space Designer reads "Space D", Arpeggiator "Arp").
- **An aux strip cannot be renamed as it is.** Its own menu (right-click) has Create Track; with a track it is renamed by `rename-track`, and `plug-ins`
  finds it by its new name. `aux-track` makes the track.
- **A slot over the Mixer's upper edge has no name.** With about nine plug-ins a strip is taller than the Mixer: its top slots then read "MIDI plug-in" and
  "off", whatever they are. The Mixer cannot be scrolled up from outside; `plug-ins` says that they are out of sight.
- **A plug-in's window opens with it, is named after the track, and counts as a dialog:** the tool does nothing else until it is closed
  (`close --in-dialog --kind Window --name TRACK`). Its bottom line says the plug-in's full name. `add-plug-in` checks that and closes it.
- **A plug-in's settings have names only in its Controls view.** In its own picture (Editor) most knobs are nameless. The "100 %" button at the top right
  has a row Controls: every setting is then a line with its name, value and knob. It works for effects and for instruments alike
  (seen in Compressor, Channel EQ, Space Designer and E-Piano). `plug-ins … settings NAME` lists them, `plug-ins … set NAME SETTING VALUE` sets them.
- **A side chain's button shows the choice before the last one** until the window is opened again. The tick in its menu is right at once.
- **A bus is offered as a side chain only while the track does not send to it itself.** The track's own output is not offered either.
- **One setting can decide another.** With the circuit types Studio VCA and Vintage Opto the Compressor's Peak/RMS is a fixed word and not two buttons.
  Set the deciding one first.
- **Space Designer answers late.** Its window takes 5 to 8 seconds to open, longer than Logic waits, so the press is reported as failed. Its
  Length makes it work everything out again and build its rows anew: setting that one takes 10 to 50 seconds, other plug-ins' knobs about one.
- **One set moves a plug-in's knob one notch,** however far away the value is, and its range is the number of notches (Threshold 100, an equaliser's
  frequency 1050). `"within": "nearest"` therefore walks to the value instead of searching for it.
- **A list row out of sight opens no menu.** The tool scrolls the row into view first.
- **Everything about a send is in its own menu** (Button "list" beside the bus name): No Send, Pre Fader, Post Fader, Post Pan, another bus. A tick shows
  which place is on; `"do": "expect"` with `"in_menu"` reads it. Independent Pan in there is a switch of its own.
- **A send removed from between two others leaves an empty slot,** and the next one goes there. `strip-send` counts the knobs from the top.
- **Automation can be written without playing** (`automate`): show the lanes, put the playhead at a bar, set the fader or knob, and choose Mix > Create
  Track Automation > Create 1 Automation Point for Visible Parameter. The point takes the value there is now, and Logic draws a straight line between two points.
- **The value under the playhead can be read on the track's header** while the lanes show: "Automation Value", for a knob its own place as a number, for a box On or
  Off (`automation-read`). No plug-in has to be opened for it. It can only be read: for a box it is a
  pop-up, but that takes no press from outside.
- **The lane follows the last thing moved.** The pop-up "Automation Parameter" on a track header takes no press from outside. With Mix > Autoselect
  Automation Parameter in Read Mode on, moving a fader, knob or box brings its lane up (a send's is called "Send 1 → Aux 1"); a list (Circuit Type) does not. The tick of that menu row
  cannot be read: move something and look at what the pop-up says.
- **Automation takes a set fader back.** On a track with volume or pan automation `strip-volume-db`, `strip-pan` and `strip-send` succeed, and the
  old value returns as soon as the playhead moves, played or not. `strip-automation` with `state=0` makes the set values hold and
  keeps the automation for later. Sends do the same. **One point is the exception:** where a lane has a single automation point, a
  value set while automation is off replaces it, and switching automation on again does not bring the old one back.
  To be rid of automation for good: `delete-automation`, one undo step, no question asked.
- **Undoing automation leaves the fader where the playhead had it.** Undo a `main-fade-out` with the playhead at the end, and the main output stays
  at -∞: go to bar 1 first.
- **Whether a track has automation cannot be read:** its "Read" is filled in on screen, but the text the tool reads is the same. To
  find out, set the fader, move the playhead (`go-to-bar`), read the level again.
- **Fader 173 is 0 dB.** Pan hard left leaves the right side about 11 dB down, not silent: the reverb returns stay in the middle.
- **Is it sounding right now?** Each strip has Button "peak level meter, -14.6 dB" (no number: nothing since the last
  clear), readable with Logic behind. It is a held peak; one press on any strip's meter clears them all. **The number is only drawn while the strip is in
  sight:** outside it an old peak or none stands there, though Logic keeps the right one and shows it once the strip has been scrolled into view.
  The command `levels` lists them, says "unseen" for those, reads them too with `--all`, and clears them. The button's value is "signal clipping on" once the strip went over 0 dB, and "mixed" on the main
  output in the one case seen: take anything but "signal clipping off" as over. The Master strip has no meter.

## Sound and loudness

- **Controller 7 works on every seat, but not alike.** 70 is −10 dB on the Flute and about −20 to −25 dB on strings and
  brass. The value sticks: a later note without one plays at the last value sent. It never moves the Mixer's faders. Curves:
  [live-midi.md](reference/live-midi.md).
- **Controller 11** reaches only the eight Sampler seats, on the same curve as 7. Studio Strings and Studio Horns ignore it.
- **Controller 1** changed no level on Violins I. Whether it changes the tone was not judged.
- **Velocity 40 against 115** gives 13 to 19 dB on woodwinds, Horn, Tuba, Timpani and Harp, 8 to 18 on strings, 3 on
  Trumpet and 1 on Trombone, which answer with tone instead (from renders, rough).
- **What a seat rests at when a project is opened** depends on its instrument. Sampler seats always start at 127. Studio Strings and Studio Horns start at
  the value the project was saved with: saved at 40, they came back 30 to 42 dB down. So send controller 7 at the start of every passage, and set it
  back to 127 before saving. In the orchestra project with nothing sent, Trumpet is 7 dB below its level at 127, the upper strings and Trombone 2 to 4.
- **A note hangs for good when its note-off does not reach the seat:** when another track is selected while it is held (live notes then go there), or
  when the sender is stopped in the middle of it. Controllers 123 and 120 do nothing. Extra note-offs of that pitch end it. Logic counts them: while one is
  missing, every later note of that pitch hangs too. Select nothing while somebody plays live.
- **Reverb on the seats:** send 1 goes to a short room, hardly heard on a short note; send 2 to the long hall, where a
  short note rings about 3 s with the send at 0 dB.
- **Sampler reads SoundFonts, so a sound of another program can be played in Logic from samples** (2026-12-28, eight Live sounds, a whole song; mix within about 1 dB in level
  and 1 to 2 dB in color of Live's own, timing within 3 ms). Put the `.sf2` into `~/Music/Audio Music Apps/Sampler Instruments/FOLDER`, start Logic (it lists new files only then) and
  pick it in the Sampler's own menu: that only *converts* it (`NAME.sf2.exs` beside it, its samples in `SoundFont Samples`). The converted one has to be picked in a second step. The menu
  drops the file endings, so `NAME` is the SoundFont and `NAME.sf2` the converted one: rename it, and restart Logic.
- **A Sampler with no instrument plays a plain tone** at the right pitch (65 Hz for C2). A part that sounds with the wrong color may simply have nothing loaded.
- **A converted SoundFont answers velocity with 30 dB** ("Env 1 (Amp) Velocity"), whatever the file says; its release does come over. The setting is in the `.exs` file's block of kind 4: the
  block of an instrument saved with 0 dB can be copied into others. Do it with Logic closed and under a new name: picking the same instrument again does not read the file anew, and Logic saves
  over it when another is picked.
- **Volume curves can come in as controller 7 in the MIDI file:** 1,831 moves on eight Sampler tracks were followed within about 0.5 dB, the value being 127 × 10^(dB/40).
- **A sound for a track:** prefer the strip's own setting menu (`load-setting`, about a second). `load-patch` picks a
  row of the Library by its exact name ("Flute Solo", not "Flute"), in 4 to 10 s.
- **The Library does nothing when the patch it loaded last is chosen again**, not even for another track: it opens with that row still selected.
  Clearing the selection does not help. `load-patch` turns "Replace on selection" off, selects the row beside the patch (`pick` with
  `"beside": true`), turns it on again and picks the patch.
- **A plug-in's settings can be kept as a preset** (`plug-ins … save-preset`): Save As… in the window's preset menu. It lands in the plug-in's own folder
  under ~/Music/Audio Music Apps/Plug-In Settings and stands in the menu of that plug-in at once. Keep away from Save As Default in the same menu:
  it changes what every new one starts with. The panel names the folder by the plug-in's full name, not by what the slot shows (Space D).
  An Audio Unit's presets go to ~/Library/Audio/Presets/MAKER/NAME. `plug-ins … copy` and `move` use such a preset to bring a plug-in to another track,
  and delete it again.
- **Every submenu of the plug-in menu can be read without opening it,** so a plug-in is found by its name alone (`"to": "* > Compressor > Stereo"`).
  The menu's own first rows are the ones used last, a second time: they do not count. A mono track offers Mono and Mono->Stereo instead of Stereo.
- **An Audio Unit's window calls its picture by its own name,** not Editor, in the view menu.
- **Right after the panel of a preset has shown, the list of a plug-in's settings is drawn anew and has gaps:** read it before.
- **Space Designer without an impulse response** comes back from a preset as Synthesized IR, not Sampled IR.
- **A plug-in window's power button is a checkbox at some times and a plain button at others.** Find it by its name (one space) and give no kind.
- **A track's sound can be kept as a patch** (`save-patch`, 3.5 s): the Library's More button, Save Patch for Selected Track…. It takes the instrument
  and the effects, lands in ~/Music/Audio Music Apps/Patches/Instrument and stands in the Library's list at once, so `load-patch` finds it.
- **The save panel's question about a file of the same name is a sheet on the panel**, and both have a Cancel button: name the sheet as the place.
  Cancel there goes back to the panel, which has to be cancelled too.
- **The Library's search goes by meaning, not by name:** "Deep Organ" gives organs of all kinds, "Dusk" gives nothing. To find a patch by name,
  sort the list (its More button, Sort By > Name) and halve it (`pick` with `"sorted": true`). Logic needs a second to build each page of rows.

## Playing styles

- **In a region, only the articulation set on each note is followed** by playback and bounces (`region-articulation`).
  The pop-up in the instrument's own window resets on the next note, and switch notes (24 and up) inside an imported region
  do nothing. Recorded key switches are kept as articulations and do play back.
- **What a patch can do is on disk:** `apps/logic/tools/patch-articulations.py` lists each orchestral patch's articulations
  (ID and name) and factory switch notes.
- **A sound loaded as a channel strip setting** (`load-setting`, `seat-add`) arrives with Articulation Set "None", and
  `region-articulation` then stops at a missing "Articulation" label. `apps/logic/tools/patch-articulation-set.py "Flute Solo"`
  copies the set out of the patch into `~/Music/Audio Music Apps/Articulation Settings/AbleHands/`; restart Logic (it
  lists new sets only at launch); then `articulation-set` picks it. Sets are listed by file name, wherever the folder is.
- **Some sounds have one style whatever the set says:** "Oboe Solo.exs" and "Bassoon Solo.exs" ignore every marking.
  Sounds with a "+" ("Flute Solo+.exs") hold all styles; no "+" Oboe or Bassoon is installed here. Harp, Timpani and
  other percussion have no articulations.
- **Live key switches need "MIDI Remote"** on in the track's articulation set, which is off as shipped.
  `articulation-remote` turns it on and moves the switch notes two octaves down, to 0-17, clear of every instrument's range.
  Proven by sound on Trumpet, Trombone and all five string seats, and on the Sampler seats that have a set (Flute, Clarinet, Horn, Tuba).
  - Strings: 0 Sustain, 1 Tremolo, 2 Accented Sustain, 3 Fortepiano Slow, 4 Fortepiano Fast, 5 Spiccato, 6 Staccato,
    7 Pizzicato, 8 Trill Semi, 9 Trill Whole.
  - Brass: 0 Sustain, 1 Growl, 2-4 Expressive Medium/Long/Short, 5 Staccato, 6 Marcato Short, 7 Fall Long,
    8 Marcato Long, 9 Fall Medium, 10 Passionate, 11 Fall Short, 12 Doit, 13 Scoop, 14 Shake.
  - Sampler seats: 0 Legato, 2 Staccato.
- **Logic lets live switches through only to the track that has the focus.** Played through the Orchestra stack every seat sounds and Logic ignores every
  switch; several seats selected together or record-enabled do not help. **The way round is Scripter:** in a seat's MIDI slot it sees every note that reaches
  the seat, takes the switch out and sets `event.articulationID` on the notes after it. `apps/logic/commands/seat-styles` puts it on all eleven seats that have
  styles (50 s, Logic behind). Measured with the stack selected: eleven sustained notes held, the same with a short style each all died away, and sustained
  again. The style is forgotten when Logic's transport starts, so regions and bounces play as they are written. (2026-12-31)
- **Scripter is unlike other plug-ins:** adding it opens the Script Editor on top of its own window, and it has no Controls view; hence `add-scripter` and
  `scripter-preset`. A preset written into `~/Music/Audio Music Apps/Plug-In Settings/Scripter/` is in its menu at once, without a restart. The format of the
  file is in `apps/logic/tools/styles_preset.py`. A project that has been given a script holds it in plain text in its ProjectData.
- **A switch only has to be sent before its note:** the same instant is enough, for a chord too, and it stays until the next one. Sent after the note began, it
  counts from the next note. Hold-only styles (on the Trumpet Fall Long, Fall Medium, Fall Short, Doit, Scoop and Shake) must be down when the note starts.
- **If a switch does nothing and is heard as a low note,** the seat's Octave Offset is not what it seems: the editor can
  show -2 and hold 0 after it is closed. `articulation-remote` opens the editor again to read it back.

## Rendering and bouncing

- **Before rendering, look for what somebody left on.** `render` does, and refuses on a solo, the control bar's Solo or a
  muted output, naming it (`left_on` in `apps/logic/tools/lanes.py`). A file with no sound at all is an error. A muted seat is rendered without it and named. Cycle and a record-enabled track do no harm.
- **`export-tracks` ignores solos, mutes and a muted Stereo Out:** each track's file has its full sound.
- **The panels for exporting audio files open inside the last export's folder**, so exports used to nest. The recipes go to the home folder in the
  sidebar, open Music and Logic there, and open the Logic row: selecting it is not enough, a new folder goes into what "Where:" shows.
- **Logic reports an error for "New Folder" and for opening a folder's row, and does both.** So `error_ok`, and the next step looks at the result.
- **Import > Audio File is greyed unless an audio track is selected.** The recording starts at the playhead, and is called NAME_1 the second time.
- **The metronome is in the bounce while it is on.** `render` turns it off.
- **A second render into the same, untouched project imports only the parts that changed:** 38 s for fifteen parts, 12 s
  with one changed, 5 s with none. Reopening the project makes the next one a full one.
- The Bounce dialog's Start and End are four sliders each (bar, beat, division, tick): set all four. Bouncing over a file
  asks Replace (`if_exists=Replace`).
- While bouncing, Logic shows a progress dialog titled just "Logic Pro"; the file is whole only when it has closed.
- **Prove sound by measuring:** `apps/logic/tools/level.py FILE.wav` prints loudness per quarter second.
- `apps/logic/studies/listen.py` asks a listening model, and the audio then leaves this Mac. It names the playing style right
  and often the wrong instrument.

## Playing live from another program

- **Every seat sounds only while the "Orchestra" stack is the selected track.** With a single seat selected, only that
  one sounds. `live-ready` checks it and `--fix` selects it. A study that selects a seat selects the stack again at its end.
- **While Logic is hidden, a select is accepted and does nothing,** and `open -g` does not unhide it: bring it forward once.
- **A port is matched by name.** While it is absent a track reads "⚠️ (port name)", and the mark goes when any program
  makes a port of that name. Logic keeps such dead rows in its menu. A port can be chosen only while it exists.
- **Two sources with one name:** only the first is heard. Run one sender at a time.
- **Recording live notes:** start the sender a few seconds first (a track whose port does not exist cannot be armed),
  select the seat's strip, then `record-track`, `stop`, `has-region`. That recorded 10 takes of 10. Plain `record` sometimes recorded
  nothing, for no reason found.
- **Switch Cycle off before recording** (`cycle` with `state=0`): `record-track` and `record` stop at it. With Cycle on the notes are
  folded into the cycle: eight notes over four bars came out on top of each other in one bar.
- **A second take joins the old one** unless told otherwise: the region then holds both takes, and `has-region` passes even if nothing
  new came in. `delete-region` first, or `replace-mode` on, which leaves only the new notes, or `overlapping-takes`:
- **`overlapping-takes` with "Create Track" gives every take its own track,** just below, with the same name and sound. The first track
  keeps the focus, so the next take is recorded the same way. The tracks after it are numbered one higher. One undo ("MIDI Recording")
  removes the take and its track. "Create Take Folder" puts the takes into one folder on the track, the newest on top.
- **Harmless while recording:** Count In, Solo mode, and another track soloed.
- **Count-in length and button hang together:** choosing a length (`count-in-length`) also switches Count In on, and None switches it
  off. The button switches it off and on again with the length kept.
- **Flashback Capture** gets notes into a region without recording: give a new MIDI port some seconds first.
- **Play and stop from outside:** `mmc-listen`, then `apps/logic/tools/mmc.swift play|stop` on any virtual port.
- **Shared tempo:** `sync-mode` with "Ableton Link" makes Logic a Link peer in 3.6 s; tempos go both ways, fractions
  included. The `tempo` recipe's read-back can then fail on a half step. The first time, macOS asks whether Logic may find
  devices on the network, which only a person can answer. Ableton's Link library is GPL and is kept out of this repository.
- `tempo` takes 0.2 s as a command, also while playing and with Logic behind.
- **Delay:** 128 samples read 4.9 ms at the output (`read-audio-settings`).
- **More than sixteen channels: a second port.** Tracks in one stack may listen to different ports, and each hears only its own: with eight instruments on
  a second port, channels 1-8, beside the orchestra on the first, neither answered the other's notes, alone or both at once.
- **What is played live arrives whole:** 552 notes and 78 controller moves in 30 s, recorded and read back: none missing, no velocity changed, within 3.3 ms.
- **A region recorded on the stack is played back by every instrument in it,** whatever their MIDI In Channel: that setting is for live notes only.
- **A sender that is cut off leaves its notes sounding,** and a Sampler with a looped sound drones on. Controllers 123 and 120 do not stop it. What does: a key-up
  for each key, also from a port made afresh under the same name, once Logic has had 2 s to find it, half a millisecond apart (1,024 at once did nothing); or Play and Stop in Logic.
  The same on the orchestra's own sounds: flute, tuba, violins and cellos still sounded 6 s after the sender was cut off, and were silent after it.

## MIDI files and markers

- **An import makes new tracks** with Logic's own sounds. Regions are named after the file's tracks and start at their first
  event, which is why `notes2mid.py` puts a silent controller 110 at tick 0.
- **The import panel opens where the last import was,** so `import-midi` goes to the home folder first. It greys a file
  that was deleted and made again under the same name a moment before: overwrite the file instead.
- **Opening a MIDI file as a new project** (`open -a "Logic Pro" FILE.mid`) brings its markers with their names,
  non-English letters included, its tempo and its tracks. **Importing** it into an open project brings no markers.
  Logic asks first whether to save the open project, and names the new one "Untitled N".
- **A region's controls and a track's have the same names** (Mute, Loop, Transpose, Velocity Offset): "the first from the top" is a track header scrolled out of sight, above the
  Inspector. A find for a region's control says `in` the Inspector.
- **All MIDI Tracks as MIDI File** names a file's tracks after the regions and gives Logic's track as the instrument name (meta event 4). Loops are written out, muted regions left out.
- **File > Import > Logic Projects…** shows the other project's tracks as a table in the Browser, a tick box for each part; it answers with Logic behind, and has no Undo.
- **An imported track listens to All ports and channels again:** set its `midi-input` anew. It lands inside a stack only when a track in the middle of the
  stack is selected; with the stack's last track selected it lands below the stack, and live notes do not reach it.
- **Notes come out as they went in:** `export-selection-midi`, then `apps/logic/tools/mid2notes.py`, gave an import back note for note.
- `notes2mid.py` writes markers from `"markers": [[seconds, "name"]]`.
- **A marker's name takes neither a value nor `fill`;** `name-marker` types it. The Marker List's editor needs both
  "Edit Marker" and its own "Edit" button on, then a click in the text.
- **Go To > Marker Number** counts from the left and says nothing about a number that does not exist: the playhead just stays. `markers` takes
  the number from the list.
- Navigate > Open Marker List shows markers in a window of their own: each name a `Cell`, each position four sliders.

## Starting, opening, saving

- **An audio alert can hold everything.** When the audio device changed, Logic asks about it at start, before or after the
  project window, or later. The tool answers it with its next act. Suspect it first when anything is slow or fails strangely.
- **Files that are only in iCloud freeze Logic at start.** It reads preview pictures of projects for its chooser on its main thread
  and waits for the download. Check with `sample PID 2`; do not walk such folders with `find` or `ls`, which hangs the same
  way; `brctl status` with a time limit is safe. Keep working projects outside iCloud and open them directly. A project in
  iCloud whose files are on this Mac opened normally.
- **File > Import > Logic Projects… can bring up a question of macOS itself** ("would like to access files in your Documents folder"). It belongs to another program,
  Logic shows no windows until it is answered, and the answer is the person's at the Mac. The tool says so and presses nothing.
- **A MIDI file opened from outside** (`open -g -a "Logic Pro" FILE.mid`) becomes a new project of its own, in 3 s and with Logic staying behind: the open project is closed
  for it. Into the open project notes come only by File > Import (Logic in front) or by recording.
- **Opening another project** takes 1 to 4 s with Logic staying behind. If the open one has changes, Logic asks to save them and nothing
  goes on until that is answered. A cold start takes about 6.5 s and brings Logic to the front, even with `open -g`.
- **The first note sounds about as soon as the window is there,** 1.3 s after opening with Logic running, 5.3 s after a cold start. But nothing sounds at all
  while the audio alert waits for its answer, and looking does not answer it.
- **The selected track is the one saved in the file.** Save a project with the stack selected and it reopens ready.
- **After a crash Logic asks "Auto-saved" or "Saved".** The auto-saved one held everything up to seconds before. The tool
  does not answer it. Never kill Logic while a project has changes.
- **Logic wears out.** It never gives back what it draws a plug-in's Controls view with: some 50,000 objects and up to 100 MB each time the view opens
  (the plug-in's own picture: about 500). Measured in one run: after some 70 openings memory went from 0.35 to 6.6 GB and opening a plug-in from 1.0 to 1.7 s; in a
  Logic eight hours old it took 5 to 11 s, and then Logic crashed ("AttributeGraph … grow_region"). Closing the project gives nothing back, a restart
  does. `wear` says when it is due. Open a plug-in once for many settings, not once for each.
- **File > Save never greys out.** Proof of a save is the date of the project's data file (`saved_within`).
- After a start, File > Project Alternatives has no rows until File has been opened once.

More on timings and tests: [starting-and-permission.md](reference/starting-and-permission.md).

## Finding controls

- **Only the control bar has identifiers** (`controlBar/playButton`, `…/recordButton`, `…/cycleButton`; see `see --ids`):
  23 of 1,283 controls. The Mixer, Inspector, track headers, Library and menus have none. Stop is found by name on
  purpose: it is "Stop" while Logic plays and "Go to Beginning" when it does not.
- **Reading every row of the open Library hangs Logic:** it builds the 2,000 rows as they are asked for and answers nothing else, for minutes. It is
  free again the moment the reader stops: stop your own `see` before you suspect Logic. The tool reads only the rows on screen of a list with more than
  500 rows, and says so. Logic is still slower with the Library open: `close-library`.
- Labels and their fields: `right_of` (same row) or `below` (label above).
- Two groups are called "Piano Roll"; the one holding CheckBox "Collapse Mode" has the editor's menus.
- An unnamed control is found with `"name": ""`. Of several alike, `"nth"` picks by place, top to bottom, then left to right.
- The control bar's display can show two "Playhead Position" groups; the bars one holds a slider named `bar`.
- **The cycle range is readable only with the display in Custom mode** (`cycle` sets it), which pushes Metronome and Count In off the bar.
- Panes rebuild for a moment when another opens or closes: put a `wait` before the next find.
- The Settings window counts as a dialog, so its steps need `in_dialog`.

## Menus and pop-ups

- **The main Edit menu acts on whichever pane has the keyboard.** With the Mixer open, Cut and Paste are greyed; with an
  editor open, they act on notes. Use the pane's own Edit button (Group "Tracks" holding Button "Leave Folder") and close
  editors before region edits.
- **Rows and ticks are refreshed only when a menu opens,** and all read greyed with Logic behind. The tool opens the
  menu to refresh it when Logic is in front.
- **A menu left open keeps every other from opening** ("no menu opened at its place"). Press one of its rows; the ticked one changes nothing.
- A press on a menu button while the last menu is still fading, about half a second, is lost.
- **A pop-up shows a new choice before Logic has taken it.** Closing the window within milliseconds lost it, so the tool
  waits 0.3 s after each choice. If one still does not hold, open the window and read it again.
- Some pop-ups (the Piano Roll's Articulation) keep a copy of their menu in the tree at size 0×0. Its rows can be
  pressed, but a cancel on it does nothing.
- **The Inspector's MIDI In Channel menu is never seen by Accessibility:** it is a window of its own, read from the picture and
  clicked. Rows are taken from the middle, since the panel behind shows through its margin. Clicking the control's own place closes it unchanged.
  From channel 1 straight to 3 `midi-input` failed three times of three (it read 1 afterwards); by way of 5 it worked. Other channels were set at once.
- **The Region inspector's Quantize and Transpose** are a few points wide. Their rows are not under them in the tree;
  Logic reports them when asked what is at the pop-up's middle. They have no value: the name carries it ("Quantize,
  1/8 Note"), and for Transpose the stepper beside it does ("12 semitones").

## Setting values

- **Numbers in the Region inspector** (Transpose, Velocity Offset, Delay) take no typed value, only steps of one. The new number shows a moment
  after the step, so wait for it before the next one, or make up to 50 steps at once and look then (0.5 to 2 ms a step instead of 30: Logic counts them all); the text has a unit ("12 semitones"). Limits: Transpose -96 to 96, Velocity Offset -99 to 99.
  Asked for a number past the limit, `region-number` fails and leaves the setting at the limit.
- **Never set a slider to the value it has:** the tempo field then falls to 5 bpm. The tool skips such sets.
- Sliders move one step per set; the tool repeats.
- **Knobs and faders whose numbers mean nothing are set by what they say:** `set` with `"by_description": true` looks for the
  place that reads the wanted dB. A volume fader jumps to any place, so halving finds it
  exactly (`strip-volume-db`; under -30 dB the places are up to 2 dB apart). A send knob moves one place for each set and stops one off when it comes
  from the other side, so `strip-send` walks to the level place by place: exact, and twice as fast. Both take -∞.
- The playhead's bar and beat leave division and tick alone: go to the beginning first, then set the bar.
- A MIDI import starts at the playhead, not at bar 1 (`import-midi-at` puts it there first).
- **The Tracks area's own Edit menu has whole-song edits** that the main menu bar lacks while the Mixer has the keyboard: Cut/Insert Time and Copy MIDI
  Events. "Insert Silence at Locators" with nothing selected moves everything (`insert-bars`). Cut Section and Copy Section use the clipboard, so no
  recipe uses them; whether Repeat Section does is not known.
- The Copy MIDI Events window takes its bars from the locators, also with Cycle off, and its destination from the playhead (`copy-notes`).
- **Tempo changes go through Tempo Operations** (the Tempo List's Options menu): it takes its bars from the locators as it opens. Its numbers, like those of
  every list, are one slider for each digit; a set moves the number by one unit of that digit. Setting the ones, then each place after them, gives any
  tempo exactly. In the Tempo List itself the row is drawn anew after every step, so its number is a poor way in.
- **Track > Delete Unused Tracks keeps the selected track, empty or not,** and asks about tracks with only automation after the empty ones are gone. Tracks played live over MIDI count as unused.
- **Deleting doubled notes goes by the quantized places:** two notes played apart that fall together on the grid are doubled. The later one in the list stays, whatever its velocity.
- **With Cycle on, the bounce window takes Start and End from the locators,** exactly and in any time signature (`bounce`).
- **A bar's place in ticks:** bar 1 stands at 38400 in every time signature, a bar is 3840 long in 4/4, 2880 in 3/4, 3360 in 7/8. The tool works places out from the
  time signature in the control bar. A song that changes it on the way does not fit: Logic's position fields say the bar itself in their name (tab, bar, tab, 1, tab, 1,
  tab, 1), so check that. The end marker goes only to whole quarters: in 7/8 every second bar.
  The ruler's "Playhead thumb" counts ten bars more than its "End Marker".
- **The control bar's Time Signature acts at the playhead.** Logic asks whether the whole project is meant, but only while the song has one signature.
- **A song with several tempos refuses the control bar's tempo** with an alert 0.1 s later, and goes on showing the refused number.
- The import panel never ungreys a file that was deleted and made again: 40 seconds of waiting change nothing, opening the panel again does.
- Opening the Marker List puts "Score Set Creation" on top of Undo. Take that back first, or undo before looking at the markers.
- In a find, `value` and `nth` together count only the controls with that value. Find a field by its label (`right_of`) to check what it holds.
- The project's end is the ruler's "End Marker" (`project-end`): ticks from bar 1, times 2^32. Each set moves it one beat, about 0.1 ms each. It
  takes bar 20000, has no row in Undo, may stand inside a region, and an import that runs past it moves it. "Start Marker" refuses every value.
- After a cut Logic leaves only the second part selected. An audio region's second part is called NAME.1, or counts on when the name ends in a number.
- **A locked region is moved to another track without a word, and stays at its bar.** Its lock ("Lock Time Position", under Details in the Region inspector) can be
  read, and "Position" beside it says where a region stands: `move-region` reads both. A tempo change leaves a locked region at its second: its bar and its length
  in bars change.
- **What the Region inspector keeps apart from the notes, and plays:** Dynamics (how far the velocities lie from 64), Gate Time (how long the notes are), Quantize with
  its swing, strength and range. They show in an exported MIDI file, and Apply All Parameters writes Dynamics and Gate Time into the notes.
- **A groove template keeps the places as they were played when it was made.** Changing or deleting its region changes nothing, but it goes by the region's name, also
  after a renaming. A new one shows in the list a moment late. Q-Swing works on top of it.
- **The freeze and lock buttons on the track headers can be shown (Track > Configure Track Header…) but take no press.**
- **The MIDI Transform window can be worked in full** (`region-transform`, `region-velocity-ramp`, `region-reverse`): its presets are the rows of the first
  menu button, the numbers are sliders. The project keeps what was last set in a preset, so set every value that counts. "Inside" two places takes a note that
  stands exactly on the second one: end one tick earlier. A place has four sliders with one value; the first moves it by bars and keeps
  the beat that stood there, the fourth takes any place to the tick (up to 3 seconds). An amount of ticks (Humanize) goes by the fourth as well.
- **Some File menu rows count what is selected:** "Regions as Audio Files…" becomes "1 Region as Audio File…" once the menu was opened. Give both names.
- Joining audio pieces of one recording writes no new file: Logic shows the recording again from the first piece to the last, so what was deleted between
  them is heard again (measured on a bounce). To keep the gap, bounce the track instead.
- Regions of 120 bars, and cuts far off the screen, work like short ones.
- **A saved project tells much without Logic** (`project-info`): `Resources/ProjectInformation.plist` names the alternatives and the one that opens,
  `Alternatives/NNN/MetaData.plist` holds the starting tempo, key and signature, the number of tracks and every sound file used. Files from Logic's own library
  begin with `${CONTENT_iOS:Logic Pro Library.bundle}/`, which lies in `~/Music`. Track names and notes stand only in `ProjectData`, a closed format.

## Permission

- **macOS counts a command-line program under the app that started it.** From an app without the Accessibility
  permission `bin/hands` is refused; it then starts itself again as a program of its own, so a permission given to
  `bin/hands` itself counts for every caller.
- **A build without a signing identity loses that permission** each time. Name one in `.sign-identity` or `HANDS_SIGN_IDENTITY`.

## Not known yet

- Hold-only styles of seats other than the Trumpet.
- Whether the first note after opening comes later when the samples have not been read since the Mac started.
- `apps/logic/studies/` holds ready-to-run scripts for more, one question each.
- Menu commands seen and not yet recipes (`bin/hands --app com.apple.logic10 menus` lists all): Mix > Create Track Automation > Create 1 or 2 Automation Points; Track > Other > New Track With Duplicate Settings and Content.
