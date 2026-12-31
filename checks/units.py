#!/usr/bin/env python3
"""Checks the parts of the commands that need no app:   checks/units.py
The busy claim (also under contention), the sustain pedal, reading clips back, and that every
Python script compiles. Exit 1 with what is wrong."""
import ast, glob, json, os, random, re, subprocess, sys, tempfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); wrong = []; done = []
def check(what, got, wanted):
    done.append(what)
    if got != wanted: wrong.append("%s: got %r, wanted %r" % (what, got, wanted))

# every Python script compiles
for f in glob.glob(os.path.join(root, "**", "*"), recursive=True):
    if not os.path.isfile(f) or "/.git/" in f: continue
    with open(f, "rb") as h: first = h.readline()
    if f.endswith(".py") or (first.startswith(b"#!") and b"python" in first):
        try: ast.parse(open(f, encoding="utf-8").read(), f)
        except SyntaxError as e: wrong.append("%s: %s" % (os.path.relpath(f, root), e))

def function(path, name, **known):
    """One function of a command, run by itself (the command does things when imported)."""
    tree = ast.parse(open(os.path.join(root, path)).read())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    space = dict(known); exec(compile(ast.Module(body=[node], type_ignores=[]), path, "exec"), space)
    return space[name]

import tempfile, wave; sys.path.insert(0, root); import busy
with tempfile.TemporaryDirectory() as d:
    for name, sample, want in (("sound", b"\x00\x00\x20", False), ("dither", b"\x01\x00\x00", True), ("nothing", b"", True),
                               ("quiet but there", b"\x00\x10\x00", False), ("quiet, below zero", b"\x00\xf0\xff", False), ("dither below zero", b"\xfe\xff\xff", True)):
        with wave.open(os.path.join(d, "a.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(3); w.setframerate(48000); w.writeframes(sample * 9)
        check("silent file: " + name, busy.silent(os.path.join(d, "a.wav")), want)
    open(os.path.join(d, "b.wav"), "w").write("no audio"); check("silent file: cannot be told", busy.silent(os.path.join(d, "b.wav")), None)
sys.path.insert(0, os.path.join(root, "apps/logic/tools")); import lanes
LANES = """w0/8/1/0/1/%s/0/0  LayoutArea "Track 1 “Sum”" =0 [menu] (1,1 1×1)
w0/8/1/0/1/%s/0/1  LayoutArea "Track 3 “Horn "F"”" =0 [menu] (1,1 1×1)
w0/8/1/0/1/1/0/7  LayoutItem "scene 1 track 1" [menu,press] (1,1 1×1)
w0/8/1/0/1/0/0/0  LayoutItem "Track 1 “Sum”" [menu] (1,1 1×1)
w0/8/1/0/1/0/0/1  LayoutItem "Track 3 “Horn "F"”" [menu] (1,1 1×1)
w0/8/1/0/1/%s/0/1/0  LayoutItem "Channel 2" [press,menu] (1,1 1×1)"""
for at, what in (("1", "plain"), ("2", "with the Live Loops grid, track 2 hidden")):
    check("lanes: " + what, lanes.read(LANES % (at, at, at)), ({1: "Sum", 3: 'Horn "F"'}, {3: ["Channel 2"]}))
LEFT = """w0/0/16/0  CheckBox "Solo" =%s [press] (1,1 1×1)
w0/8/1/0/1/0/0/1  LayoutItem "Track 2 “Horn”%s" [menu] (1,1 1×1)
w0/9/1/0  LayoutItem "Horn" [menu] (1,1 1×1)
w0/9/1/0/1  Button "mute" =on [press] (1,1 1×1)
w0/9/1/5  LayoutItem "Stereo Out" [menu] (1,1 1×1)
w0/9/1/5/1  Button "mute" =%s [press] (1,1 1×1)"""
check("left on: nothing", lanes.left_on(LEFT % (0, "", "off")), ([], set()))
check("left on: a muted seat", lanes.left_on(LEFT % (0, ", mute", "off")), ([], {2}))
check("left on: solo, solo mode, output", len(lanes.left_on(LEFT % (1, ", solo", "on"))[0]), 3)
check("lanes: a muted track", lanes.read(LEFT % (0, ", mute", "off"))[0], {2: "Horn"})
shape = function("apps/ableton/commands/render", "shape")
good = {"tempo": 100, "seats": {"Horn": [[60, 0, 1, 90], [62, 1, 0]]}, "moves": [[0, "Horn", "Track Volume", 0.85], [1, "Horn", "Technique", 127]]}
check("notes: a good job, a missing velocity filled in", (shape(good), good["seats"]["Horn"][1]), (None, [62, 1, 0, 100]))
for what, job in {"no seats": {"tempo": 100}, "tempo": {"tempo": 5000, "seats": {"Horn": [[60, 0, 1, 90]]}}, "pitch": {"seats": {"Horn": [[200, 0, 1, 90]]}},
                  "a word for a length": {"seats": {"Horn": [[60, 0, "x", 90]]}}, "nothing to play": {"seats": {"Horn": []}}, "a fader past its end": dict(good, moves=[[0, "Horn", "Track Volume", 3]]),
                  "a move of three": dict(good, moves=[[0, "Horn", 3]])}.items():
    check("notes: refused before the set is touched: " + what, isinstance(shape(job), str), True)

misfit = function("apps/logic/tools/notes2mid.py", "wrong")
check("midi file: a good note", misfit({"notes": [[0, 60, 90, 1, 16]], "signature": "6/8"}, 120), None)
for what, job in {"channel 17": {"notes": [[0, 60, 90, 1, 17]]}, "pitch 200": {"notes": [[0, 200, 90, 1, 1]]}, "signature 4/5": {"notes": [], "signature": "4/5"}, "no notes key": {}, "a short note": {"notes": [[0, 60]]}}.items():
    check("midi file: refused: " + what, isinstance(misfit(job, 120), str), True)

import glob as _glob, plistlib, time as _time
with tempfile.TemporaryDirectory() as d:
    song = os.path.join(d, "a [1].logicx"); alt = os.path.join(song, "Alternatives/000"); os.makedirs(alt); os.makedirs(os.path.join(song, "Resources")); os.makedirs(os.path.join(song, "Media"))
    open(os.path.join(song, "Media/in.wav"), "w").close(); tone = os.path.join(d, "tone.wav"); open(tone, "w").close()
    with open(os.path.join(song, "Resources/ProjectInformation.plist"), "wb") as f: plistlib.dump({"VariantNames": {"0": "First"}, "ActiveVariant": 0, "LastSavedFrom": "Logic"}, f)
    with open(os.path.join(alt, "MetaData.plist"), "wb") as f: plistlib.dump({"BeatsPerMinute": 90.0, "SongKey": "D", "SongGenderKey": "minor", "SongSignatureNumerator": 6, "SongSignatureDenominator": 8,
        "AudioFiles": ["in.wav", tone, "gone.wav"], "SamplerInstrumentsFiles": ["${CONTENT_iOS:No Such Library.bundle}/a.exs"]}, f)
    here = "apps/logic/commands/project-info"; place = function(here, "place", re=re, os=os); read = function(here, "read", plistlib=plistlib)
    kinds = {"AudioFiles": "recordings", "SamplerInstrumentsFiles": "sampler"}
    info = function(here, "info", os=os, glob=_glob, time=_time, read=read, place=place, KINDS=kinds); a = info(song, True)["alternatives"][0]
    check("project-info: the start of the song", (a["name"], a["opens"], a["tempo"], a["key"], a["signature"]), ("First", True, 90.0, "D minor", "6/8"))
    check("project-info: what it uses and what is missing", (a["uses"], a["missing"]), ({"recordings": 3, "sampler": 1}, ["gone.wav", "${CONTENT_iOS:No Such Library.bundle}/a.exs"]))
    check("project-info: where the files lie", a["files"], {"in_project": sorted([os.path.join(song, "Media/in.wav"), "gone.wav"]), "elsewhere": [tone], "library": ["a.exs"]})

sustain = function("apps/ableton/commands/render", "sustain")
notes = [[60, 0, 1, 90], [64, 1, 1, 90], [60, 2, 1, 90], [67, 6, 1, 90]]
check("pedal: held to its lift, cut where the key is struck again", sustain(notes, [[0, 127], [4, 0]]), [[60, 0, 2, 90], [64, 1, 3, 90], [60, 2, 2, 90], [67, 6, 1, 90]])
differences = function("apps/ableton/commands/yours", "differences")
def track(at=0, notes=(), fader="0.0 dB"): return {"arrangement": [{"name": "A", "at": at, "end": at + 4, "muted": False, "notes": [list(n) for n in notes]}], "session": [], "devices": ["X"], "controls": {"Track Volume": fader}}
one, two = [60, 0, 1, 90, 0], [62, 1, 1, 90, 0]
moved = function("apps/ableton/commands/arrange-time", "moved")
check("time inserted: before, at, after", [moved("insert", 8, 4, x) for x in (4, 8, 10)], [4, 12, 14])
check("time deleted: before, inside, after", [moved("delete", 8, 4, x) for x in (4, 10, 14)], [4, 8, 10])
check("time repeated: inside, after", [moved("duplicate", 8, 4, x) for x in (10, 12)], [10, 16])
check("the user's track: nothing changed", differences(track(0, [one]), track(0, [one])), [])
check("the user's track: a note changed", differences(track(0, [one]), track(0, [two])), [{"clip": "A", "at": 0, "notes_added": [two], "notes_removed": [one]}])
check("the user's track: a clip moved", differences(track(0, [one]), track(8, [one])), [{"clip": "A", "moved": {"at": [0, 8]}}])
check("the user's track: the fader moved", differences(track(), track(fader="-3.0 dB")), [{"control": "Track Volume", "was": "0.0 dB", "is": "-3.0 dB"}])
check("pedal: none", sustain(notes, []), notes)
check("pedal: pressed after the key was let go", sustain(notes, [[1.5, 127], [3.5, 0]])[0], [60, 0, 1, 90])
check("pedal: never lifted", sustain(notes, [[0, 127]])[1], [64, 1, 6, 90])

heard = function("apps/ableton/commands/read-notes", "heard")
clip = {"at": 8.0, "end": 14.0, "start_marker": 0.0, "looping": True, "loop": [0.0, 4.0], "muted_notes": [[62, 1.0]],
        "notes": [[60, 0.0, 1.0, 90], [62, 1.0, 1.0, 90], [64, 3.0, 2.0, 90]]}
check("clip: loop written out, cut at the loop and the clip's end, muted note left out", heard(clip),
      [[60, 8.0, 1.0, 90], [64, 11.0, 1.0, 90], [60, 12.0, 1.0, 90]])
check("clip: not looping, started late", heard({"at": 0.0, "end": 2.0, "start_marker": 1.0, "looping": False, "loop": [1.0, 3.0],
      "notes": [[60, 0.0, 1.0, 90], [62, 1.5, 5.0, 90]]}), [[62, 0.5, 1.5, 90]])

# the busy claim, in a home of its own
home = tempfile.mkdtemp(); env = dict(os.environ, HOME=home); env.pop("ABLEHANDS_BUSY_WHO", None); env.pop("ABLEHANDS_BUSY_PID", None)
def py(code, who=None):
    e = dict(env, ABLEHANDS_BUSY_WHO=who) if who else env
    return subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import busy\n%s" % (root, code)], capture_output=True, text=True, env=e)
for what, code in {"a file that is not there": "busy.read('/nope.json')", "a file with no JSON": "busy.read(%r)" % os.path.join(root, "README.md"), "a folder that cannot be made": "busy.folder_for('/dev/null/x/o.wav')"}.items():
    said = py(code).stdout
    check("one line for " + what, (said.count("\n"), '"why"' in said), (1, True))
check("busy: free", py("print(busy.holder('live'))").stdout.strip(), "None")
r = py("""
import subprocess
assert busy.claim('live', 'outer') is None
child = subprocess.run([sys.executable, '-c', "import sys; sys.path.insert(0, %r); import busy; print(busy.claim('live', 'inner'))" % sys.path[0]], capture_output=True, text=True)
print(child.stdout.strip(), busy.holder('live')['what'])""")
check("busy: a command's own commands pass, and do not release it", r.stdout.strip(), "None outer")
check("busy: released when the command ends", py("print(busy.holder('live'))").stdout.strip(), "None")
folder = os.path.join(home, "Library/Application Support/AbleHands/busy"); claim = os.path.join(folder, "live.json")
json.dump({"app": "live", "who": "Musicologist", "what": "Render Song", "pid": os.getpid()}, open(claim, "w"))
check("busy: another program's claim is in the way", py("print(busy.claim('live', 'x')['who'])").stdout.strip(), "Musicologist")
check("busy: its name alone is not enough when its claim has a pid", py("print(busy.claim('live', 'x')['what'])", who="Musicologist").stdout.strip(), "Render Song")
env["ABLEHANDS_BUSY_PID"] = str(os.getpid())
check("busy: the other program's own calls go ahead with name and pid", py("print(busy.claim('live', 'x'))", who="Musicologist").stdout.strip(), "None")
del env["ABLEHANDS_BUSY_PID"]
json.dump({"app": "live", "who": "Musicologist", "what": "gone", "pid": 999999}, open(claim, "w"))
check("busy: a dead program's claim lapses", py("print(busy.holder('live'))").stdout.strip(), "None")
# many at once, with a dead claim lying there: exactly one may win
# each says when it is up, all are let go together, and none ends before every one has answered: a claim ends with its program, so on a slow Mac a late one could win fairly
many = """
print('up', flush=True); sys.stdin.readline()
print(int(busy.claim('live', 'race') is None), flush=True); sys.stdin.readline()"""
import time
worst = 1
for _ in range(15):
    json.dump({"app": "live", "who": "x", "what": "gone", "pid": 999999}, open(claim, "w"))
    ps = [subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import busy\n%s" % (root, many)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env) for _ in range(6)]
    for p in ps: p.stdout.readline()
    for p in ps: p.stdin.write("\n"); p.stdin.flush()
    won = [int(p.stdout.readline().strip() or 0) for p in ps]
    for p in ps: p.communicate("\n")
    worst = max(worst, sum(won)) if sum(won) else 0
    if not worst: break
check("busy: one winner among six that start together", worst, 1)

# a claim taken again by hand is extended, and a documented option is one the command takes
cli = lambda *a: subprocess.run([sys.executable, os.path.join(root, "busy.py"), *a], capture_output=True, text=True, env=env)
first = json.loads(cli("take", "live", "a", "--minutes", "1").stdout); again = json.loads(cli("take", "live", "b", "--minutes", "5").stdout)
check("busy: taken again by hand, it is extended", (first["ok"], again["ok"], again["held"]["what"], again["held"]["until"] > first["held"]["until"] + 200), (True, True, "b", True))
cli("release", "live")
for f, known in (("apps/ableton/commands/export", "--app"), ("apps/logic/commands/live-save", "--app")):
    line = next(l for l in open(os.path.join(root, f)) if l.startswith("busy.options("))
    check("options: %s still takes %s" % (f, known), '"%s"' % known in line, True)

# A command that changes something on screen, or the open set, stops when somebody else is using the app.
other = dict(env, ABLEHANDS_BUSY_WHO="Somebody")
for app in ("live", "logic"): subprocess.run([sys.executable, os.path.join(root, "busy.py"), "take", app, "a test hold", "--minutes", "2"], capture_output=True, env=other)
for f, args in (("apps/ableton/commands/export", ["x.wav", "--beats", "4"]), ("apps/ableton/commands/live-audio", []), ("apps/ableton/commands/live-save", []), ("apps/ableton/commands/live-open", ["x.als"]), ("apps/ableton/commands/live-ready", ["no such port", "x:1", "--fix"]),
                ("apps/logic/commands/seat-add", ["x", "a", "1", "b", "All"]), ("apps/logic/commands/seat-import", ["x", "a", "b"]), ("apps/logic/commands/seat-ports", ["x", "All"])):
    r = subprocess.run([sys.executable, os.path.join(root, f), *args], capture_output=True, text=True, timeout=30, env=env)
    check("busy: %s stops when the app is in use" % f, (r.returncode, "is in use: a test hold (Somebody)" in r.stdout + r.stderr), (1, True))
for app in ("live", "logic"): subprocess.run([sys.executable, os.path.join(root, "busy.py"), "release", app], capture_output=True, env=other)

# A misspelled option stops a command before it does anything.
takes = [f for f in glob.glob(os.path.join(root, "apps", "*", "commands", "*")) + [os.path.join(root, "doctor")] if os.path.isfile(f) and "\nbusy.options(" in open(f, errors="replace").read()]
for f in takes:
    r = subprocess.run([sys.executable, f, "--no-such-option"], capture_output=True, text=True, timeout=30)
    check("options: %s refuses an unknown one" % os.path.relpath(f, root), r.stderr.split("\n")[0], "unknown option --no-such-option")

# A command that names a neighbour by its place finds it there (busy.py, bin/hands, recipes, tools), also after a move.
for f in sorted(glob.glob(os.path.join(root, "apps", "*", "*", "*"))):
    if not os.path.isfile(f) or "python3" not in open(f, errors="replace").readline(): continue
    text = open(f, errors="replace").read(); at = os.path.dirname(f)
    places = [p + "/busy.py" for p in re.findall(r'"(\.\.[./]*)"\)\); import busy', text)] + re.findall(r'join\(here, "(\.\./[^"]+)"', text) + re.findall(r'\{here\}/(\.\./[^"{ ]+[^"{ /])', text)
    lost = sorted({p for p in places if "/out" not in p and not p.endswith("seats.json") and not p.strip("./") == "" and not os.path.exists(os.path.join(at, p))})
    if places: check("places: %s finds its neighbours" % os.path.relpath(f, root), lost, [])

# plug-ins: reading a Mixer strip out of what the tool prints
strips, slots, pick = (function("apps/logic/commands/plug-ins", n) for n in ("strips", "slots", "pick"))
strips.__globals__["re"] = slots.__globals__["re"] = re; pick.__globals__["sys"] = sys
SEEN = """w0/7/0  LayoutArea "Mixer" (0,0 9×9)
w0/7/0/0/0  TextField "name" =Horn (1,930 72×26)
w0/9/1  LayoutArea "Mixer" (0,0 9×9)
w0/9/1/0/0  TextField "name" =Flute [press] (1,930 72×26)
w0/9/1/1/0  TextField "name" =Violins (I) (2,930 72×26)
w0/9/1/1/9  Group "Bus 3" (697,493 48×22)
w0/9/1/1/9/0  CheckBox "bypass" =0 [press] (697,493 20×22)
w0/9/1/1/13  Group "Space D" (697,443 66×20)
w0/9/1/1/13/0  CheckBox "bypass" =1 [press] (697,443 20×20)
w0/9/1/1/13/1  Button "open" [press] (717,443 29×20)
w0/9/1/1/14  Group "Sampler" (697,414 66×22)
w0/9/1/1/14/0  CheckBox "bypass" =0 [press] (697,414 20×22)
w0/9/1/1/14/1  Button "open" [press] (717,414 29×22)
"""
check("plug-ins: the Mixer's strips, not the Inspector's", strips(SEEN), [("Flute", "w0/9/1/0"), ("Violins (I)", "w0/9/1/1")])
check("plug-ins: slots from the instrument on, sends left out", slots(SEEN, "w0/9/1/1"), [("Sampler", False), ("Space D", True)])
check("plug-ins: a shortened name", pick(slots(SEEN, "w0/9/1/1"), "Space Designer"), "Space D")
full_name = function("apps/logic/commands/plug-ins", "full_name"); full_name.__globals__["re"] = re
OPEN = """w0  Window "%s" (528,358 470×319)
w0/7  PopUpButton =AbleHands copy [press] (585,393 257×29)
w0/8  StaticText =Space Designer (555,466 416×29)
w0/9/0/0/0/0  StaticText =Dry/Wet Mix: (545,512 180×18)
w0/10  StaticText =%s (562,364 402×25)
"""
check("plug-ins: the full name in the window", [full_name(OPEN % (t, t)) for t in ("Flute", "Space Designer")], ["Space Designer"] * 2)

# levels: the held peaks of the Mixer's strips
mixer, levels = (function("apps/logic/commands/levels", n) for n in ("mixer", "levels")); mixer.__globals__["re"] = levels.__globals__["re"] = re
SEEN = """w0/7/0  LayoutArea "Mixer" (0,0 9×9)
w0/7/0/0  LayoutItem "Horn" [menu] (1,930 72×26)
w0/9  Group "Mixer" (0,0 9×9)
w0/9/1  LayoutArea "Mixer" (0,0 9×9)
w0/9/1/0  LayoutItem "Violins (I)" [menu] (329,249 73×707)
w0/9/1/0/1  Button "mute" =on [press] (843,905 33×22)
w0/9/1/0/4  TextField "volume fader level, -2.3 dB" [press] (333,694 31×20)
w0/9/1/0/5  Button "peak level meter" =signal clipping off [press] (366,694 31×20)
w0/9/1/1  LayoutItem "Flute" [menu] (329,249 73×707)
w0/9/1/1/4  TextField "volume fader level, 0.0 dB" [press] (333,694 31×20)
w0/9/1/1/5  Button "peak level meter, 4.0 dB" =signal clipping on [press] (366,694 31×20)
w0/9/1/2  LayoutItem "Stereo Out" [menu] (329,249 73×707)
w0/9/1/2/4  TextField "volume fader level, 6.0 dB" [press] (333,694 31×20)
w0/9/1/2/5  Button "peak level meter, 10.3 dB" =mixed [press] (366,694 31×20)
w0/9/1/3  LayoutItem "Master" [menu] (329,249 73×707)
"""
check("levels: the Mixer, not the Inspector", (mixer(SEEN), mixer(SEEN.split("w0/9  ")[0])), ("w0/9/1", None))
unseen, focus = (function("apps/logic/commands/levels", n) for n in ("unseen", "focus")); unseen.__globals__["re"] = focus.__globals__["re"] = re
STRIPS = 'w0/9/1  LayoutArea "Mixer" (237,263 738×693)\n' + "".join('w0/9/1/%d  LayoutItem "S (%d)" [menu] (%d,169 73×787)\nw0/9/1/%d/0  TextField "name" (%d,9 72×26)\n' % (i, i, x, i, x) for i, x in enumerate((-40, 256, 329, 913, 986)))
check("levels: the strips out of sight, left, under the labels, right", unseen(STRIPS, "w0/9/1"), [0, 1, 4])
TRACKS = 'w0/8/0  LayoutItem "Track 1 “A”" [menu] (0,0 9×9)\nw0/8/0/0  RadioButton "Has Focus" =0 [press] (0,0 9×9)\nw0/8/1  LayoutItem "Track 12 “B”" [menu] (0,0 9×9)\nw0/8/1/0  RadioButton "Has Focus" =%d [press] (0,0 9×9)\n'
check("levels: the track that has the focus", (focus(TRACKS % 1), focus(TRACKS % 0)), (12, None))
check("levels: silent, over, over on one side", levels(SEEN, "w0/9/1"), [("Violins (I)", None, "-2.3", ["muted"]), ("Flute", 4.0, "0.0", ["CLIPPED"]), ("Stereo Out", 10.3, "6.0", ["CLIPPED"])])

# Shared blocks: the tool and the scripts put the same steps in, mark a block alike and count the same proofs.
import blocks
hands = os.path.join(root, "bin", "hands")
def told(f):
    o = subprocess.run([hands, "steps", f], capture_output=True, text=True, timeout=30, env=dict(os.environ, HANDS_SHIPPED_RECIPES="1"))
    return o.stdout.splitlines() or [o.stderr.strip()]
def expected(f):
    r = json.load(open(f)); steps, source, marks = blocks.unfold(r["steps"], blocks.folders(f))
    return ["%d/%d  %s%s" % (i, len(steps), "[%s] " % b if b else "", blocks.plain(s)) for i, (s, b) in enumerate(zip(steps, source), 1)] + ["block %s %s" % m for m in sorted(marks.items())] + ["proven on: " + (", ".join(blocks.proven(r, marks)) or "nothing yet")]
if os.path.exists(hands):
    for f in sorted(glob.glob(os.path.join(root, "apps", "*", "recipes", "*.json"))):
        if told(f) != expected(f): wrong.append("blocks: %s reads differently in the tool and in checks/blocks.py" % os.path.relpath(f, root))
    with tempfile.TemporaryDirectory() as d:
        for n in ("recipes", "blocks"): os.makedirs(os.path.join(d, "app", n))
        def lay(kind, name, x): p = os.path.join(d, "app", kind, name + ".json"); json.dump(x, open(p, "w")); return p
        one = [{"do": "wait", "note": "a", "find": {"name": "{{n}}"}, "timeout": 0.5}]
        lay("blocks", "b", {"name": "b", "what": "b", "needs": ["n"], "steps": one})
        rec = lambda use, **more: lay("recipes", "r", {"name": "r", "steps": [use, {"do": "expect", "row": "x"}], **more})
        f = rec({"do": "use", "block": "b", "with": {"n": "{{m}} {{n}}"}}, verified=[{"app": "1", "blocks": {"b": blocks.mark(one)}}])
        check("blocks: put in, arguments renamed at once, proof counts", told(f), ['1/2  [b] {do:"wait",find:{name:"{{m}} {{n}}"},timeout:0.5}', '2/2  {do:"expect",row:"x"}', "block b " + blocks.mark(one), "proven on: 1"])
        check("blocks: the scripts agree", expected(f), told(f))
        check("blocks: a changed note leaves the proof", blocks.mark([dict(one[0], note="other")]), blocks.mark(one))
        lay("blocks", "b", {"name": "b", "what": "b", "needs": ["n"], "steps": [dict(one[0], timeout=1)]})
        check("blocks: a changed block ends the proof", (told(f)[-1], expected(f)[-1]), ("proven on: nothing yet",) * 2)
        check("blocks: an old proof without blocks does not count", told(rec({"do": "use", "block": "b"}, verified=[{"app": "1"}]))[-1], "proven on: nothing yet")
        for what, use, says in (("an unknown block", {"do": "use", "block": "c"}, "there is no block"), ("an unknown argument", {"do": "use", "block": "b", "with": {"z": "1"}}, "does not take z"), ("a condition on it", {"do": "use", "block": "b", "only_if": {}}, 'not "only_if"')):
            check("blocks: %s is refused" % what, says in told(rec(use))[0], True)
        lay("blocks", "d", {"name": "d", "what": "d", "needs": ["k"], "steps": [{"do": "use", "block": "b", "with": {"n": "<{{k}}>"}}]})
        inner = [{"do": "wait", "find": {"name": "<{{k}}>"}, "timeout": 1}]
        f = rec({"do": "use", "block": "d", "with": {"k": "{{z}}"}}, verified=[{"app": "1", "blocks": {"d": blocks.mark(inner)}}])
        check("blocks: a block in a block, its arguments handed down", (told(f)[0], told(f)[-1]), ('1/2  [d > b] {do:"wait",find:{name:"<{{z}}>"},timeout:1}', "proven on: 1"))
        check("blocks: the scripts agree on it", expected(f), told(f))
        lay("blocks", "b", {"name": "b", "what": "b", "needs": ["n"], "steps": one})
        check("blocks: a changed inner block ends the proof", (told(f)[-1], expected(f)[-1]), ("proven on: nothing yet",) * 2)
        lay("blocks", "b", {"name": "b", "what": "b", "needs": ["n"], "steps": [{"do": "use", "block": "d"}]})
        check("blocks: a loop is refused", "ends up using itself" in told(f)[0], True)

# ---------------------------------------------------------------- what a knob says
if os.path.exists(hands):
    for said, means in (("-12.1", "-12.1 "), ("+3.0 dB", "3.0 db"), ("−6 dB", "-6.0 db"), ("4.1:1", "4.1 :1"), ("1.2 kHz", "1200.0 hz"), ("2.30 s", "2300.0 ms"), ("50.0 ms", "50.0 ms"), ("-∞ dB", "-inf db"), ("1/4", "words"), ("Off", "words"), ("", "words")):
        check("a knob says %r" % said, subprocess.run([hands, "says", said], capture_output=True, text=True, timeout=30).stdout.rstrip("\n"), means)

# ---------------------------------------------------------------- recipes made of recipes
if os.path.exists(hands):
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "app", "recipes"))
        def made(name, needs, *steps): json.dump({"name": name, "risk": "changes", "needs": needs, "steps": steps}, open(os.path.join(d, "app", "recipes", name + ".json"), "w"))
        def plan(name, *given):
            r = subprocess.run([hands, "plan", os.path.join(d, "app", "recipes", name + ".json")] + [w for g in given for w in ("--arg", g)],
                               capture_output=True, text=True, timeout=30, env=dict(os.environ, HANDS_SHIPPED_RECIPES="1"))
            return r.returncode, r.stdout.rstrip("\n") if r.returncode == 0 else r.stdout + r.stderr
        look = {"do": "expect", "find": {"kind": "Button", "name": "{{to}}"}}
        made("leaf-a", ["track", "to"], look); made("leaf-b", ["track", "to"], look, look)
        made("mid", ["track", "settings"], dict(look, find={"kind": "Window"}), {"do": "each", "of": "{{settings}}", "gives": ["kind", "to"], "steps": [
            {"do": "run", "recipe": "leaf-{{kind}}", "one_of": ["leaf-a", "leaf-b"]}]})
        made("top", ["tracks"], {"do": "each", "of": "{{tracks}}", "gives": ["track", "settings"], "steps": [{"do": "run", "recipe": "mid"}]})
        made("loop", [], {"do": "run", "recipe": "loop2"}); made("loop2", [], {"do": "run", "recipe": "loop"})
        made("odd", ["track"], {"do": "run", "recipe": "leaf-a", "with": {"zz": "1"}}); made("miss", [], {"do": "run", "recipe": "leaf-a"})
        made("open", ["kind", "track", "to"], {"do": "run", "recipe": "leaf-{{kind}}"})
        tracks = lambda kind, **more: "tracks=" + json.dumps([{"track": "Bass", "settings": [{"kind": "a", "to": 1}, dict({"kind": kind, "to": True}, **more)]}])
        code, text = plan("top", tracks("b"))
        check("made of others: three levels, a list in a list", (code, [l.split("  ")[0] if l[0] != " " else l.strip().split("  ")[0] for l in text.split("\n") if not l.startswith("for settings=")]),
              (0, ["run mid", "1 step", "for kind=a, to=1", "run leaf-a", "1 step", "for kind=b, to=1", "run leaf-b", "2 steps"]))
        check("made of others: an empty list does nothing", plan("top", "tracks=[]"), (0, ""))
        for what, words, says in (("runs itself", ("loop",), "ends up running itself"), ("an argument it does not take", ("odd", "track=x"), "does not take zz"),
                                  ("an argument missing", ("miss",), "needs track, to"), ("an item with too much", ("top", tracks("b", more=1)), "item 2 gives"),
                                  ("a list that is none", ("top", "tracks=Bass"), "not JSON"), ("a recipe not named", ("top", tracks("c")), "leaf-c is not one of leaf-a, leaf-b"),
                                  ("a name from outside, nothing listed", ("open", "kind=a", "track=x", "to=1"), 'needs "one_of"')):
            code, text = plan(*words); check("made of others: refused, " + what, (code != 0, says in text), (True, True))
        at = lambda name: os.path.join(d, "app", "recipes", name + ".json")
        check("made of others: what the scripts find is used", blocks.used(json.load(open(at("top")))["steps"], at("top")), {"tracks"})
        def refused(name):
            try: blocks.riskiest(at(name)); return ""
            except ValueError as e: return str(e)
        check("made of others: the scripts refuse a loop", "ends up running itself" in refused("loop"), True)

TAPS = {"pre": "Pre FX", "post": "Post FX", "mixer": "Post Mixer"}
wanted = function("apps/ableton/commands/sidechain", "wanted", TAPS=TAPS); channel = function("apps/ableton/commands/sidechain", "channel", TAPS=TAPS)
check("sidechain: a pad of another track, on the second Compressor", wanted(["A", "B", "--pad", "Kick", "--device", "1"]), {"off": False, "pad": "Kick", "device": 1, "track": "A", "from": "B"})
check("sidechain: off, and only asked", [wanted(["A", "--off"]), wanted(["A"])], [{"off": True, "track": "A"}, {"off": False, "track": "A"}])
check("sidechain: off with a source, a pad without one, an unknown tap, no track", [wanted(["A", "B", "--off"]), wanted(["A", "--pad", "Kick"]), wanted(["A", "B", "--tap", "x"]), wanted([])], [None] * 4)
OFFERED = ["Pre FX", "Post FX", "Post Mixer", "Kit | Kick | Post FX", "Kit | Kick | Kick | Drift | Post FX", "Kit | Kick 2 | Post FX", "Kit | Kick | Pre FX"]
check("sidechain: the whole track, and a pad but not the rack inside it", [channel(OFFERED, "post", None), channel(OFFERED, "post", "Kick"), channel(OFFERED, "post", "Drift")], [["Post FX"], ["Kit | Kick | Post FX"], []])
wanted = function("apps/ableton/commands/sampler", "wanted")
check("sampler: whole", wanted(["a.wav", "T"]), ("a.wav", "T", {}, False))
check("sampler: attacks without a number", wanted(["--attacks", "a.wav", "T"]), ("a.wav", "T", {"slices": "attacks"}, False))
check("sampler: attacks, clear ones, on pads", wanted(["a.wav", "T", "--attacks", "0.3", "--pads"]), ("a.wav", "T", {"slices": "attacks", "sensitivity": 0.3}, True))
check("sampler: cuts", wanted(["a.wav", "T", "--at", "0.5,1.5"]), ("a.wav", "T", {"slices": [0.5, 1.5]}, False))
check("sampler: two ways at once, pads without slices, no number, no track", [wanted(["a.wav", "T"] + x) for x in (["--at", "1", "--parts", "3"], ["--pads"], ["--parts"], ["--parts", "x"])] + [wanted(["a.wav"])], [None] * 5)
def methods(path, cls, *names, **known):
    """A class with only these of its methods: the control script's questions that need no Live."""
    tree = ast.parse(open(os.path.join(root, path)).read()); node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
    node.bases = []; node.body = [n for n in node.body if isinstance(n, ast.FunctionDef) and n.name in names]
    space = dict(known); exec(compile(ast.Module(body=[node], type_ignores=[]), path, "exec"), space); return space[cls]()
class Track:
    def __init__(self, name, group=None, folder=False): self.name, self.group_track, self.is_grouped, self.is_foldable = name, group, group is not None, folder
outer = Track("Strings", folder=True); inner = Track("Low", outer, True); song = [outer, Track("Violins", outer), inner, Track("Cellos", inner), Track("Drums")]
live = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_inside", "_marked", "_is_yours", "_plain", "_named", "_hands_off", "_called", re=re)
live.song = lambda: type("Song", (), {"tracks": song}); live.WRITES = {"delete": None, "volume": ("value",)}; live.FADER = "Track Volume"
check("groups: everything inside, also two deep", [t.name for t in live._inside(outer)], ["Violins", "Low", "Cellos"])
check("groups: nothing in a plain track", live._inside(song[4]), [])
check("groups: none is the user's", [live._is_yours(t) for t in song], [False] * 5)
song[3].name = "Cellos (yours)"
check("groups: one that holds the user's track is not deleted", [bool(live._hands_off({"ask": "delete", "track": n})) for n in ("Strings", "Low", "Violins", "Drums")], [True, True, False, False])
song[3].name = "Cellos"; outer.name = "Strings (yours)"
check("groups: a marked one takes in all it holds", [live._is_yours(t) for t in song], [True] * 4 + [False])
check("groups: and guards it", [bool(live._hands_off({"ask": "volume", "track": n, "value": 1})) for n in ("Cellos", "Drums")], [True, False])
from types import SimpleNamespace
shaper = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_reshape", random=random)
def shaped(notes, begin, stop, **q):
    made = [SimpleNamespace(pitch=p, start_time=a, duration=d, velocity=v) for p, a, d, v in notes]; shaper._reshape(made, q, begin, stop)
    return [[n.pitch, n.start_time, n.duration, n.velocity] for n in made]
two = [[60, 0.0, 1.0, 100.0], [64, 2.0, 3.0, 50.0]]
check("edit: back to front, what hangs over the end is cut", shaped(two, 0, 4, reverse=True), [[60, 3.0, 1.0, 100.0], [64, 0.0, 2.0, 50.0]])
check("edit: a ramp goes by where a note begins", [n[3] for n in shaped(two, 0, 4, ramp=[40, 80])], [40, 60])
check("edit: the limit comes last", [n[3] for n in shaped(two, 0, 4, louder=20, limit=90)], [90, 70])
row4 = [[60 + i % 2, i * 0.5, 0.2, 60.0] for i in range(4)]
check("edit: a swung grid", [n[1] for n in shaped(row4, 0, 2, quantize=0.5, swing=60)], [0.0, 0.6, 1.0, 1.6])
check("edit: legato, the last note to the end", [round(n[2], 3) for n in shaped(row4, 0, 2.5, length="legato")], [0.5, 0.5, 0.5, 1.0])
check("edit: longer notes stop at the next of their pitch", [n[2] for n in shaped(row4, 0, 2, length=20)][:2], [1.0, 1.0])
check("edit: velocities closer to 64", [n[3] for n in shaped(two, 0, 4, spread=0.5)], [82, 57])
loosened = [shaped(row4 + [[60, 9.0, 1.0, 1.0]], 0, 2, humanize=dict(time=0.1, velocity=10, length=0.5, seed=s)) for s in (1, 1, 2)]
check("edit: humanize, the same seed the same again", (loosened[0] == loosened[1], loosened[0] == loosened[2]), (True, False))
check("edit: humanize stays near", all(abs(a[1] - b[1]) <= 0.1 and abs(a[3] - b[3]) <= 10 and 0 <= a[1] and a[3] >= 1 for a, b in zip(loosened[0], row4 + [[60, 9.0, 1.0, 1.0]])), True)
check("edit: upside down", [n[0] for n in shaped(two, 0, 4, flip=60)], [60, 56])
sounding = function("apps/ableton/commands/clip-audio", "sounding"); beeps = [0.0] * 5 + [0.5] * 5 + [0.0] * 2 + [0.5] * 3 + [0.0] * 5      # a value every 0.1 s
near = lambda parts: [[round(a, 3), round(b, 3)] for a, b in parts]
check("clip-audio: short gaps stay", near(sounding(beeps, 0.1, -40, 0.3, 0, 0)), [[0.5, 1.5]])
check("clip-audio: longer ones are cut", near(sounding(beeps, 0.1, -40, 0.15, 0, 0)), [[0.5, 1.0], [1.2, 1.5]])
check("clip-audio: what is kept around never overlaps", near(sounding(beeps, 0.1, -40, 0.15, 0.15, 0.1)), [[0.35, 1.6]])
check("clip-audio: all silent", sounding(beeps, 0.1, 0, 0.1, 0, 0), [])
import xml.etree.ElementTree as ET
needs = function("apps/ableton/commands/set-info", "files", os=os, val=function("apps/ableton/commands/set-info", "val"))
ref = lambda kind, path, rel, pack: '<%s><FileRef><RelativePath Value="%s"/><Path Value="%s"/><LivePackName Value="%s"/></FileRef></%s>' % (kind, rel, path, pack, kind)
one = lambda name, *refs: '<MidiTrack><Name><EffectiveName Value="%s"/></Name>%s</MidiTrack>' % (name, "".join(refs))
heard = ET.fromstring("<LiveSet><Tracks>%s%s</Tracks></LiveSet>" % (
    one("Flute", ref("SampleRef", "/packs/a.aif", "a.aif", "Winds"), ref("SampleRef", "/packs/a.aif", "a.aif", "Winds"), ref("SampleRef", "/packs/gone.aif", "gone.aif", "Winds")),
    one("Voice", ref("SampleRef", "/set/Samples/v.wav", "Samples/v.wav", ""), ref("SampleRef", "/old/Samples/m.wav", "Samples/m.wav", ""), ref("SampleRef", "/else/x.wav", "../else/x.wav", ""), ref("MxPatchRef", "/A/Live.app/Contents/LFO.amxd", "", ""), ref("SampleRef", "/lost/y.wav", "", ""))))
have = {"/packs/a.aif", "/set/Samples/v.wav", "/set/Samples/m.wav", "/else/x.wav", "/A/Live.app/Contents/LFO.amxd"}
told = needs(heard, "/set", have.__contains__)
check("set-info: files from packs", told["packs"], {"Winds": 2, "Live itself": 1})
check("set-info: your own files, in the project or not", {o["file"]: o["in_project"] for o in told["own"]}, {"/set/Samples/v.wav": True, "/old/Samples/m.wav": True, "/else/x.wav": False, "/lost/y.wav": False})
check("set-info: missing files", [(m["file"], m["tracks"], m.get("pack")) for m in told["missing"]], [("/lost/y.wav", ["Voice"], None), ("/packs/gone.aif", ["Flute"], "Winds")])
between = function("apps/ableton/commands/clip-audio", "between"); places = [[0, 0], [12, 4], [16, 8]]      # [beat, second]
row = function("apps/ableton/commands/group-tracks", "row"); rows = ["Flute", "Oboe, Armed, Deactivated", "Oboe, short, Soloed", "Horn, muted"]; tracks = ["Flute", "Oboe", "Oboe, short", "Horn, muted"]
check("group-tracks: a header row by its track, whatever Live adds to the name", [row(t, rows, tracks) for t in tracks], rows)
check("group-tracks: no row of that track", row("Horn", rows, tracks), "Horn")
fades = function("apps/ableton/commands/clip-audio", "faded")
check("clip-audio: a fade in and out, both channels, the rest untouched", [round(v, 3) for v in fades([1.0] * 24, 2, 4, 0.5, 1.5, 2.0, 2.5)], [1, 1, 1, 1, 0, 0, .25, .25, .5, .5, .75, .75, 1, 1, 1, 1, .5, .5, 0, 0, 1, 1, 1, 1])
check("clip-audio: no fade changes nothing", fades([0.3] * 8, 1, 4, 0, 0, 2, 2), [0.3] * 8)
check("clip-audio: seconds to beats over a warp marker", [between(s, places, 1, 0) for s in (0.5, 4, 5, 8)], [1.5, 12, 13, 16])

vm = """Physical footprint:         1.0G
AttributeGraph Data (old mapping)               3072K      2112K      2112K         0K         0K         0K         0K        3
AttributeGraph_0x74d1347800                     64.0M       9.9M      9984K         0K     452937      16.8M         0K       0%        4
AttributeGraph graph data_0x10eafc000           4656K      4560K      4560K         0K      17453      4268K       292K       7%      236
"""
counted = function("apps/logic/commands/wear", "objects"); counted.__globals__["re"] = re; check("wear: the drawing objects", counted(vm), 452937)

part = function("apps/ableton/commands/edit-notes", "part"); inf = float("inf")
plain = {"at": 8.0, "end": 16.0, "start_marker": 2.0, "looping": False, "loop": [0, 4]}
check("edit-notes: a clip's own beats", part(plain, 10, 12), {"from": 4.0, "to": 6.0})
check("edit-notes: the whole piece", part(plain, 0, inf), {"from": 2.0, "to": 10.0})
check("edit-notes: missed, and only touched", [part(plain, 0, 8), part(plain, 16, 20)], [None, None])
check("edit-notes: a ramp goes on from clip to clip", part(plain, 0, 32, [0, 64])["ramp"], [16.0, 32.0])
circle = dict(plain, looping=True, start_marker=0.0)
check("edit-notes: a repeated loop, whole", part(circle, 0, inf), {"from": 0, "to": 4})
check("edit-notes: a repeated loop, in part or with a ramp", [isinstance(part(circle, 9, inf), str), isinstance(part(circle, 0, 32, [1, 9]), str)], [True, True])
check("edit-notes: a loop played once", part(dict(circle, end=12.0), 10, inf), {"from": 2.0, "to": 4.0})
change = function("apps/ableton/commands/edit-notes", "change")
check("edit-notes: values", [change("ramp", "40,110"), change("length", "legato"), change("transpose", "-2"), change("humanize", "time:0.02,seed:3")], [[40.0, 110.0], "legato", -2, {"time": 0.02, "seed": 3}])
stretch = function("apps/ableton/commands/export-midi", "stretch")
check("export-midi: some beats", stretch([[60, 1, 1, 90], [61, 4, 9, 90], [62, 8, 1, 90]], 4, 8), [[61, 0, 4, 90]])
places = function("apps/ableton/commands/import-midi", "places"); two_parts = [{"name": "A"}, {"name": "B"}]; there = {"A": True, "Mix": False}
where_to = lambda *a: [(p["name"], t, new) for p, t, new in places(two_parts, *a)[0] or []] or places(two_parts, *a)[1]
check("import-midi: by name, the other on a new track", where_to({}, True, False, there), [("A", "A", False), ("B", "B", True)])
check("import-midi: only the one that was named", where_to({"B": "A"}, False, True, there), [("B", "A", False)])
check("import-midi: refused", [isinstance(where_to(*a), str) for a in (({}, False, False, there), ({"C": "A"}, False, False, there), ({"B": "Mix"}, False, True, there), ({"A": "A", "B": "A"}, False, False, there), ({}, False, True, there))], [True] * 5)
check("import-midi: a sustain pedal", function("apps/ableton/commands/import-midi", "sustain")([[60, 0, 1, 90], [64, 1, 1, 90], [60, 2, 1, 90], [67, 6, 1, 90]], [[0, 127], [4, 0]]), [[60, 0, 2, 90], [64, 1, 3, 90], [60, 2, 2, 90], [67, 6, 1, 90]])
sys.path.insert(0, os.path.join(root, "apps/ableton/commands")); import midifile
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "a.mid"); played = [[60, 0.0, 1.0, 90], [60, 1.0, 1.0, 70], [64, 5.25, 0.5, 1]]
    midifile.write(f, [["Höm", 3, played]], 98.5, "6/8", [[2, "B"]])
    check("midi file: written and read back", midifile.read(f), {"tempos": [[0.0, 98.5]], "signatures": [[0.0, "6/8"]], "markers": [[2.0, "B"]], "parts": [{"name": "Höm", "channel": 3, "notes": played, "pedal": []}]})
    data = open(f, "rb").read(); refused = []
    for bad in (b"RIFF" + data[4:], data[:-9], data[:12] + b"\xe7\x28" + data[14:]):
        open(f, "wb").write(bad)
        try: midifile.read(f); refused.append(False)
        except midifile.NotRead: refused.append(True)
    check("midi file: not one, cut short, timed in frames", refused, [True] * 3)

barred = function("apps/ableton/commands/import-midi", "barred")
check("import-midi: a frozen track, the user's, another", [bool(barred(t, ["A"], ["B"])) for t in ("A", "B", "C", "C (yours)")], [True, True, False, True])
looped = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_passes", "_meter_db")
in_loop = [SimpleNamespace(pitch=p, start_time=a, duration=d) for p, a, d in ((60, 0, 1), (61, 1, 3), (62, 2, 1))]
check("unloop: every pass, cut at the loop's end, nothing from behind it", [(n.pitch, at, long) for n, at, long in looped._passes(in_loop, 1, 0, 2, 4)], [(61, 0, 1), (60, 1, 1), (61, 2, 1), (60, 3, 1)])
check("levels: a meter in dB", [looped._meter_db(v) for v in (0.921, 0.869, 0.6, 1.0)], [0.0, -4.0, -24.4, 6.0])
family = function("apps/ableton/commands/set-versions", "family", os=os, re=re)
check("set-versions: a set, a kept one, a backup", [family(f) for f in ("/p/A b.als", "/p/A b ~ old.als", "/p/Backup/A b [2026-12-26 131402].als")], [("/p", "A b")] * 3)

ride = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_pieces", "_between", "_drawn", "_raw")
check("ride: steps are recorded one by one", ride._pieces([[16, 90], [20, 140]], 24, True), [[16, 20, [[16, 90]]], [20, 24, [[20, 140]]]])
check("ride: a line is recorded in one go", ride._pieces([[16, 90], [20, 140]], 24, False), [[16, 24, [[16, 90], [20, 140]]]])
check("ride: between the points, before and after them", [ride._between([[4, 0.0], [8, 1.0]], b) for b in (3, 4, 5, 8, 9)], [0.0, 0.0, 0.25, 1.0, 1.0])
knob = SimpleNamespace(name="X", min=0.0, max=1.0, value=0.5, automation_state=0); asked = lambda **q: ride._drawn(knob, dict({"control": "X", "track": "T"}, **q))
check("automation: points in order, now, held to until", asked(points=[[8, 1], [4, "now"]], until=10), ([[4.0, 0.5], [8.0, 1.0]], 10.0, None))
check("automation: refused", [bool(asked(**q)[2]) for q in ({}, {"points": [[4, 1]]}, {"points": [[4, 1], [4, 0]]}, {"points": [[4, 2], [8, 0]]}, {"points": [[4, 1], [8, 1]], "until": 6}, {"points": [[4, 1], [8, 1]], "step": True}, {"points": [[0, 1], [901, 1]]})], [True] * 7)

clock = [0.0]; ride = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_ride_on", "_ride_over", "_ride_from", "_between", time=SimpleNamespace(monotonic=lambda: clock[0]))
class Riding:      # a control with what was given to it; gone: its device was deleted
    def __init__(self): self.min, self.max, self.given, self.gone, self.again = 0.0, 1.0, [], False, 0
    value = property(lambda self: self.given[-1], lambda self, v: self.given.append(v))
    automation_state = property(lambda self: 1 / 0 if self.gone else 2)
    def re_enable_automation(self): self.again += 1
def ridden(points, end, happens=None, at_tick=20, step=0.2):
    """Plays a ride by hand, a tick (0.1 s at 120 BPM) at a time; happens(song, control) comes in between."""
    song = SimpleNamespace(is_playing=True, record_mode=True, loop=False, punch_out=True, tempo=120.0, current_song_time=points[0][0], tracks=[], loop_start=0.0, loop_length=4.0, punch_in=False, session_automation_record=True, midi_recording_quantization=0, start_time=0.0)
    song.stop_playing = lambda: setattr(song, "is_playing", False); song.re_enabled = 0; p = Riding(); p.value = points[0][1]; ride.song = lambda: song
    was = {k: getattr(song, k) for k in ("loop", "loop_start", "loop_length", "punch_in", "punch_out", "session_automation_record", "midi_recording_quantization")}
    ride._riding = {"control": p, "pieces": [[points[0][0], end, points]], "was": was, "armed": [], "start": 0.0, "beat": 0.0, "waited": 0, "on": True, "done": 0, "begun": 1, "said": {}, "at": points[0][0], "bent": points[0][0], "clock": clock[0], "set": points[0][1]}
    for n in range(200):
        if not ride._riding: break
        song.current_song_time += step; clock[0] += step / 2
        if n == at_tick and happens: happens(song, p)
        ride._ride_on()
    return ride._rode, p
line = [[0.0, 0.0], [8.0, 1.0], [16.0, 0.0]]
told, p = ridden(line, 16.0); check("ride: whole, its corner recorded as itself", (told, max(p.given), p.given[-1]), ({"whole": True, "undo_steps": 2}, 1.0, 0.0))
check("ride: the corner also when a tick comes late", max(ridden(line, 16.0, step=0.37)[1].given), 1.0)
check("ride: ended from outside", [ridden(line, 16.0, h)[0].get("why") for h in (lambda s, p: setattr(s, "loop", True), lambda s, p: setattr(s, "record_mode", False), lambda s, p: setattr(s, "current_song_time", 1.0), lambda s, p: setattr(s, "current_song_time", 14.0), lambda s, p: setattr(s, "is_playing", False))],
      ["the loop was switched on meanwhile", "recording was switched off meanwhile", "the playhead was moved meanwhile", "the playhead was moved meanwhile", "Live stopped before the end"])
check("ride: ended early, the control goes back to its automation", ridden(line, 16.0, lambda s, p: setattr(s, "loop", True))[1].again, 1)
told, p = ridden([[0.0, 0.5]], 8.0, lambda s, p: setattr(p, "value", 0.9)); check("ride: a hand on a held value", (told, p.given), ({"moved_by_hand": 4.2, "whole": True, "undo_steps": 2}, [0.5, 0.9, 0.5]))
def lost(s, p): p.gone = True; s.is_playing = False
check("ride: the control's device deleted", ridden(line, 16.0, lost)[0]["why"], "the control is gone: its device or track was deleted meanwhile")
later = function("apps/ableton/commands/import-midi", "later_tempos")
check("import-midi: later tempos, back at the first", later([[0, 100.0], [8, 140.0], [12, 80.0], [14, 80.0], [20, 100.0]], 2000.0, 2024.0), (["2008=140.0", "2012=80.0"], 2020.0))
check("import-midi: later tempos, the last to the end; none", [later([[0, 100.0], [8, 90.5]], 0.0, 16.0), later([[0, 100.0]], 0.0, 16.0), later([[0, 100.0], [30, 90.0]], 0.0, 16.0)], [(["8=90.5"], 16.0), None, None])

script = "apps/ableton/remote-script/AbleHands/__init__.py"
class Knob:
    def __init__(self, name, value, default, enabled=True, quantized=False, automated=0): self.name, self.value, self.default_value, self.is_enabled, self.is_quantized, self.automation_state, self.min, self.max = name, value, default, enabled, quantized, automated, 0.0, 1.0
    def __str__(self): return "%g" % self.value
one = methods(script, "AbleHands", "_defaults"); one._turn = lambda p, v: setattr(p, "value", v); box = SimpleNamespace(name="Box")
knobs = lambda: [Knob("A", 0.5, 0.0), Knob("B", 0.2, 0.2), Knob("C", 0.9, 0.1, automated=1), Knob("D", 0.9, 0.1, enabled=False), Knob("On", 1, 0, quantized=True)]
check("defaults: a whole device", one._defaults(box, knobs(), True), {"ok": True, "device": "Box", "changed": [["A", "0.5", "0"], ["C", "0.9", "0.1"]], "same": 1, "switches_left": 1, "held": ["D"], "automated": ["C"]})
check("defaults: one control", one._defaults(box, knobs(), ["A"])["changed"], [["A", "0.5", "0"]])
check("defaults: refused", [one._defaults(box, knobs(), names)["ok"] for names in (["Z"], ["On"], ["D"], [], "A")], [False] * 5)
class Moved(Knob):      # as Live does it: a value it has already is no touch, another one stands over the automation; it says so only later
    def __init__(self, *a, **k): super().__init__(*a, **k); self.now = self.value; self.touched = False
    value = property(lambda self: self.now, lambda self, v: (setattr(self, "touched", getattr(self, "touched", False) or (hasattr(self, "now") and v != self.now)), setattr(self, "now", v)))
    def begin_gesture(self): pass
    end_gesture = begin_gesture
    def str_for_value(self, v): return "%g" % v
    def re_enable_automation(self): self.touched = False
def seat(name, **more):
    knob = lambda n, v, **k: Moved(n, v, 0.0, **dict(more.get(n, {}), **k)); chain = SimpleNamespace(name="A", mixer_device=SimpleNamespace(volume=knob("cv", 0.5), panning=knob("cp", 0.5), chain_activator=knob("co", 1.0), sends=[]), devices=[SimpleNamespace(name="Synth", can_have_chains=False, parameters=[knob("Cutoff", 0.4)])])
    rack = SimpleNamespace(name="Rack", can_have_chains=True, chains=[chain], parameters=[knob("Dynamics", 0.6), knob("Tone", 0.3)])
    return SimpleNamespace(name=name, devices=[rack], mixer_device=SimpleNamespace(volume=knob("fader", 0.7), panning=knob("pan", 0.5), track_activator=knob("switch", 0.0), sends=[]))
def holding(**over):
    it = methods(script, "AbleHands", "_hold", "_controls", "_knob", "_turn", "_called", "_named", "_plain", "_marked", re=re); it.FADER = "Track Volume"
    own = seat("Horn", **over); copy = seat("Horn ~export", **over); it.song = lambda: SimpleNamespace(tracks=[own, copy], return_tracks=[], is_playing=False); return it, own, copy
on = dict(automated=1); it, own, copy = holding(fader=on, switch=on, Cutoff=on, Dynamics=on, cv=dict(automated=1, enabled=False))
check("hold: lists what has automation, inside racks too", [c[0] for c in it._hold({})["automated"]["Horn"]], ["Track Volume", "Track On", "Dynamics", "A Volume", "A/Synth: Cutoff"])
check("hold: at the values they have, the switch on, not what a macro drives", it._hold({"track": "Horn", "on": True})["held"], [["Track Volume", "0.7"], ["Track On", "1"], ["Dynamics", "0.6"], ["A/Synth: Cutoff", "0.4"]])
cutoff = own.devices[0].chains[0].devices[0].parameters[0]; check("hold: touched although the value stays", (own.mixer_device.volume.touched, own.mixer_device.volume.value, cutoff.touched, cutoff.value), (True, 0.7, True, 0.4))
check("hold: given back", (it._hold({"on": False})["released"], own.mixer_device.volume.touched, it._held), (4, False, []))
it, own, copy = holding(fader=on, Dynamics=on); check("hold: on the copy, without what moves", (it._hold({"track": "Horn", "on": True, "copy": True, "but": ["Dynamics"]})["held"], own.mixer_device.volume.touched, copy.mixer_device.volume.touched, it._held), ([["Track Volume", "0.7"]], False, True, []))
it, own, copy = holding(fader=dict(automated=2)); it._hold({"track": "Horn", "on": True}); check("hold: one set by hand before is not given back", it._held, [])
check("hold: refused", [it._hold(dict(q, on=True))["ok"] for q in ({"track": "Tuba"}, {})], [False] * 2)
class Rack:      # as Live does it: stored at the end, nothing selected after deleting
    name, can_have_chains, macros_mapped, visible_macro_count = "Rack", True, [True, False] + [False] * 14, 8
    def __init__(self): self.parameters = [None] + [Knob("M%d" % i, 0.0, 0.0) for i in range(1, 17)]; self.kept = [0.1, 0.2, 0.3]; self.selected_variation_index = -1
    variation_count = property(lambda self: len(self.kept))
    def store_variation(self): self.kept.append(self.parameters[1].value)
    def delete_selected_variation(self): del self.kept[self.selected_variation_index]; self.selected_variation_index = -1
    def recall_selected_variation(self): self.parameters[1].value = self.kept[self.selected_variation_index]
    def add_macro(self): self.visible_macro_count += 1 if self.visible_macro_count == 1 else 2
    def remove_macro(self): self.visible_macro_count -= 1 if self.visible_macro_count == 2 else 2
def racked(**q):
    rack = Rack(); rack.parameters[1].value = 0.7; it = methods(script, "AbleHands", "_rack"); it._any_track = lambda name: SimpleNamespace(devices=[rack]); return it._rack(dict(q, track="T")), rack
check("rack: stored, replaced, deleted", [(r.kept, a["selected"]) for a, r in (racked(store=True), racked(update=1), racked(delete=0))], [([0.1, 0.2, 0.3, 0.7], 3), ([0.1, 0.3, 0.7], 2), ([0.2, 0.3], None)])
check("rack: recalled", racked(recall=2)[1].parameters[1].value, 0.3)
check("rack: macros shown", [racked(macros=n)[1].visible_macro_count for n in (1, 2, 6, 16)], [1, 2, 6, 16]); check("rack: a hidden macro that moves something", racked(macros=1)[0]["hidden"], [])
check("rack: refused", [racked(**q)[0]["ok"] for q in ({"macros": 7}, {"recall": 3}, {"delete": -1}, {"update": True}, {"store": True, "recall": 0})], [False] * 5)
class Pads:
    name, can_have_drum_pads = "Kit", True
    def __init__(self): self.all = [SimpleNamespace(name="Kick", in_note=36), SimpleNamespace(name="Snare", in_note=38)]; self.drum_pads = [Pad(self, n) for n in range(128)]
    def copy_pad(self, a, b): self.all += [SimpleNamespace(name=c.name, in_note=b) for c in self.all if c.in_note == a]
class Pad:
    def __init__(self, rack, note): self.rack, self.note = rack, note
    chains = property(lambda self: [c for c in self.rack.all if c.in_note == self.note]); name = property(lambda self: " ".join(c.name for c in self.chains))
    def delete_all_chains(self): self.rack.all = [c for c in self.rack.all if c.in_note != self.note]
def padded(**q):
    kit = Pads(); clip = SimpleNamespace(get_notes_extended=lambda note, *a: [1, 2] if note == 36 else []); it = methods(script, "AbleHands", "_pad"); it._called = lambda t: "T"
    it._named = lambda name: SimpleNamespace(devices=[kit], arrangement_clips=[clip], clip_slots=[]); a = it._pad(dict(q, track="T")); return a["ok"] and ([(p[0], p[1]) for p in a["pads"]], a.get("notes_without_sound"))
check("pads: listed, copied, emptied, on another key", [padded(), padded(note=36, copy_to=40), padded(note=36, empty=True), padded(note=36, key=40)],
      [([(36, "Kick"), (38, "Snare")], None), ([(36, "Kick"), (38, "Snare"), (40, "Kick")], None), ([(38, "Snare")], 2), ([(38, "Snare"), (40, "Kick")], 2)])
check("pads: another's place only with over", [padded(note=36, copy_to=38), padded(note=36, copy_to=38, over=True)], [False, ([(36, "Kick"), (38, "Kick")], None)])
check("pads: refused", [padded(**q) for q in ({"note": 37, "empty": True}, {"note": 36, "key": 128}, {"note": 36, "key": 36}, {"key": 40}, {"note": 36, "key": 40, "empty": True})], [False] * 5)
class Cuts:      # as Live does it: a slice stops short of its neighbors
    sample_rate, end_marker = 1000, 4000
    def __init__(self, style=2): self.slices, self.slicing_style, self.back = [0, 1000, 2000, 3000], style, 0
    def move_slice(self, old, new): i = self.slices.index(old); ends = self.slices + [self.end_marker]; self.slices[i] = max(ends[i - 1] + 10, min(ends[i + 1] - 10, new))
    def remove_slice(self, at): self.slices.remove(at)
    def reset_slices(self): self.back += 1
def recut(style=2, **q):
    x = Cuts(style); it = methods(script, "AbleHands", "_recut"); a = it._recut(q, SimpleNamespace(sample=x, playback_mode=2), lambda t, d: {"ok": True}, SimpleNamespace(is_frozen=False)); return a["ok"] and x.slices
check("slices: moved past where others were, taken out", [recut(move=[[37, 2.5], [38, 2.9]]), recut(move=[[38, 0.5], [37, 0.3]]), recut(move=[[37, 2.5]], remove=[38])], [[0, 2500, 2900, 3000], [0, 300, 500, 3000], [0, 2500, 3000]])
check("slices: refused", [recut(**q) for q in ({"move": [[37, 2.0]]}, {"move": [[36, 0.5]]}, {"remove": [36]}, {"remove": [37, 37]}, {"move": [[39, 4.0]]}, {"reset": True, "style": 3}, {"reset": True, "remove": [37]})], [False] * 7)
due = function("apps/ableton/commands/automate", "due")
check("automate: looked for just before the end", [due([[0, 0.0], [4, 1.0]], 4, False), due([[0, 0.0], [4, 1.0]], 8, False), due([[0, 0.0], [0.05, 1.0]], 0.05, False)], [[[0, 0.0], [3.95, 0.9875]], [[0, 0.0], [4, 1.0]], [[0, 0.0], [0.025, 0.5]]])

# fetch-pack: reading Live's list, and the whole way of a download against a Live that is only played here
def fetching(rows, sizes, there, name="Drum Essentials"):
    """rows: what the pack's row says at each look; sizes: the download's bytes by second; there: the second it is installed."""
    said, now = [], [1000.0]; rows = list(rows); path = "apps/ableton/commands/fetch-pack"
    class Not(Exception):
        def __init__(self, why, code=1, **more): super().__init__(why); self.code = code
    class Over(Exception): pass
    clock = SimpleNamespace(time=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + s)); at = lambda: int(now[0] - 1000)
    def step(n, patience):
        got = rows.pop(0) if len(rows) > 1 else rows[0]
        if isinstance(got, str) and got.startswith("!"): raise Not(got[1:])
        said.append("look: %s" % got)
        return got
    def end_well(n, **more): said.append("done"); raise Over()
    fetch = function(path, "fetch", settle=lambda: None, install=lambda n: said.append("installing"), time=clock, Not=Not, step=step, end_well=end_well, difflib=__import__("difflib"), say=lambda **a: said.append(a["step"]),
                     installed=lambda: [name] if there is not None and at() >= there else [], offered=lambda: ["Drum Essentials", "Drum Booth"],
                     bytes_of=lambda n: sizes[min(at(), len(sizes) - 1)], finished=lambda n: at() >= len(sizes))
    try: fetch(name)
    except Over: pass
    except Not as e: said.append("not: " + str(e))
    return [x for i, x in enumerate(said) if i == 0 or said[i - 1] != x]
check("fetch-pack: there already", fetching(["not begun"], [0], 0), ["done"])
check("fetch-pack: downloaded, then installed by Enter", fetching(["not begun", "downloaded"], range(0, 3000, 100), 60), ["look: not begun", "downloading", "look: downloaded", "installing", "done"])
check("fetch-pack: Live installs by itself", fetching(["downloading"], range(0, 3000, 100), 33), ["look: downloading", "downloading", "done"])
check("fetch-pack: locked at the start", fetching(["!the Mac's screen is locked"], [0], None), ["not: the Mac's screen is locked"])
check("fetch-pack: locked at the end, unlocked later", fetching(["not begun", "!the Mac's screen is locked", "downloaded"], range(0, 3000, 100), 150), ["look: not begun", "downloading", "waiting", "look: downloaded", "installing", "done"])
check("fetch-pack: no such pack", fetching(["not begun"], [0], None, "Drum Essential"), ["not: Live offers no pack called Drum Essential: did you mean Drum Essentials or Drum Booth?"])
check("fetch-pack: Live started again meanwhile", fetching(["not begun", "not begun", "downloading"], [0] * 25 + list(range(0, 3000, 100)), 70), ["look: not begun", "downloading", "look: not begun", "downloading", "look: downloading", "done"])
check("fetch-pack: stopped again and again", fetching(["paused"], [5], None)[-1], "not: Live stops this download again and again")
def installing(says, there, stuck=False):
    """The install step against a played Live. says: its window at each half second; there: from which look on the pack is there."""
    now, did, looks, path = [0.0], [], [0], "apps/ableton/commands/fetch-pack"
    class Not(Exception): pass
    def ask(q, w="6"): looks[0] += 1; x = says[min(looks[0], len(says)) - 1]; return {"open": 1, "message": x} if x else {"open": 0}
    clock = SimpleNamespace(time=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + s))
    run = function(path, "install", time=clock, Not=Not, ask=ask, files=lambda n: [__file__], os=os, json=json, hold=lambda s: None, settle=lambda: None, PROGRESS=re.compile(re.search(r'PROGRESS = re.compile\("(.*?)"\)', open(os.path.join(root, path)).read()).group(1)),
                   hands=lambda *a: (did.append(a[0]) if a[0] != "where" else None, "Live 12, hidden, not in front")[0:2], must=lambda *a: did.append(a[0]), say=lambda **a: did.append(a["step"]), here_now=lambda n: looks[0] >= there, windows=lambda: stuck,
                   subprocess=SimpleNamespace(run=lambda *a, **k: did.append("open")), busy=SimpleNamespace(front=lambda: "x", release=lambda *a: did.append("released")))
    try: did.append(run("Synth Essentials"))
    except Not as e: did.append(str(e))
    return did, looks[0]
check("fetch-pack: two windows after another", installing(["Installing Synth Essentials:"] * 8 + [""] * 2 + ["Rescanning files...:"] * 5 + [""], 9), (["show", "installing", "open", "hide", "released", None], 21))
check("fetch-pack: a window that stays", installing([""], 1, True)[0][-1], "a small window of Live's is still there: starting Live again clears it")
check("fetch-pack: a question while installing", installing(["Replace it?"], 99)[0], ["show", "installing", "open", "hide", "released", "Live is asking something: Replace it?"])
check("fetch-pack: nothing comes", fetching(["not begun", "downloading"], [5], None)[-1], "not: nothing has come for half an hour; Live goes on by itself, so this can be run again")

# a plug-in with a preset's knobs keeps the preset's name (sound with called and set), though it takes its own back
class Named:
    def __init__(self): self._name, self.heard, self.parameters = "TAL", [], [SimpleNamespace(name="Cutoff", value=0.0, min=0.0, max=1.0, is_enabled=True)]
    name = property(lambda self: self._name)
    @name.setter
    def name(self, to): self._name = to; [f() for f in self.heard]
    def add_name_listener(self, f): self.heard.append(f)
later = []; dress = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_dressed", "_keep_name", "_told_apart"); dress.schedule_message = lambda n, f: later.append(f)
plug = Named(); a = dress._dressed(SimpleNamespace(devices=[plug]), "Acid Saw", {"Cutoff": 0.25, "Nope": 1})
check("sound: the knobs, then the name", (a["loaded"], a["no_such_knob"], plug.name, plug.parameters[0].value, later), ("Acid Saw", ["Nope"], "Acid Saw", 0.25, []))
plug.name = "TAL"; plug.name = "TAL"; check("sound: a name taken back is given again, a tick later", (plug.name, len(later)), ("TAL", 1))
later.pop()(); check("sound: and it has it", (plug.name, later), ("Acid Saw", []))
plug.name = "Mine"; check("sound: another name, given by hand, stays", (plug.name, later), ("Mine", []))

# knobs that turn along music another program plays (glide), and what a render draws of them: made-up knobs, a made-up clock
tick = [1000.0]
glide = methods("apps/ableton/remote-script/AbleHands/__init__.py", "AbleHands", "_glide", "_glide_on", "_glide_back", "_moved_by_hand", "_raw", "_control", "_told_apart", time=SimpleNamespace(time=lambda: tick[0]))
def turner(name, value): return SimpleNamespace(name=name, value=value, min=0.0, max=1.0, is_enabled=True)
cutoff, one, two = turner("Cutoff", 0.3), turner("Sub", 0.1), turner("Sub", 0.9)
acid = SimpleNamespace(name="Acid", devices=[SimpleNamespace(name="TAL", parameters=[cutoff, one, two])]); glide._named = lambda n: acid if n == "Acid" else None; glide._is_yours = lambda t: False
glide._to_shown = lambda p, v: (float(v) / 10, None); glide.song = lambda: SimpleNamespace(master_track=None)
lines = [{"track": "Acid", "control": "Cutoff", "moves": [[10, 20, "2.00", "7.00"], [20, 21, "7.00", "2.00"]]}, {"track": "Acid", "control": "Sub (2)", "moves": [[0, 5, "1", "2"]]}, {"track": "Acid", "control": "Nope", "moves": [[0, 5, "1", "2"]]}]
def turned(second, **q): glide._glide(dict({"lines": lines, "zero": tick[0] - second, "until": tick[0] + 60}, **q)); return round(cutoff.value, 3), round(two.value, 3)
check("glide: a look changes nothing and says what is not there", (glide._glide({"look": True, "lines": lines})["missing"], cutoff.value), ([["Acid: Nope", "no control called 'Nope'"]], 0.3))
check("glide: before, in the middle of two moves and after", [turned(5), turned(15), turned(20.5), turned(25)], [(0.3, 0.9), (0.45, 0.9), (0.45, 0.9), (0.3, 0.9)])
check("glide: the second knob of one name", (turned(2.5), one.value), ((0.3, 0.15), 0.1))
check("glide: round and round", turned(35, round=[10, 30]), (0.45, 0.9))
tick[0] += 1; glide._glide_on(); check("glide: it goes on by itself", round(cutoff.value, 3), 0.5)
cutoff.value = 0.62; check("glide: turned by hand, it stands there outside its moves", (turned(25)[0], glide._glide({})["gliding"], cutoff.value), (0.62, 0, 0.62))
turned(15); tick[0] += 61; glide._glide_on(); check("glide: it is over by itself, and the knob back where it stood", (cutoff.value, glide._gliding), (0.62, None))
check("a point part of the way", round(glide._raw(cutoff, ["2", "7", 0.5])[0], 6), 0.45)

# knobs tied to MIDI controllers (tie): made-up knobs, a made-up Live that notes what it was asked to map
taken = []
sys.modules["Live"] = SimpleNamespace(MidiMap=SimpleNamespace(MapMode=SimpleNamespace(absolute="plain", absolute_14_bit="fine"), map_midi_cc=lambda h, p, n, c, mode, over: taken.append((p.name, n + 1, c, mode)) or True))
script = "apps/ableton/remote-script/AbleHands/__init__.py"; tree = ast.parse(open(os.path.join(root, script)).read())
body = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "AbleHands"); body.name = "Tier"; body.bases = [ast.Name("Plain", ast.Load())]
body.body = [n for n in body.body if isinstance(n, ast.FunctionDef) and n.name in ("build_midi_map", "_tie", "_tied_controls", "_control", "_told_apart")]
space = {"Plain": type("Plain", (), {"build_midi_map": lambda self, h: None}), "KNOB_CONTROLLERS": {1: "Dynamics", 16: "Technique"}}
tree.body = [body]; ast.fix_missing_locations(tree); space["AbleHands"] = None; exec(compile(tree, script, "exec"), space); space["AbleHands"] = space["Tier"]; tie = space["Tier"]()
class Knob(SimpleNamespace):
    __hash__ = object.__hash__; __eq__ = object.__eq__
    def __str__(self): return "%.1f" % (self.value * 10)
def bass(at): return SimpleNamespace(name="Acid", devices=[SimpleNamespace(name="TAL", parameters=[Knob(name="Cutoff", value=at, min=0.0, max=1.0, is_enabled=True), Knob(name="Saw", value=0.5, min=0.0, max=1.0, is_enabled=False)])])
its = [bass(0.3)]; asked = []; tie.song = lambda: SimpleNamespace(master_track=None, tracks=[]); tie._named = lambda n: its[0] if n == "Acid" else None; tie._is_yours = lambda t: False
tie.request_rebuild_midi_map = lambda: asked.append(1); tie.log_message = print
q = {"track": "Acid", "knobs": {"20": "Cutoff", "21": "Saw", "22": "Nope"}}; a = tie._tie(q)
check("tie: asked for, not made yet", (a["tied"], a["knobs"], [m[0] for m in a["missing"]], len(asked)), ([], {"Cutoff": {"at": 0.3, "shown": "3.0"}}, ["Saw", "Nope"], 1))
tie.build_midi_map(None); check("tie: in fine steps on channel 16", taken, [("Cutoff", 16, 20, "fine")])
check("tie: the same again changes nothing", (tie._tie(q)["tied"], tie._tie({})["tied"], len(asked)), (["Cutoff"], ["Cutoff"], 1))
its[0] = bass(0.7); a = tie._tie(q); check("tie: another device on the track is tied anew", (a["tied"], a["knobs"]["Cutoff"]["at"], len(asked)), ([], 0.7, 2))
tie.build_midi_map(None); check("tie: and then it is", tie._tie({})["tied"], ["Cutoff"])
del taken[:]; tie._tie({"track": "Acid", "knobs": {"20": "Cutoff"}, "fine": False, "channel": 3}); tie.build_midi_map(None); check("tie: in plain steps", taken, [("Cutoff", 3, 20, "plain")])
check("tie: the seats' controllers and those of the small steps are refused", [tie._tie({"track": "Acid", "knobs": k}).get("controllers") for k in ({"1": "Cutoff"}, {"20": "Cutoff", "52": "Saw"})], [[1], [20]])
del taken[:]; a = tie._tie({"off": True}); tie.build_midi_map(None); check("tie: off", (a["tied"], a["track"], taken, tie._tie({})["knobs"]), ([], None, [], {}))
tie._is_yours = lambda t: True; check("tie: the user's own track is left", tie._tie(q)["knobs"], {}); del sys.modules["Live"]

print("%d checks, %d wrong" % (len(done), len(wrong)))
for w in wrong: print("  " + w)
sys.exit(1 if wrong else 0)
