#!/usr/bin/env python3
"""patch-articulations.py [FOLDER ...]
Prints, for every Logic patch under the folders (default: the orchestral ones that ship
inside the Logic Pro app), the articulations it offers: "ID Name" pairs, and the key-switch
note for each when the patch defines switches. Reads the patches' data.plist; changes nothing.
The ID is what a note carries as its articulation; the names are what the Piano Roll shows."""
import os, plistlib, sys
base = "/Applications/Logic Pro.app/Contents/Resources/UniversalPatches/Instrument"
folders = sys.argv[1:] or [f"{base}/z_Legacy/Orchestral", f"{base}/Strings/Studio Strings", f"{base}/Brass & Woodwind/Studio Horns/Single Instruments"]
def sets(node):
    if isinstance(node, dict):
        if "Articulations" in node: yield node
        for v in node.values(): yield from sets(v)
    elif isinstance(node, list):
        for v in node: yield from sets(v)
for folder in folders:
    for root, dirs, files in sorted(os.walk(folder)):
        if not root.endswith(".patch") or "data.plist" not in files: continue
        name = os.path.relpath(root, base)[:-6]
        try: data = plistlib.load(open(os.path.join(root, "data.plist"), "rb"))
        except Exception as e: print(f"{name}: unreadable ({e})"); continue
        found = list(sets(data))
        if not found: print(f"{name}: none"); continue
        for s in found[:1]:
            switch = {w.get("ID"): w.get("MB1") for w in s.get("Switches", []) if "ID" in w}
            parts = []
            for a in s["Articulations"]:
                key = switch.get(a.get("ID"))
                parts.append(f'{a.get("ArticulationID")} {a.get("Name")}' + (f" (note {key})" if key is not None else ""))
            print(f"{name}: " + "; ".join(parts))
