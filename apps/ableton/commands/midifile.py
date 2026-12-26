"""Standard MIDI files, for import-midi and export-midi: read(path) and write(path, ...). Everything is in beats (quarter notes)."""
import struct

class NotRead(ValueError): pass

def _number(d, at):
    value = 0
    while True:
        byte = d[at]; at += 1; value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80: return value, at

def read(path):
    """{"tempos": [[beat, BPM]], "signatures": [[beat, "4/4"]], "markers": [[beat, NAME]], "parts": [{"name", "channel", "notes": [[pitch, beat, length, velocity]],
    "pedal": [[beat, value]]}]}. A part is one channel of one track, in the file's order; tracks without notes are left out."""
    with open(path, "rb") as f: d = f.read()
    if d[:4] != b"MThd": raise NotRead("not a MIDI file")
    _, _, division = struct.unpack(">HHH", d[8:14])
    if division & 0x8000: raise NotRead("a MIDI file timed in frames, not in beats")
    tempos, signatures, markers, parts = [], [], [], []; pos = 8 + struct.unpack(">I", d[4:8])[0]; beat = lambda tick: round(tick / division, 4)
    try:
        while pos + 8 <= len(d):
            kind, size = d[pos:pos + 4], struct.unpack(">I", d[pos + 4:pos + 8])[0]; at = pos + 8; pos = end = at + size
            if kind != b"MTrk": continue
            tick = status = 0; name = ""; held, mine, feet = {}, {}, {}
            while at < end:
                delta, at = _number(d, at); tick += delta
                if d[at] & 0x80: status = d[at]; at += 1
                if status == 0xFF:
                    meta = d[at]; length, at = _number(d, at + 1); body = d[at:at + length]; at += length
                    text = lambda: body.decode("utf-8", "replace").strip("\0 ")
                    if meta == 0x03 and not name: name = text()
                    if meta == 0x06: markers.append([beat(tick), text()])
                    if meta == 0x51 and length == 3 and any(body): tempos.append([beat(tick), round(60e6 / int.from_bytes(body, "big"), 3)])
                    if meta == 0x58 and length >= 2: signatures.append([beat(tick), "%d/%d" % (body[0], 2 ** body[1])])
                elif status in (0xF0, 0xF7): length, at = _number(d, at); at += length
                elif status < 0x80: raise NotRead("a damaged MIDI file")
                else:
                    high, channel = status & 0xF0, (status & 0x0F) + 1; first = d[at]; at += 1; second = 0
                    if high not in (0xC0, 0xD0): second = d[at]; at += 1
                    if high == 0xB0 and first == 64: feet.setdefault(channel, []).append([beat(tick), second])
                    if high == 0x90 and second: held.setdefault((channel, first), []).append((tick, second))
                    elif high in (0x80, 0x90) and held.get((channel, first)):
                        start, velocity = held[(channel, first)].pop(0)
                        mine.setdefault(channel, []).append([first, beat(start), max(beat(tick - start), 0.001), velocity])
            for channel in sorted(mine):
                parts.append({"name": (name or "Track %d" % (len(parts) + 1)) + (" ch %d" % channel if len(mine) > 1 else ""), "channel": channel,
                              "notes": sorted(mine[channel], key=lambda n: (n[1], n[0])), "pedal": feet.get(channel, [])})
    except IndexError: raise NotRead("a MIDI file that ends too early")
    return {"tempos": sorted(tempos), "signatures": sorted(signatures), "markers": sorted(markers), "parts": parts}

def write(path, parts, tempo=120.0, signature="4/4", markers=(), division=480):
    """parts: [[name, channel, [[pitch, beat, length, velocity], ...]], ...], a track of the file each."""
    def size(n):
        out = [n & 0x7F]; n >>= 7
        while n: out.append((n & 0x7F) | 0x80); n >>= 7
        return bytes(reversed(out))
    def meta(kind, body): return bytes([0xFF, kind]) + size(len(body)) + body
    def track(events):      # (tick, order at one tick, bytes): what ends comes before what begins
        data, last = b"", 0
        for tick, _, raw in sorted(events): data += size(tick - last) + raw; last = tick
        data += b"\x00\xff\x2f\x00"; return b"MTrk" + struct.pack(">I", len(data)) + data
    at = lambda beat: int(round(beat * division)); num, den = (int(x) for x in signature.split("/"))
    tracks = [track([(0, 0, meta(0x51, int(round(60e6 / tempo)).to_bytes(3, "big"))), (0, 0, meta(0x58, bytes([num, den.bit_length() - 1, 24, 8])))]
                    + [(at(b), 1, meta(0x06, str(name).encode())) for b, name in markers])]
    for name, channel, notes in parts:
        events = [(0, 0, meta(0x03, name.encode()))]
        for pitch, beat, length, velocity in notes:
            on = at(beat); off = max(on + 1, at(beat + length))
            events += [(on, 2, bytes([0x8F + channel, int(pitch), max(1, min(127, int(round(velocity))))])), (off, 1, bytes([0x7F + channel, int(pitch), 0]))]
        tracks.append(track(events))
    with open(path, "wb") as f: f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), division) + b"".join(tracks))
