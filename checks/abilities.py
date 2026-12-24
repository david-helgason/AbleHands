#!/usr/bin/env python3
"""Writes each app's abilities.html from its abilities.json and its recipes:   checks/abilities.py [--check]
The words are in APP/abilities.json. Which recipes exist, whether they were proven and whether they need
your yes comes from the recipes themselves. Every recipe, command and question to Live's script must be
on its page. --check writes nothing and fails when a page is out of date."""
import glob, html, json, os, re, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS = ("ableton", "logic", "whatsapp", "textedit"); wrong = []
look = "--check" in sys.argv[1:]

def text(s): return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(s, quote=False))

def there(app):
    """What the folder really holds: recipes by file name, commands, and the questions Live's script answers."""
    d = os.path.join(root, app)
    recipes = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(os.path.join(d, "recipes", "*.json"))}
    commands = {n for n in os.listdir(d) if "." not in n and os.path.isfile(os.path.join(d, n)) and os.access(os.path.join(d, n), os.X_OK)}
    asks, script = set(), os.path.join(d, "remote-script", "AbleHands", "__init__.py")
    if os.path.exists(script):
        for line in open(script):
            m = re.match(r'\s+if ask (?:==|in) (\("[^)]*\)|"\w+")', line)
            if m: asks |= {"ask:" + w for w in re.findall(r'"(\w+)"', m.group(1))}
    return recipes, commands, asks

STYLE = """
:root{--bg:#f6f7f7;--sheet:#fff;--ink:#1b2022;--soft:#5b6568;--line:#d9dedf;--accent:ACC1;--warn:#9a4a12}
@media (prefers-color-scheme:dark){:root{--bg:#14181a;--sheet:#1b2022;--ink:#e8ecec;--soft:#a2adaf;--line:#333b3e;--accent:ACC2;--warn:#eda56c}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.page{max-width:1080px;margin:0 auto;padding:40px 24px 80px}
nav.apps{display:flex;flex-wrap:wrap;gap:4px 20px;font-size:15px;margin-bottom:36px}
a{color:var(--accent);text-underline-offset:3px}
nav.apps [aria-current]{color:var(--ink);font-weight:600;text-decoration:none}
h1{font-size:clamp(34px,6vw,50px);line-height:1.08;letter-spacing:-.02em;margin:0 0 14px;text-wrap:balance}
.intro{font-size:19px;line-height:1.5;max-width:62ch;margin:0 0 12px}
.seen{color:var(--soft);margin:0;max-width:68ch}
h2{font-size:26px;letter-spacing:-.01em;line-height:1.2;margin:64px 0 6px;padding-top:20px;border-top:3px solid var(--accent)}
.key{color:var(--soft);font-size:15px;margin:0 0 8px;max-width:68ch}
.group{display:grid;grid-template-columns:210px minmax(0,1fr);gap:8px 32px;padding:22px 0;border-bottom:1px solid var(--line)}
.group:last-child{border-bottom:0}
h3{font-size:17px;line-height:1.4;margin:0}
ul,dl{margin:0;padding:0;list-style:none}
.can li{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:2px 24px;padding:5px 0}
.by{color:var(--soft);font-size:13.5px;line-height:1.75;display:flex;flex-wrap:wrap;gap:0 14px;align-content:start}
code{font:.88em/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere}
.by code{font-size:13px}
.by span{white-space:nowrap}
.final{color:var(--warn)}
.note{grid-column:1/-1;color:var(--warn);font-size:14.5px}
.plain{max-width:68ch;margin:18px 0 0;color:var(--soft)}
.limits{max-width:72ch;margin-top:14px}
.limits li{padding:7px 0 7px 20px;position:relative}
.limits li:before{content:"";position:absolute;left:0;top:1.15em;width:9px;height:2px;background:var(--accent)}
dt{font-weight:600}
dd{margin:0 0 16px;max-width:66ch}
dd:last-child{margin-bottom:0}
footer{margin-top:64px;color:var(--soft);font-size:14.5px;max-width:68ch}
@media (max-width:760px){.page{padding:24px 18px 56px}.group{grid-template-columns:minmax(0,1fr)}.can li{grid-template-columns:minmax(0,1fr);padding:7px 0}h2{margin-top:48px}nav.apps{margin-bottom:26px}}
"""

def page(app, d, recipes, names):
    def by(ref):
        if ref.startswith("ask:"): return "<span><code>%s</code></span>" % ref[4:]
        r = recipes.get(ref)
        return "<span%s><code>%s</code></span>" % (' class="final"' if r and r.get("risk") == "final" else "", ref)
    out = []; w = out.append
    w("<!DOCTYPE html>\n<!-- Written by checks/abilities.py from %s/abilities.json and the recipes. Change those, not this. -->" % app)
    w('<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">')
    w("<title>%s: what AbleHands can do</title>\n<style>%s</style>\n</head>\n<body>\n<div class=\"page\">" % (d["app"], STYLE.replace("ACC1", d["accent"][0]).replace("ACC2", d["accent"][1])))
    w('<nav class="apps" aria-label="Apps">' + "".join('<a href="../%s/abilities.html"%s>%s</a>' % (a, ' aria-current="page"' if a == app else "", n) for a, n in names) + "</nav>")
    proven = sum(1 for r in recipes.values() if r.get("verified"))
    w("<header>\n<h1>%s</h1>\n<p class=\"intro\">%s</p>" % (d["app"], text(d["intro"])))
    count = "" if not recipes else (" All %d recipes were run and checked on it." % proven if proven == len(recipes) else " %d of %d recipes %s run and checked on it." % (proven, len(recipes), "was" if proven == 1 else "were"))
    w('<p class="seen">Tried on %s, on one Mac.%s</p>\n</header>\n<main>' % (d["seen"], count))
    w("<section>\n<h2>What it can do</h2>")
    key = "Beside each line is the name of the recipe, command or question that does it."
    if any(r.get("risk") == "final" for r in recipes.values()): key += ' The ones <span class="final">in this color</span> delete, send, or close a document, and run only when you allow it.'
    w('<p class="key">%s</p>' % key)
    for g in d["abilities"]:
        w('<div class="group"><h3>%s</h3>\n<ul class="can">' % text(g["group"]))
        for item in g["items"]:
            w('<li><div>%s</div><div class="by">%s</div>%s</li>' % (text(item[0]), " ".join(map(by, item[1])), '<div class="note">%s</div>' % text(item[2]) if len(item) > 2 else ""))
        w("</ul></div>")
    if d.get("plumbing"): w('<p class="plain">%s</p>' % text(d["plumbing"]))
    w('</section>\n<section>\n<h2>Where it stops</h2>\n<ul class="limits">' + "\n".join("<li>%s</li>" % text(x) for x in d["limits"]) + "</ul>\n</section>")
    w("<section>\n<h2>What we learned</h2>")
    for g in d["learnings"]:
        w('<div class="group"><h3>%s</h3>\n<dl>' % text(g["group"]) + "\n".join("<dt>%s</dt><dd>%s</dd>" % (text(a), text(b)) for a, b in g["items"]) + "</dl></div>")
    w('</section>\n</main>\n<footer>The full notes are in <a href="SKILL.md">SKILL.md</a>%s. Buttons, menus and files are checked after each step, and a step that is not sure what it is touching stops.</footer>' % (" and the files in <code>reference/</code>" if os.path.isdir(os.path.join(root, app, "reference")) else ""))
    w("</div>\n</body>\n</html>")
    return "\n".join(out) + "\n"

data = {a: json.load(open(os.path.join(root, a, "abilities.json"))) for a in APPS}
for app in APPS:
    d = data[app]; recipes, commands, asks = there(app); real = set(recipes) | commands | asks
    said = {r for g in d["abilities"] for i in g["items"] for r in i[1]}
    for r in sorted(said - real): wrong.append("%s/abilities.json names %s, which does not exist" % (app, r))
    also = set(re.findall(r"`([\w-]+)`", d.get("plumbing", "")))
    for r in sorted(real - said - also - {"ask:" + x for x in also}): wrong.append("%s/abilities.json says nothing about %s" % (app, r))
    for g in d["abilities"]:
        for i in g["items"]:
            if any(r in recipes and not recipes[r].get("verified") for r in i[1]) and len(i) < 3: wrong.append('%s/abilities.json: "%s" uses a recipe never proven and has no note saying so' % (app, i[0]))
    new, f = page(app, d, recipes, [(a, data[a]["app"]) for a in APPS]), os.path.join(root, app, "abilities.html")
    old = open(f).read() if os.path.exists(f) else ""
    if look and old != new: wrong.append("%s/abilities.html is out of date: run checks/abilities.py" % app)
    elif not look and old != new: open(f, "w").write(new); print("wrote %s/abilities.html" % app)
for x in wrong: print(x)
print("%d pages, %d wrong" % (len(APPS), len(wrong)))
sys.exit(1 if wrong else 0)
