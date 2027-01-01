"""Wache: HA Panel nach einem fremden Force-Stop wieder starten (ab 3.2.3b3).

Anlass 24.12.: Am Shelly Wall Display XL beendete Shelly Stargate (2.8.5, Device Owner) HA Panel nach einem
Konfigurations-Push aus der Shelly-Cloud per Force-Stop – den :guard-Prozess gleich mit. Android startet eine
gestoppte App nicht von selbst neu (Paket „stopped“: kein Autostart, keine Alarme), das Display zeigte Stargate,
bis jemand von Hand eingriff. Eine Wache in der App kann das nicht abfangen, sie wird mit beendet.

Die Integration merkt die Trennung. Ist das Display danach nicht von selbst zurück, prüft sie per adb, ob der
App-Prozess noch läuft. Läuft er nicht, setzt sie HA Panel wieder als Startbildschirm und startet die App.
- Nur Displays im HA-Panel-Modus (nicht im Stargate- bzw. Original-Modus) und nicht während einer Installation.
- Läuft der Prozess und ist HA Panel vorn (oder schläft der Bildschirm), wird nichts angefasst (die App verbindet sich
  selbst neu, z. B. nach einem WLAN-Aussetzer).
- Ab 3.2.6 (Int#71): Läuft der Prozess nur im Hintergrund und eine andere App ist vorn (X2 nach App-Update:
  Android-Einstellungen bzw. nach dem Neustart Shelly Stargate), holt sie HA Panel nach vorn. Der Prozess lief dort,
  weil Android ihn für die Start-/Update-Meldung geweckt hatte – „läuft“ hieß bisher fälschlich „alles gut“.
- Versuche nach [DELAYS] s; danach Ruhe bis zur nächsten Trennung bzw. zum nächsten HA-Start.
- Ein Neustart erscheint als Reparatur (wie ein Absturz), ein unmöglicher (adb zu) ebenfalls, mit Hinweis.
"""

from __future__ import annotations

import asyncio
import logging
import shlex
import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

if TYPE_CHECKING:
    from .devices import DeviceHub

_LOGGER = logging.getLogger(__name__)

PANEL = "io.github.chochb.hapanel"
PANEL_HOME = f"{PANEL}/.MainActivity"
# s nach der Trennung bzw. nach dem HA-Start; die App selbst verbindet sich nach einem Aussetzer binnen Sekunden neu
DELAYS: tuple[int, ...] = (120, 300, 900)
REVIVED = "app_revived_"
STOPPED = "app_stopped_"
WIKI_URL = "https://github.com/chochb/HA-Panel-Integration/wiki/Troubleshooting"
# vorderste Activity (Android 8.1/11: mResumedActivity, ab 12: topResumedActivity); leer = Bildschirm schläft/unbekannt
FRONT = "dumpsys activity activities | grep ResumedActivity | head -n 1"
# ab 3.2.8 (Int#71): Startweg prüfen/reparieren, wenn die App ihren Selbststart nicht nachweist (takes_over ohne
# „start“). Am X2 des Melders kam nach dem Neustart die Shelly-App (HOME nicht HA Panel) und die Startmeldung fehlte
# (Unisoc-Sperre). Am Test-X2 (gleiche Firmware) gilt beides: HOME = HA Panel, Eintrag autolaunch="2".
START_CHECK_WAIT = 30
START_CHECK_EVERY = 6 * 3600
HOME_QUERY = "cmd package resolve-activity -a android.intent.action.MAIN -c android.intent.category.HOME"
APSC_QUERY = f"su 0 sh -c {shlex.quote(f'grep {PANEL} /data/system/appPowerSaveConfig.xml')}"
CMDS: tuple[str, ...] = (
    f"cmd package set-home-activity {PANEL_HOME}",
    f"am start -n {PANEL_HOME}",
)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


class Revive:
    """Je Display höchstens eine laufende Wache."""

    def __init__(self, hass: HomeAssistant, hub: DeviceHub) -> None:
        self.hass, self.hub = hass, hub
        self._tasks: dict[str, asyncio.Task] = {}
        self._checks: dict[str, asyncio.Task] = {}
        self._checked: dict[str, float] = {}

    @callback
    def watch(self, dev_id: str) -> None:
        """Display hat sich getrennt (oder ist nach dem HA-Start nicht da): Wache starten."""
        if dev_id in self._tasks or not self._eligible(dev_id):
            return
        task = self.hass.async_create_background_task(self._run(dev_id), f"hapanel revive {dev_id}")
        self._tasks[dev_id] = task
        task.add_done_callback(lambda _t, d=dev_id: self._tasks.pop(d, None) if self._tasks.get(d) is _t else None)

    @callback
    def back(self, dev_id: str) -> None:
        """Display ist wieder verbunden: Wache beenden, Hinweis „lässt sich nicht starten“ erledigt."""
        if (task := self._tasks.pop(dev_id, None)) is not None:
            task.cancel()
        ir.async_delete_issue(self.hass, DOMAIN, STOPPED + dev_id)
        self._start_check_later(dev_id)

    @callback
    def _start_check_later(self, dev_id: str) -> None:
        """Ab 3.2.8 (Int#71): ohne nachgewiesenen Selbststart Startbildschirm und Unisoc-Eintrag prüfen, dann setzen.

        Ergebnis (Stand vorher) unter start_check am Display, also im Diagnosepaket. autolaunch None = kein Eintrag
        oder kein su.
        """
        if not self.hub.adb_rescue(dev_id) or dev_id in self._checks:
            return
        if time.monotonic() - self._checked.get(dev_id, -1e9) < START_CHECK_EVERY:
            return
        task = self.hass.async_create_background_task(self._start_check(dev_id), f"hapanel start check {dev_id}")
        self._checks[dev_id] = task
        task.add_done_callback(lambda _t, d=dev_id: self._checks.pop(d, None) if self._checks.get(d) is _t else None)

    async def _start_check(self, dev_id: str) -> None:
        from . import adb as adb_mod  # noqa: PLC0415
        from .installer import _APSC  # noqa: PLC0415

        await asyncio.sleep(START_CHECK_WAIT)   # adb wird ggf. gerade eingeschaltet (adb_rescue)
        dev = self.hub.devices.get(dev_id)
        if dev is None or dev_id not in self.hub.online or dev_id in self.hub.adb_hold or not self.hub.adb_rescue(dev_id):
            return
        host = str((dev.get("network") or {}).get("ip"))
        if not await adb_mod.async_port_open(host):
            return
        self._checked[dev_id] = time.monotonic()
        try:
            # erst den Stand VOR der Reparatur lesen: zeigt, ob Startbildschirm/Eintrag seit dem letzten Mal verloren gingen
            home = await adb_mod.async_shell(self.hass, host, HOME_QUERY, timeout=15) or ""
            apsc = await adb_mod.async_shell(self.hass, host, APSC_QUERY, timeout=15) or ""
            for cmd in (f"cmd package set-home-activity {PANEL_HOME}", f"su 0 sh -c {shlex.quote(_APSC)}"):
                await adb_mod.async_shell(self.hass, host, cmd, timeout=15)
        except Exception as err:  # noqa: BLE001 – Zusatz; nächster Versuch beim nächsten Verbinden
            _LOGGER.debug("Start check %s failed: %s", dev_id, err)
            return
        result = {"time": _now(), "home_is_panel": PANEL in home,
                  "autolaunch": 'autolaunch="2"' in apsc if PANEL in apsc else None}
        if not result["home_is_panel"]:
            result["home"] = next((ln.strip() for ln in home.splitlines() if "/" in ln), home.strip())[:120]
        dev["start_check"] = result   # erscheint im Diagnosepaket (settings)
        self.hub._save()
        _LOGGER.info("Start check %s: %s", dev_id, result)

    @callback
    def stop(self) -> None:
        for task in self._checks.values():
            task.cancel()
        self._checks.clear()
        for task in self._tasks.values():
            task.cancel()
        self._tasks.clear()

    def _eligible(self, dev_id: str) -> bool:
        dev = self.hub.devices.get(dev_id)
        if dev is None or dev_id in self.hub.online or dev_id in self.hub.adb_hold:
            return False
        if dev.get("app") == "stargate":
            return False
        return bool((dev.get("network") or {}).get("ip"))

    async def _run(self, dev_id: str) -> None:
        for delay in DELAYS:
            await asyncio.sleep(delay)
            if not self._eligible(dev_id):
                return
            result = await self._attempt(dev_id)
            if result in ("running", "started", "front"):
                return
        if self._eligible(dev_id):
            # adb blieb zu: von außen nicht zu retten – Hinweis, was zu tun ist
            self._issue(STOPPED, dev_id, "app_stopped")

    async def _attempt(self, dev_id: str) -> str:
        """„running“ (Prozess läuft, nichts zu tun), „started“, „front“ (nach vorn geholt), „adb“ oder „failed“."""
        from . import adb as adb_mod  # noqa: PLC0415

        host = str(((self.hub.devices.get(dev_id) or {}).get("network") or {}).get("ip"))
        if not await adb_mod.async_port_open(host):
            _LOGGER.debug("Revive %s: adb on %s not reachable", dev_id, host)
            return "adb"
        try:
            pid = (await adb_mod.async_shell(self.hass, host, f"pidof {PANEL}", timeout=15) or "").strip()
            if pid:
                front = (await adb_mod.async_shell(self.hass, host, FRONT, timeout=15) or "").strip()
                if not front or PANEL in front:
                    _LOGGER.debug("Revive %s: app runs (pid %s), not touching it", dev_id, pid)
                    return "running"
                await adb_mod.async_shell(self.hass, host, f"am start -n {PANEL_HOME}", timeout=15)
                _LOGGER.warning("HA Panel on %s ran only in the background (in front: %s) – brought it to the front",
                                host, front[:160])
                return "front"
            for cmd in CMDS:
                await adb_mod.async_shell(self.hass, host, cmd, timeout=15)
        except Exception as err:  # noqa: BLE001 – adb (Freigabe, Abbruch): nächster Versuch
            _LOGGER.debug("Revive %s via adb failed: %s", dev_id, err)
            return "failed"
        _LOGGER.warning("HA Panel on %s was not running (stopped from outside) – started it again", host)
        self._issue(REVIVED, dev_id, "app_revived")
        if getattr(self.hub, "conn", None) is not None:
            self.hub.conn.crash(dev_id)   # ab 3.3.3: Verbindungsanalyse – Trennung durch gestoppte App
        return "started"

    def _issue(self, prefix: str, dev_id: str, key: str) -> None:
        from .devices import display_name  # noqa: PLC0415

        name = display_name(self.hass, dev_id, self.hub.devices.get(dev_id))
        ir.async_create_issue(self.hass, DOMAIN, prefix + dev_id, is_fixable=False, is_persistent=False,
                              severity=ir.IssueSeverity.WARNING, translation_key=key, learn_more_url=WIKI_URL,
                              translation_placeholders={"display": str(name), "when": _now()})
