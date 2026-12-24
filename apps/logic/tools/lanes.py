"""What the Tracks area holds, read through bin/hands: used by render and seat-import.
look() gives ({track number: track name}, {track number: [region names]}).
Regions are found through the lane that is named like the track ("Track 3 “Horn”"), not by a fixed
place in the window: the Live Loops grid, when it shows, moves the lanes to another place."""
import os, re, subprocess
HANDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../bin/hands")
LINE = re.compile(r'^(w[\d/]+)  (LayoutItem|LayoutArea) "(.*?)"(?= [=\[(#])')

def read(text):
    tracks, lanes, regions = {}, {}, {}
    for line in text.splitlines():
        m = LINE.match(line)
        if not m: continue
        path, kind, name = m.groups()
        t = re.fullmatch(r"Track (\d+) “(.*)”(?:, (?:mute|solo))*", name)      # Logic adds ", mute" and ", solo" to a track's name
        if t and kind == "LayoutItem": tracks[int(t.group(1))] = t.group(2)
        elif t: lanes[path] = int(t.group(1))
        elif kind == "LayoutItem" and path.rsplit("/", 1)[0] in lanes: regions.setdefault(lanes[path.rsplit("/", 1)[0]], []).append(name)
    return tracks, regions

def look():
    text = ""
    for kind in ("LayoutArea", "LayoutItem"):      # the lanes first, then what lies on them
        text += subprocess.run([HANDS, "see", "--kind", kind, "--max", "20000"], capture_output=True, text=True).stdout + "\n"
    return read(text)

def left_on(text):
    """What is switched on in the project and would silence a bounce: ([why nothing or too little would sound], {muted track numbers})."""
    silent, muted, strip = [], set(), ""
    for line in text.splitlines():
        path = line.split(" ", 1)[0]
        t = re.search(r'LayoutItem "Track (\d+) “(.*)”((?:, (?:mute|solo))*)" ', line)
        if t and ", solo" in t.group(3): silent.append("solo is on for track %s “%s” (recipe strip-solo, state 0)" % t.group(1, 2))
        if t and ", mute" in t.group(3): muted.add(int(t.group(1)))
        if re.match(r'w\d+/0/.*CheckBox "Solo" =1', line): silent.append("the control bar's Solo is on (recipe solo-mode, state 0)")
        s = re.search(r'LayoutItem "(.*?)" \[', line)
        if s and not t: strip, at = s.group(1), path
        if strip in ("Stereo Out", "Master") and path.startswith(at + "/") and 'Button "mute" =on' in line: silent.append("%s is muted (recipe output-mute, state 0)" % strip)
    return list(dict.fromkeys(silent)), muted

def check():
    return left_on(subprocess.run([HANDS, "see", "--max", "20000"], capture_output=True, text=True).stdout)
