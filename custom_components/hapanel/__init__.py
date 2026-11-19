"""HA Panel – Integration für die native Wanddisplay-App HA Panel.

Jedes Display ist ein HA-Gerät: Auswahl „Dashboard“ (Soll liegt in der Integration),
Sensor „Probleme“, Verbindung. Das zugewiesene Dashboard wird regelmäßig gegen die
Fähigkeiten der App geprüft. Das Panel in der Seitenleiste dient dem Vergleich.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import panel, websocket_api
from .checker import get_checker
from . import elevate
from .const import DOMAIN, PLATFORMS, SIGNAL_DEVICE_UPDATE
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
    hub = get_hub(hass)

    @callback
    def _elevate(dev_id: str) -> None:
        """ShellyElevate-Gegenprüfung; Anlass: Anmeldung oder Messwerte (minütlich, solange verbunden)."""
        dev = hub.devices.get(dev_id)
        if dev is None or dev_id not in hub.online:
            return
        result = elevate.check(hass, dev)
        if hub.elevate.get(dev_id) != result:
            hub.elevate[dev_id] = result
            elevate.async_sync(hass, dev_id, dev, result)
            # Verbindungs-Sensor zeigt das Ergebnis als Attribut (zweiter Durchlauf ändert nichts mehr)
            async_dispatcher_send(hass, SIGNAL_DEVICE_UPDATE, dev_id)

    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, _elevate))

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
