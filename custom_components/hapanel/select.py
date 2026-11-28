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
from .screen import ZOOM_WIDTHS, ScreenEntity, css_width, sections_columns


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [DashboardSelect(hub, dev_id), ThemeSelect(hub, dev_id), ModeSelect(hub, dev_id), ZoomSelect(hub, dev_id)])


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


class ZoomSelect(ScreenEntity, SelectEntity):
    """Zoom (ab 0.39.0, HP-050): feste Stufen als CSS-Breite („435 px“), setzt die Anzeigedichte der App.

    „system“ = Systemdichte. Attribute zeigen je Stufe Breite und Spalten einer Abschnittsansicht, damit man
    die Stufe wählen kann, bei der wie in HA keine Bedienelemente wegfallen.
    """

    _attr_icon = "mdi:magnify-plus-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _function = None

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "zoom")

    @property
    def available(self) -> bool:
        return self._app_available and bool(self.dev.get("width"))

    def _px(self) -> int:
        return int(self.dev.get("width") or 0)

    def _widths(self) -> list[int]:
        px = self._px()
        # nur Stufen mit gültiger App-Dichte (80–640 dpi) und nicht breiter als die Pixelbreite
        return [w for w in ZOOM_WIDTHS if w <= px and 80 <= round(px * 160 / w) <= 640]

    def _current_width(self) -> int | None:
        d = self._screen.get("density")
        return css_width(self._px(), int(d)) if d else None

    @property
    def options(self) -> list[str]:
        opts = ["system", *(f"{w} px" for w in self._widths())]
        cur = self._current_width()
        if cur and f"{cur} px" not in opts:
            opts.append(f"{cur} px")
        return opts

    @property
    def current_option(self) -> str | None:
        cur = self._current_width()
        return f"{cur} px" if cur else "system"

    @property
    def extra_state_attributes(self) -> dict | None:
        sysw = css_width(self._px(), self._screen.get("system_density"))
        return {
            # ab 0.43.0 (HP-082): Werte der entfallenen Entität „Anzeigedichte“
            "dpi": self._density_dpi(),
            "systemdichte": self._screen.get("system_density"),
            "css_breite": css_width(self._px(), self._density_dpi()),
            "system_breite": sysw,
            "spalten": {o: sections_columns(sysw if o == "system" else int(o.split()[0])) for o in self.options},
        }

    async def async_select_option(self, option: str) -> None:
        if option == "system":
            dpi = 0
        else:
            try:
                w = int(option.split()[0])
            except (ValueError, IndexError) as err:
                raise HomeAssistantError(f"Unbekannte Stufe {option}") from err
            dpi = round(self._px() * 160 / w)
        await self._send(density=dpi)
