"""Wiki-Seiten (alle Sprachen): alles nach „Typische Fälle“ zugeklappt unter „Im Detail“ (ab 3.3.0a5).
Hilfe-Abschnitte (<!-- help:x --> … <!-- /help:x -->) und H2-Abschnitte werden zu <details>, Anker wandern mit hinein.
usage: collapse.py <wiki-dir>   (idempotent)"""
import re, sys
from pathlib import Path
CASES = {"Typische Fälle", "Typical setups", "Typical situations", "Cas typiques", "Typische situaties", "Casos típicos", "Casi tipici", "Typowe sytuacje", "Typowe przypadki"}
DETAIL = {"de": "Im Detail", "en": "In detail", "fr": "En détail", "nl": "In detail", "es": "En detalle", "it": "Nel dettaglio", "pl": "Szczegóły"}
ANCHOR = re.compile(r'^<a id="[\w-]+"></a>\s*$')

def summary(t):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", t.strip())

def units(lines):
    """Rest der Seite in Einheiten: ("help"|"h2"|"raw", zeilen)."""
    out, i, n = [], 0, len(lines)
    def code_aware_until(i, stop):
        code = False
        while i < n:
            l = lines[i]
            if l.startswith("```") or l.lstrip().startswith("```"): code = not code
            elif not code and stop(i): return i
            i += 1
        return n
    def starts_unit(j):
        l = lines[j]
        if l.startswith("<!-- help:") or l.startswith("## ") or l.startswith("<details"): return True
        if ANCHOR.match(l):  # Anker vor einer Einheit gehören zu ihr
            k = j
            while k < n and (ANCHOR.match(lines[k]) or not lines[k].strip()): k += 1
            return k < n and (lines[k].startswith("## ") or lines[k].startswith("<details") or lines[k].startswith("<!-- help:"))
        return False
    while i < n:
        if not lines[i].strip(): i += 1; continue
        l = lines[i]
        if l.startswith("<!-- help:"):
            name = re.match(r"<!-- help:([\w-]+) -->", l).group(1)
            end = next(k for k in range(i, n) if lines[k].strip() == f"<!-- /help:{name} -->")
            out.append(("help", lines[i:end + 1])); i = end + 1; continue
        # Anker sammeln
        anchors = []
        while i < n and (ANCHOR.match(lines[i]) or (anchors and not lines[i].strip())):
            if lines[i].strip(): anchors.append(lines[i])
            i += 1
        if i >= n: out.append(("raw", anchors)); break
        l = lines[i]
        if l.startswith("<details"):
            depth, k = 0, i
            while k < n:
                if lines[k].lstrip().startswith("<details"): depth += 1
                if lines[k].strip().startswith("</details>"):
                    depth -= 1
                    if depth == 0: break
                k += 1
            out.append(("raw", anchors + lines[i:k + 1])); i = k + 1; continue
        if l.startswith("## "):
            end = code_aware_until(i + 1, starts_unit)
            out.append(("h2", anchors + lines[i:end])); i = end; continue
        end = code_aware_until(i + 1, starts_unit)
        out.append(("raw", anchors + lines[i:end])); i = end
    return out

def details(title, anchors, body):
    body = list(body)
    while body and not body[0].strip(): body.pop(0)
    while body and not body[-1].strip(): body.pop()
    return [f"<details><summary>{summary(title)}</summary>", *anchors, "", *body, "", "</details>"]

def convert(kind, ls):
    if kind == "help":
        head, tail = ls[0], ls[-1]
        inner = ls[1:-1]
        if inner and inner[0].startswith("<details"): return ls  # schon umgebaut
        anchors = [x for x in inner if ANCHOR.match(x)]
        rest = [x for x in inner if not ANCHOR.match(x)]
        h = next(k for k, x in enumerate(rest) if x.startswith("## "))
        return [head, *details(rest[h][3:], anchors, rest[h + 1:]), tail]
    if kind == "h2":
        k = next(j for j, x in enumerate(ls) if x.startswith("## "))
        anchors = [x for x in ls[:k] if ANCHOR.match(x)]
        return details(ls[k][3:], anchors, ls[k + 1:])
    return ls

def process(f, lang):
    s = f.read_text(); lines = s.rstrip("\n").split("\n")
    code = False; ci = None
    for k, l in enumerate(lines):
        if l.lstrip().startswith("```"): code = not code
        elif not code and l.startswith("## ") and l[3:].strip() in CASES: ci = k; break
    if ci is None: return False
    # Ende des Abschnitts „Typische Fälle“: Tabelle + folgende Absätze bis zur nächsten Einheit
    k = ci + 1
    while k < len(lines) and not (lines[k].startswith("## ") or lines[k].startswith("<!-- help:") or lines[k].startswith("<details") or ANCHOR.match(lines[k])): k += 1
    head, rest = lines[:k], lines[k:]
    while head and not head[-1].strip(): head.pop()
    us = [u for u in units(rest) if not (u[0] == "h2" and next(x for x in u[1] if x.startswith("## "))[3:].strip() in set(DETAIL.values()))]
    # „Im Detail“ ohne eigenen Inhalt (nur Anker davor) fällt weg; seine Anker bleiben als raw erhalten
    body = []
    prev = None
    for kind, ls in us:
        c = convert(kind, ls)
        # loser Inhalt direkt nach einem Abschnitt (z. B. Tabelle hinter einem Hilfe-Block) gehört in dessen Kasten
        if kind == "raw" and prev in ("help", "h2") and c and not ANCHOR.match(c[0]) and not c[0].startswith("<details"):
            k = max(j for j, x in enumerate(body) if x == "</details>")
            body[k:k] = c + [""]
            continue
        if c: body += c + [""]
        prev = kind
    out = head + ["", f"## {DETAIL[lang]}", ""] + body
    new = "\n".join(out).rstrip("\n") + "\n"
    new = re.sub(r"\n{3,}", "\n\n", new)
    if new != s: f.write_text(new); return True
    return False

if __name__ == "__main__":
    d = Path(sys.argv[1]); n = 0
    for f in sorted(d.glob("*.md")):
        if f.name.startswith("_"): continue
        m = re.match(r"^(.*?)(?:\.(de|fr|nl|es|it|pl))?\.md$", f.name)
        n += process(f, m.group(2) or "en")
    print(n, "changed")
