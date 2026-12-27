"""Bildschirmschoner (ab 0.55.0, HP-043): eigener Zustand zwischen „An“ und „Aus“.

Nach „after“ Sekunden ohne Berührung zeigt die App (ab 2.16) den Schoner; ist „Bildschirm ausschalten“
(screen_saver) an, geht der Bildschirm „delay“ Sekunden danach aus. Berührung beendet den Schoner.
Inhalt: Uhr (digital/analog) mit Datum, Wetter und Info-Entitäten (Kalender, To-dos, Sensorwerte, Wiedergabe),
Fotos mit Uhr, oder eine Seite des Dashboards. Ab 0.63.0 hat „Fotos“ genau eine Quelle (photo_source):
weather (Wetterfotos HA-Panel/Pixabay), motif (Pixabay nach Thema, ersetzt die Zufallsfotos von picsum.photos),
own (Medienordner und Bild-URLs) oder entities (Bild- und Kamera-Entitäten, im Wechsel oder als Raster).
Gespeichert in devices[id]["saver"], ans Display als Auftrag saver_config (beim Verbinden und bei Änderung).
"""

from __future__ import annotations

import re
from typing import Any

CONTENTS = ("clock", "photos", "dashboard")
# ab 3.1.5rc4 (HP-152): Uhren im Schoner – Klappuhr, Wanduhr, Wortuhr, M3, Clock-Weather, groß fett (Verlauf aus dem Foto),
# minimal gestapelt (App ab 3.3.6rc2); Schrift und Farbe für die gezeichneten Uhren
CLOCKS = ("digital", "analog", "flip", "wall", "word", "m3", "clock_weather", "bold", "stacked")
CLOCK_FONTS = ("system", "light", "serif", "mono", "condensed", "rounded")
INFO_DOMAINS = ("sensor", "binary_sensor", "calendar", "todo", "media_player", "weather", "input_number", "input_boolean",
                "input_select", "input_text", "climate", "switch", "light", "cover", "lock", "person", "device_tracker")
MAX_ENTITIES = 8
DEFAULTS: dict[str, Any] = {
    "enabled": False,
    "after": 60,             # s ohne Berührung bis zum Schoner
    "content": "clock",
    "clock": "digital",
    "clock_font": "system",   # ab 3.1.5rc4 (HP-152): Schrift der Uhr (nicht analog/Wanduhr)
    "clock_color": "",        # ab 3.1.5rc4: Farbe der Uhr (#rrggbb), leer = automatisch
    "seconds": False,
    "date": True,
    "weather": "",           # weather.* (leer: ohne)
    "station_temperature": "",   # ab 3.1.4b6 (#58): Wetterstation – sensor.* statt Temperatur der Wetter-Entität
    "station_humidity": "",      # sensor.* Luftfeuchte (leer: keine)
    "station_rain": "",          # binary_sensor.* (an = Regen) oder sensor.* (Regenmenge > 0 = Regen); gleicht den Zustand ab
    "photo_source": "weather",   # ab 0.63.0: weather | motif | own | entities | ambient (ab 3.2.6, HP-153)
    "photos": "",            # Quelle own: je Zeile media-source://… oder Bild-URL
    "photo_entities": [],    # ab 0.63.0, Quelle entities: image.* / camera.* (bis 8)
    "entity_layout": "cycle",     # ab 0.63.0: cycle (im Wechsel) | grid (alle als Raster)
    "entity_refresh": 10,         # ab 0.63.0: s bis zum neuen Standbild
    "photo_fit": "cover",         # ab 0.63.0: cover (füllen) | contain (ganz zeigen)
    # ab 3.2.6 (HP-153), Quelle ambient: ruhige Video-Loops und/oder Standbilder von Pixabay
    "ambient_topics": ["clouds", "sea", "forest"],   # Themen (Mehrfachauswahl)
    "ambient_kind": "mix",        # video | photo | mix
    "ambient_weather": True,      # Szene passend zum Wetter (braucht weather), sonst nur Themen
    "ambient_quality": "auto",    # auto (nach Display) | 720 | 1080 | photo (schwache Displays: nur Standbilder)
    # ab 3.2.8 (App ab 3.4.7): lustige Anlass-Animationen über Foto/Uhr (fx.py)
    "fx": False,                  # an/aus
    "fx_kinds": ["season", "holiday", "birthday"],   # Jahreszeit, Feiertage, Geburtstage
    "fx_holidays": ["newyear", "carnival", "easter", "halloween", "advent", "christmas"],
    "fx_calendars": [],           # calendar.* mit Geburtstagen („Geburtstag Anna“)
    "fx_interval": 15,            # min zwischen zwei Animationen
    "fx_night": False,            # auch nachts (Silvester-Feuerwerk um Mitternacht läuft immer)
    "fx_dash": False,             # ab 3.2.8b2: auch über dem Dashboard (Schoner aus), nur Figuren
    "fx_dash_interval": 60,       # min zwischen zwei Animationen über dem Dashboard
    "motif_topics": ["nature"],   # ab 0.63.0b2, Quelle motif: Themen der Pixabay-Fotos (Mehrfachauswahl)
    "photo_interval": 30,    # s je Foto
    "view": "",              # Dashboard-Seite (Pfad oder Nummer) bei content=dashboard
    "page_weather": False,   # ab 3.2.6b5 (App ab 3.4.6b7): bei content=dashboard Glas-Wetter über der gedimmten Seite
    "tap_through": False,    # ab 3.2.6b4 (App ab 3.4.6b6, #90): bei content=dashboard schaltet schon das erste Tippen (Schoner endet dabei)
    "entities": [],          # Info-Entitäten
    "dim": 0,                # Helligkeit im Schoner in % (0: unverändert)
    "media": [],             # ab 0.56.1: media_player.*, nur sichtbar während Wiedergabe (Titel, Künstler)
    "media_cover": True,     # kleines Cover dazu
    # ab 3.1.5rc2 (HP-149): Ansicht „Musik läuft“ (großes Cover, Titel, Fortschritt, Tasten) statt Foto, solange gespielt wird
    "music_view": False,
    "music_auto": False,     # Schoner startet von selbst, wenn die Wiedergabe beginnt (nur nach Ruhe am Display)
    "music_entities": [],    # ab 3.1.5rc6: welche der Wiedergabe-Entitäten „Musik läuft“ auslösen (leer = alle)
    # ab 3.1.7b2: nur wenn eine dieser Apps läuft (app_name, source oder app_id des Players; leer = jede Wiedergabe)
    "music_apps": [],
    # ab 3.1.6b1: Hintergrund von „Musik läuft“: cover (Farbverlauf aus dem Cover) | photo (Foto/Wetteranimation des Schoners)
    "music_bg": "cover",
    "music_photo_tint": 0,   # ab 3.1.7b3: Cover-Farbverlauf über dem Foto in % (0–100, 0 = aus), nur bei music_bg photo
    "music_glass": 40,       # ab 3.1.6b1: Abdunkelung der Glasscheibe über dem Foto in % (0–90), nur bei music_bg photo
    # ab 3.1.6b5: Position von Uhr und Wetter in „Musik läuft“ (oben/unten × links/mitte/rechts; gleich = untereinander)
    "music_no_cover_photo": False,  # ab 3.1.6b5: ohne Cover Schoner-Foto hinter Glas statt dunklem Grund (bei music_bg cover)
    "music_clock_pos": "top_center",
    "music_weather_pos": "top_center",
    # ab 3.2.5 (App ab 3.4.5, HP-155): Live-Badges in „Musik läuft“ top (oben) | bottom (unten) | below_clock (unter Uhr/Wetter)
    "music_badges_pos": "top",
    "music_source": False,
    "music_source_style": "badge",  # ab 3.2.5b2: badge | cover (Mini-Cover)
    "music_source_pos": "bottom_start",
    "music_source_edge": False,     # mittig auf dem Rand des Covers        # ab 3.2.5 (HP-155): Radiosender/Playlist als Pille am Cover, Tippen = Medien durchsuchen
    # ab 3.2.5 (HP-154): Einbrennschutz – Inhalt wandert jede Minute um einige Pixel (Standard aus: Uhr/Infos sprangen)
    "burn_shift": False,
    "weather_fx": True,           # ab 0.63.0: bewegtes Wetter über dem Foto (ersetzt weather_style; „animated“ entfällt)
    # ab 0.63.0b2: Bildwechsel-Auslöser, kombinierbar (ersetzt photo_change interval|weather|off)
    "change_timer": True,         # nach photo_interval Sekunden
    "change_phase": False,        # bei Tageszeitwechsel (Morgen/Tag/Abend/Nacht); bei Motiv und eigenen Fotos (ab 1.1.0b2, Ordner-/Dateiname) passen die Fotos dann zur Tageszeit
    "change_weather": False,      # bei Wetterwechsel (nur Quelle weather)
    "photo_transition": "fade",   # ab 0.58.0b5: fade | kenburns (überblenden + langsamer Zoom) | cut
    "weather_source": "repo",     # ab 0.61.0b5: repo (HA-Panel-Fotos) | pixabay (Schlüssel in der Integration)
    "transition_ms": 1500,        # Dauer des Übergangs
    "photo_season": True,         # ab 3.1.5rc5 (HP-144): Pixabay-Fotos passend zu Jahreszeit und Klimazone des HA-Standorts
    "photo_motifs": ["landscape"],  # ab 0.63.0b3: Motive der Pixabay-Wetterfotos (Mehrfachauswahl): landscape | sky | city | forest
    "backdrop": "tiles",          # ab 0.61.0b8: Lesbarkeit auf Fotos: tiles (getönte Kacheln) | scrim (weicher Verlauf) | none
    "backdrop_opacity": -1,       # ab 2.4.7 (HP-120): Deckkraft der Hinterlegung (auch Uhr-Scheibe) 0–100 %, -1 = automatisch nach Bildhelligkeit
    # ab 0.61.0 (HP-110): Lage und Größe je Inhalt (Raster 3×3; gleiche Stelle = untereinander, nie überlappend),
    # Uhr-Optionen wie die HA-Uhrkarte, Inhalte der Info-Entitäten wie die Kachelkarte
    "positions": {},              # element → tl|tc|tr|ml|c|mr|bl|bc|br (fehlt: Vorgabe je Inhalt)
    "sizes": {},                  # element → s|m|l (fehlt: m)
    "time_format": "language",    # language | 12 | 24
    "face_style": "numbers_upright",  # markers | numbers_upright | roman (analog)
    "border": True,               # Rand des Zifferblatts
    "clock_backdrop": False,      # ab 0.63.0b5: Hintergrund (Kachel/Scheibe) hinter der Uhr auf Fotos; Standard frei mit Schatten
    "ticks": "minute",            # none | quarter | hour | minute
    "seconds_motion": "continuous",   # continuous | tick
    "clock_date": [],             # ab 1.2.0b2: Datum in der Uhr wie die Uhr-Karte (weekday-short|long, day-numeric, month-*, year-numeric)
    "entity_content": ["name", "state"],  # icon, name, state, last_changed
    "media_content": ["title", "artist"],  # title, artist, album, app
    # ab 2.4.7b6 (HP-115): Gesten im Schoner (App ab 2.54b5); ohne Belegung beendet die Berührung ihn wie bisher
    "gestures": True,
    "gesture_actions": {"left": "next", "right": "prev", "up": "close", "down": "screen_off", "double": "pause"},
    # ab 2.4.7b6 (HP-121): Info-Entitäten mehrzeilig (Name oben, Wert darunter) und Name je Entität
    # (Text oder wie die Kachelkarte: {"type": entity|device|area|floor|text, "text": …}, auch als Liste)
    "entity_multiline": False,
    "entity_names": {},
    # ab 3.2.2b5: Termine & To-dos im Schoner (App ab 3.4.2b6):
    # Eintrag sichtbar ab agenda_before Minuten vor Beginn/Fälligkeit bis agenda_after nach dem Ende (until start: nach Beginn);
    # je Eintrag überschreibt [anzeige -1d +2h] / [anzeige immer] in der Beschreibung die Zeiten
    "agenda_calendars": [],       # calendar.* (bis 8)
    "agenda_todos": [],           # todo.* (bis 8)
    "agenda_before": 60,          # min
    "agenda_after": 0,            # min
    "agenda_until": "end",        # end | start
    "agenda_todo_without_due": "hide",  # hide | show
    "agenda_keep_overdue": True,
    "agenda_max": 5,              # höchstens so viele Einträge (1–10)
    "agenda_days_ahead": 7,       # Termine so viele Tage voraus laden (1–60)
    # ab 3.2.4b3: eigene Werte je Kalender/To-do-Liste {entity_id: {before, after, until, todo_without_due, keep_overdue, days_ahead}};
    # before/agenda_before "all" = alle anstehenden
    "agenda_sources": {},
    # ab 3.2.4b1: Darstellung list (Liste nach Tagen) | tiles (Kacheln) | timeline (Zeitleiste);
    # Antippen details (Pop-up, To-do „Erledigt“) | card (Kalender-/To-do-Listen-Karte) | none
    "agenda_style": "list",
    "agenda_tap": "details",
}
GESTURE_KINDS = ("left", "right", "up", "down", "double")
GESTURE_ACTIONS = ("none", "next", "prev", "pause", "close", "screen_off", "ha")
NAME_TYPES = ("entity", "device", "area", "floor", "text")
ELEMENTS = ("clock", "date", "weather", "entities", "media", "agenda")
SLOTS = ("tl", "tc", "tr", "ml", "c", "mr", "bl", "bc", "br")
SIZES = ("s", "m", "l")
TIME_FORMATS = ("language", "12", "24")
FACE_STYLES = ("markers", "numbers", "numbers_upright", "roman", "roman_upright")
CLOCK_DATE = ("weekday-short", "weekday-long", "day-numeric", "day-2-digit", "month-short", "month-long", "month-numeric",
              "month-2-digit", "year-numeric", "year-2-digit")
TICKS = ("none", "quarter", "hour", "minute")
SECONDS_MOTIONS = ("continuous", "tick")
ENTITY_CONTENT = ("icon", "name", "state", "last_changed")
MEDIA_CONTENT = ("title", "artist", "album", "app")



# ab 3.1.6b5: Positionen für Uhr/Wetter in „Musik läuft“
MUSIC_POSITIONS = ("top_start", "top_center", "top_end", "bottom_start", "bottom_center", "bottom_end")
MUSIC_BADGE_POSITIONS = ("top", "bottom", "below_clock")

def default_slot(content: str) -> str:
    """Bisherige Anordnung: Uhrmodus mittig, auf Fotos unten links."""
    return "bl" if content == "photos" else "c"
PHOTO_SOURCES = ("weather", "motif", "own", "entities", "ambient")
AMBIENT_TOPICS = ("clouds", "sea", "forest", "mountains", "aerial", "waterfall", "night_sky", "space")
AMBIENT_QUALITY = ("auto", "720", "1080", "photo")
TOPICS = ("nature", "landscape", "mountains", "sea", "forest", "flowers", "city", "sky")
LEGACY = ("zufall", "random", "picsum", "wetter", "weather")
PHOTO_TRANSITIONS = ("fade", "kenburns", "cut")


def _name(v: Any) -> Any:
    """Name einer Info-Entität wie bei der Kachelkarte: Text, {type, text} oder Liste davon; sonst None (Standard)."""
    if isinstance(v, str):
        return v.strip()[:100] or None
    if isinstance(v, dict):
        v = [v]
    if not isinstance(v, list):
        return None
    parts = []
    for p in v[:4]:
        if isinstance(p, dict) and p.get("type") in NAME_TYPES:
            q = {"type": p["type"]}
            if p["type"] == "text":
                q["text"] = str(p.get("text") or "")[:100]
            parts.append(q)
    if not parts:
        return None
    return parts[0] if len(parts) == 1 else parts


def config(dev: dict[str, Any]) -> dict[str, Any]:
    raw = dev.get("saver") or {}
    return normalize({**DEFAULTS, **_migrate_change(migrate(raw))})


def migrate(raw: dict[str, Any]) -> dict[str, Any]:
    """Stand vor 0.63.0 (gemischte Quellenliste, weather_style) auf eine feste Quelle umstellen."""
    if not raw or "photo_source" in raw:
        return dict(raw)
    out = dict(raw)
    lines = [x.strip() for x in str(raw.get("photos") or "").split("\n") if x.strip()]
    low = [x.lower() for x in lines]
    ents = [x for x in lines if x.startswith(("image.", "camera."))]
    own = [x for x in lines if x.lower() not in LEGACY and x not in ents]
    if any(x in ("wetter", "weather") for x in low):
        src = "weather"
    elif any(x in ("zufall", "random", "picsum") for x in low):
        src = "motif"
    elif ents and not own:
        src = "entities"
    else:
        src = "own" if lines else "weather"
    out["photo_source"] = src
    out["photos"] = "\n".join(own)
    out["photo_entities"] = ents
    out["weather_fx"] = raw.get("weather_style", "photo_fx") != "photo"
    out.pop("weather_style", None)
    return out


def _migrate_change(raw: dict[str, Any]) -> dict[str, Any]:
    """photo_change (bis 0.63.0b1) → change_timer/change_phase/change_weather; motif_topic → motif_topics."""
    out = dict(raw)
    if "change_timer" not in raw and "photo_change" in raw:
        pc = raw.get("photo_change")
        out["change_timer"] = pc not in ("weather", "off")
        out["change_phase"] = out["change_weather"] = pc == "weather"
    if "photo_motifs" not in raw and raw.get("photo_motif"):
        out["photo_motifs"] = [raw["photo_motif"]]
    out.pop("photo_motif", None)
    if "motif_topics" not in raw and raw.get("motif_topic"):
        out["motif_topics"] = [raw["motif_topic"]]
    out.pop("photo_change", None)
    out.pop("motif_topic", None)
    return out


def _clamp(v: Any, lo: int, hi: int, default: Any, allow_all: bool = False) -> Any:
    """Ganzzahl in [lo, hi]; "all" (alle anstehenden) nur bei allow_all; sonst default."""
    if allow_all and isinstance(v, str) and v.strip().lower() in ("all", "alle"):
        return "all"
    if isinstance(v, bool):
        return default
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return default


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
    out["clock_font"] = cfg.get("clock_font") if cfg.get("clock_font") in CLOCK_FONTS else DEFAULTS["clock_font"]
    cc = str(cfg.get("clock_color") or "").strip()
    out["clock_color"] = cc if re.fullmatch(r"#[0-9a-fA-F]{6}", cc) else ""
    w = str(cfg.get("weather") or "")
    out["weather"] = w if w.startswith("weather.") else ""
    # ab 3.1.4b6 (#58): lokale Wetterstation neben der Wetter-Entität
    for key, doms in (("station_temperature", ("sensor.",)), ("station_humidity", ("sensor.",)), ("station_rain", ("binary_sensor.", "sensor."))):
        e = str(cfg.get(key) or "").strip()
        out[key] = e if e.startswith(doms) else ""
    out["photo_source"] = cfg.get("photo_source") if cfg.get("photo_source") in PHOTO_SOURCES else DEFAULTS["photo_source"]
    # nur Medienordner und Bild-URLs; Schlüsselwörter und Entitäten haben eigene Quellen
    out["photos"] = "\n".join(x for x in (y.strip() for y in str(cfg.get("photos") or "").split("\n"))
                              if x and x.lower() not in LEGACY and not x.startswith(("image.", "camera.")))[:2000]
    pe: list[str] = []
    for e in cfg.get("photo_entities") or []:
        e = str(e)
        if e.startswith(("image.", "camera.")) and e not in pe:
            pe.append(e)
    out["photo_entities"] = pe[:MAX_ENTITIES]
    out["entity_layout"] = "grid" if cfg.get("entity_layout") == "grid" else "cycle"
    out["entity_refresh"] = max(2, min(3600, int(cfg.get("entity_refresh") or DEFAULTS["entity_refresh"])))
    out["photo_fit"] = "contain" if cfg.get("photo_fit") == "contain" else "cover"
    mt = cfg.get("motif_topics")
    mt = [x for x in TOPICS if x in mt] if isinstance(mt, list) else []
    out["motif_topics"] = mt or list(DEFAULTS["motif_topics"])
    at = cfg.get("ambient_topics")
    at = [x for x in AMBIENT_TOPICS if x in at] if isinstance(at, list) else []
    out["ambient_topics"] = at or list(DEFAULTS["ambient_topics"])
    out["ambient_kind"] = cfg.get("ambient_kind") if cfg.get("ambient_kind") in ("video", "photo", "mix") else "mix"
    out["ambient_weather"] = cfg.get("ambient_weather", True) is not False
    aq = str(cfg.get("ambient_quality") or "auto")
    out["ambient_quality"] = aq if aq in AMBIENT_QUALITY else "auto"
    from .fx import HOLIDAYS as FX_HOLIDAYS, KINDS as FX_KINDS

    out["fx"] = bool(cfg.get("fx"))
    fk = cfg.get("fx_kinds")
    out["fx_kinds"] = [x for x in FX_KINDS if x in fk] if isinstance(fk, list) else list(DEFAULTS["fx_kinds"])
    fh = cfg.get("fx_holidays")
    out["fx_holidays"] = [x for x in FX_HOLIDAYS if x in fh] if isinstance(fh, list) else list(DEFAULTS["fx_holidays"])
    fc = cfg.get("fx_calendars")
    out["fx_calendars"] = [str(x) for x in fc if str(x).startswith("calendar.")][:8] if isinstance(fc, list) else []
    try:
        out["fx_interval"] = max(1, min(240, int(cfg.get("fx_interval") or DEFAULTS["fx_interval"])))
    except (TypeError, ValueError):
        out["fx_interval"] = DEFAULTS["fx_interval"]
    out["fx_night"] = bool(cfg.get("fx_night"))
    out["fx_dash"] = bool(cfg.get("fx_dash"))
    try:
        out["fx_dash_interval"] = max(1, min(240, int(cfg.get("fx_dash_interval") or DEFAULTS["fx_dash_interval"])))
    except (TypeError, ValueError):
        out["fx_dash_interval"] = DEFAULTS["fx_dash_interval"]
    out["view"] = str(cfg.get("view") or "").strip()[:200]
    out["tap_through"] = bool(cfg.get("tap_through"))
    out["page_weather"] = bool(cfg.get("page_weather"))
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
    out["music_view"] = bool(cfg.get("music_view")) and bool(med)
    out["music_auto"] = out["music_view"] and bool(cfg.get("music_auto"))
    me = cfg.get("music_entities")
    out["music_entities"] = [e for e in med if isinstance(me, list) and e in me]
    ma = cfg.get("music_apps")
    apps: list[str] = []
    for a in ma if isinstance(ma, list) else []:
        a = str(a).strip()[:80]
        if a and a.casefold() not in {x.casefold() for x in apps}:
            apps.append(a)
    out["music_apps"] = apps[:30]
    out["music_bg"] = "photo" if cfg.get("music_bg") == "photo" else "cover"
    try:
        out["music_glass"] = max(0, min(90, int(cfg.get("music_glass", 40))))
    except (TypeError, ValueError):
        out["music_glass"] = 40
    try:
        out["music_photo_tint"] = max(0, min(100, int(cfg.get("music_photo_tint", 0))))
    except (TypeError, ValueError):
        out["music_photo_tint"] = 0
    out["music_no_cover_photo"] = bool(cfg.get("music_no_cover_photo"))
    for k in ("music_clock_pos", "music_weather_pos"):
        out[k] = cfg.get(k) if cfg.get(k) in MUSIC_POSITIONS else "top_center"
    out["music_badges_pos"] = cfg.get("music_badges_pos") if cfg.get("music_badges_pos") in MUSIC_BADGE_POSITIONS else "top"
    out["music_source"] = bool(cfg.get("music_source"))
    out["music_source_style"] = "cover" if cfg.get("music_source_style") == "cover" else "badge"
    out["music_source_pos"] = cfg.get("music_source_pos") if cfg.get("music_source_pos") in MUSIC_POSITIONS else "bottom_start"
    out["music_source_edge"] = bool(cfg.get("music_source_edge"))
    out["burn_shift"] = bool(cfg.get("burn_shift"))
    out["weather_fx"] = bool(cfg.get("weather_fx", True))
    out["change_timer"] = bool(cfg.get("change_timer", True))
    out["change_phase"] = bool(cfg.get("change_phase")) and out["photo_source"] in ("weather", "motif", "own", "ambient")
    out["change_weather"] = bool(cfg.get("change_weather")) and out["photo_source"] in ("weather", "ambient")
    out["weather_source"] = "pixabay" if cfg.get("weather_source") in ("pixabay", "pexels") else "repo"
    out["photo_season"] = cfg.get("photo_season", True) is not False
    pm = cfg.get("photo_motifs")
    pm = [x for x in ("landscape", "sky", "city", "forest") if x in pm] if isinstance(pm, list) else []
    out["photo_motifs"] = pm or list(DEFAULTS["photo_motifs"])
    out["backdrop"] = cfg.get("backdrop") if cfg.get("backdrop") in ("tiles", "scrim", "none") else "tiles"
    try:
        bo = int(cfg.get("backdrop_opacity", -1))
    except (TypeError, ValueError):
        bo = -1
    out["backdrop_opacity"] = bo if 0 <= bo <= 100 else -1
    pt = cfg.get("photo_transition")
    out["photo_transition"] = pt if pt in PHOTO_TRANSITIONS else DEFAULTS["photo_transition"]
    out["transition_ms"] = max(200, min(5000, int(cfg.get("transition_ms") or DEFAULTS["transition_ms"])))
    pos = cfg.get("positions") if isinstance(cfg.get("positions"), dict) else {}
    # nur gewählte Stellen speichern; fehlende = Vorgabe je Inhalt (default_slot), damit ein Inhaltswechsel sie mitnimmt
    out["positions"] = {e: pos[e] for e in ELEMENTS if pos.get(e) in SLOTS}
    out["gestures"] = bool(cfg.get("gestures", True))
    ga = cfg.get("gesture_actions") if isinstance(cfg.get("gesture_actions"), dict) else {}
    out["gesture_actions"] = {k: ga[k] if ga.get(k) in GESTURE_ACTIONS else DEFAULTS["gesture_actions"][k] for k in GESTURE_KINDS}
    out["entity_multiline"] = bool(cfg.get("entity_multiline"))
    for key, dom in (("agenda_calendars", "calendar."), ("agenda_todos", "todo.")):
        lst: list[str] = []
        for e in cfg.get(key) if isinstance(cfg.get(key), list) else []:
            e = str(e)
            if e.startswith(dom) and e not in lst:
                lst.append(e)
        out[key] = lst[:MAX_ENTITIES]
    for key, lo, hi in (("agenda_before", 0, 60 * 24 * 30), ("agenda_after", 0, 60 * 24 * 30),
                        ("agenda_max", 1, 10), ("agenda_days_ahead", 1, 60)):
        out[key] = _clamp(cfg.get(key, DEFAULTS[key]), lo, hi, DEFAULTS[key], key == "agenda_before")
    out["agenda_until"] = "start" if cfg.get("agenda_until") == "start" else "end"
    out["agenda_todo_without_due"] = "show" if cfg.get("agenda_todo_without_due") == "show" else "hide"
    out["agenda_keep_overdue"] = cfg.get("agenda_keep_overdue", True) is not False
    srcs = cfg.get("agenda_sources") if isinstance(cfg.get("agenda_sources"), dict) else {}
    out["agenda_sources"] = {}
    for e in out["agenda_calendars"] + out["agenda_todos"]:
        o = srcs.get(e) if isinstance(srcs.get(e), dict) else {}
        n: dict[str, Any] = {}
        if "before" in o and (b := _clamp(o["before"], 0, 60 * 24 * 30, None, True)) is not None:
            n["before"] = b
        if "after" in o and (a := _clamp(o["after"], 0, 60 * 24 * 30, None)) is not None:
            n["after"] = a
        if e.startswith("calendar."):
            if o.get("until") in ("end", "start"):
                n["until"] = o["until"]
            if "days_ahead" in o and (d := _clamp(o["days_ahead"], 1, 60, None)) is not None:
                n["days_ahead"] = d
        else:
            if isinstance(o.get("keep_overdue"), bool):
                n["keep_overdue"] = o["keep_overdue"]
            if o.get("todo_without_due") in ("show", "hide"):
                n["todo_without_due"] = o["todo_without_due"]
        if n:
            out["agenda_sources"][e] = n
    out["agenda_style"] = cfg.get("agenda_style") if cfg.get("agenda_style") in ("list", "tiles", "timeline") else "list"
    out["agenda_tap"] = cfg.get("agenda_tap") if cfg.get("agenda_tap") in ("details", "card", "none") else "details"
    names = cfg.get("entity_names") if isinstance(cfg.get("entity_names"), dict) else {}
    out["entity_names"] = {e: n for e in out["entities"] if (n := _name(names.get(e))) is not None}
    siz = cfg.get("sizes") if isinstance(cfg.get("sizes"), dict) else {}
    out["sizes"] = {e: siz[e] for e in ELEMENTS if siz.get(e) in SIZES}
    tf = str(cfg.get("time_format") or "")
    out["time_format"] = tf if tf in TIME_FORMATS else DEFAULTS["time_format"]
    out["face_style"] = cfg.get("face_style") if cfg.get("face_style") in FACE_STYLES else DEFAULTS["face_style"]
    out["border"] = bool(cfg.get("border", True))
    out["clock_backdrop"] = bool(cfg.get("clock_backdrop", False))
    out["ticks"] = cfg.get("ticks") if cfg.get("ticks") in TICKS else DEFAULTS["ticks"]
    out["seconds_motion"] = cfg.get("seconds_motion") if cfg.get("seconds_motion") in SECONDS_MOTIONS else DEFAULTS["seconds_motion"]
    cd = cfg.get("clock_date")
    out["clock_date"] = [x for x in CLOCK_DATE if isinstance(cd, list) and x in cd]
    ec = cfg.get("entity_content")
    out["entity_content"] = [x for x in ENTITY_CONTENT if x in ec] if isinstance(ec, list) else list(DEFAULTS["entity_content"])
    mc = cfg.get("media_content")
    out["media_content"] = [x for x in MEDIA_CONTENT if x in mc] if isinstance(mc, list) else list(DEFAULTS["media_content"])
    return out


def payload(dev: dict[str, Any]) -> dict[str, Any]:
    return {"type": "saver_config", "config": config(dev)}
