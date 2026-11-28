"""Tasten und Eingang des Displays als Ereignis-Entitäten (ab 0.36.0, HP-040).

Die App liest die Tasten aus /dev/input und meldet je Druck Quelle und Art (device/event); Druckarten:
short, double, triple, long. Quellen laut App (hardware.buttons): button_1…button_4, power, input_1.
"""

from __future__ import annotations

from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import SIGNAL_HW_EVENT
from .entity import HwEntity, async_setup_display_platform, hw_buttons

PRESS_TYPES = ["short", "double", "triple", "long"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [Press(hub, dev_id, src) for src in hw_buttons(hub, dev_id)])


class Press(HwEntity, EventEntity):
    _function = "input"
    _attr_device_class = EventDeviceClass.BUTTON
    _attr_event_types = PRESS_TYPES

    @property
    def feature(self) -> str:
        """input_1 gehört zum Eingang, Tasten/Ein-Aus zusammen zu „buttons“ (HP-086)."""
        return self._source if self._source.startswith("input_") else "buttons"

    def __init__(self, hub, dev_id: str, source: str) -> None:
        super().__init__(hub, dev_id, f"press_{source}")
        self._source = source
        kind, _, n = source.partition("_")
        self._attr_translation_key = f"press_{kind}"
        if n:
            self._attr_translation_placeholders = {"n": n}

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_HW_EVENT, self._on_press))

    @callback
    def _on_press(self, dev_id: str, source: str, press: str) -> None:
        if dev_id == self.dev_id and source == self._source and press in PRESS_TYPES:
            self._trigger_event(press)
            self.async_write_ha_state()
