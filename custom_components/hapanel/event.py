"""Tasten und Eingang des Displays als Ereignis-Entitäten (ab 0.36.0, HP-040).

Die App liest die Tasten aus /dev/input und meldet je Druck Quelle und Art (device/event); Druckarten:
short, double, triple, long. Quellen laut App (hardware.buttons): button_1…button_4, power, input_1.

Ab 0.49.0 (HP-068): Gesten am Bildschirm. „Wischen“ = Wischen mit 2 oder 3 Fingern (left_2 … down_3, wie bei
ShellyElevate; ab 0.50.0 auch vom Rand: from_left …), „Tippen“ (ab 0.50.0: double_1, long_1, tap_2 …), „Geste“ = in der App gespeicherte Kombinationen (Ereignistyp = Name, Liste laut hardware.gestures).
"""

from __future__ import annotations

from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import SIGNAL_GESTURE, SIGNAL_HW_EVENT
from .entity import HwEntity, async_setup_display_platform, hw_buttons

PRESS_TYPES = ["short", "double", "triple", "long"]
SWIPE_TYPES = [f"{d}_{n}" for n in (2, 3) for d in ("left", "right", "up", "down")] + [
    "from_left", "from_right", "from_top", "from_bottom"] + [  # ab 0.50.0: vom Rand (ein Finger)
    "saver_left", "saver_right", "saver_up", "saver_down"]  # ab 2.4.7b6 (HP-115): Wischen im Bildschirmschoner (Aktion „An HA“)
TAP_TYPES = ["double_1", "triple_1", "long_1"] + [f"{k}_{n}" for n in (2, 3) for k in ("tap", "double", "triple", "long")] + ["saver_double"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [Press(hub, dev_id, src) for src in hw_buttons(hub, dev_id)]
                                       + [Swipe(hub, dev_id), Tap(hub, dev_id), Gesture(hub, dev_id)])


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


class _GestureEvent(HwEntity, EventEntity):
    """Gesten am Bildschirm (ab 0.49.0, HP-068); die App meldet sie per „hapanel/device/gesture“."""

    _function = "gestures"
    _kind = ""

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_GESTURE, self._on_gesture))

    @callback
    def _on_gesture(self, dev_id: str, kind: str, gesture: str) -> None:
        if dev_id != self.dev_id or kind != self._kind:
            return
        self._refresh_types()
        if gesture in self.event_types:
            self._trigger_event(gesture)
            self.async_write_ha_state()

    def _refresh_types(self) -> None:
        """Ereignistypen nachführen (nur „Geste“ hat veränderliche)."""


class Swipe(_GestureEvent):
    _attr_translation_key = "swipe"
    _attr_event_types = SWIPE_TYPES
    _kind = "swipe"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "swipe")


class Tap(_GestureEvent):
    """Ab 0.50.0: Doppel-/Dreifachtippen, lang drücken, Tippen mit 2–3 Fingern (tap_2 …)."""

    _attr_translation_key = "tap"
    _attr_event_types = TAP_TYPES
    _kind = "tap"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "tap")


class Gesture(_GestureEvent):
    _attr_translation_key = "gesture"
    _kind = "combo"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "gesture")
        self._attr_event_types = self._names()

    def _names(self) -> list[str]:
        names = self._info.get("gestures")
        return [n for n in names if isinstance(n, str) and n] if isinstance(names, list) else []

    def _refresh_types(self) -> None:
        names = self._names()
        if names != self._attr_event_types:
            self._attr_event_types = names

    @callback
    def _on_update(self, dev_id: str) -> None:
        if dev_id == self.dev_id:
            self._refresh_types()
        super()._on_update(dev_id)
