"""Recipes with their shared blocks put in, for the scripts in checks/, doctor and qualify. The tool does the
same in Sources/hands.swift ("Shared blocks"); checks/units.py compares the two on every recipe."""
import hashlib, json, os, re

def plain(x):
    """The steps as one line of text, whatever the file's layout, without the notes."""
    if isinstance(x, str): return '"%s"' % x
    if isinstance(x, bool): return "true" if x else "false"
    if isinstance(x, list): return "[" + ",".join(map(plain, x)) + "]"
    if isinstance(x, dict): return "{" + ",".join(k + ":" + plain(x[k]) for k in sorted(x) if k != "note") + "}"
    return "null" if x is None else "%.10g" % x

def mark(steps): return hashlib.sha256(plain(steps).encode()).hexdigest()[:8]

def put(x, given):
    if isinstance(x, list): return [put(v, given) for v in x]
    if isinstance(x, dict): return {k: put(v, given) for k, v in x.items()}
    return re.sub(r"\{\{(.*?)\}\}", lambda m: given.get(m.group(1), m.group(0)), x) if isinstance(x, str) else x

def unfold(steps, folders, trail=()):
    """(all steps, the block each came from or None, {block: mark}) for a recipe's own steps; the block files are
    looked for in each folder in turn. A block may use others: "a > b" is b inside a. ValueError says what is wrong."""
    out, source, marks = [], [], {}
    for i, s in enumerate(steps, 1):
        if s.get("do") == "each" and isinstance(s.get("steps"), list):      # blocks inside a repetition
            inner, _, more = unfold(s["steps"], folders, trail)
            out.append(dict(s, steps=inner)); source.append(None); marks.update(more); continue
        if s.get("do") != "use": out.append(s); source.append(None); continue
        at = ("the block %s, " % " > ".join(trail) if trail else "") + "step %d" % i
        odd = set(s) - {"do", "block", "with", "note"}
        if odd: raise ValueError('%s: "use" takes a block and "with", not %s' % (at, ", ".join(sorted(odd))))
        name, given = s.get("block"), s.get("with", {})
        if name in trail: raise ValueError("%s: the block %s ends up using itself" % (at, name))
        path = next((p for p in (os.path.join(f, "%s.json" % name) for f in folders) if os.path.exists(p)), None)
        if not path: raise ValueError('%s: there is no block "%s"' % (at, name))
        block = json.load(open(path))
        if not isinstance(given, dict) or any(not isinstance(v, str) for v in given.values()): raise ValueError('%s: the values of "with" are texts' % at)
        if set(given) - set(block.get("needs", [])): raise ValueError("%s: the block %s does not take %s" % (at, name, ", ".join(sorted(set(given) - set(block.get("needs", []))))))
        inner, within, _ = unfold(block["steps"], folders, trail + (name,))
        marks[name] = mark(inner); out += put(inner, given); source += [name + (" > " + w if w else "") for w in within]
    return out, source, marks

def flat(steps):
    """The steps with those inside every "each" in their place."""
    return [x for s in steps for x in (flat(s.get("steps", [])) if s.get("do") == "each" else [s])]

def called(step, recipe_file):
    """The files of the recipes a "run" step can mean: one, or those in "one_of" when its name holds an {{argument}}."""
    name, listed = step.get("recipe", ""), step.get("one_of")
    if ("{{" in name) != bool(listed): raise ValueError('"run" takes "one_of" when its recipe\'s name holds an argument, and only then')
    pattern = "(.+)".join(re.escape(p) for p in re.split(r"\{\{.*?\}\}", name))
    out = []
    for n in listed or [name]:
        path = os.path.join(os.path.dirname(os.path.abspath(recipe_file)), n + ".json")
        if not re.fullmatch(pattern, n): raise ValueError("%s can not come from %s" % (n, name))
        if not os.path.exists(path): raise ValueError("there is no recipe %s" % n)
        out.append(path)
    return out

BUILT_IN = {"project", "home_folder", "next_track", "last_track"}
def used(steps, recipe_file):
    """The arguments the steps ask for: their own, and those a recipe they run needs and is not given. ValueError says what is wrong."""
    names = lambda x: {re.sub("_(position|on_ruler|last_tick|(?<=ticks_)length)$", "", n) for n in re.findall(r"\{\{(\w+)\}\}", json.dumps(x))}
    out = set()
    for s in steps:
        if s.get("do") == "each":
            if set(s) - {"do", "of", "gives", "steps", "note"} or not s.get("gives") or not s.get("steps"): raise ValueError('"each" takes of, gives and steps')
            if isinstance(s.get("of"), list) and any(set(i) != set(s["gives"]) for i in s["of"]): raise ValueError('an item of "each" does not give just what "gives" says')
            out |= names(s.get("of")) | (used(s["steps"], recipe_file) - set(s["gives"]))
        elif s.get("do") == "run":
            files = called(s, recipe_file)
            if set(s) - {"do", "recipe", "one_of", "with", "note"}: raise ValueError('"run" takes a recipe, "one_of" and "with"')
            needs = [set(json.load(open(f)).get("needs", [])) for f in files]
            if any(n != needs[0] for n in needs): raise ValueError("the recipes %s do not take the same arguments" % s["recipe"])
            if set(s.get("with", {})) - needs[0]: raise ValueError("the recipe %s does not take %s" % (s["recipe"], ", ".join(sorted(set(s["with"]) - needs[0]))))
            out |= names(s) | (needs[0] - set(s.get("with", {})))
        else: out |= names(s)
    return out - BUILT_IN

def riskiest(recipe_file, trail=()):
    """The highest risk among a recipe and all it runs. ValueError when one ends up running itself."""
    order = ["reads", "changes", "final"]; me = os.path.basename(recipe_file)[:-5]
    if me in trail: raise ValueError("the recipe %s ends up running itself" % me)
    r = json.load(open(recipe_file))
    return max([r.get("risk", "changes")] + [riskiest(f, trail + (me,)) for s in flat(r.get("steps", [])) if s.get("do") == "run" for f in called(s, recipe_file)], key=order.index)

def folders(recipe_file, mine=None):
    """Where a recipe's blocks are: your own (mine = .../AbleHands/recipes/APP), then the shipped ones beside the recipes."""
    return ([os.path.join(mine, "blocks")] if mine else []) + [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(recipe_file))), "blocks")]

def proven(recipe, marks):
    """The app versions whose run still counts: the blocks were then as they are now."""
    old = [recipe["verified_on"]] if recipe.get("verified_on") and not marks else []
    counts = lambda e: all((e.get("blocks", {}) if isinstance(e, dict) else {}).get(n) == m for n, m in marks.items())
    return old + [e if isinstance(e, str) else e.get("app") for e in recipe.get("verified", []) if counts(e)]
