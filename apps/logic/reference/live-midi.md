# Logic Pro: what live MIDI does, in detail

The long version behind [LEARNINGS.md](../LEARNINGS.md): what was measured and how. Seen on Logic Pro 13.0.1 on one Mac, December 2026, on the
orchestra project described in [orchestra-project.md](orchestra-project.md).

- [How it was measured](#how-it-was-measured)
- [Key switches](#key-switches)
- [Styles that last only while a key is held](#styles-that-last-only-while-a-key-is-held)
- [Volume: controller 7](#volume-controller-7)
- [Expression and mod wheel: controllers 11 and 1](#expression-and-mod-wheel-controllers-11-and-1)

## How it was measured

By the level meter, with no bounce and Logic behind: select the seat, press the peak meter in the Inspector part way into a long note to clear
it, and read it a second later. A short style reads empty, a sustained note reads its level. One look takes 0.5 to 1.5 s, so the notes last 8 s.
The scripts are in `apps/logic/studies/`.

When someone is using the Mac the tool is slower, and now and then a reading is empty or belongs to the case before. Repeat each value and
trust those that agree.

## Key switches

`05-switch-timing-by-meter`, on Violins I (pizzicato) and Trumpet (staccato), one run per case, each after a second on sustain.

- Every way of sending the switch gave the short style: 0.1 s long or 1 ms, and 0.4, 0.2, 0.1, 0.05 or 0.002 s before the note, also when the
  switch was still held as the note began. So 2 ms ahead is enough.
- Not measured: switch and note at the same instant, chords, a switch after the note.

## Styles that last only while a key is held

`07-momentary-styles`, Trumpet, two rounds that agreed exactly.

- **Key 7 (Fall Long)** held from 0.2 s before the note to 0.5 s into it gave a fall. Let go 0.4 s before the note, it gave an ordinary sustain.
  So the key must be down when the note starts. The next note without it is back in the style set before.
- **Key 5 (Staccato)** is permanent: let go before the note, that note and the next are both short.
- Keys 9, 11, 12, 13 and 14 are marked like key 7 in the articulation set and were not tried.

## Volume: controller 7

`06-cc7-by-fader`. Level in dB relative to controller value 127; repeats agreed within 0.1 dB except for some on the Trumpet.

| Value | Flute (Sampler) | Violins I (Studio Strings) | Trumpet (Studio Horns) |
|---|---|---|---|
| 120 | | 0 | -0.7 |
| 110 | -2.5 | -1.5 | -4.9 |
| 100 | | -5.6 | -10.5 |
| 90 | -5.9 | -9.2 | -14.4 |
| 80 | | -14.8 | |
| 70 | -10.3 | -19.5 | -25 |
| 50 | -17 | -29.7 | -35 |
| 30 | -25 | -40.6 | -46 |
| 10 | -45 | -50 | -56 |

- **The fader does not move.** The instrument itself gets quieter, so the Mixer does not show what the controller did.
- **The last value sticks.** Send one at the start of a passage; do not assume full volume.
- **One value is not one loudness.** The Flute follows 40·log10(value/127). Strings and brass fall about twice as fast.
- **At 127 the Trumpet peaked at 0.0 dB** with velocity 100: the edge of clipping.
- Not measured: the value a seat has when a project is opened, and whether a project keeps one.

## Expression and mod wheel: controllers 11 and 1

The same method (`CC_NUMBER=11`), controller 7 at 127.

- **Controller 11:** the Flute follows it on the same curve as controller 7 (90 gives -5.9 dB, 50 gives -16.2, 10 gives -44.1). Violins I and
  Trumpet ignore it. So only controller 7 and velocity reach every seat.
- **Controller 1:** no change in level on Violins I. A meter cannot tell whether the tone changes. Trumpet and Flute were not measured.
