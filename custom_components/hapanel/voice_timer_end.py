"""Ende eines Sprach-Timers als Mitteilung mit Timer-Knöpfen (ab 3.2.6b9, App ab 3.4.6rc2).

Einheitliche Logik: Läuft ein Timer der ``timer_list``-Entität eines Displays ab (HA-Panel- oder ESPHome-Modus),
schickt die Integration über den normalen Mitteilungsdienst eine Live-Mitteilung an genau dieses Display. Die Knöpfe
sind Standard-Aktionen, die jede Mitteilung (Blueprint, Automation, Skript) ebenso tragen kann:

- ``HAPANEL_TIMER_ADD``: neuer Timer mit gleichem Namen am ``timer_list`` des Displays. Dauer aus ``duration`` (s)
  der Taste; mit ``behavior: duration`` wählt man sie am Display per Schieberegler.
- ``HAPANEL_TIMER_DONE``: nur quittieren.

Jeder Tastendruck löst zusätzlich wie immer ``mobile_app_notification_action`` aus (mit ``duration``), Automationen
können also mitreagieren. Bezug: ``data.timer_name`` und optional ``data.timer_entity`` der Mitteilung.
"""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval

from .ha_compat import display_device

_LOGGER = logging.getLogger(__name__)

DOMAIN_TL = "timer_list"
ACTION_ADD = "HAPANEL_TIMER_ADD"
ACTION_DONE = "HAPANEL_TIMER_DONE"
ACTIONS = (ACTION_ADD, ACTION_DONE)
TAG = "timer_"


def end_tag(timer_id: str) -> str:
    """Kennung der Ablaufmeldung wie in eigenen Automationen: timer_<letzte 8 Zeichen der Timer-ID, klein>.
    So räumt ein „Fertig“ an einem anderen Panel (script mit gleichem tag) auch diese Meldung weg."""
    return TAG + str(timer_id)[-8:].lower()
ADD_DEFAULT = 300
ADD_MAX = 4 * 3600
ALERT = "#ff9f1a"
# Tastentexte je HA-Sprache (Mitteilung entsteht in HA, nicht in der App)
LABELS = {
    "de": ("+5 Min", "Laufzeit …", "Fertig", "Abgelaufen"), "en": ("+5 min", "Duration …", "Done", "Done"),
    "fr": ("+5 min", "Durée …", "OK", "Terminé"), "it": ("+5 min", "Durata …", "Fatto", "Terminato"),
    "es": ("+5 min", "Duración …", "Listo", "Terminado"), "nl": ("+5 min", "Duur …", "Klaar", "Afgelopen"),
    "pl": ("+5 min", "Czas …", "Gotowe", "Zakończony"), "sk": ("+5 min", "Dĺžka …", "Hotovo", "Skončil"),
}


def timer_entities(hass: HomeAssistant, dev_id: str, dev: dict[str, Any] | None) -> list[str]:
    """timer_list-Entitäten des Displays: am HA-Panel-Gerät oder am verknüpften ESPHome-Gerät."""
    from . import esphome_voice

    ids = {d.id for d in (display_device(hass, dev_id), esphome_voice.esphome_device(hass, dev)) if d is not None}
    reg = er.async_get(hass)
    return sorted(e.entity_id for e in reg.entities.values()
                  if e.domain == DOMAIN_TL and e.device_id in ids and e.disabled_by is None)


def _fmt(seconds: int) -> str:
    h, rest = divmod(max(0, int(seconds)), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def end_data(name: str, timer_id: str, entity_id: str, total: int, edge: bool, lang: str = "en") -> dict[str, Any]:
    """Daten der Ablauf-Mitteilung (Companion-Format + HA-Panel-Erweiterungen)."""
    add5, pick, done, _ = LABELS.get(lang, LABELS["en"])
    data: dict[str, Any] = {
        "tag": end_tag(timer_id), "live_update": True, "importance": "high", "sticky": True, "timeout": 600,
        "notification_icon": "mdi:timer-alert-outline", "color": ALERT, "badge_text": "0:00",
        "sound": True, "sound_repeat": 3, "actions_visible": True, "timer_name": name, "timer_entity": entity_id, "voice_timer": True,
        "actions": [
            {"action": ACTION_ADD, "title": add5, "duration": ADD_DEFAULT},
            {"action": ACTION_ADD, "title": pick, "behavior": "duration", "duration": total or ADD_DEFAULT},
            {"action": ACTION_DONE, "title": done},
        ],
    }
    if edge:
        data["edge_glow"] = ALERT
    return data


class VoiceTimerEnd:
    """Beobachtet die timer_list-Entitäten aller Displays und meldet abgelaufene Timer."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self._subs: dict[str, Any] = {}

    @callback
    def async_setup(self) -> Any:
        self.rescan()
        unsub_reg = self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._on_registry)
        unsub_tick = async_track_time_interval(self.hass, lambda _now: self.rescan(), timedelta(minutes=5))

        @callback
        def _unsub() -> None:
            unsub_reg()
            unsub_tick()
            for u in self._subs.values():
                u()
            self._subs.clear()

        return _unsub

    @callback
    def _on_registry(self, event: Event) -> None:
        if str(event.data.get("entity_id", "")).startswith(DOMAIN_TL + "."):
            self.rescan()

    @callback
    def rescan(self) -> None:
        try:
            from homeassistant.components.timer_list.const import DATA_COMPONENT
        except ImportError:  # HA ohne timer_list
            return
        comp = self.hass.data.get(DATA_COMPONENT)
        if comp is None:
            return
        wanted: dict[str, str] = {}
        for dev_id, dev in self.hub.devices.items():
            for eid in timer_entities(self.hass, dev_id, dev):
                wanted[eid] = dev_id
        for eid in [e for e in self._subs if e not in wanted]:
            self._subs.pop(eid)()
        for eid, dev_id in wanted.items():
            if eid in self._subs:
                continue
            ent = comp.get_entity(eid)
            if ent is None:
                continue
            self._subs[eid] = ent.async_subscribe_updates(lambda ev, e=eid, d=dev_id: self._on_event(d, e, ev))

    @callback
    def _on_event(self, dev_id: str, entity_id: str, event: Any) -> None:
        kind = str(getattr(event, "event_type", ""))
        item = getattr(event, "item", None)
        if item is None:
            return
        from .notifications import get_notifier

        notifier = get_notifier(self.hass)
        tag = end_tag(str(item.timer_id))
        if kind in ("cancelled", "removed", "created"):
            notifier.clear(dev_id, tag)
            return
        if kind != "finished":
            return
        from . import assist_satellite

        cfg = assist_satellite.config(self.hub.devices.get(dev_id) or {})
        if not cfg.get("timer_end", True):
            return
        total = int(item.total_duration.total_seconds()) if item.total_duration else 0
        name = item.name or ""
        lang = (self.hass.config.language or "en").split("-")[0]
        ended = LABELS.get(lang, LABELS["en"])[3]
        title = f"{name} · {ended}" if name else f"Timer · {ended}"
        message = _fmt(total) if total else ""
        self.hass.async_create_task(notifier.async_send(
            dev_id, message, title, end_data(name, str(item.timer_id), entity_id, total, bool(cfg.get("timer_edge")), lang)))


async def async_action(hass: HomeAssistant, hub: Any, dev_id: str, n: dict[str, Any] | None, action: str,
                       duration: int | None) -> None:
    """Timer-Taste einer Mitteilung ausführen (gleich, woher die Mitteilung kam)."""
    if action != ACTION_ADD:
        return
    data = (n or {}).get("data") or {}
    seconds = max(1, min(ADD_MAX, int(duration or data.get("duration") or ADD_DEFAULT)))
    entity_id = str(data.get("timer_entity") or "")
    if not entity_id:
        ents = timer_entities(hass, dev_id, hub.devices.get(dev_id))
        entity_id = ents[0] if ents else ""
    if not entity_id:
        _LOGGER.warning("Timer-Taste: keine timer_list-Entität für Display %s", dev_id)
        return
    payload: dict[str, Any] = {"entity_id": entity_id, "duration": {"seconds": seconds}}
    if data.get("timer_name"):
        payload["name"] = str(data["timer_name"])
    await hass.services.async_call(DOMAIN_TL, "create_timer", payload, blocking=False)
