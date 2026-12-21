"""Zahl „Bildschirmschoner-Verzögerung“ (Sekunden ohne Berührung bis „aus“)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from homeassistant.exceptions import HomeAssistantError

from . import config_entities
from .const import DOMAIN, REFLECTANCE_MODELS
from .devices import DeviceError
from .entity import DisplayEntity, HwEntity, async_setup_display_platform
from .screen import ScreenEntity


def _entities(hub, dev_id: str) -> list:
    ents = [ScreenDelay(hub, dev_id)] + [ScreenSetting(hub, dev_id, *d) for d in SETTINGS]
    # ab 1.1.0: threshold of a reflectance proximity sensor (NSPanel Pro)
    if (hub.devices.get(dev_id) or {}).get("model") in REFLECTANCE_MODELS:
        ents.append(ProximityThreshold(hub, dev_id))
    ents.append(AdbMinutes(hub, dev_id))  # ab 3.2.0b1: network adb closes itself after N minutes
    ents.append(TempOffset(hub, dev_id))  # ab 3.1.1b6 (HA-Panel#53): nur per „auch im Gerät“
    ents.append(MotionSensitivity(hub, dev_id))  # ab 2.1.0: only created with a camera (function „camera“)
    ents += config_entities.entities(hub, dev_id, "number")  # ab 3.0.0rc3: nur per „auch im Gerät“
    return ents


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, _entities)


# (Einstellung, Schlüssel, min, max, Schritt, Einheit, Symbol) – automatische Helligkeit
SETTINGS = (
    ("min_brightness", "min_brightness", 1, 255, 1, None, "mdi:brightness-4"),
    ("lux_dark", "lux_dark", 0, 1000, 0.5, "lx", "mdi:weather-night"),
    ("lux_bright", "lux_bright", 1, 5000, 0.5, "lx", "mdi:weather-sunny"),
    # Anzeigedichte (bis 0.42.x) entfällt ab 0.43.0 (HP-082): Zoom (select) setzt denselben Wert
)


class ScreenSetting(ScreenEntity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, hub, dev_id: str, setting: str, key: str, lo: float, hi: float, step: float, unit: str | None, icon: str) -> None:
        super().__init__(hub, dev_id, key)
        self._setting = setting
        self._function = "brightness" if setting in ("min_brightness", "lux_dark", "lux_bright") else "screen"
        self._attr_native_min_value = lo
        self._attr_native_max_value = hi
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon

    @property
    def native_value(self) -> float | None:
        return self._screen.get(self._setting)

    async def async_set_native_value(self, value: float) -> None:
        await self._send(**{self._setting: int(value) if self._setting == "min_brightness" else float(value)})


# ab 3.1.1b6 (HA-Panel#53): Korrektur des eingebauten Temperatursensors in °C
TEMP_OFFSET_MAX = 10.0


def clamp_temp_offset(value: float | None) -> float:
    """−10 … +10 °C, auf 0,1 °C gerundet."""
    return round(max(-TEMP_OFFSET_MAX, min(TEMP_OFFSET_MAX, float(value or 0))), 1)


class AdbMinutes(DisplayEntity, NumberEntity):
    """Minuten, nach denen ein von Hand eingeschaltetes adb wieder schließt (ab 3.2.0b1; 0 = bleibt an)."""

    _attr_icon = "mdi:timer-lock-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 0
    _attr_native_max_value = 1440
    _attr_native_step = 5
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_mode = NumberMode.BOX

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "adb_minutes")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> int:
        return self.hub.adb_minutes(self.dev_id)

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.hub.async_set_adb_minutes(self.dev_id, int(value))
        except DeviceError as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key=err.key) from err
        if self.hass is not None and self.entity_id:
            self.async_write_ha_state()


class TempOffset(DisplayEntity, NumberEntity):
    """Korrektur des eingebauten Temperatursensors (HA-Panel#53, App ab 3.3.2b7).

    Die App addiert sie am Display auf den Messwert: der Sensor in HA, die Anzeige am Display und ein Thermostat mit
    dem Display-Sensor als Quelle sehen denselben korrigierten Wert, auch ohne HA. Gespeichert in den
    Bildschirmeinstellungen (gehen bei jedem Verbinden mit), daher auch ohne Verbindung änderbar.
    """

    _function = "temperature"
    _attr_icon = "mdi:thermometer-plus"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = -TEMP_OFFSET_MAX
    _attr_native_max_value = TEMP_OFFSET_MAX
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.BOX

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "temp_offset")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> float:
        return clamp_temp_offset((self.dev.get("screen") or {}).get("temp_offset"))

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.hub.async_set_screen(self.dev_id, {"temp_offset": clamp_temp_offset(value)})
        except (DeviceError, TimeoutError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_offline") from err
        if self.hass is not None and self.entity_id:
            self.async_write_ha_state()


class ProximityThreshold(HwEntity, NumberEntity):
    """How far the reflectance must rise above the learned resting level to count as near (App 2.32)."""

    _function = "proximity"
    _attr_icon = "mdi:motion-sensor"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 5
    _attr_native_max_value = 500
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "proximity_threshold")

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and "proximity_delta" in self._hw

    @property
    def native_value(self) -> float | None:
        return self._hw.get("proximity_delta")

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.hub.async_request(self.dev_id, {"type": "set_proximity", "delta": int(value)}, timeout=10)
        except (DeviceError, TimeoutError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_offline") from err
        self.hub.hw.setdefault(self.dev_id, {})["proximity_delta"] = int(value)
        self.async_write_ha_state()


class MotionSensitivity(HwEntity, NumberEntity):
    """Sensitivity of the camera motion detection, 1–100 (ab 2.1.0, App 2.37b1)."""

    _function = "camera"
    _attr_icon = "mdi:tune-vertical"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 1
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "motion_sensitivity")

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and "motion_sensitivity" in self._hw

    @property
    def native_value(self) -> float | None:
        return self._hw.get("motion_sensitivity")

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.hub.async_request(self.dev_id, {"type": "set_camera", "sensitivity": int(value)}, timeout=10)
        except (DeviceError, TimeoutError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_offline") from err
        self.hub.hw.setdefault(self.dev_id, {})["motion_sensitivity"] = int(value)
        self.async_write_ha_state()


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
