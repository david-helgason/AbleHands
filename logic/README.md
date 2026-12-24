# Logic Pro

What AbleHands knows about driving Logic Pro (verified on 13.0.1).

- [`ABILITIES.md`](ABILITIES.md): everything that can be done, with each recipe and command.
- [`LEARNINGS.md`](LEARNINGS.md): what Logic does that will trip you, and where it stops.
- [`SKILL.md`](SKILL.md): the rules and how to work, written as an agent skill.
- `reference/`: the longer measurements, and the orchestra project the recipes were built around.
- `recipes/`: one JSON file per thing Logic can be made to do (tracks, sounds, MIDI input,
  import, articulations, mixer, transport, sync, bounce). Each ends in a check.
- `render`, `seat-import`, `seat-add`, `seat-ports`, `walk-inputs`: scripts that chain recipes.
- `tools/`: helpers that do not touch Logic's windows (make a MIDI file from notes, send live
  MIDI, send play and stop, measure a bounce, read the articulations inside Logic's patches).
- `studies/`: testing only. Questions still open, as experiments ready to run, and the aids
  they use. One of them, `listen.py`, sends a render to Google's Gemini to ask what it hears;
  it needs your own key and is never called by the tool or the recipes.

The commands that render and play live assume a project laid out as [`reference/orchestra-project.md`](reference/orchestra-project.md) describes: a summing stack with one
software-instrument track per MIDI channel. The project file itself is not in this repository;
`recipes/new-project.json`, `new-track.json`, `midi-input.json` and `load-setting.json` build one.
