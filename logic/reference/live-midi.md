# Logic Pro: What live MIDI does in Logic: key switches, controllers 7, 11 and 1, hold-only styles, the playhead

Part of the Logic Pro skill (`../SKILL.md`). Paths are as in that file.

## Live key switches: timing does not matter much (2026-12-21)

Measured on Violins I (pizzicato) and Trumpet (staccato) with `studies/05-switch-timing-by-meter`,
one run per case, each case after a reset to sustain one second earlier. Every way of sending the
switch gave the short style: 0.1 s long or as good as no length (1 ms), and sent 0.4, 0.2, 0.1,
0.05 or 0.002 s before the note, also when the switch was still held as the note began. So a key
switch can go out right before its note; 2 ms of lead was enough. Not measured: switch and note at
the very same instant, chords, or a switch arriving after the note-on.

Two things learned on the way:
- A study can be judged without a bounce and with Logic behind: select the seat, press the peak
  meter in the inspector to clear it part way into a long note, read it a second later. A short
  style reads empty, a sustained note reads its level. The tool needs 0.5 to 1.5 s per look, so
  use notes of 8 s.
- Two MIDI sources with the same name: while the app's own source of that name existed, the seats
  heard only it and not a second source of the same name made by the test sender (recording ran,
  no notes arrived). With the app quit, the test sender was heard again. Run one sender at a time.

## MIDI volume (controller 7), measured by meter (2026-12-21)

`studies/06-cc7-by-fader`, Logic behind, peak meter read part way into an 8 s note.
- CC7 never moves the channel strip's fader (it stayed at 0.0 dB for every value): the instrument
  itself gets quieter. So the mixer does not show what CC7 did.
- CC7 sticks: a later note without a CC7 message plays at the last value sent. A sender should
  set CC7 at the start of a passage and not assume full volume.
- Flute (a Sampler seat) follows 40·log10(value/127) dB closely: 110 −2.5, 90 −5.9, 70 −10.3,
  50 −17, 30 −25, 10 −45 dB.
- Violins I (Studio Strings), relative to 127: 120 0, 110 −1.5, 100 −5.6, 90 −9.2, 80 −14.8,
  70 −19.5, 50 −29.7, 30 −40.6, 10 −50 dB. That is flat at the top, then about 0.5 dB per step:
  much steeper than the Flute. Repeats agreed within 0.1 dB.
- Trumpet (Studio Horns) has the same shape: 120 −0.7, 110 −4.9, 100 −10.5, 90 −14.4, 70 −25,
  50 −35, 30 −46, 10 −56 dB. At 127 its peak read 0.0 dB (velocity 100), so full CC7 on the
  Trumpet is at the edge of clipping. Some Trumpet repeats disagreed (see below).
- So one CC7 number does not mean the same loudness on every seat: 70 is −10 dB on the Flute and
  about −20 to −25 dB on strings and brass.
- Method limit: with someone using the Mac the tool is slow, and now and then a reading is empty
  or is the previous case's value (the clear came too late). Repeat each value and trust values
  that agree.
- Not measured: the value a seat has when the project is freshly opened, and whether a saved
  project keeps a CC7 value.

## Hold-only ("momentary") styles, measured (2026-12-21)

`studies/07-momentary-styles`, Trumpet, two rounds that agreed exactly:
- Key 7 (Fall Long) held from 0.2 s before the note to 0.5 s after its start: the note is a fall.
- Key 7 pressed and let go 0.4 s before the note: the note is an ordinary sustain. So a
  hold-only style must still be down when its note starts; the next note without the key is back
  in the style that was set before (no reset needed).
- Key 5 (Staccato, permanent) let go before the note: short, and the following note without any
  key is short too, until another permanent key is sent.
Only key 7 was tried; 9, 11, 12, 13, 14 are marked the same way in the set and were not tested.

## Expression and mod wheel (controllers 11 and 1), measured by meter (2026-12-21)

Same method as for CC7 (`CC_NUMBER=11 studies/06-cc7-by-fader`), CC7 at 127, repeats agreed exactly.
- CC11 (expression): the Flute (Sampler seat) follows it on the same curve as CC7 (90 −5.9,
  50 −16.2, 10 −44.1 dB). Violins I and Trumpet (Studio Strings, Studio Horns) ignore it: every
  value from 127 to 10 read the same level. So CC11 is not a loudness control for the whole
  orchestra; only CC7 and velocity reach every seat.
- CC1 (mod wheel): no change in level on Violins I for any value. Whether it changes the tone
  (vibrato, for one) cannot be told from a meter. Trumpet and Flute were not measured: the
  screen locked part way.
- Like CC7, assume a controller sticks at its last value.

## Playhead, Flashback Capture, and what needs the front (2026-12-21)

- The playhead moves by setting the control bar's sliders "bar" and "beat" (Group "Playhead
  Position"), with Logic behind: recipe `playhead`.
- Flashback Capture works with Logic behind: notes played into the selected seat while stopped
  become a region when the button is pressed: recipe `flashback-capture`. A way to get notes into
  a region without recording.
- Edit > Delete is greyed while Logic is behind, so `delete-region` needs the front, like import,
  bounce and save. Recording, capture, playhead, tempo, seat ports, meters and faders do not.
