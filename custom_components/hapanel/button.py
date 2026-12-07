"""Tasten (ab 0.59.0 ohne „Bildschirm aufwecken“/„in Ruhezustand“: Licht „Bildschirm“ und Schalter „Bildschirmschoner“), „Ignorierte Befunde zurücksetzen“ und Neustart (App, Display)."""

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


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [ResetIgnoredButton(hub, dev_id), RestartButton(hub, dev_id, "restart_app"),
                                                        RestartButton(hub, dev_id, "reboot"), AndroidSettingsButton(hub, dev_id)])


class ResetIgnoredButton(DisplayEntity, ButtonEntity):
    """Einzeln ignorierte Befunde des zugewiesenen Dashboards wieder anzeigen (bis 0.18.x über die Prüfliste gesetzt).

    Gilt je Dashboard, also für alle Displays mit demselben. Ignorierte Reparaturen zeigt HA selbst unter Reparaturen.
    """

    _attr_icon = "mdi:eye-refresh-outline"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "reset_ignored")

    async def async_press(self) -> None:
        url = self.dev.get("target")
        if not url:
            raise HomeAssistantError("Kein Dashboard zugewiesen")
        if not await async_reset_ignored(self.hass, url):
            raise HomeAssistantError("Für dieses Dashboard ist nichts ignoriert")


def ignored_count(hass: HomeAssistant, url: str | None) -> int:
    """Ignorierte Befunde des Dashboards plus in HA unter Reparaturen ignorierte Meldungen dazu (ab 0.60.0b6)."""
    from homeassistant.helpers import issue_registry as ir  # noqa: PLC0415

    from .checker import get_checker  # noqa: PLC0415 - vermeidet Importzyklus

    if not url:
        return 0
    n = len(get_checker(hass).ignored.get(url, ()))
    for (domain, issue_id), issue in ir.async_get(hass).issues.items():
        if domain == DOMAIN and issue_id.startswith(f"dashboard_{url}_") and issue.dismissed_version:
            n += 1
    return n


async def async_reset_ignored(hass: HomeAssistant, url: str) -> int:
    """Ignorierte Befunde wieder melden und in HA ignorierte Reparaturen wieder zeigen; Anzahl zurückgesetzt."""
    from homeassistant.helpers import issue_registry as ir  # noqa: PLC0415

    from .checker import get_checker  # noqa: PLC0415

    checker = get_checker(hass)
    await checker.async_load()
    reg = ir.async_get(hass)
    n = 0
    for (domain, issue_id), issue in list(reg.issues.items()):
        if domain == DOMAIN and issue_id.startswith(f"dashboard_{url}_") and issue.dismissed_version:
            reg.async_ignore(DOMAIN, issue_id, False)
            n += 1
    keys = sorted(checker.ignored.get(url, set()))
    n += len(keys)
    # auch ohne Einträge neu prüfen, damit Sensor und Reparaturen aktuell sind
    await checker.async_set_ignored(url, keys, False)
    return n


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


class AndroidSettingsButton(DisplayEntity, ButtonEntity):
    """ab 2.2.3 (#28): standard Android settings on the display (via the app from 2.43, otherwise adb)."""

    _attr_icon = "mdi:android"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "android_settings")

    async def async_press(self) -> None:
        try:
            await self.hub.async_open_android_settings(self.dev_id)
        except Exception as err:
            key = err.key if isinstance(err, DeviceError) else "restart_failed"
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key=key,
                                     translation_placeholders={"error": str(err)}) from err
