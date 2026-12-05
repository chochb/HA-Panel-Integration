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
    "weather_source": "repo",     # ab 0.61.0b5: repo (HA-Panel-Fotos) | pixabay (Schlüssel in der Integration)
    "transition_ms": 1500,        # Dauer des Übergangs
    "photo_motif": "landscape",   # ab 0.61.0b9: Motiv der Pixabay-Wetterfotos: landscape | sky | city | forest
    "backdrop": "tiles",          # ab 0.61.0b8: Lesbarkeit auf Fotos: tiles (getönte Kacheln) | scrim (weicher Verlauf) | none
    # ab 0.61.0 (HP-110): Lage und Größe je Inhalt (Raster 3×3; gleiche Stelle = untereinander, nie überlappend),
    # Uhr-Optionen wie die HA-Uhrkarte, Inhalte der Info-Entitäten wie die Kachelkarte
    "positions": {},              # element → tl|tc|tr|ml|c|mr|bl|bc|br (fehlt: Vorgabe je Inhalt)
    "sizes": {},                  # element → s|m|l (fehlt: m)
    "time_format": "language",    # language | 12 | 24
    "face_style": "numbers_upright",  # markers | numbers_upright | roman (analog)
    "border": True,               # Rand des Zifferblatts
    "ticks": "minute",            # none | quarter | hour | minute
    "seconds_motion": "continuous",   # continuous | tick
    "entity_content": ["name", "state"],  # icon, name, state, last_changed
    "media_content": ["title", "artist"],  # title, artist, album, app
}
ELEMENTS = ("clock", "date", "weather", "entities", "media")
SLOTS = ("tl", "tc", "tr", "ml", "c", "mr", "bl", "bc", "br")
SIZES = ("s", "m", "l")
TIME_FORMATS = ("language", "12", "24")
FACE_STYLES = ("markers", "numbers_upright", "roman")
TICKS = ("none", "quarter", "hour", "minute")
SECONDS_MOTIONS = ("continuous", "tick")
ENTITY_CONTENT = ("icon", "name", "state", "last_changed")
MEDIA_CONTENT = ("title", "artist", "album", "app")


def default_slot(content: str) -> str:
    """Bisherige Anordnung: Uhrmodus mittig, auf Fotos unten links."""
    return "bl" if content == "photos" else "c"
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
    out["weather_source"] = "pixabay" if cfg.get("weather_source") in ("pixabay", "pexels") else "repo"
    out["photo_motif"] = cfg.get("photo_motif") if cfg.get("photo_motif") in ("landscape", "sky", "city", "forest") else "landscape"
    out["backdrop"] = cfg.get("backdrop") if cfg.get("backdrop") in ("tiles", "scrim", "none") else "tiles"
    pt = cfg.get("photo_transition")
    out["photo_transition"] = pt if pt in PHOTO_TRANSITIONS else DEFAULTS["photo_transition"]
    out["transition_ms"] = max(200, min(5000, int(cfg.get("transition_ms") or DEFAULTS["transition_ms"])))
    pos = cfg.get("positions") if isinstance(cfg.get("positions"), dict) else {}
    # nur gewählte Stellen speichern; fehlende = Vorgabe je Inhalt (default_slot), damit ein Inhaltswechsel sie mitnimmt
    out["positions"] = {e: pos[e] for e in ELEMENTS if pos.get(e) in SLOTS}
    siz = cfg.get("sizes") if isinstance(cfg.get("sizes"), dict) else {}
    out["sizes"] = {e: siz[e] for e in ELEMENTS if siz.get(e) in SIZES}
    tf = str(cfg.get("time_format") or "")
    out["time_format"] = tf if tf in TIME_FORMATS else DEFAULTS["time_format"]
    out["face_style"] = cfg.get("face_style") if cfg.get("face_style") in FACE_STYLES else DEFAULTS["face_style"]
    out["border"] = bool(cfg.get("border", True))
    out["ticks"] = cfg.get("ticks") if cfg.get("ticks") in TICKS else DEFAULTS["ticks"]
    out["seconds_motion"] = cfg.get("seconds_motion") if cfg.get("seconds_motion") in SECONDS_MOTIONS else DEFAULTS["seconds_motion"]
    ec = cfg.get("entity_content")
    out["entity_content"] = [x for x in ENTITY_CONTENT if x in ec] if isinstance(ec, list) else list(DEFAULTS["entity_content"])
    mc = cfg.get("media_content")
    out["media_content"] = [x for x in MEDIA_CONTENT if x in mc] if isinstance(mc, list) else list(DEFAULTS["media_content"])
    return out


def payload(dev: dict[str, Any]) -> dict[str, Any]:
    return {"type": "saver_config", "config": config(dev)}
