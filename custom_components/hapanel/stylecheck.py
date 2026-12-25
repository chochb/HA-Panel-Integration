"""Stil-Prüfung nach dem Stil-Standard der App (``capabilities["style"]``, aus assets/style-standard.json).

Reines Python ohne HA-Abhängigkeit. Prüft card_mod-Stile und Bubble-``styles`` einer Karte und liefert, was
außerhalb des Standards liegt (Eigenschaften, Selektoren, Vorlagen). Was darin liegt, wird nicht gemeldet.
"""

from __future__ import annotations

import json
import re
from typing import Any

# js-einfach wie JsLite in der App: LINKS OP RECHTS ? A : B
_OPERAND = r"(?:state|entity\.state|entity\.attributes\.\w+|attributes\.\w+|hass\.states\[['\"][\w.]+['\"]\]\.(?:state|attributes\.\w+))"
_LIT = r"(?:'[^']*'|\"[^\"]*\"|`[^`]*`|-?\d+(?:\.\d+)?|true|false)"
SIMPLE_JS = re.compile(rf"^\s*{_OPERAND}\s*(?:===|!==|==|!=|>=|<=|>|<)\s*{_LIT}\s*\?\s*{_LIT}\s*:\s*{_LIT}\s*$")


# Muster, die die App als native Option umsetzt: was zum Muster gehört, liegt nicht außerhalb des Standards
POPUP_TOP = re.compile(r"\.bubble-pop-up[^{]*\{[^}]*\btop:\s*0")
PATTERN_COVERS = {
    "popup-top": {"prop": {"top", "bottom", "transform"}, "sel": {".bubble-pop-up .bubble-pop-up-background"}},
}


def _norm_sel(s: str) -> str:
    s = re.sub(r":host\([^)]*\)", ":host(…)", s)
    s = re.sub(r":not\([^)]*\)", "", s)
    s = re.sub(r"\.(is|has)-[\w-]+", "", s)
    s = re.sub(r"\.bubble-sub-button-\d+\b", ".bubble-sub-button-N", s)
    s = re.sub(r":nth-child\(\s*\d+\s*\)", ":nth-child(N)", s)
    return re.sub(r"\s+", " ", s).strip()


def _props(body: str, out: set[str]) -> None:
    for decl in body.split(";"):
        if ":" in decl:
            p = decl.split(":", 1)[0].strip().lower()
            if p and re.fullmatch(r"-{0,2}[\w-]+", p):
                out.add("--*" if p.startswith("--") else p)


def _strip_at_blocks(c: str) -> str:
    """``@keyframes``/``@media`` & Co. samt verschachtelter Blöcke entfernen (ab 3.0.3b1, Int#40).

    Keyframe-Schritte (``0%``, ``50%``) sind keine Selektoren; welche Eigenschaften darin animiert werden, entscheidet
    die App (nicht lesbare werden still übergangen), deshalb meldet die Prüfung sie nicht.
    """
    out: list[str] = []
    i = 0
    while i < len(c):
        at = c.find("@", i)
        if at < 0:
            out.append(c[i:])
            break
        brace = c.find("{", at)
        semi = c.find(";", at)
        if brace < 0 or (0 <= semi < brace):  # @import …; o. ä.
            end = semi + 1 if semi >= 0 else len(c)
            out.append(c[i:at])
            i = end
            continue
        out.append(c[i:at])
        lvl, k = 0, brace
        while k < len(c):
            if c[k] == "{":
                lvl += 1
            elif c[k] == "}":
                lvl -= 1
                if lvl == 0:
                    break
            k += 1
        i = k + 1
    return "".join(out)


def analyze(css: str) -> dict[str, set[str]]:
    """CSS-Text → Selektoren, Eigenschaften, Vorlagen (jinja, js-einfach, js-komplex)."""
    found: dict[str, set[str]] = {"sel": set(), "prop": set(), "tpl": set(), "pattern": set()}
    if "{{" in css or "{%" in css:
        found["tpl"].add("jinja")
    for expr in re.findall(r"\$\{([^{}]*)\}", css):
        found["tpl"].add("js-einfach" if SIMPLE_JS.match(expr) else "js-komplex")
    c = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    c = re.sub(r"\{%.*?%\}", "", c, flags=re.S)
    c = re.sub(r"\{\{.*?\}\}", "X", c, flags=re.S)
    c = re.sub(r"\$\{[^{}]*\}", "X", c)
    c = _strip_at_blocks(c)
    if POPUP_TOP.search(c) and "translate" in c:
        found["pattern"].add("popup-top")
    if "{" not in c:  # card_mod ohne Selektor: Deklarationen gelten für ha-card
        _props(c, found["prop"])
        return found
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", c):
        sel = sel.strip()
        if not sel or sel.startswith("@"):
            continue
        for s in sel.split(","):
            if s.strip():
                found["sel"].add(_norm_sel(s))
        _props(body, found["prop"])
    return found


def extend(standard: dict[str, Any], source: str, ext: Any) -> dict[str, Any]:
    """Stil-Standard um die Angaben einer Kartenspezifikation erweitern (ab 3.1.3b3, App-Spec ``style``:
    ``selectors``/``properties``, die nur diese Karte nachbildet, z. B. m3-nav-card ``.item:last-child``)."""
    if not isinstance(ext, dict):
        return standard
    sels = {**((standard.get("selectors") or {}).get(source) or {}), **{s: "" for s in ext.get("selectors") or [] if isinstance(s, str)}}
    return {
        **standard,
        "properties": [*(standard.get("properties") or []), *(p for p in ext.get("properties") or [] if isinstance(p, str))],
        "selectors": {**(standard.get("selectors") or {}), source: sels},
    }


_FEATURE_ELEM = re.compile(r"^(hui-[a-z0-9-]+-card-feature|[a-z0-9-]+-feature)\$$")


def _seg(key: str) -> str:
    """Glied eines Shadow-Pfads vereinheitlichen: ``hui-card-features $`` → ``hui-card-features$``."""
    k = key.strip()
    return re.sub(r"\s+\$$", "$", k)


def _seg_matches(pattern: str, seg: str) -> bool:
    if pattern == "<feature>$":
        return bool(_FEATURE_ELEM.match(seg)) and seg not in ("hui-card-feature$", "hui-card-features$")
    return pattern == seg


def nested_outside(standard: dict[str, Any], style: dict[str, Any]) -> list[str]:
    """Verschachtelte card_mod-Pfade (``style`` als Objekt), die die App nicht übernimmt (Anzeige: erstes Glied)."""
    allowed = (standard.get("nested") or {}).get("card_mod") if isinstance(standard.get("nested"), dict) else None
    if not isinstance(allowed, dict):
        return sorted(k for k in style if isinstance(k, str) and k != ".")
    patterns = [p.split("/") for p in allowed if isinstance(p, str)]
    out: set[str] = set()

    def ok(path: list[str]) -> bool:
        return any(len(p) == len(path) and all(_seg_matches(a, b) for a, b in zip(p, path)) for p in patterns)

    def walk(node: Any, path: list[str]) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                if isinstance(k, str):
                    walk(v, [*path, _seg(k)])
        elif path and not ok(path):
            out.add(" › ".join(path))

    for k, v in style.items():
        if isinstance(k, str) and k != ".":
            walk(v, [_seg(k)])
    return sorted(out)


def outside(standard: dict[str, Any], source: str, value: Any) -> dict[str, list[str]]:
    """Einträge außerhalb des Standards für ``source`` (card_mod | bubble); leere Listen, wenn alles passt."""
    res: dict[str, list[str]] = {"prop": [], "sel": [], "tpl": [], "nested": []}
    if source == "card_mod":
        style = value.get("style") if isinstance(value, dict) else None
        if isinstance(style, dict):
            # verschachtelte card-mod-Stile (Shadow-DOM-Pfade mit $): nur die Pfade, die die App nennt (ab 3.2.4b4,
            # Stil-Standard ``nested``), sonst alle außer "."
            res["nested"] = nested_outside(standard, style)
            css = style.get(".") if isinstance(style.get("."), str) else ""
        else:
            css = style if isinstance(style, str) else ""
    else:
        css = value if isinstance(value, str) else json.dumps(value)
    if not css.strip():
        return res
    found = analyze(css)
    props = set(standard.get("properties") or [])
    sels = set((standard.get("selectors") or {}).get(source) or {})
    if source == "card_mod":
        sels |= {"ha-card", ":host"}
    tpls = set(standard.get("templates") or {})
    for pat in found["pattern"] & set(standard.get("patterns") or {}):
        props |= PATTERN_COVERS.get(pat, {}).get("prop", set())
        sels |= PATTERN_COVERS.get(pat, {}).get("sel", set())
    res["prop"] = sorted(p for p in found["prop"] if p not in props)
    res["sel"] = sorted(s for s in found["sel"] if s not in sels)
    res["tpl"] = sorted(t for t in found["tpl"] if t not in tpls or (source == "card_mod" and t.startswith("js")))
    return res
