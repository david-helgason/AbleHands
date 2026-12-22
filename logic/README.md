# Logic Pro

What AbleHands knows about driving Logic Pro (verified on 13.0.1).

- [`SKILL.md`](SKILL.md): the rules, the orchestra project the recipes were built around, how to
  render a passage, and a long list of what Logic does that will trip you. Written as an agent
  skill; start here.
- `recipes/`: one JSON file per thing Logic can be made to do (tracks, sounds, MIDI input,
  import, articulations, mixer, transport, sync, bounce). Each ends in a check.
- `render`, `seat-import`, `seat-add`, `seat-ports`, `walk-inputs`: scripts that chain recipes.
- `tools/`: helpers that do not touch Logic's windows (make a MIDI file from notes, send live
  MIDI, send play and stop, measure a bounce, read the articulations inside Logic's patches).
- `studies/`: testing only. Questions still open, as experiments ready to run, and the aids
  they use. One of them, `listen.py`, sends a render to Google's Gemini to ask what it hears;
  it needs your own key and is never called by the tool or the recipes.

The recipes assume a project laid out as `SKILL.md` describes: a summing stack with one
software-instrument track per MIDI channel. The project file itself is not in this repository;
`recipes/new-project.json`, `new-track.json`, `midi-input.json` and `load-setting.json` build one.
