"""Sensor „Probleme“: Karten des zugewiesenen Dashboards, die das Display nicht (ganz) darstellen kann."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .checker import get_checker
from .issues import problem_entries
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

    def _open(self) -> list[dict]:
        a = self._result.get("analysis")
        if not a:
            return []
        return problem_entries(a, get_checker(self.hass).ignored.get(self._result.get("dashboard")))

    @property
    def native_value(self) -> int | None:
        if not self._result.get("analysis"):
            return None
        return len(self._open())

    @property
    def extra_state_attributes(self) -> dict:
        r = self._result
        a = r.get("analysis") or {}
        levels = [f["level"] for e in self._open() for f in e["findings"]]
        return {
            "dashboard": r.get("dashboard"),
            "fehler_anzahl": levels.count("unsupported"),
            "warnungen": levels.count("partial"),
            "ignoriert": len(get_checker(self.hass).ignored.get(r.get("dashboard") or "", ())),
            "karten": (a.get("summary") or {}).get("cards", 0),
            "geprueft_gegen": a.get("app_version"),
            "geprueft": r.get("checked"),
            "fehler": r.get("error"),
        }
