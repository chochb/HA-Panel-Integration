"""Mehrsprachige Meldungstexte der Prüfung.

Texte liegen je Sprache in ``messages/<sprache>.json`` (Schlüssel -> Vorlage mit {Platzhaltern}).
Eine weitere Sprache ist eine weitere Datei; fehlende Schlüssel fallen auf Englisch zurück.

Meldungen werden als Objekte gebaut und erst am Ende in die gewünschte Sprache übersetzt:
- ``M(code, **params)``: Vorlage ``code`` mit Platzhaltern (Werte: Text, Zahl oder wieder ein Objekt)
- ``LOC(wert)``: Text aus der Fähigkeitsliste der App – Zeichenkette oder {"en": …, "de": …}
- ``ACT(schlüssel)``: Name einer Aktion (tap_action → „Tippen“, icon_tap_action → „Tippen aufs Symbol“)
So bleibt die Kennung eines Befunds (für „Ignorieren“) unabhängig von der Sprache.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

FALLBACK = "en"
_DIR = Path(__file__).with_name("messages")
# Beim Import laden (HA importiert Integrationen außerhalb der Ereignisschleife).
CATALOGS: dict[str, dict[str, str]] = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(_DIR.glob("*.json"))}


def lang_of(language: str | None) -> str:
    """HA-Sprachcode (z. B. ``de``, ``en-GB``, ``pt_BR``) auf eine vorhandene Sprachdatei abbilden."""
    tag = (language or FALLBACK).replace("_", "-")
    if tag in CATALOGS:
        return tag
    base = tag.split("-")[0].lower()
    return base if base in CATALOGS else FALLBACK


def M(code: str, **params: Any) -> dict[str, Any]:
    return {"t": code, "p": {k: v if isinstance(v, dict) else str(v) for k, v in params.items()}}


def LOC(value: Any) -> dict[str, Any]:
    return {"loc": value}


def ACT(key: Any) -> dict[str, Any]:
    return {"act": str(key)}


def pick(value: Any, lang: str) -> str:
    """Text aus der Fähigkeitsliste: Zeichenkette (ältere Apps: Deutsch) oder Sprachobjekt."""
    if isinstance(value, dict):
        for k in (lang, lang.split("-")[0], FALLBACK):
            if isinstance(value.get(k), str):
                return value[k]
        return next((v for v in value.values() if isinstance(v, str)), "")
    return "" if value is None else str(value)


_ACTS = ("double_tap_action", "tap_action", "hold_action")  # double zuerst: endet ebenfalls auf _tap_action


def _act(key: str, lang: str) -> str:
    for k in _ACTS:
        base = M("act_" + k)
        if key == k:
            return render(base, lang)
        if key.endswith("_" + k):
            part = key[: -len(k) - 1]
            if part in ("icon", "button"):
                return render(M(f"act_on_{part}", act=base), lang)
            return render(M("act_on_other", act=base, part=part), lang)
    return key


def render(msg: Any, lang: str) -> str:
    """Meldungsobjekt in Text der Sprache ``lang`` (Ergebnis von :func:`lang_of`)."""
    if msg is None:
        return ""
    if isinstance(msg, dict):
        if "loc" in msg:
            return pick(msg["loc"], lang)
        if "act" in msg:
            return _act(msg["act"], lang)
        if "t" in msg:
            code = msg["t"]
            tpl = CATALOGS.get(lang, {}).get(code) or CATALOGS.get(FALLBACK, {}).get(code) or code
            params = {k: render(v, lang) for k, v in (msg.get("p") or {}).items()}
            try:
                return tpl.format(**params)
            except (KeyError, IndexError, ValueError):
                return tpl
    return str(msg)


def text(lang: str | None, code: str, **params: Any) -> str:
    """Kurzform: Vorlage direkt in Text (für Texte außerhalb der Befunde)."""
    return render(M(code, **params), lang_of(lang))


def _key_form(msg: Any) -> Any:
    # Texte aus der Fähigkeitsliste gehören nicht zur Kennung: sie ändern sich mit App-Version und Sprache.
    if isinstance(msg, dict):
        if "loc" in msg:
            return {"loc": "*"}
        return {k: _key_form(v) for k, v in msg.items()}
    return msg


def msg_key(msg: Any) -> str:
    """Sprachunabhängige Kennung einer Meldung (ohne die Texte aus der Fähigkeitsliste)."""
    return json.dumps(_key_form(msg), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
