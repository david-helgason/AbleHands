# Logic Pro: starting, switching projects, the start-up questions, and the permission

The long version behind [LEARNINGS.md](../LEARNINGS.md): what was measured and how. Seen on Logic Pro 13.0.1 on one Mac, December 2026.

- [How long opening takes](#how-long-opening-takes)
- [Questions Logic asks at the start](#questions-logic-asks-at-the-start)
- [Logic freezes at its project chooser](#logic-freezes-at-its-project-chooser)
- [Whose Accessibility permission counts](#whose-accessibility-permission-counts)

## How long opening takes

Measured with the orchestra project (43 MB on disk) and a copy of it, opened with `open -g PROJECT.logicx`, one or two runs each.

| Before | What happens | Until the window can be read |
|---|---|---|
| Logic not running | Logic comes to the front, even with `-g`; the audio alert may be up | about 6.5 s |
| Another project open, unchanged | it is replaced without a question, Logic stays behind | 1 to 4 s |
| Another project open, changed (a new tempo is enough) | "Do you want to save the changes…": Save, Don’t Save, Cancel. Nothing goes on until it is answered | 1.3 s after the answer |

- The question can be answered with Logic behind: `press --kind Button --name "Don’t Save" --in-dialog`. Which answer is right has to be
  decided beforehand by whoever switches.
- The selected track after opening is the one saved in the file. Saved with a seat selected, the project needed `live-ready --fix` each
  time (about 3 s); saved with the stack selected, it reopens ready.
- **The first note** (2026-12-28, short notes sent to all seats every 0.4 s from the moment of opening): with Logic running, every strip in sight had a level at the first
  look, 1.3 s after opening. After a cold start the window was there after 4.6 s and the strips had a level at 5.3 s, once the audio alert was answered.
  Unanswered, nothing sounded for 50 s. The samples had been read before that day; projects with more or other instruments were not tried.

## Questions Logic asks at the start

- **"The last selected audio interface is not available."** It came before the project window, within 4 s, and once only after it, when
  the command had already finished. The tool answers it with its next act. When `live-ready --fix` has opened the project itself it watches
  up to 8 s for the alert, and every form looks once more before it says "ready". The late case has not been seen again since.
- **"Logic Pro has auto-saved a version of project…"**, with "Saved" and "Auto-saved". It comes after Logic was killed or crashed while a
  project had changes; killed with an unchanged project, Logic asks nothing. The tool does not answer it. `live-ready` looks three times
  at a question it does not know, then stops and quotes it.

So never kill Logic while a project has changes: quit it through its menu, or save first.

## Logic freezes at its project chooser

Seen once, whichever button of the audio alert was pressed, with no crash report.

- **Cause:** a `sample` of the process showed the main thread inside one `open()` call, reading the preview picture of a project for the
  chooser. That project was in iCloud Drive and its files were not on the Mac (`ls -lO` shows "dataless"). Opening such a file waits for
  the download. That evening macOS had taken many iCloud files off the Mac at once.
- **Check:** `sample PID 2`, and look at the main thread, before blaming Logic or the alert.
- **Do not** walk such folders with `find`, or `ls` inside the packages: that hangs the same way. `brctl status` with a time limit lists the
  waiting downloads without touching a file.
- **Avoid it:** keep the working project outside iCloud (the Music folder is), and open it directly so that the chooser is not shown.
- A project in iCloud Drive whose files were on the Mac (4.9 MB) opened normally.

## Whose Accessibility permission counts

macOS counts a command-line program under the permission of the app that started it. Started from a terminal or an editor that has the
permission, `bin/hands` works; started from an app without it, it is refused.

- **The commands say so:** `live-ready` and `live-save` then end with exit 2 and "Accessibility" in "why" (tested with a stand-in tool that refuses).
- **The tool can answer for itself:** when the calling app has no permission, `bin/hands` starts itself again as a program of its own, so a
  permission given to `bin/hands` counts for every caller. `HANDS_OWN_PERMISSION=1` does that at once. Tested without such a permission: the
  tool is refused where the same call without the setting works, so the responsibility does move. Not tested: the call succeeding once the permission is given.
- **Giving it is the user's step:** System Settings > Privacy & Security > Accessibility, "+", choose `bin/hands`.
- **Sign the build:** without a signing identity every build is a new program to macOS, and the permission is lost. `./build` signs when
  `.sign-identity` (not in the repository) or `HANDS_SIGN_IDENTITY` names an identity.
