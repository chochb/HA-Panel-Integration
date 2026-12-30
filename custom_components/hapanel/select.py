"""Auswahl „Dashboard“ (Soll liegt in der Integration), „Theme“ und „Modus“ (Hell/Dunkel/Automatisch) je Display."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import config_entities
from .checker import builtin_panels, dashboard_title, dashboard_urls
from .const import DOMAIN, SIGNAL_DEVICE_UPDATE
from .dist import CHANNELS
from .devices import DeviceError
from .assist_satellite import VoicePipelineSelect, VoicePipelineSelect2
from .entity import DisplayEntity, async_setup_display_platform
from .i18n import text
from .screen import ZOOM_MAX_PCT, ZOOM_MIN_CSS, ZOOM_MIN_PCT, ZOOM_STEP_PCT, ScreenEntity, css_width, sections_columns


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [DashboardSelect(hub, dev_id), ThemeSelect(hub, dev_id), ModeSelect(hub, dev_id), OpModeSelect(hub, dev_id), PersonSelect(hub, dev_id), ZoomSelect(hub, dev_id), ProximitySelect(hub, dev_id), NotificationSelect(hub, dev_id),
                                                                                         VoicePipelineSelect(hub, dev_id), VoicePipelineSelect2(hub, dev_id), UpdateChannelSelect(hub, dev_id)]
                                       + config_entities.entities(hub, dev_id, "select"))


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
        out: dict[str, str] = {}
        # ab 1.4.0: Übersicht (automatisch berechnet); laden kann sie erst App 2.35 – ältere Apps blieben bei „Lade …“ stehen
        from .update import app_version_key  # noqa: PLC0415

        if app_version_key(self.dev.get("app_version")) >= app_version_key("2.35b1") or self.dev.get("target") == "home":
            out[text(self.hass.config.language, "dash_overview")] = "home"
        # from 2.4.3b3: HA's built-in dashboards (Energy, Lights …); the app resolves them since 2.35b4
        for url in builtin_panels(self.hass):
            if app_version_key(self.dev.get("app_version")) >= app_version_key("2.35b4") or self.dev.get("target") == url:
                out[dashboard_title(self.hass, url)] = url
        for url in dashboard_urls(self.hass):
            items.append((dashboard_title(self.hass, url), url))
        titles = [t for t, _ in items]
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


class OpModeSelect(DisplayEntity, SelectEntity):
    """Modus des Displays (ab 3.1.0, modes.py): Standard, Nicht stören, Fokus, Schlafen und eigene Modi.

    Optionen sind die Namen der Modi; Attribute zeigen Quelle (manuell, Zeitplan, Automation, Display), seit und bis.
    """

    _attr_icon = "mdi:tune-variant"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "op_mode")

    @property
    def options(self) -> list[str]:
        from .modes import get_manager

        return get_manager(self.hass).options()

    @property
    def current_option(self) -> str | None:
        from .modes import get_manager

        m = get_manager(self.hass)
        return m.name(m.active(self.dev_id))

    @property
    def icon(self) -> str | None:
        from .modes import get_manager

        return get_manager(self.hass).state(self.dev_id)["icon"]

    @property
    def extra_state_attributes(self) -> dict:
        from .modes import get_manager

        st = get_manager(self.hass).state(self.dev_id)
        return {"modus_id": st["id"], "quelle": st["source"], "seit": st["since"], "bis": st["until"]}

    async def async_select_option(self, option: str) -> None:
        from .modes import get_manager

        m = get_manager(self.hass)
        mode_id = m.by_name(option)
        if mode_id is None:
            raise HomeAssistantError(f"Unbekannter Modus {option}")
        source = "manual" if self._context and self._context.user_id else "automation"
        await m.async_activate(self.dev_id, mode_id, source)


class PersonSelect(DisplayEntity, SelectEntity):
    """ab 3.2.9a18: Benutzer am Display (Kein Benutzer = Display-Standard); Optionen = Namen, nutzbar für Dashboard-Sichtbarkeit."""

    _attr_icon = "mdi:account-switch-outline"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "person")

    @property
    def options(self) -> list[str]:
        from .modes import get_manager

        return get_manager(self.hass).person_options()

    @property
    def current_option(self) -> str | None:
        from .modes import get_manager

        m = get_manager(self.hass)
        return m.person_name(m.person(self.dev_id))

    @property
    def extra_state_attributes(self) -> dict:
        from .modes import get_manager

        m = get_manager(self.hass)
        st = m.person_state(self.dev_id)
        p = m.get(st["id"]) or {}
        return {"benutzer_id": st["id"], "person": p.get("entity"), "quelle": st["source"], "seit": st["since"]}

    async def async_select_option(self, option: str) -> None:
        from .modes import get_manager

        m = get_manager(self.hass)
        pid = m.person_by_name(option)
        if pid is None:
            raise HomeAssistantError(f"Unbekannter Benutzer {option}")
        source = "manual" if self._context and self._context.user_id else "automation"
        await m.async_set_person(self.dev_id, pid, source)


class ZoomSelect(ScreenEntity, SelectEntity):
    """Zoom als Faktor der Systemdichte (ab 0.44.0, HP-083; vorher CSS-Breiten, HP-050).

    „system“ = 100 % (Systemdichte). Höherer Faktor = größerer Inhalt (dpi = Systemdichte × Faktor). Angeboten werden
    5-%-Stufen im bedienbaren Bereich: CSS-Breite mindestens ZOOM_MIN_CSS, höchstens die
    Pixelbreite (Dichte nicht unter 1,0), dazu ZOOM_MIN_PCT…ZOOM_MAX_PCT. Attribute zeigen je Stufe Breite und Spalten.
    """

    _attr_icon = "mdi:magnify-plus-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _function = None

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "zoom")

    @property
    def available(self) -> bool:
        return self._app_available and bool(self.dev.get("width")) and bool(self._sys())

    def _px(self) -> int:
        return int(self.dev.get("width") or 0)

    def _sys(self) -> int:
        return int(self._screen.get("system_density") or 0)

    def _dpi(self, pct: int) -> int:
        return round(self._sys() * pct / 100)

    def _pcts(self) -> list[int]:
        px, out = self._px(), []
        for pct in range(ZOOM_MIN_PCT, ZOOM_MAX_PCT + 1, ZOOM_STEP_PCT):
            dpi = self._dpi(pct)
            w = css_width(px, dpi)
            if pct == 100 or (w and ZOOM_MIN_CSS <= w <= px and 80 <= dpi <= 640):
                out.append(pct)
        return out

    def _current_pct(self) -> int | None:
        d, sysd = self._screen.get("density"), self._sys()
        if not d or not sysd or int(d) == sysd:
            return None
        return round(int(d) * 100 / sysd)

    @staticmethod
    def _label(pct: int) -> str:
        return "system" if pct == 100 else f"{pct} %"

    @property
    def options(self) -> list[str]:
        opts = [self._label(p) for p in self._pcts()]
        cur = self._current_pct()
        if cur and self._label(cur) not in opts:
            opts.append(self._label(cur))
            opts.sort(key=lambda o: 100 if o == "system" else int(o.split()[0]))
        return opts

    @property
    def current_option(self) -> str | None:
        cur = self._current_pct()
        return self._label(cur) if cur else "system"

    @property
    def extra_state_attributes(self) -> dict | None:
        px = self._px()
        widths = {o: css_width(px, self._dpi(100 if o == "system" else int(o.split()[0]))) for o in self.options}
        return {
            "dpi": self._density_dpi(),
            "systemdichte": self._sys() or None,
            "css_breite": css_width(px, self._density_dpi()),
            "system_breite": css_width(px, self._sys()),
            "breiten": widths,
            "spalten": {o: sections_columns(w) for o, w in widths.items()},
        }

    async def async_select_option(self, option: str) -> None:
        if option == "system":
            dpi = 0
        else:
            try:
                pct = int(option.split()[0])
            except (ValueError, IndexError) as err:
                raise HomeAssistantError(f"Unbekannte Stufe {option}") from err
            if not self._sys():
                raise HomeAssistantError("Systemdichte unbekannt")
            dpi = self._dpi(pct)
        await self._send(density=dpi)


class UpdateChannelSelect(DisplayEntity, SelectEntity):
    """Update-Kanal je Display (ab 0.57.0): „stable“ nur Releases, „beta“ zusätzlich Pre-Releases (dist.py)."""

    _attr_icon = "mdi:flask-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(CHANNELS)

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "update_channel")

    @property
    def current_option(self) -> str | None:
        ch = self.dev.get("update_channel")
        return ch if ch in CHANNELS else "stable"

    async def async_select_option(self, option: str) -> None:
        self.dev["update_channel"] = option
        self.hub._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, self.dev_id)


M3_CARDS = "m3_cards"   # hass.data[DOMAIN][M3_CARDS]: M3 Cards als Lovelace-Ressource installiert (ab 2.4.0)


async def async_check_m3(hass: HomeAssistant) -> bool:
    """M3 Cards (j0sp0r/m3-cards) als Dashboard-Ressource vorhanden? Ergebnis auch in hass.data für [m3_installed]."""
    found = False
    try:
        try:
            from homeassistant.components.lovelace.const import LOVELACE_DATA  # noqa: PLC0415
            data = hass.data.get(LOVELACE_DATA)
        except ImportError:
            data = hass.data.get("lovelace")
        res = getattr(data, "resources", None)
        if res is None and isinstance(data, dict):
            res = data.get("resources")
        if res is not None:
            if getattr(res, "loaded", True) is False:  # Speicher-Ressourcen erst laden (wie lovelace/resources)
                await res.async_load()
                res.loaded = True
            found = any("m3-cards" in str(item.get("url", "")).lower() for item in res.async_items())
    except Exception:  # noqa: BLE001 - ohne Erkennung bleibt die Auswahl verborgen
        found = False
    hass.data.setdefault(DOMAIN, {})[M3_CARDS] = found
    return found


def m3_installed(hass: HomeAssistant) -> bool:
    d = hass.data.get(DOMAIN)
    return bool(d.get(M3_CARDS)) if isinstance(d, dict) else False


class ProximitySelect(ScreenEntity, SelectEntity):
    """Bei Annäherung (ab 0.59.0, App ab 2.28): nichts / Schoner / Dashboard (Optionen none/saver/on).

    Wecken hebt nur an: „saver“ zeigt bei dunklem Bildschirm den Schoner, ein laufender Schoner bleibt; „on“ beendet
    auch den Schoner. Die Wartezeiten beginnen neu. Bis 0.58: none/wake/saver (wake = heute saver, saver = heute on);
    an ältere Apps geht beides mit.
    """

    _attr_icon = "mdi:motion-sensor"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["none", "saver", "on"]
    _OLD = {"none": "none", "wake": "saver", "saver": "on"}
    _TO_OLD = {"none": "none", "saver": "wake", "on": "saver"}

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "proximity_action")

    @property
    def current_option(self) -> str | None:
        s = self._screen
        if s.get("proximity_target") in self._attr_options:
            return s["proximity_target"]
        if s.get("proximity_action") in self._OLD:
            return self._OLD[s["proximity_action"]]
        if "wake_proximity" not in s:
            return None
        return "on" if s.get("wake_proximity") else "none"

    async def async_select_option(self, option: str) -> None:
        if option not in self._attr_options:
            raise HomeAssistantError(f"Unbekannte Option {option}")
        await self._send(proximity_target=option, proximity_action=self._TO_OLD[option], wake_proximity=option != "none")


class NotificationSelect(ScreenEntity, SelectEntity):
    """Bei Mitteilung (ab 0.59.0, App ab 2.28): nichts / Schoner / Dashboard. Wichtige Mitteilungen (importance bzw.
    priority high/max/critical) wecken immer ins Dashboard; low/min nie. Ältere Apps melden notif_target nicht → nicht verfügbar."""

    _attr_icon = "mdi:message-badge-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["none", "saver", "on"]

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "notification_action")

    @property
    def available(self) -> bool:
        return super().available and self._screen.get("notif_target") in self._attr_options

    @property
    def current_option(self) -> str | None:
        v = self._screen.get("notif_target")
        return v if v in self._attr_options else None

    async def async_select_option(self, option: str) -> None:
        if option not in self._attr_options:
            raise HomeAssistantError(f"Unbekannte Option {option}")
        await self._send(notif_target=option)
