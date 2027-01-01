"""Umschalten zwischen HA Panel und der Shelly-App Stargate, Deinstallation, Werkseinstellung (ab 0.53.0, HP-088 Teil B).

Nicht parallel: Es läuft immer eine App als Startbildschirm.
- Zu Stargate: adb bleibt an (sonst käme man nicht zurück), Startbildschirm Stargate, HA Panel ruht im Stargate-Modus
  (App ab 2.11: startet nichts, schaltet nach Neustarts adb wieder ein; bleibt installiert), HA-Panel-Gerät in HA deaktiviert, Shelly-Eintrag aktiviert, übernommene
  Entitäts-IDs (migrate.py, Feld „id_swap“) gehen an die Shelly-Entitäten zurück. Reparatur „läuft mit Shelly Stargate“
  nennt Automationen usw., die HA-Panel-Entitäten ohne Shelly-Gegenstück nutzen.
- Zu HA Panel: umgekehrt.
- Deinstallieren: wie zu Stargate, dazu App entfernen und das Display aus HA Panel löschen.
- Werkseinstellung: deinstallieren, dann Shelly-RPC Shelly.FactoryReset an Stargate (Display verliert WLAN usw.).
"""

from __future__ import annotations

import asyncio
import logging
import shlex
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import android_sleep, installer, migrate, stargate_ui
from .const import DOMAIN, is_shelly
from .ha_compat import display_device

_LOGGER = logging.getLogger(__name__)

STARGATE = "cloud.shelly.stargate"
STARGATE_HOME = f"{STARGATE}/.activities.SplashActivity"
PANEL = installer.PANEL_PACKAGE
PANEL_HOME = f"{PANEL}/.MainActivity"
STARGATE_ACTION = "io.github.chochb.hapanel.STARGATE"
ISSUE_PREFIX = "stargate_"
# ab 2.2.3b2 (HA-Panel#15): back to the original interface also on other devices – Sonoff NSPanel Pro (eWeLink
# launcher) and Android tablets (Android launcher, then the HA Companion app if installed)
EWELINK = "com.eWeLinkControlPanel"
COMPANION = ("io.homeassistant.companion.android", "io.homeassistant.companion.android.minimal")
ORIGINAL_NAMES = {"stargate": "Shelly Stargate", "ewelink": "eWeLink", "companion": "HA Companion"}


def original_kind(dev: dict[str, Any]) -> str:
    """Original interface of the display: stargate (Shelly), ewelink (Sonoff NSPanel Pro) or companion (tablets)."""
    from .const import MODEL_VENDORS  # noqa: PLC0415

    if is_shelly(dev):
        return "stargate"
    return "ewelink" if MODEL_VENDORS.get(str(dev.get("model") or "")) == "Sonoff" else "companion"


def pick_home(lines: list[str], kind: str, stored: str | None = None) -> str | None:
    """Home activity to switch to, from `cmd package query-activities --brief` lines (pkg/activity)."""
    homes = [x.strip() for x in lines if "/" in x and not x.strip().startswith(PANEL + "/")]
    homes = [h for h in homes if not h.startswith("com.android.settings/")]  # FallbackHome, no real launcher
    if stored and stored in homes:
        return stored
    if kind == "ewelink":
        return next((h for h in homes if h.startswith(EWELINK + "/")), None)
    return homes[0] if homes else None


def _ctx(hass: HomeAssistant, dev_id: str) -> tuple[Any, dict[str, Any], str, str]:
    from .devices import display_name, get_hub

    hub = get_hub(hass)
    dev = hub.devices.get(dev_id)
    if dev is None:
        raise HomeAssistantError(f"Display {dev_id} unbekannt")
    host = (dev.get("network") or {}).get("ip")
    if not host:
        raise HomeAssistantError("IP des Displays unbekannt")
    return hub, dev, host, display_name(hass, dev_id, dev)


async def _shell(hass: HomeAssistant, host: str, title: str, cmds: list[str]) -> Any:
    """Befehle nacheinander; ab 0.53.7 bricht ein einzelner Fehler (z. B. Zeitüberschreitung nach „pm uninstall“) nicht
    den ganzen Ablauf ab – nur ein fehlender adb-Zugang. Liefert den Kanal für Nachprüfungen."""
    ch = await installer.async_channel(hass, host, title)
    for cmd in cmds:
        try:
            out = await ch.async_shell(cmd)
            _LOGGER.debug("%s: %s → %s", title, cmd, (out or "").strip()[:200])
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("%s: %s fehlgeschlagen: %s", title, cmd, err)
    return ch


async def _step(what: str, coro: Any) -> None:
    """HA-seitiger Schritt; Fehler protokollieren, Ablauf fortsetzen (ab 0.53.7)."""
    try:
        res = coro()
        if asyncio.iscoroutine(res):
            await res
    except Exception:  # noqa: BLE001
        _LOGGER.exception("Umschalten: %s fehlgeschlagen", what)


def _swap(hass: HomeAssistant, dev: dict[str, Any], to_shelly: bool) -> None:
    """Übernommene Entitäts-IDs tauschen: to_shelly → Shelly-Entitäten bekommen ihre IDs zurück, sonst HA Panel."""
    reg = er.async_get(hass)
    for old, panel_orig, shelly_new in dev.get("id_swap") or []:
        if to_shelly and reg.async_get(old) and reg.async_get(old).platform == DOMAIN and not reg.async_get(panel_orig):
            reg.async_update_entity(old, new_entity_id=panel_orig)
            if reg.async_get(shelly_new) and not reg.async_get(old):
                reg.async_update_entity(shelly_new, new_entity_id=old)
        elif not to_shelly and reg.async_get(panel_orig) and not reg.async_get(shelly_new):
            if reg.async_get(old):
                reg.async_update_entity(old, new_entity_id=shelly_new)
            if not reg.async_get(old):
                reg.async_update_entity(panel_orig, new_entity_id=old)


async def _shelly_entry(hass: HomeAssistant, dev: dict[str, Any], enable: bool) -> None:
    from homeassistant.config_entries import ConfigEntryDisabler

    pair = migrate.shelly_counterpart(hass, dev.get("network") or {})
    if pair is None:
        return
    entry = pair[0]
    if enable and entry.disabled_by:
        await hass.config_entries.async_set_disabled_by(entry.entry_id, None)
    elif not enable and not entry.disabled_by:
        await hass.config_entries.async_set_disabled_by(entry.entry_id, ConfigEntryDisabler.USER)


def _panel_device(hass: HomeAssistant, dev_id: str) -> dr.DeviceEntry | None:
    return display_device(hass, dev_id)


def _issue(hass: HomeAssistant, dev_id: str, title: str) -> None:
    """Hinweis: läuft mit Stargate; Nutzer von HA-Panel-Entitäten ohne Shelly-Gegenstück."""
    device = _panel_device(hass, dev_id)
    reg = er.async_get(hass)
    swapped = set()
    from .devices import get_hub

    for old, panel_orig, _ in (get_hub(hass).devices.get(dev_id) or {}).get("id_swap") or []:
        swapped |= {old, panel_orig}
    ids = [e.entity_id for e in er.async_entries_for_device(reg, device.id, include_disabled_entities=True)
           if e.entity_id not in swapped] if device else []
    users = migrate.consumers(hass, ids)
    ir.async_create_issue(
        hass, DOMAIN, f"{ISSUE_PREFIX}{dev_id}", is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.WARNING,
        translation_key="stargate_active",
        translation_placeholders={"display": title, "users": "\n".join(f"- {u}" for u in users) or "- (keine)"},
    )


async def _async_to_original(hass: HomeAssistant, dev_id: str) -> None:
    """ab 2.2.3b2: non-Shelly devices – original launcher as home, HA Panel rests (same app mode as with Stargate)."""
    hub, dev, host, title = _ctx(hass, dev_id)
    kind = original_kind(dev)
    async with installer.adb_open(hass, dev_id, host):
        ch = await installer.async_channel(hass, host, title)
        out = await ch.async_shell("cmd package query-activities --brief -a android.intent.action.MAIN "
                                   "-c android.intent.category.HOME") or ""
        home = pick_home(out.replace("\r", "").splitlines(), kind, dev.get("original_home"))
        if not home:
            raise HomeAssistantError(f"No other home screen found on {title}")
        start = f"am start -n {home}"
        if kind == "companion":
            pkgs = (await ch.async_shell("pm list packages io.homeassistant.companion.android") or "").replace("\r", "")
            app = next((p for p in COMPANION if f"package:{p}\n" in pkgs + "\n"), None)
            if app:
                start = f"monkey -p {app} -c android.intent.category.LAUNCHER 1"
        await _shell(hass, host, title, [
            "settings put global adb_enabled 1",
            # ab 3.1.4b8: Android's sleep values as before HA Panel (android_sleep.py)
            *android_sleep.restore_cmds(dev),
            f"pm enable {home.split('/')[0]}",
            f"cmd package set-home-activity {home}",
            # ab 2.4.1b1: the app (2.48b2) keeps the original home and hands a HOME start over to it (HA-Panel#15)
            f"am broadcast -n {PANEL}/.AutostartReceiver -a {STARGATE_ACTION} --ez on true --es home {shlex.quote(home)}",
            f"am start -n {home}",
            start,
        ])
    dev["app"] = "stargate"
    dev["original_home"] = home
    android_sleep.forget(dev)
    hub._save()  # noqa: SLF001


async def async_to_stargate(hass: HomeAssistant, dev_id: str) -> None:
    hub, dev, host, title = _ctx(hass, dev_id)
    if not is_shelly(dev):
        await _async_to_original(hass, dev_id)
        return
    # ab 3.0.1b5: Stargate's own display automation back as it was before HA Panel
    await stargate_ui.async_restore(hass, host, dev)
    async with installer.adb_open(hass, dev_id, host):
        await _shell(hass, host, title, [
            "settings put global adb_enabled 1",
            *android_sleep.restore_cmds(dev),   # ab 3.1.4b8: Android's sleep values as before HA Panel
            f"cmd package set-home-activity {STARGATE_HOME}",
            f"pm enable {STARGATE}",
            f"appops set {STARGATE} SYSTEM_ALERT_WINDOW default",
            f"pm disable-user --user 0 {installer.JAILBREAK_LAUNCHER}",
            f"pm enable {PANEL}",
            # ab 0.53.2: HA Panel ruht im Stargate-Modus (App ab 2.11) statt deaktiviert zu sein: nach einem Neustart
            # schaltet sie adb wieder ein (Shelly-Firmware lässt es sonst aus, Zurückschalten wäre unmöglich)
            f"am broadcast -n {PANEL}/.AutostartReceiver -a {STARGATE_ACTION} --ez on true",
            f"am start -n {STARGATE_HOME}",
        ])
    dev["app"] = "stargate"
    android_sleep.forget(dev)
    hub._save()  # noqa: SLF001
    _swap(hass, dev, to_shelly=True)
    await _shelly_entry(hass, dev, enable=True)
    if (device := _panel_device(hass, dev_id)) is not None and not device.disabled_by:
        dr.async_get(hass).async_update_device(device.id, disabled_by=dr.DeviceEntryDisabler.USER)
    _issue(hass, dev_id, title)


async def async_to_hapanel(hass: HomeAssistant, dev_id: str) -> None:
    hub, dev, host, title = _ctx(hass, dev_id)
    await _shell(hass, host, title, [
        f"pm enable {PANEL}",
        f"am broadcast -n {PANEL}/.AutostartReceiver -a {STARGATE_ACTION} --ez on false",
        f"pm disable-user --user 0 {installer.JAILBREAK_LAUNCHER}",
        f"cmd package set-home-activity {PANEL_HOME}",
        f"am force-stop {STARGATE}",
        f"appops set {STARGATE} SYSTEM_ALERT_WINDOW ignore",
        f"am start -n {PANEL_HOME}",
    ])
    dev["app"] = "hapanel"
    try:
        await stargate_ui.async_quiet(hass, host, dev)
    except Exception as err:  # noqa: BLE001 – retried when the app connects
        _LOGGER.debug("Stargate display settings of %s not changed: %s", title, err)
    hub._save()  # noqa: SLF001
    hub.android_sleep_off_later(dev_id)   # ab 3.1.4b8: saves Android's sleep values, then off
    await _shelly_entry(hass, dev, enable=False)
    if (device := _panel_device(hass, dev_id)) is not None and device.disabled_by:
        dr.async_get(hass).async_update_device(device.id, disabled_by=None)
    _swap(hass, dev, to_shelly=False)
    ir.async_delete_issue(hass, DOMAIN, f"{ISSUE_PREFIX}{dev_id}")


async def async_uninstall(hass: HomeAssistant, dev_id: str) -> None:
    hub, dev, host, title = _ctx(hass, dev_id)
    if is_shelly(dev):
        await stargate_ui.async_restore(hass, host, dev)
        cmds = [
            "settings put global adb_enabled 1",
            *android_sleep.restore_cmds(dev),   # ab 3.1.4b8: Android's sleep values as before HA Panel
            f"pm enable {STARGATE}",
            f"appops set {STARGATE} SYSTEM_ALERT_WINDOW default",
            f"pm disable-user --user 0 {installer.JAILBREAK_LAUNCHER}",
            f"cmd package set-home-activity {STARGATE_HOME}",
            installer.ADMIN_OFF_CMD,
            f"am force-stop {PANEL}",
            f"pm uninstall {PANEL}",
            f"am start -n {STARGATE_HOME}",
        ]
    else:
        # ab 1.4.0: no Stargate on Android tablets/NSPanel Pro – Android picks its own launcher again after uninstall
        # ab 2.4.3b2: an active device admin (NSPanel Pro) blocks the uninstall – the app gives it up first
        cmds = [*android_sleep.restore_cmds(dev), installer.ADMIN_OFF_CMD, f"am force-stop {PANEL}", f"pm uninstall {PANEL}"]
    async with installer.adb_open(hass, dev_id, host):
        await _shell(hass, host, title, cmds)
    ch = await installer.async_channel(hass, host, title)
    if PANEL in (await ch.async_shell(f"pm list packages {PANEL}") or ""):
        raise HomeAssistantError(f"HA Panel ist auf {title} noch installiert (pm uninstall fehlgeschlagen)")
    await async_forget(hass, dev_id)


async def async_forget(hass: HomeAssistant, dev_id: str, remove_device: bool = True) -> None:
    """Display aus HA Panel entfernen, ohne das Display anzufassen (ab 0.55.1 auch „Gerät löschen“ in HA).

    Einstellungen werden gesichert (kommen beim erneuten Einrichten zurück), Zugang widerrufen, Schlüssel verworfen,
    Entitäts-IDs an Shelly zurückgegeben und der Shelly-Eintrag wieder aktiviert.
    """
    from . import login
    from .devices import get_hub

    hub = get_hub(hass)
    dev = hub.devices.get(dev_id)
    if dev is None:
        return
    # Zuerst die Daten der Integration (sofort gespeichert), dann HA-Einträge – ein späterer Fehler lässt das Display
    # sonst halb entfernt zurück (0.53.6: Seitenleiste zeigte HA Panel, obwohl die App weg war)
    hub.archive_settings(dev)
    login.remove(hass, hub.logins.pop(dev_id, None))
    hub.devices.pop(dev_id, None)
    hub.keys.pop(dev_id, None)
    hub.online.pop(dev_id, None)
    hub.health.pop(dev_id, None)
    from . import health
    health.async_clear(hass, dev_id)
    # ab 3.3.3: Verbindungsverlauf und -Reparatur des Displays
    from . import connwatch

    if (watch := connwatch.get(hass)) is not None:
        watch.forget(dev_id)
    await hub.async_save_now()
    from homeassistant.helpers.dispatcher import async_dispatcher_send

    from .const import SIGNAL_NEW_DEVICE

    async_dispatcher_send(hass, SIGNAL_NEW_DEVICE, dev_id)  # Plattformen vergessen das Display (entity._sync)
    for domain, iid in list(ir.async_get(hass).issues):
        if domain == DOMAIN and iid.endswith(dev_id):
            ir.async_delete_issue(hass, DOMAIN, iid)
    await _step("IDs zurücktauschen", lambda: _swap(hass, dev, to_shelly=True))
    await _step("Shelly-Eintrag aktivieren", lambda: _shelly_entry(hass, dev, enable=True))
    if remove_device and (device := _panel_device(hass, dev_id)) is not None:
        await _step("Gerät entfernen", lambda: dr.async_get(hass).async_remove_device(device.id))


async def async_factory_reset(hass: HomeAssistant, dev_id: str) -> None:
    """Deinstallieren, dann Werkseinstellung über die Shelly-RPC von Stargate (wartet bis 90 s auf Stargate)."""
    _, dev, host, _ = _ctx(hass, dev_id)
    if not is_shelly(dev):
        raise HomeAssistantError("Factory reset is only available on Shelly Wall Displays")
    await async_uninstall(hass, dev_id)
    session = async_get_clientsession(hass)
    last: Exception | None = None
    for _ in range(18):
        try:
            async with session.post(f"http://{host}/rpc/Shelly.FactoryReset", json={}, timeout=5) as resp:
                if resp.status == 200:
                    return
                last = HomeAssistantError(f"HTTP {resp.status}")
        except Exception as err:  # noqa: BLE001 – Stargate startet noch
            last = err
        await asyncio.sleep(5)
    raise HomeAssistantError(f"Werkseinstellung nicht ausgelöst: {last}")


async def async_original_background(hass: HomeAssistant, dev_id: str) -> None:
    """ab 2.4.1b2 (HA-Panel#15): Sonoff NSPanel Pro in HA Panel mode – the eWeLink launcher also runs the panel's
    Zigbee/Matter and app connection, but Android doesn't start it after a boot because HA Panel is the home screen.
    Once per boot (ab 2.4.1b5): bring it to the front, then HA Panel again; eWeLink keeps running in the background."""
    hub, dev, host, title = _ctx(hass, dev_id)
    if original_kind(dev) != "ewelink" or dev.get("app") == "stargate":
        return
    async with installer.adb_open(hass, dev_id, host):
        ch = await installer.async_channel(hass, host, title)
        # ab 2.4.1b5 (#15): once per boot, even if the process already runs – after a boot eWeLink's process exists
        # but does nothing until its launcher has been in front once (tester report)
        boot = (await ch.async_shell("cat /proc/sys/kernel/random/boot_id") or "").strip()
        if boot and boot == dev.get("ewelink_boot"):
            return
        out = await ch.async_shell("cmd package query-activities --brief -a android.intent.action.MAIN "
                                   "-c android.intent.category.HOME") or ""
        home = pick_home(out.replace("\r", "").splitlines(), "ewelink", dev.get("original_home"))
        if not home:
            return
        _LOGGER.info("%s: eWeLink in the background (%s)", title, home)
        await _shell(hass, host, title, [f"am start -n {home}"])
        await asyncio.sleep(8)
        await _shell(hass, host, title, [f"am start -n {PANEL_HOME}"])
        if boot:
            dev["ewelink_boot"] = boot
            hub._save()  # noqa: SLF001
