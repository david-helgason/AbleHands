"""AbleHands for Ableton Live: a small control surface script of our own.

Live loads it when the user picks "AbleHands" under Settings > Link, Tempo & MIDI > Control Surface.
It listens on 127.0.0.1 (UDP, port below) and answers one JSON question per packet with one JSON
answer. Nothing leaves this Mac; nothing is pressed on screen; no Accessibility permission is used.

Questions ("ask"):
  state                       what is open: tempo, playing, every track with its MIDI input, channel,
                              monitoring and devices
  ready   seats=[...]         are these seats listening?  seat = {"name", "port", "channel"}
  setup   seats=[...]         make what is missing: one MIDI track per seat, input = port and channel,
                              monitoring In, and seat["instrument"] loaded when the track has none
  clip    track=NAME length=BEATS notes=[[pitch, start, duration, velocity], ...] [slot=0] [fire=true]
                              write notes into a Session clip (and start it)
  arrange track=NAME start=BEAT length=BEATS notes=[...] [replace=true]   the same into the Arrangement
                              (replace: first remove the track's clips; with no notes, only that)
  yours   [mark=NAME] [release=NAME] [content=true]   the tracks the user edits (" (yours)" ends their name); nothing else writes to them
  monitor track=NAME state=In|Auto|Off
  sound   track=NAME name=TEXT [in=sounds|instruments|packs]  replace the track's devices by a browser sound
  browse  in=packs [path=[...]]                               list names in Live's browser
  dialog  [press=N]            what Live is asking; press its button N (counted from 0)
  delete  track=NAME
  bus     seats=[NAMES] [name=Mix] [reverb=true]             all seats play into one audio track
  record  on=true|false [from=Mix] [into=Render] [start=BEAT]  record that track to a file, in real time
  macro   track=NAME [name=TEXT [value=N]]   read or set a knob of the track's first device
  volume  track=NAME [value=0..1]            a track's fader (0.85 is 0 dB)
  main    [volume=0..1]        Live's main volume (0.85 is 0 dB)
  version
  explore code=PYTHON          learning only, and only while a marker file exists (see below)
  play / stop / tempo bpm=N
"""
import json, os, random, re, socket, time

from _Framework.ControlSurface import ControlSurface

PORT = 19741
VERSION = 92
MONITOR = {0: "In", 1: "Auto", 2: "Off"}
KNOB_CONTROLLERS = {1: "Dynamics", 16: "Technique"}
YOURS = " (yours)"      # at the end of a track's name: the user edits this track, so nothing here writes to it


def create_instance(c_instance):
    return AbleHands(c_instance)


class AbleHands(ControlSurface):
    def __init__(self, c_instance):
        super(AbleHands, self).__init__(c_instance)
        self._sock = None
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", PORT))
            s.setblocking(False)
            self._sock = s
            self.log_message("AbleHands: listening on 127.0.0.1:%d" % PORT)
        except Exception as e:  # the port is taken: say so in Live's log and stay silent
            self.log_message("AbleHands: could not listen on port %d: %r" % (PORT, e))

    def disconnect(self):
        if self._sock:
            self._sock.close()
            self._sock = None
        super(AbleHands, self).disconnect()

    def build_midi_map(self, midi_map_handle):
        """Controllers from the port chosen as this control surface's Input (Settings > Link, Tempo & MIDI) turn
        the seats' knobs, with no message to this script: on a seat's own MIDI channel, controller 1 turns
        "Dynamics" and controller 16 turns "Technique" of the seat's first device (KNOB_CONTROLLERS).
        Live asks for this map at start and after request_rebuild_midi_map (the `remap` ask)."""
        super(AbleHands, self).build_midi_map(midi_map_handle)
        import Live
        self._mapped = []
        for t in self.song().tracks:
            try:
                if not t.has_midi_input or not len(t.devices): continue
                n = self._seat_channels().get(self._called(t))
                if n is None: continue
                for controller, knob in KNOB_CONTROLLERS.items():
                    p = next((p for p in t.devices[0].parameters if p.name == knob), None)
                    if p is not None and Live.MidiMap.map_midi_cc(midi_map_handle, p, n, controller, Live.MidiMap.MapMode.absolute, True):
                        self._mapped.append([self._called(t), n + 1, controller, knob])
            except Exception as e:
                self.log_message("AbleHands: midi map, %s: %r" % (t.name, e))
        self._tied_now = []
        for controller, (name, p) in sorted(self._tied_controls()[0].items()):
            tie = self._tie_wanted; fine = tie["fine"] and controller < 32
            try:
                mode = Live.MidiMap.MapMode.absolute_14_bit if fine else Live.MidiMap.MapMode.absolute
                if Live.MidiMap.map_midi_cc(midi_map_handle, p, tie["channel"] - 1, controller, mode, True): self._tied_now.append((controller, name, p))
            except Exception as e:
                self.log_message("AbleHands: tie, %s: %r" % (name, e))

    def _tied_controls(self):
        """({controller: (name, control)}, [[name, what is wrong]]) of the knobs the `tie` ask wants, as the track has them now."""
        tie = getattr(self, "_tie_wanted", None); found = {}; missing = []
        if not tie: return found, missing
        t = self._named(tie["track"])
        if t is None: return found, [[tie["track"], "no such track"]]
        if self._is_yours(t): return found, [[tie["track"], "the user's track (marked in its name)"]]
        for controller, name in tie["knobs"].items():
            p, wrong = self._control(t, {"device": tie["device"], "control": name})
            if p is None: missing.append([name, wrong["why"]])
            elif not p.is_enabled: missing.append([name, "it cannot be set now (held by a macro or a mapping)"])
            else: found[controller] = (name, p)
        return found, missing

    def _tie(self, q):
        """Knobs of one device turned by controllers from the port chosen as this script's Input, straight in Live, as the seats' are (build_midi_map).
        A controller below 32 goes in fine steps with the one 32 above it, sent after it. One device at a time; the same question again changes nothing
        and says where the knobs stand and which are tied by now (Live makes the map a moment after it was asked to)."""
        if q.get("off"): wanted = None
        elif "track" in q:
            knobs = dict((int(c), n) for c, n in q["knobs"].items()); wrong = [c for c in knobs if not 0 <= c < 120 or c in KNOB_CONTROLLERS]
            if wrong: return {"ok": False, "why": "controllers are 0 to 119, and not %s: those are the seats' own" % " or ".join(str(c) for c in sorted(KNOB_CONTROLLERS)), "controllers": sorted(wrong)}
            fine = bool(q.get("fine", True)); pairs = [c for c in knobs if fine and c < 32 and c + 32 in knobs]
            if pairs: return {"ok": False, "why": "a fine controller has the one 32 above it for its small steps", "controllers": sorted(pairs)}
            wanted = {"track": q["track"], "device": q.get("device", 0), "knobs": knobs, "channel": max(1, min(16, int(q.get("channel", 16)))), "fine": fine}
        else: wanted = getattr(self, "_tie_wanted", None)
        self._tie_wanted = wanted
        found, missing = self._tied_controls(); tied = getattr(self, "_tied_now", [])
        if [(c, n) for c, (n, _) in sorted(found.items())] != [(c, n) for c, n, _ in tied] or any(found[c][1] != p for c, _, p in tied) or getattr(self, "_tie_made", None) != wanted:
            self._tie_made = wanted; tied = []; self.request_rebuild_midi_map()
        return {"ok": True, "track": wanted and wanted["track"], "tied": [n for _, n, _ in tied], "missing": missing,
                "knobs": dict((n, {"at": round((p.value - p.min) / (p.max - p.min), 5) if p.max > p.min else 0.0, "shown": str(p).strip()}) for n, p in found.values())}

    def _seat_channels(self):
        """Track name -> MIDI channel (0-15). A track whose port is away shows no channel: the last one seen is kept."""
        known = getattr(self, "_channels", None)
        if known is None: known = self._channels = {}
        for t in self.song().tracks:
            try:
                if not t.has_midi_input: continue
                name = t.input_routing_channel.display_name
                if name.startswith("Ch. "): known[self._called(t)] = int(name[4:]) - 1
            except Exception:
                pass
        return known

    def update_display(self):  # Live calls this about ten times a second
        super(AbleHands, self).update_display()
        self._ticks = getattr(self, "_ticks", 0) + 1
        if self._ticks % 30 == 0:              # every three seconds: when seats or their sounds changed, map the controllers again
            try:
                now = sorted((name, n, len(self._named(name).devices) if self._named(name) is not None else 0) for name, n in self._seat_channels().items())
                if now != getattr(self, "_map_basis", None):
                    self._map_basis = now; self.request_rebuild_midi_map()
            except Exception as e:
                self.log_message("AbleHands: map check: %r" % e)
        if getattr(self, "_gliding", None):
            try: self._glide_on()
            except Exception as e:
                self.log_message("AbleHands: glide: %r" % e); self._gliding = None
        if getattr(self, "_riding", None):
            try: self._ride_on()
            except Exception as e:
                self.log_message("AbleHands: ride: %r" % e); self._ride_over(repr(e))
        if getattr(self, "_peaks", None) is not None and self._ticks % 3 == 0:
            try: self._watch_levels()
            except Exception as e:
                self.log_message("AbleHands: levels: %r" % e); self._peaks = None
        todo = getattr(self, "_todo", None)
        if todo:                               # one queued step per tick: Live moves the playhead only between ticks (see the marks ask)
            step = todo.pop(0)
            try: step()
            except Exception as e:
                self.log_message("AbleHands: queued step: %r" % e); del todo[:]
                if getattr(self, "_riding", None): self._ride_over(repr(e))
        if not self._sock:
            return
        for _ in range(8):
            try:
                data, sender = self._sock.recvfrom(65535)
            except (BlockingIOError, socket.error):
                return
            try:
                question = json.loads(data.decode("utf-8"))
                if "question_in_file" in question:        # a question too long for one message
                    with open(question["question_in_file"]) as f: question = json.load(f)
                if question.get("ask") in ("style", "knobs", "macro", "sound", "mute"):   # remembered for the `heard` ask
                    import time
                    log = getattr(self, "_heard", None)
                    if log is None: log = self._heard = []
                    log.append([round(time.time(), 2), question]); del log[:-400]
                answer = self._one_step(question)
                if question.get("ask") in ("style", "knobs") and getattr(self, "_heard", None): self._heard[-1].append(answer.get("ok") and answer.get("ready", True))
            except Exception as e:
                missing = isinstance(e, KeyError) and len(e.args) == 1 and isinstance(question, dict) and isinstance(e.args[0], str) and e.args[0] not in question
                answer = {"ok": False, "why": "%s needs \"%s\"" % (question.get("ask"), e.args[0]) if missing else repr(e)}
            try:
                text = json.dumps(answer).encode("utf-8")
                if len(text) > 8000:                       # too long for one message: the answer goes into a file
                    import os, tempfile
                    folder = os.path.expanduser("~/Library/Application Support/AbleHands/long"); os.makedirs(folder, exist_ok=True)
                    fd, path = tempfile.mkstemp(suffix=".json", dir=folder)
                    with os.fdopen(fd, "wb") as f: f.write(text)
                    text = json.dumps({"answer_in_file": path}).encode("utf-8")
                self._sock.sendto(text, sender)
            except Exception as e:
                self.log_message("AbleHands: could not answer: %r" % e)

    # --- looking ---

    def _watch_levels(self):
        """Live's own meters hold a peak for a second: three times a second is enough to miss none."""
        import time
        if time.time() > self._peaks_until: return self._levels_off()
        song = self.song()
        for t in list(song.tracks) + list(song.return_tracks) + [song.master_track]:
            if t.has_audio_output: self._peaks[t] = max(self._peaks.get(t, 0.0), t.output_meter_level)

    def _levels_off(self): self._levels_were, self._peaks = self._peaks, None

    @staticmethod
    def _meter_db(value):
        """A meter's 0..1 in dB: measured with a tone, a straight line from -36 to +4 dB, 0.921 at 0 dB; it ends at +6."""
        return round((value - 0.921) / 0.01316, 1)

    def _levels(self, q):
        import time
        if q.get("clear"): self._peaks = {}; self._peaks_until = time.time() + 3600
        if q.get("off") and getattr(self, "_peaks", None) is not None: self._levels_off()
        now = getattr(self, "_peaks", None); found = now if now is not None else getattr(self, "_levels_were", None)
        if found is None: return {"ok": False, "why": "nothing has been watched yet: ask levels with clear=true, play, then ask again"}
        song = self.song(); out, over, silent = [], [], []
        for t in list(song.tracks) + list(song.return_tracks) + [song.master_track]:
            if not t.has_audio_output or t not in found: continue
            name = "Main" if t == song.master_track else self._called(t); db = self._meter_db(found[t])
            if found[t] <= 0.0: silent.append(name); continue
            out.append([name, db])
            if db > 0: over.append(name)
        return {"ok": True, "watching": now is not None, "levels": out, "over": over, "silent": silent}

    def _track(self, t):
        d = {"name": self._called(t), "midi": bool(t.has_midi_input), "devices": [x.name for x in t.devices]}
        if self._is_yours(t): d["yours"] = True
        if any(x.can_have_drum_pads or (x.can_have_chains and any(y.can_have_drum_pads for c in x.chains for y in c.devices)) for x in t.devices): d["drums"] = True
        if t.has_midi_input:
            d["input"] = t.input_routing_type.display_name
            d["channel"] = t.input_routing_channel.display_name
            d["monitoring"] = MONITOR.get(t.current_monitoring_state, "?")
            d["mute"] = bool(t.mute)
            d["arm"] = bool(t.arm) if t.can_be_armed else None
        if t.has_audio_output:
            d["meter"] = round(max(t.output_meter_left, t.output_meter_right), 3)   # 0 silent .. 1 full
        return d

    def _state(self):
        song = self.song()
        return {"ok": True, "tempo": song.tempo, "playing": bool(song.is_playing), "main": str(song.master_track.mixer_device.volume),
                "set": getattr(song, "name", None), "file": getattr(song, "file_path", None),
                "tracks": [self._track(t) for t in song.tracks]}

    @staticmethod
    def _channel_name(n):
        return "Ch. %d" % int(n)

    def _find(self, seat):
        return self._named(seat["name"])

    def _seat_report(self, seat):
        t = self._find(seat)
        if t is None:
            return {"name": seat["name"], "ready": False, "why": "no track with this name"}
        r = self._track(t)
        wrong = []
        if not r.get("input"): wrong.append("its MIDI input is not there now (Live shows none: the sending app's port %s does not exist)" % seat["port"])
        elif r.get("input") != seat["port"]: wrong.append("input is %s" % r.get("input"))
        if r.get("input") and r.get("channel") != self._channel_name(seat["channel"]): wrong.append("channel is %s" % r.get("channel"))
        if r.get("monitoring") != "In": wrong.append("monitoring is %s" % r.get("monitoring"))
        if not any(x.can_have_chains or x.type == 1 for x in t.devices): wrong.append("no instrument")
        r.update({"ready": not wrong, "why": "; ".join(wrong)})
        return r

    def _ready(self, seats):
        reports = [self._seat_report(s) for s in seats]
        return {"ok": True, "ready": all(r["ready"] for r in reports), "seats": reports}

    # --- the Arrangement's clips ---

    def _clips(self, q):
        song = self.song(); t = self._named(q["track"]); do = q.get("act")
        no = lambda why: {"ok": False, "why": why}
        if t is None: return no("no track called %s" % q["track"])
        def listed(t):
            return [{"name": c.name, "at": round(c.start_time, 4), "end": round(c.end_time, 4), "kind": "MIDI" if c.is_midi_clip else "audio", "muted": bool(c.muted),
                     "looping": bool(c.looping), **({} if c.is_midi_clip else {"warping": bool(c.warping)})} for c in t.arrangement_clips]
        if not do: return {"ok": True, "track": self._called(t), "clips": listed(t)}
        if do not in ("move", "copy", "split", "trim", "join", "mute", "stretch", "copy_notes", "set", "keep", "new", "delete", "refile", "unloop"): return no("act is one of new, move, copy, split, trim, join, unloop, mute, stretch, copy_notes, set, keep, refile, delete")
        if t.is_frozen: return no("%s is frozen" % t.name)
        def in_way(t, a, b, but=()): return [c.name or "a clip" for c in t.arrangement_clips if c.start_time < b - 0.0001 and c.end_time > a + 0.0001 and c not in but]
        import Live
        def spec(n, at, long, mute=False):
            return Live.Clip.MidiNoteSpecification(pitch=n.pitch, start_time=at, duration=long, velocity=n.velocity, mute=bool(n.mute or mute), probability=n.probability,
                                                   velocity_deviation=n.velocity_deviation, release_velocity=n.release_velocity)
        if do == "copy_notes":
            a, b, at, times = float(q["from"]), float(q["to"]), float(q["at"]), int(q.get("times", 1)); target = self._named(q["to_track"]) if q.get("to_track") else t
            if target is None: return no("no track called %s" % q["to_track"])
            if not a < b or a < 0 or at < 0 or times < 1: return no("from and to are beats, from before to; at is a beat from 0 on; times is 1 or more")
            if not t.has_midi_input or not target.has_midi_input: return no("notes can only be copied between MIDI tracks")
            if target.is_frozen: return no("%s is frozen" % target.name)
            end = at + (b - a) * times; found = []
            for c in t.arrangement_clips:
                if c.start_time > b - 0.0001 or c.end_time < a + 0.0001: continue
                why = self._not_plain(c)
                if why: return no(why)
                off = c.start_time - c.start_marker; lo, hi = max(a, c.start_time), min(b, c.end_time)
                found += [(n, n.start_time + off - a, min(n.duration, hi - n.start_time - off), c.muted) for n in c.get_notes_extended(0, 128, lo - off, hi - lo)
                          if n.start_time + off >= lo - 0.0001]
            if not found: return no("no note starts between beats %g and %g" % (a, b))
            under = [c for c in target.arrangement_clips if c.start_time < end - 0.0001 and c.end_time > at + 0.0001]
            if len(under) > 1 or (under and not (under[0].start_time <= at + 0.0001 and under[0].end_time >= end - 0.0001)):
                return no("the clips there cover only a part of beats %g to %g: %s; make one clip hold them all (act=join) or pick an empty place" % (at, end, ", ".join(c.name or "a clip" for c in under)))
            if under:
                home = under[0]; why = self._not_plain(home)
                if why: return no(why)
                base = at - home.start_time + home.start_marker
            else: home = target.create_midi_clip(at, end - at); home.name = str(q.get("name") or "notes"); base = 0.0
            home.add_new_notes(tuple(spec(n, base + i * (b - a) + place, long, mute) for i in range(times) for n, place, long, mute in found))
            return {"ok": True, "notes": len(found) * times, "into": "a new clip" if not under else home.name, "track": self._called(target), "clips": listed(target)}
        if do == "new":
            a, b = float(q["from"]), float(q["to"])
            if not 0 <= a < b: return no("from and to are beats, from 0 or more and before to")
            if not t.has_midi_input: return no("%s holds recordings: only a MIDI track takes an empty clip" % t.name)
            way = in_way(t, a, b)
            if way: return no("in the way there: %s" % ", ".join(way))
            new = t.create_midi_clip(a, b - a); new.name = str(q.get("name") or "")
            return {"ok": True, "clips": listed(t)}
        if do == "unloop":
            found = [c for c in t.arrangement_clips if abs(c.start_time - float(q["at"])) < 0.001]
            if len(found) != 1: return no("%d clips start at beat %s" % (len(found), q["at"]))
            c = found[0]
            if not c.is_midi_clip: return no("only a MIDI clip can be written out by a script")
            if not self._not_plain(c): return no("this clip plays its notes once: there is nothing to write out")
            if c.has_envelopes: return no("the clip changes controls over time, which the new one would lose")
            if c.start_marker >= c.loop_end - 1e-6: return no("the clip starts behind the end of its loop: how it plays there is not known")
            start, end, notes = c.start_time, c.end_time, [spec(n, at, long) for n, at, long in self._passes(c.get_notes_extended(0, 128, -100000.0, 200000.0), c.start_marker, c.loop_start, c.loop_end, c.end_time - c.start_time)]
            name, color, muted, groove = c.name, c.color_index, bool(c.muted), c.groove
            t.delete_clip(c); new = t.create_midi_clip(start, end - start); new.name = name; new.color_index = color
            if notes: new.add_new_notes(tuple(notes))
            if muted: new.muted = True
            if groove is not None: new.groove = groove
            return {"ok": True, "notes": len(notes), "clips": listed(t)}
        if do == "join":
            a, b = float(q["from"]), float(q["to"])
            old = [c for c in t.arrangement_clips if c.start_time < b - 0.0001 and c.end_time > a + 0.0001]
            if len(old) < 2: return no("%d clips lie between beats %g and %g: nothing to join" % (len(old), a, b))
            if not all(c.is_midi_clip for c in old): return no("only MIDI clips can be joined by a script")
            if any(c.has_envelopes for c in old): return no("a clip there changes controls over time, which the joined clip would lose")
            for c in old:
                why = self._not_plain(c)
                if why: return no(why)
            old.sort(key=lambda c: c.start_time); start, end, notes = old[0].start_time, old[-1].end_time, []
            for c in old:
                for n in c.get_notes_extended(0, 128, c.start_marker, c.end_time - c.start_time):
                    at = n.start_time - c.start_marker + c.start_time
                    notes.append(spec(n, at - start, min(n.duration, c.end_time - at), c.muted))
            name, color = old[0].name, old[0].color_index
            for c in old: t.delete_clip(c)
            new = t.create_midi_clip(start, end - start); new.name = name; new.color_index = color
            if notes: new.add_new_notes(tuple(notes))
            return {"ok": True, "joined": len(old), "notes": len(notes), "clips": listed(t)}
        found = [c for c in t.arrangement_clips if abs(c.start_time - float(q["at"])) < 0.001]
        if len(found) != 1: return no("%d clips start at beat %s" % (len(found), q["at"]))
        c = found[0]; start, end = c.start_time, c.end_time; long = end - start
        if do == "delete":
            t.delete_clip(c); return {"ok": True, "clips": listed(t)}
        if do == "mute":
            c.muted = bool(q.get("on", True)); return {"ok": True, "clips": listed(t)}
        if do == "set":
            modes = {"Beats": 0, "Tones": 1, "Texture": 2, "Re-Pitch": 3, "Complex": 4, "Complex Pro": 6}; wanted = q.get("set") or {}; todo = []
            shown = lambda: float("-inf") if "inf" in c.gain_display_string else float(c.gain_display_string.split()[0])
            for key, value in wanted.items():           # everything is checked before anything is changed
                if key in ("gain", "transpose", "detune", "warp_mode") and c.is_midi_clip: return no("%s is for recordings; %s holds notes" % (key, c.name or "the clip"))
                if key == "name": todo.append(("name", str(value)))
                elif key == "color":
                    if not 0 <= int(value) <= 69: return no("color takes 0 to 69")
                    todo.append(("color_index", int(value)))
                elif key == "transpose":
                    if int(value) != value or not -48 <= value <= 48: return no("transpose takes whole semitones, -48 to 48")
                    todo.append(("pitch_coarse", int(value)))
                elif key == "detune":
                    if not -49 <= value <= 49: return no("detune takes cents, -49 to 49")
                    todo.append(("pitch_fine", float(value)))
                elif key == "warp_mode":
                    if modes.get(value) not in list(c.available_warp_modes): return no("warp_mode is one of %s" % ", ".join(k for k, v in modes.items() if v in list(c.available_warp_modes)))
                    todo.append(("warp_mode", modes[value]))
                elif key == "gain":
                    if not -69 <= float(value) <= 24: return no("gain takes dB, -69 to 24")
                    todo.append(("gain", float(value)))
                elif key == "groove":
                    pool = list(song.groove_pool.grooves); g = [x for x in pool if x.name == value]
                    if len(g) != 1: return no("%d grooves in the pool are called %s; there: %s" % (len(g), value, ", ".join(x.name for x in pool) or "none"))
                    todo.append(("groove", g[0]))
                else: return no("%s is not one of name, color, groove, gain, transpose, detune, warp_mode" % key)
            for key, value in todo:
                if key == "gain":                       # Live holds 0 to 1 and only says what that is in dB: halved until it says the wanted number
                    lo, hi = 0.0, 1.0
                    for _ in range(40):
                        c.gain = (lo + hi) / 2
                        if abs(shown() - value) < 0.004: break
                        if shown() < value: lo = c.gain
                        else: hi = c.gain
                else: setattr(c, key, value)
            back = {v: k for k, v in modes.items()}
            return {"ok": True, "name": c.name, "color": c.color_index, "groove": c.groove.name if c.has_groove else None, **({} if c.is_midi_clip else {"gain": c.gain_display_string, "transpose": c.pitch_coarse, "detune": round(c.pitch_fine, 2),
                    "warp_mode": back.get(c.warp_mode, c.warp_mode), "warping": bool(c.warping), "file": c.file_path, "repeats": bool(c.looping and c.end_time - c.start_time > c.loop_end - c.loop_start + 0.0001), "places": self._places(c)})}
        if do == "refile":
            if c.is_midi_clip: return no("the clip at beat %g holds notes, not a recording" % start)
            if c.looping and long > c.loop_end - c.loop_start + 0.0001: return no("%s repeats its loop" % (c.name or "the clip"))
            if c.has_envelopes: return no("%s changes controls over time, which the new clip would lose" % (c.name or "the clip"))
            f = float(q["long"]) / long if "long" in q else 1.0      # long=BEATS: the new clip takes that many, its warp markers in proportion
            if f <= 0: return no("long is a number of beats above 0")
            way = in_way(t, start, start + long * f, (c,)) if f > 1 else []
            if way and not q.get("over"): return no("in the way there: %s; give over=true to write over it" % ", ".join(way))
            if "path" in q or ("long" in q and "slot" not in q):         # first question: the new clip is made in an empty Session slot; an unwarped one far out in the Arrangement, since in a slot Live reckons its length wrong
                path = q.get("path") or c.file_path; free = next((i for i, s in enumerate(t.clip_slots) if not s.has_clip), None)
                if not os.path.isfile(path): return no("no file at %s" % path)
                def same_look(n): n.gain = c.gain; n.pitch_coarse = c.pitch_coarse; n.pitch_fine = c.pitch_fine; n.name = c.name; n.color_index = c.color_index; n.muted = c.muted
                if not c.warping and "long" not in q:
                    far = max(song.last_event_time, end) + 64.0; n = t.create_audio_clip(path, far); n.warping = False
                    if abs(n.sample_length / float(n.sample_rate) - c.sample_length / float(c.sample_rate)) > 0.01: t.delete_clip(n); return no("the file is not as long as the clip's own")
                    n.loop_end = c.loop_end; n.loop_start = c.loop_start; same_look(n)
                    if c.has_groove: n.groove = c.groove
                    return {"ok": True, "copy_at": far}
                if free is None: return no("%s has no empty Session slot, which this needs for a moment" % t.name)
                slot = t.clip_slots[free]; slot.create_audio_clip(path); n = slot.clip; why = None
                if abs(n.sample_length / float(n.sample_rate) - c.sample_length / float(c.sample_rate)) > 0.01: why = "the file is not as long as the clip's own"
                else:
                    seconds = n.sample_length / float(n.sample_rate)
                    points = [[m.sample_time, m.beat_time * f] for m in c.warp_markers if m.sample_time <= seconds] if c.warping else [[0.0, 0.0], [seconds, seconds * long * f / (c.loop_end - c.loop_start)]]
                    why = self._answer({"ask": "warp", "track": t.name, "slot": free, "points": points}).get("why")
                if why: slot.delete_clip(); return no(why)
                n.warping = True; n.looping = False; first = c.start_marker * f if c.warping else c.loop_start * long * f / (c.loop_end - c.loop_start); last = first + long * f
                if c.warping: n.warp_mode = c.warp_mode
                if last > n.loop_start: n.loop_end = last; n.loop_start = first
                else: n.loop_start = first; n.loop_end = last
                n.start_marker = first; n.end_marker = last; same_look(n)
                if c.has_groove: n.groove = c.groove
                return {"ok": True, "slot": free}
            if "copy_at" in q: n = next((x for x in t.arrangement_clips if abs(x.start_time - float(q["copy_at"])) < 0.001), None); gone = lambda: t.delete_clip(n)
            else: slot = t.clip_slots[int(q["slot"])]; n = slot.clip; gone = slot.delete_clip      # second question, a moment later, when Live has reckoned the new clip's length: it takes the old one's place
            if n is None or n.is_midi_clip: return no("no recording waits there")
            path, before, got, much = n.file_path, self._places(c), self._places(n), n.length
            same = abs(much - long * f) < 0.01 and len(got) == len(before) and all(abs(x[1] - y[1]) < 0.01 for x, y in zip(got[:-1], before[:-1]))
            if same:
                if f < 1: t.delete_clip(c)      # its end would be left standing behind the shorter one
                t.duplicate_clip_to_arrangement(n, start)
            gone()
            if not same: return no("Live would play the new file for %g beats, or at other places, not as the clip's own over %g: nothing changed" % (much, long * f))
            return {"ok": True, "file": path, "long": round(long * f, 4)}
        if do == "stretch":
            new_long = float(q["long"]); f = new_long / long
            if not c.is_midi_clip: return no("%s is a recording: only MIDI clips are stretched" % (c.name or "the clip"))
            if new_long <= 0: return no("long is a number of beats above 0")
            if abs(f - 1) < 1e-9: return no("the clip is already %g beats long" % long)
            if c.has_envelopes: return no("%s changes controls over time, which the stretched clip would lose" % (c.name or "the clip"))
            why = self._not_plain(c)
            if why: return no(why)
            way = in_way(t, start, start + new_long, (c,))
            if way and not q.get("over"): return no("in the way there: %s; give over=true to write over it" % ", ".join(way))
            notes = [spec(n, (n.start_time - c.start_marker) * f, min(n.duration, end - start - n.start_time + c.start_marker) * f) for n in c.get_notes_extended(0, 128, c.start_marker, long)
                     if n.start_time >= c.start_marker - 0.0001]
            name, color, muted = c.name, c.color_index, bool(c.muted)
            t.delete_clip(c); new = t.create_midi_clip(start, new_long); new.name = name; new.color_index = color; new.muted = muted
            if notes: new.add_new_notes(tuple(notes))
            return {"ok": True, "times": round(f, 6), "notes": len(notes), "clips": listed(t)}
        far = max(song.last_event_time, end) + 64.0      # an empty place beyond everything, where a piece is cut before it goes home
        def piece(a, b):
            """A copy of the clip's part from beat a to beat b, at `far`."""
            k = t.duplicate_clip_to_arrangement(c, far)
            k.looping = False; first = k.loop_start
            if b < end: k.loop_end = first + b - start
            if a > start: k.loop_start = first + a - start
            return k
        def home(k, at):
            t.duplicate_clip_to_arrangement(k, at); t.delete_clip(k)
        if do in ("split", "trim", "keep"):
            why = self._not_plain(c)
            if why: return no(why)
            if do == "split":
                x = float(q["beat"])
                if not start < x < end: return no("beat %g is not inside the clip, which runs from %g to %g" % (x, start, end))
                parts = [(start, x), (x, end)]
            elif do == "keep":
                parts = [(float(a), float(b)) for a, b in q["parts"]]
                if not parts or any(not a < b for a, b in parts) or any(x[1] > y[0] for x, y in zip(parts, parts[1:])) or parts[0][0] < start - 0.0001 or parts[-1][1] > end + 0.0001:
                    return no("parts are [from, to] in beats, in order, not overlapping, inside the clip, which runs from %g to %g" % (start, end))
            else:
                a, b = max(start, float(q["from"])), min(end, float(q["to"]))
                if a >= b: return no("the clip has nothing between those beats: it runs from %g to %g" % (start, end))
                if (a, b) == (start, end): return no("the clip already lies inside those beats")
                parts = [(a, b)]
            cut = []
            for a, b in parts: cut.append((piece(a, b), a)); far += long + 16.0
            t.delete_clip(c)
            for k, a in cut: home(k, a)
            return {"ok": True, "clips": listed(t)}
        to = float(q["to"]); target = self._named(q["to_track"]) if q.get("to_track") else t; times = int(q.get("times", 1)) if do == "copy" else 1
        if target is None: return no("no track called %s" % q["to_track"])
        if to < 0 or times < 1: return no("to is a beat from 0 on, times is 1 or more")
        if target.is_frozen: return no("%s is frozen" % target.name)
        if c.is_midi_clip != bool(target.has_midi_input): return no("%s takes no %s clips" % (target.name, "MIDI" if c.is_midi_clip else "audio"))
        way = in_way(target, to, to + long * times, (c,) if do == "move" else ())
        if way and not q.get("over"): return no("in the way there: %s; give over=true to write over it" % ", ".join(way))
        if do == "move":
            if target == t:
                k = t.duplicate_clip_to_arrangement(c, far); t.delete_clip(c); home(k, to)
            else: target.duplicate_clip_to_arrangement(c, to); t.delete_clip(c)
        else:
            for i in range(times): target.duplicate_clip_to_arrangement(c, to + i * long)
        return {"ok": True, "track": self._called(target), "clips": listed(target)}

    BASES = ("1/4", "1/8", "1/8T", "1/16", "1/16T", "1/32")

    def _groove(self, q):
        song = self.song(); pool = lambda: list(song.groove_pool.grooves); no = lambda why: {"ok": False, "why": why}
        def library():
            core = [c for c in self.application().browser.packs.children if c.name == "Core Library"]
            for place in [c for p in core for c in p.children if c.name == "Grooves"] + [c for c in self.application().browser.user_library.children if c.name == "Grooves"]:
                left = [place]
                while left:
                    for c in left.pop(0).children:
                        if c.name.lower().endswith(".agr"): yield c.name[:-4], c
                        elif c.is_folder: left.append(c)
        if "find" in q:
            words = str(q["find"]).lower().split(); return {"ok": True, "grooves": [n for n, _ in library() if all(w in n.lower() for w in words)]}
        ranges = {"timing": ("timing_amount", 0, 100), "random": ("random_amount", 0, 100), "quantize": ("quantization_amount", 0, 100), "velocity": ("velocity_amount", -100, 100)}
        if "amount" in q and not 0 <= float(q["amount"]) <= 131: return no("amount is 0 to 131 percent")
        if "set" in q:
            g = [x for x in pool() if x.name == q.get("name")]
            if len(g) != 1: return no("%d grooves in the pool are called %s; there: %s" % (len(g), q.get("name"), ", ".join(x.name for x in pool()) or "none"))
            for k, v in q["set"].items():
                if k == "base":
                    if v not in self.BASES: return no("base is one of %s" % ", ".join(self.BASES))
                elif k not in ranges: return no("%s is not one of timing, random, quantize, velocity, base" % k)
                elif not ranges[k][1] <= float(v) <= ranges[k][2]: return no("%s is %d to %d" % ((k,) + ranges[k][1:]))
        if "copy" in q:      # for extract-groove: Live's menu works on the selected clip, a script cannot select one, but a copy it has just made is selected
            # (until the playhead is moved, which is why this question stays out of _one_step)
            t = self._named(q["copy"])
            if t is None or t.is_foldable: return no("no track called %s" % q["copy"])
            if t.is_frozen: return no("%s is frozen" % self._called(t))
            if "slot" in q: c = t.clip_slots[int(q["slot"])].clip if 0 <= int(q["slot"]) < len(t.clip_slots) else None
            else: c = next((x for x in t.arrangement_clips if abs(x.start_time - float(q["at"])) < 0.001), None)
            if c is None: return no("no clip there on %s" % self._called(t))
            called = c.name; far = max(song.last_event_time, max((x.end_time for y in song.tracks if not y.is_foldable for x in y.arrangement_clips), default=0.0)); far = float(int(far / 16.0) * 16 + 64)
            new = t.duplicate_clip_to_arrangement(c, far); new.name = "AbleHands groove"; song.view.selected_track = t; song.view.detail_clip = new
            return {"ok": True, "clip": called, "copy_at": far}
        if "to" in q:
            g = [x for x in pool() if x.name == q.get("name")]
            if len(g) != 1: return no("%d grooves in the pool are called %s" % (len(g), q.get("name")))
            if not str(q["to"]).strip() or any(x.name == q["to"] for x in pool()): return no("a groove called %s is already there" % q["to"] if str(q["to"]).strip() else "to is the new name")
            g[0].name = str(q["to"])
        if "load" in q and not any(x.name == q["load"] for x in pool()):      # one that is there already is not loaded twice
            found = [c for n, c in library() if n == q["load"]]
            if len(found) != 1: return no("%d grooves in the library are called %s: look with find" % (len(found), q["load"]))
            self.application().browser.load_item(found[0])
            if not any(x.name == q["load"] for x in pool()): return no("Live did not put %s into the pool" % q["load"])
        if "set" in q:
            for k, v in q["set"].items():
                if k == "base": g[0].base = type(g[0].base).values[self.BASES.index(v)]
                else: setattr(g[0], ranges[k][0], float(v))
        if "amount" in q: song.groove_amount = float(q["amount"]) / 100.0
        users = {}
        for t in song.tracks:
            if t.is_foldable: continue
            for c in list(t.arrangement_clips) + [s.clip for s in t.clip_slots if s.has_clip]:
                if c.has_groove: users.setdefault(c.groove.name, {}).setdefault(self._called(t), 0); users[c.groove.name][self._called(t)] += 1
        return {"ok": True, "amount": round(song.groove_amount * 100, 1), "pool": [dict({k: round(getattr(x, a[0]), 1) for k, a in ranges.items()}, name=x.name, base=self.BASES[int(x.base)], clips=users.get(x.name, {})) for x in pool()]}

    def _sidechain(self, q):
        no = lambda why, **more: dict({"ok": False, "why": why}, **more); t = self._named(q["track"])
        if t is None: return no("no track called %s" % q["track"])
        fit = [(i, d) for i, d in enumerate(t.devices) if hasattr(d, "available_input_routing_types")]
        if "device" in q: fit = [(i, d) for i, d in fit if (i == q["device"] if isinstance(q["device"], int) else d.name == q["device"])]
        if len(fit) != 1: return no("%d devices of %s let a script choose their side chain (of Live's own only Compressor does)%s" % (len(fit), self._called(t), ": say which with device" if fit else ""), devices=[d.name for d in t.devices])
        i, d = fit[0]; switch = next(p for p in d.parameters if p.name == "S/C On"); names = lambda xs: [x.display_name for x in xs]
        pick = lambda xs, name: [x for x in xs if x.display_name == name]
        if "from" in q and "channel" in q and q["from"] != d.input_routing_type.display_name: return no("Live offers the new source's channels only a moment later: ask for the channel in a second question")
        if "from" in q:
            if q["from"] == t.name: return no("%s cannot be its own side chain: that is what on=false does" % self._called(t))
            found = pick(d.available_input_routing_types, q["from"])
            if len(found) != 1: return no("%d sources are called %s" % (len(found), q["from"]), offered=names(d.available_input_routing_types))
        if "channel" in q:
            tap = pick(d.available_input_routing_channels, q["channel"])
            if len(tap) != 1: return no("%d channels are called %s" % (len(tap), q["channel"]), offered=names(d.available_input_routing_channels))
        if "from" in q: d.input_routing_type = found[0]
        if "channel" in q: d.input_routing_channel = tap[0]
        if "on" in q: self._turn(switch, 1.0 if q["on"] else 0.0)
        return {"ok": True, "device": d.name, "at": i, "on": bool(switch.value), "from": d.input_routing_type.display_name, "channel": d.input_routing_channel.display_name,
                **({"offered": names(d.available_input_routing_types), "channels": names(d.available_input_routing_channels)} if q.get("offered") else {})}

    LAYERS = "Layers"      # the name of the rack that layers makes; a library sound can be a rack too, and is left as it is

    def _layers(self, q):
        """Several instruments on one track, each a chain of one Instrument Rack."""
        song = self.song(); no = lambda why, **more: dict({"ok": False, "why": why}, **more); t = self._named(q["track"])
        if t is None: return no("no track called %s" % q["track"])
        ours = lambda: next((d for d in t.devices if d.can_have_chains and not d.can_have_drum_pads and d.name == self.LAYERS), None)
        place = lambda d: next(i for i, x in enumerate(t.devices) if x == d); rack = ours()
        def say(**more):
            r = ours(); sound = next((d.name for d in t.devices if d.type == 1), None)
            layers = [{"name": c.name, "devices": [d.name for d in c.devices], "volume": str(c.mixer_device.volume), "pan": str(c.mixer_device.panning), "mute": bool(c.mute), "solo": bool(c.solo)}
                      for c in r.chains] if r else [{"name": sound, "devices": [sound]}] if sound else []
            return dict({"ok": True, "layers": layers}, **more)
        def built(fill):       # a rack is put together on a track of its own, then moved to its place
            song.create_midi_track(-1); aside = song.tracks[-1]
            try:
                aside.insert_device("Instrument Rack"); aside.devices[0].name = self.LAYERS; fill(aside.devices[0], aside)
            finally: song.delete_track(next(i for i, x in enumerate(song.tracks) if x == aside))
        if "add" in q or "out" in q:
            if t.is_frozen: return no("%s is frozen" % self._called(t))
        if "add" in q:
            s = self._named(q["add"])
            if s is None: return no("no track called %s" % q["add"])
            if s == t: return no("add takes another track, whose sound becomes a layer of this one")
            if s.is_frozen: return no("%s is frozen" % self._called(s))
            for x in (t, s):
                if not any(d.type == 1 for d in x.devices): return no("%s has no instrument" % self._called(x))
            if rack is None:
                first = next(d for d in t.devices if d.type == 1); at = place(first)
                def fill(r, aside):
                    c = r.insert_chain(); song.move_device(first, c, 0); c.name = first.name; song.move_device(r, t, at)
                built(fill); rack = ours()
            c = rack.insert_chain(); c.name = str(q.get("name") or self._called(s))
            while len(s.devices): song.move_device(s.devices[0], c, len(c.devices))
            return say(note="%s has no sound any more: its notes are still there and silent" % self._called(s))
        if "layer" in q or "out" in q:
            if rack is None: return no("%s has no layers: add makes them" % self._called(t))
            which = q.get("out", q.get("layer")); hit = [c for i, c in enumerate(rack.chains) if (i == which if isinstance(which, int) else c.name == which)]
            if len(hit) != 1: return no("%d layers match %r" % (len(hit), which), layers=[c.name for c in rack.chains])
            c = hit[0]
        if "out" in q:
            name = str(q.get("name") or "").strip()
            if not name: return no("the layer's new track needs a name")
            if self._named(name) is not None: return no("a track called %s is already there" % name)
            if len(rack.chains) < 2: return no("it is the only layer")
            song.create_midi_track(-1); new = song.tracks[-1]; new.name = name; at = place(rack)
            while len(c.devices): song.move_device(c.devices[0], new, len(new.devices))
            def fill(r, aside):            # a chain cannot be deleted: the others go into a new rack
                for old in [x for x in rack.chains if x != c]:
                    k = r.insert_chain(); called = old.name          # a chain without a name of its own goes by its device: read before that is moved
                    while len(old.devices): song.move_device(old.devices[0], k, len(k.devices))
                    k.name = called; k.color_index = old.color_index; k.mute = bool(old.mute)
                    for p in ("volume", "panning"): getattr(k.mixer_device, p).value = getattr(old.mixer_device, p).value
                t.delete_device(at); song.move_device(r, t, at)
            built(fill); return say(track=name, devices=[d.name for d in new.devices])
        if "layer" in q:
            todo = []; m = c.mixer_device
            for key, value in (q.get("set") or {}).items():
                if key == "volume":
                    v, why = self._to_shown(m.volume, value)
                    if why: return no(why)
                    todo.append(lambda v=v: self._turn(m.volume, v))
                elif key == "pan":
                    if not -1 <= float(value) <= 1: return no("pan is -1 (left) to 1 (right)")
                    todo.append(lambda v=float(value): self._turn(m.panning, v))
                elif key in ("mute", "solo", "name"): todo.append(lambda k=key, v=value: setattr(c, k, str(v) if k == "name" else bool(v)))
                else: return no("%s is not one of volume, pan, mute, solo, name" % key)
            for do in todo: do()
        return say()

    def _pad_to_track(self, q):
        import Live
        song = self.song(); no = lambda why: {"ok": False, "why": why}; t = self._named(q["track"]); note = int(q["note"]); name = str(q.get("name") or "").strip()
        if t is None: return no("no track called %s" % q["track"])
        if not name: return no("the new track needs a name")
        if self._named(name) is not None: return no("a track called %s is already there" % name)
        rack = next((d for d in t.devices if d.can_have_drum_pads), None)
        if rack is None: return no("%s has no Drum Rack" % self._called(t))
        if t.is_frozen: return no("%s is frozen" % self._called(t))
        pad = next((p for p in rack.drum_pads if p.note == note and p.chains), None)
        if pad is None: return no("no sound on pad %d; there: %s" % (note, ", ".join("%d %s" % (p.note, p.name) for p in rack.drum_pads if p.chains)))
        clips = [c for c in t.arrangement_clips if any(n.pitch == note for n in c.get_notes_extended(note, 1, c.start_marker, c.end_time - c.start_time))]
        for c in clips:
            why = self._not_plain(c)
            if why: return no(why)
        choke = int(getattr(pad.chains[0], "choke_group", 0)); to = int(getattr(pad.chains[0], "out_note", 60)); before = list(song.tracks)
        Live.Conversions.create_midi_track_from_drum_pad(song, pad)
        new = [x for x in song.tracks if x not in before]
        if len(new) != 1: return no("Live made no track for the pad")
        new = new[0]; new.name = name; moved = 0
        for c in clips:
            long = c.end_time - c.start_time; found = c.get_notes_extended(note, 1, c.start_marker, long)
            k = new.create_midi_clip(c.start_time, long); k.name = c.name; k.color_index = c.color_index; k.muted = bool(c.muted)
            k.add_new_notes(tuple(Live.Clip.MidiNoteSpecification(pitch=to, start_time=n.start_time - c.start_marker, duration=n.duration, velocity=n.velocity, mute=bool(n.mute), probability=n.probability,
                                                                 velocity_deviation=n.velocity_deviation, release_velocity=n.release_velocity) for n in found))
            c.remove_notes_extended(note, 1, c.start_marker, long); moved += len(found)
        return {"ok": True, "track": name, "pad": pad.name, "devices": [d.name for d in new.devices], "plays_on": to, "notes": moved, "clips": len(clips),
                **({"note": "in the rack its choke group %d cut other pads off and was cut off by them; alone it no longer does" % choke} if choke else {})}

    def _split(self, q):
        no = lambda why: {"ok": False, "why": why}; song = self.song(); t = self._named(q["track"]); each = bool(q.get("each")); name = str(q.get("name") or "").strip()
        if t is None: return no("no track called %s" % q["track"])
        if t.is_foldable: return no("%s is a group" % self._called(t))
        if not t.has_midi_input: return no("%s holds recordings, not notes" % self._called(t))
        if t.is_frozen: return no("%s is frozen" % self._called(t))
        if each == ("low" in q or "high" in q): return no("say which notes: low and high (one or both), or each=true for a track per note")
        if not each and not name: return no("the new track needs a name")
        low, high = int(q.get("low", 0)), int(q.get("high", 127))
        if not 0 <= low <= high <= 127: return no("low and high are note numbers from 0 to 127, low not above high")
        EVER = (-100000.0, 200000.0)      # before a clip's start marker and after its end there can be notes too
        def clips(x): return list(x.arrangement_clips) + [sl.clip for sl in x.clip_slots if sl.has_clip]
        def pitches(x): return [n.pitch for c in clips(x) for n in c.get_notes_extended(0, 128, *EVER)]
        there = pitches(t); used = sorted(set(there))
        if each:
            parts = [(n, n, "%s %s" % (name or self._called(t), self._note_name(t, n))) for n in used]; top = int(q.get("max", 16))
            if len(parts) < 2: return no("%s uses %d notes: nothing to split" % (self._called(t), len(parts)))
            if len(parts) > top: return no("%s uses %d different notes, more than max=%d tracks" % (self._called(t), len(parts), top))
        else:
            parts = [(low, high, name)]; inside = sum(low <= p <= high for p in there)
            if not inside: return no("%s has no notes from %d to %d; it uses %s" % (self._called(t), low, high, "%d to %d" % (used[0], used[-1]) if used else "none"))
            if inside == len(there): return no("all notes of %s are from %d to %d: nothing would be left" % (self._called(t), low, high))
        for _, _, n in parts:
            if self._named(n) is not None or sum(n == o for _, _, o in parts) > 1: return no("a track called %s is already there" % n)
        def keep(x, a, b):      # takes away the notes outside a to b, then the clips that this emptied
            for c in clips(x):
                had = len(c.get_notes_extended(0, 128, *EVER))
                if a > 0: c.remove_notes_extended(0, a, *EVER)
                if b < 127: c.remove_notes_extended(b + 1, 127 - b, *EVER)
                if had and not len(c.get_notes_extended(0, 128, *EVER)): (x.delete_clip(c) if c.is_arrangement_clip else c.canonical_parent.delete_clip())
        made = []; index = lambda x: next(i for i, y in enumerate(song.tracks) if y == x)
        try:
            for _ in parts: song.duplicate_track(index(t)); made.insert(0, song.tracks[index(t) + 1])      # Live ends its undo step at every copy, so the copies come first
            for new, (a, b, n) in zip(made, parts):
                new.name = n
                if new.can_be_armed: new.arm = False
                self._route(new, "input_routing_type", "No Input"); keep(new, a, b)
            moved = [len(pitches(x)) for x in made]
            if sum(moved) != (len(there) if each else inside): raise RuntimeError("the new tracks hold %d notes of %d" % (sum(moved), len(there) if each else inside))
        except Exception as why:      # the track itself is still whole
            for x in made: song.delete_track(index(x))
            return no("nothing was changed: %s" % why)
        for c in clips(t):
            had = len(c.get_notes_extended(0, 128, *EVER))
            for a, b, _ in parts: c.remove_notes_extended(a, b - a + 1, *EVER)
            if had and not each and not len(c.get_notes_extended(0, 128, *EVER)): (t.delete_clip(c) if c.is_arrangement_clip else c.canonical_parent.delete_clip())
        return {"ok": True, "track": self._called(t), "left": len(pitches(t)), "new": [{"track": x.name, "notes": k, "clips": len(clips(x))} for x, k in zip(made, moved)], "undo_steps": len(made) + 1}

    def _note_name(self, t, n):
        """What a track calls a note: its drum pad's name, or C3 for 60, as Live writes it."""
        rack = next((d for d in t.devices if d.can_have_drum_pads), None); pad = next((p for p in rack.drum_pads if p.note == n and p.chains), None) if rack is not None else None
        return pad.name if pad is not None else ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")[n % 12] + str(n // 12 - 2)

    def _versions(self, q):
        import Live
        no = lambda why: {"ok": False, "why": why}; t = self._named(q["track"])
        if t is None: return no("no track called %s" % q["track"])
        if not t.has_midi_input: return no("%s holds recordings: only a MIDI track's part is kept in versions" % self._called(t))
        if not hasattr(t, "take_lanes"): return no("this Live has no take lanes for scripts (needs 12.2)")
        if "keep" in q and "use" in q: return no("keep or use, one at a time")
        def notes(c):
            return sorted((n.pitch, round(n.start_time - c.start_marker, 4), round(n.duration, 4), round(n.velocity, 1), bool(n.mute), round(n.probability, 4), round(n.velocity_deviation, 1), round(n.release_velocity, 1))
                          for n in c.get_notes_extended(0, 128, c.start_marker, c.end_time - c.start_time))
        def part(clips): return sorted((round(c.start_time, 4), round(c.end_time, 4), c.name, bool(c.muted), notes(c)) for c in clips)
        def copy(clips, home):
            for c in clips:
                k = home.create_midi_clip(c.start_time, c.end_time - c.start_time); k.name = c.name; k.color_index = c.color_index; k.muted = bool(c.muted)
                found = [Live.Clip.MidiNoteSpecification(pitch=n[0], start_time=n[1], duration=n[2], velocity=n[3], mute=n[4], probability=n[5], velocity_deviation=n[6], release_velocity=n[7]) for n in notes(c)]
                if found: k.add_new_notes(tuple(found))
        lanes = [l for l in t.take_lanes if len(l.arrangement_clips)]; now = part(t.arrangement_clips)
        def told():
            mine = part(t.arrangement_clips)
            return {"ok": True, "track": self._called(t), "versions": [{"name": l.name, "clips": len(l.arrangement_clips), "notes": sum(len(notes(c)) for c in l.arrangement_clips), "now": part(l.arrangement_clips) == mine}
                                                                       for l in t.take_lanes if len(l.arrangement_clips)]}
        if "keep" not in q and "use" not in q: return told()
        if t.is_frozen: return no("%s is frozen" % self._called(t))
        for c in t.arrangement_clips:
            why = self._not_plain(c) or ("%s changes controls over time, which a kept version would lose" % (c.name or "a clip") if c.has_envelopes else None)
            if why: return no(why)
        if "keep" in q:
            name = str(q["keep"]).strip()
            if not name: return no("a version needs a name")
            if not now: return no("%s has no clips in the Arrangement" % self._called(t))
            if any(l.name == name for l in lanes): return no("a version called %s is already there" % name)
            free = [l for l in t.take_lanes if not len(l.arrangement_clips)]
            lane = free[0] if free else t.create_take_lane()
            lane.name = name; copy(t.arrangement_clips, lane)
            return told() if part(lane.arrangement_clips) == now else no("the version was not copied right: take it back with undo")
        found = [l for l in lanes if l.name == q["use"]]
        if len(found) != 1: return no("%d versions are called %s; there: %s" % (len(found), q["use"], ", ".join(l.name for l in lanes) or "none"))
        if now and not q.get("drop") and not any(part(l.arrangement_clips) == now for l in lanes): return no("what %s plays now is not kept: keep it first, or give drop=true" % self._called(t))
        for c in list(t.arrangement_clips): t.delete_clip(c)
        copy(found[0].arrangement_clips, t)
        return told() if part(t.arrangement_clips) == part(found[0].arrangement_clips) else no("the version was not put back right: take it back with undo")

    def _sampler(self, q):
        import os
        song = self.song(); t = self._named(q["track"]); no = lambda why: {"ok": False, "why": why}
        def simpler(t): return next((d for d in t.devices if d.class_name == "OriginalSimpler"), None)
        def told(t, d):
            x = d.sample; rate = float(x.sample_rate); r = {"ok": True, "track": self._called(t), "file": x.file_path, "seconds": round(x.length / rate, 3)}
            if int(d.playback_mode) != 2: return dict(r, plays="whole")
            cuts = list(x.slices); ends = cuts[1:] + [x.end_marker]
            return dict(r, plays="slices", slices=[[36 + i, round(a / rate, 4), round(b / rate, 4)] for i, (a, b) in enumerate(zip(cuts, ends))])
        if "path" not in q:
            if t is None: return no("no track called %s" % q["track"])
            d = simpler(t)
            if d is None or d.sample is None: return no("%s has no Simpler with a recording" % self._called(t))
            if any(k in q for k in ("move", "remove", "reset")): return self._recut(q, d, told, t)
            if not q.get("pads"): return told(t, d)
            if t.is_frozen: return no("%s is frozen" % self._called(t))
            if int(d.playback_mode) != 2: return no("the Simpler on %s plays its recording whole: slice it first" % self._called(t))
            import Live
            r = told(t, d); Live.Conversions.sliced_simpler_to_drum_rack(song, d)
            return dict(r, pads=True)
        ways = q.get("slices"); cuts = isinstance(ways, (list, tuple)); count = isinstance(ways, (int, float)) and not isinstance(ways, bool)
        if not os.path.isfile(q["path"]): return no("no file at %s" % q["path"])
        if not (ways is None or ways == "attacks" or cuts or count): return no('slices is "attacks", a number of equal parts, or a list of seconds')
        if count and not (int(ways) == ways and 2 <= ways <= 64): return no("equal parts: 2 to 64")
        if cuts and not (1 <= len(ways) <= 63 and all(float(a) < float(b) for a, b in zip(ways, ways[1:])) and float(ways[0]) >= 0): return no("cuts: 1 to 63 seconds, each later than the one before")
        if not 0 <= float(q.get("sensitivity", 1)) <= 1: return no("sensitivity is 0 to 1")
        if q.get("pads"): return no("two steps: slice first, then ask again with pads=true and no path")      # in one step Live 12.4.17 crashed
        made = t is None
        if not made:
            if not t.has_midi_input: return no("%s is not a MIDI track" % self._called(t))
            if t.is_frozen: return no("%s is frozen" % self._called(t))
            other = [d.name for d in t.devices if d.type == 1 and d.class_name != "OriginalSimpler"]
            if other: return no("%s already plays %s: name another track" % (self._called(t), other[0]))
        else: t = song.create_midi_track(-1); t.name = q["track"]
        d = simpler(t); added = d is None
        def back(why):
            if made: song.delete_track(list(song.tracks).index(t))
            elif added and d is not None: t.delete_device(list(t.devices).index(d))
            return no(why)
        if added: t.insert_device("Simpler"); d = simpler(t)
        try: d.replace_sample(q["path"])
        except Exception: return back("Live takes %s for no audio file" % os.path.basename(q["path"]))
        x = d.sample; rate = float(x.sample_rate)
        if cuts and float(ways[-1]) >= x.length / rate: return back("a cut at %g s, but the recording is %.3f s long" % (ways[-1], x.length / rate))
        x.warping = False      # Live may take it for a loop and play it faster or slower, to the set's tempo
        d.playback_mode = 0 if ways is None else 2
        if ways == "attacks": x.slicing_style = 0; x.slicing_sensitivity = float(q.get("sensitivity", 1))
        elif count: x.slicing_style = 2; x.slicing_region_count = int(ways)
        elif cuts:
            x.slicing_style = 3; x.clear_slices()
            for a in ways:
                if float(a) > 0: x.insert_slice(int(round(float(a) * rate)))
        return dict(told(t, d), made=made)

    def _recut(self, q, d, told, t):
        """Slices moved, taken out or put back. A slice is named by the note that plays it, as told beforehand."""
        no = lambda why: {"ok": False, "why": why}; x = d.sample; rate = float(x.sample_rate); cuts = list(x.slices); top = 36 + len(cuts) - 1
        if t.is_frozen: return no("%s is frozen" % self._called(t))
        if int(d.playback_mode) != 2: return no("the Simpler on %s plays its recording whole: slice it first" % self._called(t))
        if q.get("reset"):
            if "move" in q or "remove" in q: return no("reset goes alone")
            if int(x.slicing_style) == 3: return no("these cuts were all set by hand, so there is nothing to go back to: slice it again")
            x.reset_slices(); return told(t, d)
        want = {36 + i: at for i, at in enumerate(cuts)}
        for n, second in q.get("move", []):
            if not (n in want and n > 36): return no("the slices that can be moved are on notes 37 to %d; the first begins where the recording begins" % top)
            want[n] = int(round(float(second) * rate))
        for n in q.get("remove", []):
            if not (n in want and n > 36): return no("the slices that can be taken out are on notes 37 to %d, each once" % top)
            del want[n]
        after = list(want.values())
        if any(b - a < 0.01 * rate for a, b in zip(after, after[1:] + [x.end_marker])): return no("a slice stays between its neighbors, 0.01 s or more from each")
        for n in q.get("remove", []): x.remove_slice(cuts[n - 36])
        moves = [(cuts[n - 36], at) for n, at in want.items() if at != cuts[n - 36]]
        for old, new in sorted([m for m in moves if m[1] > m[0]], reverse=True) + sorted(m for m in moves if m[1] < m[0]): x.move_slice(old, new)      # never past one that is still to move
        return told(t, d) if all(abs(a - b) <= 1 for a, b in zip(x.slices, after)) and len(x.slices) == len(after) else no("Live cut it otherwise: take it back with undo")

    @staticmethod
    def _places(c):
        """Where in its file a recording's clip plays: [beat in the Arrangement, second in the file] at its start, at every warp marker inside and at its end."""
        if not c.warping: return [[round(c.start_time, 6), round(c.loop_start, 6)], [round(c.end_time, 6), round(c.loop_end, 6)]]      # its end marker stays where the file ends
        marks = sorted((m.beat_time, m.sample_time) for m in c.warp_markers); off = c.start_time - c.start_marker      # beats in the clip, and what they are in the song
        def second(beat):
            i = max(0, min(len(marks) - 2, sum(1 for m in marks if m[0] <= beat) - 1)); (a, s), (b, u) = marks[i], marks[i + 1]
            return s + (beat - a) * (u - s) / (b - a)
        first, last = c.start_marker, c.start_marker + c.end_time - c.start_time
        return [[round(b + off, 6), round(second(b), 6)] for b in [first] + [m[0] for m in marks if first < m[0] < last] + [last]]

    @staticmethod
    def _passes(notes, begin, first, last, long):
        """The notes of a clip as its loop plays them: [(note, beat from the clip's start, length)]. It begins at its start marker and jumps from last back to first."""
        out, at, here = [], 0.0, begin
        while at < long - 1e-6 and last - first > 1e-6 and here < last:
            span = min(last - here, long - at)
            out += [(n, at + n.start_time - here, min(n.duration, here + span - n.start_time)) for n in notes if here - 1e-6 <= n.start_time < here + span - 1e-6]
            at += span; here = first
        return out

    @staticmethod
    def _not_plain(c):
        """Why a clip cannot be cut by script, or None."""
        if not c.is_midi_clip and not c.warping: return "%s is a recording that is not warped: Live gives a cut one its whole length back (ask audio or warp switches warping on)" % (c.name or "the clip")
        if c.looping and (abs((c.loop_end - c.loop_start) - (c.end_time - c.start_time)) > 0.0001 or abs(c.start_marker - c.loop_start) > 0.0001):
            return "%s repeats its loop: a script cannot cut it" % (c.name or "the clip")
        return None

    def _control(self, t, q):
        """The control that device= and control= name, of a track: (it, None) or (None, the refusal)."""
        which = q.get("device", "mixer"); key = q.get("control", "")
        if which == "mixer":
            m = t.mixer_device; named = {"Volume": m.volume, "Pan": m.panning}
            if t == self.song().master_track: named["Tempo"] = m.song_tempo
            else: named.update(dict((r.name, m.sends[i]) for i, r in enumerate(self.song().return_tracks)))
            p = named.get(key); names = sorted(named)
        else:
            devices = list(t.devices); found = [d for i, d in enumerate(devices) if (i == which if isinstance(which, int) else d.name == which)]
            if len(found) != 1: return None, {"ok": False, "why": "%d devices match %r" % (len(found), which), "devices": [d.name for d in devices]}
            named = self._told_apart(found[0].parameters); hit = [x for n, x in named if n == key]
            p = hit[0] if len(hit) == 1 else None; names = [n for n, _ in named]
        return (p, None) if p is not None else (None, {"ok": False, "why": "no control called %r" % key, "controls": names})

    # What some of Live's devices keep beside their knobs: lists that a script finds under another name than the setting, and settings that are one of a few words.
    LISTS = {"oscillator_1_wavetable_category": "oscillator_wavetable_categories", "oscillator_2_wavetable_category": "oscillator_wavetable_categories",
             "oscillator_1_wavetable_index": "oscillator_1_wavetables", "oscillator_2_wavetable_index": "oscillator_2_wavetables"}
    WORDS = {"filter_routing": "FilterRouting", "mono_poly": "Voicing", "oscillator_1_effect_mode": "EffectMode", "oscillator_2_effect_mode": "EffectMode", "unison_mode": "UnisonMode"}

    def _settings(self, q):
        import Live
        t = self._any_track(q["track"]); no = lambda why, **a: dict({"ok": False, "why": why}, **a)
        if t is None: return no("no track called %s" % q["track"])
        which = q.get("device", 0); devices = list(t.devices); found = [d for i, d in enumerate(devices) if (i == which if isinstance(which, int) else d.name == which)]
        if len(found) != 1: return no("%d devices match %r" % (len(found), which), devices=[d.name for d in devices])
        d = found[0]; plain = set(dir(Live.Device.Device)); kind = type(d)
        def choices(name):
            """The texts a setting chooses from, or None."""
            base = name[:-6] if name.endswith("_index") else name
            for a in (self.LISTS.get(name), base + "_list"):
                if a and hasattr(d, a): return [str(x).strip() for x in getattr(d, a)]
            words = getattr(getattr(Live, "WavetableDevice"), self.WORDS.get(name, ""), None) if kind.__name__ == "WavetableDevice" else None
            return [n for _, n in sorted((int(v), n) for n, v in words.names.items())] if words else None
        def listed():
            out = []
            for name in dir(d):
                if name.startswith("_") or name in plain or not isinstance(getattr(kind, name, None), property): continue
                value = getattr(d, name, None)
                if not isinstance(value, (bool, int, float, str)): continue
                offered = choices(name); one = {"name": name, "value": offered[int(value)] if offered and 0 <= int(value) < len(offered) else value if isinstance(value, (bool, str)) else round(value, 4) if isinstance(value, float) else int(value)}
                if offered: one["choices"] = offered
                if getattr(kind, name).fset is None: one["reads_only"] = True
                out.append(one)
            return out
        for name, value in q.get("set", {}).items():      # one after the other: a category changes what the next one offers
            now = next((x for x in listed() if x["name"] == name), None)
            if now is None: return no("%s has no setting called %s" % (d.name, name), settings=[x["name"] for x in listed()])
            if now.get("reads_only"): return no("%s can only be read" % name)
            if isinstance(value, str):
                if value not in now.get("choices", []): return no("%s is not one of what %s offers" % (value, name), choices=now.get("choices"))
                value = now["choices"].index(value)
            elif "choices" in now and not (isinstance(value, int) and 0 <= value < len(now["choices"])): return no("%s is one of its choices, or a number from 0 to %d" % (name, len(now["choices"]) - 1), choices=now["choices"])
            setattr(d, name, type(getattr(d, name))(value))
        return {"ok": True, "device": d.name, "settings": [x for x in listed() if q.get("match", "").lower() in x["name"].lower()]}

    def _any_track(self, name):
        """A track, a return or Main."""
        song = self.song()
        return song.master_track if name == "Main" else self._named(name) or next((r for r in song.return_tracks if r.name == name), None)

    def _raw(self, p, value):
        """A control's own number for a value as Live shows it ("400 Hz"), a number that is one already, or [value, value, share]: so far of the way
        from the one to the other, evenly in the control's own numbers, as a hand turns it. (number, None) or (None, why)."""
        if isinstance(value, list):
            (a, why), (b, no) = self._raw(p, value[0]), self._raw(p, value[1])
            return (None, why or no) if why or no else (a + (b - a) * max(0.0, min(1.0, float(value[2]))), None)
        if isinstance(value, str): return self._to_shown(p, value)
        return (float(value), None) if p.min <= value <= p.max else (None, "%s takes %s to %s" % (p.name, p.min, p.max))

    def _glide(self, q):
        """Knobs that turn while another program plays the music (Live itself stands still): from here on this script turns them, some ten times a second.
        A knob that is turned by somebody else meanwhile stands there from then on outside its moves, and is left there at the end."""
        lines = []; missing = []; had = getattr(self, "_gliding", None) or {"lines": []}
        for w in q.get("lines", []):
            t = self._named(w["track"]); where = "%s: %s" % (w["track"], w["control"])
            if t is None: missing.append([where, "no track called %s" % w["track"]]); continue
            if self._is_yours(t): missing.append([where, "%s is the user's track (marked in its name)" % w["track"]]); continue
            p, wrong = self._control(t, dict(w, device=w.get("device", 0)))
            if p is None: missing.append([where, wrong["why"]]); continue
            if not p.is_enabled: missing.append([where, "it cannot be set now (held by a macro or a mapping)"]); continue
            kept = self.__dict__.setdefault("_raws", {}); moves = []; why = None
            for a, b, x, y in w["moves"]:
                for v in (x, y):
                    key = (w["track"], str(w.get("device", 0)), w["control"], p.min, p.max, str(v))
                    if key not in kept and why is None:
                        got, why = self._raw(p, v)
                        if why is None: kept[key] = got
                if why: break
                moves.append((float(a), float(b)) + tuple(kept[(w["track"], str(w.get("device", 0)), w["control"], p.min, p.max, str(v))] for v in (x, y)))
            if why: missing.append([where, why]); continue
            old = next((x for x in had["lines"] if x["p"] == p), None)
            lines.append({"p": p, "moves": sorted(moves), "rest": old["rest"] if old and not self._moved_by_hand(old) else p.value, "last": old["last"] if old else None})
        if q.get("look"): return {"ok": True, "missing": missing}
        for x in had["lines"]:
            if not any(x["p"] == y["p"] for y in lines): self._glide_back(x)
        self._gliding = {"lines": lines, "zero": float(q["zero"]), "from": float(q.get("from", 0)), "round": q.get("round"), "until": float(q["until"])} if lines else None
        if lines: self._glide_on()
        return {"ok": True, "gliding": len(lines), "missing": missing}

    @staticmethod
    def _moved_by_hand(x):
        return x["last"] is not None and abs(x["p"].value - x["last"]) > 0.004 * (x["p"].max - x["p"].min)

    def _glide_back(self, x):
        try:
            if not self._moved_by_hand(x) and x["last"] is not None: x["p"].value = x["rest"]
        except Exception: pass      # its track or device is gone

    def _glide_on(self):
        g = self._gliding; now = time.time()
        if now > g["until"]:
            self._gliding = None
            for x in g["lines"]: self._glide_back(x)
            return
        t = max(g["from"], now - g["zero"])
        if g["round"] and t >= g["round"][1] > g["round"][0]: t = g["round"][0] + (t - g["round"][1]) % (g["round"][1] - g["round"][0])
        for x in list(g["lines"]):
            try:
                p = x["p"]
                if self._moved_by_hand(x): x["rest"] = p.value
                m = next((m for m in x["moves"] if m[0] <= t < m[1]), None)
                value = x["rest"] if m is None else m[2] + (m[3] - m[2]) * (t - m[0]) / (m[1] - m[0])
                if abs(p.value - value) > 1e-5 * (p.max - p.min): p.value = value
                x["last"] = p.value
            except Exception: g["lines"].remove(x)      # its track or device is gone

    def _drawn(self, p, q):
        """The points of a question about automation, in order: ([[beat, value], ...], the end, None), or (None, None, what is wrong)."""
        key = q["control"]; points = []; no = lambda why, **a: (None, None, dict({"ok": False, "why": why}, **a))
        for beat, value in q.get("points", []):
            if value == "now":      # where it stands at present
                if int(p.automation_state): return no("%s of %s is automated already, so it has no one present value: give a value" % (key, q["track"]), automated=True)
                value = p.value
            else:
                value, why = self._raw(p, value)
                if why: return no(why)
            points.append([float(beat), float(value)])
        points.sort(key=lambda x: x[0])
        if not points or points[0][0] < 0: return no("points are [beat, value], beats from 0 on")
        if any(y[0] - x[0] < 0.001 for x, y in zip(points, points[1:])): return no("two points stand at one beat")
        end = float(q.get("until", points[-1][0])); long = end - points[0][0]
        if end < points[-1][0]: return no("until is the last point's beat or later")
        if q.get("step") and end - points[-1][0] < 0.01: return no("with step, until=BEAT says how long the last value holds")
        if long < 0.01: return no("one point alone covers nothing: give a second one, or until=BEAT")
        if long > 900: return no("that is %g beats; at most 900 in one go" % long)
        return points, end, None

    def _defaults(self, d, controls, names):
        no = lambda why: {"ok": False, "why": why}
        if names is not True:
            if not isinstance(names, list) or not names: return no("default is true or a list of control names")
            for n in names:
                hit = [p for p in controls if p.name == n]
                if len(hit) != 1: return no("%d controls of %s are called %s" % (len(hit), d.name, n))
                if hit[0].is_quantized: return no("%s is a switch or a list: Live has no default for those" % n)
                if not hit[0].is_enabled: return no("%s cannot be set now (held by a macro or a mapping)" % n)
            controls = [p for p in controls if p.name in names]
        off = lambda p: abs(p.value - p.default_value) > (p.max - p.min) * 1e-5
        slides = [p for p in controls if not p.is_quantized]; todo = [p for p in slides if off(p)]; held = [p.name for p in todo if not p.is_enabled]; changed = []; over = []
        for p in todo:
            if not p.is_enabled: continue
            was = str(p); self._turn(p, p.default_value); changed.append([p.name, was, str(p)])
            if int(p.automation_state): over.append(p.name)
        left = [p.name for p in todo if p.is_enabled and off(p)]      # one control can move another
        return dict({"ok": not left, "device": d.name, "changed": changed, "same": len(slides) - len(todo), "switches_left": len(controls) - len(slides)},
                    **({"held": held} if held else {}), **({"automated": over} if over else {}), **({"why": "not at their default: %s" % ", ".join(left)} if left else {}))

    def _rack(self, q):
        no = lambda why: {"ok": False, "why": why}; t = self._any_track(q["track"]); which = q.get("device", 0)
        if t is None: return no("no track called %s" % q["track"])
        found = [d for i, d in enumerate(t.devices) if (i == which if isinstance(which, int) else d.name == which)]
        if len(found) != 1: return no("%d devices match %r" % (len(found), which))
        d = found[0]; ways = [k for k in ("macros", "store", "update", "delete", "recall") if k in q]
        if not d.can_have_chains: return no("%s is no rack" % d.name)
        if len(ways) > 1: return no("one at a time: %s" % ", ".join(ways))
        n = d.variation_count; way = ways[0] if ways else None; more = {}
        if way in ("update", "delete", "recall") and not (isinstance(q[way], int) and not isinstance(q[way], bool) and 0 <= q[way] < n): return no("%s has %d variations, counted from 0" % (d.name, n))
        if way in ("store", "update") and not any(d.macros_mapped): return no("no macro of %s moves anything: a variation would hold nothing" % d.name)
        if way == "macros":
            if q["macros"] not in (1, 2, 4, 6, 8, 10, 12, 14, 16) or isinstance(q["macros"], bool): return no("Live shows 1, 2, 4, 6 ... or 16 macros")
            while d.visible_macro_count < q["macros"]: d.add_macro()
            while d.visible_macro_count > q["macros"]: d.remove_macro()
        if way == "recall": d.selected_variation_index = q["recall"]; d.recall_selected_variation()
        if way in ("store", "update"): d.store_variation()      # at the end, with the macros as they stand
        if way in ("update", "delete"): d.selected_variation_index = q[way]; d.delete_selected_variation()
        if way in ("store", "update"): d.selected_variation_index = d.variation_count - 1; more["variation"] = d.variation_count - 1
        if d.variation_count != n + {"store": 1, "delete": -1}.get(way, 0): return no("Live has %d variations now, before %d: take it back with undo" % (d.variation_count, n))
        knobs = list(d.parameters)[1:17]; shown = d.visible_macro_count; mapped = list(d.macros_mapped)
        return dict({"ok": True, "device": d.name, "variations": d.variation_count, "selected": d.selected_variation_index if d.selected_variation_index >= 0 else None, "macros": shown,
                     "knobs": [[p.name, round(p.value, 4), m] for p, m in zip(knobs[:shown], mapped)], "hidden": [p.name for p, m in list(zip(knobs, mapped))[shown:] if m]}, **more)

    def _pad(self, q):
        no = lambda why: {"ok": False, "why": why}; t = self._named(q["track"])
        if t is None: return no("no track called %s" % q["track"])
        rack = next((d for d in t.devices if d.can_have_drum_pads), None)
        if rack is None: return no("%s has no Drum Rack" % self._called(t))
        def say(**more): return dict({"ok": True, "device": rack.name, "pads": [[p.note, p.name, [c.name for c in p.chains]] for p in rack.drum_pads if p.chains]}, **more)
        ways = [k for k in ("copy_to", "empty", "key") if k in q and q[k] is not False]
        if not ways: return say()
        if len(ways) > 1: return no("one at a time: %s" % ", ".join(ways))
        note = q.get("note"); way = ways[0]; to = q[way]; good = lambda x: isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 127
        if not good(note) or (way != "empty" and not good(to)): return no("pads are note numbers from 0 to 127")
        pads = {p.note: p for p in rack.drum_pads}; mine = list(pads[note].chains)
        if not mine: return no("no sound on pad %d; there: %s" % (note, ", ".join("%d %s" % (p.note, p.name) for p in rack.drum_pads if p.chains)))
        def played(): return sum(len(c.get_notes_extended(note, 1, -100000.0, 200000.0)) for c in list(t.arrangement_clips) + [s.clip for s in t.clip_slots if s.has_clip])
        if way == "empty": pads[note].delete_all_chains(); return say(notes_without_sound=played()) if not pads[note].chains else no("pad %d still has a sound" % note)
        if to == note: return no("that is the same pad")
        if pads[to].chains:
            if not q.get("over"): return no("pad %d has a sound already (%s): over=true replaces it" % (to, pads[to].name))
            pads[to].delete_all_chains()
        if way == "copy_to": rack.copy_pad(note, to); return say() if [c.name for c in pads[to].chains] == [c.name for c in mine] else no("the copy is not there: take it back with undo")
        for c in mine: c.in_note = to
        return say(notes_without_sound=played()) if len(pads[to].chains) == len(mine) and not pads[note].chains else no("the pad did not move whole: take it back with undo")

    # --- automation where no clip can carry it (Main, a group, a return): recorded while Live plays the stretch once ---

    @staticmethod
    def _pieces(points, end, step):
        """The stretches to record one after the other. A recording begins and ends exactly on its beats, but a value changed on the way lands up to a tenth of a second
        late: so with step each value gets a recording of its own."""
        if not step: return [[points[0][0], end, points]]
        return [[at, after, [[at, value]]] for (at, value), after in zip(points, [x[0] for x in points[1:]] + [end])]

    @staticmethod
    def _between(points, beat):
        """The value at a beat on the straight lines between the points."""
        if beat <= points[0][0]: return points[0][1]
        for (a, v), (b, w) in zip(points, points[1:]):
            if beat < b: return v + (w - v) * (beat - a) / (b - a)
        return points[-1][1]

    def _ride(self, q):
        song = self.song(); no = lambda why, **a: dict({"ok": False, "why": why}, **a); now = getattr(self, "_riding", None)
        if q.get("stop"):
            if now: self._ride_over("stopped by the question")
            return {"ok": True}
        if "points" not in q: return {"ok": True, "riding": now is not None or bool(getattr(self, "_todo", None)), "beat": song.current_song_time, "last": None if now else getattr(self, "_rode", None)}
        t = self._any_track(q["track"])
        if t is None: return no("no track called %s" % q["track"])
        if t != song.master_track and t not in list(song.return_tracks) and not t.is_foldable: return no("%s is a track: automate draws there without playing (arrangement=true)" % t.name)
        p, wrong = self._control(t, q)
        if p is None: return wrong
        points, end, wrong = self._drawn(p, q)
        if wrong: return wrong
        tempo = t == song.master_track and p == song.master_track.mixer_device.song_tempo; pieces = self._pieces(points, end, q.get("step"))
        if q.get("hold") and tempo: return no("the tempo goes back by itself after the last beat: give until=")
        if q.get("hold") and int(p.automation_state): return no("%s is automated already, and goes back to that after the last beat: give until=" % q["control"])
        if p.is_quantized: return no("%s is a switch or a list: only controls that slide can be recorded" % q["control"])
        if not q.get("hold") and not tempo and not int(p.automation_state):
            # A control without automation gets it with the first value recorded, and keeps that value ever after. So the first pass records, for half a beat, all but the value it has now.
            near = (p.max - p.min) * 1e-5; pieces.insert(0, [points[0][0], points[0][0] + 0.5, [[points[0][0], p.value - near if p.value - near >= p.min else p.value + near]]])
        if now or getattr(self, "_take", None) or getattr(self, "_todo", None) or song.is_playing: return no("Live is already playing or recording")
        if song.count_in_duration: return no("Live's count-in is on: switch it off first (the arrow beside the metronome)")
        if song.back_to_arranger: return no("Session clips have taken over from the Arrangement: give it back first (ask play arrangement=true, then stop)")
        was = {k: getattr(song, k) for k in ("loop", "loop_start", "loop_length", "punch_in", "punch_out", "session_automation_record", "midi_recording_quantization")}
        self._riding = {"control": p, "pieces": pieces, "was": was, "armed": [x for x in song.tracks if x.can_be_armed and x.arm], "start": song.start_time,
                        "beat": song.current_song_time, "waited": 0, "on": False, "done": 0, "begun": 0, "said": {"control": q["control"], "from": points[0][0], "to": end}}
        for x in self._riding["armed"]: x.arm = False
        song.loop = song.punch_in = False; song.session_automation_record = True
        self._ride_from()
        return {"ok": True, "riding": True, "control": q["control"], "from": points[0][0], "to": end, "passes": len(pieces), "undo_steps": 2 * len(pieces), "range": p.max - p.min, "overridden": False,
                "points": [[at, round(v, 4), p.str_for_value(v)] for at, v in points]}

    def _ride_from(self):
        """Gets the next stretch ready; the playing starts two ticks later, when Live has moved the playhead."""
        song = self.song(); r = self._riding; a, b, points = r["pieces"][r["done"]]; r["on"], r["waited"] = False, 0
        song.loop_start = a; song.loop_length = b - a; song.punch_out = True; song.start_time = song.current_song_time = a
        def start():
            if self._riding is not r: return
            r["begun"] += 1; r["on"] = True; r["at"], r["bent"], r["clock"], r["set"] = a, a, time.monotonic(), points[0][1]
            song.record_mode = True; song.start_playing(); r["control"].value = points[0][1]      # all in one call: what is recorded begins on the beat, with this value
        self._todo = [lambda: None, start]

    def _ride_on(self):      # each tick
        song = self.song(); r = self._riding; a, b, points = r["pieces"][r["done"]]
        if not r["on"]: return
        r["waited"] += 1
        if not song.is_playing: return self._ride_over("Live stopped before the end") if r["waited"] > 5 else None
        at = song.current_song_time; clock = time.monotonic()
        if at < r["at"] - 0.05 or at > r["at"] + 1 + (clock - r["clock"]) * song.tempo / 60: return self._ride_over("the playhead was moved meanwhile")
        r["at"], r["clock"] = at, clock
        if at < b:
            p = r["control"]; tick = song.tempo / 600.0      # in beats: a value holds until the next one, a tenth of a second on
            if song.loop: return self._ride_over("the loop was switched on meanwhile")
            if not song.record_mode: return self._ride_over("recording was switched off meanwhile")
            if abs(p.value - r["set"]) > (p.max - p.min) * 1e-3:
                p.value = r["set"]
                if r["waited"] > 4: r["said"].setdefault("moved_by_hand", round(at, 1))      # before that it may still show what was drawn there earlier
            if len(points) > 1 and at >= a:
                bend = [v for x, v in points[1:-1] if r["bent"] < x <= at + tick]; r["bent"] = at + tick      # a corner is recorded as itself, else it would be cut
                p.value = r["set"] = points[-1][1] if at + tick >= b else bend[-1] if bend else self._between(points, at + tick / 2)
            return
        song.stop_playing(); song.record_mode = False; song.punch_out = False; r["done"] += 1
        if r["done"] < len(r["pieces"]): self._ride_from()
        else: self._ride_over(None)

    def _ride_over(self, why):
        song = self.song(); r, self._riding = self._riding, None
        if song.is_playing: song.stop_playing()
        song.record_mode = False
        try:      # else it would stay off its automation, as if moved by hand
            if why and int(r["control"].automation_state) == 2: r["control"].re_enable_automation()
        except Exception: why = "the control is gone: its device or track was deleted meanwhile"
        for k in ("loop_start", "loop_length", "loop", "punch_in", "punch_out", "session_automation_record", "midi_recording_quantization"): setattr(song, k, r["was"][k])
        for x in r["armed"]:
            if x in list(song.tracks): x.arm = True      # it may have been deleted meanwhile
        self._rode = dict(r["said"], whole=why is None, undo_steps=2 * r["begun"], **({"why": why} if why else {}))
        self._todo = [lambda: None, lambda: (setattr(song, "start_time", r["start"]), setattr(song, "current_song_time", r["beat"]))]

    def _along(self, q):
        """automate over the Arrangement. A script may draw automation only in a Session clip, but a copy of that clip in the Arrangement leaves it on the track, and
        there it stays when the copy goes. So: an empty clip that carries it, the track's own clips set aside beyond the end meanwhile and put back over it."""
        import Live
        song = self.song(); t = self._any_track(q["track"]); no = lambda why, **a: dict({"ok": False, "why": why}, **a)
        if t is None: return no("no track called %s" % q["track"])
        if not t.has_audio_output: return no("%s has no instrument: put one on first" % t.name)      # its fader would be a MIDI controller, which belongs to a clip
        p, wrong = self._control(t, q)
        if p is None: return wrong
        key = q["control"]
        if q.get("now"): return {"ok": True, "control": key, "beat": round(song.current_song_time, 4), "value": round(p.value, 4), "shown": str(p)}
        if t == song.master_track or t in list(song.return_tracks) or t.is_foldable: return no("%s holds no clips: automation gets there only while Live plays the stretch once (automate --play)" % q["track"], play=True)
        points, end, wrong = self._drawn(p, q)
        if wrong: return wrong
        a = points[0][0]; long = end - a
        free = next((i for i, s in enumerate(t.clip_slots) if not s.has_clip), None)
        if free is None: return no("%s has no empty Session slot, which this needs for a moment" % t.name)
        slot = t.clip_slots[free]
        if t.has_midi_input: slot.create_clip(long); n = slot.clip
        else:
            slot.create_audio_clip(self._silence()); n = slot.clip      # Live lets a clip run on past its file's end
            n.looping = False; n.loop_start = 0.0; n.loop_end = long; n.start_marker = 0.0; n.end_marker = long
        e = n.create_automation_envelope(p); e.delete_events_in_range(-1.0, 100000.0)
        if q.get("step"):
            for (at, value), after in zip(points, [x[0] for x in points[1:]] + [end]):
                if after > at: e.insert_step(at - a, after - at, value)
        else:
            for at, value in points + ([[end, points[-1][1]]] if end > points[-1][0] else []): e.create_event(Live.Envelope.EnvelopeEvent(at - a, value))
        def look(c): return (round(c.start_time, 4), round(c.end_time, 4), c.name, bool(c.muted), len(c.get_notes_extended(0, 128, -100000.0, 200000.0)) if c.is_midi_clip else c.file_path)
        before = sorted(look(c) for c in t.arrangement_clips); own = [c for c in t.arrangement_clips if c.start_time < end - 0.0001 and c.end_time > a + 0.0001]
        far = max([song.last_event_time, end] + [c.end_time for c in own]) + 64.0; aside = []
        for c in own: aside.append((t.duplicate_clip_to_arrangement(c, far), c.start_time)); far += c.end_time - c.start_time + 4.0
        put = t.duplicate_clip_to_arrangement(n, a); right = abs(put.end_time - end) < 0.01
        t.delete_clip(put); slot.delete_clip()
        for k, at in aside: t.duplicate_clip_to_arrangement(k, at); t.delete_clip(k)
        now = sorted(look(c) for c in t.arrangement_clips)
        if now != before: return no("the track's clips are not as they were: take it back with undo", were=before, are=now)
        if not right: return no("Live made the automation another length than %g beats: take it back with undo" % long)
        return {"ok": True, "control": key, "from": a, "to": end, "under": len(own), "range": p.max - p.min, "overridden": int(p.automation_state) == 2, "points": [[at, round(v, 4), p.str_for_value(v)] for at, v in points]}

    @staticmethod
    def _silence():
        """Four seconds of silence as a WAV file, made once: a recording track's empty clip needs a file. Of a long file (a minute) Live leaves the automation behind."""
        path = os.path.expanduser("~/Library/Application Support/AbleHands/silence 4 s.wav")
        if not os.path.isfile(path):
            import wave
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with wave.open(path, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(8000); f.writeframes(bytes(2 * 8000 * 4))
        return path

    def _unused(self, q):
        song = self.song()
        empty = [t for t in song.tracks if not t.is_foldable and not any(s.has_clip for s in t.clip_slots) and not len(t.arrangement_clips)]
        names = [self._called(t) for t in empty]; gone = []
        for name in q.get("delete") or []:
            if names.count(name) != 1 or [self._called(t) for t in song.tracks].count(name) != 1: return {"ok": False, "why": "%s is not the name of just one track without clips; nothing deleted" % name, "unused": names}
        for name in q.get("delete") or []:
            song.delete_track([self._called(t) for t in song.tracks].index(name)); gone.append(name)
        return {"ok": True, "unused": [n for n in names if n not in gone], "deleted": gone}

    # --- changing ---

    def _load(self, track, wanted):
        """Loads a built-in instrument by name ("Drift", "Analog" ...) onto the track."""
        try:                                   # Track.insert_device: Live 12.3 and later, built-in devices by name
            track.insert_device(wanted)
            return ""
        except Exception:
            pass
        browser = self.application().browser    # older Live: through the browser
        found = None
        stack = [(browser.instruments, 0)]
        while stack and found is None:
            item, depth = stack.pop()
            for child in item.children:
                base = child.name.rsplit(".", 1)[0]
                if child.is_loadable and (child.name == wanted or base == wanted):
                    found = child
                    break
                if depth < 1 and child.is_folder:
                    stack.append((child, depth + 1))
        if found is None:
            return "no instrument called %s in Live's browser" % wanted
        self.song().view.selected_track = track
        browser.load_item(found)
        return ""

    def _search(self, item, wanted, depth, seen):
        """The first loadable browser item whose name (with or without its ending) is `wanted`; at most 4 levels and 20000 items."""
        for child in item.children:
            seen[0] += 1
            if seen[0] > 20000: return None
            if child.is_loadable and (child.name == wanted or child.name.rsplit(".", 1)[0] == wanted): return child
            if child.is_folder and depth < 4:
                found = self._search(child, wanted, depth + 1, seen)
                if found is not None: return found
        return None

    def _own_sounds(self):
        """The folders of the user library that hold saved sounds: ("Instruments", item) and ("Audio Effects", item)."""
        presets = next((c for c in self.application().browser.user_library.children if c.name == "Presets"), None)
        return [(c.name, c) for c in presets.children if c.name in ("Instruments", "Audio Effects")] if presets is not None else []

    def _plug_in(self, path):
        """A plug-in in Live's browser: by its path below Plug-Ins, or by its name alone wherever it is listed there
        (Live puts them in folders by maker or kind, as its browser is set)."""
        found = item = self.application().browser.plugins
        for step in path: found = next((c for c in found.children if c.name == step), None) if found is not None else None
        if found is not None and found.is_loadable: return found
        kinds = {c.name: c for c in item.children if c.is_folder}       # one that is there in several kinds: the VST3, then the Audio Unit, then the VST2
        for kind in ["VST3", "Audio Units", "VST"]:
            found = self._search(kinds.pop(kind), path[-1], 0, [0]) if kind in kinds else None
            if found is not None: return found
        return self._search(item, path[-1], 0, [0])

    def _dressed(self, t, called, knobs, tries=0):
        """A sound that was just loaded gets its knobs and then its name. Live can take a moment to have it on the track: then on a later tick."""
        if not len(t.devices):
            if tries < 100: self.schedule_message(1, lambda: self._dressed(t, called, knobs, tries + 1))
            return {"ok": True, "loaded": called, "later": True}
        d = t.devices[0]; there = dict(self._told_apart(d.parameters)); none = [k for k in knobs if k not in there]
        for k, x in knobs.items():
            if k in there and there[k].is_enabled: p = there[k]; p.value = p.min + (p.max - p.min) * min(1.0, max(0.0, float(x)))
        own = d.name; d.name = called
        if own != called: self._keep_name(d, own, called)
        return dict({"ok": True, "loaded": called}, **({"no_such_knob": none} if none else {}))

    def _keep_name(self, d, own, called):
        """A plug-in can take its own name back a moment after it was given another (TAL BassLine 101 does, with every knob as it was
        set): then it is given it again, on a later tick, since Live lets nothing be changed while it tells of a change. Another name,
        given by hand, stays."""
        waiting = []
        def again():
            del waiting[:]
            try:
                if d.name == own: d.name = called
            except Exception: pass                  # the device is gone
        def renamed():
            if not waiting and d.name == own: waiting.append(1); self.schedule_message(1, again)
        d.add_name_listener(renamed)

    COPY = "AbleHands saving"      # the track that sound_copy makes

    def _sound_copy(self, q):
        no = lambda why: {"ok": False, "why": why}; song = self.song(); t = self._named(q["track"]); view = self.application().view
        if t is None: return no("no track called %s" % q["track"])
        if t.is_foldable: return no("%s is a group" % self._called(t))
        if t.is_frozen: return no("%s is frozen" % self._called(t))
        if not len(t.devices): return no("%s has no device" % self._called(t))
        if self._named(self.COPY) is not None: return no("a track called %s is already there" % self.COPY)
        index = lambda x: next(i for i, y in enumerate(song.tracks) if y == x); midi = t.has_midi_input
        song.duplicate_track(index(t)); twin = song.tracks[index(t) + 1]; new = None
        try:
            (song.create_midi_track if midi else song.create_audio_track)(-1); new = song.tracks[-1]; new.name = self.COPY
            if new.can_be_armed: new.arm = False
            if len(twin.devices) == 1: song.move_device(twin.devices[0], new, len(new.devices))
            else:
                new.insert_device("Instrument Rack" if any(d.type == 1 for d in twin.devices) else "MIDI Effect Rack" if midi else "Audio Effect Rack")
                rack = new.devices[0]; chain = rack.chains[0] if len(rack.chains) else rack.insert_chain()
                while len(twin.devices): song.move_device(twin.devices[0], chain, len(chain.devices))
        except Exception:
            if new is not None: song.delete_track(index(new))
            raise
        finally: song.delete_track(index(twin))
        d = new.devices[0]; kind = d.class_display_name; d.name = str(q["name"])
        song.view.selected_track = new; song.view.select_device(d); view.show_view("Detail"); view.show_view("Detail/DeviceChain")
        return {"ok": True, "track": new.name, "shown": d.name if d.name == kind else "%s, %s" % (d.name, kind), "holds": [x.name for x in d.chains[0].devices] if d.can_have_chains and len(d.chains) == 1 else [kind]}

    def _named(self, name):
        """The track of that name; a track marked as the user's is found with and without the mark."""
        tracks = list(self.song().tracks)
        return next((t for t in tracks if t.name == name), None) or next((t for t in tracks if self._marked(t) and self._plain(t.name) == name), None)

    # --- the user's tracks: marked by " (yours)" at the end of the track's name, here or by hand in Live ---

    @staticmethod
    def _plain(name): return re.sub(r"\s*\(yours\)\s*$", "", name, flags=re.I)

    def _marked(self, t): return self._plain(t.name) != t.name

    def _is_yours(self, t):
        """Marked itself, or in a group that is marked."""
        while not self._marked(t):
            if not getattr(t, "is_grouped", False): return False
            t = t.group_track
        return True

    def _called(self, t):
        """A track's name without the mark, as programs know it (with it, when another track has the plain name)."""
        plain = self._plain(t.name)
        return t.name if plain == t.name or any(x.name == plain for x in self.song().tracks) else plain

    # What writes to a track, and the word in the question that makes it write (None: always). Playing a track stays allowed: mute, solo, arm, monitoring,
    # style, the first device's knobs, starting clips; so do a seat's input and output, which make it sound at all.
    WRITES = {"clip": None, "arrange": None, "sound": None, "delete": None, "rename": None, "insert": None, "remove": None, "place": None, "edit": None,
              "clips": ("act",), "clipset": ("set",), "sampler": ("path", "pads", "move", "remove", "reset"), "rack": ("macros", "store", "update", "delete", "recall"), "pad": ("copy_to", "empty", "key"), "versions": ("keep", "use"), "move_device": None, "pad_to_track": None, "split": None, "sidechain": ("from", "channel", "on"), "layers": ("add", "out", "set"), "crossfade": ("side",), "automate": ("points", "clear"), "warp": ("points",), "audio": ("path", "delete"), "take": ("on",),
              "device": ("set",), "params": ("set", "to", "default"), "sends": ("set",), "volume": ("value",), "pan": ("value", "left", "right"), "bypass": ("on",), "presets": ("select",), "compare": ("use", "copy"), "ride": ("points",), "settings": ("set",), "hold": ("on",)}

    LOOSE = {"time": 1.0, "velocity": 126.0, "length": 0.9}      # humanize's parts, and the most each may be

    def _reshape(self, notes, q, begin, stop):      # what ask edit does to the notes of a clip, in this order; begin and stop are the ends of the stretch
        for n in notes:
            if "transpose" in q: n.pitch = max(0, min(127, n.pitch + int(q["transpose"])))
            if "flip" in q: n.pitch = 2 * int(q["flip"]) - n.pitch
            if "quantize" in q:
                grid = float(q["quantize"]); late = grid * (float(q.get("swing", 50)) / 50 - 1); near = int(n.start_time // grid)      # late: how far every second place is moved
                target = min((k * grid + (late if k % 2 else 0.0) for k in range(near - 1, near + 3)), key=lambda x: abs(x - n.start_time))
                n.start_time = max(0.0, n.start_time + (target - n.start_time) * float(q.get("amount", 1.0)))
            if q.get("reverse"):      # what sounds past the end is cut there first: turned around it would begin before the stretch
                n.duration = min(n.duration, stop - n.start_time); n.start_time = begin + stop - n.start_time - n.duration
            level = n.velocity
            if "spread" in q: level = 64 + (level - 64) * float(q["spread"])
            if "fix" in q: level = float(q["fix"])
            if "ramp" in q: level = float(q["ramp"][0]) + (float(q["ramp"][1]) - float(q["ramp"][0])) * max(0.0, min(1.0, (n.start_time - begin) / (stop - begin)))
            if "velocity" in q: level = level * float(q["velocity"])
            if "louder" in q: level = level + float(q["louder"])
            if "limit" in q: level = min(level, float(q["limit"]))
            n.velocity = max(1.0, min(127.0, level))
            if "shift" in q: n.start_time = n.start_time + float(q["shift"])
            if "chance" in q: n.probability = float(q["chance"])
            if "vary" in q: n.velocity_deviation = float(q["vary"])
        if "length" in q:
            starts = sorted({round(n.start_time, 6) for n in notes}); end = stop + float(q.get("shift", 0))
            for n in notes:      # never into the next note of its own pitch: Live would cut one of them its own way
                after = next((x for x in starts if x > n.start_time + 0.0001), end)
                own = min([m.start_time for m in notes if m.pitch == n.pitch and m.start_time > n.start_time + 0.0001] or [float("inf")])
                want = after - n.start_time if q["length"] == "legato" else n.duration * float(q["length"])
                if want > 0: n.duration = max(0.001, min(want, own - n.start_time))
        if "humanize" in q:      # every note by itself, evenly spread; the same seed gives the same again
            loose = q["humanize"]; chance = random.Random(loose.get("seed")); by = lambda key: chance.uniform(-1, 1) * float(loose.get(key, 0))
            first, last = begin + float(q.get("shift", 0)), stop + float(q.get("shift", 0)) - 0.001
            for n in sorted(notes, key=lambda n: (n.start_time, n.pitch)):
                at = n.start_time + by("time"); n.start_time = max(first, min(last, at)) if first <= n.start_time <= last else max(0.0, at)      # what is in the stretch stays there
                n.velocity = max(1.0, min(127.0, n.velocity + by("velocity"))); n.duration = max(0.001, n.duration * (1 + by("length")))

    def _hands_off(self, q):
        """Why a question may not be carried out: it would change a track the user has marked as theirs. None when it may. anyway=true passes: for the user's own
        word about that track, and for a change that is put back at once (a render's muted clips)."""
        ask = q.get("ask")
        if q.get("anyway"): return None
        names = []
        if ask in self.WRITES and (self.WRITES[ask] is None or any(k in q for k in self.WRITES[ask])) and not (ask == "take" and not q.get("on")):
            if not (ask == "clips" and q["act"] in ("copy", "copy_notes")): names.append(q.get("track"))
            if q.get("to_track"): names.append(q["to_track"])
            elif ask == "layers" and "add" in q: names.append(q["add"])
            elif ask == "clips" and q["act"] in ("copy", "copy_notes"): names.append(q.get("track"))
        if ask == "unused": names += q.get("delete") or []
        if ask == "delete" and isinstance(q.get("track"), str): names += [t.name for t in self._inside(self._named(q["track"]))]      # a group goes with all it holds
        if ask == "macro" and q.get("name") == self.FADER and "value" in q: names.append(q.get("track"))
        if ask == "record": names.append(q.get("into", "Render"))
        found = [self._named(n) for n in names if isinstance(n, str)]
        if ask == "scenes" and "remove" in q:
            i = next((i for i, sc in enumerate(self.song().scenes) if (i == q["remove"] if isinstance(q["remove"], int) else sc.name == q["remove"])), None)
            if i is not None: found += [t for t in self.song().tracks if not t.is_foldable and t.clip_slots[i].has_clip]
        if ask == "scenes" and "song" in q:
            rows = [i for i, sc in enumerate(self.song().scenes) for one in q["song"] if one[0] in (i, sc.name)]
            found += [t for t in self.song().tracks if not t.is_foldable and any(t.clip_slots[i].has_clip for i in rows)]
        for t in found:
            if t is not None and self._is_yours(t): return "%s is the user's track (marked in its name): left as it is" % self._called(t)
        return None

    def _inside(self, group):
        """Every track in a group, those in groups inside it too; none for a track that is no group."""
        if group is None or not getattr(group, "is_foldable", False): return []
        def holds(t):
            while t.is_grouped:
                t = t.group_track
                if t == group: return True
            return False
        return [t for t in self.song().tracks if holds(t)]

    def _scenes_song(self, q, pick):
        no = lambda why: {"ok": False, "why": why}; song = self.song(); at = float(q.get("at", 0)); plan, sections = [], []
        if at < 0 or not isinstance(q["song"], list) or not q["song"]: return no("song is [[scene, times], ...], at a beat from 0 on")
        long = lambda c: c.loop_end - c.loop_start if c.looping else c.end_marker - c.start_marker
        for one in q["song"]:
            i = pick(one[0]); times = int(one[1]) if len(one) > 1 else 1
            if i is None: return no("no single scene %r" % (one[0],))
            if times < 1: return no("times is 1 or more")
            clips = [(t, t.clip_slots[i].clip) for t in song.tracks if not t.is_foldable and t.clip_slots[i].has_clip]
            if not clips: return no("scene %r holds no clip" % (one[0],))
            if any(c.is_audio_clip and not c.warping for _, c in clips): return no("%s in scene %r is not warped: its length is in seconds" % ([t.name for t, c in clips if c.is_audio_clip and not c.warping][0], one[0]))
            end = at + max(long(c) for _, c in clips) * times
            for t, c in clips:
                if t.is_frozen: return no("%s is frozen" % t.name)
                if c.has_envelopes and not q.get("automation"): return no("a clip of %s changes controls over time, and in the Arrangement that stays on the track; give automation=true" % t.name)
                there = next((x for x in t.arrangement_clips if x.start_time < end - 1e-4 and x.end_time > at + 1e-4), None)
                if there is not None: return no("%s already has a clip from beat %g to %g" % (t.name, there.start_time, there.end_time))
                plan.append((t, c, at, end))
            sections.append([song.scenes[i].name or i, at, end]); at = end
        for t, c, a, b in plan:
            step = long(c); k = 0
            while a + k * step < b - 1e-4: t.duplicate_clip_to_arrangement(c, a + k * step); k += 1
            if a + k * step > b + 1e-4:      # the last one is cut at the scene's end
                cut = self._clips({"ask": "clips", "track": t.name, "act": "trim", "at": a + (k - 1) * step, "from": a + (k - 1) * step, "to": b})
                if not cut.get("ok"): return dict(cut, why="%s: its last clip runs past the scene's end: %s" % (t.name, cut.get("why")))
        return {"ok": True, "sections": sections, "end": at, "tracks": sorted({t.name for t, _, _, _ in plan})}

    def _groups(self, q):
        if "track" in q:
            t = self._named(q["track"])
            if t is None or not t.is_foldable: return {"ok": False, "why": "no group called %s" % q["track"]}
            if "fold" in q: t.fold_state = 1 if q["fold"] else 0
        tracks = self.song().tracks
        return {"ok": True, "groups": [{"name": self._called(g), "folded": bool(g.fold_state), "in": self._called(g.group_track) if g.is_grouped else None,
                                        "tracks": [self._called(t) for t in tracks if t.is_grouped and t.group_track == g],
                                        "past": [self._called(t) for t in tracks if t.is_grouped and t.group_track == g and t.has_audio_output and t.output_routing_type.display_name != g.name]} for g in tracks if g.is_foldable],
                "selected": [self._called(t) for t in tracks if t.is_part_of_selection], "hidden": [self._called(t) for t in tracks if not t.is_visible]}

    # What changes a track's sound before its fader. On a frozen track Live takes these and goes on playing the frozen audio, so nothing is heard of them.
    UNHEARD = ("clip", "arrange", "sound", "insert", "remove", "place", "edit", "clips", "sampler", "versions", "move_device", "pad_to_track", "split", "sidechain", "layers", "automate", "warp", "audio",
               "device", "params", "presets", "bypass", "take", "settings", "rack", "pad")

    def _frozen(self, q):
        """Why a question would change nothing that can be heard: its track is frozen. None when it is not."""
        ask = q.get("ask"); names = []
        if ask in self.UNHEARD and (self.WRITES[ask] is None or any(k in q for k in self.WRITES[ask])) and not (ask == "take" and not q.get("on")):
            if not (ask == "clips" and q["act"] in ("copy", "copy_notes") and q.get("to_track")): names.append(q.get("track"))
            names.append(q.get("to_track"))
        if ask == "macro" and (("value" in q and q.get("name") != self.FADER) or "variation" in q): names.append(q.get("track"))
        for t in [self._named(n) for n in names if isinstance(n, str)]:
            if t is not None and t.is_frozen: return "%s is frozen: Live would take the change and go on playing the frozen sound. Unfreeze it first (freeze-track NAME --off)" % self._called(t)
        return None

    def _content(self, t):
        """What a track holds, for telling later what the user changed: clips with their notes, sounds, fader, pan and the devices' controls (not those that
        automation or a player moves)."""
        def clip(c):
            d = {"name": c.name, "from": round(c.loop_start, 4), "to": round(c.loop_end, 4), "looping": bool(c.looping), "muted": bool(c.muted)}
            if c.is_midi_clip:
                d["notes"] = sorted([n.pitch, round(n.start_time, 4), round(n.duration, 4), round(n.velocity, 1), int(n.mute)] for n in c.get_notes_extended(0, 128, -100000.0, 200000.0))
            else: d["file"] = c.file_path; d["gain"] = round(c.gain, 4)
            return d
        out = {"track": self._called(t), "arrangement": [dict(clip(c), at=round(c.start_time, 4), end=round(c.end_time, 4)) for c in ([] if t.is_foldable else t.arrangement_clips)],      # a group has none
               "session": [dict(clip(s.clip), slot=i) for i, s in enumerate(t.clip_slots) if s.has_clip], "devices": [d.name for d in t.devices], "controls": {}}
        m = t.mixer_device
        def note(name, p):
            if not int(p.automation_state): out["controls"][name] = str(p)
        if t.has_audio_output: note("Track Volume", m.volume); note("Pan", m.panning)
        for r, p in zip(self.song().return_tracks, m.sends): note("Send " + r.name, p)
        for i, d in enumerate(t.devices):
            for p in d.parameters:
                if i or p.name not in KNOB_CONTROLLERS.values(): note("%s: %s" % (d.name, p.name), p)
        return out

    def _yours(self, q):
        for key, on in (("mark", True), ("release", False)):
            if key not in q: continue
            t = self._named(q[key])
            if t is None: return {"ok": False, "why": "no track called %s" % q[key]}
            plain = self._plain(t.name)
            if on and not self._marked(t): t.name = plain + YOURS
            elif not on and self._marked(t):
                if any(x.name == plain for x in self.song().tracks): return {"ok": False, "why": "another track is called %s" % plain}
                t.name = plain
            if not on and self._is_yours(t): return {"ok": False, "why": "%s is in a group that is marked as the user's" % plain}
        mine = [t for t in self.song().tracks if self._is_yours(t)]
        out = {"ok": True, "yours": [self._called(t) for t in mine]}
        if q.get("content"): out["content"] = [self._content(t) for t in mine if not isinstance(q["content"], str) or self._called(t) == q["content"]]
        return out

    @staticmethod
    def _amount(text):
        """A shown value as a number in base units ("800 ms" -> 0.8, "2.5 kHz" -> 2500), with its unit; None if it is not one."""
        import re
        m = re.match(r"\s*([-+\u2212]?(?:inf|\d+(?:[.,]\d+)?))\s*([^\d\s]*)", str(text))
        if not m: return None
        n = float(m.group(1).replace(",", ".").replace("\u2212", "-"))
        unit = m.group(2)
        scale, base = {"ms": (0.001, "s"), "s": (1.0, "s"), "kHz": (1000.0, "Hz"), "Hz": (1.0, "Hz")}.get(unit, (1.0, unit))
        return n * scale, base

    def _to_shown(self, p, text):
        """The value at which Live shows `text` for this control, found by halving the range; (value, None) or (None, why)."""
        want = self._amount(text)
        lo, hi = p.min, p.max
        a, b = self._amount(p.str_for_value(lo)), self._amount(p.str_for_value(hi))
        if want is None or a is None or b is None or a[0] == b[0]: return None, "%s is not set by a shown number; give set=" % p.name
        if want[1] and want[1] not in (a[1], b[1]): return None, "%s runs from %s to %s" % (p.name, p.str_for_value(lo), p.str_for_value(hi))
        if not min(a[0], b[0]) <= want[0] <= max(a[0], b[0]): return None, "%s runs from %s to %s" % (p.name, p.str_for_value(lo), p.str_for_value(hi))
        rising = b[0] > a[0]
        for _ in range(40):
            mid = (lo + hi) / 2.0
            shown = self._amount(p.str_for_value(mid))
            if shown is None: return None, "%s shows %s partway, which is no number" % (p.name, p.str_for_value(mid))
            if shown[0] == want[0]: return mid, None
            if (shown[0] < want[0]) == rising: lo = mid
            else: hi = mid
        return (lo + hi) / 2.0, None

    @staticmethod
    def _told_apart(controls):
        """[(name, control)]: a further one of the same name is called "NAME (2)" (plug-ins have such: two knobs "Sub Osc")."""
        seen = {}; out = []
        for p in controls:
            seen[p.name] = seen.get(p.name, 0) + 1
            out.append((p.name if seen[p.name] == 1 else "%s (%d)" % (p.name, seen[p.name]), p))
        return out

    def _steps(self, device, name, p):
        """[(words, value)] of a plug-in's knob that goes in steps with words for them ("Triangle", "Square"): plug-ins do not
        tell Live that it is a list, so what Live shows is read along its way. [] for any other knob. Kept, since it takes a moment."""
        if p.is_quantized or not hasattr(device, "presets"): return []
        kept = self.__dict__.setdefault("_words", {}); key = (tuple(x.name for x in device.parameters), name)      # (its own name may be a preset's)
        if key in kept: return kept[key]
        show = lambda x: p.str_for_value(p.min + (p.max - p.min) * x).strip()
        ends = [show(x) for x in (0, 0.31, 0.5, 0.77, 1)]; runs = []
        if len(set(ends)) < 5 or any(self._amount(e) is None for e in ends):
            for i in range(65):
                e = show(i / 64.0)
                if not runs or runs[-1][0] != e: runs.append([e, i, i])
                else: runs[-1][2] = i
        words = [w for w, _, _ in runs]
        if not 2 <= len(runs) <= 48 or len(set(words)) < len(words) or all(re.match(r"^[-+]?[\d.]+$", w) for w in words): runs = []
        kept[key] = [(w, p.min + (p.max - p.min) * (0.0 if a == 0 else 1.0 if b == 64 else (a + b) / 128.0)) for w, a, b in runs]
        return kept[key]

    def _companion(self, q):
        """The track NAME beside a seat, with the sound for short notes, the seat's fader and (when given) its MIDI
        input; muted when made, so that it never doubles the seat. Renders and the `style` ask unmute it."""
        seat = self._named(q["seat"])
        if seat is None: return {"ok": False, "why": "no track called %s" % q["seat"]}
        t = self._named(q["name"]); did = []
        if t is None:
            t = self.song().create_midi_track(-1); t.name = q["name"]; t.mute = True; did.append("made track %s" % q["name"])
        if q.get("port"):
            if t.input_routing_type.display_name != q["port"]:
                did.append("input %s" % q["port"] if self._route(t, "input_routing_type", q["port"]) else "Live offers no MIDI input called %s" % q["port"])
            elif t.input_routing_channel.display_name != "Ch. %d" % q["channel"]:
                self._route(t, "input_routing_channel", "Ch. %d" % q["channel"]); did.append("channel %d" % q["channel"])
            if t.current_monitoring_state != 0: t.current_monitoring_state = 0
        if not self._is_yours(t): t.mixer_device.volume.value = float(q["volume"]) if q.get("volume") is not None else seat.mixer_device.volume.value
        if not self._is_yours(t): t.mixer_device.panning.value = seat.mixer_device.panning.value
        if t.output_routing_type.display_name != seat.output_routing_type.display_name:
            self._route(t, "output_routing_type", seat.output_routing_type.display_name)
        if not len(t.devices) or t.devices[0].name != q["sound"]:
            found = self._search(self.application().browser.sounds, q["sound"], 0, [0])
            if found is None: return {"ok": False, "why": "Live's browser has no loadable %s" % q["sound"]}
            if self._is_yours(t): return {"ok": False, "yours": True, "why": "%s is the user's track (marked in its name): its sound stays" % q["name"]}
            for i in reversed(range(len(t.devices))): t.delete_device(i)
            self.song().view.selected_track = t
            self.application().browser.load_item(found); did.append("loaded %s" % found.name)
        return {"ok": True, "did": did, "ready": not [d for d in did if not d.startswith("Live offers")]}

    @staticmethod
    def _route(track, what, wanted):
        """Sets track.input_routing_type / output_routing_type / ..._channel to the offered entry called `wanted`."""
        if getattr(track, what).display_name == wanted: return True
        for entry in getattr(track, "available_" + what + "s"):
            if entry.display_name == wanted:
                setattr(track, what, entry)
                return True
        return False

    FADER = "Track Volume"      # as a knob's name: the track's own fader (0..1, 0.85 is 0 dB). A rack can have a knob called "Volume", which is another thing.

    def _knob(self, t, name):
        """The knob of that name on the track's first device, or the track's fader."""
        if name == self.FADER: return t.mixer_device.volume
        return next((p for p in t.devices[0].parameters if p.name == name), None) if len(t.devices) else None

    def _turn(self, p, value):
        """Sets a control. One that has automation, while Live is stopped, is touched and let go as a hand would: set plainly it would
        fall back to the automation as soon as the playhead moves. Either way it then stands over its automation until Re-Enable Automation."""
        if int(p.automation_state) == 0 or self.song().is_playing: p.value = value; return
        p.begin_gesture()
        if abs(p.value - value) < 0.001 * (p.max - p.min): p.value = p.min if value > (p.min + p.max) / 2 else p.max      # set to what it has already, Live takes it for untouched and the automation goes on
        try: p.value = value
        finally: p.end_gesture()

    def _controls(self, t):
        """Every control of a track that can carry automation, as (name, control): fader, pan, switch, sends, and all devices with what is inside racks."""
        def inside(devices, before):
            for k, d in enumerate(devices):
                here = before + ("" if k == 0 and not before else d.name + ": ")      # the first device's knobs go by their bare names, as in "moves"
                for p in d.parameters: yield here + p.name, p
                for c in (list(d.chains) + list(getattr(d, "return_chains", [])) if d.can_have_chains else []):
                    m = c.mixer_device
                    for name, p in [("Volume", m.volume), ("Pan", m.panning), ("On", m.chain_activator)] + [("Send %d" % (i + 1), x) for i, x in enumerate(m.sends)]: yield "%s%s %s" % (here, c.name, name), p
                    for one in inside(c.devices, "%s%s/" % (here, c.name)): yield one
        m = t.mixer_device
        for name, key in ((self.FADER, "volume"), ("Track Pan", "panning"), ("Track Pan Left", "left_split_stereo"), ("Track Pan Right", "right_split_stereo"), ("Track On", "track_activator")):
            if getattr(m, key, None) is not None: yield name, getattr(m, key)
        for r, p in zip(self.song().return_tracks, m.sends): yield "Send " + r.name, p
        for one in inside(t.devices, ""): yield one

    def _hold(self, q):
        """Automation set aside for a render: a script cannot delete it, but a control moved by hand stands over it."""
        song = self.song()
        if "on" not in q:
            found = {}
            for t in song.tracks:
                those = [[name, str(p), int(p.automation_state)] for name, p in self._controls(t) if int(p.automation_state)]
                if those: found[self._called(t)] = those
            return {"ok": True, "automated": found}
        if not q["on"]:
            back = 0
            for p in getattr(self, "_held", []):
                try: p.re_enable_automation(); back += 1
                except Exception: pass      # its track or device is gone
            self._held = []
            return {"ok": True, "released": back}
        t = self._named(q.get("track"))
        if t is None: return {"ok": False, "why": "no track called %s" % q.get("track")}
        if song.is_playing: return {"ok": False, "why": "Live is playing: stop it first"}
        to = self._named(q["track"] + " ~export") if q.get("copy") else t
        if to is None: return {"ok": False, "why": "%s has no copy" % q["track"]}
        moved = [self._knob(t, k) for k in q.get("but", [])]; held = []
        self._held = getattr(self, "_held", [])
        for (name, own), (_, p) in zip(list(self._controls(t)), list(self._controls(to))):
            state = int(own.automation_state)
            if not state or not p.is_enabled or any(own == m for m in moved): continue
            value = own.max if name == "Track On" else own.value      # a track with notes plays
            held.append([name, own.str_for_value(value)])
            if to is t and state == 1: self._held.append(p)           # one that stood over its automation before stays so
            self._turn(p, value)
        return {"ok": True, "held": held}

    def _over(self, p):
        """For an answer: says when the control has automation, which the set value now stands over."""
        return {"automated": True} if int(p.automation_state) else {}

    def _bus(self, name, seats, reverb):
        song = self.song(); did = []
        bus = self._named(name)
        if bus is None:
            bus = song.create_audio_track(-1); bus.name = name; did.append("made track %s" % name)
            return {"ok": True, "ready": False, "did": did, "why": "made the track; ask again to route the seats into it"}
        if bus.current_monitoring_state != 0: bus.current_monitoring_state = 0; did.append("%s: monitoring In" % name)
        if reverb and not len(bus.devices):
            bus.insert_device("Reverb"); did.append("%s: Reverb" % name)
        missing = []
        for seat in seats:
            t = self._named(seat)
            if t is None: missing.append(seat); continue
            # A track that plays into its group stays there, so that the group's fader and devices go on counting: the group goes into the bus.
            while t.is_grouped and t.output_routing_type.display_name == t.group_track.name: t = t.group_track; seat = self._called(t)
            if t.output_routing_type.display_name != name:
                if self._route(t, "output_routing_type", name): did.append("%s plays into %s" % (seat, name))
                elif seat not in missing: missing.append(seat)
        return {"ok": True, "ready": not missing, "did": did, "why": ("not routed: " + ", ".join(missing)) if missing else ""}

    def _record(self, q):
        song = self.song()
        into = self._named(q.get("into", "Render"))
        if q.get("clear"):   # remake the recording track, so its takes leave the set (a script cannot remove single takes)
            if into is None: return {"ok": True, "cleared": False}
            if into.has_midi_input or len(into.devices) or any(s.has_clip for s in into.clip_slots) or song.is_playing:
                return {"ok": False, "why": "%s is not a bare recording track, or Live is playing" % into.name}
            at = list(song.tracks).index(into)
            name, color = into.name, into.color_index
            song.delete_track(at)
            new = song.create_audio_track(at); new.name = name
            if color is not None: new.color_index = color
            return {"ok": True, "cleared": True}
        if q.get("on"):
            if into is None:
                into = song.create_audio_track(-1); into.name = q.get("into", "Render")
                return {"ok": True, "ready": False, "why": "made the track %s; ask again to start" % into.name}
            if not self._route(into, "input_routing_type", q.get("from", "Mix")): return {"ok": False, "why": "%s cannot listen to %s" % (into.name, q.get("from", "Mix"))}
            self._route(into, "input_routing_channel", "Post Mixer")
            into.current_monitoring_state = 2          # Off: the recording track itself stays silent
            for clip in list(into.arrangement_clips): into.delete_clip(clip)
            for t in song.tracks:                    # an armed seat would record over its own notes instead of playing them
                if t is not into and t.can_be_armed and t.arm: t.arm = False
            into.arm = True
            song.session_automation_record = False   # Automation Arm off: otherwise every knob turned while recording is written into the set and replayed by later renders
            song.back_to_arranger = False
            song.start_time = song.current_song_time = float(q.get("start", 0))
            song.record_mode = True
            song.start_playing()
            return {"ok": True, "ready": True}
        song.stop_playing(); song.record_mode = False
        if into is None: return {"ok": False, "why": "no track to record into"}
        into.arm = False
        return {"ok": True, "files": [c.file_path for c in into.arrangement_clips], "position": song.current_song_time}

    def _setup(self, seats):
        song = self.song()
        did = []
        for seat in seats:       # all looked at before a track is made
            for key in ("name", "port", "channel"):
                if key not in seat: return {"ok": False, "why": "a seat needs \"%s\": %s" % (key, seat)}
        for seat in seats:
            t = self._find(seat)
            if t is None:
                t = song.create_midi_track(-1)
                t.name = seat["name"]
                did.append("made track %s" % seat["name"])
            if t.input_routing_type.display_name != seat["port"]:
                for kind in t.available_input_routing_types:
                    if kind.display_name == seat["port"]:
                        t.input_routing_type = kind
                        did.append("%s: input %s" % (seat["name"], seat["port"]))
                        break
                else:
                    did.append("%s: Live offers no MIDI input called %s" % (seat["name"], seat["port"]))
            wanted_channel = self._channel_name(seat["channel"])
            if t.input_routing_channel.display_name != wanted_channel:
                for ch in t.available_input_routing_channels:
                    if ch.display_name == wanted_channel:
                        t.input_routing_channel = ch
                        did.append("%s: %s" % (seat["name"], wanted_channel))
                        break
            if t.current_monitoring_state != 0:
                t.current_monitoring_state = 0
                did.append("%s: monitoring In" % seat["name"])
            if seat.get("instrument") and not len(t.devices):
                problem = self._load(t, seat["instrument"])
                did.append(problem or "%s: loaded %s" % (seat["name"], seat["instrument"]))
        answer = self._ready(seats)   # a freshly loaded instrument may show up only on the next look
        answer["did"] = did
        return answer

    YESNO = ("on", "off", "do", "loop", "metronome", "punch_in", "punch_out", "overdub", "reenable", "delete", "clear", "stop", "all", "fire", "replace", "over",
             "automation", "arrangement", "scroll", "step", "double", "crop", "offered", "only", "looping", "legato", "muted", "anyway", "each", "copy", "differs", "hold")

    def _wrong(self, q):
        """What is wrong with the form of a question, or None. Text like "off" counts as yes in Python: it becomes what it says, anything else is refused."""
        inner = q["set"] if isinstance(q.get("set"), dict) and q.get("ask") == "clipset" else {}
        for place in (q, inner):
            for key in self.YESNO:
                if (key, q.get("ask")) in (("fire", "scenes"), ("copy", "groove")): continue      # there it is a name
                if isinstance(place.get(key), str):
                    word = place[key].strip().lower()
                    if word in ("true", "on", "yes", "1"): place[key] = True
                    elif word in ("false", "off", "no", "0", ""): place[key] = False
                    else: return "%s is true or false, not %s" % (key, place[key])
        if q.get("slot") is not None and (not isinstance(q["slot"], (int, float)) or isinstance(q["slot"], bool) or int(q["slot"]) != q["slot"] or q["slot"] < 0): return "slot is a whole number, counted from 0"
        if q.get("slot") is not None and isinstance(q.get("track"), str):
            t = self._find({"name": q["track"]})
            if t is not None and q["slot"] >= len(t.clip_slots): return "%s has slots 0 to %d" % (t.name, len(t.clip_slots) - 1)
        if q.get("ask") in ("clip", "arrange") and q.get("notes"):
            if float(q["length"]) <= 0: return "length is a number of beats above 0"
            if any(float(n[2]) < 0 for n in q["notes"]): return "a note cannot last less than 0 beats: [pitch, start, duration, velocity]"
        return None

    ONE_STEP = ("clip", "arrange", "delete", "rename", "duplicate", "new", "yours", "clipset", "place", "edit", "clips", "unused", "sampler", "versions", "move_device", "groove", "pad_to_track", "split", "sidechain", "layers", "to_notes", "audio", "warp", "insert", "remove", "automate", "crossfade", "sound_copy", "compare", "scenes", "settings")

    def _one_step(self, q):
        """The answer, with everything it changed as one step of Live's undo. Left to itself Live takes a whole run of script changes, seconds apart, as a
        single step. Only for what edits tracks and clips: a knob turned while playing would fill the undo history."""
        if q.get("ask") not in self.ONE_STEP or (q["ask"] == "groove" and "copy" in q) or (q["ask"] == "scenes" and "song" not in q) or (q["ask"] == "yours" and "mark" not in q and "release" not in q): return self._answer(q)
        song = self.song(); due = getattr(self, "_playhead", None)      # due: an edit just before this one has yet to put it back
        was = None if song.is_playing else song.current_song_time if due is None else due
        song.begin_undo_step()
        try: return self._answer(q)
        finally:
            song.end_undo_step()
            if was is not None: self._stay(was)

    def _stay(self, was):
        """Live, when stopped, moves the playhead to the start of a clip that a script adds to the Arrangement, a moment after the answer. This puts it back,
        unless the playhead has been set or playing has started since."""
        self._playhead = was; self._stays = mine = getattr(self, "_stays", 0) + 1
        def back():
            if mine != self._stays: return      # a later edit puts it back
            song = self.song(); at = getattr(self, "_playhead", None)
            if at is not None and not song.is_playing and abs(song.current_song_time - at) > 0.0001: song.current_song_time = min(at, song.song_length)      # a deleted clip can have made the song shorter
            self.schedule_message(3, settled)      # Live moves it only after this: an edit right now must not take the old place for the one to go back to
        def settled():
            if mine == self._stays: self._playhead = None
        self.schedule_message(2, back)

    def _answer(self, q):
        ask = q.get("ask")
        wrong = self._wrong(q)
        if wrong: return {"ok": False, "why": wrong}
        theirs = self._hands_off(q)
        if theirs: return {"ok": False, "yours": True, "why": theirs}
        still = self._frozen(q)
        if still: return {"ok": False, "frozen": True, "why": still}
        if ask == "yours": return self._yours(q)   # the user's own tracks, marked " (yours)" in the track's name: lists them; mark=NAME, release=NAME; content=true|NAME adds all they hold.
            # Whatever would change a marked track is refused with "yours": true in the answer, unless the question says anyway=true
        if ask == "state": return self._state()   # tempo, playing, main volume, the set's name and file, and every track with devices, input, monitoring, mute, arm and meter
        if ask == "ready": return self._ready(q["seats"])   # how the set measures against a seat plan: seats=[...]. Changes nothing; used by live-ready
        if ask == "setup": return self._setup(q["seats"])   # makes the tracks of a seat plan and sets their input, channel, monitoring and instrument: seats=[...]; used by live-ready --fix and live-seats
        if ask == "clip":         # writes notes into a Session clip: track=NAME slot=0 length=BEATS notes=[[pitch, start, duration, velocity], ...]. delete=true empties the slot ("deleted" is false when it was empty), or
            # with at=BEAT removes the Arrangement clip that starts there
            t = self._find({"name": q["track"]})
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if q.get("delete") and "at" in q:     # an Arrangement clip, by the beat it starts at
                found = [c for c in t.arrangement_clips if abs(c.start_time - float(q["at"])) < 0.001]
                if len(found) != 1: return {"ok": False, "why": "%d clips start at beat %s" % (len(found), q["at"])}
                t.delete_clip(found[0])
                return {"ok": True}
            slot = t.clip_slots[int(q.get("slot", 0))]
            if q.get("delete"):                              # delete=true: only empty the slot
                had = slot.has_clip
                if had: slot.delete_clip()
                return {"ok": True, "deleted": had}
            import Live
            # Everything is read before the old clip goes: an ask with something missing changes nothing.
            length = float(q["length"]); notes = tuple(Live.Clip.MidiNoteSpecification(pitch=int(n[0]), start_time=float(n[1]), duration=float(n[2]), velocity=float(n[3]) if len(n) > 3 else 100.0) for n in q["notes"])
            if slot.has_clip: slot.delete_clip()
            slot.create_clip(length)
            slot.clip.add_new_notes(notes)
            if q.get("fire"): slot.fire()
            return {"ok": True}
        if ask == "dialog":    # what Live is asking, and (press=N) pressing its button number N, counted from 0
            app = self.application()
            if "press" in q and app.open_dialog_count:
                app.press_current_dialog_button(int(q["press"]))
            return {"ok": True, "open": app.open_dialog_count, "message": app.current_dialog_message, "buttons": app.current_dialog_button_count}
        if ask == "monitor":      # a track's monitoring: track=NAME state=In|Auto|Off (a track on In does not play its own clips)
            t = self._find({"name": q["track"]})
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if q["state"] not in ("In", "Auto", "Off"): return {"ok": False, "why": "state is In, Auto or Off"}
            t.current_monitoring_state = {"In": 0, "Auto": 1, "Off": 2}[q["state"]]
            return {"ok": True}
        if ask == "arrange":   # notes into the Arrangement: track=NAME start=BEAT length=BEATS notes=[[pitch, start, duration, velocity], ...]
            t = self._find({"name": q["track"]})
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            import Live
            if q.get("notes"):    # read before anything is removed: an ask with something missing changes nothing
                start = float(q.get("start", 0)); length = float(q["length"]); notes = tuple(Live.Clip.MidiNoteSpecification(pitch=int(n[0]), start_time=float(n[1]), duration=float(n[2]), velocity=float(n[3]) if len(n) > 3 else 100.0) for n in q["notes"])
            if q.get("replace"):
                for old_clip in list(t.arrangement_clips): t.delete_clip(old_clip)
                for slot in t.clip_slots:          # a Session clip would play instead of the Arrangement
                    if slot.has_clip: slot.delete_clip()
            if not q.get("notes"): return {"ok": True}
            clip = t.create_midi_clip(start, length)
            clip.add_new_notes(notes)
            return {"ok": True}
        if ask == "stage":     # for an export: a copy of a seat's track ("NAME ~export") that carries notes and knob moves in the Arrangement.
            # track=NAME length=BEATS notes=[[pitch, start, duration, velocity], ...] moves=[[beat, KNOB, value], ...]
            # The seat itself is left alone: Arrangement automation cannot be deleted by a script, but a track can.
            import Live
            song = self.song(); own = self._named(q["track"])
            if own is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            # Read before the copy is made: an ask with something missing leaves no half-made copy.
            float(q["length"]); [(int(n[0]), float(n[1]), float(n[2])) for n in q["notes"]]
            i = list(song.tracks).index(own); stood = dict((m[1], getattr(self._knob(song.tracks[i], m[1]), "value", None)) for m in q.get("moves", []))
            song.duplicate_track(i); t = song.tracks[i + 1]
            t.name = q["track"] + " ~export"; t.mute = False; t.current_monitoring_state = 1      # Auto: plays its clips, not the live notes
            for old_clip in list(t.arrangement_clips): t.delete_clip(old_clip)
            for slot in t.clip_slots:
                if slot.has_clip: slot.delete_clip()
            length = max(float(q["length"]), 1.0); slot = t.clip_slots[0]; slot.create_clip(length); clip = slot.clip
            clip.add_new_notes(tuple(Live.Clip.MidiNoteSpecification(pitch=int(n[0]), start_time=float(n[1]), duration=float(n[2]), velocity=float(n[3]) if len(n) > 3 else 100.0) for n in q.get("notes", [])))
            by_knob = {}; missing = []
            for beat, knob, value in sorted(q.get("moves", [])): by_knob.setdefault(knob, []).append((max(0.0, float(beat)), float(value)))
            for knob, steps in by_knob.items():
                p = self._knob(t, knob)
                if p is None: missing.append(knob); continue
                env = clip.automation_envelope(p) or clip.create_automation_envelope(p)
                if steps[0][0] > 0: steps.insert(0, (0.0, stood[knob]))      # until the first move: where the seat's knob stands (the copy's fader still read 0 dB here)
                for k, (beat, value) in enumerate(steps):
                    until = steps[k + 1][0] if k + 1 < len(steps) else length
                    if until > beat: env.insert_step(beat, until - beat, max(p.min, min(p.max, value)))
            t.duplicate_clip_to_arrangement(clip, 0.0); slot.delete_clip()
            return {"ok": True, "staged": t.name, "knobs_not_there": missing}
        if ask == "unstage":   # remove every "~export" copy again
            song = self.song(); gone = []
            for i in reversed(range(len(song.tracks))):
                if song.tracks[i].name.endswith(" ~export"): gone.append(song.tracks[i].name); song.delete_track(i)
            return {"ok": True, "removed": gone}
        if ask == "sound":     # put a sound from Live's browser on a track in place of its devices: track=NAME and name=TEXT [in=sounds|instruments|...] or path=[PLACE, FOLDER, ..., NAME]
            # [called=TEXT] what its device is called from then on [set={KNOB: 0..1}] its knobs, as shares of their way (a preset that a plug-in keeps in files of its own); the name comes
            # last, so a track whose device has it has the knobs too
            t = self._find({"name": q["track"]})
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            browser = self.application().browser
            if "path" in q:
                found = getattr(browser, q["path"][0], None)
                if q["path"][0] == "plugins" and len(q["path"]) > 1: found = self._plug_in(q["path"][1:])      # ["plugins", NAME]
                else:
                    for step in q["path"][1:]:
                        found = next((c for c in found.children if c.name == step), None) if found is not None else None
                if found is None or not found.is_loadable: return {"ok": False, "why": "Live's browser has nothing loadable at %s" % "/".join(q["path"])}
            else:
                own = next((c for name, c in self._own_sounds() if name == ("Instruments" if t.has_midi_input else "Audio Effects")), None)      # what was saved here goes first
                found = self._search(own, q["name"], 0, [0]) if own is not None and "in" not in q else None
                for place in ([q["in"]] if "in" in q else ["sounds", "instruments", "drums"]):
                    if found is not None: break
                    found = self._search(getattr(browser, place), q["name"], 0, [0])
                if found is None: return {"ok": False, "why": "Live's browser has no loadable %s" % q["name"]}
            plain = found.name.rsplit(".", 1)[0] if found.name.endswith((".adg", ".adv", ".amxd")) else found.name
            called = str(q.get("called") or plain)
            if len(t.devices) and t.devices[0].name == called: return {"ok": True, "loaded": called if "called" in q else found.name, "was_there": True}
            for i in reversed(range(len(t.devices))): t.delete_device(i)
            self.song().view.selected_track = t
            browser.load_item(found)
            if "called" in q or "set" in q: return self._dressed(t, called, dict(q.get("set") or {}))
            return {"ok": True, "loaded": found.name}
        if ask == "sound_copy":   # for the command save-sound: a track of its own with a copy of what track=NAME plays through, as one device called name=TEXT
            # (several are put into a rack), selected and shown. Answers "track", to be deleted afterwards, and "shown", what the window calls the device
            return self._sound_copy(q)
        if ask == "find":         # instruments, instrument presets and drum kits in the browser whose name holds every word: words=[...] [max=40]. Your own saved ones come first
            words = q.get("words", []); words = [w.lower() for w in (words.split() if isinstance(words, str) else words)]; out = []; seen = [0]; top = int(q.get("max", 40))
            def walk(item, path, depth):
                for c in item.children:
                    seen[0] += 1
                    if seen[0] > 60000 or len(out) >= top: return
                    if c.is_loadable and not c.name.lower().endswith((".wav", ".aif", ".aiff", ".flac", ".mp3", ".alc", ".mid", ".als")) and all(w in c.name.lower() for w in words):
                        out.append({"name": c.name.rsplit(".", 1)[0] if c.name.endswith((".adg", ".adv", ".amxd")) else c.name, "path": path + [c.name]})
                    if c.is_folder and depth < 5: walk(c, path + [c.name], depth + 1)
            browser = self.application().browser
            for name, item in self._own_sounds(): walk(item, ["user_library", "Presets", name], 0)
            for place in ("sounds", "instruments", "drums"): walk(getattr(browser, place), [place], 0)
            return {"ok": True, "sounds": out, "looked_at": seen[0], "more": len(out) >= top}
        if ask == "companion":    # a further track for a seat, for short notes or another sound, muted when made: seat=NAME name=NAME sound=TEXT [port=NAME channel=N]; used by live-
            # seats and render
            return self._companion(q)
        if ask == "automated":  # which knobs carry automation (written by recording with Automation Arm on); the script cannot delete it
            found = []
            for t in list(self.song().tracks) + [self.song().master_track]:
                params = [t.mixer_device.volume, t.mixer_device.panning] + ([t.mixer_device.track_activator] if hasattr(t.mixer_device, "track_activator") else [])
                for d in t.devices: params += list(d.parameters)
                names = [p.name for p in params if int(p.automation_state) != 0]
                names += ["Send " + r.name for r, p in zip(self.song().return_tracks, t.mixer_device.sends) if int(p.automation_state) != 0]
                if names: found.append([self._called(t), names])
            return {"ok": True, "automated": found, "automation_arm": bool(self.song().session_automation_record)}
        if ask == "hold": return self._hold(q)   # for a render: every control of track=NAME that has automation, also inside racks, stays at the value it has now: on=true. on=false gives all held
            # ones back to their automation. copy=true: on the track's "~export" copy instead, but=[KNOB, ...] left out. Without on: lists them for every track: [name, shown, 1 or (held already) 2]
        if ask == "knobs":        # several knobs in one message: set=[[TRACK, KNOB, VALUE], ...] (each on the track's first device, or "Track Volume")
            missing = []; left = []
            for track, name, value in q["set"]:
                t = self._named(track)
                if name == self.FADER and t is not None and self._is_yours(t) and not q.get("anyway"): left.append(track); continue
                p = self._knob(t, name) if t is not None else None
                if p is None: missing.append("%s/%s" % (track, name))
                else: self._turn(p, max(p.min, min(p.max, float(value))))
            return {"ok": not missing, "why": "no such knob: " + ", ".join(missing) if missing else "", **({"left_alone": left} if left else {})}
        if ask == "glide": return self._glide(q)      # knobs that turn along music another program plays, turned by this script about ten times a second: lines=[{track, device=N|NAME (0),
            # control, moves=[[from, to, VALUE, VALUE], ...]}] in seconds of the music, values as Live shows them or raw; outside its moves a knob stands where it stood. zero=the clock's
            # time (since 1970) of the music's second 0, from=second it begins at, round=[from, to] when it goes round, until=the clock's time at which it is over by itself. No lines: over,
            # and the knobs go back to where they stood. look=true changes nothing and says under "missing" what cannot be turned
        if ask == "meters":    # how loud each track is right now (0..1), by name
            return {"ok": True, "meters": {self._called(t): round(max(t.output_meter_left, t.output_meter_right), 3) if t.has_audio_output else 0.0 for t in self.song().tracks}}
        if ask == "levels": return self._levels(q)   # the highest level each track, return and Main has reached, in dB behind its fader: clear=true begins (again), play, then ask; off=true ends it, as
            # an hour does. "over" went above 0 dB: that distorts on Main only. The meters end at +6 dB. What still sounds when it begins is counted
        if ask == "remap":     # build the controller map again (after tracks or sounds changed) and say what the last map held
            self.request_rebuild_midi_map()
            return {"ok": True, "was_mapped": getattr(self, "_mapped", None)}
        if ask == "tie": return self._tie(q)   # knobs of one device turned by MIDI controllers at once, not at this script's ten times a second: track=NAME [device=N|NAME] knobs={CONTROLLER: KNOB, ...}
            # [channel=16] [fine=true]. off=true unties them. Answers where each knob stands (0..1, and as Live shows it) and which are tied by now
        if ask == "device":    # any device's knobs: track=NAME [device=N|NAME] -> all knobs; with set={KNOB: VALUE, ...} sets them first
            t = self._named(q["track"])       # (values are Live's own numbers between each knob's min and max; "shown" is what Live displays)
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            which = q.get("device", 0)
            d = next((x for i, x in enumerate(t.devices) if i == which or x.name == which), None)
            if d is None: return {"ok": False, "why": "no such device on %s: %s" % (t.name, [x.name for x in t.devices])}
            missing = []
            for name, value in q.get("set", {}).items():
                p = next((p for p in d.parameters if p.name == name), None)
                if p is None: missing.append(name)
                else: self._turn(p, max(p.min, min(p.max, float(value))))
            return {"ok": not missing, "why": "no knob called " + ", ".join(missing) if missing else "", "device": d.name,
                    "knobs": [[p.name, p.value, p.min, p.max, str(p)] for p in d.parameters]}
        if ask == "pan":       # a track's place between left (-1) and right (1): track=NAME [value=N]. left=N and right=N place each of its two channels by itself (Live's Split Stereo) until value is given again
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            m = t.mixer_device; sides = {"left": m.left_split_stereo, "right": m.right_split_stereo}
            if "value" in q and any(k in q for k in sides): return {"ok": False, "why": "value (the whole track) or left and right (each channel by itself), not both"}
            if any(not -1 <= float(q[k]) <= 1 for k in ("value", "left", "right") if k in q): return {"ok": False, "why": "pan goes from -1 (left) to 1 (right)"}
            if "value" in q:
                self._turn(m.panning, float(q["value"]))
                if int(m.panning_mode): m.panning_mode = 0      # else the track would go on using the other two
            if any(k in q for k in sides):
                for k in sides:
                    if k in q: self._turn(sides[k], float(q[k]))
                m.panning_mode = 1
            if int(m.panning_mode): return dict({"ok": True, "left": m.left_split_stereo.value, "right": m.right_split_stereo.value, "shown": "%s, %s" % (m.left_split_stereo, m.right_split_stereo)}, **self._over(m.left_split_stereo), **self._over(m.right_split_stereo))
            p = m.panning; return dict({"ok": True, "value": p.value, "shown": str(p)}, **self._over(p))
        if ask == "crossfade":   # Live's crossfader: lists its position (-1 all A, 0 both, 1 all B) and the tracks on each side. track=NAME (a return too) side="A"|"B"|"none"
            # puts a track on a side; position=N moves the crossfader. A track on no side is always heard
            song = self.song(); sides = ["A", "none", "B"]; every = list(song.tracks) + list(song.return_tracks); fader = song.master_track.mixer_device.crossfader
            if "position" in q and not -1 <= float(q["position"]) <= 1: return {"ok": False, "why": "position goes from -1 (all A) to 1 (all B)"}
            if "side" in q:
                t = self._named(q.get("track")) or next((x for x in song.return_tracks if x.name == q.get("track")), None)
                if t is None: return {"ok": False, "why": "no track called %s" % q.get("track")}
                if q["side"] not in sides: return {"ok": False, "why": "side is A, B or none"}
                if not t.has_audio_output: return {"ok": False, "why": "%s makes no sound yet: Live has no crossfade for it" % self._called(t)}
                t.mixer_device.crossfade_assign = sides.index(q["side"])
            if "position" in q: self._turn(fader, float(q["position"]))
            on = lambda i: [self._called(t) for t in every if t.has_audio_output and t.mixer_device.crossfade_assign == i]
            return dict({"ok": True, "position": round(fader.value, 3), "A": on(0), "B": on(2)}, **self._over(fader))
        if ask == "heard":     # the last style, knobs, macro, sound and mute asks that arrived: [[unix time, question, went well], ...]; clear=true empties the list
            log = list(getattr(self, "_heard", []))
            if q.get("clear"): self._heard = []
            return {"ok": True, "heard": log[-int(q.get("last", 400)):]}
        if ask == "mute":         # mutes or unmutes a track: track=NAME [on=true|false]; without on, reads
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if "on" in q: t.mute = bool(q["on"])
            return {"ok": True, "mute": bool(t.mute)}
        if ask == "style":     # which of a seat's tracks plays, and its style knob: seat=NAME position=N [knob=NAME, default Technique]
            # [track={name, sound, port, channel[, volume]}]: a second (third ...) track of the seat, named "SEAT something", made when first asked for.
            # ("short" is the older name of "track".) Every other track of the seat is muted; they all keep receiving the notes, so a held note goes on.
            seat = self._named(q["seat"])
            if seat is None: return {"ok": False, "why": "no track called %s" % q["seat"]}
            play = seat; beside = q.get("track") or q.get("short")
            if beside:
                made = self._companion(dict(beside, seat=q["seat"]))
                if not made.get("ready"): return dict(made, ready=False, why="the seat's other track was just made or changed; ask again")
                play = self._named(beside["name"])
            if not len(play.devices): return {"ok": False, "why": "no sound on %s" % play.name}
            knob = q.get("knob", "Technique")   # the Spitfire quartets call it Technique, Orchestral Brass "Articulation"
            p = next((p for p in play.devices[0].parameters if p.name == knob), None)
            if p is None: return {"ok": False, "why": "%s has no %s knob" % (play.devices[0].name, knob)}
            self._turn(p, max(p.min, min(p.max, float(q["position"]))))
            for t in self.song().tracks:
                if t.name.startswith(q["seat"] + " ") and not t.name.endswith(" ~export") and t.has_midi_input: t.mute = t is not play
            seat.mute = seat is not play
            return {"ok": True, "ready": True, "plays": play.name, "technique": p.value, "knob": knob}
        if ask == "browse":    # names under a browser place, to find what a pack calls its sounds: in=packs [path=["Orchestral Strings", ...]]
            item = getattr(self.application().browser, q.get("in", "packs"), None)
            if item is None: return {"ok": False, "why": "Live's browser has no place called %s" % q.get("in")}
            for step in q.get("path", []):
                item = next((c for c in item.children if c.name == step), None)
                if item is None: return {"ok": False, "why": "nothing called %s there" % step}
            return {"ok": True, "names": [c.name + ("/" if c.is_folder else "") for c in item.children][:400]}
        if ask == "delete":       # deletes a track: track=NAME (a return track too, by its full name, "C-NAME")
            t = self._named(q["track"])
            if t is not None: self.song().delete_track(list(self.song().tracks).index(t)); return {"ok": True}
            for i, t in enumerate(self.song().return_tracks):
                if t.name == q["track"]: self.song().delete_return_track(i); return {"ok": True}
            return {"ok": False, "why": "no track called %s" % q["track"]}
        if ask == "bus":       # one audio track NAME (default "Mix") that every seat plays into, itself playing to Main
            return self._bus(q.get("name", "Mix"), q["seats"], q.get("reverb"))
        if ask == "record":    # on=true: record what track "from" plays into track "into" (Arrangement, from beat "start"); on=false: stop and name the file
            return self._record(q)
        if ask == "macro":        # a knob of the track's first device (a rack's macro, e.g. "Technique", "Dynamics"): track=NAME [name=TEXT value=N]; without name, lists the knobs.
            # "Track Volume" is any track's own fader; variation=N recalls a rack's stored settings
            t = self._named(q["track"])
            if t is not None and q.get("name") == self.FADER:      # name="Track Volume": the track's fader, on any track
                p = self._knob(t, q["name"])
                if "value" in q: self._turn(p, max(p.min, min(p.max, float(q["value"]))))
                return dict({"ok": True, "value": p.value, "shown": str(p)}, **self._over(p))
            if t is None or not len(t.devices): return {"ok": False, "why": "no such track, or no device on it"}
            params = t.devices[0].parameters
            stored = getattr(t.devices[0], "variation_count", None)   # a rack's stored knob settings; Live's script gives them no names
            if "variation" in q:
                if stored is None or not 0 <= int(q["variation"]) < stored: return {"ok": False, "why": "%s has %s variations (0 up)" % (t.devices[0].name, stored or 0)}
                t.devices[0].selected_variation_index = int(q["variation"]); t.devices[0].recall_selected_variation()
            if "name" not in q: return {"ok": True, "knobs": [[p.name, p.value, p.min, p.max, str(p)] for p in params[1:17]], "variations": stored}
            p = next((p for p in params if p.name == q["name"]), None)
            if p is None: return {"ok": False, "why": "no knob called %s on %s" % (q["name"], t.devices[0].name)}
            if "value" in q: self._turn(p, max(p.min, min(p.max, float(q["value"]))))
            return dict({"ok": True, "value": p.value, "shown": str(p)}, **self._over(p))
        if ask == "volume":    # a track's fader: track=NAME [value=0..1]   (0.85 is 0 dB, 1.0 is +6 dB). "automated" in the answer: the fader has automation, and a value set here
            # holds over it until where with reenable=true
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            v = t.mixer_device.volume
            if "value" in q: self._turn(v, float(q["value"]))
            return dict({"ok": True, "value": v.value, "shown": str(v)}, **self._over(v))
        if ask == "main":      # Live's main volume: read it, or set it with volume=0..1 (0.85 is 0 dB, 0 is silence). cue=0..1 is the level of the metronome and of previews
            v = self.song().master_track.mixer_device.volume
            cue = self.song().master_track.mixer_device.cue_volume
            if "cue" in q and not 0 <= float(q["cue"]) <= 1: return {"ok": False, "why": "cue is 0 to 1"}
            if "volume" in q: self._turn(v, float(q["volume"]))
            if "cue" in q: self._turn(cue, float(q["cue"]))
            return {"ok": True, "volume": v.value, "shown": str(v), "cue": cue.value, "cue_shown": str(cue)}
        if ask == "version": return {"ok": True, "version": VERSION}   # the version of this script that is running
        if ask == "explore":   # for learning Live's interface only: runs Python given in "code" inside Live and answers repr(result).
            # Off unless the file below exists (make it by hand while exploring, remove it afterwards).
            import os
            if not os.path.exists(os.path.expanduser("~/Library/Application Support/AbleHands/ableton-explore")):
                return {"ok": False, "why": "exploring is off (no ableton-explore marker file)"}
            import Live
            space = {"self": self, "song": self.song(), "app": self.application(), "Live": Live, "result": None}
            exec(q["code"], space)
            return {"ok": True, "result": repr(space["result"])[:60000]}
        if ask in ("solo", "arm"):   # solo or record arm: track=NAME [on=true|false]; solo with only=true takes every other track's solo off
            every = list(self.song().tracks) + (list(self.song().return_tracks) if ask == "solo" else [])     # a solo on a return silences the tracks too
            t = self._named(q["track"]) or next((x for x in every if x.name == q["track"]), None)
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if ask == "arm" and not t.can_be_armed: return {"ok": False, "why": "%s cannot be armed" % t.name}
            if "on" in q:
                if ask == "solo" and q.get("only"):
                    for other in every:
                        if other != t and other.solo: other.solo = False
                setattr(t, ask, bool(q["on"]))
            return {"ok": True, ask: bool(getattr(t, ask)), "soloed": [self._called(x) for x in every if x.solo]}
        if ask == "where":        # the transport: playhead (beats), playing, loop, song length, last event, time signature, metronome, tempo, count-in. Sets what is given first: beat=N
            # (playhead) loop=true|false loop_start=BEATS loop_length=BEATS signature=[4, 4] metronome=true|false launch="1 bar" (Session launch grid, "none" to
            # "1/32") record_quantize="1/16" scale=["D", "Minor"] swing=0.3 punch_in= punch_out= overdub= (Arrangement MIDI overdub) reenable=true (automation that
            # was overridden by hand takes over again). The answer shows the playhead and loop as they were before this call: Live moves them after it returns, so
            # ask again to see the result
            song = self.song()
            if not isinstance(q.get("loop", True), (bool, int)): return {"ok": False, "why": "loop is true or false; loop_start and loop_length say where"}
            if "signature" in q:
                sig = q["signature"].split("/") if isinstance(q["signature"], str) else q["signature"]
                if len(sig) != 2 or int(sig[1]) not in (1, 2, 4, 8, 16) or not 1 <= int(sig[0]) <= 99: return {"ok": False, "why": "signature is two numbers like [3, 4]; the second is 1, 2, 4, 8 or 16"}
                q["signature"] = sig
            if "signature" in q: song.signature_numerator, song.signature_denominator = int(q["signature"][0]), int(q["signature"][1])
            if "loop_length" in q and float(q["loop_length"]) > 0:      # start before length could ask for a loop past the end Live allows: length first when it shrinks
                if float(q["loop_length"]) < song.loop_length: song.loop_length = float(q["loop_length"])
            if "loop_start" in q: song.loop_start = float(q["loop_start"])
            if "loop_length" in q: song.loop_length = float(q["loop_length"])
            if "loop" in q: song.loop = bool(q["loop"])
            if "metronome" in q: song.metronome = bool(q["metronome"])
            for key, attr in (("punch_in", "punch_in"), ("punch_out", "punch_out"), ("overdub", "arrangement_overdub")):
                if key in q: setattr(song, attr, bool(q[key]))
            if q.get("reenable"): song.re_enable_automation()
            if "beat" in q: song.current_song_time = float(q["beat"]); self._playhead = None
            if "beat" in q and not song.is_playing: song.start_time = float(q["beat"])   # so that play starts there
            launches = ["none", "8 bars", "4 bars", "2 bars", "1 bar", "1/2", "1/2T", "1/4", "1/4T", "1/8", "1/8T", "1/16", "1/16T", "1/32"]
            records = ["none", "1/4", "1/8", "1/8T", "1/8+1/8T", "1/16", "1/16T", "1/16+1/16T", "1/32"]
            keys = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
            if "launch" in q: song.clip_trigger_quantization = launches.index(q["launch"])
            if "record_quantize" in q: song.midi_recording_quantization = records.index(q["record_quantize"])
            if "scale" in q: song.root_note, song.scale_name = keys.index(q["scale"][0]), str(q["scale"][1])
            if "swing" in q: song.swing_amount = float(q["swing"])
            return {"ok": True, "beat": song.current_song_time, "playing": bool(song.is_playing), "loop": bool(song.loop),
                    "launch": launches[int(song.clip_trigger_quantization)], "record_quantize": records[int(song.midi_recording_quantization)],
                    "scale": [keys[int(song.root_note)], str(song.scale_name)], "swing": song.swing_amount,
                    "loop_start": song.loop_start, "loop_length": song.loop_length, "length": song.song_length,
                    "last_event": getattr(song, "last_event_time", None),
                    "signature": [song.signature_numerator, song.signature_denominator], "metronome": bool(song.metronome), "tempo": song.tempo, "tempo_automated": bool(int(song.master_track.mixer_device.song_tempo.automation_state)),
                    "punch_in": bool(song.punch_in), "punch_out": bool(song.punch_out), "overdub": bool(song.arrangement_overdub),
                    "count_in": int(song.count_in_duration), "automation_overridden": bool(song.re_enable_automation_enabled)}
        if ask in ("undo", "redo"):   # one step of Live's own undo history; without do=true only says whether there is one.
            # A step is what Live makes of it: several changes asked close together came back as one step (seen: two locators and a clip).
            song = self.song(); can = bool(song.can_undo if ask == "undo" else song.can_redo)
            if q.get("do") and can: (song.undo if ask == "undo" else song.redo)()
            return {"ok": True, "could": can, "did": bool(q.get("do") and can), "can_undo": bool(song.can_undo), "can_redo": bool(song.can_redo)}
        if ask == "capture":      # Live's Capture MIDI: the notes just played into armed or monitored tracks become a clip. Without do=true only says whether Live has any
            song = self.song(); can = bool(getattr(song, "can_capture_midi", False))
            if q.get("do") and can: song.capture_midi()
            return {"ok": True, "could": can, "did": bool(q.get("do") and can)}
        if ask == "marks":     # Arrangement locators: list them; add={"beat": N, "name": TEXT}; remove=NAME; go=NAME moves the playhead there
            song = self.song()
            def marks(): return sorted([[c.time, c.name] for c in song.cue_points])
            def at(beat): return [c for c in song.cue_points if abs(c.time - beat) < 0.001]
            if "add" in q or "remove" in q:
                # A locator is set or removed where the playhead is, and the playhead moves only after this call returns:
                # the steps are queued, one per tick (a tenth of a second). The answer says "queued"; ask marks again after half a second.
                if song.is_playing: return {"ok": False, "why": "stop first: a locator is set or removed where the playhead is"}
                if getattr(self, "_todo", None): return {"ok": False, "why": "still busy with the last locator; ask again in a moment"}
                due = getattr(self, "_playhead", None); was = song.current_song_time if due is None else due      # due: an edit just before this one has yet to put it back
                if "add" in q:
                    beat = float(q["add"]["beat"]); name = q["add"].get("name")
                    if beat < 0: return {"ok": False, "why": "a locator stands at beat 0 or later"}
                else:
                    found = [c for c in song.cue_points if c.name == q["remove"]]
                    if len(found) != 1: return {"ok": False, "why": "%d locators are called %s" % (len(found), q["remove"]), "marks": marks()}
                    beat = found[0].time; name = None
                def go(): song.current_song_time = beat
                def toggle():
                    if ("remove" in q) == bool(at(beat)): song.set_or_delete_cue()
                def finish():
                    if name is not None:
                        for c in at(beat): c.name = name
                    song.current_song_time = was
                self._todo = [go, toggle, finish]
                return {"ok": True, "queued": True, "marks": marks()}
            if "go" in q:
                found = [c for c in song.cue_points if c.name == q["go"]]
                if len(found) != 1: return {"ok": False, "why": "%d locators are called %s" % (len(found), q["go"]), "marks": marks()}
                found[0].jump()
            return {"ok": True, "marks": marks(), "beat": song.current_song_time}
        if ask == "zoom":         # the Arrangement's or Session's view: direction=up|down|left|right [steps=N] [view=Arranger] [scroll=true: move instead of zooming]. Live accepts it;
            # the effect has not been looked at
            view = self.application().view
            ways = ["up", "down", "left", "right"]
            if q.get("direction") not in ways: return {"ok": False, "why": "direction is up, down, left or right"}
            name = q.get("view", "Arranger")
            if name not in list(view.available_main_views()): return {"ok": False, "why": "no view called %s" % name}
            move = view.scroll_view if q.get("scroll") else view.zoom_view
            for _ in range(max(1, min(50, int(q.get("steps", 1))))): move(ways.index(q["direction"]), name, False)
            return {"ok": True}
        if ask == "show":         # what the window shows: track=NAME selects a track (with slot=N or at=BEAT also opens that clip in the clip editor);
            # view=Arranger|Session|Detail|Detail/Clip|Detail/DeviceChain|Browser shows a part, hide=NAME hides one, focus="Session" puts Live's keyboard there
            # (menu rows for a clip are greyed while it is elsewhere). Lists the views and which are showing. Does not bring Live forward
            song = self.song(); view = self.application().view
            if "track" in q:
                t = self._named(q["track"])
                if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
                song.view.selected_track = t
            clip = None
            if "slot" in q or "at" in q:
                if "track" not in q: return {"ok": False, "why": "a clip needs track="}
                if "slot" in q:
                    slot = t.clip_slots[int(q["slot"])]
                    clip = slot.clip if slot.has_clip else None
                else:
                    clip = next((c for c in t.arrangement_clips if abs(c.start_time - float(q["at"])) < 0.001), None)
                if clip is None: return {"ok": False, "why": "no clip there on %s" % t.name}
                song.view.detail_clip = clip
                view.show_view("Detail"); view.show_view("Detail/Clip")
            names = list(view.available_main_views())
            for key in ("view", "hide"):
                if key in q and q[key] not in names: return {"ok": False, "why": "no view called %s" % q[key], "views": names}
            if "view" in q: view.show_view(q["view"])
            if "hide" in q: view.hide_view(q["hide"])
            # focus=Session|Arranger|...: puts Live's keyboard there, which decides what its menu rows act on (greyed otherwise).
            # After a start the keyboard can be nowhere although Live says Session, and asking for Session then does
            # nothing: by way of the browser it lands. A hidden browser is hidden again.
            if "focus" in q:
                if q["focus"] not in names: return {"ok": False, "why": "no view called %s" % q["focus"], "views": names}
                if q["focus"] != "Browser":
                    shown = view.is_view_visible("Browser"); view.focus_view("Browser")
                    view.focus_view(q["focus"])
                    if not shown: view.hide_view("Browser")
                else: view.focus_view("Browser")
            return {"ok": True, "focused": q.get("focus"), "selected": song.view.selected_track.name, "clip": clip.name if clip is not None else None, "showing": [n for n in names if view.is_view_visible(n)], "views": names}
        if ask == "launch":       # Session clips: track=NAME slot=N starts that clip (it loops if the clip loops); stop=true stops the track's clip; all=true with stop stops every clip.
            # playing_slot in the answer: -2 stopped by a stop, -1 none
            song = self.song()
            if q.get("stop") and q.get("all"): song.stop_all_clips(); return {"ok": True}
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if q.get("stop"): t.stop_all_clips()
            elif "slot" in q:
                slot = t.clip_slots[int(q["slot"])]
                if not slot.has_clip: return {"ok": False, "why": "slot %d of %s holds no clip" % (int(q["slot"]), t.name)}
                slot.fire()
            return {"ok": True, "playing_slot": t.playing_slot_index, "fired_slot": t.fired_slot_index,
                    "clips": [i for i, s in enumerate(t.clip_slots) if s.has_clip]}
        if ask == "clipset":      # how a Session clip starts and looks: track=NAME [slot=N] set={color 0..69, launch_mode (Trigger, Gate, Toggle, Repeat), launch_quantization (Global,
            # None, "8 Bars" to "1/32"), legato, muted, looping, velocity_amount 0..1, groove: NAME from the groove pool}; checks all before changing any. Without
            # slot, only color, on the track. A groove can be changed, not removed; follow actions are not offered to scripts
            song = self.song()
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            modes = ["Trigger", "Gate", "Toggle", "Repeat"]
            quants = ["Global", "None", "8 Bars", "4 Bars", "2 Bars", "1 Bar", "1/2", "1/2T", "1/4", "1/4T", "1/8", "1/8T", "1/16", "1/16T", "1/32"]
            wanted = q.get("set") or {}; clip = None
            if "slot" in q:
                if not 0 <= int(q["slot"]) < len(t.clip_slots): return {"ok": False, "why": "%s has slots 0 to %d" % (t.name, len(t.clip_slots) - 1)}
                slot = t.clip_slots[int(q["slot"])]
                if not slot.has_clip: return {"ok": False, "why": "slot %d of %s holds no clip" % (int(q["slot"]), t.name)}
                clip = slot.clip
            known = ["color", "launch_mode", "launch_quantization", "legato", "muted", "looping", "velocity_amount", "groove"] if clip else ["color"]
            values = []          # everything is checked before anything is changed
            for key, value in wanted.items():
                if key not in known: return {"ok": False, "why": "%s is not one of %s" % (key, ", ".join(known))}
                if key == "color":
                    if not 0 <= int(value) <= 69: return {"ok": False, "why": "color takes 0 to 69"}
                    values.append(("color_index", int(value)))
                elif key in ("launch_mode", "launch_quantization"):
                    names = modes if key == "launch_mode" else quants
                    if value not in names: return {"ok": False, "why": "%s is one of %s" % (key, ", ".join(names))}
                    values.append((key, names.index(value)))
                elif key == "velocity_amount":
                    if not 0 <= float(value) <= 1: return {"ok": False, "why": "velocity_amount takes 0 to 1"}
                    values.append((key, float(value)))
                elif key == "groove":
                    pool = list(song.groove_pool.grooves); found = [g for g in pool if g.name == value]
                    if len(found) != 1: return {"ok": False, "why": "%d grooves in the pool are called %s" % (len(found), value), "grooves": [g.name for g in pool]}
                    values.append((key, found[0]))
                else: values.append((key, bool(value)))
            target = clip or t
            for key, value in values: setattr(target, key, value)
            answer = {"ok": True, "track": t.name, "color": target.color_index}
            if clip:
                answer.update({"clip": clip.name, "launch_mode": modes[clip.launch_mode], "launch_quantization": quants[clip.launch_quantization],
                               "legato": bool(clip.legato), "muted": bool(clip.muted), "looping": bool(clip.looping), "velocity_amount": round(clip.velocity_amount, 3),
                               "groove": clip.groove.name if clip.has_groove else None, "grooves": [g.name for g in song.groove_pool.grooves]})
            return answer
        if ask == "sends":        # a track's sends to the return tracks: track=NAME -> {return name: [value 0..1, what Live shows]}; set={RETURN NAME: VALUE} sets first (0.5 shows -20.0
            # dB)
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            names = [r.name for r in self.song().return_tracks]; sends = list(t.mixer_device.sends)
            for name, value in (q.get("set") or {}).items():      # all looked at before any is set
                if names.count(name) != 1: return {"ok": False, "why": "%d return tracks are called %s" % (names.count(name), name), "returns": names}
                if not 0 <= float(value) <= 1: return {"ok": False, "why": "a send goes from 0 to 1"}
            for name, value in (q.get("set") or {}).items(): self._turn(sends[names.index(name)], float(value))
            return {"ok": True, "sends": dict((names[i], [sends[i].value, str(sends[i])]) for i in range(min(len(names), len(sends))))}
        if ask == "bypass":       # switches a device on or off: track=NAME [device=N|NAME, default 0] [on=true|false] (on=false is bypassed). Lists the track's devices and which are on
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            which = q.get("device", 0); devices = list(t.devices)
            found = [d for i, d in enumerate(devices) if (i == which if isinstance(which, int) else d.name == which)]
            if len(found) != 1: return {"ok": False, "why": "%d devices match %r" % (len(found), which), "devices": [d.name for d in devices]}
            switch = found[0].parameters[0]           # every device's first knob is "Device On"
            if "on" in q: self._turn(switch, 1.0 if q["on"] else 0.0)
            return {"ok": True, "device": found[0].name, "on": bool(switch.value), "devices": [[d.name, bool(d.parameters[0].value)] for d in devices]}
        if ask == "compare":      # a device's two settings, Live's A/B: track=NAME (a return, or "Main") [device=N|NAME, default 0]. Says which one plays; use="A"|"B" changes over, copy=true writes
            # what plays into the other one as well (the start for a variant), differs=true lists the controls that differ, as Live shows them: [name, in A, in B]. Until something is written there the other
            # one is the device as it was loaded. Needs Live 12.3 and a device that has it
            song = self.song(); name = q["track"]
            t = song.master_track if name == "Main" else self._named(name) or next((r for r in song.return_tracks if r.name == name), None)
            if t is None: return {"ok": False, "why": "no track called %s" % name}
            which = q.get("device", 0); devices = list(t.devices)
            found = [d for i, d in enumerate(devices) if (i == which if isinstance(which, int) else d.name == which)]
            if len(found) != 1: return {"ok": False, "why": "%d devices match %r" % (len(found), which), "devices": [d.name for d in devices]}
            d = found[0]
            if not getattr(d, "can_compare_ab", False): return {"ok": False, "why": "%s has no A and B here" % d.name}
            if "use" in q and q["use"] not in ("A", "B"): return {"ok": False, "why": "use is A or B"}
            if "use" in q and d.is_using_compare_preset_b != (q["use"] == "B"): d.is_using_compare_preset_b = q["use"] == "B"
            if q.get("copy"): d.save_preset_to_compare_ab_slot()
            out = {"ok": True, "device": d.name, "using": "B" if d.is_using_compare_preset_b else "A"}
            if q.get("differs"):      # both are read within this one call, and the one that played plays on
                def shown(): return [(p.name, p.value, str(p)) for p in d.parameters]
                was = d.is_using_compare_preset_b; here = shown()
                try: d.is_using_compare_preset_b = not was; there = shown()
                finally: d.is_using_compare_preset_b = was
                a, b = (there, here) if was else (here, there)
                out["differs"] = [[x[0], x[2], y[2]] for x, y in zip(a, b) if abs(x[1] - y[1]) > 1e-6]
            return out
        if ask == "settings": return self._settings(q)   # what some of Live's own devices hold beside the controls that params lists: Hybrid Reverb's impulse responses, Wavetable's wavetables, Drift's
            # modulation sources and targets, Roar's routing, voices, bend ranges: track=NAME (a return, or "Main") [device=N|NAME] [match=TEXT]. Each with its value and, where it has some, its choices.
            # set={NAME: VALUE} sets them in the order given: a number, true or false, or the text of a choice. Undo takes it back; automation does not reach them
        if ask == "latency":      # which devices delay their track, in ms, the slowest track first. Live makes every other track wait for the slowest
            song = self.song(); out = []
            for t in list(song.tracks) + list(song.return_tracks) + [song.master_track]:
                slow = [[d.name, round(d.latency_in_ms, 2)] for d in t.devices if getattr(d, "latency_in_ms", 0) > 0.005]
                if slow: out.append({"track": "Main" if t == song.master_track else self._called(t), "ms": round(sum(x[1] for x in slow), 2), "devices": slow})
            return {"ok": True, "tracks": sorted(out, key=lambda x: -x["ms"])}
        if ask == "presets":      # the presets a plug-in offers to Live itself (many keep theirs in their own window and offer one or none): track=NAME [device=N|NAME] [select=N|NAME]
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            which = q.get("device", 0); found = [d for i, d in enumerate(t.devices) if (i == which if isinstance(which, int) else d.name == which)]
            if len(found) != 1: return {"ok": False, "why": "%d devices match %r" % (len(found), which)}
            d = found[0]
            if not hasattr(d, "presets"): return {"ok": False, "why": "%s is not a plug-in" % d.name}
            names = [str(n) for n in d.presets]
            if "select" in q:
                at = [i for i, n in enumerate(names) if (i == q["select"] if isinstance(q["select"], int) else n == q["select"])]
                if len(at) != 1: return {"ok": False, "why": "%d presets match %r" % (len(at), q["select"])}
                d.selected_preset_index = at[0]
            return {"ok": True, "device": d.name, "presets": names, "selected": int(d.selected_preset_index)}
        if ask == "params":       # any control of any device, with value, range, what Live shows and any choices: track=NAME (a return, or "Main") [device=N|NAME] [match=TEXT]
            # [set={NAME: VALUE}, raw] [to={NAME: "2.5 s"}, as Live shows it]. default=[NAMES]|true puts those controls, or all of the device's, back to their own default (what a
            # double click does; a new device can start elsewhere) and lists what changed: [name, was, is]. Switches and lists have no default and stay, as does what a macro holds
            song = self.song(); name = q["track"]
            t = song.master_track if name == "Main" else self._named(name) or next((r for r in song.return_tracks if r.name == name), None)
            if t is None: return {"ok": False, "why": "no track called %s" % name}
            which = q.get("device", 0); devices = list(t.devices)
            found = [d for i, d in enumerate(devices) if (i == which if isinstance(which, int) else d.name == which)]
            if len(found) != 1: return {"ok": False, "why": "%d devices match %r" % (len(found), which), "devices": [d.name for d in devices]}
            controls = list(found[0].parameters); changes = []; named = self._told_apart(controls)
            for how in ("set", "to"):               # check every name and value before changing anything
                for key, value in q.get(how, {}).items():
                    hit = [p for n, p in named if n == key]
                    if len(hit) != 1: return {"ok": False, "why": "%d controls of %s are called %s" % (len(hit), found[0].name, key)}
                    p = hit[0]; words = self._steps(found[0], key, p) if how == "to" else []
                    if not p.is_enabled: return {"ok": False, "why": "%s cannot be set now (held by a macro or a mapping)" % key}
                    if p.is_quantized and isinstance(value, str):
                        items = [str(i) for i in p.value_items]
                        if value not in items: return {"ok": False, "why": "%s is one of %s" % (key, ", ".join(items))}
                        value = p.min + items.index(value)
                    elif words:
                        value = next((v for w, v in words if w.lower() == str(value).strip().lower()), None)
                        if value is None: return {"ok": False, "why": "%s is one of %s" % (key, ", ".join(w for w, _ in words))}
                    elif how == "to":
                        value, why = self._to_shown(p, value)
                        if why: return {"ok": False, "why": why}
                    elif not p.min <= float(value) <= p.max:
                        return {"ok": False, "why": "%s takes %s to %s" % (key, p.min, p.max)}
                    changes.append((key, p, float(value)))
            if "default" in q:      # back to what each control has as its own default
                if changes: return {"ok": False, "why": "default goes alone, without set or to"}
                return self._defaults(found[0], controls, q["default"])
            for _, p, value in changes: self._turn(p, value)
            def describe(n, p):
                d = {"name": n, "value": round(p.value, 4), "min": p.min, "max": p.max, "shown": p.str_for_value(p.value)}
                words = [w for w, _ in self._steps(found[0], n, p)]
                if p.is_quantized or words: d["choices"] = [str(i) for i in p.value_items] if p.is_quantized else words
                return d
            wanted = [(n, p) for n, p, _ in changes] if changes else [(n, p) for n, p in named if q.get("match", "").lower() in n.lower()]
            return {"ok": True, "device": found[0].name, "devices": [d.name for d in devices], "controls": [describe(n, p) for n, p in wanted]}
        if ask == "automate":     # a control's changes over a Session clip: track=NAME slot=N [device=N|NAME|"mixer", the default: Volume, Pan, a return's name for its send]
            # control=NAME points=[[beat, value or "-24 dB"], ...] (ramps; step=true holds each until the next); clear=true removes; at=[beats] reads
            # arrangement=true instead of slot=: the same over the Arrangement, points at the song's beats, clips there or not; until=BEAT holds the last value that far.
            # a value "now" is where the control stands at present. now=true: what the control stands at under the playhead
            if q.get("arrangement"): return self._along(q)
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            slot = int(q.get("slot", 0))
            if not 0 <= slot < len(t.clip_slots) or not t.clip_slots[slot].has_clip: return {"ok": False, "why": "no Session clip in slot %d (arrangement=true is for the Arrangement)" % slot}
            c = t.clip_slots[slot].clip; key = q.get("control", ""); p, wrong = self._control(t, q)
            if p is None: return wrong
            if q.get("clear"):
                c.clear_envelope(p); return {"ok": True, "cleared": key}
            points = []
            for beat, value in q.get("points", []):
                if isinstance(value, str):
                    value, why = self._to_shown(p, value)
                    if why: return {"ok": False, "why": why}
                elif not p.min <= value <= p.max: return {"ok": False, "why": "%s takes %s to %s" % (key, p.min, p.max)}
                points.append((float(beat), float(value)))
            points.sort()
            envelope = c.automation_envelope(p)
            if points:
                if envelope is None: envelope = c.create_automation_envelope(p)
                if q.get("step"):
                    ends = [b for b, _ in points[1:]] + [max(c.length, points[-1][0])]
                    for (beat, value), end in zip(points, ends): envelope.insert_step(beat, end - beat, value)
                else:
                    import Live
                    envelope.delete_events_in_range(points[0][0], points[-1][0] + 0.001)
                    for beat, value in points: envelope.create_event(Live.Envelope.EnvelopeEvent(beat, value))
            if envelope is None: return {"ok": True, "control": key, "automated": False}
            def shown(beat):
                v = envelope.value_at_time(float(beat)); return [beat, round(v, 4), p.str_for_value(v)]
            return {"ok": True, "control": key, "automated": True, "values": [shown(b) for b in q.get("at", [b for b, _ in points] or [0])]}
        if ask == "place":        # a Session clip copied into the Arrangement, end to end: track=NAME [slot=0] at=BEAT [times=1]. Refused over clips already there unless over=true, and
            # for a clip with automation unless automation=true
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            slot = int(q.get("slot", 0))
            if not 0 <= slot < len(t.clip_slots) or not t.clip_slots[slot].has_clip: return {"ok": False, "why": "no Session clip in slot %d" % slot}
            c = t.clip_slots[slot].clip
            step = c.loop_end - c.loop_start if c.looping else c.end_marker - c.start_marker
            if c.has_envelopes and not q.get("automation"):
                return {"ok": False, "why": "this clip changes controls over time, and in the Arrangement that stays on the track after the copy is deleted; give automation=true"}
            at = float(q["at"]); times = int(q.get("times", 1)); end = at + step * times
            if times < 1: return {"ok": False, "why": "times is 1 or more"}
            if not q.get("over") and any(x.start_time < end and x.end_time > at for x in t.arrangement_clips):
                return {"ok": False, "why": "%s already has Arrangement clips between beats %g and %g; give over=true" % (t.name, at, end)}
            for i in range(times): t.duplicate_clip_to_arrangement(c, at + i * step)
            return {"ok": True, "from": at, "to": end, "clips": [[x.start_time, x.end_time] for x in t.arrangement_clips]}
        if ask == "clips": return self._clips(q)   # the Arrangement's clips of a track: track=NAME lists them. act=new from=BEAT to=BEAT [name=] makes an empty MIDI clip; act=delete at=BEAT; act=move|copy at=BEAT to=BEAT [to_track=NAME] [times=N, copy] [over=true];
            # act=split at=BEAT beat=BEAT; act=trim at=BEAT from=BEAT to=BEAT keeps only that; act=join from=BEAT to=BEAT makes one clip of the MIDI clips there; act=unloop at=BEAT writes the repeats of a MIDI clip out into one clip; act=mute at=BEAT [on=true|false];
            # act=stretch at=BEAT long=BEATS [over=true] makes a MIDI clip that long, its notes in proportion; act=copy_notes from=BEAT to=BEAT at=BEAT [to_track=NAME] [times=N] [name=TEXT]
            # copies the notes that start there into the clip that lies at the new place, or into a new one
            # act=set at=BEAT set={name, color 0..69, groove (one of the pool, cannot be taken off), and for a recording gain (dB), transpose (semitones), detune (cents), warp_mode}; without set, says how they are (a recording also
            # with its file and places: [beat, second in the file]); act=keep at=BEAT parts=[[from, to], ...] leaves only these parts of a clip, each at its place;
            # act=refile at=BEAT path=/full/path gives "slot" or "copy_at"; a moment later act=refile at=BEAT with that slot= or copy_at= lets a recording's clip play that other file, just as long, with all its
            # settings and warp markers (clip-audio fade uses it). long=BEATS in both questions, path or not, makes it that long, at the same pitch (clip-audio stretch)
        if ask == "unused": return self._unused(q)   # tracks without any clip: lists them; delete=[NAMES] deletes those of them, and refuses a track that holds a clip
        if ask == "warp":         # pins a recording to the grid: track=NAME [slot=0] points=[[seconds in the file, beat], ...]; without points, reads. The clip then starts at the first
            # beat, unlooped
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            slot = int(q.get("slot", 0))
            if not 0 <= slot < len(t.clip_slots) or not t.clip_slots[slot].has_clip or not t.clip_slots[slot].clip.is_audio_clip:
                return {"ok": False, "why": "no audio clip in slot %d" % slot}
            c = t.clip_slots[slot].clip
            length = c.sample_length / float(c.sample_rate)
            def real(): return [(m.sample_time, m.beat_time) for m in c.warp_markers][:-1]     # the last one only carries the tempo after
            def shown():
                return {"ok": True, "warping": bool(c.warping), "seconds": round(length, 3), "from_beat": c.loop_start, "to_beat": c.loop_end,
                        "points": [[round(a, 4), round(b, 4)] for a, b in real()]}
            points = [(float(a), float(b)) for a, b in q.get("points", [])]
            if not points: return shown()
            if len(points) < 2 or any(y[0] <= x[0] or y[1] <= x[1] for x, y in zip(points, points[1:])):
                return {"ok": False, "why": "give two points or more, seconds and beats both rising"}
            if points[0][0] < 0 or points[-1][0] > length: return {"ok": False, "why": "the file is %.3f s long" % length}
            for (a, b), (x, y) in zip(points, points[1:]):
                bpm = (y - b) / (x - a) * 60.0
                if not 20 <= bpm <= 999: return {"ok": False, "why": "between %g and %g s that is %.0f beats a minute; Live warps from 20 to 999" % (a, x, bpm)}
            import Live
            c.warping = True
            def add(a, b): c.add_warp_marker(Live.Clip.WarpMarker(a, b))
            # Live refuses a marker out of order with its neighbours and always keeps one. So: take all old ones but one
            # away, slide that one (at 120 beats a minute) to where the first new one can stand beside it, then drop it.
            for _ in range(len(real())):
                if len(real()) > 1: c.remove_warp_marker(real()[0][1])
            if len(real()) != 1: return dict(shown(), ok=False, why="Live would not give up its old markers")
            (ks, kb), (a, b) = real()[0], points[0]
            if abs(ks - a) < 0.05:                     # too near the first new one to stand beside it: stand a helper a second off
                off = 1.0 if ks + 1.0 <= length else -1.0
                add(ks + off, kb + 2.0 * off); c.remove_warp_marker(kb); ks, kb = real()[0]
            aside = b + 2.0 * (ks - a)
            if abs(aside - kb) > 1e-6: c.move_warp_marker(kb, aside - kb)
            add(a, b); c.remove_warp_marker(aside)
            for a, b in points[1:]: add(a, b)
            got = real()
            if len(got) != len(points) or any(abs(g[0] - a) > 1e-3 or abs(g[1] - b) > 1e-3 for g, (a, b) in zip(got, points)):
                return dict(shown(), ok=False, why="Live kept other markers than the ones asked for")
            (a, b), (x, y) = points[-2], points[-1]
            end = y + (length - x) * (y - b) / (x - a)
            c.looping = False
            first = points[0][1]                        # without a loop, the loop's ends are the clip's own
            if end > c.loop_start: c.loop_end = end; c.loop_start = first
            else: c.loop_start = first; c.loop_end = end
            c.end_marker = max(end, c.start_marker + 0.001); c.start_marker = first; c.end_marker = end
            return shown()
        if ask == "rename":       # renames a track: track=NAME to=NEW NAME; refused when a track of the new name exists
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if not str(q["to"]).strip(): return {"ok": False, "why": "to is the new name"}
            if self._named(q["to"]) is not None: return {"ok": False, "why": "a track called %s is already there" % q["to"]}
            t.name = q["to"]; return {"ok": True, "name": t.name}
        if ask == "groups": return self._groups(q)   # groups of tracks: which there are, what is in them, folded or not, and which tracks are selected.
            # track=GROUP fold=true|false folds one. group-tracks makes one and takes one apart: Live gives its script no call for that
        if ask == "duplicate": # track=NAME [name=NEW NAME]: a copy right after it, with its devices, clips and settings
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if t.is_foldable: return {"ok": False, "why": "%s is a group: a copy would hold a second track of every name in it. Copy its tracks one by one" % t.name}
            tracks = list(self.song().tracks); i = tracks.index(t)
            self.song().duplicate_track(i)
            copy = self.song().tracks[i + 1]
            if q.get("name"): copy.name = q["name"]
            return {"ok": True, "name": copy.name, "tracks": len(self.song().tracks)}
        if ask == "scenes":    # Session scenes (rows): list them; add=NAME makes one at the end; fire=NAME|N starts every clip of a row; remove=NAME|N deletes one; keep=NAME makes a new scene of the clips that are playing now.
            # song=[[NAME|N, TIMES], ...] at=BEAT copies scenes one after the other into the Arrangement: each lasts as long as its longest clip, shorter clips are repeated to its end. Refused over clips
            # already there, and for clips with automation unless automation=true ("sections" says where each scene stands)
            song = self.song()
            def pick(which):
                rows = [i for i, sc in enumerate(song.scenes) if (i == which if isinstance(which, int) else sc.name == which)]
                return rows[0] if len(rows) == 1 else None
            # scene=NAME|N with tempo=BPM|false and signature=[3, 4]|false: what the song changes to when that scene starts ("changes" lists them)
            if "song" in q: return self._scenes_song(q, pick)
            if "scene" in q:
                i = pick(q["scene"])
                if i is None: return {"ok": False, "why": "no single scene %r" % (q["scene"],), "scenes": [sc.name for sc in song.scenes]}
                sc = song.scenes[i]; tempo, meter = q.get("tempo"), q.get("signature")
                if tempo and not 20 <= float(tempo) <= 999: return {"ok": False, "why": "a tempo is 20 to 999"}
                if meter and (len(meter) != 2 or not 1 <= int(meter[0]) <= 99 or int(meter[1]) not in (1, 2, 4, 8, 16)): return {"ok": False, "why": "a signature is like [3, 4]"}
                if tempo is not None:
                    sc.tempo_enabled = bool(tempo)
                    if tempo: sc.tempo = float(tempo)
                if meter is not None:
                    sc.time_signature_enabled = bool(meter)
                    if meter: sc.time_signature_numerator, sc.time_signature_denominator = int(meter[0]), int(meter[1])
            if "add" in q:
                sc = song.create_scene(-1); sc.name = q["add"]
            if "keep" in q:   # Live puts the new scene under the selected one and copies every playing clip into it
                before = list(song.scenes)
                song.capture_and_insert_scene()
                new = next((sc for sc in song.scenes if sc not in before), None)
                if new is None: return {"ok": False, "why": "Live made no scene"}
                new.name = q["keep"]
            for key in ("fire", "remove"):
                if key in q:
                    i = pick(q[key])
                    if i is None: return {"ok": False, "why": "no single scene %r" % (q[key],), "scenes": [sc.name for sc in song.scenes]}
                    if key == "fire": song.scenes[i].fire()
                    elif len(song.scenes) < 2: return {"ok": False, "why": "Live keeps at least one scene"}
                    else: song.delete_scene(i)
            changes = [dict({"scene": sc.name or i}, **({"tempo": sc.tempo} if sc.tempo_enabled else {}), **({"signature": [sc.time_signature_numerator, sc.time_signature_denominator]} if sc.time_signature_enabled else {}))
                       for i, sc in enumerate(song.scenes) if getattr(sc, "tempo_enabled", False) or getattr(sc, "time_signature_enabled", False)]
            return {"ok": True, "scenes": [[sc.name, sum(1 for slot in sc.clip_slots if slot.has_clip)] for sc in song.scenes], **({"changes": changes} if changes else {})}
        if ask == "new":          # a new track at the end: kind=midi|audio|return [name=TEXT]. Live puts a letter before a return's name ("C-NAME"). Seats are made by setup
            song = self.song(); kind = q.get("kind", "midi")
            if q.get("name") and self._named(q["name"]) is not None: return {"ok": False, "why": "a track called %s is already there" % q["name"]}
            if kind == "midi": t = song.create_midi_track(-1)
            elif kind == "audio": t = song.create_audio_track(-1)
            elif kind == "return": t = song.create_return_track()
            else: return {"ok": False, "why": "kind is midi, audio or return"}
            if q.get("name"): t.name = q["name"]
            return {"ok": True, "name": t.name, "tracks": len(song.tracks), "returns": [r.name for r in song.return_tracks]}
        if ask == "groove": return self._groove(q)   # the set's groove pool: says its grooves, their settings, the set's groove amount (0 to 131 %) and which clips carry which.
            # amount=PERCENT for the whole set; find=TEXT lists the grooves of Live's library; load=NAME puts one of them into the pool; name=NAME with set={timing, random,
            # quantize (0 to 100), velocity (-100 to 100), base ("1/4", "1/8", "1/8T", "1/16", "1/16T", "1/32")} changes one in the pool, to=NEW NAME
            # renames it; extract-groove makes one from a clip. A clip gets one by clips act=set or
            # clipset. A script cannot take a groove out of the pool
        if ask == "frozen": return {"ok": True, "frozen": [self._called(t) for t in self.song().tracks if t.is_frozen],      # which tracks are frozen, and which cannot be (monitoring In,
                                    "cannot": [self._called(t) for t in self.song().tracks if not t.is_frozen and not t.can_be_frozen]}      # or a group). freeze-track does the freezing
        if ask == "layers": return self._layers(q)   # several instruments on one track, all played by its notes: track=NAME lists them. add=OTHER TRACK [name=TEXT] moves that track's sound
            # and effects in as a new layer (its notes stay behind, silent); out=N|NAME name=NEW TRACK takes a layer out onto a track of its own; layer=N|NAME
            # set={volume "-6 dB", pan -1..1, mute, solo, name} changes one. A rack called "Layers" holds them; effects after it work on all of them
        if ask == "sidechain": return self._sidechain(q)   # what a Compressor listens to: track=NAME [device=N|NAME]. from=NAME takes another track, a return or Main; channel=NAME (in a
            # second question, once the source is set) its place there: "Pre FX", "Post FX", "Post Mixer", or one pad of a Drum Rack ("Kit | Kick | Post FX"); on=true|false;
            # offered=true lists both. The other devices with a side chain can only be switched on (params, "S/C On"), not pointed at a source
        if ask == "pad_to_track": return self._pad_to_track(q)   # one pad of a Drum Rack onto a MIDI track of its own, with its sound and its notes in the Arrangement: track=NAME
            # note=N name=NAME. The rack keeps the pad, now without notes there; Session clips stay as they are
        if ask == "rack": return self._rack(q)   # a rack's macros and their stored variations: track=NAME (a return, or "Main") [device=N|NAME]. macros=N shows 1, 2, 4, 6 ... or 16 of them (a hidden one keeps its
            # value and what it moves). store=true keeps the macros that move something, as they stand now, as a new variation; recall=N, delete=N; update=N puts them in place of variation N, which then
            # stands last ("variation"). Counted from 0. A script can neither read nor give the names Live shows for them, nor say what a macro moves
        if ask == "pad": return self._pad(q)   # the pads of a Drum Rack: track=NAME lists them. note=N with copy_to=N (sound, effects and choke group), empty=true, or key=N (another note plays it);
            # over=true replaces what the other pad has. Notes in clips stay where they are: "notes_without_sound" counts those on a pad that no longer has one
        if ask == "split": return self._split(q)   # some of a MIDI track's notes onto a track of their own with the same sound: track=NAME name=NEW TRACK and low=N, high=N or
            # both (note numbers, 60 is C3; both are included). each=true makes a track for every note in use instead, or for every pad of a drum kit (max=16 tracks),
            # called NAME and the note. All clips are split, also in Session. The new tracks have no MIDI input, so nothing played live sounds twice.
            # Taking it back takes undo_steps undos
        if ask == "versions": return self._versions(q)   # several versions of a MIDI track's part, kept on Live's take lanes, which make no sound: track=NAME lists them, and
            # says which one the track plays now. keep=NAME puts what the track has in the Arrangement on a new lane of that name; use=NAME puts a kept version back on the
            # track. What the track plays must be kept before another version replaces it; drop=true lets it go. A script cannot delete a lane: do that in Live
        if ask == "move_device":   # a device to another place, with its settings: track=NAME device=N|NAME [to_track=NAME] [at=N, 0 is first; without it the last place].
            # copy=true leaves the device where it is and brings a copy (within one track: right behind it, unless at says otherwise)
            t = self._named(q["track"]); target = self._named(q["to_track"]) if q.get("to_track") else t
            if t is None or target is None: return {"ok": False, "why": "no track called %s" % (q["track"] if t is None else q["to_track"])}
            names = [d.name for d in t.devices]; which = q["device"]; found = [i for i, n in enumerate(names) if (i == which if isinstance(which, int) else n == which)]
            if len(found) != 1: return {"ok": False, "why": "%d devices match %r" % (len(found), which), "devices": names}
            d = t.devices[found[0]]; copy = bool(q.get("copy")); other = [x for x in target.devices if copy or x != d]
            if d.type == 1 and target != t:
                if not target.has_midi_input: return {"ok": False, "why": "%s is an instrument, and %s takes no notes" % (d.name, self._called(target))}
                if any(x.type == 1 for x in other): return {"ok": False, "why": "%s already has an instrument" % self._called(target)}
            if d.type == 4 and not target.has_midi_input: return {"ok": False, "why": "%s works on notes, and %s takes none" % (d.name, self._called(target))}
            if copy and target == t and d.type == 1: return {"ok": False, "why": "%s is an instrument, and a track has only one: layers puts several together" % d.name}
            at = int(q.get("at", found[0] + 1 if copy and target == t else len(other)))
            if not 0 <= at <= len(other): return {"ok": False, "why": "at is 0 to %d" % len(other)}
            twin = None
            if copy and d.type == 1:      # Live copies no instrument by itself, only with its track: that copy goes again
                song = self.song(); song.duplicate_track(next(i for i, x in enumerate(song.tracks) if x == t)); twin = song.tracks[next(i for i, x in enumerate(song.tracks) if x == t) + 1]
                d = twin.devices[found[0]]
            elif copy:
                before = list(t.devices); t.duplicate_device(found[0]); new = [(i, x) for i, x in enumerate(t.devices) if x not in before]
                if len(new) != 1: return {"ok": False, "why": "Live made %d copies of %s" % (len(new), d.name), "devices": [x.name for x in t.devices]}
                found, d = [new[0][0]], new[0][1]
            try: self.song().move_device(d, target, at + (1 if target == t and at > found[0] else 0))
            finally:
                if twin is not None: song.delete_track(next(i for i, x in enumerate(song.tracks) if x == twin))
            r = {"ok": True, "devices": [x.name for x in t.devices]}
            return r if target == t else dict(r, to_devices=[x.name for x in target.devices])
        if ask == "sampler": return self._sampler(q)   # a recording to be played by notes, in Live's Simpler: track=NAME path=/full/path. A new track of that name is made;
            # a MIDI track without a sound, or with a Simpler, is used as it is. slices="attacks" [sensitivity=0..1] | N (equal parts) | [SECONDS, ...] (cuts there): one note per
            # slice from 36 up. Without slices the whole recording, as it is on note 60, higher and lower on others. Then track=NAME pads=true, without path, puts each slice
            # on a pad of its own, with its own devices. Answers slices [[note, from second, to second]]. Without path: how the track's Simpler is set.
            # Also without path: move=[[NOTE, SECOND], ...] and remove=[NOTE, ...] change the slices on those notes (told as they were before; the notes above a removed one shift down);
            # reset=true takes such changes back, of slices found by attacks or in equal parts
        if ask == "to_notes":      # Live's own conversion of a recording into notes, on a new track: track=NAME slot=N (Session) or at=BEAT (Arrangement) kind=melody|harmony|drums.
            # Live goes on working after the answer: the new track comes first, then its clip
            import Live
            t = self._named(q["track"]); kinds = {"melody": "melody_to_midi", "harmony": "harmony_to_midi", "drums": "drums_to_midi"}
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if q.get("kind", "melody") not in kinds: return {"ok": False, "why": "kind is melody, harmony or drums"}
            found = [s.clip for i, s in enumerate(t.clip_slots) if s.has_clip and i == q.get("slot")] + [c for c in t.arrangement_clips if "at" in q and abs(c.start_time - float(q["at"])) < 0.001]
            if len(found) != 1 or found[0].is_midi_clip: return {"ok": False, "why": "no recording there"}
            if not Live.Conversions.is_convertible_to_midi(self.song(), found[0]): return {"ok": False, "why": "Live cannot turn this recording into notes"}
            Live.Conversions.audio_to_midi_clip(self.song(), found[0], getattr(Live.Conversions.AudioToMidiType, kinds[q.get("kind", "melody")]))
            return {"ok": True}
        if ask in ("notes", "edit"):   # the MIDI clips of a track: track=NAME. Each clip is named by where it is: slot=N (Session) or at=BEAT (Arrangement).
            # notes: lists the clips with their notes [[pitch, start, length, velocity]] (beats inside the clip); give slot= or at= for just one. chance lists notes that play only sometimes, vary those whose velocity changes from one time to the next.
            # edit (one clip, slot= or at=): transpose=SEMITONES, quantize=GRID_IN_BEATS [amount=0..1], velocity=FACTOR or louder=NUMBER (added, may be below 0), shift=BEATS (all notes later, or earlier below 0), name=TEXT, loop=[start, end], double=true (the loop twice as long, its notes repeated), crop=true (cut to the loop, after loop=).
            # Also fix=VELOCITY (one for all), ramp=[FIRST, LAST] (velocities in a line from from= to to=), spread=FACTOR (velocities further from 64, or closer below 1), limit=VELOCITY (none louder), swing=PERCENT with quantize
            # (every second place of the grid that far between its neighbors: 50 straight, 67 triplets), length=FACTOR or "legato" (up to the next note), flip=PITCH (upside down around it), reverse=true
            # (back to front), humanize={time: BEATS, velocity: NUMBER, length: 0..0.9, seed: N} (each note up to that far off, by chance, to both sides), chance=0..1 (how likely Live is to play a note, each time anew), vary=-127..127 (how far its velocity may rise, or fall below 0, each time). from=BEAT to=BEAT (inside the clip) keeps every change of notes to those that begin there; without them ramp and reverse take the loop, or start to end. Notes keep their probability, velocity spread and release velocity
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            clips = [("slot", i, sl.clip) for i, sl in enumerate(t.clip_slots) if sl.has_clip] + [("at", c.start_time, c) for c in t.arrangement_clips]
            clips = [x for x in clips if x[2].is_midi_clip]
            for key in ("slot", "at"):
                if key in q: clips = [x for x in clips if x[0] == key and abs(x[1] - float(q[key])) < 0.001]
            def read(c): return c.get_notes_extended(0, 128, 0.0, max(c.length, c.end_marker, c.loop_end) + 1)
            def describe(x):
                c = x[2]
                more = {} if x[0] == "slot" else {"end": c.end_time, "start_marker": c.start_marker, "clip_muted": bool(c.muted),
                        "muted_notes": [[n.pitch, round(n.start_time, 4)] for n in read(c) if n.mute]}
                return {**more, x[0]: x[1], "name": c.name, "length": c.length, "looping": bool(c.looping), "loop": [c.loop_start, c.loop_end],
                        "notes": sorted([[n.pitch, round(n.start_time, 4), round(n.duration, 4), int(n.velocity)] for n in read(c)], key=lambda n: (n[1], n[0])),
                        "chance": sorted([[n.pitch, round(n.start_time, 4), round(n.probability, 3)] for n in read(c) if getattr(n, "probability", 1.0) < 0.999]),
                        "vary": sorted([[n.pitch, round(n.start_time, 4), round(n.velocity_deviation, 1)] for n in read(c) if abs(getattr(n, "velocity_deviation", 0.0)) > 0.05])}
            if ask == "notes": return {"ok": True, "clips": [describe(x) for x in clips]}
            if len(clips) != 1: return {"ok": False, "why": "%d clips match; name one by slot= or at=" % len(clips)}
            c = clips[0][2]
            if "loop" in q:      # looked at before the notes are changed: "failed" must mean that nothing was
                start, end = float(q["loop"][0]), float(q["loop"][1])
                if end <= start: return {"ok": False, "why": "the loop's end must be after its start"}
            if "louder" in q and "velocity" in q: return {"ok": False, "why": "louder adds to every velocity, velocity multiplies: give one of them"}
            whole = (c.loop_start, c.loop_end) if c.looping else (c.start_marker, c.end_marker)
            begin, stop = float(q.get("from", whole[0])), float(q.get("to", whole[1]))
            if stop <= begin: return {"ok": False, "why": "to must be after from"}
            for key in ("fix", "limit"):
                if key in q and not 1 <= float(q[key]) <= 127: return {"ok": False, "why": "%s is a velocity, 1 to 127" % key}
            if "ramp" in q and (not isinstance(q["ramp"], list) or len(q["ramp"]) != 2 or not all(1 <= float(v) <= 127 for v in q["ramp"])): return {"ok": False, "why": "ramp is [first, last], two velocities from 1 to 127"}
            lost = 0; changes = [k for k in ("transpose", "quantize", "velocity", "louder", "shift", "fix", "ramp", "limit", "flip", "reverse", "spread", "length", "humanize", "chance", "vary") if k in q and q[k] is not False]
            if "quantize" in q and float(q["quantize"]) <= 0: return {"ok": False, "why": "quantize is a grid in beats, above 0"}
            if "swing" in q and ("quantize" not in q or not 1 <= float(q["swing"]) <= 99): return {"ok": False, "why": "swing goes with quantize, 1 to 99: 50 is straight"}
            if "chance" in q and not 0 <= float(q["chance"]) <= 1: return {"ok": False, "why": "chance goes from 0 (never) to 1 (always)"}
            if "vary" in q and not -127 <= float(q["vary"]) <= 127: return {"ok": False, "why": "vary goes from -127 to 127: how far a velocity may fall or rise each time"}
            if "spread" in q and float(q["spread"]) < 0: return {"ok": False, "why": "spread is a factor from 0"}
            if "length" in q and q["length"] != "legato" and not (isinstance(q["length"], (int, float)) and q["length"] > 0): return {"ok": False, "why": "length is a factor above 0, or \"legato\""}
            if "humanize" in q:
                loose = q["humanize"]; wrong = "humanize is {time: beats up to 1, velocity: up to 126, length: a part up to 0.9, seed: a whole number}, at least one of the first three"
                if not isinstance(loose, dict) or not set(loose) & set(self.LOOSE) or set(loose) - set(self.LOOSE) - {"seed"}: return {"ok": False, "why": wrong}
                if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= self.LOOSE.get(k, float("inf")) for k, v in loose.items()): return {"ok": False, "why": wrong}
            every = read(c); found = [n for n in every if not ("from" in q or "to" in q or q.get("reverse")) or begin - 0.0001 <= n.start_time < stop - 0.0001] if changes else []
            if ("from" in q or "to" in q) and changes and not found: return {"ok": False, "why": "no note begins there"}
            first = min(c.start_marker, c.loop_start) if c.looping else c.start_marker
            early = [n for n in found if first - 0.0001 <= n.start_time < first - float(q.get("shift", 0)) - 0.0001]
            if early: return {"ok": False, "why": "%d of its notes would begin before the clip does, and not sound" % len(early)}
            if "flip" in q and any(not 0 <= 2 * int(q["flip"]) - n.pitch <= 127 for n in found): return {"ok": False, "why": "turned around %s some notes would be too high or too low" % q["flip"]}
            if found:
                self._reshape(found, q, begin, stop); c.apply_note_modifications(every); lost = len(every) - len(read(c))      # Live keeps one of two notes of a pitch that come to start together
            if q.get("double"): c.duplicate_loop()
            if "name" in q: c.name = q["name"]
            if "loop" in q:
                if end > c.loop_start: c.loop_end = end; c.loop_start = start
                else: c.loop_start = start; c.loop_end = end
            if q.get("crop"): c.crop()   # after loop=, so that both in one ask cut to the new loop
            return {"ok": True, **({"lost": lost} if lost else {}), "clip": describe(clips[0])}
        if ask in ("insert", "remove"):   # a device of Live's own (Live 12.3 or later; no Max devices), or an effect plug-in: device="plugins/NAME"
            # insert: track=NAME device=NAME (as in Live's browser: "Utility", "EQ Eight", "Reverb") [at=N, not for a plug-in: it comes last]; remove: track=NAME device=N|NAME
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            names = [d.name for d in t.devices]
            if ask == "insert" and q["device"].startswith("plugins/"):
                if "at" in q: return {"ok": False, "why": "a plug-in comes after what is on the track; at= is for Live's own devices"}
                found = self._plug_in(q["device"].split("/")[1:])
                if found is None: return {"ok": False, "why": "Live lists no plug-in called %s" % q["device"].split("/")[-1]}
                self.song().view.selected_track = t
                self.application().browser.load_item(found)      # (it may stand on the track only a moment after this answer)
            elif ask == "insert":
                if not hasattr(t, "insert_device"): return {"ok": False, "why": "this Live has no insert_device (needs 12.3)"}
                if "at" in q: t.insert_device(q["device"], int(q["at"]))
                else: t.insert_device(q["device"])
            else:
                which = q["device"]
                found = [i for i, n in enumerate(names) if (i == which if isinstance(which, int) else n == which)]
                if len(found) != 1: return {"ok": False, "why": "%d devices match %r" % (len(found), which), "devices": names}
                t.delete_device(found[0])
            return {"ok": True, "devices": [d.name for d in t.devices]}
        if ask == "route":        # where a track's signal comes from and goes: track=NAME; sets input=, input_channel=, output=, output_channel= by their names in Live; offered=true
            # lists the choices
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            kinds = (("input", "input_routing_type", "available_input_routing_types"), ("input_channel", "input_routing_channel", "available_input_routing_channels"),
                     ("output", "output_routing_type", "available_output_routing_types"), ("output_channel", "output_routing_channel", "available_output_routing_channels"))
            for key, now, offered in kinds:
                if key in q:
                    found = [x for x in getattr(t, offered) if x.display_name == q[key]]
                    if len(found) != 1: return {"ok": False, "why": "%s offers no %s called %s" % (t.name, key, q[key]), "offered": [x.display_name for x in getattr(t, offered)]}
                    setattr(t, now, found[0])
            out = {"ok": True}
            for key, now, offered in kinds:
                out[key] = getattr(t, now).display_name
                if q.get("offered"): out[key + "_offered"] = [x.display_name for x in getattr(t, offered)]
            return out
        if ask == "audio":     # an audio file on an audio track: track=NAME path=/full/path and slot=N (Session) or at=BEAT (Arrangement).
            # [warp=true|false] [gain=0..1] [name=TEXT]. Without path: lists the track's audio clips. delete=true with slot= or at= removes one.
            t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if not t.has_audio_input: return {"ok": False, "why": "%s is not an audio track" % t.name}
            def describe(where, at, c):
                return {where: at, "name": c.name, "file": c.file_path, "warping": bool(c.warping), "gain": c.gain, "gain_shown": c.gain_display_string,
                        "length_beats": c.length, "looping": bool(c.looping)}
            def every():
                return ([("slot", i, sl.clip) for i, sl in enumerate(t.clip_slots) if sl.has_clip] + [("at", c.start_time, c) for c in t.arrangement_clips])
            if q.get("delete"):
                if "slot" in q: t.clip_slots[int(q["slot"])].delete_clip()
                else:
                    found = [c for c in t.arrangement_clips if abs(c.start_time - float(q["at"])) < 0.001]
                    if len(found) != 1: return {"ok": False, "why": "%d clips start at beat %s" % (len(found), q.get("at"))}
                    t.delete_clip(found[0])
            elif "path" in q:
                import os
                if not os.path.isfile(q["path"]): return {"ok": False, "why": "no file at %s" % q["path"]}
                if "at" in q:
                    if not hasattr(t, "create_audio_clip"): return {"ok": False, "why": "this Live cannot put a file into the Arrangement by script"}
                    t.create_audio_clip(q["path"], float(q["at"]))
                    clip = next(c for c in t.arrangement_clips if abs(c.start_time - float(q["at"])) < 0.001)
                else:
                    slot = t.clip_slots[int(q.get("slot", 0))]
                    if not hasattr(slot, "create_audio_clip"): return {"ok": False, "why": "this Live cannot put a file into a Session slot by script"}
                    if slot.has_clip: return {"ok": False, "why": "slot %d already holds a clip" % int(q.get("slot", 0))}
                    slot.create_audio_clip(q["path"]); clip = slot.clip
                if "warp" in q: clip.warping = bool(q["warp"])
                if "gain" in q: clip.gain = float(q["gain"])
                if "name" in q: clip.name = q["name"]
            return {"ok": True, "clips": [describe(*x) for x in every()]}
        if ask == "ride": return self._ride(q)   # automation for Main ("Main": Volume, Pan, Tempo, a device's controls), a group or a return, whose lanes no clip can carry: Live plays the stretch once, out
            # loud, and records the control as it moves. track=, device=, control=, points=, step=, until= as in automate arrangement=true. Answers at once; without points says "riding", and
            # afterwards "last" with "whole"; stop=true breaks off. hold=true leaves the control at the last value for good (not for Tempo). It begins and ends exactly on its beats; armed tracks, loop and punch are put back
        if ask == "take":      # record what is played into one MIDI track, in the Arrangement: track=NAME on=true [beat=N] starts; on=false stops; without "on" (a moment later) gives the notes
            # Only that track is armed while the take runs, and Automation Arm is off, so no knob move is written. The loop, punch in and out and record quantization are off meanwhile ("set_aside") and put back. Notes are [pitch, beat in the Arrangement, length, velocity].
            song = self.song(); t = self._named(q["track"])
            if t is None: return {"ok": False, "why": "no track called %s" % q["track"]}
            if not (t.can_be_armed and t.has_midi_input): return {"ok": False, "why": "%s is not a MIDI track that can be armed" % t.name}
            running = getattr(self, "_take", None)
            if q.get("on"):
                if running or song.is_playing: return {"ok": False, "why": "Live is already playing or recording"}
                beat = float(q.get("beat", 0))
                if any(c.end_time > beat for c in t.arrangement_clips) and not q.get("over"):
                    return {"ok": False, "why": "%s has clips at or after beat %s; give over=true to record over them" % (t.name, beat)}
                self._take = {"track": t.name, "armed": [x.name for x in song.tracks if x.can_be_armed and x.arm], "automation": bool(song.session_automation_record), "beat": beat, "aside": {}}
                for key, plain in (("loop", False), ("punch_in", False), ("punch_out", False), ("midi_recording_quantization", 0)):      # each one cuts, doubles or moves the notes of a take
                    now = getattr(song, key)
                    if now != plain: self._take["aside"][key] = now; setattr(song, key, plain)
                for x in song.tracks:
                    if x.can_be_armed and x.arm: x.arm = False
                t.arm = True; song.session_automation_record = False; song.start_time = song.current_song_time = beat
                self._todo = [lambda: setattr(song, "record_mode", True), song.start_playing]      # a tick apart: the playhead moves only between calls
                return {"ok": True, "recording": t.name, "from_beat": beat, "set_aside": sorted(self._take["aside"])}
            if "on" not in q:            # the last take's notes (Live finishes the clip a moment after stopping)
                last = getattr(self, "_last_take", None)
                if not last or last["track"] != t.name: return {"ok": False, "why": "no take has been made on %s" % t.name}
                notes = []
                for c in t.arrangement_clips:
                    if c.end_time <= last["beat"] or not c.is_midi_clip: continue
                    for n in c.get_notes_extended(0, 128, 0.0, max(c.end_marker, c.loop_end) + 1):
                        at = c.start_time + n.start_time - c.start_marker      # measured exact against a track playing into this one
                        if at + n.duration <= last["beat"] + 0.001: continue     # over before the take began: Live's lead-in copy
                        notes.append([n.pitch, round(at, 4), round(n.duration, 4), int(n.velocity)])
                return {"ok": True, "track": t.name, "tempo": song.tempo, "notes": sorted(notes, key=lambda n: (n[1], n[0]))}
            if not running or running["track"] != t.name: return {"ok": False, "why": "no take is running on %s" % t.name}
            song.record_mode = False; song.stop_playing(); self._take = None
            t.arm = False
            for name in running["armed"]:
                x = self._named(name)
                if x is not None: x.arm = True
            song.session_automation_record = running["automation"]
            for key, was in running.get("aside", {}).items(): setattr(song, key, was)
            self._last_take = running
            return {"ok": True, "stopped": t.name, "then": "ask take without on, a moment later, for the notes"}
        if ask == "load":         # how hard Live's audio engine works: average and peak, in percent of the time it has; tracks=true adds each track's share, heaviest first
            app = self.application()
            r = {"ok": True, "average": getattr(app, "average_process_usage", None), "peak": getattr(app, "peak_process_usage", None)}
            if q.get("tracks"):   # each track's share, heaviest first (Live's own measure of it; near 0 while stopped)
                r["tracks"] = sorted(([self._called(t), round(getattr(t, "performance_impact", 0.0), 4)] for t in self.song().tracks), key=lambda x: -x[1])
            return r
        if ask == "play":      # [beat=N]: from that beat; [arrangement=true]: first give the Arrangement back the tracks that Session clips took over
            song = self.song()
            if q.get("arrangement") and song.back_to_arranger: song.back_to_arranger = False
            if "beat" not in q: song.start_playing(); return {"ok": True, "beat": song.current_song_time}
            song.start_time = song.current_song_time = float(q["beat"])  # Live starts from start_time; it moves only
            self._todo = [song.start_playing]                           # after this call returns, so play a tick later
            return {"ok": True, "beat": float(q["beat"])}
        if ask == "stop": self.song().stop_playing(); return {"ok": True}   # stops playback
        if ask == "tempo": self.song().tempo = float(q["bpm"]); return {"ok": True, "tempo": self.song().tempo}   # sets the tempo: bpm=N
        return {"ok": False, "why": "unknown question %r" % ask}
