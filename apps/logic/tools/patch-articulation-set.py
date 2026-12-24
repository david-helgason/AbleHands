#!/usr/bin/env python3
"""patch-articulation-set.py "PATCH NAME" [...]
Copies the articulation set stored inside a Logic patch (for example "Oboe" or "Flute Solo" from
the legacy orchestral patches) into a file Logic offers in the Inspector's Articulation Set
pop-up: ~/Music/Audio Music Apps/Articulation Settings/AbleHands/PATCH NAME.plist.
Why: a sound loaded as a channel strip setting arrives without its articulation set, so its
notes cannot be given a playing style; the full patch carries the set. Writes only that file."""
import os, plistlib, sys
base = "/Applications/Logic Pro.app/Contents/Resources/UniversalPatches/Instrument"
out = os.path.expanduser("~/Music/Audio Music Apps/Articulation Settings/AbleHands")
def find(node):
    if isinstance(node, dict):
        if "Articulations" in node: return node
        for v in node.values():
            hit = find(v)
            if hit: return hit
    elif isinstance(node, list):
        for v in node:
            hit = find(v)
            if hit: return hit
if len(sys.argv) < 2: sys.exit(__doc__)
for name in sys.argv[1:]:
    hits = [r for r, d, f in os.walk(base) if os.path.basename(r) == name + ".patch" and "data.plist" in f]
    if len(hits) != 1: sys.exit(f"{name}: {len(hits)} patches of that name under {base}")
    found = find(plistlib.load(open(os.path.join(hits[0], "data.plist"), "rb")))
    if not found: sys.exit(f"{name}: the patch has no articulations")
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, name + ".plist")
    plistlib.dump({k: v for k, v in found.items() if k in ("Articulations", "Switches")}, open(target, "wb"))
    print(f"{name}: {len(found['Articulations'])} articulations -> {target.replace(os.path.expanduser('~'), '~')}")
