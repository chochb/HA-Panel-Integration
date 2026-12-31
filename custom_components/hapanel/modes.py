"""Modi (ab 3.1.0): Einstellungssätze, die je Display umgeschaltet werden (Standard, Nicht stören, Fokus, Schlafen, eigene).

Ein Modus speichert nur Abweichungen vom Standard ({Einstellung: Wert}, Schlüssel wie layout.PANEL_ONLY plus einige
Sonderfälle, siehe CATALOG). Name, Symbol, Farbe und Zeitplan sind für alle Displays gleich; die Abweichungen gelten ab
3.1.5b5 je Display (per_display[dev_id]). overrides ist nur noch die Vorlage für Displays ohne eigene Werte (neue Displays,
Vorgaben der mitgelieferten Modi); übertragen wird über das Kopieren je Abschnitt (cards.py, Id „modes.<mode_id>“).
Umgeschaltet wird je Display (select …_modus, Aktion hapanel.set_mode, Zeitplan, Schnellwahl am Display).

Beim Einschalten merkt sich die Integration den bisherigen Wert jeder überschriebenen Einstellung (base) und setzt die
Werte des Modus über dieselben Wege wie die Seitenleiste. Zurück zu Standard schreibt base zurück. Was Entitäten und
Automationen während eines Modus an einer überschriebenen Einstellung ändern, gilt damit nur bis zum nächsten Wechsel.
Gespeichert in hub.modes (Definitionen) und devices[id]["op_mode"] = {id, source, since, until, base, applied}.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_point_in_utc_time, async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import DOMAIN, SIGNAL_DEVICE_UPDATE

_LOGGER = logging.getLogger(__name__)

STANDARD = "standard"
SOURCES = ("manual", "schedule", "automation", "display", "timer")
SIGNAL_MODES = f"{DOMAIN}_modes"

# (Gruppe, Einstellung) – Reihenfolge = Anzeige in der Seitenleiste. Ab 3.2.9a17 Gruppen = Bereiche der Konfigseite
# (dash, screen, saver, timer, badges, voice, thermostat, system); Animationen, Pop-ups, Sprachassistent an/aus raus
# (alte Abweichungen dazu bleiben gespeichert, wirken aber nicht mehr). Gesten/Tasten folgen mit der App-Alpha.
CATALOG: tuple[tuple[str, str], ...] = (
    ("dash", "dashboard"), ("dash", "header"), ("dash", "zoom"), ("dash", "theme"), ("dash", "theme_mode"),
    ("dash", "sub_back"), ("dash", "tap_assist"),
    ("screen", "saver_after"), ("screen", "auto_off"), ("screen", "screen_saver_delay"),
    ("screen", "wake_on_touch"), ("screen", "proximity_action"), ("screen", "notification_action"),
    ("screen", "presence_absent"), ("screen", "presence_present"), ("screen", "home_on_wake"),
    ("screen", "auto_brightness"), ("screen", "brightness"), ("screen", "saver_dim"),
    ("saver", "saver_enabled"), ("saver", "saver_content"), ("saver", "saver_weather_fx"), ("saver", "saver_photo_source"),
    ("saver", "saver_photo_interval"), ("saver", "saver_view"), ("saver", "saver_clock"), ("saver", "saver_media"),
    ("saver", "live_saver"),
    ("timer", "timer_end"), ("timer", "timer_edge"),
    # ab 3.2.8rc5: „Klingelt auf“ (Nirgends/Display/Lautsprecher/Beide) setzt Display-Ton und Lautsprecher gemeinsam
    # (timer_sounds.ring_at_changes); steht nach voice_timer_sound und gewinnt.
    ("timer", "voice_timer_sound"), ("timer", "voice_timer_ring_at"), ("timer", "voice_timer_ring"),
    ("timer", "voice_speaker_ring_volume"), ("timer", "timer_presence"),
    ("badges", "live_badges"), ("badges", "live_mode"), ("badges", "live_presence"), ("badges", "notify_mute"),
    ("voice", "voice_pause"), ("voice", "voice_wake_word"), ("voice", "voice_wake_word_2"), ("voice", "voice_sensitivity"),
    ("voice", "voice_sound"), ("voice", "voice_tone"), ("voice", "voice_tone_volume"), ("voice", "voice_think_tone"),
    ("voice", "voice_visual"), ("voice", "speaker_voice"), ("voice", "touch_sound"),
    ("thermostat", "thermo_preset"), ("thermostat", "thermo_comfort"),
    ("system", "settings_access"),
    # ab 3.2.9a18: nur je Benutzer (P) – Assistent, Termine und To-dos im Schoner
    ("voice", "voice_pipeline"), ("saver", "agenda_calendars"), ("saver", "agenda_todos"),
)
KEYS = tuple(k for _, k in CATALOG)
GROUP = {k: g for g, k in CATALOG}
# ab 3.2.9a17: Einstellungen in den Abschnitten eines Displays (Abschnitt, Feld)
PATHS: dict[str, tuple[str, str]] = {
    "saver_view": ("saver", "view"), "saver_clock": ("saver", "clock"), "saver_media": ("saver", "media"),
    "timer_end": ("voice", "timer_end"), "timer_edge": ("voice", "timer_edge"), "speaker_voice": ("voice", "speaker_voice"),
    "live_presence": ("presence", "live"), "agenda_calendars": ("saver", "agenda_calendars"), "agenda_todos": ("saver", "agenda_todos"),
}
# ab 3.2.9a18: was ein Modus (M) bzw. ein Benutzer (P) anders setzen kann; Vorrang Standard < Benutzer < Modus
PERSON_ONLY = frozenset({"voice_pipeline", "agenda_calendars", "agenda_todos"})
PERSON_KEYS = frozenset({
    "dashboard", "zoom", "theme", "theme_mode", "sub_back", "tap_assist", "home_on_wake",
    "saver_content", "saver_photo_source", "saver_view", "saver_media", "voice_timer_sound",
    "voice_pause", "voice_wake_word", "voice_wake_word_2", "voice_sound", "voice_tone", "voice_tone_volume", "voice_think_tone",
    "voice_visual", "speaker_voice", "voice_speaker_ring_volume", "thermo_comfort", "settings_access", *PERSON_ONLY,
})
GUEST = "guest"
# ab 3.3.0a3: Anzeigename von GUEST („Kein Benutzer“) je HA-Sprache, und was set_person/Auswahl dafür annimmt
GUEST_NAMES = {"de": "Kein Benutzer", "en": "No user", "fr": "Aucun utilisateur", "es": "Ningún usuario", "it": "Nessun utente",
               "nl": "Geen gebruiker", "pl": "Brak użytkownika", "sk": "Žiadny používateľ"}
GUEST_ALIASES = {GUEST, "none", "gast", *(n.lower() for n in GUEST_NAMES.values())}
PERSON_PREFIX = "p_"
# Anzeige am Display (Karte „Am Display“): Kreis/Badge, Lage je Dashboard/Schoner, Größe, Antippen
# ab 3.3.2a1 (Reiter Dashboard / Bildschirmschoner / Musikschoner): je Ort Anzeigen, Position, Lage, Größe, Antippen.
# Schoner: Anzeigen/Position/Größe stehen in den Schoner-Einstellungen (who, positions.who, sizes.who); place_saver
# „image“ = Feld im Raster, „edge“ = am Bildschirmrand. Musikschoner: pos_music ohne Mitte (dort ist das Cover).
# tap_<ort> leer = wie „tap“.
INDICATOR_DEFAULTS: dict[str, Any] = {
    "show": "off", "mode": True, "user": True, "pos_dash": 2, "pos_saver": 8, "place_dash": "edge", "place_saver": "image",
    "size_dash": "m", "size_saver": "m", "tap": "pick", "reset": "never", "always": False,
    "dash": True, "pos_music": 2, "place_music": "edge", "size_music": "s", "tap_dash": "", "tap_saver": "", "tap_music": "",
}
INDICATOR_CHOICES: dict[str, tuple] = {
    "show": ("off", "circle", "badge"), "place_dash": ("edge", "image"), "place_saver": ("edge", "image"), "place_music": ("edge", "image"),
    "size_dash": ("s", "m", "l"), "size_saver": ("s", "m", "l"), "size_music": ("s", "m", "l"), "tap": ("none", "pick", "cycle"),
    "tap_dash": ("", "none", "pick", "cycle"), "tap_saver": ("", "none", "pick", "cycle"), "tap_music": ("", "none", "pick", "cycle"),
    "reset": ("never", "saver", "absent"),
}
MUSIC_COVER_POS = 4  # Mitte/Mitte im Musikschoner = Cover
# ab 3.3.2a2 („Zeigen als, Zeigt, Auch ohne … ebenfalls für die Einzelauswahl“): je Ort eigene Form und eigener Inhalt.
# show bleibt der Hauptschalter (off = nirgends) und die Form für ältere Apps; fehlen die Ortswerte, gelten show/mode/user/always.
PLACES = ("dash", "saver", "music")
PLACE_BOOLS = tuple(f"{k}_{w}" for k in ("mode", "user", "always") for w in PLACES)
for _w in PLACES:
    INDICATOR_CHOICES[f"show_{_w}"] = ("circle", "badge")
SPECIAL = ("brightness", "notify_mute", "live_badges", "live_saver", "theme", "header")
# ab 3.3.0a1: Werte, die sich am Gerät von selbst ändern (Helligkeitsautomatik, Thermostat-Zeitplan) – keine Übernahme als Standard
DRIFT_KEYS = frozenset({"brightness", "thermo_preset"})

# Vorgaben (beim ersten Laden angelegt, danach frei änderbar; nur Standard ist fest)
PRESETS: tuple[dict[str, Any], ...] = (
    {"id": "dnd", "icon": "mdi:minus-circle-outline", "color": "#7e57c2",
     "overrides": {"notify_mute": True, "notification_action": "none", "touch_sound": False, "voice_pause": True}},
    {"id": "focus", "icon": "mdi:target", "color": "#1e88e5",
     "overrides": {"notification_action": "none", "live_badges": False, "saver_content": "clock", "proximity_action": "none"}},
    {"id": "sleep", "icon": "mdi:power-sleep", "color": "#5e35b1",
     "overrides": {"theme_mode": "dark", "brightness": 5, "auto_brightness": False, "saver_content": "clock", "saver_dim": 10,
                   "auto_off": True, "screen_saver_delay": 60, "proximity_action": "none", "notification_action": "none",
                   "notify_mute": True, "touch_sound": False, "voice_pause": True}},
)
PRESET_NAMES = {
    "de": {"standard": "Standard", "dnd": "Nicht stören", "focus": "Fokus", "sleep": "Schlafen"},
    "en": {"standard": "Standard", "dnd": "Do not disturb", "focus": "Focus", "sleep": "Sleep"},
    # ab 3.2.8b9: Vorgaben auch in FR/NL/ES/IT/PL (nur beim ersten Anlegen; „Standard“ bleibt überall gleich)
    "fr": {"standard": "Standard", "dnd": "Ne pas déranger", "focus": "Concentration", "sleep": "Sommeil"},
    "nl": {"standard": "Standard", "dnd": "Niet storen", "focus": "Focus", "sleep": "Slapen"},
    "es": {"standard": "Standard", "dnd": "No molestar", "focus": "Concentración", "sleep": "Dormir"},
    "it": {"standard": "Standard", "dnd": "Non disturbare", "focus": "Concentrazione", "sleep": "Sonno"},
    "pl": {"standard": "Standard", "dnd": "Nie przeszkadzać", "focus": "Skupienie", "sleep": "Sen"},
}


def preset_name(lang: str | None, mode_id: str) -> str:
    names = PRESET_NAMES.get((lang or "en").split("-")[0], PRESET_NAMES["en"])
    return names.get(mode_id, mode_id)


def defaults(lang: str | None) -> list[dict[str, Any]]:
    return [{**p, "name": preset_name(lang, p["id"]), "overrides": dict(p["overrides"]), "per_display": {},
             "schedule": None, "schedule_displays": [], "pd": 2, "vp": 1} for p in PRESETS]


def _migrate_voice_pause(mode: dict[str, Any]) -> None:
    """ab 3.2.4b6: „Nicht stören“ und „Schlafen“ pausieren die Sprache, statt sie auszuschalten (Ausschalten entfernt
    Satellit/ESPHome-Gerät, beim Einschalten startet die Einrichtung neu). Nur die Vorgaben; eigene Modi bleiben."""
    mode["vp"] = 1
    if mode.get("id") not in ("dnd", "sleep"):
        return
    for ov in (mode.get("overrides"), *(mode.get("per_display") or {}).values()):
        if not isinstance(ov, dict) or "voice_pause" in ov:
            continue
        if mode["id"] == "sleep" and ov.get("voice_assistant") is False:
            ov.pop("voice_assistant")
            ov["voice_pause"] = True
        elif mode["id"] == "dnd" and "voice_assistant" not in ov:
            ov["voice_pause"] = True


def normalize_value(key: str, value: Any) -> Any:
    """Wert in die gespeicherte Form bringen (Zahlen als Zahl, Schalter als bool, Auswahlen als Text)."""
    if value is None:
        return None
    if key in ("brightness", "screen_saver_delay", "saver_after", "saver_dim", "saver_photo_interval", "thermo_comfort",
               "voice_sensitivity", "voice_tone_volume"):
        return float(value) if not float(value).is_integer() else int(float(value))
    if isinstance(value, str) and key in ("auto_brightness", "auto_off", "wake_on_touch", "home_on_wake", "saver_enabled",
                                          "saver_weather_fx", "notify_mute", "live_badges", "live_saver", "touch_sound",
                                          "voice_assistant", "voice_pause", "voice_sound", "header", "sub_back", "timer_end",
                                          "timer_edge", "live_presence"):
        return value.lower() in ("1", "true", "on", "yes")
    if key == "saver_media":
        return [str(v) for v in (value if isinstance(value, list) else [value]) if v][:4]
    if key in ("agenda_calendars", "agenda_todos"):  # ab 3.3.0b2 ohne Obergrenze
        return list(dict.fromkeys(str(v) for v in (value if isinstance(value, list) else [value]) if v))
    if isinstance(value, bool):
        return value
    return value if isinstance(value, (int, float)) else str(value)



def _place_fallback(ind: dict[str, Any]) -> None:
    """ab 3.3.2a2: fehlende Ortswerte (show_/mode_/user_/always_<ort>) aus den gemeinsamen Werten ergänzen."""
    shape = ind.get("show") if ind.get("show") in ("circle", "badge") else "circle"
    for w in PLACES:
        ind.setdefault(f"show_{w}", shape)
        for k in ("mode", "user", "always"):
            ind.setdefault(f"{k}_{w}", bool(ind.get(k)))

class ModeManager:
    """Modi aller Displays. Hängt am Hub (hub.mode_manager), Definitionen in hub.modes (gespeichert)."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self._timers: dict[str, CALLBACK_TYPE] = {}
        self._unsub_schedules: CALLBACK_TYPE | None = None

    # --- Definitionen ----------------------------------------------------------------------------------------

    @property
    def modes(self) -> list[dict[str, Any]]:
        if not isinstance(self.hub.modes, list):
            self.hub.modes = defaults(self.hass.config.language)
        self._migrate()
        return self.hub.modes

    def _migrate(self) -> None:
        """Bis 3.1.5b4 galten Abweichungen für alle Displays (overrides) plus eigene je Display. Ab b5 je Display:
        jedes vorhandene Display bekommt die bisher wirksamen Werte als eigene, overrides bleibt Vorlage für neue."""
        todo = [m for m in self.hub.modes if m.get("pd") != 2]
        for m in todo:
            pd = m.setdefault("per_display", {})
            for dev_id in set(self.hub.devices) | set(pd):
                pd[dev_id] = {**(m.get("overrides") or {}), **(pd.get(dev_id) or {})}
            m["pd"] = 2
        vp = [m for m in self.hub.modes if not m.get("vp")]
        for m in vp:
            _migrate_voice_pause(m)
        if todo or vp:
            self.hub._save()

    def get(self, mode_id: str | None) -> dict[str, Any] | None:
        """Modus oder Benutzer (Kennung mit „p_“) zur Kennung."""
        if mode_id and str(mode_id).startswith(PERSON_PREFIX):
            return next((p for p in self.persons if p["id"] == mode_id), None)
        return next((m for m in self.modes if m["id"] == mode_id), None)

    # --- Benutzer (ab 3.2.9a18) ------------------------------------------------------------------------------

    @property
    def persons(self) -> list[dict[str, Any]]:
        if not isinstance(getattr(self.hub, "persons", None), list):
            self.hub.persons = []
            self.sync_persons(save=False)
        return self.hub.persons

    def sync_persons(self, save: bool = True) -> int:
        """Personen aus Home Assistant (person.*) übernehmen, die es noch nicht gibt; Rückgabe = neu angelegt."""
        have = {p.get("entity") for p in self.hub.persons or []}
        added = 0
        for st in sorted(self.hass.states.async_all("person"), key=lambda x: x.entity_id):
            if st.entity_id in have:
                continue
            self.hub.persons.append(self._new_person(st.attributes.get("friendly_name") or st.entity_id.split(".", 1)[1], st.entity_id))
            added += 1
        if added and save:
            self._changed()
        return added

    def _new_person(self, name: str, entity: str | None = None) -> dict[str, Any]:
        return {"id": PERSON_PREFIX + uuid.uuid4().hex[:8], "name": name, "entity": entity, "icon": "mdi:account-circle",
                "color": "#00897b", "overrides": {}, "per_display": {}, "pd": 2}

    def person_name(self, pid: str) -> str:
        if pid == GUEST:
            # ab 3.3.0a3: Standard heißt „Kein Benutzer“ (Kennung bleibt „guest“); ein Gast ist ein eigener Benutzer
            return GUEST_NAMES.get((self.hass.config.language or "en")[:2], GUEST_NAMES["en"])
        p = self.get(pid)
        return p["name"] if p else pid

    def person_options(self) -> list[str]:
        return [self.person_name(GUEST), *(p["name"] for p in self.persons)]

    def person_by_name(self, name: str) -> str | None:
        low = str(name).strip().lower()
        p = next((p for p in self.persons if p["id"] == name or p["name"].lower() == low or p.get("entity") == name), None)
        if p:
            return p["id"]
        # erst echte Benutzer (z. B. einer namens „Gast“), dann die Namen für „Kein Benutzer“ (alt: guest/Gast)
        if low in GUEST_ALIASES or low == self.person_name(GUEST).lower():
            return GUEST
        return None

    def person(self, dev_id: str) -> str:
        pid = ((self.hub.devices.get(dev_id) or {}).get("op_person") or {}).get("id") or GUEST
        return pid if pid == GUEST or self.get(pid) else GUEST

    def person_state(self, dev_id: str) -> dict[str, Any]:
        st = (self.hub.devices.get(dev_id) or {}).get("op_person") or {}
        pid = self.person(dev_id)
        p = self.get(pid) or {}
        return {"id": pid, "name": self.person_name(pid), "icon": p.get("icon", "mdi:account-outline"), "color": p.get("color"),
                "picture": self._picture(p), "source": st.get("source"), "since": st.get("since")}

    def _picture(self, p: dict[str, Any]) -> str | None:
        """Benutzerbild (ab 3.3.0a2): image „own“ = eigenes Bild (image_url), „icon“ = keins (Symbol), sonst das Bild der Person aus HA."""
        img = p.get("image")
        if img == "icon":
            return None
        if img == "own" and p.get("image_url"):
            return str(p["image_url"])
        st = self.hass.states.get(p["entity"]) if p.get("entity") else None
        return st.attributes.get("entity_picture") if st else None

    async def async_save_person(self, data: dict[str, Any]) -> dict[str, Any]:
        pid = data.get("id")
        p = self.get(pid) if pid else None
        if p is None:
            name = str(data.get("name") or "").strip()
            if not name:
                raise ValueError("name required")
            p = self._new_person(name, data.get("entity") or None)
            self.persons.append(p)
        for k in ("name", "icon", "color"):
            if data.get(k):
                p[k] = str(data[k]).strip()
        if "entity" in data:
            p["entity"] = data["entity"] or None
        if "image_url" in data:
            url = str(data["image_url"] or "").strip()
            if url and not url.startswith(("/api/image/serve/", "https://", "http://")):
                raise ValueError("invalid image")
            p["image_url"] = url or None
        if "image" in data:
            if data["image"] not in (None, "", "ha", "own", "icon"):
                raise ValueError("invalid image")
            p["image"] = data["image"] if data["image"] in ("own", "icon") else None
        if any(o["name"].lower() == p["name"].lower() for o in self.persons if o is not p) or p["name"].lower() in (self.person_name(GUEST).lower(), "none"):
            raise ValueError("name exists")
        self._changed()
        return p

    async def async_delete_person(self, pid: str) -> None:
        p = self.get(pid)
        if p is None:
            return
        for dev_id in self.hub.devices:
            if self.person(dev_id) == pid:
                await self.async_set_person(dev_id, GUEST, "manual")
        self.persons.remove(p)
        self._changed()

    async def async_set_person(self, dev_id: str, pid: str, source: str = "manual") -> None:
        dev = self.hub.devices.get(dev_id)
        if dev is None:
            raise LookupError("Unknown display")
        if pid != GUEST and self.get(pid) is None:
            raise ValueError("unknown person")
        dev["op_person"] = {"id": pid, "source": source if source in SOURCES else "manual", "since": dt_util.utcnow().isoformat()}
        await self._apply(dev_id)
        async_dispatcher_send(self.hass, SIGNAL_MODES)

    def indicator(self, dev_id: str) -> dict[str, Any]:
        out = {**INDICATOR_DEFAULTS, **((self.hub.devices.get(dev_id) or {}).get("indicator") or {})}
        _place_fallback(out)
        return out

    async def async_set_indicator(self, dev_id: str, values: dict[str, Any]) -> None:
        dev = self.hub.devices.get(dev_id)
        if dev is None:
            raise LookupError("Unknown display")
        cur = dev.setdefault("indicator", {})
        # ab 3.3.2a2: beim ersten Ortswert alle Orte aus den bisherigen gemeinsamen Werten festschreiben,
        # damit eine Änderung am Dashboard (spiegelt sich für ältere Apps in show/mode/user/always) die anderen Orte nicht mitzieht
        if any(k.startswith(("show_", "mode_", "user_", "always_")) for k in values):
            eff = {**INDICATOR_DEFAULTS, **cur}
            _place_fallback(eff)
            for w in PLACES:
                for k in ("show", "mode", "user", "always"):
                    cur.setdefault(f"{k}_{w}", eff[f"{k}_{w}"])
        for k, v in values.items():
            if k in ("mode", "user", "always", "dash") or k in PLACE_BOOLS:
                cur[k] = bool(v)
                if k.endswith("_dash") and k != "dash":
                    cur[k[:-5]] = bool(v)
            elif k in ("pos_dash", "pos_saver"):
                cur[k] = max(0, min(8, int(v)))
            elif k == "pos_music":
                pos = int(v)
                if not 0 <= pos <= 8 or pos == MUSIC_COVER_POS:
                    raise ValueError(f"invalid {k}")
                cur[k] = pos
            elif k in INDICATOR_CHOICES and v in INDICATOR_CHOICES[k]:
                cur[k] = v
                if k == "show_dash" and cur.get("show", "off") != "off":
                    cur["show"] = v
            else:
                raise ValueError(f"invalid {k}")
        self.hub._save()
        self.push(dev_id)

    def _layer(self, dev_id: str) -> dict[str, Any]:
        """Wirksame Abweichungen: Benutzer, darüber der Modus (Vorrang Standard < Benutzer < Modus)."""
        pid, mid = self.person(dev_id), self.active(dev_id)
        out = {k: v for k, v in self.overrides(pid, dev_id).items() if k in PERSON_KEYS} if pid != GUEST else {}
        if mid != STANDARD:
            out.update({k: v for k, v in self.overrides(mid, dev_id).items() if k not in PERSON_ONLY})
        return out

    async def _apply(self, dev_id: str) -> None:
        """Ebenen neu anwenden: nicht mehr abweichende Werte zurück auf Standard, neue setzen."""
        dev = self.hub.devices[dev_id]
        st = dev.setdefault("op_mode", {"id": STANDARD})
        base: dict[str, Any] = st.setdefault("base", {})
        new = self._layer(dev_id)
        self._adopt_manual(dev_id, st, list(base))
        applied: dict[str, Any] = st.setdefault("applied", {})
        for key in [k for k in base if k not in new]:
            applied.pop(key, None)
            await self._try_write(dev_id, key, base.pop(key))
        for key in new:
            if key not in base:
                base[key] = self.read(dev_id, key)
        for key, value in new.items():
            await self._try_write(dev_id, key, value)
            self._mark_applied(dev_id, st, key, value)
        self.hub._save()
        self.push(dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    def by_name(self, name: str) -> str | None:
        """Kennung zu Name oder Kennung (Groß/klein egal); Standard ist immer da."""
        low = str(name).strip().lower()
        if low in (STANDARD, preset_name(self.hass.config.language, STANDARD).lower()):
            return STANDARD
        m = next((m for m in self.modes if m["id"] == name or m["name"].lower() == low), None)
        return m["id"] if m else None

    def name(self, mode_id: str) -> str:
        if mode_id == STANDARD:
            return preset_name(self.hass.config.language, STANDARD)
        m = self.get(mode_id)
        return m["name"] if m else mode_id

    def options(self) -> list[str]:
        return [self.name(STANDARD), *(m["name"] for m in self.modes)]

    def overrides(self, mode_id: str, dev_id: str) -> dict[str, Any]:
        m = self.get(mode_id)
        if m is None:
            return {}
        pd = m.get("per_display") or {}
        raw = pd[dev_id] if dev_id in pd else (m.get("overrides") or {})
        return {k: v for k, v in raw.items() if k in KEYS}

    async def async_save_mode(self, data: dict[str, Any]) -> dict[str, Any]:
        """Modus anlegen (ohne id) oder Name/Symbol/Farbe/Zeitplan ändern."""
        mode_id = data.get("id")
        m = self.get(mode_id) if mode_id else None
        if m is None:
            name = str(data.get("name") or "").strip()
            if not name:
                raise ValueError("name required")
            m = {"id": mode_id if mode_id and mode_id != STANDARD else uuid.uuid4().hex[:8], "name": name, "icon": "mdi:star-outline",
                 "color": "#00897b", "overrides": {}, "per_display": {}, "schedule": None, "schedule_displays": [], "pd": 2, "vp": 1}
            self.modes.append(m)
        for k in ("name", "icon", "color"):
            if data.get(k):
                m[k] = str(data[k]).strip()
        if "schedule" in data:
            m["schedule"] = data["schedule"] or None
        if "schedule_displays" in data:
            m["schedule_displays"] = [d for d in data["schedule_displays"] if d in self.hub.devices]
        if any(o["name"].lower() == m["name"].lower() for o in self.modes if o is not m) or m["name"].lower() == self.name(STANDARD).lower():
            raise ValueError("name exists")
        self._changed()
        self.watch_schedules()
        return m

    async def async_delete_mode(self, mode_id: str) -> None:
        m = self.get(mode_id)
        if m is None:
            return
        for dev_id, dev in self.hub.devices.items():
            if (dev.get("op_mode") or {}).get("id") == mode_id:
                await self.async_activate(dev_id, STANDARD, "manual")
        self.modes.remove(m)
        self._changed()
        self.watch_schedules()

    async def async_set_override(self, mode_id: str, key: str, value: Any, dev_id: str | None = None) -> None:
        """Abweichung setzen (value None = wieder wie Standard); ab 3.1.5b5 je Display (dev_id). Ohne dev_id: Vorlage und
        alle Displays (nur noch für Aktionen/Altaufrufe). Wirkt sofort."""
        m = self.get(mode_id)
        if m is None or key not in KEYS:
            raise ValueError("unknown mode or setting")
        value = normalize_value(key, value)
        pd = m.setdefault("per_display", {})
        if dev_id:
            targets = [pd.setdefault(dev_id, dict(m.get("overrides") or {}))]
        else:
            targets = [m.setdefault("overrides", {}), *pd.values()]
        for target in targets:
            if value is None:
                target.pop(key, None)
            else:
                target[key] = value
        self._changed()
        await self._reapply(mode_id, [dev_id] if dev_id else list(self.hub.devices), {key})

    async def async_set_display(self, mode_id: str, dev_id: str, values: dict[str, Any]) -> None:
        """Alle Abweichungen eines Modus für ein Display ersetzen (Kopieren auf andere Displays)."""
        m = self.get(mode_id)
        if m is None or dev_id not in self.hub.devices:
            raise ValueError("unknown mode or display")
        old = self.overrides(mode_id, dev_id)
        m.setdefault("per_display", {})[dev_id] = {k: normalize_value(k, v) for k, v in values.items() if k in KEYS}
        self._changed()
        await self._reapply(mode_id, [dev_id], set(old) | set(values))

    async def _reapply(self, mode_id: str, dev_ids: list[str], keys: set[str]) -> None:
        """Läuft der Modus an diesen Displays, geänderte Einstellungen sofort setzen bzw. zurückstellen."""
        for did in dev_ids:
            dev = self.hub.devices.get(did) or {}
            state = dev.get("op_mode") or {}
            if state.get("id") != mode_id and self.person(did) != mode_id:
                continue
            eff = self._layer(did)
            state = dev.setdefault("op_mode", state or {"id": STANDARD})
            base = state.setdefault("base", {})
            self._adopt_manual(did, state, keys)
            for key in keys:
                if key in eff:
                    if key not in base:
                        base[key] = self.read(did, key)
                    await self.write(did, key, eff[key])
                    self._mark_applied(did, state, key, eff[key])
                elif key in base:
                    state.setdefault("applied", {}).pop(key, None)
                    await self.write(did, key, base.pop(key))
            self.hub._save()

    def _mark_applied(self, dev_id: str, st: dict[str, Any], key: str, value: Any) -> None:
        """ab 3.3.0a1: gesetzten Wert merken – geschrieben und wie das Display ihn danach meldet (Vergleich in _adopt_manual)."""
        try:
            st.setdefault("applied", {})[key] = [normalize_value(key, value), self.read(dev_id, key)]
        except Exception as err:  # noqa: BLE001 - Merken darf das Setzen nicht verhindern
            _LOGGER.debug("%s: mode setting %s not tracked: %s", dev_id, key, err)

    def _adopt_manual(self, dev_id: str, st: dict[str, Any], keys: Any) -> None:
        """ab 3.3.0a1: Wert, den eine Ebene setzt, inzwischen außerhalb geändert (Zeile in der Standard-Ansicht, Automation) →
        diese Änderung ist der neue Standard und gilt nach dem Modus/Benutzer weiter, statt vom alten Standard überschrieben zu werden."""
        base = st.get("base") or {}
        applied = st.get("applied") or {}
        for key in keys:
            if key in DRIFT_KEYS or key not in base or key not in applied:
                continue
            try:
                cur = self.read(dev_id, key)
                if cur is None:
                    continue
                cur_n = normalize_value(key, cur)
                wrote, seen = applied[key]
                if cur_n == wrote or (seen is not None and cur_n == normalize_value(key, seen)):
                    continue
            except Exception as err:  # noqa: BLE001 - im Zweifel alten Standard behalten
                _LOGGER.debug("%s: mode setting %s not compared: %s", dev_id, key, err)
                continue
            _LOGGER.debug("%s: %s changed during mode/user (%r), new standard", dev_id, key, cur_n)
            base[key] = cur_n

    async def async_set_standard(self, dev_id: str, key: str, value: Any) -> None:
        """Standardwert setzen: im laufenden Modus überschrieben → nur für die Rückkehr merken, sonst sofort."""
        state = (self.hub.devices.get(dev_id) or {}).get("op_mode") or {}
        if key in (state.get("base") or {}):
            state["base"][key] = normalize_value(key, value)
            self.hub._save()
            return
        await self.write(dev_id, key, value)

    # --- Umschalten ------------------------------------------------------------------------------------------

    def active(self, dev_id: str) -> str:
        mode_id = ((self.hub.devices.get(dev_id) or {}).get("op_mode") or {}).get("id") or STANDARD
        return mode_id if mode_id == STANDARD or self.get(mode_id) else STANDARD

    def state(self, dev_id: str) -> dict[str, Any]:
        st = (self.hub.devices.get(dev_id) or {}).get("op_mode") or {}
        mode_id = self.active(dev_id)
        m = self.get(mode_id) or {}
        return {"id": mode_id, "name": self.name(mode_id), "icon": m.get("icon", "mdi:circle-outline"), "color": m.get("color"),
                "source": st.get("source"), "since": st.get("since"), "until": st.get("until"),
                "overridden": sorted((st.get("base") or {}).keys())}

    async def async_activate(self, dev_id: str, mode_id: str, source: str = "manual", until: datetime | None = None) -> None:
        dev = self.hub.devices.get(dev_id)
        if dev is None:
            raise LookupError("Unknown display")
        if mode_id != STANDARD and self.get(mode_id) is None:
            raise ValueError("unknown mode")
        self._cancel_timer(dev_id)
        old = dev.get("op_mode") or {}
        # ab 3.2.9a18: Werte setzt _apply aus Benutzer + Modus; base (Standardwerte überschriebener Einstellungen) bleibt
        dev["op_mode"] = {"id": mode_id, "source": source if source in SOURCES else "manual",
                          "since": dt_util.utcnow().isoformat(), "until": until.isoformat() if until else None,
                          "base": dict(old.get("base") or {}), "applied": dict(old.get("applied") or {})}
        await self._apply(dev_id)
        if until is not None:
            self._timers[dev_id] = async_track_point_in_utc_time(self.hass, self._expired(dev_id), until)
        _LOGGER.debug("%s: mode %s (%s, until %s)", dev_id, mode_id, source, until)

    def _expired(self, dev_id: str):
        @callback
        def _run(_now: datetime) -> None:
            self._timers.pop(dev_id, None)
            self.hass.async_create_task(self.async_activate(dev_id, self._fallback(dev_id), "timer"))

        return _run

    def _fallback(self, dev_id: str) -> str:
        """Nach Ablauf: Modus eines laufenden Zeitplans dieses Displays, sonst Standard."""
        for m in self.modes:
            ent = m.get("schedule")
            if ent and dev_id in (m.get("schedule_displays") or []) and (s := self.hass.states.get(ent)) and s.state == "on":
                return m["id"]
        return STANDARD

    def _cancel_timer(self, dev_id: str) -> None:
        if (unsub := self._timers.pop(dev_id, None)) is not None:
            unsub()

    def restore_timers(self) -> None:
        """Nach HA-Neustart: Dauer weiterlaufen lassen bzw. abgelaufene beenden."""
        now = dt_util.utcnow()
        for dev_id, dev in self.hub.devices.items():
            until = (dev.get("op_mode") or {}).get("until")
            if not until:
                continue
            at = dt_util.parse_datetime(until)
            if at is None or at <= now:
                self.hass.async_create_task(self.async_activate(dev_id, self._fallback(dev_id), "timer"))
            else:
                self._timers[dev_id] = async_track_point_in_utc_time(self.hass, self._expired(dev_id), at)

    @staticmethod
    def until_from(duration: timedelta | None, until: datetime | None) -> datetime | None:
        if until is not None:
            return dt_util.as_utc(until if until.tzinfo else until.replace(tzinfo=dt_util.get_default_time_zone()))
        if duration is not None:
            return dt_util.utcnow() + duration
        return None

    # --- Zeitpläne (schedule.*-Helfer) -----------------------------------------------------------------------

    def watch_schedules(self) -> None:
        if self._unsub_schedules is not None:
            self._unsub_schedules()
            self._unsub_schedules = None
        ents = sorted({m["schedule"] for m in self.modes if m.get("schedule")})
        if ents:
            self._unsub_schedules = async_track_state_change_event(self.hass, ents, self._schedule_changed)

    def start(self) -> None:
        self.watch_schedules()
        self.restore_timers()
        # beim Start laufende Zeitpläne übernehmen (nur Displays im Standard)
        for m in self.modes:
            ent = m.get("schedule")
            if ent and (s := self.hass.states.get(ent)) and s.state == "on":
                for dev_id in m.get("schedule_displays") or []:
                    if dev_id in self.hub.devices and self.active(dev_id) == STANDARD:
                        self.hass.async_create_task(self.async_activate(dev_id, m["id"], "schedule"))

    def stop(self) -> None:
        if self._unsub_schedules is not None:
            self._unsub_schedules()
            self._unsub_schedules = None
        for dev_id in list(self._timers):
            self._cancel_timer(dev_id)

    @callback
    def _schedule_changed(self, event: Event) -> None:
        ent = event.data["entity_id"]
        new, old = event.data.get("new_state"), event.data.get("old_state")
        if new is None or (old is not None and old.state == new.state):
            return
        for m in self.modes:
            if m.get("schedule") != ent:
                continue
            for dev_id in m.get("schedule_displays") or []:
                if dev_id not in self.hub.devices:
                    continue
                if new.state == "on":
                    self.hass.async_create_task(self.async_activate(dev_id, m["id"], "schedule"))
                elif new.state == "off" and self.active(dev_id) == m["id"]:
                    self.hass.async_create_task(self.async_activate(dev_id, self._fallback(dev_id), "schedule"))

    # --- Lesen/Schreiben einzelner Einstellungen -------------------------------------------------------------

    def read(self, dev_id: str, key: str) -> Any:
        from . import layout  # noqa: PLC0415
        from .notifications import get_notifier  # noqa: PLC0415

        dev = self.hub.devices.get(dev_id) or {}
        if key == "brightness":
            scr = {**(dev.get("screen") or {}), **(self.hub.screen.get(dev_id) or {})}
            b = scr.get("brightness")
            return round(int(b) * 100 / 255) if isinstance(b, (int, float)) else None
        if key == "notify_mute":
            return get_notifier(self.hass).is_muted(dev_id)
        if key in ("live_badges", "live_saver"):
            cfg = get_notifier(self.hass).badge_settings(dev_id)
            return bool(cfg["enabled" if key == "live_badges" else "saver"])
        if key == "theme":
            return dev.get("base_theme") or "system"
        if key == "header":
            return bool(dev.get("header", True))
        if key == "theme_mode":
            return dev.get("mode") or "auto"
        if key == "voice_timer_ring_at":
            from . import assist_satellite, timer_sounds  # noqa: PLC0415

            return timer_sounds.ring_at(assist_satellite.config(dev))
        if key in PATHS:
            return self._section(dev, PATHS[key][0]).get(PATHS[key][1])
        if key == "timer_presence":
            from . import assist_satellite  # noqa: PLC0415

            v = assist_satellite.config(dev)
            mp, op = v.get("timer_mirror_presence") is not False, bool(v.get("timer_origin_presence"))
            return "all" if mp and op else "foreign" if mp else "own" if op else "never"
        if key == "live_mode":
            return get_notifier(self.hass).badge_settings(dev_id)["mode"]
        if key == "voice_pipeline":
            st = self._pipeline_state(dev_id)
            return st.state if st is not None else None
        if key == "zoom":
            _, ent = layout._entity(self.hass, self.hub, dev_id, "zoom")
            return ent.current_option if ent is not None else None
        if key == "thermo_comfort":
            from . import thermostat  # noqa: PLC0415

            return thermostat.config(dev)["presets"]["comfort"]
        if key == "thermo_preset":
            return (dev.get("thermostat_state") or {}).get("preset") or self._thermo_preset(dev_id)
        desc = layout.describe(self.hass, self.hub, dev_id).get(key) or {}
        return desc.get("value")

    async def write(self, dev_id: str, key: str, value: Any) -> None:
        from . import layout  # noqa: PLC0415
        from .notifications import MUTE_FOREVER, get_notifier  # noqa: PLC0415

        if value is None:
            return
        value = normalize_value(key, value)
        if key == "brightness":
            raw = max(1, min(255, round(float(value) * 255 / 100)))
            await self.hub.async_set_screen(dev_id, {"brightness": raw})
        elif key == "notify_mute":
            get_notifier(self.hass).set_mute(dev_id, MUTE_FOREVER if value else 0)
        elif key in ("live_badges", "live_saver"):
            get_notifier(self.hass).set_badges(dev_id, {("enabled" if key == "live_badges" else "saver"): bool(value)})
        elif key == "theme":
            await self.hub.async_set_theme(dev_id, str(value))
        elif key == "header":
            await self.hub.async_set_header(dev_id, bool(value))
        elif key == "theme_mode":
            await self.hub.async_set_mode(dev_id, str(value))
        elif key == "voice_timer_ring_at":
            await self.hub.async_set_voice_config(dev_id, {"timer_ring_at": str(value)})
        elif key in PATHS:
            sec, field = PATHS[key]
            if sec == "saver":
                await self.hub.async_set_saver_config(dev_id, {field: value})
            elif sec == "voice":
                await self.hub.async_set_voice_config(dev_id, {field: value})
            else:
                await self.hub.async_set_presence_config(dev_id, {field: value})
        elif key == "timer_presence":
            await self.hub.async_set_voice_config(dev_id, {"timer_mirror_presence": value in ("foreign", "all"),
                                                           "timer_origin_presence": value in ("own", "all")})
        elif key == "live_mode":
            get_notifier(self.hass).set_badges(dev_id, {"mode": str(value)})
        elif key == "voice_pipeline":
            st = self._pipeline_state(dev_id)
            if st is not None:
                await self.hass.services.async_call("select", "select_option", {"entity_id": st.entity_id, "option": str(value)}, blocking=True)
        elif key == "zoom":
            _, ent = layout._entity(self.hass, self.hub, dev_id, "zoom")
            if ent is not None:
                await ent.async_select_option(str(value))
        elif key == "thermo_comfort":
            from . import thermostat  # noqa: PLC0415

            presets = dict(thermostat.config(self.hub.devices.get(dev_id) or {})["presets"])
            presets["comfort"] = float(value)
            await self.hub.async_set_thermostat_config(dev_id, {"presets": presets})
        elif key == "thermo_preset":
            await self.hub.async_set_thermostat(dev_id, preset=str(value))
        else:
            await layout.async_set(self.hass, self.hub, dev_id, key, value)

    _extra_items = ("voice_pipeline", "agenda_calendars", "agenda_todos", "zoom", "saver_view", "saver_clock", "saver_media", "timer_end", "timer_edge", "timer_presence", "live_mode",
                    "live_presence", "speaker_voice", "thermo_preset", "thermo_comfort")

    def _extra_item(self, dev_id: str, key: str) -> dict[str, Any] | None:
        """Art und Grenzen der ab 3.2.9a17 neuen Modus-Einstellungen; None = an diesem Display nicht verfügbar."""
        from . import assist_satellite, layout, presence, saver, thermostat  # noqa: PLC0415
        from .notifications import BADGE_MODES  # noqa: PLC0415

        dev = self.hub.devices.get(dev_id) or {}
        if key == "voice_pipeline":
            st = self._pipeline_state(dev_id)
            return {"domain": "select", "options": list(st.attributes.get("options") or [])} if st is not None and assist_satellite.config(dev).get("enabled") else None
        if key in ("agenda_calendars", "agenda_todos"):
            return {"domain": "entities", "entity_domain": "calendar" if key == "agenda_calendars" else "todo"} if saver.config(dev)["enabled"] else None
        if key == "zoom":
            _, ent = layout._entity(self.hass, self.hub, dev_id, "zoom")
            return {"domain": "select", "options": list(ent.options)} if ent is not None else None
        if key == "saver_view":
            return {"domain": "text"} if saver.config(dev)["enabled"] else None
        if key == "saver_clock":
            return {"domain": "select", "options": list(saver.CLOCKS)} if saver.config(dev)["enabled"] else None
        if key == "saver_media":
            return {"domain": "media"} if saver.config(dev)["enabled"] else None
        if key in ("timer_end", "timer_edge"):
            return {"domain": "switch"}
        if key == "timer_presence":
            return {"domain": "select", "options": ["never", "foreign", "own", "all"]} if presence.config(dev)["enabled"] else None
        if key == "live_mode":
            return {"domain": "select", "options": list(BADGE_MODES)}
        if key == "live_presence":
            return {"domain": "switch"} if presence.config(dev)["enabled"] else None
        if key == "speaker_voice":
            return {"domain": "select", "options": ["display", "speaker", "both"]} if assist_satellite.config(dev).get("speaker") else None
        if key in ("thermo_preset", "thermo_comfort"):
            cfg = thermostat.config(dev)
            if not cfg["enabled"]:
                return None
            if key == "thermo_preset":
                return {"domain": "select", "options": ["schedule", *thermostat.TEMPS]}
            return {"domain": "number", "min": cfg["min_temp"], "max": cfg["max_temp"], "step": 0.5, "unit": "°C"}
        return None

    def _pipeline_state(self, dev_id: str):
        """Zustand der Assistent-Auswahl des Displays (select …_assistent, unique_id „<dev_id>-pipeline“)."""
        from homeassistant.helpers import entity_registry as er  # noqa: PLC0415

        eid = er.async_get(self.hass).async_get_entity_id("select", DOMAIN, f"{dev_id}-pipeline")
        return self.hass.states.get(eid) if eid else None

    @staticmethod
    def _section(dev: dict[str, Any], name: str) -> dict[str, Any]:
        from . import assist_satellite, presence, saver  # noqa: PLC0415

        return {"saver": saver.config, "voice": assist_satellite.config, "presence": presence.config}[name](dev)

    def _thermo_preset(self, dev_id: str) -> str | None:
        """Betriebsart aus der Klima-Entität des Displays (schedule/comfort/eco/sleep/away)."""
        from . import layout  # noqa: PLC0415

        eid = layout.entities(self.hass, dev_id).get("thermostat")
        st = self.hass.states.get(eid) if eid else None
        return st.attributes.get("preset_mode") if st else None

    async def _try_write(self, dev_id: str, key: str, value: Any) -> None:
        try:
            await self.write(dev_id, key, value)
        except Exception as err:  # noqa: BLE001 - eine Einstellung darf den Wechsel nicht verhindern
            _LOGGER.debug("%s: mode setting %s=%r failed: %s", dev_id, key, value, err)

    def catalog(self, dev_id: str) -> list[dict[str, Any]]:
        """Modusfähige Einstellungen eines Displays mit Art, Grenzen und aktuellem Standardwert (für die Seitenleiste)."""
        from . import layout  # noqa: PLC0415
        from .assist_satellite import WAKE_WORDS  # noqa: PLC0415
        from .select import SYSTEM, themes  # noqa: PLC0415

        desc = layout.describe(self.hass, self.hub, dev_id)
        base = ((self.hub.devices.get(dev_id) or {}).get("op_mode") or {}).get("base") or {}
        out: list[dict[str, Any]] = []
        for group, key in CATALOG:
            item: dict[str, Any] = {"group": group, "key": key}
            if key in ("brightness", "saver_dim"):
                item.update(domain="number", min=1 if key == "brightness" else 0, max=100, step=1 if key == "brightness" else 5, unit="%")
            elif key in ("notify_mute", "live_badges", "live_saver", "header"):
                item["domain"] = "switch"
            elif key == "theme":
                item.update(domain="select", options=[SYSTEM, "default", *sorted(k for k in themes(self.hass) if k != "default")])
            elif key == "theme_mode":
                item.update(domain="select", options=["auto", "light", "dark"])
            elif key == "voice_wake_word":
                item.update(domain="select", options=list(WAKE_WORDS))
            elif key == "voice_timer_ring_at":
                from .assist_satellite import config as voice_config  # noqa: PLC0415
                from .timer_sounds import RING_AT  # noqa: PLC0415

                # ohne Lautsprecher nur Nirgends/Display (wie die Karte)
                spk = bool(voice_config(self.hub.devices.get(dev_id) or {}).get("speaker"))
                item.update(domain="select", options=list(RING_AT if spk else RING_AT[:2]))
            elif key in self._extra_items:
                spec = self._extra_item(dev_id, key)
                if spec is None:
                    continue
                item.update(spec)
            elif key in desc:
                d = desc[key]
                item.update({k: v for k, v in d.items() if k in ("domain", "min", "max", "step", "unit", "options")})
            else:
                continue
            try:
                item["standard"] = base[key] if key in base else self.read(dev_id, key)
            except Exception:  # noqa: BLE001
                item["standard"] = None
            item["m"] = key not in PERSON_ONLY
            item["p"] = key in PERSON_KEYS
            out.append(item)
        return out

    # --- Display ---------------------------------------------------------------------------------------------

    def payload(self, dev_id: str) -> dict[str, Any]:
        st = self.state(dev_id)
        return {**{k: st[k] for k in ("id", "name", "icon", "color", "source", "until")},
                "modes": [{"id": STANDARD, "name": self.name(STANDARD), "icon": "mdi:circle-outline"}]
                + [{"id": m["id"], "name": m["name"], "icon": m.get("icon"), "color": m.get("color")} for m in self.modes],
                # ab 3.2.9a18: Benutzer + Anzeige am Display (App ≥ 3.4.9a2); access = Einstellungszugang je Benutzer (PIN-Prüfung beim Wechsel)
                "person": self.person_state(dev_id),
                "persons": [{"id": GUEST, "name": self.person_name(GUEST), "icon": "mdi:account-off-outline", "access": self._access(dev_id, GUEST)}]
                + [{"id": p["id"], "name": p["name"], "icon": p.get("icon"), "color": p.get("color"), "picture": self._picture(p),
                    "access": self._access(dev_id, p["id"])} for p in self.persons],
                "indicator": self.indicator(dev_id)}

    def _access(self, dev_id: str, pid: str) -> str:
        """Einstellungszugang, der mit diesem Benutzer gilt (ohne Modus): eigener Wert, sonst Standard."""
        own = self.overrides(pid, dev_id).get("settings_access") if pid != GUEST else None
        if own:
            return str(own)
        base = ((self.hub.devices.get(dev_id) or {}).get("op_mode") or {}).get("base") or {}
        try:
            return str(base.get("settings_access") or self.read(dev_id, "settings_access") or "always")
        except Exception:  # noqa: BLE001
            return "always"

    def push(self, dev_id: str) -> None:
        """Aktiven Modus ans Display (App ab 3.1: Chip + Schnellwahl; ältere Apps ignorieren den Auftrag)."""
        send = self.hub.online.get(dev_id)
        if send is not None:
            send({"type": "op_mode", **self.payload(dev_id)})

    def _changed(self) -> None:
        self.hub._save()
        async_dispatcher_send(self.hass, SIGNAL_MODES)
        for dev_id in self.hub.devices:
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
            self.push(dev_id)


def get_manager(hass: HomeAssistant) -> ModeManager:
    from .devices import get_hub  # noqa: PLC0415

    hub = get_hub(hass)
    if getattr(hub, "mode_manager", None) is None:
        hub.mode_manager = ModeManager(hass, hub)
    return hub.mode_manager


async def async_migrate_theme_entity(hass: HomeAssistant) -> None:
    """ab 3.1.0: „Modus“ heißt jetzt der neue Modus; die bisherige Auswahl Hell/Dunkel/Auto (theme_mode) wird umbenannt
    (…_modus → …_hell_dunkel, …_mode → …_light_dark), bevor die neue Entität …_modus entsteht. Verweise in
    Automationen/Skripten nennt eine Reparaturmeldung."""
    from homeassistant.helpers import entity_registry as er, issue_registry as ir  # noqa: PLC0415

    reg = er.async_get(hass)
    moved: list[tuple[str, str]] = []
    for e in list(reg.entities.values()):
        if e.platform != DOMAIN or not e.unique_id.endswith("_theme_mode"):
            continue
        for old, new in (("_modus", "_hell_dunkel"), ("_mode", "_light_dark")):
            if e.entity_id.endswith(old):
                target = e.entity_id[: -len(old)] + new
                if reg.async_get(target) is None:
                    reg.async_update_entity(e.entity_id, new_entity_id=target)
                    moved.append((e.entity_id, target))
                break
    if not moved:
        return
    refs: list[str] = []
    try:
        from homeassistant.components.automation import automations_with_entity  # noqa: PLC0415
        from homeassistant.components.script import scripts_with_entity  # noqa: PLC0415

        for old, _new in moved:
            refs += automations_with_entity(hass, old) + scripts_with_entity(hass, old)
    except Exception:  # noqa: BLE001 - Liste ist nur ein Hinweis
        pass
    ir.async_create_issue(
        hass, DOMAIN, "theme_mode_renamed", is_fixable=False, severity=ir.IssueSeverity.WARNING,
        translation_key="theme_mode_renamed",
        translation_placeholders={"entities": ", ".join(f"{o} → {n}" for o, n in moved),
                                  "references": ", ".join(sorted(set(refs))) or "–"},
    )
