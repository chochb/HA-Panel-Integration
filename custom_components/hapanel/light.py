"""Licht „Bildschirm“ (Display): an = etwas sichtbar (Dashboard oder Bildschirmschoner), Helligkeit.

Ab 0.59.0 (App ab 2.28): Einschalten aus „aus“ zeigt das Dashboard, ein laufender Schoner bleibt; Ausschalten = Bildschirm
aus (beendet auch ein gehaltener Schoner). Entität optional (Seitenleiste: „auch im Gerät“).
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import async_setup_display_platform
from .screen import ScreenEntity

# Same value as the deprecated light.ATTR_BRIGHTNESS (removed in HA 2028.2); literal keeps HA 2025.1 support
ATTR_BRIGHTNESS = "brightness"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [ScreenLight(hub, dev_id)])


class ScreenLight(ScreenEntity, LightEntity):
    _trace_kind = "screen"
    _attr_icon = "mdi:tablet"
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "screen")

    @property
    def is_on(self) -> bool:
        return bool(self._screen.get("on"))

    @property
    def brightness(self) -> int | None:
        return self._screen.get("brightness")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        s = self._screen
        return {"automatische_helligkeit": s.get("auto_brightness"), "beleuchtungsstaerke": s.get("lux"),
                "bildschirmschoner": bool(s.get("saver")), "ausloeser": s.get("cause")}

    async def async_turn_on(self, **kwargs: Any) -> None:
        changes: dict[str, Any] = {"on": True}
        if ATTR_BRIGHTNESS in kwargs:
            # Helligkeit von Hand schaltet die Automatik aus (wie beim Handy)
            changes["brightness"] = max(1, int(kwargs[ATTR_BRIGHTNESS]))
            changes["auto_brightness"] = False
        await self._send(**changes)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send(on=False)
