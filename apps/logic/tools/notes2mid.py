#!/usr/bin/env python3
"""notes2mid.py NOTES.json OUT.mid [BPM] : writes {"notes": [[start s, pitch, velocity, length s, channel 1-16], ...]}
(and optional "controls": [[start s, controller number, value, channel], ...])
as a type-1 MIDI file, one track per channel, at BPM (default 120). No libraries needed.
A note may carry a sixth item, an articulation name ("Pizzicato", "Staccato"...): such notes go to
their own track "Channel N <articulation>", which seat-import turns into a region with that articulation.
An optional "markers": [[start s, "name"], ...] becomes named markers; Logic keeps them when the
file is OPENED as a new project (not when it is imported into one).
An optional "signature": "3/4" is written into the file (the beat of the tempo stays the quarter note).
A fourth argument "only=11,12" writes just those channels (for re-importing the parts that changed)."""
import json, struct, sys
if len(sys.argv) < 3: sys.exit(__doc__)
def wrong(data, bpm):
    """What is wrong with the notes, or None. A channel 17 or a pitch 200 used to go into the file as something else."""
    if not isinstance(data, dict) or not isinstance(data.get("notes"), list): return 'the file needs "notes": [[start s, pitch, velocity, length s, channel], ...]'
    if not 5 <= bpm <= 990: return "the tempo goes from 5 to 990"
    try:
        for n in data["notes"]:
            if len(n) < 5 or not (float(n[0]) >= 0 and 0 <= int(n[1]) <= 127 and 0 <= int(n[2]) <= 127 and float(n[3]) >= 0 and 1 <= int(n[4]) <= 16):
                return "%s is no note [start s, pitch 0-127, velocity 0-127, length s, channel 1-16]" % (n,)
        for c in data.get("controls", []):
            if len(c) != 4 or not (float(c[0]) >= 0 and 0 <= int(c[1]) <= 127 and 0 <= int(c[2]) <= 127 and 1 <= int(c[3]) <= 16):
                return "%s is no controller [start s, number 0-127, value 0-127, channel 1-16]" % (c,)
        num, den = (int(x) for x in str(data.get("signature", "4/4")).split("/"))
        if not 1 <= num <= 99 or den not in (1, 2, 4, 8, 16, 32): return "signature is like 3/4 or 6/8"
    except (TypeError, ValueError): return "a note, a controller or the signature is not in the form described"
    return None
try: data = json.load(open(sys.argv[1])); bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
except (OSError, ValueError) as e: sys.exit("notes2mid: %s" % e)
bad = wrong(data, bpm)
if bad: sys.exit("notes2mid: " + bad)
notes = data["notes"]
controls = data.get("controls", [])   # optional: [[start s, controller, value, channel], ...]
if len(sys.argv) > 4 and sys.argv[4].startswith("only="):
    only = {int(c) for c in sys.argv[4][5:].split(",") if c}
    notes = [n for n in notes if int(n[4]) in only]; controls = [c for c in controls if int(c[3]) in only]
PPQ = 480; tick = lambda s: int(round(s * bpm / 60 * PPQ))
def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n: out.append((n & 0x7F) | 0x80); n >>= 7
    return bytes(reversed(out))
def track(events):
    data = b""; last = 0
    for at, raw in sorted(events, key=lambda e: (e[0], {0x80: 0, 0xB0: 1}.get(e[1][0] & 0xF0, 2))):
        data += vlq(at - last) + raw; last = at
    data += b"\x00\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + data
num, den = (int(x) for x in str(data.get("signature", "4/4")).split("/"))   # optional "signature": "3/4"
tracks = [track([(0, b"\xff\x58\x04" + bytes([num, den.bit_length() - 1, 24, 8])),
                 (0, b"\xff\x51\x03" + int(60_000_000 / bpm).to_bytes(3, "big"))]
                + [(tick(s), b"\xff\x06" + vlq(len(str(m).encode())) + str(m).encode()) for s, m in data.get("markers", [])])]
art = lambda n: str(n[5]) if len(n) > 5 and n[5] else ""
for ch, style in sorted({(int(n[4]), art(n)) for n in notes}):
    name = f"Channel {ch}" + (f" {style}" if style else "")
    ev = [(0, b"\xff\x03" + vlq(len(name.encode())) + name.encode())]
    # A silent anchor at the very start (controller 110, unassigned, value 0): Logic starts an
    # imported region at its first event, and with this every part's region starts at the same place.
    ev.append((0, bytes([0xB0 | ch - 1, 110, 0])))
    for n in notes:
        s, p, v, d, c = n[:5]
        if int(c) == ch and art(n) == style:
            ev += [(tick(s), bytes([0x90 | ch - 1, int(p), int(v)])), (tick(s + d), bytes([0x80 | ch - 1, int(p), 0]))]
    if not style:   # controllers ride with the plain part
        for s, cc, v, c in controls:
            if int(c) == ch: ev.append((tick(s), bytes([0xB0 | ch - 1, int(cc), int(v)])))
    tracks.append(track(ev))
open(sys.argv[2], "wb").write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks))
print(f"{len(tracks) - 1} part tracks, {len(notes)} notes")
