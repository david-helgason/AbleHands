#!/usr/bin/env python3
"""Writes each app's ABILITIES.md:   checks/abilities.py [--check]
What each thing does is said once, where it is made: in the recipe, at the top of the command, or beside the
question in Live's script. APP/abilities.json only groups them by what a person would ask for. Every recipe,
command and question must be in it. --check writes nothing and fails when a page is out of date."""
import glob, json, os, re, sys
import blocks
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS = ("ableton", "logic", "whatsapp", "textedit"); wrong = []
look = "--check" in sys.argv[1:]

def command_says(path):
    """From the top of a command: how it is called, and what it does in a sentence."""
    t, name = open(path, errors="replace").read(), os.path.basename(path)
    m = None if t.startswith("#!/bin") else re.search(r'^"""(.*?)"""', t, re.S | re.M)
    lines = m.group(1).split("\n") if m else [x[1:] for x in re.match(r"#!.*\n((?:#.*\n)*)", t).group(1).split("\n")]
    app = os.path.basename(os.path.dirname(os.path.dirname(path))); call, para, over = "", [], False
    for x in lines:
        u = re.search(r"\b%s/%s(?=\s|$)(.*)" % (app, re.escape(name)), x) or re.match(r"%s(?=\s+[\"A-Z])(.*)" % re.escape(name), x)
        if u:
            parts = re.split(r"\s{3,}", u.group(1).strip()); before = x[:u.start()].strip()
            if not call: call = (name + " " + parts[0]).strip()
            if before or para: over = True
            x = before or " ".join(parts[1:])
        if over and para: continue
        if x.strip(): para.append(x.strip())
        elif para: over = True
    said = re.split(r"(?<=[.?])\s+(?=[A-Z-])", re.sub(r"\s+", " ", " ".join(para)))[0].rstrip(":.")
    return call or name, said[:1].upper() + said[1:]

def questions(app):
    """The questions Live's script answers, each with the comment beside it."""
    f, said = os.path.join(root, "apps", app, "remote-script", "AbleHands", "__init__.py"), {}
    if not os.path.exists(f): return said
    lines = open(f).read().split("\n")
    for i, line in enumerate(lines):
        m = re.match(r'\s+if ask (?:==|in) (\("[^)]*\)|"\w+")', line)
        if not m: continue
        words = [line.split("#", 1)[1].strip()] if "#" in line else []
        while words and re.match(r"\s*#", lines[i + 1]): i += 1; words.append(lines[i].strip(" #"))
        names = re.findall(r'"(\w+)"', m.group(1))
        if not words and all(n in said for n in names): continue          # a branch inside one already described
        for n in names: said[n] = (names, " ".join(words))
    return said

def cell(s): return s.replace("|", "\\|").replace("<", "&lt;").replace("*", "\\*")

def page(app, d, recipes, commands, asks):
    kinds = [k for k, x in (("recipe", recipes), ("command", commands), ("question to Live's script", asks)) if x]
    def link(ref):
        if ref.startswith("ask:"): return "`ask %s`" % ref[4:]
        return "[`%s`](%s)" % (ref, "recipes/%s.json" % ref if ref in recipes else "commands/" + ref) + ("&nbsp;⚠️" if recipes.get(ref, {}).get("risk") == "final" else "")
    out = []; w = out.append
    w("<!-- Written by checks/abilities.py. Do not edit: change abilities.json, or the recipe, command or question itself. -->")
    w("# %s: what AbleHands can do\n\n%s\n" % (d["app"], d["intro"]))
    proven = sum(1 for r in recipes.values() if r["proven"])
    w("Seen on %s, on one Mac.%s What was learned about the app, and where it stops, is in [LEARNINGS.md](LEARNINGS.md).\n" % (d["seen"], " %s recipes were run and checked." % ("All %d" % proven if proven == len(recipes) else "%d of %d" % (proven, len(recipes))) if recipes else ""))
    if any(r.get("risk") == "final" for r in recipes.values()): w("⚠️ deletes, sends, or closes without saving. It runs only with `--allow-final`, on the owner's word.\n")
    w("## What you can ask for\n")
    for g in d["abilities"]:
        w("### %s\n" % g["group"])
        for i in g["items"]: w("- **%s**%s<br>%s" % (i[0], " (%s)" % i[2].rstrip(".") if len(i) > 2 else "", " · ".join(map(link, i[1]))))
        w("")
    if d.get("plumbing"): w(d["plumbing"] + "\n")
    if commands:
        w("## Commands\n\nRun from the repository's root. The rest of what each one takes and answers is at the top of its file.\n\n| Command | Does | Call |\n|---|---|---|")
        for c in sorted(commands):
            call, does = command_says(os.path.join(root, "apps", app, "commands", c)); w("| [`apps/%s/commands/%s`](commands/%s) | %s | `%s` |" % (app, c, c, cell(does), call.replace("|", "\\|")))
        w("")
    if recipes:
        w('## Recipes\n\n`bin/hands run %s/recipes/NAME.json --project "text in the window title" --arg name=value`\n\n| Recipe | Arguments | Does | Proven on |\n|---|---|---|---|' % app)
        for n in sorted(recipes):
            r = recipes[n]; seen = ", ".join(r["proven"]) or ("**to be run again: a block changed**" if r.get("verified") else "**never run as a whole**")
            w("| %s | %s | %s%s | %s |" % (link(n), " ".join("`%s`" % x for x in r.get("needs", [])), cell(re.sub(r"\{\{(\w+)\}\}", r"`\1`", r["what"])), " Changes nothing." if r["risk"] == "reads" and "hanges nothing" not in r["what"] else "", seen))
        w("")
    if asks:
        w("## Questions to the script inside Live\n\n`%s/ask '{\"ask\": \"volume\", \"track\": \"Flute\", \"value\": 0.7}'` prints a JSON answer. What stands in [brackets] can be left out.\n\n| Question | Does |\n|---|---|" % app)
        done = set()
        for n in sorted(asks):
            if n in done: continue
            names, words = asks[n]; done |= set(names)
            w("| %s | %s |" % (", ".join("`%s`" % x for x in names), cell(words)))
        w("")
    return "\n".join(out)

for app in APPS:
    folder = os.path.join(root, "apps", app); d = json.load(open(os.path.join(folder, "abilities.json")))
    recipes = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(os.path.join(folder, "recipes", "*.json"))}
    for n, r in recipes.items(): r["proven"] = blocks.proven(r, blocks.unfold(r["steps"], [os.path.join(folder, "blocks")])[2])
    place = os.path.join(folder, "commands"); commands = {n for n in (os.listdir(place) if os.path.isdir(place) else []) if "." not in n and os.path.isfile(os.path.join(place, n)) and os.access(os.path.join(place, n), os.X_OK)}
    asks = questions(app); real = set(recipes) | commands | {"ask:" + a for a in asks}
    said = {r for g in d["abilities"] for i in g["items"] for r in i[1]}; also = set(re.findall(r"`([\w-]+)`", d.get("plumbing", "")))
    for r in sorted(said - real): wrong.append("apps/%s/abilities.json names %s, which does not exist" % (app, r))
    for r in sorted(real - said - also - {"ask:" + x for x in also}): wrong.append("apps/%s/abilities.json says nothing about %s" % (app, r))
    for a, (_, words) in asks.items():
        if not words: wrong.append("%s: the question %s has no description beside it in the script" % (app, a))
    for c in commands:
        if not command_says(os.path.join(place, c))[1]: wrong.append("apps/%s/commands/%s does not say at its top what it does" % (app, c))
    new, f = page(app, d, recipes, commands, asks), os.path.join(folder, "ABILITIES.md")
    old = open(f).read() if os.path.exists(f) else ""
    if look and old != new: wrong.append("apps/%s/ABILITIES.md is out of date: run checks/abilities.py" % app)
    elif not look and old != new: open(f, "w").write(new); print("wrote apps/%s/ABILITIES.md" % app)
for x in wrong: print(x)
print("%d pages, %d wrong" % (len(APPS), len(wrong)))
sys.exit(1 if wrong else 0)
