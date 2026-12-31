"""Presets for Logic's Scripter that make a seat answer key switches on every track, not only on the one with the focus.

Logic itself lets live key switches through to the selected track alone. Scripter sits in the seat's own MIDI slot, so it sees every
note that reaches the seat: it takes the switch out and gives the notes after it the articulation the switch names.
write() puts the presets where Logic keeps the user's own, and says which it wrote anew.

A .pst for Scripter is the default one with another script in it: 4104 bytes of head (its first four are the file's length), the script
twice, once as TSCS and once as TSDE (four letters, the length of the chunk with its own 8 bytes, a binary property list holding the
text), and 12 bytes of tail. Read out of Logic 13.0.1's own presets."""
import os, plistlib, struct

DEFAULT = "/Applications/Logic Pro.app/Contents/Resources/Plug-In Settings/Scripter/#default.pst"
FOLDER = os.path.expanduser("~/Music/Audio Music Apps/Plug-In Settings/Scripter")
HEAD, SWITCHES = 4104, 18      # keys 0 to 17 are switches, no seat sounds there

# key -> articulation ID, as Logic's own articulation sets for the Studio instruments have them
STYLES = {
    "AbleHands winds": {0: 1, 2: 2},
    "AbleHands brass": {0: 1, 1: 14, 2: 6, 3: 7, 4: 8, 5: 2, 6: 4, 7: 10, 8: 5, 9: 11, 10: 9, 11: 12, 12: 13, 13: 16, 14: 15},
    "AbleHands strings": {0: 1, 1: 31, 2: 19, 3: 25, 4: 23, 5: 3, 6: 2, 7: 28, 8: 29, 9: 30, 10: 10, 11: 12, 12: 17, 13: 16, 14: 21, 15: 20, 16: 27, 17: 26},
}

SCRIPT = """// Written by AbleHands (apps/logic/tools/styles_preset.py): change it there.
// Key switches for a track that is not selected. A note below %(switches)d is a switch: it is not sent on,
// and the notes after it carry its articulation. Until a switch comes, notes pass as they are.
var STYLE = {%(table)s};
var now = 0, given = {};

function HandleMIDI(event) {
	if (event instanceof Note && event.pitch < %(switches)d) {
		if (event instanceof NoteOn && STYLE[event.pitch]) now = STYLE[event.pitch];
		return;
	}
	if (event instanceof NoteOn && now) { event.articulationID = now; given[event.pitch] = now; }
	else if (event instanceof NoteOff && given[event.pitch]) { event.articulationID = given[event.pitch]; delete given[event.pitch]; }
	event.send();
}

function Reset() { now = 0; given = {}; }
"""

def text(name):
    return SCRIPT % {"switches": SWITCHES, "table": ", ".join(f"{k}: {v}" for k, v in sorted(STYLES[name].items()))}

def preset(script):
    """The bytes of a Scripter preset holding this script."""
    with open(DEFAULT, "rb") as f: was = f.read()
    if was[HEAD:HEAD + 4] != b"TSCS" or was[-12:-8] != b"WDNW": raise SystemExit("Logic's own Scripter preset is not built as it was in 13.0.1: no preset was written")
    held = plistlib.dumps(script, fmt=plistlib.FMT_BINARY); size = struct.pack("<I", len(held) + 8)
    out = was[4:HEAD] + b"TSCS" + size + held + b"TSDE" + size + held + was[-12:]
    return struct.pack("<I", len(out) + 4) + out

def read(data):
    """The script a preset holds."""
    n = struct.unpack("<I", data[HEAD + 4:HEAD + 8])[0]
    return plistlib.loads(data[HEAD + 8:HEAD + n])

def write():
    os.makedirs(FOLDER, exist_ok=True); new = []
    for name in STYLES:
        path, data = os.path.join(FOLDER, name + ".pst"), preset(text(name))
        if os.path.exists(path):
            with open(path, "rb") as f:
                if f.read() == data: continue
        with open(path, "wb") as f: f.write(data)
        new.append(name)
    return new

if __name__ == "__main__":
    with open(DEFAULT, "rb") as f: own = f.read()
    assert preset(read(own)) == own, "building Logic's own preset anew gives other bytes"
    print("written: " + (", ".join(write()) or "none, all were there"))
