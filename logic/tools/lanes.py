"""What the Tracks area holds, read through bin/hands: used by render and seat-import.
look() gives ({track number: track name}, {track number: [region names]}).
Regions are found through the lane that is named like the track ("Track 3 “Horn”"), not by a fixed
place in the window: the Live Loops grid, when it shows, moves the lanes to another place."""
import os, re, subprocess
HANDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bin/hands")
LINE = re.compile(r'^(w[\d/]+)  (LayoutItem|LayoutArea) "(.*?)"(?= [=\[(#])')

def read(text):
    tracks, lanes, regions = {}, {}, {}
    for line in text.splitlines():
        m = LINE.match(line)
        if not m: continue
        path, kind, name = m.groups()
        t = re.fullmatch(r"Track (\d+) “(.*)”", name)
        if t and kind == "LayoutItem": tracks[int(t.group(1))] = t.group(2)
        elif t: lanes[path] = int(t.group(1))
        elif kind == "LayoutItem" and path.rsplit("/", 1)[0] in lanes: regions.setdefault(lanes[path.rsplit("/", 1)[0]], []).append(name)
    return tracks, regions

def look():
    text = ""
    for kind in ("LayoutArea", "LayoutItem"):      # the lanes first, then what lies on them
        text += subprocess.run([HANDS, "see", "--kind", kind, "--max", "20000"], capture_output=True, text=True).stdout + "\n"
    return read(text)
