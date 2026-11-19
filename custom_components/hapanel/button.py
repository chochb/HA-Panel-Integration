"""Tasten „Bildschirm aufwecken“ und „Bildschirm in Ruhezustand“ (Namen wie bei ShellyElevate)."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import async_setup_display_platform
from .screen import ScreenEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [ScreenButton(hub, dev_id, "wake", True), ScreenButton(hub, dev_id, "sleep", False)])


class ScreenButton(ScreenEntity, ButtonEntity):
    def __init__(self, hub, dev_id: str, key: str, on: bool) -> None:
        super().__init__(hub, dev_id, f"screen_{key}")
        self._on = on
        self._attr_icon = "mdi:monitor" if on else "mdi:monitor-off"

    async def async_press(self) -> None:
        await self._send(on=self._on)
