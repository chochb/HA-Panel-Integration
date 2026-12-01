"""Bildschirmschoner (ab 0.55.0, HP-043): eigener Zustand zwischen „An“ und „Aus“.

Nach „after“ Sekunden ohne Berührung zeigt die App (ab 2.16) den Schoner; ist „Bildschirm ausschalten“
(screen_saver) an, geht der Bildschirm „delay“ Sekunden danach aus. Berührung beendet den Schoner.
Inhalt: Uhr (digital/analog) mit Datum, Wetter und Info-Entitäten (Kalender, To-dos, Sensorwerte, Wiedergabe),
Fotos (Medienordner oder Bild-URLs) mit Uhr, oder eine Seite des Dashboards.
Gespeichert in devices[id]["saver"], ans Display als Auftrag saver_config (beim Verbinden und bei Änderung).
"""

from __future__ import annotations

from typing import Any

CONTENTS = ("clock", "photos", "dashboard")
CLOCKS = ("digital", "analog")
INFO_DOMAINS = ("sensor", "binary_sensor", "calendar", "todo", "media_player", "weather", "input_number", "input_boolean",
                "input_select", "input_text", "climate", "switch", "light", "cover", "lock", "person", "device_tracker")
MAX_ENTITIES = 8
DEFAULTS: dict[str, Any] = {
    "enabled": False,
    "after": 60,             # s ohne Berührung bis zum Schoner
    "content": "clock",
    "clock": "digital",
    "seconds": False,
    "date": True,
    "weather": "",           # weather.* (leer: ohne)
    "photos": "",            # je Zeile: media-source://…, zufall, wetter, image.*/camera.*, Bild-URL
    "photo_interval": 30,    # s je Foto
    "view": "",              # Dashboard-Seite (Pfad oder Nummer) bei content=dashboard
    "entities": [],          # Info-Entitäten
    "dim": 0,                # Helligkeit im Schoner in % (0: unverändert)
    "media": [],             # ab 0.56.1: media_player.*, nur sichtbar während Wiedergabe (Titel, Künstler)
    "media_cover": True,     # kleines Cover dazu
    "weather_style": "photo_fx",  # ab 0.58.0 (HP-102): photo | photo_fx (Foto + bewegtes Wetter) | animated (gezeichnet)
    "photo_change": "interval",   # ab 0.58.0b5: interval | weather (nur bei Wetter-/Tageszeitwechsel) | off
    "photo_transition": "fade",   # ab 0.58.0b5: fade | kenburns (überblenden + langsamer Zoom) | cut
    "transition_ms": 1500,        # Dauer des Übergangs
}
WEATHER_STYLES = ("photo", "photo_fx", "animated")
PHOTO_CHANGES = ("interval", "weather", "off")
PHOTO_TRANSITIONS = ("fade", "kenburns", "cut")


def config(dev: dict[str, Any]) -> dict[str, Any]:
    cfg = {**DEFAULTS, **(dev.get("saver") or {})}
    return normalize(cfg)


def normalize(cfg: dict[str, Any]) -> dict[str, Any]:
    out = {**DEFAULTS}
    out["enabled"] = bool(cfg.get("enabled"))
    out["seconds"] = bool(cfg.get("seconds"))
    out["date"] = bool(cfg.get("date"))
    out["after"] = max(5, min(3600, int(cfg.get("after") or DEFAULTS["after"])))
    out["photo_interval"] = max(5, min(3600, int(cfg.get("photo_interval") or DEFAULTS["photo_interval"])))
    out["dim"] = max(0, min(100, int(cfg.get("dim") or 0)))
    out["content"] = cfg.get("content") if cfg.get("content") in CONTENTS else DEFAULTS["content"]
    out["clock"] = cfg.get("clock") if cfg.get("clock") in CLOCKS else DEFAULTS["clock"]
    w = str(cfg.get("weather") or "")
    out["weather"] = w if w.startswith("weather.") else ""
    out["photos"] = str(cfg.get("photos") or "").strip()[:2000]
    out["view"] = str(cfg.get("view") or "").strip()[:200]
    ents: list[str] = []
    for e in cfg.get("entities") or []:
        e = str(e)
        if "." in e and e.split(".", 1)[0] in INFO_DOMAINS and e not in ents:
            ents.append(e)
    out["entities"] = ents[:MAX_ENTITIES]
    med: list[str] = []
    for e in cfg.get("media") or []:
        e = str(e)
        if e.startswith("media_player.") and e not in med:
            med.append(e)
    out["media"] = med[:4]
    out["media_cover"] = bool(cfg.get("media_cover", True))
    ws = cfg.get("weather_style")
    out["weather_style"] = ws if ws in WEATHER_STYLES else DEFAULTS["weather_style"]
    pc = cfg.get("photo_change")
    out["photo_change"] = pc if pc in PHOTO_CHANGES else DEFAULTS["photo_change"]
    pt = cfg.get("photo_transition")
    out["photo_transition"] = pt if pt in PHOTO_TRANSITIONS else DEFAULTS["photo_transition"]
    out["transition_ms"] = max(200, min(5000, int(cfg.get("transition_ms") or DEFAULTS["transition_ms"])))
    return out


def payload(dev: dict[str, Any]) -> dict[str, Any]:
    return {"type": "saver_config", "config": config(dev)}
