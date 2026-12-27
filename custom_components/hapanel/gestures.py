"""Gesten-Builder (ab 0.61.0, HP-108): Gesten und Kombinationen je Display in der Konfigseite anlegen und zuordnen.

Eine Kombination ist eine Folge von Grundgesten (Token wie in der App: tap1, long2, left1, fromleft1 …) mit Name
und Aktion. Aktionen:
- App-Funktionen: restart, settings, home, reconnect, saver (Schoner zeigen), screen_off (Bildschirm aus)
- ha: nur Ereignis „Geste“ (Ereignistyp = Name) für Automationen
- script: script.* ausführen (target)
- entity: Entität öffnen (target) – wie bei Mitteilungen: steht sie auf dem Dashboard, dorthin wechseln, sonst Pop-up
- ab 1.3.0: toggle (Entität umschalten), view (Ansicht des eigenen Dashboards, target = path oder Index),
  dashboard (anderes Dashboard vorübergehend, target = url_path oder url_path/ansicht; zurück mit Startansicht/Schoner),
  screen (Bildschirm an/aus)
Ab 1.3.0 auch Hardware-Tasten (devices[id]["key_actions"]): je Quelle (button_1…button_4, power, input_1) und Druck
(short, double, triple, long) eine Aktion; das Ereignis „Taste“ geht immer zusätzlich an HA. App ab 2.34.
Gespeichert in devices[id]["gesture_combos"]; ans Display als Auftrag set_gestures. Fehlt die Liste, übernimmt die
Integration beim Verbinden die der App (hardware.gesture_combos, App ab 2.29). Änderungen in der App kommen über
„hapanel/device/gestures“ zurück.
"""

from __future__ import annotations

import re
from typing import Any

# ab 0.61.0b3: „service“ entfällt (Christoph); vorhandene werden beim Laden verworfen
ACTIONS = ("ha", "restart", "reboot", "settings", "home", "reconnect", "saver", "screen_off", "screen", "mode", "timer", "script", "entity", "toggle", "view", "dashboard")
TARGET_ACTIONS = ("script", "entity", "toggle", "view", "dashboard")
PRESSES = ("short", "double", "triple", "long")
SOURCE = re.compile(r"^(button_[1-4]|power|input_1)$")
# ab 1.3.0: Ein/Aus-Taste kurz = Bildschirm an/aus (nur wenn das Display eine hat)
KEY_DEFAULTS: list[dict[str, Any]] = [{"source": "power", "press": "short", "action": "screen"}]
TOKEN = re.compile(r"^(tap|long|left|right|up|down|fromleft|fromright|fromtop|frombottom)[1-3]$")
MAX_COMBOS = 30
MAX_STEPS = 12
DEFAULTS: list[dict[str, Any]] = [
    {"name": "Notfall-Neustart", "seq": "tap1,tap1,tap1,tap1,tap1,down1", "action": "restart"},
    # ab 2.4.7b6 (HP-115): mit 2 Fingern nach unten wischen startet den Bildschirmschoner
    {"name": "Bildschirmschoner", "seq": "down2", "action": "saver"},
]
SAVER_DEFAULT = DEFAULTS[1]


def add_saver_default(dev: dict[str, Any]) -> bool:
    """Einmalig (Flag gesture_saver_default) die Schoner-Geste ergänzen, wenn die Folge noch frei ist. True = geändert."""
    if dev.get("gesture_saver_default"):
        return False
    dev["gesture_saver_default"] = True
    combos = config(dev)
    if any(c["seq"] == SAVER_DEFAULT["seq"] for c in combos) or len(combos) >= MAX_COMBOS:
        return True
    dev["gesture_combos"] = normalize([*combos, dict(SAVER_DEFAULT)])
    return True


def _combo(c: Any) -> dict[str, Any] | None:
    if not isinstance(c, dict):
        return None
    name = str(c.get("name") or "").strip()[:64]
    seq = c.get("seq")
    toks = seq if isinstance(seq, list) else str(seq or "").split(",")
    toks = [str(t).strip() for t in toks if str(t).strip()]
    if not name or not toks or len(toks) > MAX_STEPS or not all(TOKEN.match(t) for t in toks):
        return None
    if c.get("action") not in ACTIONS and c.get("action") is not None and c.get("action") != "":
        return None
    action = c.get("action") or "ha"
    out: dict[str, Any] = {"name": name, "seq": ",".join(toks), "action": action}
    target = str(c.get("target") or "").strip()[:255]
    if action == "script" and not target.startswith("script."):
        return None
    if not _target_ok(action, target):
        return None
    if action in TARGET_ACTIONS:
        out["target"] = target
    return out


def _target_ok(action: str, target: str) -> bool:
    if action == "script":
        return target.startswith("script.")
    if action in ("entity", "toggle"):
        return "." in target
    if action in ("view", "dashboard"):
        return bool(target) and " " not in target
    return True


def _key(k: Any) -> dict[str, Any] | None:
    if not isinstance(k, dict):
        return None
    src = str(k.get("source") or "")
    press = str(k.get("press") or "")
    action = str(k.get("action") or "")
    if not SOURCE.match(src) or press not in PRESSES or action not in ACTIONS or action == "ha":
        return None
    target = str(k.get("target") or "").strip().strip("/")[:255]
    if not _target_ok(action, target):
        return None
    out: dict[str, Any] = {"source": src, "press": press, "action": action}
    if action in TARGET_ACTIONS:
        out["target"] = target
    return out


def normalize_keys(keys: Any) -> list[dict[str, Any]]:
    """Tastenbelegung prüfen; je Quelle und Druck nur die erste. „ha“ (nur Ereignis) wird nicht gespeichert."""
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for k in keys if isinstance(keys, list) else []:
        n = _key(k)
        if n is None or (n["source"], n["press"]) in seen:
            continue
        seen.add((n["source"], n["press"]))
        out.append(n)
    return out[:24]


def sources(dev: dict[str, Any]) -> list[str]:
    hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
    return [b for b in (hw.get("buttons") or []) if isinstance(b, str) and SOURCE.match(b)]


def keys_config(dev: dict[str, Any]) -> list[dict[str, Any]]:
    """Gespeicherte Belegung, sonst Werkseinstellung; nur Quellen, die das Display hat."""
    stored = dev.get("key_actions")
    keys = normalize_keys(stored if isinstance(stored, list) else KEY_DEFAULTS)
    have = set(sources(dev))
    return [k for k in keys if k["source"] in have]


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
    return {"type": "set_gestures", "gestures": config(dev), "keys": keys_config(dev)}
