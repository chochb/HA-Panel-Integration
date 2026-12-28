"""Modi (ab 3.1.0): Einstellungssätze, die je Display umgeschaltet werden (Standard, Nicht stören, Fokus, Schlafen, eigene).

Ein Modus speichert nur Abweichungen vom Standard ({Einstellung: Wert}, Schlüssel wie layout.PANEL_ONLY plus einige
Sonderfälle, siehe CATALOG). Name, Symbol, Farbe und Zeitplan sind für alle Displays gleich; die Abweichungen gelten ab
3.1.5b5 je Display (per_display[dev_id]). overrides ist nur noch die Vorlage für Displays ohne eigene Werte (neue Displays,
Vorgaben der mitgelieferten Modi); übertragen wird über das Kopieren je Abschnitt (cards.py, Id „modes.<mode_id>“).
Umgeschaltet wird je Display (select …_modus, Aktion hapanel.set_mode, Zeitplan, Schnellwahl am Display).

Beim Einschalten merkt sich die Integration den bisherigen Wert jeder überschriebenen Einstellung (base) und setzt die
Werte des Modus über dieselben Wege wie die Seitenleiste. Zurück zu Standard schreibt base zurück. Was Entitäten und
Automationen während eines Modus an einer überschriebenen Einstellung ändern, gilt damit nur bis zum nächsten Wechsel.
Gespeichert in hub.modes (Definitionen) und devices[id]["op_mode"] = {id, source, since, until, base}.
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

# (Gruppe, Einstellung) – Reihenfolge = Anzeige in der Seitenleiste. Gruppen: screen, saver, notify, sound, look,
# dashboard, presence. Tasten/Gesten kommen in Stufe 2.
CATALOG: tuple[tuple[str, str], ...] = (
    ("screen", "brightness"), ("screen", "auto_brightness"), ("screen", "auto_off"), ("screen", "screen_saver_delay"),
    ("screen", "wake_on_touch"), ("screen", "proximity_action"), ("screen", "home_on_wake"),
    ("saver", "saver_enabled"), ("saver", "saver_content"), ("saver", "saver_after"), ("saver", "saver_dim"),
    ("saver", "saver_photo_interval"), ("saver", "saver_weather_fx"),
    ("notify", "notification_action"), ("notify", "notify_mute"), ("notify", "live_badges"), ("notify", "live_saver"),
    ("sound", "touch_sound"), ("sound", "voice_assistant"), ("sound", "voice_pause"), ("sound", "voice_wake_word"), ("sound", "voice_sound"),
    # ab 3.2.8rc4: Ton nach dem Sprechen je Modus (z. B. Schlafen: aus)
    ("sound", "voice_think_tone"),
    # ab 3.2.8b1: Ton bei Timer-Ende je Modus (App ab 3.4.7b2 klingelt Timer auch bei „Mitteilungen stumm“, solange ein Ton
    # eingestellt ist – wie ein Wecker; still je Modus = hier „Aus“)
    ("sound", "voice_timer_sound"),
    # ab 3.2.8rc5: „Klingelt auf“ je Modus (Nirgends/Display/Lautsprecher/Beide) – wie die Karte Timer · Klingeln; setzt
    # Display-Ton und Lautsprecher gemeinsam (timer_sounds.ring_at_changes). Steht nach voice_timer_sound und gewinnt.
    ("sound", "voice_timer_ring_at"),
    # ab 3.2.8rc6: Klingeldauer und Klingellautstärke je Modus (z. B. Schlafen: leiser, kurz)
    ("sound", "voice_timer_ring"), ("sound", "voice_speaker_ring_volume"),
    ("look", "theme_mode"), ("look", "theme"), ("look", "header"),
    ("dashboard", "dashboard"),
    ("presence", "presence_absent"), ("presence", "presence_present"),
)
KEYS = tuple(k for _, k in CATALOG)
GROUP = {k: g for g, k in CATALOG}
SPECIAL = ("brightness", "notify_mute", "live_badges", "live_saver", "theme", "header")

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
    if key in ("brightness", "screen_saver_delay", "saver_after", "saver_dim", "saver_photo_interval"):
        return float(value) if not float(value).is_integer() else int(float(value))
    if isinstance(value, str) and key in ("auto_brightness", "auto_off", "wake_on_touch", "home_on_wake", "saver_enabled",
                                          "saver_weather_fx", "notify_mute", "live_badges", "live_saver", "touch_sound",
                                          "voice_assistant", "voice_pause", "voice_sound", "header"):
        return value.lower() in ("1", "true", "on", "yes")
    if isinstance(value, bool):
        return value
    return value if isinstance(value, (int, float)) else str(value)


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
        return next((m for m in self.modes if m["id"] == mode_id), None)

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
        return dict(pd[dev_id]) if dev_id in pd else dict(m.get("overrides") or {})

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
            if state.get("id") != mode_id:
                continue
            eff = self.overrides(mode_id, did)
            base = state.setdefault("base", {})
            for key in keys:
                if key in eff:
                    if key not in base:
                        base[key] = self.read(did, key)
                    await self.write(did, key, eff[key])
                elif key in base:
                    await self.write(did, key, base.pop(key))
            self.hub._save()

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
        base: dict[str, Any] = dict(old.get("base") or {})
        new = self.overrides(mode_id, dev_id) if mode_id != STANDARD else {}
        # alte Abweichungen, die der neue Modus nicht hat, zurücksetzen
        for key in [k for k in base if k not in new]:
            await self._try_write(dev_id, key, base.pop(key))
        for key, value in new.items():
            if key not in base:
                base[key] = self.read(dev_id, key)
        dev["op_mode"] = {"id": mode_id, "source": source if source in SOURCES else "manual",
                          "since": dt_util.utcnow().isoformat(), "until": until.isoformat() if until else None,
                          "base": base if mode_id != STANDARD else {}}
        self.hub._save()
        for key, value in new.items():
            await self._try_write(dev_id, key, value)
        if until is not None:
            self._timers[dev_id] = async_track_point_in_utc_time(self.hass, self._expired(dev_id), until)
        self.push(dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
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
        else:
            await layout.async_set(self.hass, self.hub, dev_id, key, value)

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
            elif key in desc:
                d = desc[key]
                item.update({k: v for k, v in d.items() if k in ("domain", "min", "max", "step", "unit", "options")})
            else:
                continue
            try:
                item["standard"] = base[key] if key in base else self.read(dev_id, key)
            except Exception:  # noqa: BLE001
                item["standard"] = None
            out.append(item)
        return out

    # --- Display ---------------------------------------------------------------------------------------------

    def payload(self, dev_id: str) -> dict[str, Any]:
        st = self.state(dev_id)
        return {**{k: st[k] for k in ("id", "name", "icon", "color", "source", "until")},
                "modes": [{"id": STANDARD, "name": self.name(STANDARD), "icon": "mdi:circle-outline"}]
                + [{"id": m["id"], "name": m["name"], "icon": m.get("icon"), "color": m.get("color")} for m in self.modes]}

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
