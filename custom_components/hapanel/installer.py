"""Installation und Update von HA Panel über den eigenen adb-Zugang (adb.py) zum Display (ab 0.18.0; stand-alone ab 0.38.0).

Ablauf:
1. APK (/config/hapanel/hapanel.apk mit hapanel.json) per adb installieren; steht in hapanel.json eine sha256, muss sie
   zur APK passen
2. Rechte als Startbildschirm (START_RIGHTS)
3. Schlüssel und Zugang (Refresh-Token) als Einmal-Einrichtung vormerken: Die Gerätekennung der App (ANDROID_ID) ist
   seit Android 8 je App verschieden und per adb-Shell nicht lesbar; die Integration ordnet Schlüssel und Zugang bei der
   ersten Anmeldung mit diesem Schlüssel zu (devices.DeviceHub.add_setup / authorize, gilt 1 Stunde)
4. App per adb einrichten: URL, Dashboard, Refresh-Token, Client-ID, Schlüssel
Nur „update“: nur Schritt 1 und 2; Zugang, Schlüssel und Einstellungen bleiben. HA Panel schaltet adb selbst (HP-047).
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import hashlib
import json
import logging
from pathlib import Path
import shlex
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.network import NoURLAvailableError, get_url

from . import adb as adb_mod, android_sleep, login
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

APK_DIR = "hapanel"
APK_NAME = "hapanel.apk"
INFO_NAME = "hapanel.json"
PANEL_PACKAGE = "io.github.chochb.hapanel"
STARGATE_PACKAGE = "cloud.shelly.stargate"
# ab 3.2.6 (Int#71): nach einem Update die Oberfläche starten
# (ohne Extras: beendet auch einen liegen gebliebenen Stargate-Modus)
RELAUNCH_CMD = f"am start -n {PANEL_PACKAGE}/.MainActivity"
JAILBREAK_LAUNCHER = "l.l"  # Launcher des Jailbreaks; meldet sich auch als Startbildschirm


def apk_path(hass: HomeAssistant, name: str = APK_NAME) -> Path:
    return Path(hass.config.path(APK_DIR, name))


def _read_info(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and data.get("version") else None


async def async_apk_info(hass: HomeAssistant, name: str = INFO_NAME) -> dict[str, Any] | None:
    """Angaben zur bereitgestellten APK (hapanel.json vom Build: version, version_code, sha256) oder None."""
    path = Path(hass.config.path(APK_DIR, name))
    return await hass.async_add_executor_job(_read_info, path)


class _OwnAdb:
    """Eigener adb-Zugang (adb.py)."""

    def __init__(self, hass: HomeAssistant, host: str) -> None:
        self.hass, self.host = hass, host

    async def async_shell(self, cmd: str) -> str:
        return await adb_mod.async_shell(self.hass, self.host, cmd)

    async def async_install_apk(self, apk: bytes, progress: Any = None) -> None:
        await adb_mod.async_install_apk(self.hass, self.host, apk, progress)


@asynccontextmanager
async def adb_open(hass: HomeAssistant, dev_id: str | None, host: str | None) -> AsyncIterator[None]:
    """adb für die Dauer einer Installation offen halten (ab 0.32.0, HP-047).

    Solange gilt der Sollwert nicht; lauscht der adb-Port (Vorgabe 5555) nicht, schaltet die Integration adb über die App ein und wartet
    bis zu 120 s. Danach gilt wieder der Sollwert.
    """
    from .devices import get_hub

    hub = get_hub(hass)
    if not dev_id or not host or not hub.adb_via(dev_id):
        yield
        return
    hub.adb_hold.add(dev_id)
    try:
        if not await adb_mod.async_port_open(host) and await hub.async_apply_adb(dev_id, True):
            for _ in range(24):
                if await adb_mod.async_port_open(host):
                    break
                await asyncio.sleep(5)
        yield
    finally:
        hub.adb_hold.discard(dev_id)
        hub._adb_sent.pop(dev_id, None)
        hass.async_create_task(hub.async_adb_refresh(dev_id))


AUTH_WAIT = 60.0  # s, Warten auf „USB-Debugging zulassen?“ am Display


async def async_channel(hass: HomeAssistant, host: str | None, title: str) -> Any:
    """Eigener adb-Zugang (ab 0.31.0, HP-037); ohne Freigabe am Display Hinweis als Reparatur und Fehler."""
    state = await adb_mod.async_check(hass, host) if host else "unreachable"
    issue_id = f"adb_unauthorized_{host}"
    if state == "ok":
        ir.async_delete_issue(hass, DOMAIN, issue_id)
        return _OwnAdb(hass, host)
    if state == "unauthorized":
        # Freigabe-Abfrage steht jetzt am Display: Hinweis als Reparatur
        ir.async_create_issue(hass, DOMAIN, issue_id, is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
                              translation_key="adb_unauthorized", translation_placeholders={"display": str(title), "host": str(host or "?")})
        # ab 3.2.9a16: bis zu 60 s auf „Zulassen“ am Display warten, statt sofort abzubrechen
        _LOGGER.warning("%s (%s): wartet auf „USB-Debugging zulassen?“ am Display (bis %d s)", title, host, int(AUTH_WAIT))
        state = await adb_mod.async_check(hass, host, auth_timeout=AUTH_WAIT)
        if state == "ok":
            ir.async_delete_issue(hass, DOMAIN, issue_id)
            return _OwnAdb(hass, host)
    raise ServiceValidationError(translation_domain=DOMAIN, translation_key=f"install_adb_{state}",
                                 translation_placeholders={"display": str(title), "host": str(host or "?")})


# Rechte für den eigenen Start (App ab 1.39, Autostart.kt). Jeder Schritt einzeln und ohne Abbruch bei Fehlern:
# - Startbildschirm (ab 0.28.0): HA Panel als HOME-Activity.
# - „Über anderen Apps einblenden“: ab Android 10 Voraussetzung, damit sich HA Panel aus dem Hintergrund nach vorn holt.
# - Ausnahme von der Energiesparsteuerung (Doze).
# - Unisoc-Displays (X2, Android 8.1): Herstellersperre „autolaunch“ in /data/system/appPowerSaveConfig.xml verwirft die
#   Startmeldung; Eintrag auf autolaunch/secondarylaunch="2". Nur wenn die Datei existiert und su geht;
#   per cat statt sed -i, damit Besitzer und SELinux-Kontext bleiben. Wirkt ab dem nächsten Neustart.
_APSC = (
    r'F=/data/system/appPowerSaveConfig.xml; [ -f "$F" ] || exit 0; P=' + PANEL_PACKAGE + r'; T=/data/local/tmp/hapanel-apsc.tmp; '
    r'if grep -q "\"$P\"" "$F"; then '
    r'sed "/\"$P\"/s/autolaunch=\"[0-9]\" secondarylaunch=\"[0-9]\"/autolaunch=\"2\" secondarylaunch=\"2\"/" "$F" > "$T"; '
    r'else sed "s#</app_powersave_config>#<package name=\"$P\" optimize=\"0\" alarm=\"0\" wakelock=\"0\" network=\"0\" '
    r'autolaunch=\"2\" secondarylaunch=\"2\" lockscreencleanup=\"0\" consumertype=\"0\" />\n</app_powersave_config>#" "$F" > "$T"; fi '
    r'&& [ -s "$T" ] && cat "$T" > "$F"; rm -f "$T"'
)
START_RIGHTS: tuple[str, ...] = (
    # ab 0.28.0 (HP-038, Entscheidung 22.11.2026): HA Panel ist Startbildschirm (App ab 1.51
    # meldet sich als HOME an; ältere Apps: Befehl schlägt fehl, wird übergangen). Rückfall: Jailbreak-Launcher l.l bleibt.
    f"cmd package set-home-activity {PANEL_PACKAGE}/.MainActivity",
    # ab 0.53.1 (HP-088): Jailbreak-Launcher l.l abschalten (nicht entfernen); Rückfall ist jetzt Shelly Stargate
    f"pm disable-user --user 0 {JAILBREAK_LAUNCHER}",
    # ab 0.53.3 (HP-088): Shelly Stargate beenden – läuft sie noch (nach Umschalten), holt sie sich nach einem Update vor
    f"am force-stop {STARGATE_PACKAGE}",
    # ab 0.56.2: Stargate-Modus der App beenden (App ab 2.11). Blieb er nach Umschalten + Gerät löschen/neu einrichten
    # stehen, startete die App nach einem Neustart nicht und Stargate blieb vorn (X2i 29.11.2026)
    f"am broadcast -n {PANEL_PACKAGE}/.AutostartReceiver -a io.github.chochb.hapanel.STARGATE --ez on false",
    f"appops set {PANEL_PACKAGE} SYSTEM_ALERT_WINDOW allow",
    # ab 2.0.1 (#15): Shelly Stargate (device owner, can't be stopped on Android 11 X1/X1i) draws its back arrow and
    # logo over every app. Take away its overlay permission; it keeps running in the background. Reset to default when
    # switching back to Stargate or uninstalling. No Stargate (tablets): command fails and is skipped.
    f"appops set {STARGATE_PACKAGE} SYSTEM_ALERT_WINDOW ignore",
    # ab 0.32.0 (HP-047): App darf adb schalten (Settings.Global adb_enabled); App ab 1.54 fordert das Recht an
    f"pm grant {PANEL_PACKAGE} android.permission.WRITE_SECURE_SETTINGS",
    # ab 0.45.0 (HP-083): BLE-Suche (Standort) für das Thermostat
    f"pm grant {PANEL_PACKAGE} android.permission.ACCESS_FINE_LOCATION",
    # ab 0.46.0 (HP-085): Mikrofon für den Sprachassistenten (App ab 1.94)
    f"pm grant {PANEL_PACKAGE} android.permission.RECORD_AUDIO",
    # ab 2.1.0: camera for motion detection (App ab 2.37b1). Only the permission; the camera stays off until the
    # switch „Camera motion“ is turned on. Devices without a camera: harmless.
    f"pm grant {PANEL_PACKAGE} android.permission.CAMERA",
    f"dumpsys deviceidle whitelist +{PANEL_PACKAGE}",
    f"su 0 sh -c {shlex.quote(_APSC)}",
    # ab 0.35.0 (HP-038): Netzwerk-adb bleibt über Neustart auf 5555 (setzt sonst niemand; geht ohne
    # root, Befund XL 22.11.2026). Ob adb lauscht, schaltet weiter adb_enabled (HP-047).
    "setprop persist.adb.tcp.port 5555",
)


# ab 1.1.0: Sonoff NSPanel Pro 86 and 120 Gen1 (both board name px30_evb, App 2.32 profile „NSPanelPro“). The backlight node is root-only,
# so the app controls brightness and off via system settings (WRITE_SETTINGS); automatic brightness of Android off.
# NSPanel Pro Tools (third-party app, if installed) also controls screen and proximity and would fight HA Panel:
# disabled, not removed (re-enable: pm enable com.seaky.nspanelpro.tools).
# ab 2.2.3: 86 Gen2 (Build.MODEL PX30_Android11, backlight root-only as well, hardware report #15)
NSPANEL_MODELS = frozenset({"px30_evb", "PX30_Android11"})
# ab 2.4.1: relays of the 86 Gen2 (HA-Panel#15): driver st_relay, nodes root-only (rw-r--r--) and reset on every boot →
# made writable for the app here and again whenever the display connects (devices.async_nspanel_relays). Gen1: no nodes,
# the command fails and is skipped.
NSPANEL_RELAY_NODES = ("/sys/class/st_relay/relay1", "/sys/class/st_relay/relay2")
NSPANEL_RELAY_CMD = "chmod 666 " + " ".join(NSPANEL_RELAY_NODES)
# ab 2.4.6b2 (Int#32) / 3.1.4b8: Android's own sleep off – once, previous values saved and restored (android_sleep.py)
NSPANEL_ADMIN = f"{PANEL_PACKAGE}/{PANEL_PACKAGE}.AdminReceiver"
NSPANEL_ADMIN_CMD = f"dpm set-active-admin --user 0 {NSPANEL_ADMIN}"
# the app gives the admin up itself (dpm remove-active-admin only works for test apps); harmless without admin/older apps
ADMIN_OFF_CMD = f"am broadcast -a {PANEL_PACKAGE}.ADMIN_OFF -n {PANEL_PACKAGE}/{PANEL_PACKAGE}.AutostartReceiver; sleep 1"
NSPANEL_RIGHTS: tuple[str, ...] = (
    f"appops set {PANEL_PACKAGE} WRITE_SETTINGS allow",
    NSPANEL_RELAY_CMD,
    "settings put system screen_brightness_mode 0",
    "pm disable-user --user 0 com.seaky.nspanelpro.tools",
    # ab 2.4.3b2 (HA-Panel#15): device admin with only "force-lock" – the app turns the screen off at once (lockNow)
    # instead of Android's 10 s minimum timeout after a touch; removed again before uninstalling (switchover)
    NSPANEL_ADMIN_CMD,
)


async def _async_device_rights(adb: Any) -> tuple[str, ...]:
    """Extra rights per device profile (ab 1.1.0)."""
    try:
        model = (await adb.async_shell("getprop ro.product.model") or "").strip()
    except Exception:  # noqa: BLE001
        return ()
    return NSPANEL_RIGHTS if model in NSPANEL_MODELS else ()


async def _async_android_sleep_off(adb: Any, host: str) -> None:
    """Install: keep Android's sleep values for the device entry (android_sleep.py). NSPanel Pro: off right away
    (ab 2.4.1b6, HA-Panel#15) – once Android has turned the screen off, a Gen1 does not wake on touch; the Shelly
    displays get it with the first connect."""
    try:
        vals = android_sleep.parse(await adb.async_shell(android_sleep.CHECK_CMD))
        android_sleep.remember(host, vals)
        if vals is not None and not android_sleep.is_off(vals) and await _async_device_rights(adb):
            await adb.async_shell(android_sleep.OFF_CMD)
    except Exception:  # noqa: BLE001 – optional, like the other rights
        _LOGGER.debug("Android sleep on %s not changed", host, exc_info=True)


def _port_rights(host: str | None) -> tuple[str, ...]:
    """ab 3.1.8b3: Netz-adb bleibt auf dem Port des Displays (eingestellt, z. B. 5556 neben Glassworks; Vorgabe 5555)."""
    port = adb_mod.port_for(host)
    return tuple(f"setprop persist.adb.tcp.port {port}" if c == START_RIGHTS[-1] else c for c in START_RIGHTS)


async def _async_start_rights(adb: Any) -> None:
    for cmd in _port_rights(getattr(adb, "host", None)) + await _async_device_rights(adb):
        try:
            await adb.async_shell(cmd)
        except Exception:  # noqa: BLE001 – Rechte sind Zusatz; Fehler einzeln übergehen
            _LOGGER.debug("Startrecht nicht gesetzt: %s", cmd.split(" ")[0], exc_info=True)


async def _async_abi_apk(hass: HomeAssistant, adb: Any, info: dict[str, Any], subdir: str = "") -> bytes | None:
    from . import dist

    digests = dist.abis(info)
    if not digests:
        return None
    try:
        abi = (await adb.async_shell("getprop ro.product.cpu.abi") or "").strip()
    except Exception:  # noqa: BLE001
        return None
    if abi not in digests:
        return None
    path = apk_path(hass, f"{subdir}/{dist.abi_apk(abi)}" if subdir else dist.abi_apk(abi))
    data = await hass.async_add_executor_job(lambda: path.read_bytes() if path.is_file() else None)
    if not data or hashlib.sha256(data).hexdigest() != digests[abi]:
        return None
    _LOGGER.debug("APK für %s: %s (%d MB)", abi, path.name, len(data) // 1_000_000)
    return data


async def _async_installed_version(adb: Any) -> str | None:
    """versionName der installierten App laut Paketverwaltung (None, wenn nicht lesbar)."""
    try:
        out = await adb.async_shell(f"dumpsys package {PANEL_PACKAGE} | grep -m1 versionName=")
    except Exception:  # noqa: BLE001
        return None
    return out.split("versionName=", 1)[1].split()[0].strip() if "versionName=" in out else None


async def async_install(hass: HomeAssistant, host: str, dashboard: str | None, update_only: bool = False,
                        apk_name: str = APK_NAME, info_name: str = INFO_NAME, title: str | None = None,
                        progress: Any = None) -> dict[str, Any]:
    """Installieren bzw. nur aktualisieren; host = IP des Displays."""
    from .devices import get_hub

    title = title or host
    adb = await async_channel(hass, host, title or "?")
    if not update_only and apk_name == APK_NAME and info_name == INFO_NAME:
        # ab 3.0.0b3: Ersteinrichtung im Kanal der übrigen Displays (Beta, wenn neuer als stabil bereitgestellt)
        from . import dist  # noqa: PLC0415

        hub_ = get_hub(hass)
        known = next((k for k, d in hub_.devices.items() if (d.get("network") or {}).get("ip") == host), None)
        want = (hub_.devices.get(known) or {}).get("update_channel") if known else dist.default_channel(hub_.devices)
        if want == "beta":
            stable_info = await async_apk_info(hass, INFO_NAME)
            beta_info = await async_apk_info(hass, dist.channel_names("beta")[1])
            if dist.pick(stable_info, beta_info, "beta")[1] == "beta":
                apk_name, info_name = dist.channel_names("beta")
    path = apk_path(hass, apk_name)
    apk = await hass.async_add_executor_job(lambda: path.read_bytes() if path.is_file() else None)
    if not apk:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_no_apk", translation_placeholders={"path": str(path)})
    # passt die APK nicht zur Versionsdatei (halb kopiert, vertauscht), nicht installieren
    info = await async_apk_info(hass, info_name)
    if info and info.get("sha256") and hashlib.sha256(apk).hexdigest() != str(info["sha256"]).lower():
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_apk_mismatch")
    # ab 0.56.4: kleinere APK für die Architektur des Displays (X2: nur 32 bit), wenn bereitgestellt und unverändert
    # ab 0.57.0 auch im Beta-Ordner (beta/hapanel.apk); Vorversion hapanel-prev.apk bleibt universell
    if apk_name.rsplit("/", 1)[-1] == APK_NAME and info:
        apk = await _async_abi_apk(hass, adb, info, apk_name.rpartition("/")[0]) or apk
    try:
        await adb.async_install_apk(apk, progress)
    except Exception as err:  # noqa: BLE001 – Fehlertext von adb weitergeben
        # ab 0.43.1: ist die Zielversion trotz Fehler schon installiert, gilt die Installation als erfolgt
        if info and info.get("version") and await _async_installed_version(adb) == str(info["version"]):
            _LOGGER.warning("Installation auf %s meldete %s, Version %s ist aber installiert", host, err, info["version"])
        elif await adb_mod.async_check(hass, host) == "unauthorized":
            # ab 3.2.3b1 (Int#65): Freigabe „USB-Debugging zulassen?“ fehlt (z. B. nach Firmware-Update vergessen) –
            # klarer Hinweis statt des rohen adb-Fehlers
            await async_channel(hass, host, title or "?")
        else:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_failed",
                                     translation_placeholders={"error": str(err) or type(err).__name__}) from err
    await _async_start_rights(adb)
    if not update_only:
        await _async_android_sleep_off(adb, host)
    channel = "own"
    _LOGGER.info("HA Panel auf %s installiert über den eigenen adb-Zugang", host)
    if update_only:
        # ab 3.2.6 (Int#71): App nach dem Update selbst starten. Bisher nur über die App-eigene Meldung
        # MY_PACKAGE_REPLACED; am X2 kam die nicht an bzw. startete nichts – Android-Einstellungen blieben vorn.
        # START_RIGHTS haben HA Panel eben als Startbildschirm gesetzt und den Stargate-Modus beendet.
        try:
            await adb.async_shell(RELAUNCH_CMD)
        except Exception:  # noqa: BLE001 – die App startet sich in der Regel auch selbst
            _LOGGER.debug("App-Start nach Update auf %s fehlgeschlagen", host, exc_info=True)
        return {"installed": True, "updated_only": True, "adb": channel}

    hub = get_hub(hass)
    await hub.async_load()
    url_path = dashboard or ""
    if not url_path:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_no_dashboard")
    try:
        base = get_url(hass, allow_external=False, allow_cloud=False, prefer_external=False)
    except NoURLAvailableError as err:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="install_no_url") from err

    refresh, token_id = await login.async_issue_new(hass, title)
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

    onboard.mark_installed(host)
    onboard.async_sync(hass)
    return {"installed": True, "dashboard": url_path, "url": base, "adb": channel}
