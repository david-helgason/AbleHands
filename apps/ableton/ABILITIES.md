<!-- Written by checks/abilities.py. Do not edit: change abilities.json, or the recipe, command or question itself. -->
# Ableton Live: what AbleHands can do

Most of this goes through a control script that runs inside Live, so it works with Live behind other windows. What a script cannot reach is done by pressing Live's own controls.

Seen on Live 12.4.17 Suite, on one Mac. What was learned about the app, and where it stops, is in [LEARNINGS.md](LEARNINGS.md).

## What you can ask for

### Set Live up

- **Get Live from nothing to tracks that are ready to play, in one command**<br>[`live-setup`](commands/live-setup)
- **Say whether Live is listening on the right port and channels, and put it right**<br>[`live-ready`](commands/live-ready) · `ask ready` · `ask setup`
- **Make the open set match a seat plan: tracks, sounds, inputs, faders, knobs**<br>[`live-seats`](commands/live-seats)
- **Turn on a MIDI input port in Live's settings**<br>[`live-port`](commands/live-port)
- **Read the audio settings; change the output device or the buffer size**<br>[`live-audio`](commands/live-audio)
- **Answer the recovery question after a crash**<br>[`live-recover`](commands/live-recover) · `ask dialog`
- **Wait until freshly loaded sounds really sound**<br>[`sounds-ready`](commands/sounds-ready)

### Sets and files

- **Open a set, or make a new one for a song**<br>[`live-open`](commands/live-open)
- **Save the open set, also with the screen locked**<br>[`live-save`](commands/live-save)
- **Save the open set at a path you choose**<br>[`live-save-as`](commands/live-save-as)
- **Keep a version of the set before changing it; list the kept ones and Live's own backups**<br>[`set-versions`](commands/set-versions)
- **Copy every file a set refers to into its folder, to move or share it**<br>[`collect`](commands/collect)
- **List the recordings, samples and packs a set needs, and what of it is missing on this Mac**<br>[`set-info`](commands/set-info)
- **Say what a set file holds without opening Live**<br>[`set-info`](commands/set-info)

### Sounds and mixing

- **Find an instrument or preset by name and load it on a track**<br>[`live-sound`](commands/live-sound) · `ask find` · `ask sound` · `ask browse`
- **Turn knobs while another program plays the music, evenly from one value to another over given stretches**<br>`ask glide`
- **Tie a sound's knobs to MIDI controllers, so that a hand on a controller, or another program, turns them at once**<br>`ask tie`
- **See which packs Live offers, and download and install one the user has said yes to**<br>[`fetch-pack`](commands/fetch-pack)
- **Change how a seat plays while it plays: tremolo, pizzicato, spiccato**<br>[`live-style`](commands/live-style) · `ask style`
- **Set volume, pan (left and right by themselves too), mute, solo and sends, and the level of the metronome**<br>`ask volume` · `ask pan` · `ask mute` · `ask solo` · `ask sends` · `ask main`
- **Read or turn any control of any device**<br>`ask params` · `ask device` · `ask knobs` · `ask macro`
- **Put one control, or all of a device's, back to its default and see what changed**<br>`ask params`
- **Store a rack's macros as a variation, recall, replace or delete one; show more or fewer macros**<br>`ask rack` · `ask macro`
- **Choose what a device keeps beside its knobs: Hybrid Reverb's rooms, Wavetable's wavetables, Drift's modulation, Roar's routing, voices, bend ranges**<br>`ask settings`
- **See which devices delay their track, and by how much**<br>`ask latency`
- **Add, remove or switch off one of Live's own devices**<br>`ask insert` · `ask remove` · `ask bypass`
- **Load a plug-in of another maker onto a track as its instrument or an effect, turn the knobs it shows to Live, and choose among the presets it offers to Live**<br>`ask sound` · `ask insert` · `ask params` · `ask presets`
- **Save what a track plays through as a sound of your own, to load on any track**<br>[`save-sound`](commands/save-sound) · `ask sound_copy`
- **Freeze a track so that it costs no computing, and unfreeze it**<br>[`freeze-track`](commands/freeze-track) · `ask frozen`
- **Put tracks into a named group, take one apart, fold it**<br>[`group-tracks`](commands/group-tracks) · `ask groups`
- **Layer several instruments on one track, set each layer's volume and pan, and take one out onto its own track again**<br>`ask layers`
- **Let one track duck another: point a Compressor's side chain at a track, or at one pad of its drum kit**<br>[`sidechain`](commands/sidechain) · `ask sidechain`
- **Keep two settings of a device, change between them and see what differs (Live's A/B)**<br>`ask compare`
- **Move or copy a device along its track or to another one, with its settings**<br>`ask move_device`
- **Read the highest level every track and Main have reached, in dB, see what went over 0 dB, and start anew**<br>`ask levels`
- **Read how loud each track is and how hard the audio engine works**<br>`ask meters` · `ask load`

### Tracks, clips and notes

- **Hand tracks to the user, keep everything else off them, and say what they changed there**<br>[`yours`](commands/yours) · `ask yours`
- **Make, rename, duplicate and delete tracks**<br>`ask new` · `ask rename` · `ask duplicate` · `ask delete`
- **Choose where a track's signal comes from and goes**<br>`ask route` · `ask monitor` · `ask arm`
- **Write notes into a clip or the Arrangement**<br>`ask clip` · `ask arrange`
- **Read, quantize and transpose the notes of a clip; make them louder, softer, earlier or later, or one velocity for all; give them a swing, make them shorter or legato, their velocities closer together or further apart; loosen them a little by chance; a velocity ramp, a loudest velocity, upside down, back to front; all of it also for one stretch**<br>`ask notes` · `ask edit`
- **Change the notes of one, several or all tracks over some bars or the whole piece: transpose, a crescendo across clips, softer, tighter, looser, legato**<br>[`edit-notes`](commands/edit-notes)
- **Make notes play only sometimes, or with a velocity that changes each time**<br>[`edit-notes`](commands/edit-notes) · `ask edit`
- **Read all notes back out of the Arrangement, with edits made in Live**<br>[`read-notes`](commands/read-notes)
- **Draw a fader's, a send's or any device control's changes over a track in the Arrangement, without playing, and read them**<br>[`automate`](commands/automate)
- **Give some bars a tempo of their own, or slow down or speed up over some bars; automate Main, a group or a return (Live plays those bars once meanwhile)**<br>[`automate`](commands/automate) · `ask ride`
- **Fade the whole piece out at its end**<br>[`fade-out`](commands/fade-out)
- **Draw a control's changes over a Session clip**<br>`ask automate` · `ask automated`
- **Copy a Session clip into the Arrangement**<br>`ask place`
- **Keep several versions of a track's part and go back and forth between them**<br>`ask versions`
- **Add empty bars, remove or repeat a stretch of the whole Arrangement, or change its time signature somewhere**<br>[`arrange-time`](commands/arrange-time)
- **Make an empty clip; move, copy, split, trim, join, stretch, mute and delete clips in the Arrangement; copy the notes of some beats elsewhere**<br>`ask clips`
- **Write the repeats of a looped clip out into one clip, to change them one by one**<br>`ask clips` · [`edit-notes`](commands/edit-notes)
- **Set one Arrangement clip's name, color and groove, and a recording's gain in dB, transpose, tuning and warp mode**<br>`ask clips`
- **Give clips a swing: find a groove in Live's library, load it, set how strongly it counts, see which clips carry it**<br>`ask groove` · `ask clips`
- **Take the feel of a clip as a groove for other clips, or write a groove into the clip itself**<br>[`extract-groove`](commands/extract-groove) · [`commit-groove`](commands/commit-groove) · `ask groove`
- **Fade between two sets of tracks with the crossfader**<br>`ask crossfade`
- **Put one pad of a Drum Rack on a track of its own, with its sound and its notes**<br>`ask pad_to_track`
- **Copy a drum pad to another, empty one, or have another note play it**<br>`ask pad`
- **Split a track at a note (left hand, right hand), or give every note or drum pad a track, all with the same sound**<br>`ask split`
- **Bring a recording to a peak level, cut the silence out of it, fade it in and out, make it longer or shorter at the same pitch, or play it backwards**<br>[`clip-audio`](commands/clip-audio)
- **List the tracks that hold no clip, and delete the ones you name**<br>`ask unused`
- **Set a clip's colour, launch mode and launch quantization**<br>`ask clipset`
- **Add, start, keep and remove scenes; give a scene a tempo and time signature of its own; lay scenes out one after the other as a song in the Arrangement**<br>`ask scenes`

### Play and record

- **Play from a beat, stop, set the tempo, loop and time signature**<br>`ask play` · `ask stop` · `ask tempo` · `ask where`
- **Start and stop Session clips**<br>`ask launch`
- **Make, name, remove and jump to locators**<br>`ask marks`
- **Record what is played into a track**<br>`ask take`
- **Loop that take on another track with another sound**<br>[`loop-take`](commands/loop-take)
- **Keep what was just played, though nobody pressed record**<br>`ask capture`
- **Take back or redo Live's last step**<br>`ask undo` · `ask redo`
- **Select a track, open a clip, show a part of the window, zoom**<br>`ask show` · `ask zoom`

### Audio in and out

- **Bring a MIDI file into the set, at a beat if you like: each part on a new track, or on the track you name; its tempo changes too**<br>[`import-midi`](commands/import-midi)
- **Write all tracks, some of them or some bars to one MIDI file**<br>[`export-midi`](commands/export-midi)
- **Turn a notes file or MIDI file into audio, with one file per seat if wanted**<br>[`render`](commands/render)
- **Run Live's own export: WAV, AIFF or FLAC, any track**<br>[`export`](commands/export)
- **Give one track, or one clip of it, as an audio file and leave the set as it was**<br>[`bounce-track`](commands/bounce-track)
- **Split a recording into vocals, drums, bass and the rest**<br>[`stems`](commands/stems)
- **Make a recording playable from notes, whole or cut into slices at its attacks, in equal parts or at given seconds, also as drum pads**<br>[`sampler`](commands/sampler) · `ask sampler`
- **Move or take out single slices of such a recording, or put them back**<br>`ask sampler`
- **Turn a recording into notes, by Live's own estimate**<br>[`audio-to-notes`](commands/audio-to-notes) · `ask to_notes`
- **Put a recording into the set, and pin it to the grid**<br>`ask audio` · `ask warp`

For anything else, `ask` sends one question to the script and `reload` loads its newest code. The commands above also use these questions themselves: `state`, `version`, `stage`, `unstage`, `hold`, `companion`, `bus`, `record`, `remap`, `heard`. `explore` is for studying Live and is off.

## Commands

Run from the repository's root. The rest of what each one takes and answers is at the top of its file.

| Command | Does | Call |
|---|---|---|
| [`apps/ableton/commands/arrange-time`](commands/arrange-time) | Add, remove or repeat a stretch of the whole Arrangement, or change its time signature somewhere | `arrange-time` |
| [`apps/ableton/commands/ask`](commands/ask) | One question to the AbleHands script inside Live: apps/ableton/commands/ask '{"ask": "state"}' or apps/ableton/commands/ask state Prints the JSON answer; exit 2 when nothing answers | `ask` |
| [`apps/ableton/commands/audio-to-notes`](commands/audio-to-notes) | Turn an audio recording into notes with Live's own conversion | `audio-to-notes` |
| [`apps/ableton/commands/automate`](commands/automate) | Draw a control's changes over Live's Arrangement, and read them: without playing on tracks, by playing the stretch once on Main, groups and returns | `automate` |
| [`apps/ableton/commands/bounce-track`](commands/bounce-track) | One track of the Arrangement as an audio file, by Live's own Bounce Track in Place | `bounce-track` |
| [`apps/ableton/commands/clip-audio`](commands/clip-audio) | Bring a recording in Live's Arrangement to a level, cut the silence out of it, fade it in and out, stretch it, or play it backwards | `clip-audio` |
| [`apps/ableton/commands/collect`](commands/collect) | Copy the files a Live set refers to into its project folder (File > Collect All and Save), so the folder can be moved or handed to somebody else | `collect` |
| [`apps/ableton/commands/commit-groove`](commands/commit-groove) | Write a clip's groove into the clip itself, so that it plays that way without the groove | `commit-groove` |
| [`apps/ableton/commands/edit-notes`](commands/edit-notes) | Change the notes of one, several or all tracks in Live's Arrangement, over some beats or the whole piece, however the parts are cut into clips | `edit-notes` |
| [`apps/ableton/commands/export`](commands/export) | Live's own export (File > Export Audio/Video...), driven through bin/hands: many times faster than real time, and Live need not be in front | `export` |
| [`apps/ableton/commands/export-midi`](commands/export-midi) | Write the notes of Live's Arrangement to one MIDI file, a track of the file for each track of the set | `export-midi` |
| [`apps/ableton/commands/extract-groove`](commands/extract-groove) | Take the timing and the accents of a clip as a groove, so that other clips can play with the same feel | `extract-groove` |
| [`apps/ableton/commands/fade-out`](commands/fade-out) | Fade everything out at the end of a piece in Live's Arrangement, without playing | `fade-out` |
| [`apps/ableton/commands/fetch-pack`](commands/fetch-pack) | Download and install one of Live's packs, by its exact name, and end when it is there | `fetch-pack` |
| [`apps/ableton/commands/freeze-track`](commands/freeze-track) | Freeze a track of the open Live set, so that it plays from audio and costs no computing, or unfreeze it | `freeze-track` |
| [`apps/ableton/commands/group-tracks`](commands/group-tracks) | Put tracks of the open Live set into a group with a name, or take a group apart | `group-tracks` |
| [`apps/ableton/commands/import-midi`](commands/import-midi) | Bring a MIDI file into Live's Arrangement, a clip for each of its parts | `import-midi` |
| [`apps/ableton/commands/live-audio`](commands/live-audio) | Live's audio settings: read them, or change the output device or the buffer size | `live-audio` |
| [`apps/ableton/commands/live-open`](commands/live-open) | Open a Live set in the running Live, with no screen: apps/ableton/commands/live-open SET.als [--discard] apps/ableton/commands/live-open --new NAME [--from SET.als] | `live-open` |
| [`apps/ableton/commands/live-port`](commands/live-port) | Does Live take notes from a MIDI input port? apps/ableton/commands/live-port PORT [--enable] | `live-port` |
| [`apps/ableton/commands/live-ready`](commands/live-ready) | Is Ableton Live listening on these seats? apps/ableton/commands/live-ready PORT NAME:CHANNEL[:INSTRUMENT] ... [--fix] apps/ableton/commands/live-ready --state | `live-ready` |
| [`apps/ableton/commands/live-recover`](commands/live-recover) | After Live crashed: is it asking whether to recover, and answer it | `live-recover` |
| [`apps/ableton/commands/live-save`](commands/live-save) | Save the Live set that is open: apps/ableton/commands/live-save ["title text" --menu] | `live-save` |
| [`apps/ableton/commands/live-save-as`](commands/live-save-as) | Put the open Live set at a path of your choosing, and have it open from there | `live-save-as` |
| [`apps/ableton/commands/live-seats`](commands/live-seats) | Make the open Live set match the seat plan (apps/ableton/commands/plan.py says where it is looked for) or another file: apps/ableton/commands/live-seats [FILE] [--port NAME] [--look] | `live-seats` |
| [`apps/ableton/commands/live-setup`](commands/live-setup) | Everything needed for Ableton Live to play the seats, in one command | `live-setup` |
| [`apps/ableton/commands/live-sound`](commands/live-sound) | Sounds on a seat in Live, by name: apps/ableton/commands/live-sound --find WORDS... instruments and presets in Live's browser whose name holds every word apps/ableton/commands/live-sound SEAT NAME\|PATH load that sound on the seat's track in place of its instrument apps/ableton/commands/live-sound SEAT PATH --dress JSON and its device gets these knobs and this name: {"called": "Acid Saw", "set": {"Cutoff": 0.25}} (0 to 1 of a knob's way) apps/ableton/commands/live-sound SEAT what the seat's track holds now | `live-sound` |
| [`apps/ableton/commands/live-style`](commands/live-style) | Change how a seat plays while it is played live: apps/ableton/commands/live-style SEAT STYLE [--seats FILE] apps/ableton/commands/live-style SEAT (lists the seat's styles) | `live-style` |
| [`apps/ableton/commands/loop-take`](commands/loop-take) | Loop what was just recorded on another track, for "record what I play, loop it, try it on the strings" | `loop-take` |
| [`apps/ableton/commands/read-notes`](commands/read-notes) | The notes as they now stand in Live's Arrangement, per seat, so that edits made in Live can come back | `read-notes` |
| [`apps/ableton/commands/reload`](commands/reload) | Loads the installed script's new code into the running Live without restarting it (needs the explore marker file; see remote-script/AbleHands/__init__.py) | `reload` |
| [`apps/ableton/commands/render`](commands/render) | Render notes through the Live set's seats to an audio file, with no export dialog | `render` |
| [`apps/ableton/commands/sampler`](commands/sampler) | Make a recording playable: load it into Live's Simpler on a track, whole or cut into slices | `sampler` |
| [`apps/ableton/commands/save-sound`](commands/save-sound) | Save what a track of the open Live set plays through as a sound of your own, to load on any track | `save-sound` |
| [`apps/ableton/commands/set-info`](commands/set-info) | What a Live set file holds, read from the file itself: Live need not run, and nothing is changed | `set-info` |
| [`apps/ableton/commands/set-versions`](commands/set-versions) | Keep a version of a Live set before changing it, and list the ones there are, Live's own backups too | `set-versions` |
| [`apps/ableton/commands/sidechain`](commands/sidechain) | Let one track duck another: point a Compressor in Ableton Live at the track it listens to | `sidechain` |
| [`apps/ableton/commands/sounds-ready`](commands/sounds-ready) | Wait until the sounds really sound: a freshly loaded one can stay silent for a minute or two | `sounds-ready` |
| [`apps/ableton/commands/stems`](commands/stems) | Split a recording into stems with Live's own separation | `stems` |
| [`apps/ableton/commands/yours`](commands/yours) | The tracks of the open Live set that the user edits, and what they changed there | `yours` |

## Questions to the script inside Live

`ableton/ask '{"ask": "volume", "track": "Flute", "value": 0.7}'` prints a JSON answer. What stands in [brackets] can be left out.

| Question | Does |
|---|---|
| `solo`, `arm` | solo or record arm: track=NAME [on=true\|false]; solo with only=true takes every other track's solo off |
| `arrange` | notes into the Arrangement: track=NAME start=BEAT length=BEATS notes=[[pitch, start, duration, velocity], ...] |
| `audio` | an audio file on an audio track: track=NAME path=/full/path and slot=N (Session) or at=BEAT (Arrangement). [warp=true\|false] [gain=0..1] [name=TEXT]. Without path: lists the track's audio clips. delete=true with slot= or at= removes one. |
| `automate` | a control's changes over a Session clip: track=NAME slot=N [device=N\|NAME\|"mixer", the default: Volume, Pan, a return's name for its send] control=NAME points=[[beat, value or "-24 dB"], ...] (ramps; step=true holds each until the next); clear=true removes; at=[beats] reads arrangement=true instead of slot=: the same over the Arrangement, points at the song's beats, clips there or not; until=BEAT holds the last value that far. a value "now" is where the control stands at present. now=true: what the control stands at under the playhead |
| `automated` | which knobs carry automation (written by recording with Automation Arm on); the script cannot delete it |
| `browse` | names under a browser place, to find what a pack calls its sounds: in=packs [path=["Orchestral Strings", ...]] |
| `bus` | one audio track NAME (default "Mix") that every seat plays into, itself playing to Main |
| `bypass` | switches a device on or off: track=NAME [device=N\|NAME, default 0] [on=true\|false] (on=false is bypassed). Lists the track's devices and which are on |
| `capture` | Live's Capture MIDI: the notes just played into armed or monitored tracks become a clip. Without do=true only says whether Live has any |
| `clip` | writes notes into a Session clip: track=NAME slot=0 length=BEATS notes=[[pitch, start, duration, velocity], ...]. delete=true empties the slot ("deleted" is false when it was empty), or with at=BEAT removes the Arrangement clip that starts there |
| `clips` | the Arrangement's clips of a track: track=NAME lists them. act=new from=BEAT to=BEAT [name=] makes an empty MIDI clip; act=delete at=BEAT; act=move\|copy at=BEAT to=BEAT [to_track=NAME] [times=N, copy] [over=true]; act=split at=BEAT beat=BEAT; act=trim at=BEAT from=BEAT to=BEAT keeps only that; act=join from=BEAT to=BEAT makes one clip of the MIDI clips there; act=unloop at=BEAT writes the repeats of a MIDI clip out into one clip; act=mute at=BEAT [on=true\|false]; act=stretch at=BEAT long=BEATS [over=true] makes a MIDI clip that long, its notes in proportion; act=copy_notes from=BEAT to=BEAT at=BEAT [to_track=NAME] [times=N] [name=TEXT] copies the notes that start there into the clip that lies at the new place, or into a new one act=set at=BEAT set={name, color 0..69, groove (one of the pool, cannot be taken off), and for a recording gain (dB), transpose (semitones), detune (cents), warp_mode}; without set, says how they are (a recording also with its file and places: [beat, second in the file]); act=keep at=BEAT parts=[[from, to], ...] leaves only these parts of a clip, each at its place; act=refile at=BEAT path=/full/path gives "slot" or "copy_at"; a moment later act=refile at=BEAT with that slot= or copy_at= lets a recording's clip play that other file, just as long, with all its settings and warp markers (clip-audio fade uses it). long=BEATS in both questions, path or not, makes it that long, at the same pitch (clip-audio stretch) |
| `clipset` | how a Session clip starts and looks: track=NAME [slot=N] set={color 0..69, launch_mode (Trigger, Gate, Toggle, Repeat), launch_quantization (Global, None, "8 Bars" to "1/32"), legato, muted, looping, velocity_amount 0..1, groove: NAME from the groove pool}; checks all before changing any. Without slot, only color, on the track. A groove can be changed, not removed; follow actions are not offered to scripts |
| `companion` | a further track for a seat, for short notes or another sound, muted when made: seat=NAME name=NAME sound=TEXT [port=NAME channel=N]; used by live- seats and render |
| `compare` | a device's two settings, Live's A/B: track=NAME (a return, or "Main") [device=N\|NAME, default 0]. Says which one plays; use="A"\|"B" changes over, copy=true writes what plays into the other one as well (the start for a variant), differs=true lists the controls that differ, as Live shows them: [name, in A, in B]. Until something is written there the other one is the device as it was loaded. Needs Live 12.3 and a device that has it |
| `crossfade` | Live's crossfader: lists its position (-1 all A, 0 both, 1 all B) and the tracks on each side. track=NAME (a return too) side="A"\|"B"\|"none" puts a track on a side; position=N moves the crossfader. A track on no side is always heard |
| `delete` | deletes a track: track=NAME (a return track too, by its full name, "C-NAME") |
| `device` | any device's knobs: track=NAME [device=N\|NAME] -> all knobs; with set={KNOB: VALUE, ...} sets them first |
| `dialog` | what Live is asking, and (press=N) pressing its button number N, counted from 0 |
| `duplicate` | track=NAME [name=NEW NAME]: a copy right after it, with its devices, clips and settings |
| `notes`, `edit` | the MIDI clips of a track: track=NAME. Each clip is named by where it is: slot=N (Session) or at=BEAT (Arrangement). notes: lists the clips with their notes [[pitch, start, length, velocity]] (beats inside the clip); give slot= or at= for just one. chance lists notes that play only sometimes, vary those whose velocity changes from one time to the next. edit (one clip, slot= or at=): transpose=SEMITONES, quantize=GRID_IN_BEATS [amount=0..1], velocity=FACTOR or louder=NUMBER (added, may be below 0), shift=BEATS (all notes later, or earlier below 0), name=TEXT, loop=[start, end], double=true (the loop twice as long, its notes repeated), crop=true (cut to the loop, after loop=). Also fix=VELOCITY (one for all), ramp=[FIRST, LAST] (velocities in a line from from= to to=), spread=FACTOR (velocities further from 64, or closer below 1), limit=VELOCITY (none louder), swing=PERCENT with quantize (every second place of the grid that far between its neighbors: 50 straight, 67 triplets), length=FACTOR or "legato" (up to the next note), flip=PITCH (upside down around it), reverse=true (back to front), humanize={time: BEATS, velocity: NUMBER, length: 0..0.9, seed: N} (each note up to that far off, by chance, to both sides), chance=0..1 (how likely Live is to play a note, each time anew), vary=-127..127 (how far its velocity may rise, or fall below 0, each time). from=BEAT to=BEAT (inside the clip) keeps every change of notes to those that begin there; without them ramp and reverse take the loop, or start to end. Notes keep their probability, velocity spread and release velocity |
| `explore` | for learning Live's interface only: runs Python given in "code" inside Live and answers repr(result). Off unless the file below exists (make it by hand while exploring, remove it afterwards). |
| `find` | instruments, instrument presets and drum kits in the browser whose name holds every word: words=[...] [max=40]. Your own saved ones come first |
| `frozen` | which tracks are frozen, and which cannot be (monitoring In, |
| `glide` | knobs that turn along music another program plays, turned by this script about ten times a second: lines=[{track, device=N\|NAME (0), control, moves=[[from, to, VALUE, VALUE], ...]}] in seconds of the music, values as Live shows them or raw; outside its moves a knob stands where it stood. zero=the clock's time (since 1970) of the music's second 0, from=second it begins at, round=[from, to] when it goes round, until=the clock's time at which it is over by itself. No lines: over, and the knobs go back to where they stood. look=true changes nothing and says under "missing" what cannot be turned |
| `groove` | the set's groove pool: says its grooves, their settings, the set's groove amount (0 to 131 %) and which clips carry which. amount=PERCENT for the whole set; find=TEXT lists the grooves of Live's library; load=NAME puts one of them into the pool; name=NAME with set={timing, random, quantize (0 to 100), velocity (-100 to 100), base ("1/4", "1/8", "1/8T", "1/16", "1/16T", "1/32")} changes one in the pool, to=NEW NAME renames it; extract-groove makes one from a clip. A clip gets one by clips act=set or clipset. A script cannot take a groove out of the pool |
| `groups` | groups of tracks: which there are, what is in them, folded or not, and which tracks are selected. track=GROUP fold=true\|false folds one. group-tracks makes one and takes one apart: Live gives its script no call for that |
| `heard` | the last style, knobs, macro, sound and mute asks that arrived: [[unix time, question, went well], ...]; clear=true empties the list |
| `hold` | for a render: every control of track=NAME that has automation, also inside racks, stays at the value it has now: on=true. on=false gives all held ones back to their automation. copy=true: on the track's "~export" copy instead, but=[KNOB, ...] left out. Without on: lists them for every track: [name, shown, 1 or (held already) 2] |
| `insert`, `remove` | a device of Live's own (Live 12.3 or later; no Max devices), or an effect plug-in: device="plugins/NAME" insert: track=NAME device=NAME (as in Live's browser: "Utility", "EQ Eight", "Reverb") [at=N, not for a plug-in: it comes last]; remove: track=NAME device=N\|NAME |
| `knobs` | several knobs in one message: set=[[TRACK, KNOB, VALUE], ...] (each on the track's first device, or "Track Volume") |
| `latency` | which devices delay their track, in ms, the slowest track first. Live makes every other track wait for the slowest |
| `launch` | Session clips: track=NAME slot=N starts that clip (it loops if the clip loops); stop=true stops the track's clip; all=true with stop stops every clip. playing_slot in the answer: -2 stopped by a stop, -1 none |
| `layers` | several instruments on one track, all played by its notes: track=NAME lists them. add=OTHER TRACK [name=TEXT] moves that track's sound and effects in as a new layer (its notes stay behind, silent); out=N\|NAME name=NEW TRACK takes a layer out onto a track of its own; layer=N\|NAME set={volume "-6 dB", pan -1..1, mute, solo, name} changes one. A rack called "Layers" holds them; effects after it work on all of them |
| `levels` | the highest level each track, return and Main has reached, in dB behind its fader: clear=true begins (again), play, then ask; off=true ends it, as an hour does. "over" went above 0 dB: that distorts on Main only. The meters end at +6 dB. What still sounds when it begins is counted |
| `load` | how hard Live's audio engine works: average and peak, in percent of the time it has; tracks=true adds each track's share, heaviest first |
| `macro` | a knob of the track's first device (a rack's macro, e.g. "Technique", "Dynamics"): track=NAME [name=TEXT value=N]; without name, lists the knobs. "Track Volume" is any track's own fader; variation=N recalls a rack's stored settings |
| `main` | Live's main volume: read it, or set it with volume=0..1 (0.85 is 0 dB, 0 is silence). cue=0..1 is the level of the metronome and of previews |
| `marks` | Arrangement locators: list them; add={"beat": N, "name": TEXT}; remove=NAME; go=NAME moves the playhead there |
| `meters` | how loud each track is right now (0..1), by name |
| `monitor` | a track's monitoring: track=NAME state=In\|Auto\|Off (a track on In does not play its own clips) |
| `move_device` | a device to another place, with its settings: track=NAME device=N\|NAME [to_track=NAME] [at=N, 0 is first; without it the last place]. copy=true leaves the device where it is and brings a copy (within one track: right behind it, unless at says otherwise) |
| `mute` | mutes or unmutes a track: track=NAME [on=true\|false]; without on, reads |
| `new` | a new track at the end: kind=midi\|audio\|return [name=TEXT]. Live puts a letter before a return's name ("C-NAME"). Seats are made by setup |
| `pad` | the pads of a Drum Rack: track=NAME lists them. note=N with copy_to=N (sound, effects and choke group), empty=true, or key=N (another note plays it); over=true replaces what the other pad has. Notes in clips stay where they are: "notes_without_sound" counts those on a pad that no longer has one |
| `pad_to_track` | one pad of a Drum Rack onto a MIDI track of its own, with its sound and its notes in the Arrangement: track=NAME note=N name=NAME. The rack keeps the pad, now without notes there; Session clips stay as they are |
| `pan` | a track's place between left (-1) and right (1): track=NAME [value=N]. left=N and right=N place each of its two channels by itself (Live's Split Stereo) until value is given again |
| `params` | any control of any device, with value, range, what Live shows and any choices: track=NAME (a return, or "Main") [device=N\|NAME] [match=TEXT] [set={NAME: VALUE}, raw] [to={NAME: "2.5 s"}, as Live shows it]. default=[NAMES]\|true puts those controls, or all of the device's, back to their own default (what a double click does; a new device can start elsewhere) and lists what changed: [name, was, is]. Switches and lists have no default and stay, as does what a macro holds |
| `place` | a Session clip copied into the Arrangement, end to end: track=NAME [slot=0] at=BEAT [times=1]. Refused over clips already there unless over=true, and for a clip with automation unless automation=true |
| `play` | [beat=N]: from that beat; [arrangement=true]: first give the Arrangement back the tracks that Session clips took over |
| `presets` | the presets a plug-in offers to Live itself (many keep theirs in their own window and offer one or none): track=NAME [device=N\|NAME] [select=N\|NAME] |
| `rack` | a rack's macros and their stored variations: track=NAME (a return, or "Main") [device=N\|NAME]. macros=N shows 1, 2, 4, 6 ... or 16 of them (a hidden one keeps its value and what it moves). store=true keeps the macros that move something, as they stand now, as a new variation; recall=N, delete=N; update=N puts them in place of variation N, which then stands last ("variation"). Counted from 0. A script can neither read nor give the names Live shows for them, nor say what a macro moves |
| `ready` | how the set measures against a seat plan: seats=[...]. Changes nothing; used by live-ready |
| `record` | on=true: record what track "from" plays into track "into" (Arrangement, from beat "start"); on=false: stop and name the file |
| `undo`, `redo` | one step of Live's own undo history; without do=true only says whether there is one. A step is what Live makes of it: several changes asked close together came back as one step (seen: two locators and a clip). |
| `remap` | build the controller map again (after tracks or sounds changed) and say what the last map held |
| `rename` | renames a track: track=NAME to=NEW NAME; refused when a track of the new name exists |
| `ride` | automation for Main ("Main": Volume, Pan, Tempo, a device's controls), a group or a return, whose lanes no clip can carry: Live plays the stretch once, out loud, and records the control as it moves. track=, device=, control=, points=, step=, until= as in automate arrangement=true. Answers at once; without points says "riding", and afterwards "last" with "whole"; stop=true breaks off. hold=true leaves the control at the last value for good (not for Tempo). It begins and ends exactly on its beats; armed tracks, loop and punch are put back |
| `route` | where a track's signal comes from and goes: track=NAME; sets input=, input_channel=, output=, output_channel= by their names in Live; offered=true lists the choices |
| `sampler` | a recording to be played by notes, in Live's Simpler: track=NAME path=/full/path. A new track of that name is made; a MIDI track without a sound, or with a Simpler, is used as it is. slices="attacks" [sensitivity=0..1] \| N (equal parts) \| [SECONDS, ...] (cuts there): one note per slice from 36 up. Without slices the whole recording, as it is on note 60, higher and lower on others. Then track=NAME pads=true, without path, puts each slice on a pad of its own, with its own devices. Answers slices [[note, from second, to second]]. Without path: how the track's Simpler is set. Also without path: move=[[NOTE, SECOND], ...] and remove=[NOTE, ...] change the slices on those notes (told as they were before; the notes above a removed one shift down); reset=true takes such changes back, of slices found by attacks or in equal parts |
| `scenes` | Session scenes (rows): list them; add=NAME makes one at the end; fire=NAME\|N starts every clip of a row; remove=NAME\|N deletes one; keep=NAME makes a new scene of the clips that are playing now. song=[[NAME\|N, TIMES], ...] at=BEAT copies scenes one after the other into the Arrangement: each lasts as long as its longest clip, shorter clips are repeated to its end. Refused over clips already there, and for clips with automation unless automation=true ("sections" says where each scene stands) |
| `sends` | a track's sends to the return tracks: track=NAME -> {return name: [value 0..1, what Live shows]}; set={RETURN NAME: VALUE} sets first (0.5 shows -20.0 dB) |
| `settings` | what some of Live's own devices hold beside the controls that params lists: Hybrid Reverb's impulse responses, Wavetable's wavetables, Drift's modulation sources and targets, Roar's routing, voices, bend ranges: track=NAME (a return, or "Main") [device=N\|NAME] [match=TEXT]. Each with its value and, where it has some, its choices. set={NAME: VALUE} sets them in the order given: a number, true or false, or the text of a choice. Undo takes it back; automation does not reach them |
| `setup` | makes the tracks of a seat plan and sets their input, channel, monitoring and instrument: seats=[...]; used by live-ready --fix and live-seats |
| `show` | what the window shows: track=NAME selects a track (with slot=N or at=BEAT also opens that clip in the clip editor); view=Arranger\|Session\|Detail\|Detail/Clip\|Detail/DeviceChain\|Browser shows a part, hide=NAME hides one, focus="Session" puts Live's keyboard there (menu rows for a clip are greyed while it is elsewhere). Lists the views and which are showing. Does not bring Live forward |
| `sidechain` | what a Compressor listens to: track=NAME [device=N\|NAME]. from=NAME takes another track, a return or Main; channel=NAME (in a second question, once the source is set) its place there: "Pre FX", "Post FX", "Post Mixer", or one pad of a Drum Rack ("Kit \| Kick \| Post FX"); on=true\|false; offered=true lists both. The other devices with a side chain can only be switched on (params, "S/C On"), not pointed at a source |
| `sound` | put a sound from Live's browser on a track in place of its devices: track=NAME and name=TEXT [in=sounds\|instruments\|...] or path=[PLACE, FOLDER, ..., NAME] [called=TEXT] what its device is called from then on [set={KNOB: 0..1}] its knobs, as shares of their way (a preset that a plug-in keeps in files of its own); the name comes last, so a track whose device has it has the knobs too |
| `sound_copy` | for the command save-sound: a track of its own with a copy of what track=NAME plays through, as one device called name=TEXT (several are put into a rack), selected and shown. Answers "track", to be deleted afterwards, and "shown", what the window calls the device |
| `split` | some of a MIDI track's notes onto a track of their own with the same sound: track=NAME name=NEW TRACK and low=N, high=N or both (note numbers, 60 is C3; both are included). each=true makes a track for every note in use instead, or for every pad of a drum kit (max=16 tracks), called NAME and the note. All clips are split, also in Session. The new tracks have no MIDI input, so nothing played live sounds twice. Taking it back takes undo_steps undos |
| `stage` | for an export: a copy of a seat's track ("NAME ~export") that carries notes and knob moves in the Arrangement. track=NAME length=BEATS notes=[[pitch, start, duration, velocity], ...] moves=[[beat, KNOB, value], ...] The seat itself is left alone: Arrangement automation cannot be deleted by a script, but a track can. |
| `state` | tempo, playing, main volume, the set's name and file, and every track with devices, input, monitoring, mute, arm and meter |
| `stop` | stops playback |
| `style` | which of a seat's tracks plays, and its style knob: seat=NAME position=N [knob=NAME, default Technique] [track={name, sound, port, channel[, volume]}]: a second (third ...) track of the seat, named "SEAT something", made when first asked for. ("short" is the older name of "track".) Every other track of the seat is muted; they all keep receiving the notes, so a held note goes on. |
| `take` | record what is played into one MIDI track, in the Arrangement: track=NAME on=true [beat=N] starts; on=false stops; without "on" (a moment later) gives the notes Only that track is armed while the take runs, and Automation Arm is off, so no knob move is written. The loop, punch in and out and record quantization are off meanwhile ("set_aside") and put back. Notes are [pitch, beat in the Arrangement, length, velocity]. |
| `tempo` | sets the tempo: bpm=N |
| `tie` | knobs of one device turned by MIDI controllers at once, not at this script's ten times a second: track=NAME [device=N\|NAME] knobs={CONTROLLER: KNOB, ...} [channel=16] [fine=true]. off=true unties them. Answers where each knob stands (0..1, and as Live shows it) and which are tied by now |
| `to_notes` | Live's own conversion of a recording into notes, on a new track: track=NAME slot=N (Session) or at=BEAT (Arrangement) kind=melody\|harmony\|drums. Live goes on working after the answer: the new track comes first, then its clip |
| `unstage` | remove every "~export" copy again |
| `unused` | tracks without any clip: lists them; delete=[NAMES] deletes those of them, and refuses a track that holds a clip |
| `version` | the version of this script that is running |
| `versions` | several versions of a MIDI track's part, kept on Live's take lanes, which make no sound: track=NAME lists them, and says which one the track plays now. keep=NAME puts what the track has in the Arrangement on a new lane of that name; use=NAME puts a kept version back on the track. What the track plays must be kept before another version replaces it; drop=true lets it go. A script cannot delete a lane: do that in Live |
| `volume` | a track's fader: track=NAME [value=0..1]   (0.85 is 0 dB, 1.0 is +6 dB). "automated" in the answer: the fader has automation, and a value set here holds over it until where with reenable=true |
| `warp` | pins a recording to the grid: track=NAME [slot=0] points=[[seconds in the file, beat], ...]; without points, reads. The clip then starts at the first beat, unlooped |
| `where` | the transport: playhead (beats), playing, loop, song length, last event, time signature, metronome, tempo, count-in. Sets what is given first: beat=N (playhead) loop=true\|false loop_start=BEATS loop_length=BEATS signature=[4, 4] metronome=true\|false launch="1 bar" (Session launch grid, "none" to "1/32") record_quantize="1/16" scale=["D", "Minor"] swing=0.3 punch_in= punch_out= overdub= (Arrangement MIDI overdub) reenable=true (automation that was overridden by hand takes over again). The answer shows the playhead and loop as they were before this call: Live moves them after it returns, so ask again to see the result |
| `yours` | the user's own tracks, marked " (yours)" in the track's name: lists them; mark=NAME, release=NAME; content=true\|NAME adds all they hold. Whatever would change a marked track is refused with "yours": true in the answer, unless the question says anyway=true |
| `zoom` | the Arrangement's or Session's view: direction=up\|down\|left\|right [steps=N] [view=Arranger] [scroll=true: move instead of zooming]. Live accepts it; the effect has not been looked at |
