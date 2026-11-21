"""Installation und Update von HA Panel huckepack über die Shelly-Elevate-Integration (ab 0.18.0).

Nutzt den adb-Zugang, den shellyelevateintegration je Display hält (entry.runtime_data.adb, AdbManager) – intern, keine
offizielle Schnittstelle (geplant: PR „install_apk“ upstream). Ablauf:
1. APK (vorerst /config/hapanel/hapanel.apk mit hapanel.json, später GitHub-Release) per adb installieren;
   steht in hapanel.json eine sha256, muss sie zur APK passen
2. ShellyElevate einstellen: Anzeigemodul „app“ mit HA Panel, Lite-Modus aus (offizielle Aktion set_settings)
3. Schlüssel und Zugang (Refresh-Token) als Einmal-Einrichtung vormerken: Die Gerätekennung der App (ANDROID_ID) ist
   seit Android 8 je App verschieden und per adb-Shell nicht lesbar; die Integration ordnet Schlüssel und Zugang bei der
   ersten Anmeldung mit diesem Schlüssel zu (devices.DeviceHub.add_setup / authorize, gilt 1 Stunde)
4. App per adb einrichten: URL, Dashboard, Refresh-Token, Client-ID, Schlüssel
Nur „update“: nur Schritt 1; Zugang, Schlüssel und Einstellungen bleiben.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shlex
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.network import NoURLAvailableError, get_url

from . import login
from .const import DOMAIN
from .elevate import ELEVATE_DOMAIN, PANEL_PACKAGE

APK_DIR = "hapanel"
APK_NAME = "hapanel.apk"
INFO_NAME = "hapanel.json"


def apk_path(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(APK_DIR, APK_NAME))


def _read_info(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and data.get("version") else None


async def async_apk_info(hass: HomeAssistant) -> dict[str, Any] | None:
    """Angaben zur bereitgestellten APK (hapanel.json vom Build: version, version_code, sha256) oder None."""
    path = Path(hass.config.path(APK_DIR, INFO_NAME))
    return await hass.async_add_executor_job(_read_info, path)


def _elevate(hass: HomeAssistant, device_id: str) -> tuple[Any, Any]:
    """(ShellyElevate-Eintrag, adb) zu einem Gerät der Shelly-Elevate-Integration."""
    device = dr.async_get(hass).async_get(device_id)
    entry = None
    if device is not None:
        # ab HA 2026.8: genau ein Eintrag je Gerät (config_entry_id); davor die Menge config_entries
        ids = [getattr(device, "config_entry_id", None)]
        if not ids[0]:
            ids = list(getattr(device, "config_entries", None) or [])
        for eid in ids:
            e = hass.config_entries.async_get_entry(eid) if eid else None
            if e is not None and e.domain == ELEVATE_DOMAIN:
                entry = e
                break
    if entry is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_not_elevate")
    adb = getattr(getattr(entry, "runtime_data", None), "adb", None)
    if adb is None or not hasattr(adb, "async_install_apk"):
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_no_adb", translation_placeholders={"display": entry.title})
    return entry, adb


async def async_install(hass: HomeAssistant, device_id: str, dashboard: str | None, update_only: bool = False) -> dict[str, Any]:
    from .devices import get_hub

    entry, adb = _elevate(hass, device_id)
    path = apk_path(hass)
    apk = await hass.async_add_executor_job(lambda: path.read_bytes() if path.is_file() else None)
    if not apk:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_no_apk", translation_placeholders={"path": str(path)})
    # passt die APK nicht zur Versionsdatei (halb kopiert, vertauscht), nicht installieren
    info = await async_apk_info(hass)
    if info and info.get("sha256") and hashlib.sha256(apk).hexdigest() != str(info["sha256"]).lower():
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_apk_mismatch")
    try:
        await adb.async_install_apk(apk)
    except Exception as err:  # noqa: BLE001 – Fehlertext der fremden Integration weitergeben
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_failed", translation_placeholders={"error": str(err) or type(err).__name__}) from err
    if update_only:
        return {"installed": True, "updated_only": True}

    hub = get_hub(hass)
    await hub.async_load()
    url_path = dashboard or ""
    if not url_path:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_no_dashboard")
    try:
        base = get_url(hass, allow_external=False, allow_cloud=False, prefer_external=False)
    except NoURLAvailableError as err:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_no_url") from err

    await hass.services.async_call(
        ELEVATE_DOMAIN, "set_settings",
        {"device_id": [device_id], "settings": {"displayModule": "app", "app.package": PANEL_PACKAGE, "app.keepInFront": True, "liteMode": False}},
        blocking=True,
    )
    refresh, token_id = await login.async_issue_new(hass, entry.title)
    key = hub.add_setup(token_id, url_path)
    cmd = " ".join([
        f"am start -n {PANEL_PACKAGE}/.MainActivity",
        "--es url", shlex.quote(base),
        "--es dashboard", shlex.quote(url_path),
        "--es refresh_token", shlex.quote(refresh),
        "--es client_id", shlex.quote(login.CLIENT_ID),
        "--es key", shlex.quote(key),
    ])
    await adb.async_shell(cmd)
    # Meldung „HA Panel einrichten“ ruht, bis sich die App anmeldet (onboard.py)
    from . import onboard

    onboard.mark_installed(entry.entry_id)
    onboard.async_sync(hass)
    return {"installed": True, "dashboard": url_path, "url": base}
