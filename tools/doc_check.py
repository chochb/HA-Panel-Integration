"""Static documentation check (wiki, READMEs, help links, UI paths, screenshots).

python3 tools/doc_check.py [--app ../HA-Panel] [--json out.json] [--md out.md]

Reports only, changes nothing. Severity: error = broken for users (missing page/image/anchor),
warn = probably outdated or untranslated, info = hint for the visual review.
Runs without network and without Home Assistant; the visual part (screenshots vs. live panel)
is done separately by the documentation check routine.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "docs/wiki"
IMG = ROOT / "docs/images"
FRONT = ROOT / "custom_components/hapanel/frontend"
PANEL = FRONT / "hapanel-panel.js"
LANGS = ["en", "de", "fr", "nl", "es", "it", "pl"]
SPEC = ROOT / "tools/docshots/spec.json"  # screenshot spec (marker texts = German UI labels)

# frequent German words that should not appear in other languages (outside code)
GERMAN = re.compile(r"\b(und|oder|nicht|Einstellungen|Bereich|Schoner|Anzeige|Bildschirm|wird|werden|über|für|mit dem|bei der)\b")
PATH_SEG_ALLOW = {"ha panel", "ha", "home assistant", "settings", "einstellungen", "marketplace", "hacs", "android"}

# first segment of HA's / Android's own settings paths (not the HA Panel page) in all wiki languages
SETTINGS_WORDS = {"settings", "einstellungen", "android-einstellungen", "paramètres", "instellingen", "android-instellingen",
                  "ajustes", "impostazioni", "ustawienia", "android"}

findings: list[dict] = []


def add(sev: str, kind: str, where: str, msg: str) -> None:
    findings.append({"sev": sev, "kind": kind, "where": where, "msg": msg})


def page_lang(p: Path) -> tuple[str, str]:
    parts = p.name[:-3].split(".")
    return (parts[0], parts[1]) if len(parts) == 2 and parts[1] in LANGS else (parts[0], "en")


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def slug(h: str) -> str:
    h = re.sub(r"[*_`]", "", h.strip().lower())
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")


def anchors(text: str) -> set[str]:
    a = set(re.findall(r'<a id="([^"]+)"', text))
    a |= {slug(h) for h in re.findall(r"^#+\s+(.+)$", text, flags=re.M)}
    return a


APP: Path | None = None  # HA-Panel checkout (--app): its settings texts count as UI labels too


def app_labels() -> dict[str, set[str]]:
    """Android app strings that the app code really uses (R.string.x), per wiki language.

    The display's own settings page lives in the app, so wiki paths like
    "System › Advanced › Turn the display off" must be checked against these, not only the panel catalogs.
    Unused leftovers (e.g. an old card name still in the XML) are ignored on purpose.
    """
    out: dict[str, set[str]] = {}
    if not APP:
        return out
    src = APP / "app/src/main"
    used: set[str] = set()
    for f in (src / "java").rglob("*.kt"):
        used |= set(re.findall(r"R\.string\.(\w+)", f.read_text(errors="ignore")))
    for lang in LANGS:
        d = src / ("res/values" if lang == "en" else f"res/values-{lang}")
        vals: set[str] = set()
        for x in d.glob("*.xml") if d.is_dir() else []:
            for name, val in re.findall(r'<string name="(\w+)"[^>]*>(.*?)</string>', x.read_text(errors="ignore"), re.S):
                if name in used:
                    vals.add(val.strip().strip('"').replace("\\'", "'").lower())
        out[lang] = vals
    return out


def catalogs() -> dict[str, set[str]]:
    """UI labels per language (de = catalog keys, others = values) plus used app strings."""
    out: dict[str, set[str]] = {}
    en = json.loads((FRONT / "i18n/en.json").read_text())
    out["de"] = {k.lower() for k in en}
    for lang in LANGS:
        if lang == "de":
            continue
        f = FRONT / f"i18n/{lang}.json"
        if f.exists():
            out[lang] = {v.lower() for v in json.loads(f.read_text()).values() if isinstance(v, str)}
    for lang, vals in app_labels().items():
        out.setdefault(lang, set()).update(vals)
    return out


def git_date(path: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", str(path)],
                              capture_output=True, text=True, check=False).stdout.strip()
    except OSError:
        return ""


def check_wiki() -> None:
    pages: dict[str, dict[str, Path]] = {}
    for p in sorted(WIKI.glob("*.md")):
        base, lang = page_lang(p)
        pages.setdefault(base, {})[lang] = p
    cats = catalogs()
    used_imgs: set[str] = set()
    for base, by_lang in pages.items():
        if base.startswith("_"):
            continue
        for lang in LANGS:
            if lang not in by_lang:
                add("error", "wiki-sprache", base, f"Sprache {lang} fehlt")
        ref_imgs = None
        ref_anchors = None
        for lang, p in by_lang.items():
            text = p.read_text()
            where = p.name
            # images
            imgs = re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)|<img[^>]+src=\"([^\"]+)\"", text)
            norm = set()
            for a, b in imgs:
                src = a or b
                if src.startswith("http"):
                    continue
                target = (p.parent / src).resolve()
                used_imgs.add(str(target))
                if not target.exists():
                    add("error", "bild-fehlt", where, src)
                norm.add(re.sub(r"\.(de|fr|nl|es|it|pl)(\.\w+)$", r"\2", src))
            if ref_imgs is None:
                ref_imgs = norm
            elif norm != ref_imgs:
                diff = sorted(norm ^ ref_imgs)
                add("warn", "wiki-bilder-abweichend", where, "andere Bilder als Englisch: " + ", ".join(diff[:6]))
            # anchors parity (help anchors must exist in every language)
            ids = set(re.findall(r'<a id="([^"]+)"', text))
            if ref_anchors is None:
                ref_anchors = ids
            elif ids != ref_anchors:
                add("error", "anker-abweichend", where, "Anker fehlen/zu viel: " + ", ".join(sorted(ids ^ ref_anchors)))
            # links to other pages + anchors
            for link in re.findall(r"\]\(([^)\s]+)\)", text):
                if link.startswith(("http", "#", "mailto:")) or re.search(r"\.(png|jpe?g|svg|webp|gif)$", link):
                    if link.startswith("#") and link[1:] not in anchors(text):
                        add("error", "anker-kaputt", where, link)
                    continue
                file, _, anchor = link.partition("#")
                target = p.parent / file
                if not target.exists():
                    add("error", "link-kaputt", where, link)
                elif anchor and anchor not in anchors(target.read_text()):
                    add("error", "anker-kaputt", where, link)
            # German leftovers in other languages
            if lang != "de":
                body = strip_code(text)
                hits = sorted(set(GERMAN.findall(body)))
                if lang == "en":
                    hits = [h for h in hits if h not in {"mit dem"}]
                if len(hits) >= 2:
                    add("warn", "deutsch-in-fremdsprache", where, ", ".join(hits[:8]))
            # UI paths "A › B › C": every segment should be a current UI label
            cat = cats.get(lang)
            if cat:
                for m in re.finditer(r"(\*\*|\*)(?![\s*])([^*\n]+?)(?<!\s)\1", strip_code(text)):
                    path = m.group(2)
                    if "›" not in path:
                        continue
                    segs = [s.strip(" *_") for s in path.split("›")]
                    first = segs[0].lower()
                    # only paths inside the HA Panel page; HA's own settings (Devices & services, Repairs …) are skipped
                    if first.split()[0] in SETTINGS_WORDS or not (first.startswith("ha panel") or first in cat):
                        continue
                    for seg in segs:
                        low = seg.lower()
                        if seg and low not in cat and low not in PATH_SEG_ALLOW and not low.startswith("ha panel") and len(seg) < 40:
                            add("warn", "weg-unbekannt", where, f"„{seg}“ in „{path.strip()}“")
    # unused images
    for f in (IMG / "wiki").rglob("*"):
        if f.is_file() and f.suffix in {".jpg", ".png", ".svg", ".webp", ".gif"} and str(f.resolve()) not in used_imgs:
            add("info", "bild-unbenutzt", str(f.relative_to(ROOT)), "")
    # language variants of screenshots
    for f in (IMG / "wiki").glob("*-setup.jpg"):
        for lang in LANGS[1:]:
            if not f.with_name(f"{f.stem}.{lang}.jpg").exists():
                add("warn", "bild-sprache-fehlt", f.name, lang)


def check_sync() -> None:
    dst = FRONT / "wiki"
    for f in WIKI.glob("*.md"):
        g = dst / f.name
        if not g.exists() or g.read_bytes() != f.read_bytes():
            add("error", "wiki-nicht-gesynct", f.name, "python3 tools/sync_wiki.py ausführen")


def check_panel_links() -> None:
    js = PANEL.read_text()
    for target in sorted(set(re.findall(r'wiki:\s*"([^"]+)"', js))):
        page, _, anchor = target.partition("#")
        for lang in LANGS:
            p = WIKI / (f"{page}.md" if lang == "en" else f"{page}.{lang}.md")
            if not p.exists():
                add("error", "hilfe-link-kaputt", target, f"Seite {p.name} fehlt")
            elif anchor and anchor not in anchors(p.read_text()):
                add("error", "hilfe-link-kaputt", target, f"Anker fehlt in {p.name}")
    # cards without help chip (info for the review)
    for m in re.finditer(r'this\._card\(this\._t\("([^"]+)"\)\s*,\s*(null|\{[^}]*\})', js):
        opts = m.group(2)
        if "help" not in opts and "wiki" not in opts:
            add("info", "karte-ohne-hilfe", m.group(1), "")


def check_translations() -> None:
    en = json.loads((FRONT / "i18n/en.json").read_text())
    for lang in LANGS:
        if lang in {"de"}:
            continue
        f = FRONT / f"i18n/{lang}.json"
        if not f.exists():
            add("error", "tooltip-sprache", lang, "Katalog fehlt")
            continue
        cat = json.loads(f.read_text())
        same = [k for k, v in cat.items() if v == k and len(k) > 25 and GERMAN.search(k)]
        for k in same[:20]:
            add("warn", "tooltip-unübersetzt", lang, k[:80])
        missing = [k for k in en if k not in cat]
        if missing:
            add("warn", "tooltip-fehlt", lang, f"{len(missing)} Texte fehlen, z. B. „{missing[0][:60]}“")


def check_readmes(app: Path | None) -> None:
    for repo in [ROOT] + ([app] if app else []):
        for name in ("README.md", "README.de.md"):
            p = repo / name
            if not p.exists():
                add("error", "readme-fehlt", f"{repo.name}/{name}", "")
                continue
            text = p.read_text()
            for link in re.findall(r"\]\(([^)\s]+)\)|src=\"([^\"]+)\"", text):
                link = link[0] or link[1]
                raw = re.match(r"https://(?:raw\.githubusercontent\.com|github\.com)/chochb/HA-Panel-Integration/(?:raw/|blob/)?main/(.+)", link, re.I)
                if raw:
                    file, _, anchor = raw.group(1).partition("#")
                    target = ROOT / file
                    if not target.exists() or (anchor and target.suffix == ".md" and anchor not in anchors(target.read_text())):
                        add("error", "readme-link-kaputt", f"{repo.name}/{name}", link)
                    continue
                if link.startswith(("http", "#", "mailto:")):
                    continue
                if not (repo / link.split("#")[0]).exists():
                    add("error", "readme-link-kaputt", f"{repo.name}/{name}", link)
            if name == "README.md" and GERMAN.findall(strip_code(text)).__len__() > 5:
                add("warn", "deutsch-in-fremdsprache", f"{repo.name}/{name}", "viele deutsche Wörter")


def check_screenshots() -> None:
    panel_date = git_date(PANEL)
    if SPEC.exists():
        spec = json.loads(SPEC.read_text())
        js = PANEL.read_text()
        labels = set(re.findall(r'_t\("([^"]+)"', js))

        def texts(v, key=""):
            if isinstance(v, dict):
                for k, x in v.items():
                    yield from texts(x, k)
            elif isinstance(v, list):
                for x in v:
                    yield from texts(x, key)
            elif isinstance(v, str) and re.search(r"marker|text|label|card|row|area|bereich", key, re.I):
                yield v
        for t in sorted(set(texts(spec))):
            if len(t) > 2 and t not in labels and t not in js:
                add("warn", "screenshot-marker-veraltet", "tools/docshots/spec.json", f"UI-Text „{t}“ gibt es im Panel nicht mehr")
    else:
        add("info", "screenshot-spec-fehlt", str(SPEC.relative_to(ROOT)), "Marker-Prüfung übersprungen")
    old = [f.name for f in sorted((IMG / "wiki").glob("*-setup.jpg")) if (d := git_date(f)) and panel_date and d < panel_date]
    if old:
        add("info", "screenshot-älter-als-panel", f"{len(old)} Bilder", f"Panel zuletzt geändert {panel_date}: " + ", ".join(old))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", type=Path, help="checkout of chochb/HA-Panel (for its READMEs)")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args()
    global APP
    APP = a.app
    check_wiki()
    check_sync()
    check_panel_links()
    check_translations()
    check_readmes(a.app)
    check_screenshots()
    order = {"error": 0, "warn": 1, "info": 2}
    findings.sort(key=lambda f: (order[f["sev"]], f["kind"], f["where"]))
    counts = {s: sum(f["sev"] == s for f in findings) for s in order}
    lines = [f"# Doku-Check ({counts['error']} Fehler, {counts['warn']} Warnungen, {counts['info']} Hinweise)", ""]
    for f in findings:
        lines.append(f"- **{f['sev']}** `{f['kind']}` {f['where']}: {f['msg']}".rstrip(": "))
    report = "\n".join(lines) + "\n"
    if a.json:
        a.json.write_text(json.dumps({"counts": counts, "findings": findings}, ensure_ascii=False, indent=1))
    if a.md:
        a.md.write_text(report)
    if not a.json and not a.md:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
