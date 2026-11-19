"""Zahl „Bildschirmschoner-Verzögerung“ (Sekunden ohne Berührung bis „aus“)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import async_setup_display_platform
from .screen import ScreenEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [ScreenDelay(hub, dev_id)])


class ScreenDelay(ScreenEntity, NumberEntity):
    _attr_icon = "mdi:timer-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 5
    _attr_native_max_value = 3600
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "screen_saver_delay")

    @property
    def native_value(self) -> float | None:
        return self._screen.get("delay")

    async def async_set_native_value(self, value: float) -> None:
        await self._send(delay=int(value))
