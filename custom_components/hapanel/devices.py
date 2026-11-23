"""Angemeldete Displays (HA Panel) und Vorschau-Aufträge.

Die App meldet sich über ihre bestehende WebSocket-Verbindung zu HA an
(``hapanel/device/subscribe``) und erhält darüber Aufträge. Ergebnisse schickt sie
mit ``hapanel/device/render_result`` zurück. Absicherung der Geräte folgt mit der
Vollintegration; bis dahin kann sich jeder angemeldete HA-Benutzer als Display melden.
"""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
import time
from collections.abc import Callable
from typing import Any
import uuid

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DATA_DEVICES, DOMAIN, DEVICES_STORAGE_KEY, SIGNAL_DEVICE_UPDATE, SIGNAL_HW_EVENT, SIGNAL_NEW_DEVICE, STORAGE_VERSION

_LOGGER = logging.getLogger(__name__)

# Rückfall adb mit ShellyElevate (0.34.0): so lange ohne Verbindung der App bei eingeschaltetem Bildschirm
ADB_FALLBACK_AFTER = timedelta(minutes=30)
# nach dem HA-Start erst abwarten, bis sich die Displays wieder angemeldet haben
ADB_FALLBACK_GRACE = timedelta(minutes=10)


def display_name(hass: HomeAssistant, dev_id: str, dev: dict[str, Any] | None = None) -> str:
    """Name des Displays, wie er in HA steht (Geräteregister, auch nach Umbenennen); sonst der von der App gemeldete."""
    reg = dr.async_get(hass)
    for entry in hass.config_entries.async_entries(DOMAIN):
        for device in dr.async_entries_for_config_entry(reg, entry.entry_id):
            if (DOMAIN, dev_id) in device.identifiers and (device.name_by_user or device.name):
                return device.name_by_user or device.name
    return ((dev or {}).get("name") or dev_id).split(" · ")[0]


PREVIEW_TIMEOUT = 25.0



SETUP_TTL = 3600  # Sekunden, die eine Einmal-Einrichtung aus hapanel.install gilt


class DeviceError(LookupError):
    """Gerät unbekannt oder nicht verbunden. key = Übersetzungsschlüssel (exceptions in strings.json, Frontend err_<key>)."""

    def __init__(self, key: str, message: str) -> None:
        super().__init__(message)
        self.key = key

class DeviceHub:
    """Geräteliste (gespeichert) und Verbindungen der gerade verbundenen Geräte."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store = Store(hass, STORAGE_VERSION, DEVICES_STORAGE_KEY)
        self.devices: dict[str, dict[str, Any]] = {}
        self.online: dict[str, Callable[[dict[str, Any]], None]] = {}
        # Messwerte (Last, RAM, App) – nur im Speicher, nicht gespeichert
        self.stats: dict[str, dict[str, Any]] = {}
        # Bildschirm-Zustand, wie ihn die App meldet (nur im Speicher)
        self.screen: dict[str, dict[str, Any]] = {}
        # Hardware ohne ShellyElevate (ab 0.36.0, HP-039/HP-040): {lux, proximity, temperature, humidity, relays, inputs}
        self.hw: dict[str, dict[str, Any]] = {}
        # adb am Display (ab 0.32.0, HP-047): Zustand von der App {enabled, control}, gehaltene Displays (Installation),
        # letzter Auftrag (gegen Pendeln)
        self.adb: dict[str, dict[str, Any]] = {}
        self.adb_hold: set[str] = set()
        self._adb_sent: dict[str, float] = {}
        self._adb_fallback: set[str] = set()
        self._adb_diff: dict[str, int] = {}
        self._started = dt_util.utcnow()
        # Ergebnis der ShellyElevate-Gegenprüfung je Display (elevate.check)
        self.elevate: dict[str, dict[str, Any]] = {}
        self._pending: dict[str, asyncio.Future] = {}
        # Freigabe (approval.py): SHA-256 der Schlüssel je Display (gespeichert), vorgemerkte Anmeldungen und
        # abgelehnte Kennungen (nur im Speicher, bis HA-Neustart)
        self.keys: dict[str, str] = {}
        # Zugang je Display (login.py): ID des Refresh-Tokens (gespeichert)
        self.logins: dict[str, str] = {}
        # Einmal-Einrichtungen aus hapanel.install (nur im Speicher): Hash des Schlüssels -> {login, target, at}
        self.setups: dict[str, dict[str, Any]] = {}
        self.setup_targets: dict[str, str] = {}
        self.pending: dict[str, dict[str, Any]] = {}
        self.rejected: set[str] = set()
        self._loaded = False

    async def async_load(self) -> None:
        if self._loaded:
            return
        data = await self._store.async_load() or {}
        self.devices = data.get("devices", {})
        self.keys = data.get("keys", {})
        self.logins = data.get("logins", {})
        # Aufräumen: Schlüssel/Zugänge ohne bekanntes Display (z. B. falsche Kennung aus hapanel.install 0.18.0)
        from . import login

        for dev_id in [d for d in set(self.keys) | set(self.logins) if d not in self.devices]:
            self.keys.pop(dev_id, None)
            login.remove(self.hass, self.logins.pop(dev_id, None))
        # bis 0.18.x: Debug „Vorladen“ (Schalter entfernt)
        for dev in self.devices.values():
            dev.pop("debug", None)
            dev.pop("debug_result", None)
        self._loaded = True

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"devices": self.devices, "keys": self.keys, "logins": self.logins}, 5)

    def set_login(self, dev_id: str, token_id: str) -> None:
        self.logins[dev_id] = token_id
        self._save()

    def issue_key(self, dev_id: str) -> str:
        """Schlüssel ausstellen (Installation aus HA = freigegeben)."""
        self.rejected.discard(dev_id)
        return self._issue_key(dev_id)

    async def async_set_mode(self, dev_id: str, mode: str) -> None:
        """Hell/Dunkel/Automatisch je Display (ab 0.18.0, statt Profil); verbundenes Display bekommt es sofort."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        dev["mode"] = mode
        self._save()
        send = self.online.get(dev_id)
        if send is not None:
            send({"type": "set_mode", "mode": mode})
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_set_theme(self, dev_id: str, theme: str) -> None:
        """Grundtheme je Display (ab 0.23.0); verbundenes Display bekommt es sofort (Auftrag set_theme)."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        dev["base_theme"] = theme   # "theme" hält den gemeldeten Theme-Stand der App
        self._save()
        send = self.online.get(dev_id)
        if send is not None:
            send({"type": "set_theme", "theme": theme})
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_set_header(self, dev_id: str, show: bool) -> None:
        """Titelleiste je Display (ab 0.22.0); verbundenes Display bekommt es sofort (Auftrag set_header)."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        dev["header"] = bool(show)
        self._save()
        send = self.online.get(dev_id)
        if send is not None:
            send({"type": "set_header", "show": bool(show)})
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    # --- Freigabe (approval.py) ---

    def add_setup(self, token_id: str, target: str) -> str:
        """Einmal-Einrichtung (hapanel.install): Schlüssel, der bei der ersten Anmeldung der Kennung zugeordnet wird."""
        from . import approval

        key = approval.new_key()
        self.setups[approval.hash_key(key)] = {"login": token_id, "target": target, "at": time.monotonic()}
        return key

    def _adopt_setup(self, dev_id: str, key: str | None) -> bool:
        """Anmeldung mit dem Schlüssel einer Einmal-Einrichtung: Schlüssel, Zugang und Dashboard übernehmen."""
        from . import approval, login

        for h, st in list(self.setups.items()):
            if time.monotonic() - st["at"] > SETUP_TTL:
                self.setups.pop(h)
                login.remove(self.hass, st["login"])
        if not key:
            return False
        st = self.setups.pop(approval.hash_key(key), None)
        if st is None:
            return False
        self.keys[dev_id] = approval.hash_key(key)
        old = self.logins.get(dev_id)
        self.logins[dev_id] = st["login"]
        if old and old != st["login"]:
            login.remove(self.hass, old)
        if st.get("target"):
            # erst in async_connected übernehmen – ein neues Display muss dort noch „neu“ sein (Entitäten anlegen)
            self.setup_targets[dev_id] = st["target"]
        self.rejected.discard(dev_id)
        self._save()
        return True

    def authorize(self, dev_id: str, key: str | None) -> tuple[str, str | None]:
        """Anmeldung prüfen. Ergebnis (Status, neuer Schlüssel – nur beim Übergang eines bekannten Displays)."""
        from . import approval

        if self._adopt_setup(dev_id, key):
            return approval.OK, None
        status = approval.decide(dev_id in self.devices, self.keys.get(dev_id), key, dev_id in self.rejected)
        if status == approval.OK and dev_id not in self.keys and key is not None:
            return status, self._issue_key(dev_id)
        return status, None

    def _issue_key(self, dev_id: str) -> str:
        from . import approval

        key = approval.new_key()
        self.keys[dev_id] = approval.hash_key(key)
        self._save()
        return key

    def add_pending(self, dev_id: str, info: dict[str, Any], send: Callable[[dict[str, Any]], None], kind: str) -> None:
        from . import approval

        self.pending[dev_id] = {"info": info, "send": send, "kind": kind}
        approval.async_sync(self.hass, self, dev_id)

    def drop_pending(self, dev_id: str, send: Callable[[dict[str, Any]], None]) -> None:
        from . import approval

        p = self.pending.get(dev_id)
        if p is not None and p["send"] is send:
            self.pending.pop(dev_id)
            approval.async_sync(self.hass, self, dev_id)

    async def async_approve(self, dev_id: str) -> bool:
        """Vorgemerkte Anmeldung freigeben: neuer Schlüssel an genau diese Verbindung, sie meldet sich damit neu an."""
        from . import approval

        await self.async_load()
        p = self.pending.pop(dev_id, None)
        if p is None:
            return False
        self.rejected.discard(dev_id)
        key = self._issue_key(dev_id)
        p["send"]({"type": "approved", "key": key})
        approval.async_sync(self.hass, self, dev_id)
        return True

    def reject(self, dev_id: str) -> bool:
        from . import approval

        p = self.pending.pop(dev_id, None)
        if p is None:
            return False
        self.rejected.add(dev_id)
        p["send"]({"type": "rejected"})
        approval.async_sync(self.hass, self, dev_id)
        return True

    async def async_connected(self, info: dict[str, Any], send: Callable[[dict[str, Any]], None]) -> None:
        await self.async_load()
        dev_id = info["device_id"]
        is_new = dev_id not in self.devices
        entry = {**self.devices.get(dev_id, {}), **info, "last_seen": dt_util.utcnow().isoformat()}
        if dev_id in self.setup_targets:
            entry["target"] = self.setup_targets.pop(dev_id)
        # Soll-Dashboard liegt in der Integration; beim ersten Kontakt übernimmt sie das der App
        if not entry.get("target"):
            entry["target"] = info.get("dashboard") or ""
        self.devices[dev_id] = entry
        self.online[dev_id] = send
        self._save()
        self._sync_sw_version(dev_id, entry.get("app_version"))
        if is_new:
            async_dispatcher_send(self.hass, SIGNAL_NEW_DEVICE, dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if entry["target"] and entry["target"] != info.get("dashboard"):
            self.hass.async_create_task(self._push_target(dev_id))

    def _sync_sw_version(self, dev_id: str, version: str | None) -> None:
        """App-Version im Geräteregister nachziehen (ab 0.22.1): DeviceInfo greift nur beim Anlegen der Entitäten."""
        from homeassistant.helpers import device_registry as dr

        if not version:
            return
        reg = dr.async_get(self.hass)
        # nicht async_get_device (veraltet ab 2027.8) und nicht reg.devices als Mapping (veraltet ab 2027.9):
        # Geräte des eigenen Eintrags über die Hilfsfunktion, darin nach der Kennung suchen
        ident = (DOMAIN, dev_id)
        device = next((d for e in self.hass.config_entries.async_entries(DOMAIN)
                       for d in dr.async_entries_for_config_entry(reg, e.entry_id) if ident in d.identifiers), None)
        if device is not None and device.sw_version != version:
            reg.async_update_device(device.id, sw_version=version)

    async def _push_target(self, dev_id: str) -> None:
        """Display auf das Soll-Dashboard umstellen (es meldet sich danach neu an)."""
        try:
            await self.async_request(dev_id, {"type": "set_dashboard", "url_path": self.devices[dev_id]["target"]}, timeout=10)
        except (LookupError, TimeoutError):
            pass

    async def async_set_target(self, dev_id: str, url_path: str) -> None:
        """Soll-Dashboard setzen; ein verbundenes Display stellt sofort um, sonst beim nächsten Verbinden."""
        await self.async_load()
        if dev_id not in self.devices:
            raise DeviceError("device_unknown", "Unknown display")
        self.devices[dev_id]["target"] = url_path
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if dev_id in self.online and self.devices[dev_id].get("dashboard") != url_path:
            await self._push_target(dev_id)

    async def _push_night(self, dev_id: str) -> None:
        """Schalter „Dunkelmodus“ ans Display schicken (ältere Apps kennen den Auftrag nicht)."""
        try:
            await self.async_request(dev_id, {"type": "set_night", "dark": bool(self.devices[dev_id].get("night", False))}, timeout=10)
        except (LookupError, TimeoutError):
            pass

    async def async_set_night(self, dev_id: str, dark: bool) -> None:
        """Schalter „Dunkelmodus“ setzen; ein verbundenes Display übernimmt ihn sofort, sonst beim nächsten Verbinden."""
        await self.async_load()
        if dev_id not in self.devices:
            raise DeviceError("device_unknown", "Unknown display")
        self.devices[dev_id]["night"] = dark
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if dev_id in self.online:
            await self._push_night(dev_id)

    async def async_set_screen(self, dev_id: str, changes: dict[str, Any]) -> None:
        """Bildschirm steuern. Einstellungen (alles außer „on“) bleiben gespeichert und gehen beim Verbinden mit."""
        await self.async_load()
        if dev_id not in self.devices:
            raise DeviceError("device_unknown", "Unknown display")
        cfg = {k: v for k, v in changes.items() if k != "on"}
        if cfg:
            self.devices[dev_id]["screen"] = {**(self.devices[dev_id].get("screen") or {}), **cfg}
            self._save()
        if dev_id not in self.online:
            if "on" in changes:
                raise DeviceError("device_offline", "Display is not connected")
            return
        await self.async_request(dev_id, {"type": "set_screen", **changes}, timeout=10)

    async def async_set_relay(self, dev_id: str, relay: int, on: bool) -> None:
        """Relais des Displays schalten (ab 0.36.0, HP-040; relay ab 0). Zustand meldet die App danach per „hw“."""
        if dev_id not in self.online:
            raise DeviceError("device_offline", "Display is not connected")
        res = await self.async_request(dev_id, {"type": "set_relay", "relay": relay, "on": on}, timeout=10)
        if not res.get("ok"):
            raise DeviceError("relay_failed", "Relay could not be switched")
        relays = list((self.hw.get(dev_id) or {}).get("relays") or [])
        if 0 <= relay < len(relays):
            relays[relay] = on
            self.hw.setdefault(dev_id, {})["relays"] = relays
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    def device_event(self, dev_id: str, user_id: str | None, source: str, press: str) -> None:
        """Tastendruck vom Display (ab 0.36.0, HP-040) an die Ereignis-Entitäten weitergeben."""
        dev = self.devices.get(dev_id)
        if dev is None or dev_id not in self.online or (dev.get("user_id") and user_id != dev.get("user_id")):
            raise DeviceError("device_unknown", "Unknown display")
        async_dispatcher_send(self.hass, SIGNAL_HW_EVENT, dev_id, source, press)

    # --- adb am Display (ab 0.32.0, HP-047; ab 0.33.0 Weg je Betriebsart) ---
    # Mit ShellyElevate schaltet dessen Einstellung „ADB über WLAN“ (adbWifiEnabled): ShellyElevate setzt dabei die
    # Port-Eigenschaften und hat einen eigenen Wächter, der adb sonst wieder einschaltet bzw. nach einem Ausschalten
    # über adb_enabled den Port auf -1 stellt. Ohne ShellyElevate schaltet die App (adb_enabled, Port bleibt 5555).
    # Maßgeblich ist, ob Port 5555 lauscht.

    def adb_via(self, dev_id: str) -> str | None:
        from . import elevate

        dev = self.devices.get(dev_id) or {}
        if (self.elevate.get(dev_id) or {}).get("mode") == "elevate" and elevate.find_device(self.hass, dev) is not None:
            return "elevate"
        return "app" if (self.adb.get(dev_id) or {}).get("control") else None

    async def async_adb_refresh(self, dev_id: str) -> None:
        """Port prüfen, Zustand merken, ggf. auf den Sollwert bringen."""
        from . import adb as adb_mod

        if dev_id in self.online and dev_id in self._adb_fallback:
            from homeassistant.helpers import issue_registry as ir

            self._adb_fallback.discard(dev_id)
            ir.async_delete_issue(self.hass, DOMAIN, f"adb_fallback_{dev_id}")
        host = ((self.devices.get(dev_id) or {}).get("network") or {}).get("ip")
        st = self.adb.setdefault(dev_id, {})
        before = dict(st)
        st["via"] = self.adb_via(dev_id)
        prev = st.get("listening")
        listening = await adb_mod.async_port_open(host) if host else None
        st["listening"] = listening
        # ab 0.34.1: Änderung von außen (z. B. ShellyElevate „ADB über WLAN“, Android-Einstellungen) wird zum neuen
        # Sollwert statt überstimmt zu werden. Erst nach zwei gleichen Messungen (ein Messfehler am X2 schaltet nicht).
        own = time.monotonic() - self._adb_sent.get(dev_id, -1e9) < 120
        if (prev is not None and listening is not None and listening != prev and not own
                and dev_id not in self.adb_hold and dev_id in self.online):
            self._adb_diff[dev_id] = self._adb_diff.get(dev_id, 0) + 1
            if self._adb_diff[dev_id] >= 2:
                self._adb_diff.pop(dev_id, None)
                dev = self.devices.get(dev_id) or {}
                if dev.get("adb_wanted", False) != listening:
                    dev["adb_wanted"] = listening
                    self._save()
                    _LOGGER.info("adb an %s von außen %s – als Sollwert übernommen", dev_id, "eingeschaltet" if listening else "ausgeschaltet")
            else:
                st["listening"] = prev
        else:
            self._adb_diff.pop(dev_id, None)
        if st != before:
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        self.adb_reconcile(dev_id)

    @callback
    def adb_reconcile(self, dev_id: str) -> None:
        """adb auf den Sollwert bringen (Standard: aus); nicht während einer Installation, höchstens alle 60 s."""
        st = self.adb.get(dev_id) or {}
        if not st.get("via") or st.get("listening") is None or dev_id in self.adb_hold or dev_id not in self.online:
            return
        want = bool((self.devices.get(dev_id) or {}).get("adb_wanted", False))
        if st.get("listening") == want:
            return
        now = time.monotonic()
        if now - self._adb_sent.get(dev_id, -1e9) < 60:
            return
        self._adb_sent[dev_id] = now
        self.hass.async_create_task(self.async_apply_adb(dev_id, want))

    async def async_apply_adb(self, dev_id: str, enabled: bool) -> bool:
        """adb schalten – über ShellyElevate (set_settings) oder die App (Auftrag set_adb, ab App 1.54)."""
        via = self.adb_via(dev_id)
        ok = False
        if via == "elevate":
            from homeassistant.exceptions import HomeAssistantError

            from . import elevate

            se = elevate.find_device(self.hass, self.devices.get(dev_id) or {})
            try:
                await self.hass.services.async_call(elevate.ELEVATE_DOMAIN, "set_settings",
                                                    {"device_id": [se.id], "settings": {"adbWifiEnabled": enabled}}, blocking=True)
                ok = True
            except (HomeAssistantError, AttributeError):
                ok = False
        elif via == "app":
            try:
                res = await self.async_request(dev_id, {"type": "set_adb", "enabled": enabled}, timeout=10)
                ok = bool(res.get("ok"))
            except (LookupError, TimeoutError):
                ok = False
        # Zustand kurz danach neu prüfen (Neustart von adbd dauert einige Sekunden)
        from homeassistant.helpers.event import async_call_later

        @callback
        def _later(_now: Any) -> None:
            self.hass.async_create_task(self.async_adb_refresh(dev_id))

        async_call_later(self.hass, 15, _later)
        return ok

    async def async_adb_fallback(self) -> None:
        """Rückfall mit ShellyElevate (ab 0.34.0, HP-047).

        Die App kann mit ShellyElevate adb nicht selbst wieder öffnen (ShellyElevate setzt den Port beim Ausschalten
        auf -1). Ist ein Display seit 30 min nicht verbunden, sein Bildschirm laut ShellyElevate aber an (also nicht nur
        im Ruhezustand) und adb zu, schaltet die Integration adb über ShellyElevate ein – z. B. wenn die App abstürzt.
        Meldet sich die App wieder, gilt der Sollwert (Standard: aus).
        """
        from homeassistant.exceptions import HomeAssistantError
        from homeassistant.helpers import entity_registry as er, issue_registry as ir

        from . import adb as adb_mod, elevate

        now = dt_util.utcnow()
        if now - self._started < ADB_FALLBACK_GRACE:
            return
        for dev_id, dev in list(self.devices.items()):
            if dev_id in self.online or dev_id in self._adb_fallback:
                continue
            seen = dt_util.parse_datetime(dev.get("last_seen") or "")
            if seen is None or now - seen < ADB_FALLBACK_AFTER:
                continue
            se = elevate.find_device(self.hass, dev)
            host = (dev.get("network") or {}).get("ip")
            if se is None or not host:
                continue
            reg = er.async_get(self.hass)
            screen = next((e.entity_id for e in er.async_entries_for_device(reg, se.id)
                           if e.domain == "light" and e.translation_key == "screen"), None)
            st = self.hass.states.get(screen) if screen else None
            if st is None or st.state != "on":
                continue
            if await adb_mod.async_port_open(host):
                self._adb_fallback.add(dev_id)
                continue
            try:
                await self.hass.services.async_call(elevate.ELEVATE_DOMAIN, "set_settings",
                                                    {"device_id": [se.id], "settings": {"adbWifiEnabled": True}}, blocking=True)
            except HomeAssistantError as err:
                _LOGGER.debug("adb-Rückfall für %s nicht möglich: %s", dev_id, err)
                continue
            self._adb_fallback.add(dev_id)
            name = display_name(self.hass, dev_id, dev)
            _LOGGER.warning("adb-Rückfall: %s seit über 30 min nicht verbunden, Bildschirm an – adb über ShellyElevate eingeschaltet", name)
            ir.async_create_issue(self.hass, DOMAIN, f"adb_fallback_{dev_id}", is_fixable=False, is_persistent=False,
                                  severity=ir.IssueSeverity.WARNING, translation_key="adb_fallback",
                                  translation_placeholders={"display": name, "host": host})

    async def async_set_adb_wanted(self, dev_id: str, on: bool) -> None:
        """Schalter „adb“: Sollwert merken und sofort anwenden."""
        await self.async_load()
        if dev_id not in self.devices:
            raise DeviceError("device_unknown", "Unknown display")
        self.devices[dev_id]["adb_wanted"] = on
        self._save()
        if dev_id not in self.online:
            raise DeviceError("device_offline", "Display is not connected")
        self._adb_sent[dev_id] = time.monotonic()
        if dev_id not in self.adb_hold and not await self.async_apply_adb(dev_id, on):
            raise DeviceError("adb_switch_failed", "Display did not switch adb")
        # ab 0.34.1: Schalter zeigt sofort den neuen Stand; die Nachprüfung nach 15 s korrigiert, falls nötig
        self.adb.setdefault(dev_id, {})["listening"] = on
        self._adb_diff.pop(dev_id, None)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_update_state(self, dev_id: str, user_id: str | None, **state: Any) -> None:
        """Zustandsmeldung eines verbundenen Displays übernehmen (nur vom angemeldeten Benutzer des Displays)."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None or dev_id not in self.online:
            raise DeviceError("device_unknown", "Unknown display")
        if dev.get("user_id") and user_id != dev.get("user_id"):
            raise DeviceError("device_unknown", "Unknown display")
        changed = False
        stats = state.pop("stats", None)
        screen = state.pop("screen", None)
        hw = state.pop("hw", None)
        adb = state.pop("adb", None)
        if isinstance(hw, dict):
            self.hw[dev_id] = {**(self.hw.get(dev_id) or {}), **hw}
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if isinstance(adb, dict):
            # App meldet die Einstellung adb_enabled und ob sie schalten darf; Port prüft die Integration selbst
            st = self.adb.setdefault(dev_id, {})
            st.update(enabled=bool(adb.get("enabled")), control=bool(adb.get("control")))
            self.hass.async_create_task(self.async_adb_refresh(dev_id))
        if stats is not None or screen is not None:
            if stats is not None:
                self.stats[dev_id] = stats
            if screen is not None:
                self.screen[dev_id] = screen
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        for key, value in state.items():
            if value is not None and dev.get(key) != value:
                dev[key] = value
                changed = True
        if changed:
            self._save()
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    def disconnected(self, dev_id: str, send: Callable[[dict[str, Any]], None]) -> None:
        if self.online.get(dev_id) is send:
            self.online.pop(dev_id)
            self.stats.pop(dev_id, None)
            self.screen.pop(dev_id, None)
            self.hw.pop(dev_id, None)
            self.adb.pop(dev_id, None)
            if dev_id in self.devices:
                self.devices[dev_id]["last_seen"] = dt_util.utcnow().isoformat()
                self._save()
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_request(self, dev_id: str, payload: dict[str, Any], timeout: float = PREVIEW_TIMEOUT) -> dict[str, Any]:
        """Auftrag an ein verbundenes Gerät schicken und auf das Ergebnis warten."""
        send = self.online.get(dev_id)
        if send is None:
            raise DeviceError("device_offline", "Display is not connected")
        req_id = uuid.uuid4().hex
        fut: asyncio.Future = self.hass.loop.create_future()
        self._pending[req_id] = fut
        try:
            send({**payload, "request_id": req_id})
            return await asyncio.wait_for(fut, timeout)
        finally:
            self._pending.pop(req_id, None)

    def result(self, req_id: str, data: dict[str, Any]) -> bool:
        fut = self._pending.get(req_id)
        if fut is None or fut.done():
            return False
        fut.set_result(data)
        return True


def get_hub(hass: HomeAssistant) -> DeviceHub:
    if DATA_DEVICES not in hass.data:
        hass.data[DATA_DEVICES] = DeviceHub(hass)
    return hass.data[DATA_DEVICES]
