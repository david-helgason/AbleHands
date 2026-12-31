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
- Measured again on 2026-12-28 with `levels`, the seat selected, notes of 3.4 s; the same on both seats unless said:

| The switch is sent | The note |
|---|---|
| 0.4 s before | short |
| at the same instant, ahead of the note | short, also all three notes of a chord |
| at the same instant, behind the note | stays long |
| 5 or 50 ms after the note began | stays long |
| after the first note of a chord | Violins I: a long note is left. Trumpet: nothing is left (it seems to play one note at a time) |

- **Only the track with the focus answers a switch, unless Scripter stands on the seat** (`commands/seat-styles`, 2026-12-31: then every seat does, with the stack
  selected). Without Scripter, seen in two copies of the project, with MIDI Remote on:

| Selected | Violins I sounds | its switch works |
|---|---|---|
| Violins I | yes | yes |
| the Orchestra stack | yes | no |
| Flute, with Violins I record-enabled | yes | no |
| Violins I among other selected seats | only the one with the focus gets notes | not told apart |

  Once a switch failed with the seat selected, in a session with many hanging notes; not seen again after reopening.

## Styles that last only while a key is held

`07-momentary-styles`, Trumpet, two rounds that agreed exactly.

- **Key 7 (Fall Long)** held from 0.2 s before the note to 0.5 s into it gave a fall. Let go 0.4 s before the note, it gave an ordinary sustain.
  So the key must be down when the note starts. The next note without it is back in the style set before.
- **Key 5 (Staccato)** is permanent: let go before the note, that note and the next are both short.
- **Keys 9 (Fall Medium), 11 (Fall Short), 12 (Doit), 13 (Scoop) and 14 (Shake) are the same.** Recorded live on 2026-12-28 and bounced, one note of G4 each,
  1.3 s long. Held from 0.2 s before the note, each gave its style; let go 0.4 s before the note, each gave a plain sustain. What the pitch and level did:

| Style | Sounds for | Pitch |
|---|---|---|
| Fall Long | 0.7 s | falls 5 semitones or more at the end |
| Fall Medium | 0.3 s | falls at once |
| Fall Short | 0.2 s | too short to follow |
| Doit | 0.5 s | rises about 10 semitones |
| Scoop | the whole note | starts 2 semitones low, there within 0.1 s |
| Shake | the whole note | 3 to 4 semitones up and back three times in 0.8 s, then plain |

  The key was let go 0.7 s into the note, so whether a longer one keeps the shake going is not known.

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
- **At rest and after saving** (2026-12-28, one long note at velocity 100 on every seat, peak in dB). "Opened" is the orchestra project with nothing sent. For the
  last column controller 7 was set to 40, the project saved, closed and opened, and nothing sent:

| Seat | 127 | 100 | 40 | Opened | Saved at 40, opened |
|---|---|---|---|---|---|
| Flute | -11.7 | -15.8 | -31.7 | -11.7 | full |
| Oboe | -13.0 | -17.1 | -33.0 | -13.0 | full |
| Clarinet | -16.3 | -20.5 | -36.4 | -16.3 | full |
| Bassoon | -16.6 | -20.7 | -36.7 | -16.6 | full |
| Horn | -15.5 | -19.6 | -35.5 | -15.5 | full |
| Trumpet | 0.0 | -11.8 | -42.4 | -7.1 | -42 |
| Trombone | -0.2 | -11.6 | -42.0 | -3.5 | -42 |
| Tuba | -15.7 | -19.8 | -35.7 | -15.7 | full |
| Timpani | -21.4 | -23.6 | -38.7 | -19.5 | full |
| Harp | -15.3 | -18.5 | -34.1 | -14.5 | full |
| Violins I | -10.2 | -15.1 | -44.9 | -12.3 | -40 to -42 |
| Violins II | -6.9 | -13.6 | -42.9 | -10.6 | -39 to -41 |
| Violas | -10.1 | -16.8 | -46.6 | -13.8 | -43 to -45 |
| Cellos | -8.4 | -16.6 | -46.4 | -12.2 | -45 to -46 |
| Double basses | -10.1 | -11.4 | -39.8 | -10.2 | -34 to -40 |

  In the last column notes were hanging on some seats, so it says which seats kept the 40, not their exact level.

## Expression and mod wheel: controllers 11 and 1

The same method (`CC_NUMBER=11`), controller 7 at 127.

- **Controller 11:** the Flute follows it on the same curve as controller 7 (90 gives -5.9 dB, 50 gives -16.2, 10 gives -44.1). Violins I and
  Trumpet ignore it. So only controller 7 and velocity reach every seat.
- **Controller 1:** no change in level on Violins I. A meter cannot tell whether the tone changes. Trumpet and Flute were not measured.
