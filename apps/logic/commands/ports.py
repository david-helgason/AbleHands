"""The MIDI ports of this Mac, by CoreMIDI and without asking Logic."""
import os, subprocess
here = os.path.dirname(os.path.realpath(__file__))
OWN = ("All", "Off", "Musical Typing", "Touch Keyboard", "Logic Pro Virtual")      # rows of Logic's own in its MIDI Input menu

def sources():
    """The names of the ports that exist now, or None when they could not be read."""
    exe = os.path.join(here, "../out/midi-sources")
    try:
        if not os.path.exists(exe):
            os.makedirs(os.path.dirname(exe), exist_ok=True)
            subprocess.run(["swiftc", "-O", os.path.join(here, "../tools/midi-sources.swift"), "-o", exe], capture_output=True, timeout=120)
        return subprocess.run([exe], capture_output=True, text=True, timeout=5).stdout.splitlines()
    except (subprocess.TimeoutExpired, OSError): return None

def missing(port):
    """Why no seat can listen to this port now, or None. Logic lists a port only while its source exists."""
    if port.startswith(OWN): return None
    now = sources()
    if now is None or port in now: return None
    return 'there is no MIDI port called "%s" now (there are: %s): start the program that makes it first' % (port, ", ".join(now) or "none")
