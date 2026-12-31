# Ableton Live: what was learned

What is true about Ableton Live as far as this project knows, by subject. Everything was seen on Live 12.4.17 Suite,
on one Mac, in December 2026, unless an entry says otherwise. When something turns out different, change the entry; do not
add a second one. What each command and question does is in [ABILITIES.md](ABILITIES.md). Longer measurements and how they
were made are in `reference/`.

- [Where it stops](#where-it-stops)
- [Why something is silent](#why-something-is-silent)
- [Rendering and export](#rendering-and-export)
- [Loudness and timing](#loudness-and-timing)
- [Automation and knobs](#automation-and-knobs)
- [Tracks, clips and recording](#tracks-clips-and-recording)
- [Audio files and warping](#audio-files-and-warping)
- [MIDI ports and senders](#midi-ports-and-senders)
- [Sets: opening and saving](#sets-opening-and-saving)
- [Sounds, seats and packs](#sounds-seats-and-packs)
- [The script inside Live](#the-script-inside-live)
- [Pressing things in Live's window](#pressing-things-in-lives-window)
- [Not known yet](#not-known-yet)

## Where it stops

- **With the screen locked** everything done by the script still works: `render` in real time, `live-open`, `live-save`,
  `live-seats`, `live-style`, `live-sound`. What presses Live's window does not: `export`, `render --fast`, `bounce-track`, `stems`,
  `collect`, `live-port`, `live-audio`, `live-setup`, and `live-save-as` on a set never saved.
- **Live need not be in front.** Only `live-setup` and changing something with `live-audio` bring it forward for a moment
  and then put back the app that was there. `export` and `live-audio` also work with the window small, minimized,
  hidden or in full screen; a full-screen Live on a desktop that is not showing cannot be reached, and they stop and say so.
- **A script cannot** save a set, export audio, open a given set, or delete Arrangement automation. It loads Live's own devices,
  presets and plug-ins (since version 88), no Max devices.
- **Plug-ins** (December 31, 2026, Live 12.4.17): `sound` with path `["plugins", NAME]` puts an instrument on a track in 0.2 s, `insert` with
  device `plugins/NAME` puts an effect last on it. Only what Live lists is there: VST2, VST3 and Audio Units are switched on in
  Settings > Plug-Ins. With one kind on, the browser's Plug-Ins is a flat list; with two it has a folder for each (`VST/`, `VST3/`) with folders by
  maker in the VST3 one, so a plug-in is found by its name alone, the VST3 first. The kinds can spell it differently ("TAL-BassLine-101" as VST2, "TAL BassLine 101" as VST3).
- **A plug-in's controls** are hidden from the script when it has more than 64: `params` then lists only "Device On". The line
  `-_PluginAutoPopulateThreshold=128` in `~/Library/Preferences/Ableton/Live VERSION/Options.txt` shows up to 128 (documented by Ableton as experimental;
  `-1`, which a forum names, did nothing here). Live reads it at its start, and it holds for plug-ins loaded after that.
- **Plug-in knobs that show words** ("Triangle") are no lists for Live; `params` reads the words along the knob's way and takes them in `to`. Two knobs of one name are "Sub Osc" and "Sub Osc (2)".
- **A plug-in's own presets** are out of reach when it keeps them in its own window: `presets` lists what it offers to Live (TAL BassLine: only "Default").
  When its files are plain text, a preset is the plug-in with its knobs set: `sound` with `set` (each knob as a share of its way) and `called` (what the device is
  named from then on; the name comes last, so a track whose device has it has the knobs too). TAL BassLine 101 takes its own name back a moment later, its knobs staying as set (seen December 31, 2026: a program that
  went by the name loaded it over and over). So the script gives the name again whenever that happens (version 92), and `live-sound --dress` also goes by the knobs.
- **Language:** the script works in any language. `export`, `render --fast` and `live-setup` work in all seven of Live's.
  Device controls set by what Live shows were tried in English only.
- **Downloads** need the user's yes for each pack. Loading a sound never installs or downloads.

## Why something is silent

- **A solo anywhere silences a render, an export and playing,** also a solo on a return track. A muted "Mix" does the same.
  `render` sets both aside while it works, puts them back and names them in `"set_aside"`. `export` respects them and
  names them under `"perhaps"`. `bounce-track` gives the track's full sound whatever is soloed or muted.
- **The Arrangement loop silences a real-time render,** not an export. `render` takes it off.
- **An armed track plays nothing while the Arrangement records.** Live arms the track selected last, and loading a sound
  selects its track, so a freshly made seat gave silence in render after render with no error. The `record` question
  disarms every other track first, and `render` names seats that never sounded under `"silent_seats"`.
- **A track with monitoring on In does not play its own clips in real time.** It plays what arrives live. An export was
  seen to play the clips all the same, so that notes left from an earlier render sounded in it; on 2026-12-27 four exports of such a track (as "Mix" and by its
  own name) were silent, and one with the track on Auto was not. What makes the difference was not found: set the track to Auto to be sure of hearing it.
- **A render ignores automation left on a seat's track** (from control script 87 on): the control stays where it stands at beat 0, `"automation_ignored"` names it, and afterwards it
  follows its automation again. Before, both kinds of render played it, in real time 3 s early. That of "Mix", groups, returns and Main is still played.
- **A Session clip on a track plays instead of its Arrangement** until the track is given back (`play` with `"arrangement": true`).
- **"Resampling" records after the main volume:** with that down, the file is silent. Recording from a track ("Mix", "Post
  Mixer") does not depend on it, so a render runs with the room silent.
- **A crossfader fully to the other side** silences a seat. It is left alone, since it is part of the mix.
- **A freshly loaded sound can stay silent for a minute or two.** `sounds-ready` waits for it.
- **The Spitfire quartet racks are silent below key 36.** The Double basses seat plays "Double Bass Section" for that reason.

## Rendering and export

- **Live's own export is far faster than real time:** 41 s on sixteen tracks in 4.5 s; a 7-minute song on 8 tracks with
  341 knob moves and a file per seat in 74 s. Copying the tracks is a fixed cost, so `--fast` pays off on long songs, not on short
  tests. The fast and the recorded file agree within 1 dB, second by second.
- **The export lands where the last export went,** which may be another project's folder. `export` looks there and moves the file.
- **The export dialog's start and length follow nothing** and go back to their own default each time: all six boxes are set every
  time. File type, rate and bit depth are remembered, so those are set too.
- **What does no harm when left on:** punch in and out, metronome, overdub, groove amount, another tempo or metre, Follow.
- **Stop a render with SIGTERM or SIGINT, never SIGKILL.** It then puts everything back, writes no file and exits 3. SIGKILL
  leaves Live recording. One render at a time: two would share the tracks.
- **A render leaves** its notes in the Arrangement on the seats, and any "SEAT short" track it had to make. None is heard
  live. Nothing breaks if the set is not saved.
- **Live has no lock for a track that a script could set.** Freezing comes closest, and it also stops the script. So the user's tracks are marked in their names
  (`yours`), and the control script refuses to write to them. The mark cannot stop the user from editing other tracks.
- **Live's menu can change the whole Arrangement in the background:** with the Arrangement shown, set the loop's place by script, then Edit > Select Loop
  selects those beats on every track, and Insert Silence, Delete Time, Duplicate Time and Consolidate act on them. A new time signature opens a text field that must
  be confirmed; Live's script reads the signature at the playhead only.
- **Adding a clip to the Arrangement moves the playhead** to that clip a moment later when Live is stopped (making and duplicating do, deleting does not;
  while playing nothing moves). Setting it back in the same call is too early. From version 57 on the script puts it back about 0.2 s later.
- **MIDI clips made while the groove pool holds a groove were found carrying it,** also those no one gave it to; an audio clip had none. It does nothing while
  the set's groove amount is 0. A script can give a clip another groove, not take it off.
- **Live has no call for normalizing or for cutting out silence.** `clip-audio` measures the file itself; the script says where each beat of a clip lies in its
  file (its warp markers, a straight line between two), and `clips act=keep` leaves several parts of a clip in one undo step.
- **A track's row in Live's header list is called by its state too:** "Flute, Armed, Soloed, Deactivated". A find by the plain name misses a muted
  track; `group-tracks` looks the row's name up first.
- **A group's last track cannot be deleted by script;** deleting the group takes it along.
- **A seat in a group plays into "Mix" through its group:** `bus` sends the group there and leaves the seat. Export's file per track is taken before the group.
- **Fades on a recording cannot be set by script, and Create Fade stays greyed for every selection a script can make.** `clip-audio fade` writes a
  faded copy of the file and lets the clip play that one (`clips act=refile`); the recording stays as it is, and 0 and 0 gives it back. Measured in a
  bounce: exact for unwarped clips and in the warp mode Complex. In the mode Beats a stretched clip repeats pieces of the file between two attacks,
  back and forth, so in a long note the fade is uneven.
- **An unwarped clip's end marker stays at the end of the file; its loop end is where it stops.** A new unwarped clip in a Session slot goes on giving
  its warped length; in the Arrangement the length is right a moment later. So a new clip is made far out there, then copied home.
- **A clip's gain** is 0 to 1 for a script and in dB only as text; `clips act=set` finds the place by halving, to 0.01 dB. At 50 cents Live may turn the tuning
  over into the next semitone, so `detune` stops at 49.
- **`insert` without `at` puts a device last where it is allowed:** a MIDI effect goes before the instrument, sounds and audio effects after; a second
  instrument is refused. It works while Live plays. The first insert of a big device can keep Live from answering for some seconds and still be done: read the
  track's devices before asking again.
- **Delete a temporary track by its name, never as "the last one":** one deletion too many took a real track (Live's undo brought it back).
- **`last_event` is the playhead, or the loop's end, when that stands beyond the last clip.** Move both to the start before reading where the song ends. Automation alone does not count.
- **An export leaves muted clips out, and a track's playing Session clip too when Live is stopped.** So `render --fast` mutes what lies on the seats and unmutes
  it afterwards; nothing is deleted (tried with a sounding, a muted and a playing Session clip, and with the render stopped halfway). In real time `render`
  still replaces the clips on the seats.
- **A track without an instrument cannot play into Mix.** `render` leaves such tracks alone; Live's empty set starts with two.
- **Do not run `live-seats` or `live-save` while someone's render runs:** `./busy.py` says so. Live cannot save while recording.
- **Stems and audio to notes are estimates.** Stems took 18 s for 36 s of audio and were tried on an orchestral render only.
  A clean solo flute came out right in pitch and onset with long notes split; harp chords gave one note each; drums finds hits,
  named kick, snare and hat.

How both ways of rendering work, with their measurements: [rendering.md](reference/rendering.md).

## Loudness and timing

- **Faders:** 0.85 is 0 dB and 1.0 is +6 dB. From 0.85 down to 0.4 each 0.15 is 6 dB. The full table is in [rendering.md](reference/rendering.md).
- **The quartet racks ignore velocity.** Their loudness is the knob "Dynamics", so a file for `render` must carry moves of that knob. The orchestral
  packs' own racks follow velocity and have no such knob.
- **Short notes are far louder than long ones at the same velocity:** pizzicato at 100 peaked 15 dB over a full tremolo section.
- **Sounds bloom late, and by the note, not by the seat.** The sampled seats start 0 to 40 ms after the note (medians), but how soon one reaches half its level depends on
  pitch, velocity and the sample Live picks: cellos took 65 to 1090 ms. "Warm Analog Pad" is almost half a second late.
- **Playing each seat early by one figure of its own does not bring entries together;** it only moves the whole orchestra onto the beat. Playing each note
  early by its own measured lateness halves the spread: [rendering.md](reference/rendering.md#timing).
- **An unwarped recording at beat 0 and notes placed by real time stay together,** within 0.4 ms, also over five minutes
  and at another sample rate.
- **Stepping a volume knob is heard** as faint clicks at 1.5 dB a step. Keep a step at 0.6 dB or less.
- **Buffer and delay:** 512 samples at 48 kHz read 12.9 ms, 256 read 7.58 ms on a MacBook's speakers.

- **A track's meter in dB:** Live gives 0 to 1. Measured with a tone at 14 levels it is a straight line, 0.921 at 0 dB and 0.0132 for each dB, down to -35 dB at
  least; it ends at +6 dB. `output_meter_left` falls some 4 dB in a tenth of a second, `output_meter_level` holds the peak for about a second: read that one.
- **To test a sound without hearing it,** set the track's output to "Sends Only", its sends being down: its meter still works.
- **A set last saved by another version of Live** is not saved under its own name: Live asks for a new file (its button 0 cancels: seen by what it does, a script cannot read the labels). `live-save` and
  `live-open` cancel that and say so. Seen on a set from Live 12.1; a set
  this Live has saved itself does not bring it up.

## Automation and knobs

- **Main, groups and returns have no clips, so automation gets there only by recording:** the script starts Live in record with Automation Arm on and moves the
  control. Proven on Main (tempo, volume, pan) and a return; not tried on a group.
- **Knobs that turn along music another program plays** (`glide`, version 90): the script turns them itself, about ten times a second, by the Mac's clock, so when the question
  arrives does not matter. It is told once where the music is, and again when that changes. Outside its moves a knob stands where it stood; one that is turned by hand
  meanwhile stays there. For an export `render` draws the same as "switches" without `step`. Tried on made-up knobs only: how smooth a fast sweep sounds in steps of a tenth of a second is not known.
- **Knobs that a hand turns** (`tie`, version 91): the script's messages are answered about ten times a second (58 ms in the middle, 98 at worst), which a sweep of a filter
  lets hear as steps. So `tie` maps controllers to a device's knobs in `build_midi_map`, as the seats' two are, and Live turns them itself. `track=NAME device=0 channel=16
  knobs={CONTROLLER: KNOB, ...}`; a controller below 32 has the one 32 above it for its small steps (14 bits, sent after it). They must come in at the port chosen as this
  script's Input. Live makes the map a moment later: ask the same again, and `tied` says which are; `knobs` where each stands (0 to 1). One device at a time; `off=true` lets go.
  In the real Live all 16 knobs of TAL BassLine 101 were tied (December 31, 2026); that they follow a controller is not tried yet, so read back where the knob stands after a turn.
- **To record exactly from a beat,** set the playhead a tick before, then record, play and the control's value in one call; punch-out ends it exactly. A value changed
  on the way lands up to a tenth of a second late, so a step gets a recording of its own.
- **A control without automation keeps its first recorded value ever after.** Recording half a beat of nearly its present value first makes it go back to that.
  The tempo always goes back by itself. Undoing one step of two can leave the control itself where the recording had it: Main could stay silent.
- **In the last hundredths of a beat before automation jumps** (from about 0.018 at 120 BPM) Live does not show a device's control anew with the playhead there: it keeps
  what it showed before. Faders are not affected. `automate` therefore looks 0.05 beats before the end; before, it could call a right line wrong.
- **A control's default is what a double click gives, not what a new device starts with:** a new Operator has 23 controls elsewhere, its filter at 12 kHz and not at 500 Hz.
  Switches and lists have no default. A rack's macros have the values they were saved with.
- **Macro variations** can be stored (at the end only), chosen, recalled and deleted by a script, but Live gives it neither their names nor what a macro moves. Only macros
  that move something are stored. Fewer visible macros: the hidden ones keep their value and what they move; Live goes 1, 2, 4, 6 ... 16.
- **How exact it sounds, measured on the captured audio of Main:** a tempo in steps moved no click at all (24 of 24 within 0.1 ms over three changes). Of
  warped audio only the end was measured, right too. Sliding from 90 to 150 over 8 beats ends 5 ms late, and stays so. Main's fader and a Utility on Main came out within 0.1 dB of the control's
  reading all along the line. The notes of armed tracks and the clips stay as they were. `ask levels` read the same peak for Main as the file holds.
- **What a hand can do while it records:** a value moved by hand is recorded too and holds until the next change; the playhead put back records over what is before; with
  the loop on, Live never arrives; with recording off, the control stays off its automation. The script notices each of them within a tick.
- **A set can listen to itself:** an audio track with the input "Resampling", armed, monitoring Off, records Main. On a new track ask for the input a moment after making it: in the same call the list did not hold it yet.
- **Recording writes automation unless Automation Arm is off,** and it is on by default. Every knob or mute changed while
  recording then replays forever. The `record` and `take` questions switch it off first.
- **Automation in the Arrangement cannot be deleted by a script.** Deleting the clip leaves it, and so does a clip without
  automation put over it. The cure for a track that has it: delete the track and make it again. So `render --fast` writes
  into copies of the seats ("NAME ~export") and deletes the copies.
- **A script can write automation only into a Session clip.** Copying the clip into the Arrangement (`place`) takes it along, onto the track: it stays there when the copy
  is deleted and when a clip without automation is put over it. `automate` uses that: an empty clip carries the automation, and the track's own clips, set aside
  beyond the end meanwhile, come back over it.
- **On a MIDI track without an instrument it is the other way round:** its fader is a MIDI controller, which belongs to the clip and goes with it. Test automation on tracks that sound.
- **Live leaves the automation behind when the Session clip plays a long file** (a minute; four seconds are fine). A clip may run on past its file's end, so a short silent file will do.
- **The control under the playhead can be read while Live is stopped:** it follows a moment after the playhead was moved.
- **Never replace or delete a sound file that Live has used since it was started:** it goes on with what it remembers of it (length, content), later sticks at
  "Sample Analyzing..." 0 %, and crashed when that was cancelled. A changed file gets a new name.
- New points replace what lay between the first and last of them; the rest stays, so `clear` first to start over. A ramp is straight
  in the control's raw value, not in dB or Hz.
- **A control set by the script holds against automation,** playing or stopped, until Re-Enable Automation (`where` with `reenable`).
  A plain set while Live is stopped would fall back as soon as the playhead moves; the script therefore touches and releases the
  control as a hand does. Answers for volume, pan and macros say `automated` when the control has automation.
- **A control set to the value it has already is not held:** Live takes it for untouched, and the automation goes on. The script gives it another value first, in the same touch.
  Whether it is held (`automation_state` 2) can be read only in the next question. A copied track does not take the hold along.
- **When an Arrangement recording stops, Live gives every held control back to its automation,** on all tracks. So a value set by hand over automation is lost after a render in real time;
  one with `--fast` leaves it.
- **A control inside a rack that a macro drives cannot be automated itself:** its automation stays listed but does nothing (`is_enabled` is false).
- **There is no call from a shown value back to the number,** so `params` with `to` halves the range until Live shows what was
  asked. Controls shown as something else than a number, such as Balance ("25L"), need `set`.

- **A device's A and B** (Live 12.3): changing over takes effect within the call, so both can be read in one question. B is the device as it was loaded until
  something is changed or written there. Main has no A/B itself, its devices do. Changing over is an undo step.

## Tracks, clips and recording

- **Left alone, Live takes a run of script changes as one undo step,** even when they are seconds apart. The questions that edit tracks
  and clips now mark their own step, so one undo takes back one of them. Knobs, faders, sounds and routing do not, and still run together.
- **Take lanes hold versions of a part** (`versions`): they make no sound. A script can make and name a lane and put new clips on it, but not delete one.
  Do not hand a lane's clip to the track's own calls: copying one gave a clip of the track instead, and deleting one deleted a clip of the track. So versions are
  written note by note.
- **Grooves come from the browser** (`groove`): packs > Core Library > Grooves, 219 files, and the User Library's own. Loading one puts it in the set's pool, from
  where `clips` can put it on a clip. A script cannot take one out of the pool again, only undo the loading. The amount for the whole set goes to 131 %.
- **Several instruments on one track** (`layers`) are chains of one Instrument Rack. A device can be moved into a chain as well as onto a track. The rack is put together on a
  track of its own and moved to its place, since a track takes no second instrument, not even an empty rack beside the first. A chain cannot be deleted by a
  script, so taking a layer out builds the rack anew. A chain without a name of its own goes by its device. Not looked at: what becomes of automation drawn for a
  device that is moved.
- **A MIDI port that comes or goes during a bounce ends it:** "Rendering stopped due to an internal error". Made to happen on purpose (5 of 8 long bounces); any
  app that opens a port will do. The script inside Live answers all the while and the clip looks bounced, so `bounce-track` now looks for the alert, closes it and
  tries again. Live also crashed once a few seconds into a bounce, not long after such an alert; that was not seen again. Freezing a track is given up the same way
  (`freeze-track` tries again); Live can call the track frozen a second before its alert comes up. An export is safe: Live puts the ports off until it is done.
- **A frozen track takes a script's changes and plays on as before.** Notes, knobs and even a new device were accepted, and were heard only after unfreezing. The questions
  that change a track's notes or devices now refuse on a frozen one ("frozen": true). Fader, pan, mute and sends work. A track on monitoring In cannot be frozen.
- **A script cannot select a clip in the Arrangement.** Showing a clip opens it in the clip editor and leaves the selection as it was, so a menu row for clips works on whatever
  was selected before: `Extract Groove(s)` once took seven grooves instead of one. A clip the script has just copied is selected, until the playhead is moved. `extract-groove`
  uses such a copy, past the end of the song and with a name of its own, and knows by that name that the groove is the right one. Proven by sound: off-beats 0.09 beats late
  in the source made a straight clip's off-beats 45 ms late at 120 BPM.
- **Consolidate for one track alone is out of reach** for the same reason: `Select Loop` takes every track. Join MIDI clips with `clips act=join`, bounce a track of recordings.
- **Live gives its script no call to make a group.** `Edit > Group Tracks` does it, but the row reads only "Group", greyed, unless a track header has Live's keyboard;
  selecting a track from the script, or `focus` on the Session view, leaves the keyboard on a clip slot. Setting the header row's own focus (`pick … --keyboard`) works in
  both views with Live behind. Further headers join the selection with `pick … --too`; the list goes on reporting one row, so ask the script (`groups`, "selected").
- **A grouped track plays into the group only if it played to Main before.** One sent to a bus keeps going there, past the group's fader (`group-tracks` names it under "past").
- A track that the script makes right after a group's last track stands outside the group. A group has no arrangement clips, and asking for them is an error.
- **While macOS asks something on the screen** (may an app use the media library ...), another app's file panel does not come up, and the app hangs behind it. `export` and
  `live-save-as` now look first and say what is being asked.
- **Only Compressor lets a script choose what its side chain listens to** (`sidechain`). Gate, Glue Compressor, Auto Filter, Multiband Dynamics and Roar have the switch
  ("S/C On" in `params`) but no call for the source. One pad of a Drum Rack can be the source too ("Kit | Kick | Post FX"). Live lists a new source's channels only
  after the call that chose it, so the channel takes a second question. Proven by sound: a tone went 20 dB down under every beep of another track, also in the file
  that `bounce-track` makes.
- **A script can copy a device with its settings** (`Track.duplicate_device`, the copy stands right behind), but no instrument ("Can not duplicate
  instrument"): for that `move_device copy=true` copies the whole track, takes the instrument from it and deletes it.
- **Live ends its undo step at every `duplicate_track`,** also inside a step a script has marked. `split` therefore makes all its copies first and
  answers `undo_steps`: that many undos take it back whole.
- **A copy of a track listens to the same MIDI input as the original,** so what is played live sounds twice: `split` sets the copies to "No Input".
- **Live's own call for a pad onto a track copies the sound and no notes** and leaves the pad in the rack. `pad_to_track` takes the Arrangement's notes over as well,
  to the note the pad plays (60 as a rule). A choke group is lost, since it works only inside one rack: the pads of a sliced recording share one, so pieces that
  cut each other off then ring on. The answer says so.
- **Bounce Track in Place makes no file when every clip is muted,** and says nothing; `bounce-track` now refuses that instead of waiting ten minutes.
- **Live never holds the same pitch twice at one place.** Of two notes that start together one stays, and a later one cuts the earlier short. So there is no
  need for Logic's Delete Duplicates, but quantizing can lose notes: `edit` then says how many (`lost`).
- **An Arrangement clip has no settable start.** `clips` moves one by copying it to the new beat and deleting the old one. It cuts one by
  copying it to an empty place far to the right, setting the copy's two ends, and copying that back.
- **A recording that is not warped cannot be cut by a script:** the copy gets its whole length back. A clip that repeats its loop cannot either.
- **Live never keeps two notes of one pitch at one place in a clip,** also after a quantize: nothing needs deleting as in Logic.
- **Notes changed in one go do not get in each other's way:** a clip of repeated notes can be turned back to front with every note, its chance and its velocity
  kept, as long as all are handed back to Live in one call. A note that hangs over the end of the stretch is cut there first.
- **Capture with Live stopped changes the set's tempo:** 120 became 100.5. Read the tempo first if it matters. "could" stays
  true after music has been played, so it does not say that anything new is waiting.
- **A new track offers its list of inputs a moment later,** so setting one up takes two passes.
- **A take's notes need a second question** a moment after stopping: Live finishes the clip only then. The clip's start marker is
  not at 0, so a note's beat is clip start + note start - start marker. A note sounding at the take's first beat gets a short copy,
  which `take` leaves out.
- **Loop, punch and record quantization spoil a take.** With the loop on, notes come out doubled or moved; punch-out drops what
  comes after it; punch-in alone starts the clip there; record quantization moves notes. `take` switches them off while it runs,
  names them in `set_aside`, and puts them back at the end. The metronome, a muted track and monitoring Off do no harm.
- **A solo on another track silences a take made from a track's output:** the soloed-out source sends no notes. Not tried with
  a real MIDI port.
- **Live moves the playhead between calls, not inside one.** `where` answers with the old place, `marks` works over several
  ticks (ask again half a second later), and `Song.loop` reads old in the call that set it.
- **Live starts from its own start time, not from the playhead.** `play` with a beat and `where` with `beat` set both.
- **Routing one track into another:** set the source's `output` to the target's name and the target's monitoring to In. A Utility after an
  instrument gives a track its own Output, Mute and width.
- **All tracks take live notes at once.** None has to be selected, unlike Logic's stack.

- **A playhead set by a script moves only after the call.** An edit asked in that moment read the old place and later went back to the wrong one. The script now
  remembers for a few ticks where it is to be.
- **A clip copied into the Arrangement plays its loop once;** a longer one is several copies. A copy that must end earlier becomes a clip without a loop.

- **A note's chance and velocity variation are thrown anew each time it plays:** of 240 notes at 0.5 another track recorded 133, at velocities 50 to 79 for 80
  with `vary` -30.

- **A Drum Rack's `copy_pad` adds to what the other pad has** (both then sound, the pad is called "Multi"): empty it first. The copy sounds the same and keeps its choke
  group. A pad gets another key by `in_note` of each of its chains; the notes in clips stay where they were.

## Audio files and warping

- **A recording becomes an instrument without the window:** a script loads any file into Simpler (`sampler`). Live likes to take a short recording for a loop and then
  plays it at the set's tempo; `sampler` switches that warping off, and the notes give the recording back exactly (checked against the file, also an octave up).
- **Live finds a file's attacks after it has loaded it,** 1 to 8 s later, and writes them to a `.asd` file beside the recording. Simpler takes 64 slices; the last
  one then holds all the rest. A slice that cuts off another one starts 1 ms late.
- **Turning a Simpler into drum pads in the same step that loads its recording crashed Live 12.4.17.** In the next question, a moment later, it worked every time.
- **Converting a recording to notes needs no menu:** the script has a call for it. Live numbers the new track's name by its place ("31-Melody to MIDI"), so the name
  changes when a track before it goes.
- An audio file comes into Session warped, looping and at gain 0.4, which is 0 dB. Live writes a `FILE.asd` beside the source file.
- **Warping pins a recording to the grid:** six clicks at uneven times came out exactly 2 s apart. Between two points the tempo must be 20 to
  999. Finding the beats is not part of it.

- **Slices:** `Sample.move_slice` stops 10 ms before the neighbor, the first slice cannot be moved or taken out, and `reset_slices` does nothing for cuts all set by hand.

## MIDI ports and senders

- **Live drops notes stamped with time zero.** The sender's port can stay unheard afterwards until it is made anew. It does not happen on every start of
  Live, and why was not found. Always stamp the real time.
- **A sender that makes its own port waits 2 s before it plays:** a track hears a new source 1.6 to 1.7 s after it appears, and
  earlier notes are lost with no error.
- **An absent port reads as no input and comes back by itself.** Live offers a port only while its source exists and remembers
  a track's choice by name, channel kept.
- **Two sources with one name:** only the first is heard. Never make a stand-in named like an app's port while that app runs.
- Live's "MIDI Track In Indicator" moves also for notes it then drops.
- **Controllers reach the script only from the port chosen as its Input** in Live's settings, which has not been tried. Until then
  whoever plays sends `knobs` questions, which arrive within a tenth of a second.

Measurements: [sets-and-settings.md](reference/sets-and-settings.md).

## Sets: opening and saving

- **Saving with no screen:** Live is asked to open the set it has open, asks whether to save, and the script answers. It then
  loads the set again: about 11 s, and playing stops.
- **A set that has a file saves with one menu row** and no question. A copy of an `.als` inside its project folder opens as a normal set
  of that name, which is how `live-open --new` makes one.
- **A set saved while its main volume stood at silence opens silent.** The main volume is part of the set.
- **After a crash Live asks whether to recover** before anything else, and the script does not answer until that is settled.
  Yes did not bring changes back, and once brought another set. Answer No (`live-recover --no`) and open the set again.
- **Quitting** a saved set asks nothing, even with downloads running. A never-saved one asks to save "Untitled".
- **A set file is XML packed with gzip** and can be read without Live (`set-info`). Writing into a copy worked once; do not
  trust an edit until Live has reported it. The tempo stands in two places, and only its automation envelope counts.
- **Live's output on "Use System Device"** follows the Mac's output, so no alert like Logic's when headphones come and go is
  expected. That has not been watched.

## Sounds, seats and packs

- **A seat can have several tracks** on the same port and channel ("SEAT", "SEAT quartet", "SEAT short"). One is unmuted at a
  time, and all keep receiving the notes, so nothing is re-sent when the style changes. A note that sounds while its track is muted is cut.
- **Section racks switch style with the knob "Articulation", quartet racks crossfade with "Technique".** Positions, levels and
  ranges: [orchestra-sounds.md](reference/orchestra-sounds.md).
- **The quartet racks choose the instrument by pitch,** not by seat: a trumpet at B flat 4 was heard as a horn.
- **Live's Reverb filters out most of an orchestra as it comes:** 1.2 s, with an input filter around 830 Hz.
- **A pack's shown size is its size unpacked;** the download is about half. Finished downloads install with the screen locked.
  Finding and fetching a pack: [packs.md](reference/packs.md).

## The script inside Live

- **Live reads a script only when it starts.** Choosing it again in the settings starts the old code. `apps/ableton/commands/reload` loads new code
  into the running Live.
- It is asked over UDP at 127.0.0.1:19741, about ten times a second. A message carries at most 9216 bytes on this Mac, so
  anything over 8000 goes through a file.
- `heard` keeps the last 400 style, knob, sound and mute questions with their times: for checking what another program really sent.
- What is official and what only works, and how a whole request runs: [script.md](reference/script.md).

## Pressing things in Live's window

- **Nearly every control has an identifier that does not change with its label** (`see --ids`: `#Transport.TapTempo`). Prefer
  `"id"` to the name. The audio device and language pop-ups have none.
- **Pop-up lists are windows of their own.** In Settings they close as soon as Live is not in front: bring it forward, press the pop-up and
  the row in one breath. Elsewhere they open with Live behind. They take no cancel: a second press closes them. The chosen row starts with "✔ ".
- **Number boxes take no value,** only steps up and down. `hands set` steps them and reads back.
- **"Export" answers a press with an error** because the save panel is already up. The tool takes that as done.
- **Live calls its main window a dialog while it starts.** The tool's guard knows.
- `Live > Settings...` has three dots, not "…". Its shortcut works in every language.
- Each track in the Session mixer is a Group named after it (`--in "Group:Flute"`), also when scrolled out of view.
- **The clip view of the clip that `show` opened can be pressed too,** with Live behind: Reverse, Commit Groove, /2 and ×2, and the pages by their names. Its controls
  are there only while it shows the page they are on.
- **Reverse writes the whole file backwards** into Samples/Processed/Reverse and lets the clip play the same part of it; pressed again the clip has its first file back.
- **Commit Groove at a groove amount of 0 takes the groove off the clip and writes nothing.**
- **A device's own "Save Preset" button works with Live behind and without typing:** the file takes the device's name, so name the device first. Live then holds the
  name open for editing in its browser; moving its keyboard elsewhere (`show` with `focus`) closes that. Afterwards the device carries the preset's name.
- **Saved sounds are only under `user_library` in the browser,** not among `sounds` or `instruments`. Live may sort one into a folder of its kind ("Orchestral").
- **The tracks of another set are out of a script's reach:** the browser gives an `.als` file as one loadable item with nothing inside it, and loading it does nothing (no error either).
- **Menu rows for a clip are greyed** while Live's keyboard is elsewhere: `show` with `"focus": "Session"` first.
- **A knob of a plug-in may not take a shown number** (`params` with `to`): Rate of TAL BassLine 101 answers "is not set by a shown number", and then nothing of that
  question is set. Give it with `set`, 0 to 1. All 50 knobs of a preset in one `set` take 0.1 seconds.

## Not known yet

- How clean the stems are on a song with voices, and a style change in the middle of a held note, by ear.
- Whether notes placed early, each by its own lateness, also sound better by ear, and on another passage than the one they were measured on.
- Adding tracks or devices by writing the set file, or a clip not copied from another set.
