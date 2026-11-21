"""Auswahl „Dashboard“ (Soll liegt in der Integration) und „Modus“ (Hell/Dunkel/Automatisch) je Display."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .checker import lovelace_dashboards
from .const import DOMAIN
from .devices import DeviceError
from .entity import DisplayEntity, async_setup_display_platform


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [DashboardSelect(hub, dev_id), ModeSelect(hub, dev_id)])


class DashboardSelect(DisplayEntity, SelectEntity):
    """Dashboard des Displays. Optionen = Titel der Dashboards (bei gleichen Titeln mit Pfad)."""

    _attr_icon = "mdi:view-dashboard"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "dashboard")

    def _choices(self) -> dict[str, str]:
        """Anzeige -> url_path (nur Dashboards mit eigener Adresse)."""
        items: list[tuple[str, str]] = []
        for url, dash in lovelace_dashboards(self.hass).items():
            if not url:
                continue
            cfg = getattr(dash, "config", None) or {}
            items.append(((cfg.get("title") or url), url))
        titles = [t for t, _ in items]
        out: dict[str, str] = {}
        for title, url in sorted(items):
            out[f"{title} ({url})" if titles.count(title) > 1 else title] = url
        return out

    @property
    def options(self) -> list[str]:
        opts = list(self._choices())
        cur = self.current_option
        if cur and cur not in opts:
            opts.append(cur)
        return opts

    @property
    def current_option(self) -> str | None:
        target = self.dev.get("target")
        if not target:
            return None
        for label, url in self._choices().items():
            if url == target:
                return label
        return target

    async def async_select_option(self, option: str) -> None:
        url = self._choices().get(option, option)
        try:
            await self.hub.async_set_target(self.dev_id, url)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err


class ModeSelect(DisplayEntity, SelectEntity):
    """Hell/Dunkel/Automatisch des Themes (ab 0.18.0 je Display in der Integration; das Theme steht im Dashboard).

    Ohne Auswahl folgt die App dem Profil des Display-Benutzers. „Automatisch“ richtet sich nach dem Schalter „Dunkelmodus“.
    """

    _attr_icon = "mdi:theme-light-dark"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["auto", "light", "dark"]

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "theme_mode")

    @property
    def current_option(self) -> str | None:
        mode = self.dev.get("mode")
        return mode if mode in self._attr_options else None

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hub.async_set_mode(self.dev_id, option)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err
