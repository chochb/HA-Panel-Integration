"""Timer-Liste je Display (ab 3.2.8b3, HA ab 2026.12, App ab 3.4.7b5).

Die Timer-Liste ist die eine zentrale Stelle für alle Timer eines Displays: Sprache („Stell einen Timer auf
10 Minuten“ – HA legt ihn ab 2026.12 in der Timer-Liste des Geräts an), Automationen und Skripte
(``timer_list.create_timer``), Geste, Taste und Einstellungsseite der App (ws ``hapanel/device/timer`` op
``create``) sowie die Aktion ``hapanel.start_timer``. HA Panel zeigt sie am Display nach dessen Einstellungen
(Live-Aktivität, Mitteilung, Ton, Leuchtrand, Spiegeln an anderen Displays).

Im ESPHome-Modus hat das ESPHome-Gerät eine eigene Timer-Liste (``EsphomeTimerList``), dort legt HA Panel keine an.
Wie bei ESPHome liegen die Timer im Speicher von HA (nach einem HA-Neustart weg).
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import timer_names
from .const import SIGNAL_DEVICE_UPDATE
from .entity import DisplayEntity, async_setup_display_platform

try:  # HA ab 2026.12
    from homeassistant.components.timer_list import (
        InMemoryTimerListEntity,
        TimerListEvent,
        TimerStatus,
    )
except ImportError:  # pragma: no cover - ältere HA-Versionen: Plattform wird nicht geladen
    InMemoryTimerListEntity = None  # type: ignore[assignment,misc]

# Ereignis der Timer-Liste → Ereignis an die App (wie die Sprach-Timer seit 3.2.0b1)
APP_EVENTS = {"created": "started", "cancelled": "cancelled", "removed": "cancelled", "finished": "finished"}


def supported() -> bool:
    """Gibt es die Domäne timer_list (HA ab 2026.12)?"""
    return InMemoryTimerListEntity is not None


def timer_json(item: Any, now: Any = None) -> dict[str, Any]:
    """Timer im Format der App (voice_timer)."""
    now = now or dt_util.utcnow()
    total = int(item.total_duration.total_seconds()) if item.total_duration else 0
    return {"id": str(item.timer_id), "name": timer_names.clean(item.name), "total": total,
            "left": max(0, int(item.remaining_at(now).total_seconds())),
            "active": str(getattr(item.status, "value", item.status)) == "active"}


def wanted(hub: Any, dev_id: str) -> bool:
    """Eigene Timer-Liste nur ohne ESPHome-Modus (sonst gehört die Liste dem ESPHome-Gerät)."""
    from .esphome_voice import esp_mode

    return supported() and not esp_mode(hub.hass, hub.devices.get(dev_id))


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if not supported():
        return
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [DisplayTimerList(hub, dev_id)] if wanted(hub, dev_id) else [])


if InMemoryTimerListEntity is not None:

    class DisplayTimerList(DisplayEntity, InMemoryTimerListEntity):
        """Timer des Displays; jede Änderung geht als ``voice_timer`` ans Display."""

        def __init__(self, hub, dev_id: str) -> None:
            InMemoryTimerListEntity.__init__(self)
            DisplayEntity.__init__(self, hub, dev_id, "timers")
            self._was_online = dev_id in hub.online

        @property
        def available(self) -> bool:
            # Timer laufen in HA weiter, auch wenn das Display gerade getrennt ist
            return True

        async def async_added_to_hass(self) -> None:
            await super().async_added_to_hass()
            self.async_on_remove(self.async_subscribe_updates(self._on_event))
            self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_DEVICE_UPDATE, self._on_device_update))

        def _send(self, msg: dict[str, Any]) -> None:
            if send := self.hub.online.get(self.dev_id):
                send(msg)

        @callback
        def _on_event(self, event: TimerListEvent) -> None:
            kind = str(getattr(event.event_type, "value", event.event_type))
            self._send({"type": "voice_timer", "event": APP_EVENTS.get(kind, "updated"), "timer": timer_json(event.item),
                        "entity": self.entity_id})

        @callback
        def _on_device_update(self, dev_id: str) -> None:
            if dev_id != self.dev_id:
                return
            online = dev_id in self.hub.online
            if online and not self._was_online:
                # Display war getrennt: laufende Timer erneut schicken (die App ersetzt sie anhand der Kennung); zuerst
                # „sync“ mit allen Kennungen der Liste – die App räumt Timer dieser Liste weg, die es nicht mehr gibt
                # (abgelaufen/gestoppt, während das Display getrennt war, oder HA neu gestartet)
                now = dt_util.utcnow()
                running = [item for item in self.timers if item.status in (TimerStatus.ACTIVE, TimerStatus.PAUSED)]
                self._send({"type": "voice_timer", "event": "sync", "ids": [str(i.timer_id) for i in running],
                            "entity": self.entity_id})
                for item in running:
                    self._send({"type": "voice_timer", "event": "updated", "timer": timer_json(item, now),
                                "entity": self.entity_id})
            self._was_online = online

