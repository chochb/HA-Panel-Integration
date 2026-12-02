"""Gesten-Builder (ab 0.61.0, HP-108): Gesten und Kombinationen je Display in der Konfigseite anlegen und zuordnen.

Eine Kombination ist eine Folge von Grundgesten (Token wie in der App: tap1, long2, left1, fromleft1 …) mit Name
und Aktion. Aktionen:
- App-Funktionen: restart, settings, home, reconnect, saver (Schoner zeigen), screen_off (Bildschirm aus)
- ha: nur Ereignis „Geste“ (Ereignistyp = Name) für Automationen
- script: script.* ausführen (target)
- service: Dienst domain.service (target) mit Daten (data, JSON-Objekt)
- entity: Entität öffnen (target) – wie bei Mitteilungen: steht sie auf dem Dashboard, dorthin wechseln, sonst Pop-up
Gespeichert in devices[id]["gesture_combos"]; ans Display als Auftrag set_gestures. Fehlt die Liste, übernimmt die
Integration beim Verbinden die der App (hardware.gesture_combos, App ab 2.29). Änderungen in der App kommen über
„hapanel/device/gestures“ zurück.
"""

from __future__ import annotations

import re
from typing import Any

ACTIONS = ("ha", "restart", "settings", "home", "reconnect", "saver", "screen_off", "script", "service", "entity")
TOKEN = re.compile(r"^(tap|long|left|right|up|down|fromleft|fromright|fromtop|frombottom)[1-3]$")
MAX_COMBOS = 30
MAX_STEPS = 12
DEFAULTS: list[dict[str, Any]] = [
    {"name": "Notfall-Neustart", "seq": "tap1,tap1,tap1,tap1,tap1,down1", "action": "restart"},
]


def _combo(c: Any) -> dict[str, Any] | None:
    if not isinstance(c, dict):
        return None
    name = str(c.get("name") or "").strip()[:64]
    seq = c.get("seq")
    toks = seq if isinstance(seq, list) else str(seq or "").split(",")
    toks = [str(t).strip() for t in toks if str(t).strip()]
    if not name or not toks or len(toks) > MAX_STEPS or not all(TOKEN.match(t) for t in toks):
        return None
    action = c.get("action") if c.get("action") in ACTIONS else "ha"
    out: dict[str, Any] = {"name": name, "seq": ",".join(toks), "action": action}
    target = str(c.get("target") or "").strip()[:255]
    if action == "script" and not target.startswith("script."):
        return None
    if action == "service" and not re.match(r"^[a-z0-9_]+\.[a-z0-9_]+$", target):
        return None
    if action == "entity" and "." not in target:
        return None
    if action in ("script", "service", "entity"):
        out["target"] = target
    if action == "service":
        data = c.get("data")
        out["data"] = data if isinstance(data, dict) else {}
    return out


def normalize(combos: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for c in combos if isinstance(combos, list) else []:
        n = _combo(c)
        if n is None or n["seq"] in seen:
            continue
        seen.add(n["seq"])
        out.append(n)
    return out[:MAX_COMBOS]


def config(dev: dict[str, Any]) -> list[dict[str, Any]]:
    stored = dev.get("gesture_combos")
    if isinstance(stored, list):
        return normalize(stored)
    hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
    if isinstance(hw.get("gesture_combos"), list):
        return normalize(hw["gesture_combos"])
    return normalize(DEFAULTS)


def payload(dev: dict[str, Any]) -> dict[str, Any]:
    return {"type": "set_gestures", "gestures": config(dev)}
