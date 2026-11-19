"""Ereignisse „Wischen“ und „Geste“ des Displays (Übernahme „gestures“ von ShellyElevate).

Ereignistypen wie bei der ShellyElevate-Integration, damit Automationen nur die Entität tauschen:
Wischen „up“ … (1 Finger nur senkrecht), „left_2“ … „down_5“; Geste tap_2–5, double_tap_1–5,
long_press_1–5, edge_left/right/top/bottom. Die App meldet per device/state „gesture“ {kind, type}.
"""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import SIGNAL_DEVICE_UPDATE
from .entity import async_setup_display_platform
from .screen import ScreenEntity

SWIPE_TYPES = [d if f == 1 else f"{d}_{f}" for f in (1, 2, 3, 4, 5) for d in ("up", "down", "left", "right")]
GESTURE_TYPES = [
    *[f"tap_{f}" for f in (2, 3, 4, 5)],
    *[f"double_tap_{f}" for f in (1, 2, 3, 4, 5)],
    *[f"long_press_{f}" for f in (1, 2, 3, 4, 5)],
    *[f"edge_{s}" for s in ("left", "right", "top", "bottom")],
]
SIGNAL_GESTURE = f"{SIGNAL_DEVICE_UPDATE}_gesture"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [
        GestureEvent(hub, dev_id, "swipe", "swipe", SWIPE_TYPES, "mdi:gesture-swipe", "publish_swipes"),
        GestureEvent(hub, dev_id, "gesture", "gesture", GESTURE_TYPES, "mdi:gesture-double-tap", "publish_gestures"),
    ])


class GestureEvent(ScreenEntity, EventEntity):
    def __init__(self, hub, dev_id: str, key: str, kind: str, types: list[str], icon: str, setting: str) -> None:
        super().__init__(hub, dev_id, key)
        self._kind = kind
        self._setting = setting
        self._attr_event_types = types
        self._attr_icon = icon

    @property
    def available(self) -> bool:
        """Nur solange die App die Ereignisse sendet (Schalter „… senden“)."""
        return super().available and bool(self._screen.get(self._setting))

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_GESTURE, self._on_gesture))

    @callback
    def _on_gesture(self, dev_id: str, kind: str, event_type: str) -> None:
        if dev_id == self.dev_id and kind == self._kind and event_type in self._attr_event_types:
            self._trigger_event(event_type)
            self.async_write_ha_state()
