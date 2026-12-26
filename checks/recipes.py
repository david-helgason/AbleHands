#!/usr/bin/env python3
"""Checks every recipe's form, with no app:   checks/recipes.py
A recipe is JSON with a name, a risk (reads, changes or final) and steps; each step has a "do"
the tool knows; a recipe that says it was verified ends in a check ("expect"). The tool, the
plugin and the changelog must name the same version. Seat plans and the
plugin's manifests must parse. Exit 1 with the list of what is wrong."""
import glob, json, os, re, sys
import blocks
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); wrong = []
source = open(os.path.join(root, "Sources", "hands.swift")).read()
known = set()                                                   # every step word the tool's source names
for line in source.splitlines():
    if re.search(r'\bverb\b|^\s*case "|\["do"\]', line): known |= set(re.findall(r'"([a-z][a-z-]*)"', line))
files = sorted(glob.glob(os.path.join(root, "apps", "*", "recipes", "*.json"))); used_blocks = set(); stale = []
shared = sorted(glob.glob(os.path.join(root, "apps", "*", "blocks", "*.json")))
for f in shared:
    name = os.path.relpath(f, root)
    try: b = json.load(open(f))
    except ValueError as e: wrong.append("%s: not JSON (%s)" % (name, e)); continue
    if set(b) - {"name", "what", "needs", "steps", "unsettled"} or not b.get("name") or not b.get("what") or not b.get("steps"): wrong.append(name + ": a block has name, what, steps, and may have needs and unsettled"); continue
    try: full, _, marks = blocks.unfold(b["steps"], [os.path.dirname(f)], (os.path.basename(f)[:-5],))
    except ValueError as e: wrong.append("%s: %s" % (name, e)); continue
    used_blocks |= set(marks)
    uses = {re.sub("_(position|on_ruler|last_tick|(?<=ticks_)length)$", "", u) for u in re.findall(r"\{\{(\w+)\}\}", json.dumps(full))} - {"project", "home_folder", "next_track", "last_track"}
    if uses != set(b.get("needs", [])): wrong.append("%s: \"needs\" is %s but the steps use %s" % (name, sorted(b.get("needs", [])), sorted(uses)))
for f in files:
    name = os.path.relpath(f, root)
    try: r = json.load(open(f))
    except ValueError as e: wrong.append("%s: not JSON (%s)" % (name, e)); continue
    if not r.get("name"): wrong.append(name + ": no name")
    if r.get("risk") not in ("reads", "changes", "final"): wrong.append('%s: "risk" must be reads, changes or final' % name)
    steps = r.get("steps") or []
    if not steps: wrong.append(name + ": no steps"); continue
    own = len(steps)
    try: steps, _, marks = blocks.unfold(steps, blocks.folders(f))
    except ValueError as e: wrong.append("%s: %s" % (name, e)); continue
    used_blocks |= set(marks)
    try:
        used = blocks.used(steps, f)
        if blocks.riskiest(f) != r.get("risk"): wrong.append('%s: its risk is %s but something it runs is %s' % (name, r.get("risk"), blocks.riskiest(f)))
    except ValueError as e: wrong.append("%s: %s" % (name, e)); continue
    top, steps = steps, blocks.flat(steps)
    for i, s in enumerate(steps, 1):
        if s.get("do") not in known: wrong.append('%s: step %d does "%s", which the tool does not know' % (name, i, s.get("do")))
    keyed = [i for i, s in enumerate(steps) if s.get("do") in ("type", "key")]
    if keyed and not any(s.get("do") in ("expect", "wait") for s in steps[keyed[-1] + 1:]): wrong.append(name + ": sends keys and does not check the app afterwards")
    # "needs" is what the tool asks for before the first step: it must be what the steps use.
    listed = set(r.get("needs", [])) - {"project"}
    if used != listed: wrong.append(name + ": \"needs\" is %s but the steps use %s" % (sorted(listed), sorted(used)))
    def shapes(x):
        if isinstance(x, dict):
            for k in ("in", "holds"):
                if k in x and not isinstance(x[k], list): wrong.append(name + ': "%s" is a list of finds' % k)
            for v in x.values(): shapes(v)
        elif isinstance(x, list):
            for v in x: shapes(v)
    shapes(steps)
    for rule in r.get("check", []):
        w = rule.split(" ")
        if len(w) != 3 or w[1] not in ("<", "<=") or any(not x.isdigit() and x not in r.get("needs", []) + ["last_track", "next_track"] for x in (w[0], w[2])): wrong.append('%s: "check" reads "A < B" or "A <= B", with arguments of the recipe, not "%s"' % (name, rule))
    tidy = r.get("if_it_fails")
    if tidy is not None:
        shapes(tidy)
        if not (isinstance(tidy, dict) and set(tidy) == {"from", "to", "steps"} and 1 < tidy["from"] <= tidy["to"] <= own): wrong.append(name + ': "if_it_fails" needs "from" (after the step that opens the panel), "to" and "steps"')
        elif any(s.get("do") not in ("press", "close") or not (s.get("in_dialog") or not s.get("any_window") or (any(p.get("kind") == "Window" and p.get("name") for p in s.get("find", {}).get("in", [])))) for s in tidy["steps"]): wrong.append(name + ': "if_it_fails" may only press or close, in the window of the project, a dialog or a window it names')
    if any("find" not in steps[i] for i in keyed): wrong.append(name + ": a type or key step needs a find")
    seen = r.get("verified", [])
    if (seen or r.get("verified_on")) and marks and not blocks.proven(r, marks): stale.append("%s (%s)" % (name, ", ".join(sorted(marks))))
    if not isinstance(seen, list) or any(not (isinstance(e, str) or (isinstance(e, dict) and isinstance(e.get("app"), str) and e["app"])) for e in seen):
        wrong.append('%s: "verified" is a list of {"app": VERSION, "macos": ..., "date": ...}' % name); seen = []
    if (seen or r.get("verified_on")) and steps[-1].get("do") not in ("expect", "run"): wrong.append(name + ": verified, but does not end in a check (expect)")
others = glob.glob(os.path.join(root, "apps", "ableton", "examples", "*seats*.json")) + glob.glob(os.path.join(root, ".claude-plugin", "*.json")) + glob.glob(os.path.join(root, "hooks", "*.json")) + [os.path.join(root, "apps", "logic", "settings.json")]
for f in others:
    try: d = json.load(open(f))
    except ValueError as e: wrong.append("%s: not JSON (%s)" % (os.path.relpath(f, root), e)); continue
    if "seats" in os.path.basename(f):
        chans = [s.get("channel") for s in d.get("seats", [])]
        if not d.get("port") or not chans: wrong.append(os.path.relpath(f, root) + ": a seat plan needs a port and seats")
        if any(not isinstance(c, int) or not 1 <= c <= 16 for c in chans): wrong.append(os.path.relpath(f, root) + ": every seat needs a channel from 1 to 16")
        if any(not s.get("name") or not s.get("sound") for s in d.get("seats", [])): wrong.append(os.path.relpath(f, root) + ": every seat needs a name and a sound")
tool = re.search(r'let toolVersion = "([^"]+)"', source); plugin = json.load(open(os.path.join(root, ".claude-plugin", "plugin.json"))).get("version")
if not tool or tool.group(1) != plugin: wrong.append("the tool says version %s and the plugin %s: they must agree" % (tool and tool.group(1), plugin))
if ("## %s " % plugin) not in open(os.path.join(root, "CHANGELOG.md")).read(): wrong.append("CHANGELOG.md has no entry for %s" % plugin)
for f in shared:
    if os.path.basename(f)[:-5] not in used_blocks: wrong.append(os.path.relpath(f, root) + ": no recipe uses this block")
for s in stale: print("to be run again, a block it uses was changed: " + s)
for w in wrong: print("WRONG  " + w)
print("%d recipes, %d blocks and %d other files checked, %d wrong" % (len(files), len(shared), len(others), len(wrong)))
sys.exit(1 if wrong else 0)
