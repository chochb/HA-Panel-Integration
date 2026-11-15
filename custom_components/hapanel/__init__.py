"""HA Panel – Integration für die native Wanddisplay-App HA Panel.

Schritt 1: Panel-Builder in der Seitenleiste. Er prüft ein Dashboard gegen die
Fähigkeiten der App und bereinigt es auf Wunsch (mit Sicherung).
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import panel, websocket_api
from .const import DOMAIN

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """WS-Befehle einmalig registrieren."""
    websocket_api.async_register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Builder-Panel einrichten."""
    await panel.async_register(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Builder-Panel entfernen."""
    panel.async_unregister(hass)
    return True
