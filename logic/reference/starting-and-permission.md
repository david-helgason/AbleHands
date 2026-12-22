# Logic Pro: Starting Logic, opening projects, its alerts, and whose Accessibility permission counts

Part of the Logic Pro skill (`../SKILL.md`). Paths are as in that file.

## Logic frozen at start: files that are only in iCloud (2026-12-21)

Seen once: Logic froze at its project chooser, whichever button of the audio alert was pressed,
with no crash report. A `sample` of the process showed the main thread inside one `open()` call,
reading the preview picture of a project package for the chooser. That project sat in an iCloud
Drive folder and was not on the Mac ("dataless": `ls -lO` shows the flag); opening such a file
waits for the download, and Logic does it on its main thread. That evening macOS had taken many
iCloud files off the Mac at once.
- Check with `sample PID 2` and look at the main thread before blaming Logic or the audio alert.
- Do not walk such folders with `find` or `ls` inside packages to investigate: that hangs the
  same way. `brctl status` (with a time limit) lists pending downloads without touching files.
- Keep the working project outside iCloud-synced folders (the Music folder is), and open it
  directly so the chooser is not shown.

## Opening and switching projects: timings and dialogs (2026-12-22)

Measured with the orchestra project (43 MB on disk) and a copy of it, opened with
`open -g <project>.logicx`, one or two runs each:
- Logic not running: project window readable after about 6.5 s. Logic takes the FRONT on a cold
  start even with `-g`, and the audio-interface alert is up (the tool answers it on its next act).
- Logic running, open project unchanged: the other project replaces it in 1 to 4 s, no question
  asked, and Logic stays behind.
- Logic running, open project changed (a tempo change is enough): at once a dialog "Do you want
  to save the changes made to the document ...?" with Save / Don’t Save / Cancel. Nothing
  proceeds until it is answered. Pressed "Don’t Save" from the tool with Logic behind
  (`press --kind Button --name "Don’t Save" --in-dialog`): the other project was open 1.3 s after
  the `open`. So switching can be automatic only if the caller answers this question, and the
  answer has to be decided beforehand (throw away or keep).
- After every open the selected track is the one saved in the file (a seat, not the stack in the
  template as it was then), so `live-ready --fix` was needed each time (about 3 s). On 2026-12-22
  the orchestra project was saved with the stack selected (the user's word), and it now reopens
  ready: closed, reopened, read back. Save any per-song project the same way.
- `live-ready` now names a dialog that is in the way, with its text.
Not measured: how long until the first note sounds after opening (samples loading), and projects
with more or different instruments.

## The start-up alert can come late (2026-12-22)

First real press of the app's button on a cold start: the project window came up, the command
finished, and Logic's audio-interface alert appeared only afterwards and stood there. Since then
`live-ready --fix`, whenever it opened the project itself, watches up to 8 s for the alert and
answers it, and every form looks once more for a dialog before it says "ready". Tested against a
standing alert (answered, logged); the late-arriving case itself has not been reproduced since.
Also seen: a project inside iCloud Drive (in a song bundle, 4.9 MB, files on this Mac) opened in
Logic normally. The freeze risk is only for files iCloud has taken off the Mac.

### Cold start tested for real (2026-12-22, 00:43)

Logic was quit with a kill signal while the song project had unsaved changes, then started through
`live-ready --fix`. The audio alert came within 4 s and was answered (logged). Then a second
question stood in the way: "Logic Pro has auto-saved a version of project ... Do you want to open
the auto-saved version ... or the last version you saved?" with buttons "Saved" and "Auto-saved".
The tool does not answer it; the run waited its full 45 s. Since then the run stops after three
looks at an unknown question and quotes its text. Lessons: do not kill Logic while a project has
changes (quit it through its menu, or save first); a killed Logic with an unchanged project
leaves no such question (earlier cold-start tests). The alert arriving after the project window
was again not seen: here it came before.

## Whose Accessibility permission counts (2026-12-22)

macOS counts a command-line program under the permission of the app that started it. Run from a
terminal or an editor that has the permission, `bin/hands` works; run from an app that has none it
was refused, and `live-ready` used to turn that into "the project is not open". Now:

- `live-ready` and `live-save` answer exit 2 with "Accessibility" in "why" (tested with a stand-in
  tool that refuses).
- When the calling app has no permission, `bin/hands` starts itself again as a program that answers
  for itself, so a permission given to `bin/hands` itself counts for every caller.
  `HANDS_OWN_PERMISSION=1` does that at once. Tested: with it, and no grant to `bin/hands` yet, the
  tool is refused, where the same call without it works: so the responsibility does move.
  Not tested: the call succeeding after a grant.
- The grant is the user's step: System Settings > Privacy & Security > Accessibility, "+", choose
  `bin/hands`. A build without a signing identity changes the program's identity, and macOS then
  drops the grant: sign the build with a stable identity, or grant again after each build.
  `./build` signs when `.sign-identity` (git-ignored) or `HANDS_SIGN_IDENTITY` names an identity;
  on this Mac it does, with a Developer ID identity.

## After look-only lost its exceptions (2026-12-22)

Run again with look-only off: `live-ready ... --file F --fix --user-pressed` from Logic not
running to ready in 21 s (project opened, start-up alert answered); `live-save ... --app` saved;
with `HANDS_LOOK_ONLY=1` the save is refused (exit 3) and a plain `live-ready` look still works.
`clear-regions` needs Logic in front: one `open -a "Logic Pro"` before it and `open -b` of the
app that was in front after it.
