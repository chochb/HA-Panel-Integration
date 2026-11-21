"""Auswahl „Dashboard“ (Soll liegt in der Integration), „Theme“ und „Modus“ (Hell/Dunkel/Automatisch) je Display."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .checker import lovelace_dashboards
from .const import DOMAIN
from .devices import DeviceError
from .entity import DisplayEntity, async_setup_display_platform


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [DashboardSelect(hub, dev_id), ThemeSelect(hub, dev_id), ModeSelect(hub, dev_id)])


# Werte von hass.data im Frontend (homeassistant.components.frontend: DATA_THEMES, DATA_DEFAULT_THEME, DATA_DEFAULT_DARK_THEME)
_THEMES = "frontend_themes"
_DEFAULT_THEME = "frontend_default_theme"
SYSTEM = "system"      # Standard aus HA (frontend.set_theme), wie „Vom Backend gewählt“ im Profil
DEFAULT = "default"    # Home Assistant (eingebautes Theme, hell und dunkel)


def themes(hass: HomeAssistant) -> dict:
    t = hass.data.get(_THEMES)
    return t if isinstance(t, dict) else {}


def theme_modes(hass: HomeAssistant, name: str | None) -> set[str]:
    """Modi eines Themes: {"light", "dark"} für HA und Themes mit beiden Modi, sonst die vorhandenen ({"light"} ohne Modi)."""
    if not name or name == SYSTEM:
        name = hass.data.get(_DEFAULT_THEME) or DEFAULT
    if name == DEFAULT:
        return {"light", "dark"}
    t = themes(hass).get(name)
    if not isinstance(t, dict):
        return {"light", "dark"}
    modes = t.get("modes")
    if isinstance(modes, dict) and modes:
        return {m for m in ("light", "dark") if m in modes}
    return {"light"}


class ThemeSelect(DisplayEntity, SelectEntity):
    """Grundtheme des Displays (ab 0.23.0, App ab 1.22): wie das Profil-Theme im Browser.

    Gilt für Kopfzeile und Dialoge und liegt unter dem Theme einer Ansicht; „Standard“ folgt dem Standard aus HA.
    """

    _attr_icon = "mdi:palette"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "theme")

    @property
    def options(self) -> list[str]:
        return [SYSTEM, DEFAULT, *sorted(k for k in themes(self.hass) if k != DEFAULT)]

    @property
    def current_option(self) -> str | None:
        return self.dev.get("base_theme") or SYSTEM

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # neue oder gelöschte Themes (frontend.reload_themes) in die Auswahl übernehmen
        self.async_on_remove(self.hass.bus.async_listen("themes_updated", self._themes_updated))

    @callback
    def _themes_updated(self, event: Event) -> None:
        self.async_write_ha_state()

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hub.async_set_theme(self.dev_id, option)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err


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
    """Hell/Dunkel/Automatisch des Themes (ab 0.18.0 je Display; ab 0.23.0 nur bei Themes mit beiden Modi verfügbar).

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

    @property
    def available(self) -> bool:
        # nur, wenn das Theme des Displays hell und dunkel kennt (ab 0.23.0)
        return theme_modes(self.hass, self.dev.get("base_theme")) == {"light", "dark"}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.hass.bus.async_listen("themes_updated", self._themes_updated))

    @callback
    def _themes_updated(self, event: Event) -> None:
        self.async_write_ha_state()

    async def async_select_option(self, option: str) -> None:
        try:
            await self.hub.async_set_mode(self.dev_id, option)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err
