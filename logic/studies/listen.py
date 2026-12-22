#!/usr/bin/env python3
"""listen.py [--model NAME] [--ask "QUESTION"] FILE.wav ...   asks a model that can hear what is in a render.
listen.py --models   lists the models the key may use.

A second opinion on what loudness numbers cannot show (which instrument, which playing style).
It is a loose description, not a measurement: trust it only for the kinds of question it has
answered right on renders whose answer was known (see studies/README.md).

Each file is sent to Google's Gemini service, shrunk first to mono 16-bit 22 kHz. The key is read
from the Mac's keychain and never printed; put one there yourself (made at aistudio.google.com/apikey):
    security add-generic-password -s AbleHands.gemini -a gemini-api-key -w
Another keychain item can be named with the settings gemini_keychain and gemini_model."""
import base64, json, os, subprocess, sys, tempfile, urllib.error, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
API = "https://generativelanguage.googleapis.com/v1beta"
ASK = """This is a short render from a music program: a few single notes, with silence around them.
List each note you hear in order. For each: about when it starts (seconds), the instrument, how it is
played (for example sustained, staccato, pizzicato, tremolo, trill, vibrato, growl), and whether it is
short or long. Say plainly what you are not sure of. No introduction."""

def setting(key, default):
    env = os.environ.get("HANDS_" + key.upper())
    if env: return env
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    for name in ("settings.local.json", "settings.json"):
        try:
            value = json.load(open(os.path.join(here, name))).get(key)
            if value: return value
        except FileNotFoundError: pass
    return default

def key():
    r = subprocess.run(["security", "find-generic-password", "-s", setting("gemini_keychain", "AbleHands.gemini"), "-a", "gemini-api-key", "-w"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip(): sys.exit("No Gemini key in the keychain. See the top of this file.")
    return r.stdout.strip()

def call(url, k, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={"content-type": "application/json", "x-goog-api-key": k})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Gemini said {e.code}: {e.read().decode()[:400]}")

def small(path):
    out = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@22050", "-c", "1", path, out], check=True)
    data = open(out, "rb").read(); os.unlink(out); return data

def main():
    args = sys.argv[1:]
    def opt(name, default):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    model = opt("--model", setting("gemini_model", "gemini-4-carbon")); ask = opt("--ask", ASK)
    if "--models" in args:
        for m in call(f"{API}/models?pageSize=200", key()).get("models", []):
            if "generateContent" in m.get("supportedGenerationMethods", []): print(m["name"].replace("models/", ""), "-", m.get("displayName", ""))
        return
    if not args: sys.exit(__doc__)
    k = key()
    for path in args:
        audio = base64.b64encode(small(path)).decode()
        got = call(f"{API}/models/{model}:generateContent", k, dict(contents=[dict(parts=[dict(text=ask), dict(inline_data=dict(mime_type="audio/wav", data=audio))])]))
        try: said = "".join(p.get("text", "") for p in got["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError): said = "no answer: " + json.dumps(got)[:300]
        print(f"== {os.path.basename(path)}  (heard by {model}; a loose description, not a measurement)\n{said.strip()}\n")

if __name__ == "__main__": main()
