"""Verbindung des Displays zu HA."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import DisplayEntity, HwEntity, async_setup_display_platform, hw_buttons


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [Connected(hub, dev_id), Proximity(hub, dev_id), Charging(hub, dev_id), Motion(hub, dev_id)]
                                       + [Input(hub, dev_id, 0)] * ("input_1" in hw_buttons(hub, dev_id)))


class Proximity(HwEntity, BinarySensorEntity):
    """Näherung am Display (ab 0.36.0, HP-039)."""

    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY
    _function = "proximity"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "proximity")

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and self._hw.get("proximity") is not None

    @property
    def is_on(self) -> bool | None:
        v = self._hw.get("proximity")
        return None if v is None else bool(v)

    # ab 3.0.1b4 (Int#38): sensor values for diagnosis (raw value, range, learned far level / resting level, threshold);
    # not recorded, they change with every report.
    _PROX_ATTRS = (("raw", "proximity_raw"), ("range", "proximity_range"), ("far_level", "proximity_far"),
                   ("resting_level", "proximity_base"), ("threshold", "proximity_delta"))
    _unrecorded_attributes = frozenset(k for k, _ in _PROX_ATTRS)

    @property
    def extra_state_attributes(self) -> dict:
        return {k: self._hw[src] for k, src in self._PROX_ATTRS if self._hw.get(src) is not None}


class Motion(HwEntity, BinarySensorEntity):
    """Motion seen by the display's camera (ab 2.1.0, App 2.37b1); only with a camera, only while switched on."""

    _attr_device_class = BinarySensorDeviceClass.MOTION
    _function = "camera"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "motion")

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and bool(self._hw.get("cam_on")) and self._hw.get("motion") is not None

    @property
    def is_on(self) -> bool | None:
        v = self._hw.get("motion")
        return None if v is None else bool(v)

    @property
    def extra_state_attributes(self) -> dict:
        return {"camera_error": self._hw.get("cam_error")}


class Charging(HwEntity, BinarySensorEntity):
    """Akku wird geladen (ab 0.63.0, GitHub #8); nur bei Geräten mit Akku."""

    _attr_device_class = BinarySensorDeviceClass.BATTERY_CHARGING
    _function = "battery"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "charging")

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and self._hw.get("charging") is not None

    @property
    def is_on(self) -> bool | None:
        v = self._hw.get("charging")
        return None if v is None else bool(v)


class Input(HwEntity, BinarySensorEntity):
    """Eingang (SW-Klemme) des Displays: geschlossen = an (ab 0.36.0, HP-040)."""

    _function = "input"
    _attr_icon = "mdi:electric-switch"

    @property
    def feature(self) -> str:
        return f"input_{self._index + 1}"

    def __init__(self, hub, dev_id: str, index: int) -> None:
        super().__init__(hub, dev_id, f"input_{index + 1}")
        self._index = index
        self._attr_translation_key = "input"
        self._attr_translation_placeholders = {"n": str(index + 1)}

    @property
    def available(self) -> bool:
        inputs = self._hw.get("inputs") or []
        return self.dev_id in self.hub.online and len(inputs) > self._index and inputs[self._index] is not None

    @property
    def is_on(self) -> bool | None:
        inputs = self._hw.get("inputs") or []
        return bool(inputs[self._index]) if len(inputs) > self._index and inputs[self._index] is not None else None


class Connected(DisplayEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "connected")

    @property
    def is_on(self) -> bool:
        return self.dev_id in self.hub.online

    @property
    def extra_state_attributes(self) -> dict:
        d = self.dev
        drop = (self.hub.hw.get(self.dev_id) or {}).get("last_drop") or {}
        return {
            "app_version": d.get("app_version"),
            "dashboard_shown": d.get("dashboard"),
            "last_seen": d.get("last_seen"),
            "resolution": f"{d.get('width')}x{d.get('height')}",
            "density": d.get("density"),
            "ip": (d.get("network") or {}).get("ip"),
            # ab 0.26.0: Anbieter je Funktion (hapanel | None)
            "providers": d.get("providers"),
            # ab 0.47.0 (App ab 1.97): letzte Trennung von HA laut Display
            "last_disconnect": drop.get("at"),
            "last_disconnect_reason": drop.get("reason"),
            "last_disconnect_offline_s": drop.get("offline_s"),
            # ab 3.3.3: Verbindungsanalyse – Abbrüche der letzten 24 h und vermutete Hauptursache
            **self._conn(),
        }

    def _conn(self) -> dict:
        watch = getattr(self.hub, "conn", None)
        if watch is None:
            return {}
        s = watch.summary(self.dev_id)
        return {"disconnects_24h": s["count"], "disconnect_cause": s["cause"]}
