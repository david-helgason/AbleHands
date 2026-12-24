"""Where the seat plan is. A seat plan says which seats there are: channel, sound and fader each.

Looked for in this order, the first that exists wins:
  1. the file named by the environment variable HANDS_SEATS
  2. ~/Library/Application Support/AbleHands/seats.json   (yours; survives updates of this folder)
  3. apps/ableton/seats.json                              (not shipped: put a file or a link here)
Examples to start from are in apps/ableton/examples/: simple-seats.json (three seats on an instrument
every edition of Live 12 has) and orchestra-seats.json (a full orchestra; needs Live Suite's
orchestral packs and the Spitfire quartet racks)."""
import json, os, sys
here = os.path.dirname(os.path.realpath(__file__))
HINT = ("no seat plan. Copy apps/ableton/examples/simple-seats.json to "
        "~/Library/Application Support/AbleHands/seats.json and make it yours, or name one with --seats FILE "
        "(live-seats: as the first word) or the environment variable HANDS_SEATS.")
def default_plan(quiet=False):
    named = os.environ.get("HANDS_SEATS")
    if named:
        if os.path.exists(os.path.expanduser(named)): return os.path.expanduser(named)
        if quiet: return None
        print(json.dumps({"ready": False, "ok": False, "why": "HANDS_SEATS names %s, which is not there" % named})); sys.exit(1)
    for path in (os.path.expanduser("~/Library/Application Support/AbleHands/seats.json"), os.path.join(here, "../seats.json")):
        if os.path.exists(path): return path
    if quiet: return None
    print(json.dumps({"ready": False, "ok": False, "why": HINT})); sys.exit(1)
