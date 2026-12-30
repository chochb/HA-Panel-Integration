"""Write the help sections (former help windows of the HA Panel page) into the wiki pages.

Texts: tools/wiki_help.json (snapshot, 7 languages). Graphics: docs/images/wiki/help/<name>[.<lang>].svg.
Each section is a block between <!-- help:<anchor> --> and <!-- /help:<anchor> --> with a fixed anchor
<a id="<anchor>"></a>, so the panel can open it in every language. Run again after editing the JSON.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "docs/wiki"
CARDS = json.loads((ROOT / "tools/wiki_help.json").read_text())
LANGS = ["en", "de", "fr", "nl", "es", "it", "pl"]

# page -> [(anchor, card, [graphics])]
PAGES = {
    "Screen": [("timing", "Ohne Berührung", ["timeline"]), ("wake", "Aufwecken und wach halten", ["wake", "presencescreen"]),
               ("brightness", "Helligkeit", ["lux"])],
    "Screensaver": [("screensaver", "Bildschirmschoner", []), ("photos", "Fotos", ["phases", "glass"]),
                    ("contents", "Inhalte", []), ("touch", "Tippen und Wischen im Schoner", [])],
    "Thermostat": [("thermostat", "Thermostat", ["thermo"]), ("schedule", "Zeitplan", ["day"])],
    "Notifications": [("live-badges", "Live-Badges", ["badges"])],
    "Presence": [("sensors", "Anwesenheit", ["presence"])],
    "Battery-Automation": [("limits", "Akkuautomatik", ["battery"])],
    "Features": [("hardware", "Hardware", []), ("voice", "Sprachassistent", [])],
    "Display-Settings": [("view", "Ansicht", []), ("dashboard", "Dashboard", ["style"]), ("gestures", "Gesten und Tasten", [])],
    "Stargate-and-Uninstall": [("remote-maintenance", "Fernwartung", [])],
}


def block(anchor, card, gfx, lang):
    c = CARDS[card][lang]
    suf = "" if lang == "en" else "." + lang
    out = [f"<!-- help:{anchor} -->", f'<a id="{anchor}"></a>', "", f"## {c['title']}", ""]
    for g in gfx:
        out += [f"![{c['title']}](../images/wiki/help/{g}{suf}.svg)", ""]
    for p in c["paras"]:
        out += [p, ""]
    out.append(f"<!-- /help:{anchor} -->")
    return "\n".join(out)


def apply(page, lang):
    f = WIKI / (page + ("" if lang == "en" else "." + lang) + ".md")
    s = f.read_text()
    s = re.sub(r"\n*<!-- help:([\w-]+) -->.*?<!-- /help:\1 -->\n*", "\n\n", s, flags=re.S)
    blocks = "\n\n".join(block(a, c, g, lang) for a, c, g in PAGES[page])
    m = re.search(r"^<details>", s, re.M)
    s = (s[:m.start()].rstrip("\n") + "\n\n" + blocks + "\n\n" + s[m.start():]) if m else s.rstrip("\n") + "\n\n" + blocks + "\n"
    f.write_text(s)


if __name__ == "__main__":
    # ab 3.3.0a5: die Hilfe-Abschnitte werden direkt im Wiki gepflegt (zugeklappt unter „Im Detail“, siehe
    # tools/wiki_collapse.py); wiki_help.json ist ein älterer Stand. Nur mit --force neu schreiben.
    import sys
    if "--force" not in sys.argv:
        sys.exit("wiki_help.json is older than the wiki pages – edit docs/wiki directly (or run with --force)")
    for page in PAGES:
        for lang in LANGS:
            apply(page, lang)
    print(len(PAGES) * len(LANGS), "pages")
