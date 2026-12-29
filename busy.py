#!/usr/bin/env python3
"""Who is using Live or Logic right now, so a long job is not walked into.

    ./busy.py                                   what is held, as JSON
    ./busy.py take live "a study" --minutes 10  claim it across several commands
    ./busy.py release live

One file per app, ~/Library/Application Support/AbleHands/busy/<app>.json:
{"app": "live", "who": "AbleHands", "what": "render", "pid": 123, "since": 0.0, "until": 0.0}
A claim holds while its pid runs; a claim without a pid holds until "until". Any program may read
the files, and may write its own claim the same way (create the file only if it is not there).
The commands that change the set or the project, or press things on screen, claim the app themselves
and refuse when somebody else holds it. A program that already holds a claim passes its name in
ABLEHANDS_BUSY_WHO and, when the claim has a pid, that pid in ABLEHANDS_BUSY_PID: its commands then
go ahead."""
import atexit, contextlib, fcntl, json, os, re, subprocess, sys, time

FOLDER = os.path.expanduser("~/Library/Application Support/AbleHands/busy")
APPS = ("live", "logic")

def _path(app): return os.path.join(FOLDER, app + ".json")
def _me(): return os.environ.get("ABLEHANDS_BUSY_WHO", "AbleHands")

@contextlib.contextmanager
def _alone():
    """Looking, clearing a lapsed claim and writing one happen as one step among our own commands:
    without this two of them could each clear the same dead claim, the second removing the first's new one."""
    os.makedirs(FOLDER, exist_ok=True)
    with open(os.path.join(FOLDER, ".lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield

def options(doc, *known):
    """A command's own --options: an unknown one stops it before anything is done. A misspelled
    "--look" used to be passed over, and the command then acted."""
    wrong = [a for a in sys.argv[1:] if a.startswith("--") and a not in known]
    if wrong: sys.exit("unknown option %s\n\n%s" % (" ".join(wrong), doc))

def _stop(why): print(json.dumps({"ok": False, "done": False, "ready": False, "why": why}, ensure_ascii=False)); sys.exit(1)

def read(path, *keys):
    """A JSON file somebody named, as a dict that holds the keys; anything else ends the command with one line saying what is wrong."""
    try:
        with open(path) as f: data = json.load(f)
    except OSError as e: _stop("cannot read %s: %s" % (path, e.strerror))
    except ValueError as e: _stop("%s is not JSON: %s" % (path, e))
    if not isinstance(data, dict): _stop("%s holds no JSON object" % path)
    missing = [k for k in keys if k not in data]
    if missing: _stop("%s has no \"%s\"" % (path, missing[0]))
    return data

def folder_for(path):
    """Asked before the work, not after it: can a file be written at this path? Makes its folder when it is missing."""
    folder = os.path.dirname(os.path.abspath(path))
    try: os.makedirs(folder, exist_ok=True)
    except OSError as e: _stop("cannot make the folder %s: %s" % (folder, e.strerror))
    if not os.access(folder, os.W_OK): _stop("cannot write in " + folder)

def number(option, default):
    """The number after an option on the command line."""
    if option not in sys.argv: return default
    try: return float(sys.argv[sys.argv.index(option) + 1])
    except (ValueError, IndexError): _stop("%s needs a number" % option)

def front():
    """The bundle id of the app in front, or None: for a command that must bring its app forward and puts the other one back."""
    text = subprocess.run("lsappinfo info -only bundleid $(lsappinfo front)", shell=True, capture_output=True, text=True).stdout
    found = re.search(r'"?(?:bundleID|CFBundleIdentifier)"?\s*=\s*"([^"]+)"', text)
    return found.group(1) if found else None

def holder(app):
    """The claim that holds the app now, or None. A claim that has lapsed is removed."""
    with _alone(): return _holder(app)

def _holder(app):
    try:
        with open(_path(app)) as f: c = json.load(f)
    except FileNotFoundError: return None
    except (OSError, ValueError):
        # Half written this very moment, or damaged: held for a few seconds, then cleared.
        try:
            if time.time() - os.path.getmtime(_path(app)) < 10: return {"app": app, "who": "?", "what": "unreadable claim"}
        except OSError: return None
        c = {}
    if c.get("pid"):
        try: os.kill(int(c["pid"]), 0); return c
        except ProcessLookupError: pass
        except PermissionError: return c
    elif c.get("until", 0) > time.time(): return c
    try: os.remove(_path(app))
    except OSError: pass
    return None

def _write(app, claim):
    os.makedirs(FOLDER, exist_ok=True)
    try: fd = os.open(_path(app), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError: return False
    with os.fdopen(fd, "w") as f: json.dump(claim, f)
    return True

def claim(app, what):
    """For a command: holds the app until it exits. Returns None, or the claim that is in the way."""
    with _alone():
        for _ in range(3):
            c = _holder(app)
            if c:
                # Our own side's claim: a parent command, or a claim taken by hand.
                if c.get("who") == _me() and (not c.get("pid") or str(c["pid"]) == os.environ.get("ABLEHANDS_BUSY_PID")): return None
                return c
            if _write(app, {"app": app, "who": _me(), "what": what, "pid": os.getpid(), "since": time.time()}):
                os.environ["ABLEHANDS_BUSY_PID"] = str(os.getpid())       # the commands this one runs are part of it
                atexit.register(release, app, os.getpid())
                return None
        return _holder(app) or {"app": app, "who": "?", "what": "could not claim"}

def release(app, pid=None):
    with _alone():
        c = _holder(app)
        if c and c.get("who") == _me() and c.get("pid") == pid:
            try: os.remove(_path(app))
            except OSError: pass
            return True
        return False

def system_question():
    """What macOS itself is asking on the screen (may an app use the media library, the microphone ...), or None. While such a question waits, an app that opens a
    file panel hangs until it is answered, and only the user may answer it."""
    hands = os.path.join(os.path.dirname(os.path.realpath(__file__)), "bin/hands"); app = ["--app", "com.apple.UserNotificationCenter"]
    try:
        if "AXSystemDialog" not in subprocess.run([hands, "where", *app], capture_output=True, text=True, timeout=10).stdout: return None
        seen = subprocess.run([hands, "see", "--max", "12", *app], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired): return None
    said = re.findall(r"StaticText =(.*?)(?: \[[a-z,]+\])? \(", seen)
    return "macOS asks on the screen: \"%s\". Until the user answers it, a file panel would hang the app" % (said[0].strip() if said else "?")

def words(c): return "%s is in use: %s (%s)" % (c.get("app"), c.get("what"), c.get("who"))

def _float_sound(path):
    """Whether a WAVE file of 32-bit float (which the wave module does not read) holds sound; None when it is not one."""
    import array, struct
    try:
        with open(path, "rb") as f:
            if f.read(4) not in (b"RIFF", b"RF64") or not f.read(8).endswith(b"WAVE"): return None
            kind = None
            while True:
                head = f.read(8)
                if len(head) < 8: return None
                size = struct.unpack("<I", head[4:])[0]
                if head[:4] == b"fmt ":
                    d = f.read(size + size % 2); kind = struct.unpack("<H", d[24:26] if d[:2] == b"\xfe\xff" else d[:2])[0], struct.unpack("<H", d[14:16])[0]
                elif head[:4] == b"data":
                    if kind != (3, 32): return None
                    while True:
                        a = array.array("f"); data = f.read(min(1 << 20, size)); size -= len(data)
                        a.frombytes(data[:len(data) // 4 * 4])
                        if not a: return False
                        if max(a) > 1.25e-4 or min(a) < -1.25e-4: return True
                else: f.seek(size + size % 2, 1)
    except (OSError, struct.error): return None

def silent(path):
    """True when a WAVE file holds no sound (under about -78 dBFS; dither alone is near -138), None when it
    cannot be told (another type, or 8 bit). Reads until the first sound. Python 3.13 has no audioop."""
    import wave
    loud = _float_sound(path)
    if loud is not None: return not loud
    try: w = wave.open(path)
    except (wave.Error, EOFError): return None
    small = bytes(range(4)) + bytes(range(252, 256))          # a quiet sample's two highest bytes: 00 0x or ff fx
    with w:
        n = w.getsampwidth()
        if n < 2: return None
        while True:
            data = w.readframes(1 << 16)
            if not data: return True
            if data[n - 1::n].translate(None, b"\x00\xff") or data[n - 2::n].translate(None, small): return False
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(json.dumps({app: holder(app) for app in APPS})); sys.exit(0)
    if len(a) < 2 or a[0] not in ("take", "release") or a[1] not in APPS: sys.exit(__doc__)
    if a[0] == "release":
        done = release(a[1])
        print(json.dumps({"ok": done or holder(a[1]) is None, "held": holder(a[1])})); sys.exit(0 if holder(a[1]) is None else 1)
    minutes = float(a[a.index("--minutes") + 1]) if "--minutes" in a else 10
    what = a[2] if len(a) > 2 and not a[2].startswith("--") else "in use"
    with _alone():
        c = _holder(a[1])
        if c and c.get("who") == _me() and not c.get("pid"): os.remove(_path(a[1]))   # taking it again extends it
        ok = _holder(a[1]) is None and _write(a[1], {"app": a[1], "who": _me(), "what": what, "pid": None, "since": time.time(), "until": time.time() + minutes * 60})
    print(json.dumps({"ok": ok, "held": holder(a[1])})); sys.exit(0 if ok else 1)
