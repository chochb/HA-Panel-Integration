"""Sensor „Probleme“: Karten des zugewiesenen Dashboards, die das Display nicht (ganz) darstellen kann."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .checker import get_checker
from .entity import DisplayEntity, async_setup_display_platform


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [Problems(hub, dev_id)])


class Problems(DisplayEntity, SensorEntity):
    _attr_icon = "mdi:alert-circle-check-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "problems")

    @property
    def _result(self) -> dict:
        return get_checker(self.hass).results.get(self.dev_id) or {}

    @property
    def available(self) -> bool:
        return "analysis" in self._result

    @property
    def native_value(self) -> int | None:
        a = self._result.get("analysis")
        if not a:
            return None
        by = a["summary"]["cards_by_level"]
        return int(by.get("unsupported", 0)) + int(by.get("partial", 0))

    @property
    def extra_state_attributes(self) -> dict:
        r = self._result
        a = r.get("analysis") or {}
        by = (a.get("summary") or {}).get("cards_by_level", {})
        return {
            "dashboard": r.get("dashboard"),
            "geht_nicht": by.get("unsupported", 0),
            "teilweise": by.get("partial", 0),
            "ueberfluessig": by.get("superfluous", 0),
            "karten": (a.get("summary") or {}).get("cards", 0),
            "geprueft_gegen": a.get("app_version"),
            "geprueft": r.get("checked"),
            "fehler": r.get("error"),
        }
