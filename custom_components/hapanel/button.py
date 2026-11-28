"""Tasten „Bildschirm aufwecken“, „Bildschirm in Ruhezustand“, „Ignorierte Befunde zurücksetzen“ und Neustart (App, Display)."""

from __future__ import annotations

from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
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
                                       lambda hub, dev_id: [ScreenButton(hub, dev_id, "wake", True), ScreenButton(hub, dev_id, "sleep", False),
                                                        ResetIgnoredButton(hub, dev_id), RestartButton(hub, dev_id, "restart_app"),
                                                        RestartButton(hub, dev_id, "reboot")])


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


class RestartButton(DisplayEntity, ButtonEntity):
    """Neustart (ab 0.43.0, HP-080): „App neu starten“ (über die App, sonst adb) und „Display neu starten“ (adb).

    Beides geht auch, wenn die App hängt oder nicht verbunden ist, solange adb erreichbar ist (die Integration
    schaltet adb über die App bei Bedarf kurz ein; danach gilt wieder der Sollwert des Schalters „adb“).
    """

    _attr_device_class = ButtonDeviceClass.RESTART
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str, key: str) -> None:
        super().__init__(hub, dev_id, key)
        self._key = key
        self._attr_icon = "mdi:restart" if key == "restart_app" else "mdi:power-cycle"

    async def async_press(self) -> None:
        try:
            if self._key == "restart_app":
                await self.hub.async_restart_app(self.dev_id)
            else:
                await self.hub.async_reboot(self.dev_id)
        except Exception as err:
            key = err.key if isinstance(err, DeviceError) else "restart_failed"
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key=key,
                                     translation_placeholders={"error": str(err)}) from err
