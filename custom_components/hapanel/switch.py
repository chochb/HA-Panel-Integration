"""Schalter „Dunkelmodus“: übernimmt auf dem Display die Rolle des System-Dunkelmodus.

Im Browser richtet HA ein Profil auf „Automatisch“ nach dem Hell/Dunkel-Modus des Betriebssystems.
Das Display hat keinen eigenen; diesen Schalter setzt man z. B. per Automation (Sonnenstand).
Bei Theme-Modus „Hell“ oder „Dunkel“ und bei Themes ohne beide Modi hat er keine Wirkung.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .devices import DeviceError
from .entity import DisplayEntity, async_setup_display_platform


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [NightSwitch(hub, dev_id)])


class NightSwitch(DisplayEntity, SwitchEntity):
    """Dunkelmodus des Displays für Theme-Modus „Automatisch“ (Standard: aus)."""

    _attr_icon = "mdi:theme-light-dark"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "night_mode")

    @property
    def is_on(self) -> bool:
        return bool(self.dev.get("night", False))

    async def _set(self, dark: bool) -> None:
        try:
            await self.hub.async_set_night(self.dev_id, dark)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)
