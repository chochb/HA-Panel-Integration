"""Schalter „Dunkelmodus“: übernimmt auf dem Display die Rolle des System-Dunkelmodus.

Im Browser richtet HA ein Profil auf „Automatisch“ nach dem Hell/Dunkel-Modus des Betriebssystems.
Das Display hat keinen eigenen; diesen Schalter setzt man z. B. per Automation (Sonnenstand).
Bei Theme-Modus „Hell“ oder „Dunkel“ und bei Themes ohne beide Modi hat er keine Wirkung.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .devices import DeviceError
from .entity import DisplayEntity, async_setup_display_platform
from .screen import ScreenEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [NightSwitch(hub, dev_id), DebugSwitch(hub, dev_id)]
                                       + [ScreenSwitch(hub, dev_id, *d) for d in SCREEN_SWITCHES])


# (Einstellung der App, Schlüssel, Symbol) – Bildschirmschoner einschalten = Übernahme „screen“ von ShellyElevate
SCREEN_SWITCHES = (
    ("enabled", "screen_saver", "mdi:monitor-shimmer"),
    ("wake_proximity", "wake_on_proximity", "mdi:motion-sensor"),
    ("wake_touch", "wake_on_touch", "mdi:gesture-tap"),
    ("auto_brightness", "auto_brightness", "mdi:brightness-auto"),
    ("publish_swipes", "publish_swipes", "mdi:gesture-swipe"),
    ("publish_gestures", "publish_gestures", "mdi:gesture-double-tap"),
)


class ScreenSwitch(ScreenEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str, setting: str, key: str, icon: str) -> None:
        super().__init__(hub, dev_id, key)
        self._setting = setting
        self._attr_icon = icon

    @property
    def is_on(self) -> bool:
        return bool(self._screen.get(self._setting))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._send(**{self._setting: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send(**{self._setting: False})


class NightSwitch(DisplayEntity, SwitchEntity):
    """Dunkelmodus des Displays für Theme-Modus „Automatisch“ (Standard: aus)."""

    _attr_icon = "mdi:theme-light-dark"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "night_mode")

    @property
    def is_on(self) -> bool:
        return bool(self.dev.get("night", False))

    async def _set(self, dark: bool) -> None:
        try:
            await self.hub.async_set_night(self.dev_id, dark)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class DebugSwitch(DisplayEntity, SwitchEntity):
    """Debug „Vorladen“ der App: prüft vorgebaute Nachbarseiten und vorgeladene Detail-Daten (Standard: aus).

    Das Ergebnis der letzten Prüfung steht in den Attributen; auf dem Display zeigt eine Leiste unten links
    Treffer beim Wischen und Öffnen. Nach erfolgreicher Prüfung abschalten, bei Bedarf wieder einschalten.
    """

    _attr_icon = "mdi:bug-check-outline"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "debug_prefetch")

    @property
    def is_on(self) -> bool:
        return bool(self.dev.get("debug", False))

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        r = self.dev.get("debug_result")
        if not isinstance(r, dict):
            return None
        return {
            "pruefung": "ok" if r.get("ok") else "fehlt",
            "seiten": r.get("pages"),
            "detail_daten": r.get("details"),
            "wischen_treffer": f"{r.get('page_hits', 0)}/{r.get('page_hits', 0) + r.get('page_misses', 0)}",
            "details_treffer": f"{r.get('detail_hits', 0)}/{r.get('detail_hits', 0) + r.get('detail_misses', 0)}",
            "fehlend": r.get("missing") or [],
        }

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_debug(self.dev_id, on)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)
