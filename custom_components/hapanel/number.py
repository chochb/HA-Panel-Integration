"""Zahl „Bildschirmschoner-Verzögerung“ (Sekunden ohne Berührung bis „aus“)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import async_setup_display_platform
from .screen import ScreenEntity, css_width, sections_columns


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [ScreenDelay(hub, dev_id)] + [ScreenSetting(hub, dev_id, *d) for d in SETTINGS])


# (Einstellung, Schlüssel, min, max, Schritt, Einheit, Symbol) – automatische Helligkeit
SETTINGS = (
    ("min_brightness", "min_brightness", 1, 255, 1, None, "mdi:brightness-4"),
    ("lux_dark", "lux_dark", 0, 1000, 0.5, "lx", "mdi:weather-night"),
    ("lux_bright", "lux_bright", 1, 5000, 0.5, "lx", "mdi:weather-sunny"),
    # nur für HA Panel; 0 = Systemdichte (Attribut system_density)
    ("density", "density", 0, 640, 5, "dpi", "mdi:resize"),
)


class ScreenSetting(ScreenEntity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, hub, dev_id: str, setting: str, key: str, lo: float, hi: float, step: float, unit: str | None, icon: str) -> None:
        super().__init__(hub, dev_id, key)
        self._setting = setting
        # Anzeigedichte gehört zur App, nicht zum Bildschirm: immer vorhanden
        self._function = None if setting == "density" else "brightness" if setting in ("min_brightness", "lux_dark", "lux_bright") else "screen"
        self._attr_native_min_value = lo
        self._attr_native_max_value = hi
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon

    @property
    def available(self) -> bool:
        # ab 0.39.0 (HP-050): Dichte gehört zur App, nicht zur Bildschirmsteuerung (X2i ohne beschreibbare Helligkeit)
        return self._app_available if self._setting == "density" else super().available

    @property
    def native_value(self) -> float | None:
        return self._screen.get(self._setting)

    @property
    def extra_state_attributes(self) -> dict | None:
        if self._setting != "density":
            return None
        w = css_width(self.dev.get("width"), self._density_dpi())
        return {"systemdichte": self._screen.get("system_density"), "css_breite": w, "spalten": sections_columns(w)}

    async def async_set_native_value(self, value: float) -> None:
        await self._send(**{self._setting: int(value) if self._setting in ("min_brightness", "density") else float(value)})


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
