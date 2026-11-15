"""HA Panel – Integration für die native Wanddisplay-App HA Panel.

Jedes Display ist ein HA-Gerät: Auswahl „Dashboard“ (Soll liegt in der Integration),
Sensor „Probleme“, Verbindung. Das zugewiesene Dashboard wird regelmäßig gegen die
Fähigkeiten der App geprüft. Das Panel in der Seitenleiste dient dem Vergleich.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, Event, HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import panel, websocket_api
from .checker import get_checker
from .const import DOMAIN, PLATFORMS
from .devices import get_hub

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """WS-Befehle einmalig registrieren."""
    websocket_api.async_register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Panel, Display-Entitäten und Prüfung einrichten."""
    await get_hub(hass).async_load()
    await panel.async_register(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    checker = get_checker(hass)
    checker.async_start()

    async def _first_check(_event: Event | None = None) -> None:
        await checker.async_check_all()

    if hass.state is CoreState.running:
        hass.async_create_task(_first_check())
    else:
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _first_check))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Panel, Entitäten und Prüfung entfernen."""
    get_checker(hass).async_stop()
    panel.async_unregister(hass)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
