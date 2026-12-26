#!/usr/bin/env python3
"""The notes of a MIDI file:   apps/logic/tools/mid2notes.py FILE.mid [--by-track]

One JSON line: {"tempo": first tempo in BPM, "notes": [[channel 1-16, pitch, start beat, length in
beats, velocity, track name], ...]}. Beats are the file's own; a region exported from Logic keeps
its place in the song. Only the first tempo is given. Logic names a file's tracks after its regions and
adds the name of Logic's own track: --by-track gives {"tempo", "seats": {TRACK: [[pitch, beat, length,
velocity], ...]}, "channels": {TRACK: channel}} by that name instead, the form render takes."""
import json, struct, sys
by_track = "--by-track" in sys.argv
if len(sys.argv) != 2 + by_track: sys.exit(__doc__)
data = open([a for a in sys.argv[1:] if a != "--by-track"][0], "rb").read()
if data[:4] != b"MThd": sys.exit("not a MIDI file")
_, tracks, division = struct.unpack(">HHH", data[8:14])
if division & 0x8000: sys.exit("a file timed in SMPTE frames, not beats")
pos = 8 + struct.unpack(">I", data[4:8])[0]; notes = []; tempo = None
def number(at):
    value = 0
    while True:
        byte = data[at]; at += 1; value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80: return value, at
while pos + 8 <= len(data):
    kind, size = data[pos:pos + 4], struct.unpack(">I", data[pos + 4:pos + 8])[0]
    at, end = pos + 8, pos + 8 + size; pos = end
    if kind != b"MTrk": continue
    tick = 0; status = 0; held = {}; name = own = ""; mine = []
    while at < end:
        delta, at = number(at); tick += delta
        if data[at] & 0x80: status = data[at]; at += 1
        if status == 0xFF:
            meta = data[at]; at += 1; length, at = number(at); body = data[at:at + length]; at += length
            if meta == 0x03: name = body.decode("utf-8", "replace")
            if meta == 0x04: own = body.decode("utf-8", "replace")
            if meta == 0x51 and tempo is None: tempo = round(60000000 / int.from_bytes(body, "big"), 3)
        elif status in (0xF0, 0xF7):
            length, at = number(at); at += length
        else:
            high, channel = status & 0xF0, (status & 0x0F) + 1
            first = data[at]; at += 1
            second = 0
            if high not in (0xC0, 0xD0): second = data[at]; at += 1
            if high == 0x90 and second: held.setdefault((channel, first), []).append((tick, second))
            elif high in (0x80, 0x90) and held.get((channel, first)):
                start, velocity = held[(channel, first)].pop(0)
                mine.append([channel, first, round(start / division, 4), round((tick - start) / division, 4), velocity])
    notes += [n + [(own or name) if by_track else name] for n in mine]
notes.sort(key=lambda n: (n[2], n[0], n[1]))
if by_track:
    seats, channels = {}, {}
    for channel, pitch, start, length, velocity, track in notes: seats.setdefault(track, []).append([pitch, start, length, velocity]); channels.setdefault(track, channel)
    print(json.dumps({"tempo": tempo, "seats": seats, "channels": channels}, ensure_ascii=False))
else: print(json.dumps({"tempo": tempo, "notes": notes}, ensure_ascii=False))
