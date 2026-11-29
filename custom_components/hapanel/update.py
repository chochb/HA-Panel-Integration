"""Update-Eintrag je Display (ab 0.20.0): installierte App-Version gegen die bereitgestellte APK.

Quelle (Entscheidung 21.11.2026): Datei in HA, /config/hapanel/hapanel.apk mit hapanel.json (version, version_code,
sha256), beides vom Build auf Jarvis. Installieren nutzt den Installer (nur Update: APK über den eigenen adb-Zugang;
Zugang, Schlüssel und Einstellungen bleiben). Später auf GitHub-Releases umstellbar (installer.async_apk_info).
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.update import UpdateEntity, UpdateEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import dist, installer
from .const import DOMAIN
from .entity import DisplayEntity, async_setup_display_platform

SCAN_INTERVAL = timedelta(minutes=5)
SLOW_MODEL = "Pegasus"
SLOW_HINT = "Hinweis: Das Wall Display X2 installiert langsamer (WLAN), rechne mit 2–5 Minuten."


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [PanelUpdate(hub, dev_id)])


class PanelUpdate(DisplayEntity, UpdateEntity):
    """App HA Panel auf diesem Display: installiert (meldet die App) gegen bereitgestellt (hapanel.json)."""

    _attr_should_poll = True
    _attr_entity_category = EntityCategory.CONFIG
    # ab 0.27.0: Änderungstext und Rückweg auf die Vorversion (update.install mit version, HP-003)
    # ab 0.56.4: Fortschritt (Übertragung 0–90 %, Installation am Display bis 100 %)
    _attr_supported_features = (UpdateEntityFeature.INSTALL | UpdateEntityFeature.RELEASE_NOTES
                                | UpdateEntityFeature.SPECIFIC_VERSION | UpdateEntityFeature.PROGRESS)
    _attr_title = "HA Panel"
    _attr_in_progress = False
    _attr_update_percentage = None

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "app_update")
        self._info: dict[str, Any] | None = None

    @property
    def installed_version(self) -> str | None:
        return self.dev.get("app_version") or None

    @property
    def latest_version(self) -> str | None:
        # ohne bereitgestellte APK: kein Update bekannt (Zustand „aus“ statt „unbekannt“)
        return (self._info or {}).get("version") or self.installed_version

    @property
    def release_summary(self) -> str | None:
        text = (self._info or {}).get("summary")
        text = text if isinstance(text, str) and text else ""
        # ab 0.56.4: Wall Display X2 (Pegasus) überträgt per WLAN deutlich langsamer (30–150 KB/s)
        if self.dev.get("model") == SLOW_MODEL:
            text = f"{SLOW_HINT} {text}".strip()
        return text[:255] or None

    async def async_release_notes(self) -> str | None:
        notes = (self._info or {}).get("notes")
        return notes if isinstance(notes, str) and notes else self.release_summary

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        last = self.dev.get("last_install")
        if not isinstance(last, dict):
            return None
        return {"last_install_version": last.get("version"), "last_install_adb": last.get("adb"), "last_install_time": last.get("time")}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # ab 0.43.1: bereitgestellte Version gleich beim Start lesen (sonst erst nach der ersten Abfrage, bis 5 min)
        self._info = await installer.async_apk_info(self.hass)
        self.async_write_ha_state()

    async def async_update(self) -> None:
        self._info = await installer.async_apk_info(self.hass)

    async def async_install(self, version: str | None, backup: bool, **kwargs: Any) -> None:
        # eigener adb-Zugang über die IP aus der Anmeldung (ab 0.31.0)
        names: dict[str, Any] = {"host": (self.dev.get("network") or {}).get("ip"), "title": self.device_info.get("name") if self.device_info else None}
        if version and version != self.latest_version:
            # Rückweg: nur die behaltene Vorversion ist installierbar
            prev = await installer.async_apk_info(self.hass, dist.PREV_INFO)
            if not prev or prev.get("version") != version:
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_version_unknown",
                                         translation_placeholders={"version": version, "available": ", ".join(
                                             v for v in (self.latest_version, (prev or {}).get("version")) if v)})
            names.update(apk_name=dist.PREV_APK, info_name=dist.PREV_INFO)
        # ab 0.32.0: adb ist im Betrieb aus – für die Installation über die App einschalten, danach wieder aus
        def _progress(pct: int | None) -> None:
            if pct != self._attr_update_percentage:
                self._attr_update_percentage = pct
                self.async_write_ha_state()

        self._attr_in_progress = True
        self._attr_update_percentage = None  # wartet ggf. auf ein anderes Display (Installationen nacheinander)
        self.async_write_ha_state()
        try:
            async with installer.adb_open(self.hass, self.dev_id, names["host"]):
                result = await installer.async_install(self.hass, names.pop("host"), None, update_only=True,
                                                       progress=_progress, **names)
        finally:
            self._attr_in_progress = False
            self._attr_update_percentage = None
            self.async_write_ha_state()
        # ab 0.31.4: letzte Installation mit adb-Weg merken (Attribute am Update-Eintrag)
        self.dev["last_install"] = {"version": version or self.latest_version, "adb": (result or {}).get("adb"),
                                    "time": dt_util.utcnow().isoformat(timespec="seconds")}
        self.hub._save()
        # Die App startet neu und meldet sich mit der neuen Version an (Zustand folgt über die Anmeldung)
        self._info = await installer.async_apk_info(self.hass)
