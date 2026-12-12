"""Protokoll „ausführlich“ (ab 3.0.1b8, Debug-Strategie Stufe 2).

Nutzer schalten wie bei jeder Integration *Debug-Protokollierung aktivieren* ein (HA-Bordmittel). Die Integration
erkennt das am Ereignis ``logging_changed`` und schaltet alle Displays auf „ausführlich“ (``set_debug``, App ab 3.1b7):
die App schreibt dann zusätzliche Zeilen (Sensor-Rohwerte, Helligkeit, fremde Helligkeitsänderungen) und schickt ihr
Log anonymisiert über ``hapanel/device/log``; es landet unter ``custom_components.hapanel.app`` im HA-Log. Beim
Deaktivieren lädt HA die Logdatei herunter, die Displays gehen zurück auf „normal“. Neu verbundene Displays bekommen
den Zustand beim Anmelden; alle [RESEND] wird er erneuert (die App fällt nach 24 h von selbst zurück).
"""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.const import EVENT_LOGGING_CHANGED
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval

from . import redact
from .const import DOMAIN

ROOT = logging.getLogger(f"custom_components.{DOMAIN}")
APP_LOGGER = logging.getLogger(f"custom_components.{DOMAIN}.app")
RESEND = timedelta(hours=6)
MAX_LINE = 1000


def enabled() -> bool:
    return ROOT.isEnabledFor(logging.DEBUG)


def push(hub: Any, dev_id: str | None = None) -> None:
    """Zustand an ein Display (beim Anmelden) oder alle verbundenen senden."""
    msg = {"type": "set_debug", "enabled": enabled()}
    for i, send in list(hub.online.items()):
        if dev_id is None or i == dev_id:
            send(msg)


def log_lines(display: str, lines: list[Any]) -> None:
    if not APP_LOGGER.isEnabledFor(logging.DEBUG):
        return
    for line in lines[:500]:
        APP_LOGGER.debug("%s: %s", display, redact.text(str(line))[:MAX_LINE])


@callback
def async_setup(hass: HomeAssistant, hub: Any) -> Any:
    """Abmelde-Funktion zurück (entry.async_on_unload)."""
    state = {"on": enabled()}

    @callback
    def _changed(_event: Event) -> None:
        on = enabled()
        if on != state["on"]:
            state["on"] = on
            ROOT.info("Debug logging %s: displays switch to %s logging", "on" if on else "off", "verbose" if on else "normal")
            push(hub)

    @callback
    def _renew(_now: Any) -> None:
        if state["on"]:
            push(hub)

    unsubs = [hass.bus.async_listen(EVENT_LOGGING_CHANGED, _changed), async_track_time_interval(hass, _renew, RESEND)]

    @callback
    def _stop() -> None:
        for u in unsubs:
            u()

    return _stop
