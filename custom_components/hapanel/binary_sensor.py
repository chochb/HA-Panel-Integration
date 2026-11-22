"""Verbindung des Displays zu HA."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import DisplayEntity, async_setup_display_platform


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [Connected(hub, dev_id)])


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
        return {
            "app_version": d.get("app_version"),
            "dashboard_shown": d.get("dashboard"),
            "last_seen": d.get("last_seen"),
            "resolution": f"{d.get('width')}x{d.get('height')}",
            "density": d.get("density"),
            "ip": (d.get("network") or {}).get("ip"),
            "shellyelevate": (self.hub.elevate.get(self.dev_id) or {}).get("status"),
            "shellyelevate_device": (self.hub.elevate.get(self.dev_id) or {}).get("entry"),
            # ab 0.26.0: Betriebsart (elevate | standalone | mixed) und Anbieter je Funktion (hapanel | elevate | None)
            "mode": (self.hub.elevate.get(self.dev_id) or {}).get("mode"),
            "providers": (self.hub.elevate.get(self.dev_id) or {}).get("providers"),
        }
