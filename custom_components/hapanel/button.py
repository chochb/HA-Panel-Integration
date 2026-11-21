"""Tasten „Bildschirm aufwecken“, „Bildschirm in Ruhezustand“ (Namen wie bei ShellyElevate) und „Ignorierte Befunde zurücksetzen“."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import DisplayEntity, async_setup_display_platform
from .screen import ScreenEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [ScreenButton(hub, dev_id, "wake", True), ScreenButton(hub, dev_id, "sleep", False),
                                                        ResetIgnoredButton(hub, dev_id)])


class ScreenButton(ScreenEntity, ButtonEntity):
    def __init__(self, hub, dev_id: str, key: str, on: bool) -> None:
        super().__init__(hub, dev_id, f"screen_{key}")
        self._on = on
        self._attr_icon = "mdi:monitor" if on else "mdi:monitor-off"

    async def async_press(self) -> None:
        await self._send(on=self._on)


class ResetIgnoredButton(DisplayEntity, ButtonEntity):
    """Einzeln ignorierte Befunde des zugewiesenen Dashboards wieder anzeigen (bis 0.18.x über die Prüfliste gesetzt).

    Gilt je Dashboard, also für alle Displays mit demselben. Ignorierte Reparaturen zeigt HA selbst unter Reparaturen.
    """

    _attr_icon = "mdi:eye-refresh-outline"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "reset_ignored")

    async def async_press(self) -> None:
        from .checker import get_checker  # noqa: PLC0415 - vermeidet Importzyklus

        url = self.dev.get("target")
        if not url:
            return
        checker = get_checker(self.hass)
        await checker.async_load()
        await checker.async_set_ignored(url, sorted(checker.ignored.get(url, set())), False)
