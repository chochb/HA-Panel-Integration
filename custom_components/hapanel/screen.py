"""Bildschirm des Displays (Übernahme „screen“ von ShellyElevate): gemeinsame Basis der Entitäten.

Zustand meldet die App per device/state „screen“ ({available, enabled, on, brightness, delay, wake_proximity,
wake_touch, keep_awake}); Befehle gehen als Auftrag set_screen. Nicht verfügbar, solange die App keinen
Zustand gemeldet hat (getrennt oder App ohne Bildschirmsteuerung).
"""

from __future__ import annotations

from typing import Any

from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN
from .devices import DeviceError
from .entity import DisplayEntity


class ScreenEntity(DisplayEntity):
    # Funktion für den Anbieter (HP-036): Bildschirm; Helligkeitsautomatik und ihre Eckwerte „brightness“
    _function = "screen"
    @property
    def _screen(self) -> dict[str, Any]:
        return self.hub.screen.get(self.dev_id) or {}

    @property
    def available(self) -> bool:
        return bool(self._screen.get("available"))

    async def _send(self, **changes: Any) -> None:
        try:
            await self.hub.async_set_screen(self.dev_id, changes)
        except (LookupError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=err.key if isinstance(err, DeviceError) else "device_timeout" if isinstance(err, TimeoutError) else "device_unknown",
            ) from err
