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
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from . import dist, installer
from .const import DOMAIN
from .entity import DisplayEntity, async_setup_display_platform

SCAN_INTERVAL = timedelta(minutes=5)
SLOW_MODEL = "Pegasus"
SLOW_HINT = "Hinweis: Das Wall Display X2 installiert langsamer (WLAN), rechne mit 2–5 Minuten."
# ab 3.2.3b2: nach der Installation kurz „nicht verfügbar“ (Neustart der App), mindestens/höchstens so lange (s)
RESTART_MIN_S = 3
RESTART_MAX_S = 180


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [PanelUpdate(hub, dev_id)])


def _info_name(info: Any) -> str | None:
    """Gerätename aus DeviceInfo: ab HA 2026.12 Dataclass (get() veraltet), davor TypedDict."""
    if not info:
        return None
    return info.get("name") if isinstance(info, dict) else getattr(info, "name", None)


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
        self._stable: dict[str, Any] | None = None
        self._beta: dict[str, Any] | None = None
        # ab 3.2.3b2: Neustart nach Installation (Zielversion, Mindestzeit vorbei, Abmeldungen der Zeitgeber)
        self._restart_target: str | None = None
        self._restart_min_done = False
        self._restart_unsubs: list[Any] = []

    @property
    def available(self) -> bool:
        """Während des App-Neustarts nach einer Installation „nicht verfügbar“ (ab 3.2.3b2).

        HAs Dialog „Sprachassistent einrichten“ installiert ein anstehendes Update selbst und wartet danach – wie bei
        ESPHome-Geräten – auf „nicht verfügbar“ → verfügbar, bevor er weitergeht. Ohne das hing er bei
        „Updates werden gesucht“.
        """
        return self._restart_target is None and super().available

    @callback
    def _restart_begin(self, target: str | None) -> None:
        self._restart_end()
        self._restart_target = target or ""
        self._restart_min_done = False
        self._restart_unsubs = [async_call_later(self.hass, RESTART_MIN_S, self._restart_min_elapsed),
                                async_call_later(self.hass, RESTART_MAX_S, self._restart_timeout)]
        self.async_write_ha_state()

    @callback
    def _restart_min_elapsed(self, _now: Any) -> None:
        self._restart_min_done = True
        self._restart_check()

    @callback
    def _restart_timeout(self, _now: Any) -> None:
        self._restart_finish()

    @callback
    def _restart_check(self) -> None:
        """Fertig, sobald die App die neue Version meldet (Mindestzeit vorbei)."""
        if self._restart_target is None or not self._restart_min_done:
            return
        if not self._restart_target or self.installed_version == self._restart_target:
            self._restart_finish()

    @callback
    def _restart_finish(self) -> None:
        if self._restart_target is None:
            return
        self._restart_end()
        self.async_write_ha_state()

    @callback
    def _restart_end(self) -> None:
        for unsub in self._restart_unsubs:
            unsub()
        self._restart_unsubs = []
        self._restart_target = None

    @callback
    def _on_update(self, dev_id: str) -> None:
        if dev_id == self.dev_id and self._restart_target is not None:
            self._restart_check()
        super()._on_update(dev_id)

    async def async_will_remove_from_hass(self) -> None:
        self._restart_end()
        await super().async_will_remove_from_hass()

    @property
    def channel(self) -> str:
        """Update-Kanal des Displays (ab 0.57.0, Auswahl „Update-Kanal“): stable | beta."""
        ch = self.dev.get("update_channel")
        return ch if ch in dist.CHANNELS else "stable"

    @property
    def _info(self) -> dict[str, Any] | None:
        return dist.pick(self._stable, self._beta, self.channel)[0]

    async def _async_read(self) -> None:
        self._stable = await installer.async_apk_info(self.hass)
        self._beta = await installer.async_apk_info(self.hass, dist.channel_names("beta")[1])

    @property
    def installed_version(self) -> str | None:
        return self.dev.get("app_version") or None

    @property
    def latest_version(self) -> str | None:
        # ohne bereitgestellte APK: kein Update bekannt (Zustand „aus“ statt „unbekannt“)
        return (self._info or {}).get("version") or self.installed_version

    def version_is_newer(self, latest_version: str, installed_version: str) -> bool:
        """Eigener Vergleich (ab 0.58.0b4): AwesomeVersion hält 2.27b4 nicht für neuer als 2.27b1."""
        return app_version_key(latest_version) > app_version_key(installed_version)

    @property
    def release_summary(self) -> str | None:
        text = (self._info or {}).get("summary")
        text = text if isinstance(text, str) and text else ""
        if dist.pick(self._stable, self._beta, self.channel)[1] == "beta":
            text = f"Beta: {text}".strip()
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
        attrs: dict[str, Any] = {"channel": self.channel}
        if isinstance(last, dict):
            attrs.update(last_install_version=last.get("version"), last_install_adb=last.get("adb"),
                         last_install_time=last.get("time"))
        return attrs

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        # ab 0.43.1: bereitgestellte Version gleich beim Start lesen (sonst erst nach der ersten Abfrage, bis 5 min)
        await self._async_read()
        self.async_write_ha_state()

    async def async_update(self) -> None:
        await self._async_read()

    async def async_install(self, version: str | None, backup: bool, **kwargs: Any) -> None:
        # eigener adb-Zugang über die IP aus der Anmeldung (ab 0.31.0)
        # Anzeigename nur als Text (ab 3.2.3b1, Int#65: sonst kann die Fehlermeldung nicht als JSON zurück, „Invalid JSON“)
        title = _info_name(self.device_info)
        title = title if isinstance(title, str) and title else str(self.dev.get("name") or "").split(" · ")[0] or None
        names: dict[str, Any] = {"host": (self.dev.get("network") or {}).get("ip"), "title": title}
        apk_name, info_name = dist.channel_names(dist.pick(self._stable, self._beta, self.channel)[1])
        names.update(apk_name=apk_name, info_name=info_name)
        if version and version != self.latest_version:
            # Rückweg: stabile Version (ab 0.57.0, von Beta zurück) oder die behaltene Vorversion
            prev = await installer.async_apk_info(self.hass, dist.PREV_INFO)
            if self._stable and self._stable.get("version") == version:
                names.update(apk_name=installer.APK_NAME, info_name=installer.INFO_NAME)
            elif prev and prev.get("version") == version:
                names.update(apk_name=dist.PREV_APK, info_name=dist.PREV_INFO)
            else:
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_version_unknown",
                                         translation_placeholders={"version": version, "available": ", ".join(dict.fromkeys(
                                             v for v in (self.latest_version, (self._stable or {}).get("version"),
                                                         (prev or {}).get("version")) if v))})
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
        target = version or self.latest_version
        self.dev["last_install"] = {"version": target, "adb": (result or {}).get("adb"),
                                    "time": dt_util.utcnow().isoformat(timespec="seconds")}
        self.hub._save()
        # Die App startet neu und meldet sich mit der neuen Version an (Zustand folgt über die Anmeldung)
        await self._async_read()
        # ab 3.2.3b2: bis dahin kurz „nicht verfügbar“ (s. available)
        self._restart_begin(target)



def app_version_key(v: str | None) -> tuple:
    """„2.27b4“ → ((2, 27), 1, 4); stabile Version („2.27“) steht über ihren Vorabversionen (a < b < rc < stabil)."""
    import re
    m = re.match(r"^\s*v?(\d+(?:\.\d+)*)(?:[-.]?(a|alpha|b|beta|rc)\.?(\d*))?", v or "")
    if not m:
        return ((), -1, 0)
    nums = tuple(int(x) for x in m.group(1).split("."))
    nums = nums + (0,) * (3 - len(nums)) if len(nums) < 3 else nums
    rank = {"a": 0, "alpha": 0, "b": 1, "beta": 1, "rc": 2}.get(m.group(2) or "", 3)
    return (nums, rank, int(m.group(3) or 0))
