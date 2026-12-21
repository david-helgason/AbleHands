#!/usr/bin/env python3
"""notes2mid.py NOTES.json OUT.mid [BPM] : writes {"notes": [[start s, pitch, velocity, length s, channel 1-16], ...]}
(and optional "controls": [[start s, controller number, value, channel], ...])
as a type-1 MIDI file, one track per channel, at BPM (default 120). No libraries needed."""
import json, struct, sys
data = json.load(open(sys.argv[1])); notes = data["notes"]
controls = data.get("controls", [])   # optional: [[start s, controller, value, channel], ...]
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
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
tracks = [track([(0, b"\xff\x51\x03" + int(60_000_000 / bpm).to_bytes(3, "big"))])]
for ch in sorted({int(n[4]) for n in notes}):
    ev = [(0, b"\xff\x03" + vlq(len(f"Channel {ch}")) + f"Channel {ch}".encode())]
    # A silent anchor at the very start (controller 110, unassigned, value 0): Logic starts an
    # imported region at its first event, and with this every part's region starts at the same place.
    ev.append((0, bytes([0xB0 | ch - 1, 110, 0])))
    for s, p, v, d, c in notes:
        if int(c) == ch:
            ev += [(tick(s), bytes([0x90 | ch - 1, int(p), int(v)])), (tick(s + d), bytes([0x80 | ch - 1, int(p), 0]))]
    for s, cc, v, c in controls:
        if int(c) == ch: ev.append((tick(s), bytes([0xB0 | ch - 1, int(cc), int(v)])))
    tracks.append(track(ev))
open(sys.argv[2], "wb").write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks))
print(f"{len(tracks) - 1} channel tracks, {len(notes)} notes")
