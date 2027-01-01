"""Angemeldete Displays (HA Panel) und Vorschau-Aufträge.

Die App meldet sich über ihre bestehende WebSocket-Verbindung zu HA an
(``hapanel/device/subscribe``) und erhält darüber Aufträge. Ergebnisse schickt sie
mit ``hapanel/device/render_result`` zurück. Absicherung der Geräte folgt mit der
Vollintegration; bis dahin kann sich jeder angemeldete HA-Benutzer als Display melden.
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from collections.abc import Callable
from typing import Any
import uuid

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar, device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (DATA_DEVICES, DOMAIN, DEVICES_STORAGE_KEY, SIGNAL_DEVICE_UPDATE, SIGNAL_GESTURE, SIGNAL_HW_EVENT, SIGNAL_NEW_DEVICE,
                    MODEL_VENDORS, SIGNAL_PROVIDERS, STORAGE_VERSION, device_label, is_shelly, model_name)
from . import android_sleep
from .ha_compat import add_connection, display_device

_LOGGER = logging.getLogger(__name__)
# ab 2.4.6b2: wait for the first state message (screen on/off) before touching Android's sleep settings
ANDROID_SLEEP_DELAY = 5.0
APP_PACKAGE = "io.github.chochb.hapanel"

def display_name(hass: HomeAssistant, dev_id: str, dev: dict[str, Any] | None = None, area: bool = True) -> str:
    """Name des Displays, wie er in HA steht (Geräteregister, auch nach Umbenennen); sonst der von der App gemeldete."""
    reg = dr.async_get(hass)
    for entry in hass.config_entries.async_entries(DOMAIN):
        for device in dr.async_entries_for_config_entry(reg, entry.entry_id):
            if (DOMAIN, dev_id) in device.identifiers and (device.name_by_user or device.name):
                name = device.name_by_user or device_label(device.name) or dev_id
                # ab 0.58.0b3: Bereich voran („Wohnzimmer Shelly Wall Display XL“), wenn er nicht schon im Namen steht
                room = ar.async_get(hass).async_get_area(device.area_id) if area and device.area_id else None
                if room and room.name.lower() not in name.lower():
                    return f"{room.name} {name}"
                return name
    return device_label(((dev or {}).get("name") or dev_id).split(" · ")[0])


PREVIEW_TIMEOUT = 25.0



SETUP_TTL = 3600  # Sekunden, die eine Einmal-Einrichtung aus hapanel.install gilt
# Einstellungen des Bildschirms, die die Einstellungsseite der App melden darf (ab 0.40.0; „on“ ist Zustand, keine Einstellung)
SCREEN_SETTINGS = frozenset({"enabled", "delay", "wake_proximity", "proximity_action", "proximity_target", "notif_target", "wake_touch", "keep_awake", "brightness", "auto_brightness",
                             "min_brightness", "lux_dark", "lux_bright", "density"})



# ab 3.3.3b2 (App 3.4.11b2): Sendspin-Player des Displays (Music Assistant). Gespeichert nur Abweichungen.
SENDSPIN_DEFAULTS: dict[str, Any] = {"enabled": False, "unpaired": False, "server": ""}
SENDSPIN_SERVER_MAX = 200
# leer = automatisch (mDNS), sonst host[:port][/pfad] oder ws(s)://…
SENDSPIN_SERVER_RE = re.compile(r"(wss?://)?([A-Za-z0-9.\-]+|\[[0-9A-Fa-f:.]+\])(:[0-9]{1,5})?(/[A-Za-z0-9._~/\-]*)?")


def sendspin_settings(dev: dict[str, Any]) -> dict[str, Any]:
    saved = dev.get("sendspin") if isinstance(dev.get("sendspin"), dict) else {}
    return {k: saved[k] if isinstance(saved.get(k), type(d)) else d for k, d in SENDSPIN_DEFAULTS.items()}


# ab 3.3.4b3 (App 3.4.12b3): Kamera-Livebild über WebRTC je Display. Aus (Standard) = nur HLS; das Modul (~10 MB)
# lädt die App beim Einschalten von GitHub und löscht es beim Ausschalten.
WEBRTC_ACTIONS = ("download", "delete")


def webrtc_enabled(dev: dict[str, Any]) -> bool:
    own = dev.get("webrtc")
    return bool(own.get("enabled")) if isinstance(own, dict) else False


# ab 3.3.4b1: „Bei HA-Ausfall“ je Display – Dashboard bleibt oder Lokale Steuerung; wake = Bildschirm dafür einschalten.
# Ohne eigene Einstellung gilt der alte Thermostat-Schalter offline_front (nur bei eingeschaltetem Thermostat).
OFFLINE_MODES = ("dashboard", "local")


def offline_config(dev: dict[str, Any]) -> dict[str, Any]:
    own = dev.get("offline")
    if isinstance(own, dict):
        mode = own.get("mode")
        return {"mode": mode if mode in OFFLINE_MODES else "dashboard", "wake": bool(own.get("wake"))}
    th = dev.get("thermostat") if isinstance(dev.get("thermostat"), dict) else {}
    return {"mode": "local" if th.get("enabled") and th.get("offline_front", True) else "dashboard", "wake": False}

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
        # Hardware des Displays (ab 0.36.0, HP-039/HP-040): {lux, proximity, temperature, humidity, relays, inputs}
        self.hw: dict[str, dict[str, Any]] = {}
        # adb am Display (ab 0.32.0, HP-047): Zustand von der App {enabled, control}, gehaltene Displays (Installation),
        # letzter Auftrag (gegen Pendeln)
        self.adb: dict[str, dict[str, Any]] = {}
        self._sleep_pending: set[str] = set()   # android_sleep_off_later running (ab 3.1.4b8)
        # ab 0.54.0 (HP-095): Zustand des Bluetooth-Proxys je Display (Meldung der App ab 2.13)
        self.bt_proxy: dict[str, dict[str, Any]] = {}
        # ab 3.3.3b2 (App 3.4.11b2): Zustand des Sendspin-Players je Display {status, server, token} (nur im Speicher)
        self.sendspin: dict[str, dict[str, Any]] = {}
        # ab 3.3.4b3 (App 3.4.12b3): WebRTC-Modul je Display {module: ready|missing|loading|error, size_mb, error} (nur im Speicher)
        self.webrtc: dict[str, dict[str, Any]] = {}
        # ab 3.1.3b6 (Int#56): letzte „health“-Meldung je Display (sicherer Modus, Kartenfehler), für Diagnose
        self.health: dict[str, dict[str, Any]] = {}
        self.adb_hold: set[str] = set()
        self._adb_sent: dict[str, float] = {}
        self._adb_diff: dict[str, int] = {}
        self._pending: dict[str, asyncio.Future] = {}
        # Freigabe (approval.py): SHA-256 der Schlüssel je Display (gespeichert), vorgemerkte Anmeldungen und
        # abgelehnte Kennungen (nur im Speicher, bis HA-Neustart)
        self.keys: dict[str, str] = {}
        # Zugang je Display (login.py): ID des Refresh-Tokens (gespeichert)
        self.logins: dict[str, str] = {}
        # ab 0.53.6 (HP-088): Einstellungen deinstallierter Displays (gespeichert), Schlüssel MAC bzw. IP; beim erneuten
        # Einrichten desselben Displays werden sie übernommen (switchover.async_uninstall, async_connected)
        self.archive: dict[str, dict[str, Any]] = {}
        # ab 3.1.0: Modi (modes.py) – Definitionen für alle Displays (gespeichert; None = Vorgaben beim ersten Zugriff)
        self.modes: list[dict[str, Any]] | None = None
        # ab 3.2.9a18: Benutzer (Personen) als zweite Ebene unter den Modi (None = beim ersten Zugriff aus person.* anlegen)
        self.persons: list[dict[str, Any]] | None = None
        self.mode_manager: Any = None
        # Einmal-Einrichtungen aus hapanel.install (nur im Speicher): Hash des Schlüssels -> {login, target, at}
        self.setups: dict[str, dict[str, Any]] = {}
        self.setup_targets: dict[str, str] = {}
        self.pending: dict[str, dict[str, Any]] = {}
        self.rejected: set[str] = set()
        # ab 3.2.3b3: Wache gegen fremden Force-Stop (revive.py), von async_setup_entry gesetzt
        self.revive: Any = None
        # ab 3.3.3: Verbindungsanalyse (connwatch.py), von async_setup_entry gesetzt
        self.conn: Any = None
        self._loaded = False

    async def async_load(self) -> None:
        if self._loaded:
            return
        data = await self._store.async_load() or {}
        self.devices = data.get("devices", {})
        self.keys = data.get("keys", {})
        self.logins = data.get("logins", {})
        self.archive = data.get("archive", {})
        self.modes = data.get("modes")
        self.persons = data.get("persons")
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
        self.sync_adb_ports()

    # --- adb-Port je Display (ab 3.1.8b3) ---
    # Andere Apps können 5555 belegen (Glassworks gibt Netz-adb nur auf 5556 frei). devices[id]["adb_port"] fehlt = 5555.

    def adb_port(self, dev_id: str) -> int:
        from . import adb as adb_mod  # noqa: PLC0415

        return int((self.devices.get(dev_id) or {}).get("adb_port") or adb_mod.PORT)

    @callback
    def sync_adb_ports(self) -> None:
        """Ports aller Displays an adb.py geben (Schlüssel IP; nach Laden, Anmelden und Ändern)."""
        from . import adb as adb_mod  # noqa: PLC0415

        adb_mod.set_device_ports({((d.get("network") or {}).get("ip") or ""): int(d.get("adb_port") or 0)
                                  for d in self.devices.values() if d.get("adb_port")})

    async def async_set_adb_port(self, dev_id: str, value: object) -> None:
        """Einstellung „adb-Port“: leer bzw. 5555 = Vorgabe; danach Zustand neu prüfen."""
        from . import adb as adb_mod  # noqa: PLC0415

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        port = adb_mod.valid_port(value)
        if port:
            dev["adb_port"] = port
            dev.pop("adb_until", None)  # ab 3.2.0b1: no time limit on a port another app controls
        else:
            dev.pop("adb_port", None)
        self._save()
        self.sync_adb_ports()
        self.hass.async_create_task(self.async_adb_refresh(dev_id))
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    # Einstellungen, die eine Deinstallation überdauern (ohne Kennung, Hardware, Zugang, Laufzeitdaten)
    ARCHIVE_KEYS = ("auto_mode", "base_theme", "bt_proxy", "sendspin", "header", "mode", "night", "off", "target", "theme", "thermostat", "voice",
                    "saver", "density", "screen", "adb_wanted", "adb_port", "adb_minutes", "order", "on_device", "off_device", "wizards",
                    "local_hidden", "offline", "webrtc")

    def archive_settings(self, dev: dict[str, Any]) -> None:
        saved = {k: dev[k] for k in self.ARCHIVE_KEYS if k in dev}
        saved["name"] = dev.get("name")
        net = dev.get("network") or {}
        for k in (f"mac:{net.get('mac')}" if net.get("mac") else None, f"ip:{net.get('ip')}" if net.get("ip") else None):
            if k:
                self.archive[k] = saved

    async def async_save_now(self) -> None:
        await self._store.async_save({"devices": self.devices, "keys": self.keys, "logins": self.logins, "archive": self.archive,
                                     "modes": self.modes, "persons": self.persons})

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"devices": self.devices, "keys": self.keys, "logins": self.logins,
                                              "archive": self.archive, "modes": self.modes, "persons": self.persons}, 5)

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
        if getattr(self, "daynight", None):  # ab 0.51.0 (HP-042): „Automatisch“ gleich nach Quelle setzen
            self.daynight.reset(dev_id)
            self.daynight.async_check()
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

    def bt_proxy_config(self, dev_id: str) -> dict[str, Any]:
        """Auftrag für die App (ab 2.13): ein/aus, Name (Gerätename → ESPHome-Name), MAC des Displays."""
        dev = self.devices.get(dev_id) or {}
        # ab 3.2.2b1: ESPHome-Name (mDNS) bleibt fest, wie beim ersten Einschalten – ändert sich der Bereich,
        # passt er sonst nicht mehr zum ESPHome-Eintrag (device_name). Anzeigename ohne Bereich: HA setzt den
        # Bereich des ESPHome-Geräts selbst davor (sonst „timer_list.kuche_kuche_…“)
        name = dev.get("esp_name") or display_name(self.hass, dev_id, dev)
        if dev and not dev.get("esp_name"):
            dev["esp_name"] = name
            self._save()
        return {"enabled": bool(dev.get("bt_proxy", False)), "name": name,
                "friendly_name": display_name(self.hass, dev_id, dev, area=False),
                "mac": ((dev.get("network") or {}).get("mac") or "").upper()}

    def sendspin_config(self, dev_id: str) -> dict[str, Any]:
        """Auftrag für die App (ab 3.3.3b2, App 3.4.11b2): Sendspin-Player (Music Assistant) ein/aus, Kopplung, Server."""
        dev = self.devices.get(dev_id) or {}
        cfg = sendspin_settings(dev)
        return {**cfg, "name": display_name(self.hass, dev_id, dev, area=False) or "HA Panel"}

    async def async_set_sendspin(self, dev_id: str, **changes: Any) -> None:
        """Sendspin-Einstellungen ändern (enabled, unpaired, server); verbundenes Display bekommt sie sofort."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        cur = sendspin_settings(dev)
        for key, value in changes.items():
            if value is None or key not in SENDSPIN_DEFAULTS:
                continue
            if key == "server":
                value = str(value).strip()[:SENDSPIN_SERVER_MAX]
                if value and not SENDSPIN_SERVER_RE.fullmatch(value):
                    raise DeviceError("sendspin_server_invalid", "Invalid Sendspin server")
            else:
                value = bool(value)
            cur[key] = value
        dev["sendspin"] = {k: v for k, v in cur.items() if v != SENDSPIN_DEFAULTS[k]}
        if not dev["sendspin"]:
            dev.pop("sendspin")
        if not cur["enabled"]:
            self.sendspin.pop(dev_id, None)
        self._save()
        send = self.online.get(dev_id)
        if send is not None:
            send({"type": "set_sendspin", **self.sendspin_config(dev_id)})
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    def webrtc_config(self, dev_id: str) -> dict[str, Any]:
        """Auftrag für die App (ab 3.3.4b3, App 3.4.12b3): WebRTC für Kameras ein/aus."""
        return {"enabled": webrtc_enabled(self.devices.get(dev_id) or {})}

    async def async_set_webrtc(self, dev_id: str, enabled: bool | None = None, action: str | None = None) -> None:
        """WebRTC je Display ein/aus; action download|delete lädt oder löscht das Modul am Display (ohne Einstellung zu ändern)."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        if enabled is not None:
            dev["webrtc"] = {"enabled": bool(enabled)}
            self._save()
        send = self.online.get(dev_id)
        if send is not None:
            msg: dict[str, Any] = {"type": "set_webrtc", **self.webrtc_config(dev_id)}
            if action in WEBRTC_ACTIONS:
                msg["action"] = action
            send(msg)
        elif action is not None:
            raise DeviceError("device_offline", "Display not connected")
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_set_bt_proxy(self, dev_id: str, on: bool) -> None:
        """Bluetooth-Proxy (ESPHome-API) ein/aus (ab 0.54.0, HP-095); verbundenes Display bekommt es sofort."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        dev["bt_proxy"] = bool(on)
        self._save()
        send = self.online.get(dev_id)
        if send is not None:
            send({"type": "set_bt_proxy", **self.bt_proxy_config(dev_id)})
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_local_settings(self, dev_id: str, user_id: str | None, settings: dict[str, Any]) -> None:
        """Einstellungen von der Einstellungsseite des Displays übernehmen (ab 0.40.0).

        Speichert wie die Entitäten, damit HA und die nächste Anmeldung denselben Stand haben; das Display hat sie
        schon angewendet (der Rückauftrag ist für die App ohne Wirkung).
        """
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None or dev_id not in self.online:
            raise DeviceError("device_unknown", "Unknown display")
        if dev.get("user_id") and user_id != dev.get("user_id"):
            raise DeviceError("device_unknown", "Unknown display")
        screen = settings.get("screen")
        if isinstance(screen, dict):
            cfg = {k: v for k, v in screen.items() if k in SCREEN_SETTINGS}
            if cfg:
                dev["screen"] = {**(dev.get("screen") or {}), **cfg}
                self._save()
                async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if "mode" in settings:
            await self.async_set_mode(dev_id, settings["mode"])
        if "theme" in settings:
            await self.async_set_theme(dev_id, settings["theme"])
        if "header" in settings:
            await self.async_set_header(dev_id, settings["header"])
        if "night" in settings:
            dev["night"] = bool(settings["night"])
            self._save()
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
        prev = self.devices.get(dev_id, {})
        entry = {**prev, **info, "last_seen": dt_util.utcnow().isoformat()}
        # ab 0.43.0 (HP-081): Android 11 (XL, X2i) gibt Apps keine MAC; eine früher ermittelte bleibt erhalten
        net = dict(entry.get("network") or {})
        old_mac = (prev.get("network") or {}).get("mac")
        if not net.get("mac") and old_mac:
            net["mac"] = old_mac
            entry["network"] = net
        restored = False
        if is_new:
            # ab 0.53.6: Einstellungen eines früher deinstallierten Displays (gleiche MAC bzw. IP) übernehmen
            for k in (f"mac:{net.get('mac')}" if net.get("mac") else None, f"ip:{net.get('ip')}" if net.get("ip") else None):
                if k and k in self.archive:
                    saved = self.archive.pop(k)
                    for other in [a for a, v in self.archive.items() if v is saved or v == saved]:
                        self.archive.pop(other, None)
                    entry = {**saved, **entry}
                    restored = True
                    _LOGGER.info("Einstellungen von %s übernommen (%s)", saved.get("name") or "Display", k)
                    break
        if is_new and not restored:
            # ab 3.3.3: wirklich neues Display (keine übernommenen Einstellungen) → Grundeinstellungen-Assistent anbieten
            entry["setup_pending"] = True
        if is_new and "update_channel" not in entry:
            # ab 3.0.0b3: neues Display übernimmt den Update-Kanal der übrigen (gespeicherte Einstellungen gehen vor)
            from .dist import default_channel  # noqa: PLC0415

            entry["update_channel"] = default_channel(self.devices)
        if dev_id in self.setup_targets:
            entry["target"] = self.setup_targets.pop(dev_id)
        # ab 3.1.8b3: im Einrichtungsassistenten gewählter adb-Port (z. B. 5556 neben Glassworks)
        from . import adb as adb_mod  # noqa: PLC0415

        if not entry.get("adb_port") and adb_mod.setup_port(net.get("ip")):
            entry["adb_port"] = adb_mod.setup_port(net.get("ip"))
        # Soll-Dashboard liegt in der Integration; beim ersten Kontakt übernimmt sie das der App
        if not entry.get("target"):
            entry["target"] = info.get("dashboard") or ""
        self.devices[dev_id] = entry
        self.online[dev_id] = send
        if self.revive is not None:
            self.revive.back(dev_id)
        if self.conn is not None:
            self.conn.back(dev_id)
        self._save()
        self.sync_adb_ports()
        self._sync_sw_version(dev_id, entry.get("app_version"), entry.get("model"))
        if is_new:
            async_dispatcher_send(self.hass, SIGNAL_NEW_DEVICE, dev_id)
        elif display_device(self.hass, dev_id) is None:
            # ab 3.0.1rc3 (HP-140): bekannt, aber HA-Gerät fehlt (gelöscht) – Gerät und Entitäten neu anlegen
            async_dispatcher_send(self.hass, SIGNAL_NEW_DEVICE, dev_id, True)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if entry["target"] and entry["target"] != info.get("dashboard"):
            self.hass.async_create_task(self._push_target(dev_id))
        if not net.get("mac"):
            self.hass.async_create_task(self.async_learn_mac(dev_id))
        # Funktionen abgewählt → sofort
        if entry.get("off"):
            self.push_features(dev_id)
        elif entry.get("local_hidden") or entry.get("offline") or (entry.get("hardware") or {}).get("relays") \
                or (entry.get("thermostat") or {}).get("enabled"):
            # ab 3.3.4a1: Name/Symbol der Relais für die Lokale Steuerung, nach der Anmeldeantwort
            self.hass.async_create_task(self._push_features_later(dev_id))
        if entry.get("thermostat"):
            self.push_thermostat(dev_id)
        if entry.get("voice"):
            self.push_voice(dev_id)
        if entry.get("saver"):
            self.push_saver(dev_id)
        # ab 2.4.0 (HP-118): Anwesenheit (nur wenn eingeschaltet)
        if getattr(self, "presence", None) is not None and (entry.get("presence") or {}).get("enabled"):
            self.presence.push(dev_id)
        # ab 2.4.1b2 (HA-Panel#15): NSPanel Pro – eWeLink launcher in the background (Zigbee/Matter), once per boot
        if MODEL_VENDORS.get(str(entry.get("model") or "")) == "Sonoff" and entry.get("app") != "stargate":
            self.hass.async_create_task(self._original_background(dev_id))
        # ab 2.4.1 (HA-Panel#15): NSPanel Pro 86 Gen2 – relay nodes are root-only after every boot
        if entry.get("model") == "NSPanelProGen2" and not (entry.get("hardware") or {}).get("relays"):
            self.hass.async_create_task(self.async_nspanel_relays(dev_id))
        # ab 2.4.6b2 (Int#32): Shelly – Android's own sleep must not compete with HA Panel (dimmed/black X1i)
        # ab 3.1.4b8: only once after install / switching to HA Panel, previous values saved (android_sleep.py)
        self.android_sleep_off_later(dev_id)
        if is_shelly(entry) and entry.get("app") != "stargate":
            # ab 3.0.1b5: Stargate's own brightness automation keeps running in the background – off while HA Panel runs
            self.hass.async_create_background_task(self.async_stargate_quiet(dev_id), f"hapanel stargate ui {dev_id}")
        # ab 3.0.1b8: Protokoll „ausführlich“, solange HAs Debug-Protokollierung für HA Panel an ist
        from . import debuglog

        if debuglog.enabled():
            debuglog.push(self, dev_id)
        # ab 1.3.0 auch für die Tastenbelegung (Werkseinstellung Ein/Aus-Taste)
        # ab 2.4.7b6 (HP-115): push_gestures ergänzt einmalig die Schoner-Geste (2 Finger nach unten); ohne gespeicherte
        # Liste bringt die App (ab 2.54b5) sie selbst mit
        if isinstance(entry.get("gesture_combos"), list) or isinstance(entry.get("key_actions"), list) or "power" in ((entry.get("hardware") or {}).get("buttons") or []):
            self.push_gestures(dev_id)

    # --- MAC (ab 0.43.0, HP-081) ---
    # Ab Android 11 (XL, X2i) liefert NetworkInterface.hardwareAddress Apps keine MAC. Die Integration ermittelt sie
    # dann selbst: zuerst aus der ARP-Tabelle des HA-Hosts, sonst per adb (/sys/class/net/wlan0/address), sobald
    # Port 5555 lauscht. Die MAC wird gespeichert und als Geräteverbindung eingetragen.

    def _has_mac(self, dev_id: str) -> bool:
        return bool(((self.devices.get(dev_id) or {}).get("network") or {}).get("mac"))

    async def async_learn_mac(self, dev_id: str, via_adb: bool = False) -> str | None:
        dev = self.devices.get(dev_id)
        host = ((dev or {}).get("network") or {}).get("ip")
        if not dev or not host or self._has_mac(dev_id):
            return None
        mac = await self.hass.async_add_executor_job(arp_mac, host)
        if not mac and via_adb:
            from . import adb as adb_mod  # noqa: PLC0415

            try:
                out = await adb_mod.async_shell(self.hass, host, "cat /sys/class/net/wlan0/address", timeout=10)
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("MAC per adb von %s nicht lesbar: %s", dev_id, err)
                out = ""
            mac = valid_mac(out)
        if not mac:
            return None
        dev["network"] = {**(dev.get("network") or {}), "mac": mac}
        self._save()
        self._apply_mac(dev_id, mac)
        _LOGGER.info("MAC von %s ermittelt: %s", dev_id, mac)
        return mac

    def _apply_mac(self, dev_id: str, mac: str) -> None:
        device = display_device(self.hass, dev_id)
        if device is None:
            return
        conn = (dr.CONNECTION_NETWORK_MAC, dr.format_mac(mac))
        if conn in device.connections:
            return
        try:
            add_connection(self.hass, device, conn)
        except Exception as err:  # noqa: BLE001 - z. B. DeviceConnectionCollisionError (MAC an anderem Gerät)
            _LOGGER.warning("MAC %s für %s nicht eintragbar: %s", mac, dev_id, err)

    def _sync_sw_version(self, dev_id: str, version: str | None, model: str | None = None) -> None:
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
        if device is None:
            return
        changes: dict[str, str] = {}
        if device.sw_version != version:
            changes["sw_version"] = version
        # ab 0.50.1: lesbarer Modellname (Pegasus → Wall Display X2 …)
        name = model_name(model)
        if name and device.model != name:
            changes["model"] = name
        # ab 0.58.0 (HP-104): Gerätename „Pegasus“/„Blake“/„Jenna“ (Android-Codename) → „Shelly Wall Display …“
        label = device_label(device.name)
        if label != device.name:
            changes["name"] = label
        if changes:
            reg.async_update_device(device.id, **changes)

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

    async def async_set_auto_mode(self, dev_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        """Quelle für „Automatisch“ (ab 0.51.0, HP-042): switch | sun | times (+ dark/light HH:MM)."""
        from . import daynight

        await self.async_load()
        if dev_id not in self.devices:
            raise DeviceError("device_unknown", "Unknown display")
        cfg = {**daynight.config(self.devices[dev_id]), **daynight.validate(changes)}
        self.devices[dev_id]["auto_mode"] = cfg
        self._save()
        if getattr(self, "daynight", None):
            self.daynight.reset(dev_id)
            self.daynight.async_check()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        return cfg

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
        cfg = {k: v for k, v in changes.items() if k not in ("on", "saver")}
        if cfg:
            self.devices[dev_id]["screen"] = {**(self.devices[dev_id].get("screen") or {}), **cfg}
            self._save()
        if dev_id not in self.online:
            if "on" in changes or "saver" in changes:
                raise DeviceError("device_offline", "Display is not connected")
            return
        await self.async_request(dev_id, {"type": "set_screen", **changes}, timeout=10)
        # ab 0.51.2: Zustand gleich übernehmen (die Meldung der App kommt erst ~300 ms später; vorher sprang die
        # Seitenleiste auf den alten Wert zurück)
        if cfg and dev_id in self.screen:
            self.screen[dev_id] = {**self.screen[dev_id], **cfg}
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_set_relay(self, dev_id: str, relay: int, on: bool) -> None:
        """Relais des Displays schalten (ab 0.36.0, HP-040; relay ab 0). Zustand meldet die App danach per „hw“."""
        if dev_id not in self.online:
            raise DeviceError("device_offline", "Display is not connected")
        if (self.devices.get(dev_id) or {}).get("model") == "NSPanelProGen2":
            # ab 2.4.1b2 (HA-Panel#15): driver node written by root via adb; the app only reads the state
            res = {"ok": await self._gen2_relay_adb(dev_id, relay, on)}
        else:
            res = await self.async_request(dev_id, {"type": "set_relay", "relay": relay, "on": on}, timeout=10)
        if not res.get("ok"):
            raise DeviceError("relay_failed", "Relay could not be switched")
        relays = list((self.hw.get(dev_id) or {}).get("relays") or [])
        if 0 <= relay < len(relays):
            relays[relay] = on
            self.hw.setdefault(dev_id, {})["relays"] = relays
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_set_led(self, dev_id: str, led: int, on: bool) -> None:
        """Tasten-LED des XL schalten (ab 3.2.0b1, App ab 3.4b1; led ab 0). Zustand meldet die App per „hw“."""
        if dev_id not in self.online:
            raise DeviceError("device_offline", "Display is not connected")
        res = await self.async_request(dev_id, {"type": "set_led", "led": led, "on": on}, timeout=10)
        if not res.get("ok"):
            raise DeviceError("led_failed", "LED could not be switched")
        leds = list((self.hw.get(dev_id) or {}).get("leds") or [])
        if 0 <= led < len(leds):
            leds[led] = on
            self.hw.setdefault(dev_id, {})["leds"] = leds
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    # --- Konfiguration (ab 0.45.0, HP-084/HP-086) ---

    def push_features(self, dev_id: str) -> None:
        """Abgewählte Funktionen ans Display (App ab 1.93 liest/meldet sie nicht mehr; ältere Apps ignorieren es)."""
        send = self.online.get(dev_id)
        if send is not None:
            off = list((self.devices.get(dev_id) or {}).get("off") or [])
            # ab 3.3.4a1: Lokale Steuerung am Display – ausgeblendete Relais, Name und Symbol der Schalter aus HA
            send({"type": "set_features", "off": off, "local": self.local_relays(dev_id)})
            # ab 2.1.1: deselected camera must not keep running without its switch (App 2.37 knows set_camera)
            if "camera" in off and (self.hw.get(dev_id) or {}).get("cam_on"):
                send({"type": "set_camera", "enabled": False})

    async def _push_features_later(self, dev_id: str) -> None:
        await asyncio.sleep(1)
        self.push_features(dev_id)

    def local_relays(self, dev_id: str) -> dict[str, Any]:
        """Relais für die Lokale Steuerung der App (ab 3.3.4a1): ausgeblendete Relais und Name/Symbol der Schalter."""
        from homeassistant.helpers import entity_registry as er
        dev = self.devices.get(dev_id) or {}
        reg = er.async_get(self.hass)
        names: dict[str, str] = {}
        icons: dict[str, str] = {}
        hw = dev.get("hardware")
        count = int(hw.get("relays") or 0) if isinstance(hw, dict) else 0
        for n in range(1, count + 1):
            key = f"relay_{n}"
            eid = reg.async_get_entity_id("switch", DOMAIN, f"{dev_id}_{key}")
            st = self.hass.states.get(eid) if eid else None
            ent = reg.async_get(eid) if eid else None
            name = st.attributes.get("friendly_name") if st else None
            if isinstance(name, str) and name:
                names[key] = name
            icon = (ent.icon if ent else None) or (st.attributes.get("icon") if st else None)
            if isinstance(icon, str) and icon:
                icons[key] = icon
        return {"hidden": list(dev.get("local_hidden") or []), "names": names, "icons": icons, "offline": offline_config(dev)}

    async def async_set_local(self, dev_id: str, hidden: list[str] | None = None, offline_mode: str | None = None,
                              offline_wake: bool | None = None) -> None:
        """Lokale Steuerung (ab 3.3.4a1): Relais ausblenden; ab 3.3.4b1 auch „Bei HA-Ausfall“ (unabhängig vom Thermostat)."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        if hidden is not None:
            dev["local_hidden"] = sorted({str(f) for f in hidden if str(f).startswith("relay_")})
        if offline_mode is not None or offline_wake is not None:
            cur = offline_config(dev)
            if offline_mode in OFFLINE_MODES:
                cur["mode"] = offline_mode
            if offline_wake is not None:
                cur["wake"] = bool(offline_wake)
            dev["offline"] = cur
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        self.push_features(dev_id)

    async def async_set_local_hidden(self, dev_id: str, hidden: list[str]) -> None:
        await self.async_set_local(dev_id, hidden=hidden)

    async def async_set_off(self, dev_id: str, off: list[str]) -> None:
        """Funktionen abwählen (HP-086): Entitäten verschwinden (SIGNAL_PROVIDERS), die App bekommt die Liste."""
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        off = sorted({str(f) for f in off})
        if off == sorted(dev.get("off") or []):
            return
        dev["off"] = off
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_PROVIDERS, dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        self.push_features(dev_id)

    # --- Thermostat auf dem Display (ab 0.45.0, HP-083, thermostat.py) ---

    def push_thermostat(self, dev_id: str) -> None:
        """Konfiguration ans verbundene Display (App ab 1.93; ältere Apps ignorieren den Auftrag)."""
        from . import thermostat

        send = self.online.get(dev_id)
        dev = self.devices.get(dev_id)
        if send is not None and dev is not None and (dev.get("thermostat") or {}).get("enabled") is not None:
            send(thermostat.payload(self.hass, dev_id, dev))

    async def async_set_thermostat_config(self, dev_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        """Konfiguration ändern (Seitenleiste „HA Panel“ bzw. Display). Prüft Zeitplan und Sensor, liefert den neuen Stand."""
        from . import thermostat

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        cfg = thermostat.config(dev)
        old_enabled, old_relay = cfg["enabled"], cfg["relay"]
        for key in ("enabled", "offline_front"):
            if key in changes:
                cfg[key] = bool(changes[key])
        if "relay" in changes:
            cfg["relay"] = max(0, int(changes["relay"]))
        for key in ("hysteresis", "min_temp", "max_temp"):
            if key in changes:
                cfg[key] = float(changes[key])
        if "temp_offset" in changes:
            cfg["temp_offset"] = round(max(-10.0, min(10.0, float(changes["temp_offset"] or 0))), 1)  # ab 3.1.1b6: ±10
        if "presets" in changes:
            cfg["presets"] = {p: float((changes["presets"] or {}).get(p, cfg["presets"][p])) for p in thermostat.TEMPS}
        if changes.get("default") in thermostat.PRESETS:
            cfg["default"] = changes["default"]
        if changes.get("schedule_source") in ("own", "helper"):
            cfg["schedule_source"] = changes["schedule_source"]
        if "helper" in changes:
            cfg["helper"] = str(changes["helper"] or "")
        if "schedule" in changes:
            cfg["schedule"] = thermostat.clean_schedule(changes["schedule"])
        if "sensor" in changes:
            cfg["sensor"] = str(changes["sensor"] or "")
            cfg["mac"], cfg["kind"] = thermostat.sensor_source(self.hass, cfg["sensor"])
            # eingebauter Sensor als Quelle: darf nicht abgewählt sein (HP-086)
            if cfg["sensor"] == thermostat.DISPLAY_SENSOR and "temperature" in (dev.get("off") or []):
                dev["off"] = [f for f in dev["off"] if f != "temperature"]
                async_dispatcher_send(self.hass, SIGNAL_PROVIDERS, dev_id)
                self.push_features(dev_id)
        dev["thermostat"] = {k: v for k, v in cfg.items() if k != "entity_id"}
        self._save()
        if cfg["enabled"] != old_enabled or cfg["relay"] != old_relay:
            async_dispatcher_send(self.hass, SIGNAL_PROVIDERS, dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        async_dispatcher_send(self.hass, f"{DOMAIN}_thermostat_config")
        self.push_thermostat(dev_id)
        if cfg["enabled"] and not old_enabled:
            self.hass.async_create_task(self._grant_ble(dev_id))
        return cfg

    async def _grant_ble(self, dev_id: str) -> None:
        """BLE-Suche braucht unter Android den Standort (Recht und Standortdienst); einmalig per adb setzen."""
        from .installer import PANEL_PACKAGE

        try:
            await self._async_adb_cmd(dev_id, f"pm grant {PANEL_PACKAGE} android.permission.ACCESS_FINE_LOCATION; "
                                              f"pm grant {PANEL_PACKAGE} android.permission.ACCESS_COARSE_LOCATION; "
                                              "settings put secure location_providers_allowed +gps,network; "
                                              "settings put secure location_mode 3")
        except Exception as err:  # noqa: BLE001 – Display ohne adb: Hinweis im Protokoll, App meldet fehlendes Recht
            _LOGGER.warning("BLE-Rechte für %s nicht gesetzt: %s", dev_id, err)

    async def async_set_thermostat(self, dev_id: str, **changes: Any) -> None:
        """Betrieb am Display ändern: mode (heat/off), preset (schedule/comfort/eco/sleep/away), target (°C)."""
        if dev_id not in self.online:
            raise DeviceError("device_offline", "Display is not connected")
        res = await self.async_request(dev_id, {"type": "set_thermostat", **changes}, timeout=10)
        if not res.get("ok"):
            raise DeviceError("thermostat_failed", "Thermostat did not accept the change")

    # --- Bildschirmschoner (ab 0.55.0, HP-043, saver.py) ---

    def push_saver(self, dev_id: str) -> None:
        """Schoner-Einstellungen ans Display (App ab 2.16; ältere Apps ignorieren den Auftrag)."""
        from . import saver

        send = self.online.get(dev_id)
        dev = self.devices.get(dev_id)
        if send is not None and dev is not None:
            send(saver.payload(dev))

    async def async_set_saver_config(self, dev_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        """Bildschirmschoner ändern (Schlüssel wie saver.DEFAULTS). Liefert den neuen Stand."""
        from . import saver

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        was = saver.config(dev)["enabled"]
        cfg = saver.normalize({**saver.config(dev), **{k: v for k, v in changes.items() if k in saver.DEFAULTS}})
        dev["saver"] = cfg
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        # ab 0.59.0: Schalter „Bildschirmschoner“ gibt es nur bei eingeschaltetem Schoner
        if cfg["enabled"] != was:
            async_dispatcher_send(self.hass, SIGNAL_PROVIDERS, dev_id)
        self.push_saver(dev_id)
        return cfg

    # --- Anwesenheit (ab 2.4.0, HP-118, presence.py) und Akkuautomatik (HP-117, battery.py) ---

    async def async_set_presence_config(self, dev_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        """Anwesenheit ändern (Schlüssel wie presence.DEFAULTS); Display bekommt den neuen Stand sofort."""
        from . import presence

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        cfg = presence.normalize({**presence.config(dev), **presence.validate(changes)})
        dev["presence"] = cfg
        self._save()
        if getattr(self, "presence", None) is not None:
            self.presence.refresh()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        return cfg

    async def async_set_battery_config(self, dev_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        """Akkuautomatik ändern (Schlüssel wie battery.DEFAULTS) und gleich prüfen."""
        from . import battery

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        cfg = battery.normalize({**battery.config(dev), **battery.validate(changes)})
        dev["battery_auto"] = cfg
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        return cfg

    # --- Gesten-Builder (ab 0.61.0, HP-108, gestures.py) ---

    async def async_set_keys(self, dev_id: str, keys: Any) -> list[dict[str, Any]]:
        """ab 1.3.0: Tastenbelegung ersetzen (Konfigseite) und ans Display senden."""
        from . import gestures

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        dev["key_actions"] = gestures.normalize_keys(keys)
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        self.push_gestures(dev_id)
        return dev["key_actions"]

    def push_gestures(self, dev_id: str) -> None:
        """Kombinationen ans Display (App ab 2.29; ältere Apps ignorieren den Auftrag)."""
        from . import gestures

        send = self.online.get(dev_id)
        dev = self.devices.get(dev_id)
        if dev is not None and (gestures.add_saver_default(dev) | gestures.move_saver(dev)):
            self._save()
        if send is not None and dev is not None:
            send(gestures.payload(dev))

    async def async_set_gestures(self, dev_id: str, combos: Any, from_display: bool = False) -> list[dict[str, Any]]:
        """Kombinationen ersetzen (Konfigseite oder App). Liefert die gespeicherte Liste."""
        from . import gestures

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        # ab 3.2.9a12: die App kennt nur ihre Dashboard-Gesten – die Schoner-Gesten bleiben erhalten
        keep = [c for c in gestures.config(dev) if c.get("where") == "saver"] if from_display else []
        dev["gesture_combos"] = gestures.normalize([*(combos if isinstance(combos, list) else []), *keep])
        dev["gesture_saver_moved"] = True
        # ab 2.4.7b6: selbst gesetzte Liste gilt, die Schoner-Geste wird danach nicht mehr ergänzt
        dev["gesture_saver_default"] = True
        # Ereignistypen der Entität „Geste“ = Namen der Kombinationen mit Aktion „ha“
        hw = dict(dev.get("hardware") or {})
        hw["gestures"] = [c["name"] for c in dev["gesture_combos"] if c["action"] == "ha"]
        dev["hardware"] = hw
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if not from_display:
            self.push_gestures(dev_id)
        return dev["gesture_combos"]

    # --- Sprachassistent (ab 0.46.0, HP-085, assist_satellite.py) ---

    @callback
    def esp_mode_changed(self, dev_id: str) -> None:
        """ab 3.2.2b1: Sprache wechselt zwischen ESPHome und HA Panel – Entitäten abgleichen, voice_config neu."""
        from . import esphome_voice

        async_dispatcher_send(self.hass, SIGNAL_PROVIDERS, dev_id)
        esphome_voice.async_check(self.hass, self, dev_id)  # eigene Entitäten weg bzw. da: IDs umbenennen
        self.push_voice(dev_id)

    def push_voice(self, dev_id: str) -> None:
        """Aktivwort-Einstellungen ans Display (App ab 1.94; ältere Apps ignorieren den Auftrag)."""
        from . import assist_satellite

        send = self.online.get(dev_id)
        dev = self.devices.get(dev_id)
        if send is not None and dev is not None:
            from .esphome_voice import esp_mode

            from .voice_timer_end import timer_entities

            msg = assist_satellite.payload(dev, esp_mode(self.hass, dev))
            # ab 3.2.8b3: Timer-Liste des Displays (App 3.4.7b5: Tippen auf den Timer bei ESPHome-Timern)
            ents = timer_entities(self.hass, dev_id, dev)
            msg["config"]["timer_entity"] = ents[0] if ents else ""
            send(msg)

    async def async_set_voice_config(self, dev_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        """Sprachassistent ändern: enabled, wake_word, sensitivity (0–100), sound, tone, tone_volume, custom_url, … Liefert den neuen Stand."""
        from . import assist_satellite

        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        cfg = assist_satellite.config(dev)
        old_enabled = cfg["enabled"]
        # ab 3.2.8rc2: „Klingelt auf“ setzt Display-Ton und Timer-Ende-Ziel gemeinsam (timer_sounds.ring_at_changes)
        if "timer_ring_at" in changes:
            from . import timer_sounds

            changes = {**changes, **timer_sounds.ring_at_changes(str(changes["timer_ring_at"]), {**cfg, **changes})}
        for key in ("enabled", "sound", "paused"):
            if key in changes:
                cfg[key] = bool(changes[key])
        # ab 3.1.8b1 (Int#59): eigenes Aktivwort per Manifest-URL (leer = aus); erst die URL, dann die Wahl
        if "custom_url" in changes:
            cfg["custom_url"] = assist_satellite.clean_url(changes["custom_url"])
            if changes["custom_url"] and not cfg["custom_url"]:
                raise ValueError("Wake word URL must start with / or http(s)://")
        words = assist_satellite.wake_words(dev, cfg["custom_url"])
        if changes.get("wake_word") in words:
            cfg["wake_word"] = changes["wake_word"]
        if "sensitivity" in changes:
            cfg["sensitivity"] = max(0, min(100, int(changes["sensitivity"])))
        # ab 3.0.2b1 (HA-Panel#48): Ton und Lautstärke beim Aktivwort
        if changes.get("tone") in assist_satellite.TONES:
            cfg["tone"] = changes["tone"]
        if "tone_volume" in changes:
            cfg["tone_volume"] = max(0, min(100, int(changes["tone_volume"])))
        # ab 3.2.8rc4: Ton nach dem Sprechen
        if changes.get("think_tone") in assist_satellite.THINK_TONES:
            cfg["think_tone"] = changes["think_tone"]
        if "think_tone_volume" in changes:
            cfg["think_tone_volume"] = max(0, min(100, int(changes["think_tone_volume"])))
        # ab 3.0.2b2: optischer Hinweis und Farbe
        # ab 3.0.2b5: zweites Aktivwort (off = nur eines)
        if changes.get("wake_word_2") in (*words, "off"):
            cfg["wake_word_2"] = changes["wake_word_2"]
        if "sensitivity_2" in changes:
            cfg["sensitivity_2"] = max(0, min(100, int(changes["sensitivity_2"])))
        if changes.get("tone_2") in assist_satellite.TONES:
            cfg["tone_2"] = changes["tone_2"]
        if "tone_volume_2" in changes:
            cfg["tone_volume_2"] = max(0, min(100, int(changes["tone_volume_2"])))
        if changes.get("color_2") in assist_satellite.COLORS:
            cfg["color_2"] = changes["color_2"]
        if cfg["wake_word_2"] == cfg["wake_word"]:
            cfg["wake_word_2"] = "off"
        # URL gelöscht: eigenes Wort fällt auf das eingebaute bzw. „aus“ zurück
        if cfg["wake_word"] not in words:
            cfg["wake_word"] = assist_satellite.DEFAULTS["wake_word"]
        if cfg["wake_word_2"] not in (*words, "off"):
            cfg["wake_word_2"] = "off"
        if changes.get("visual") in assist_satellite.VISUALS:
            cfg["visual"] = changes["visual"]
        if changes.get("color") in assist_satellite.COLORS:
            cfg["color"] = changes["color"]
        # ab 3.2.6b9: Leuchtrand am Ende eines Sprach-Timers (App 3.4.6rc2)
        if "timer_edge" in changes:
            cfg["timer_edge"] = bool(changes["timer_edge"])
        if "timer_end" in changes:
            cfg["timer_end"] = bool(changes["timer_end"])
        # ab 3.2.7b3: Timer anderer Displays zeigen (timer_mirror.py)
        if "timer_mirror" in changes:
            cfg["timer_mirror"] = bool(changes["timer_mirror"])
        # ab 3.2.8rc2: Timer anderer Displays klingeln hier nur bei Anwesenheit (presence.py)
        if "timer_mirror_presence" in changes:
            cfg["timer_mirror_presence"] = bool(changes["timer_mirror_presence"])
        if "timer_origin_presence" in changes:
            cfg["timer_origin_presence"] = bool(changes["timer_origin_presence"])
        if "timer_mirror_room" in changes:
            cfg["timer_mirror_room"] = bool(changes["timer_mirror_room"])
        # ab 3.2.8rc4: Timer anderer Dienste (timer_sources.py)
        if "timer_sources" in changes:
            from . import timer_sources as _tsrc

            cfg["timer_sources"] = await _tsrc.async_allowed(self.hass, _tsrc.clean(changes["timer_sources"]),
                                                             _tsrc.clean(cfg.get("timer_sources")))
        # ab 3.2.7b1: Ton am Display beim Timer-Ende (aus, System, Wecker, Töne des Sprachassistenten)
        if changes.get("timer_sound") in assist_satellite.TIMER_SOUNDS:
            cfg["timer_sound"] = changes["timer_sound"]
        if changes.get("timer_sound_keep") in assist_satellite.TIMER_SOUNDS and changes["timer_sound_keep"] != "off":
            cfg["timer_sound_keep"] = changes["timer_sound_keep"]
        if changes.get("timer_ring") in assist_satellite.TIMER_RINGS:
            cfg["timer_ring"] = changes["timer_ring"]
        # ab 3.2.8rc2: eigene Tondatei (/local/…, /media/…, http(s))
        if "timer_sound_url" in changes:
            from . import timer_sounds as _ts

            cfg["timer_sound_url"] = _ts.custom_url({"timer_sound_url": str(changes["timer_sound_url"] or "")[:500]})
        # ab 3.2.8b8: Ausgabe auf einem Lautsprecher (speaker.py)
        if "speaker" in changes:
            sp = str(changes["speaker"] or "")
            cfg["speaker"] = sp if sp.startswith("media_player.") else ""
        if "speaker_ring_volume" in changes:  # ab 3.2.8rc3, 0 = wie der Player
            cfg["speaker_ring_volume"] = assist_satellite.clamp_int(changes["speaker_ring_volume"], 0, 100)
        from . import speaker as _speaker

        for key, allowed in (("speaker_voice", _speaker.TARGETS), ("speaker_timer", _speaker.TARGETS),
                             ("speaker_timer_kind", _speaker.TIMER_KINDS), ("speaker_chime", _speaker.CHIMES),
                             ("speaker_timer_chime", _speaker.TIMER_CHIMES)):
            if changes.get(key) in allowed:
                cfg[key] = changes[key]
        # ab 3.2.1b1 (Int#64): Mikrofon-Aufbereitung in HA (Verstärkung, Rauschunterdrückung, Lautstärke)
        if "auto_gain" in changes:
            cfg["auto_gain"] = assist_satellite.clamp_int(changes["auto_gain"], 0, assist_satellite.AUTO_GAIN_MAX)
        if changes.get("noise_suppression") in assist_satellite.NOISE:
            cfg["noise_suppression"] = changes["noise_suppression"]
        if "display_gain_db" in changes:
            cfg["display_gain_db"] = assist_satellite.clamp_int(changes["display_gain_db"], 0, 15)
        if "mic_volume" in changes:
            cfg["mic_volume"] = assist_satellite.clamp_int(changes["mic_volume"], assist_satellite.MIC_VOLUME_MIN,
                                                           assist_satellite.MIC_VOLUME_MAX)
        dev["voice"] = cfg
        self._save()
        assist_satellite.async_custom_repair(self.hass, dev_id, display_name(self.hass, dev_id, dev), dev)
        if cfg["enabled"] != old_enabled:
            async_dispatcher_send(self.hass, SIGNAL_PROVIDERS, dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        self.push_voice(dev_id)
        if changes.get("timer_mirror"):
            from .timer_mirror import get_mirror

            get_mirror(self.hass).sync(dev_id)
        if "custom_url" in changes:
            # ab 3.2.2b1: im ESPHome-Modus neues eigenes Wort gleich nach /config/custom_wake_words
            from . import esphome_voice

            if esphome_voice.esp_mode(self.hass, dev):
                self.hass.async_create_task(esphome_voice._copy_custom(self.hass, self, dev_id))
        if cfg["enabled"] and not old_enabled:
            self.hass.async_create_task(self._grant_mic(dev_id))
        return cfg

    async def _grant_mic(self, dev_id: str) -> None:
        """Mikrofon-Recht einmalig per adb (ältere Installationen; neue bekommen es mit START_RIGHTS)."""
        from .installer import PANEL_PACKAGE

        try:
            await self._async_adb_cmd(dev_id, f"pm grant {PANEL_PACKAGE} android.permission.RECORD_AUDIO")
        except Exception as err:  # noqa: BLE001 – Display ohne adb: App meldet fehlendes Recht
            _LOGGER.warning("Mikrofon-Recht für %s nicht gesetzt: %s", dev_id, err)

    # --- Neustart (ab 0.43.0, HP-080) ---

    async def async_restart_app(self, dev_id: str) -> None:
        """App neu starten: über die App (Auftrag restart_app, ab App 1.89), sonst per adb (Prozess beenden, starten)."""
        if dev_id in self.online:
            try:
                res = await self.async_request(dev_id, {"type": "restart_app"}, timeout=5)
                if res.get("ok"):
                    return
            except (DeviceError, TimeoutError):
                pass
        await self._async_adb_cmd(dev_id, f"am force-stop {APP_PACKAGE}; sleep 1; "
                                          f"monkey -p {APP_PACKAGE} -c android.intent.category.LAUNCHER 1")

    async def async_open_android_settings(self, dev_id: str) -> None:
        """Android settings on the display (ab 2.2.3, #28): via the app (open_android_settings, ab App 2.43), else adb."""
        if dev_id in self.online:
            try:
                res = await self.async_request(dev_id, {"type": "open_android_settings"}, timeout=5)
                if res.get("ok"):
                    return
            except (DeviceError, TimeoutError):
                pass
        await self._async_adb_cmd(dev_id, "am start -a android.settings.SETTINGS")

    async def _original_background(self, dev_id: str) -> None:
        from . import switchover  # noqa: PLC0415

        try:
            await switchover.async_original_background(self.hass, dev_id)
        except Exception as err:  # noqa: BLE001 – no adb: eWeLink stays as it is
            _LOGGER.warning("eWeLink background start for %s failed: %s", dev_id, err)

    async def _gen2_relay_adb(self, dev_id: str, relay: int, on: bool) -> bool:
        """ab 2.4.1b2: NSPanel Pro 86 Gen2 – switch the relay as root via adb (the app may not write the driver node)."""
        from .installer import NSPANEL_RELAY_NODES  # noqa: PLC0415

        if not 0 <= relay < len(NSPANEL_RELAY_NODES):
            return False
        node = NSPANEL_RELAY_NODES[relay]
        try:
            await self._async_adb_cmd(dev_id, f"echo {1 if on else 0} > {node}")
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Relay %s of %s via adb failed: %s", relay + 1, dev_id, err)
            return False
        return True

    async def async_nspanel_relays(self, dev_id: str) -> None:
        """NSPanel Pro 86 Gen2 (ab 2.4.1): make the relay nodes writable for the app (adb, root). The app reports the
        relays with its next state message; the switch entities follow from the changed hardware."""
        from .installer import NSPANEL_RELAY_CMD  # noqa: PLC0415

        try:
            await self._async_adb_cmd(dev_id, NSPANEL_RELAY_CMD)
        except Exception as err:  # noqa: BLE001 – no adb: relays stay hidden
            _LOGGER.warning("NSPanel relays for %s not enabled: %s", dev_id, err)

    @callback
    def android_sleep_off_later(self, dev_id: str) -> None:
        """Shelly Wall Displays and NSPanel Pro: Android's sleep off, unless already done (values saved)."""
        entry = self.devices.get(dev_id) or {}
        sonoff = MODEL_VENDORS.get(str(entry.get("model") or "")) == "Sonoff"
        if (is_shelly(entry) or sonoff) and entry.get("app") != "stargate" and android_sleep.KEY not in entry \
                and dev_id not in self._sleep_pending:
            self._sleep_pending.add(dev_id)
            self.hass.async_create_background_task(self.async_android_sleep_off(dev_id), f"hapanel android sleep {dev_id}")

    async def async_android_sleep_off(self, dev_id: str) -> None:
        """ab 2.4.6b2 (Int#32): Android's screen timeout to maximum and "stay awake while charging" on, so only
        HA Panel (light „Screen“, auto off, screensaver) turns the display off. ab 3.1.4b8: once after install or
        switching to HA Panel; the previous values are saved in the device entry and written back when switching
        away or uninstalling (android_sleep.py). Only while the screen is on: when the app turned it off via the
        timeout (no goToSleep) the current values are the app's own. Shelly Stargate's own display automation is
        switched off separately (async_stargate_quiet, ab 3.0.1b5)."""
        try:
            await self._async_android_sleep_off(dev_id)
        finally:
            self._sleep_pending.discard(dev_id)

    async def _async_android_sleep_off(self, dev_id: str) -> None:
        await asyncio.sleep(ANDROID_SLEEP_DELAY)  # first state message of the app (screen on/off)
        dev = self.devices.get(dev_id)
        if dev is None or android_sleep.KEY in dev:
            return
        if not (self.screen.get(dev_id) or {}).get("on", True):
            _LOGGER.info("Android sleep of %s: screen off, retried with the next connect", dev_id)
            return
        try:
            # adb_open switches adb on for the command if the app may (once per install/switch)
            vals = android_sleep.parse(await self._async_adb_cmd(dev_id, android_sleep.CHECK_CMD))
            if vals is None or android_sleep.app_sleeping(vals):
                _LOGGER.info("Android sleep of %s not read (%s), retried with the next connect", dev_id, vals)
                return
            if not android_sleep.is_off(vals):
                await self._async_adb_cmd(dev_id, android_sleep.OFF_CMD)
            if android_sleep.save(dev, (dev.get("network") or {}).get("ip"), vals):
                self._save()
            _LOGGER.info("Android sleep of %s off (saved timeout %s, stay awake %s)", dev_id, *dev[android_sleep.KEY])
        except Exception as err:  # noqa: BLE001 – optional; the app still keeps the screen on while it is in front
            _LOGGER.info("Android sleep of %s not changed: %s", dev_id, err)

    async def async_stargate_quiet(self, dev_id: str) -> None:
        """ab 3.0.1b5: Shelly Stargate's display automation off (stargate_ui.py); optional, errors only logged."""
        from . import stargate_ui  # noqa: PLC0415

        dev = self.devices.get(dev_id) or {}
        host = (dev.get("network") or {}).get("ip")
        if not host:
            return
        try:
            if await stargate_ui.async_quiet(self.hass, host, dev):
                self._save()
        except Exception as err:  # noqa: BLE001 – Stargate RPC not reachable (e.g. still starting)
            _LOGGER.debug("Stargate display settings of %s not changed: %s", dev_id, err)

    async def async_reboot(self, dev_id: str) -> None:
        """Display neu starten (per adb; schaltet adb über die App bei Bedarf kurz ein)."""
        await self._async_adb_cmd(dev_id, "reboot", wait=False)

    async def _async_sleep_adb(self, dev_id: str) -> None:
        """ab 2.4.3b1: display off right away via adb (KEYCODE_SLEEP) when the app may not call goToSleep."""
        try:
            await self._async_adb_cmd(dev_id, "input keyevent 223")
        except Exception as err:  # noqa: BLE001 – falls back to Android's timeout
            _LOGGER.debug("Sleep via adb for %s failed: %s", dev_id, err)

    async def _async_adb_cmd(self, dev_id: str, cmd: str, wait: bool = True) -> str | None:
        from . import adb as adb_mod  # noqa: PLC0415
        from .installer import adb_open  # noqa: PLC0415

        host = ((self.devices.get(dev_id) or {}).get("network") or {}).get("ip")
        if not host:
            raise DeviceError("device_offline", "Display is not connected")
        async with adb_open(self.hass, dev_id, host):
            if not await adb_mod.async_port_open(host):
                raise DeviceError("adb_unreachable", "adb on the display is not reachable")
            try:
                return await adb_mod.async_shell(self.hass, host, cmd, timeout=15)
            except adb_mod.AdbError:
                if wait:
                    raise
                # „reboot“ trennt die Verbindung, bevor eine Antwort kommt
                return None

    def device_event(self, dev_id: str, user_id: str | None, source: str, press: str) -> None:
        """Tastendruck vom Display (ab 0.36.0, HP-040) an die Ereignis-Entitäten weitergeben."""
        dev = self.devices.get(dev_id)
        if dev is None or dev_id not in self.online or (dev.get("user_id") and user_id != dev.get("user_id")):
            raise DeviceError("device_unknown", "Unknown display")
        async_dispatcher_send(self.hass, SIGNAL_HW_EVENT, dev_id, source, press)

    def device_gesture(self, dev_id: str, user_id: str | None, kind: str, gesture: str) -> None:
        """Geste vom Display (ab 0.49.0, HP-068): Wischen mit mehreren Fingern oder gespeicherte Kombination."""
        dev = self.devices.get(dev_id)
        if dev is None or dev_id not in self.online or (dev.get("user_id") and user_id != dev.get("user_id")):
            raise DeviceError("device_unknown", "Unknown display")
        async_dispatcher_send(self.hass, SIGNAL_GESTURE, dev_id, kind, gesture)

    # --- adb am Display (ab 0.32.0, HP-047) ---
    # Die App schaltet adb (adb_enabled, Port bleibt). Maßgeblich ist, ob der adb-Port (Vorgabe 5555, adb_port) lauscht.

    def adb_via(self, dev_id: str) -> str | None:
        return "app" if (self.adb.get(dev_id) or {}).get("control") else None

    def adb_rescue(self, dev_id: str) -> bool:
        """Netz-adb bleibt an, solange die App ihren Selbststart nicht nachweist (ab 3.2.6, Int#71).

        Die App meldet „start“ in takes_over erst, wenn sie in diesem Systemstart die Startmeldung erhalten hat.
        Fehlt das (X2: Herstellersperre verwirft BOOT_COMPLETED/MY_PACKAGE_REPLACED), startet nach einem Stromausfall
        niemand HA Panel – außer der Wache (revive.py), und die braucht adb. Nur im HA-Panel-Modus und nur, wenn die
        App adb selbst schaltet (sonst ist der Stand unbekannt, z. B. ältere Apps).
        """
        dev = self.devices.get(dev_id) or {}
        if (dev.get("app") or "hapanel") != "hapanel":
            return False
        takes = dev.get("takes_over")
        return isinstance(takes, list) and "adb" in takes and "start" not in takes

    def adb_target(self, dev_id: str) -> bool:
        """Sollzustand adb: Schalter „adb“ oder Rückweg für die Wache (adb_rescue)."""
        return bool((self.devices.get(dev_id) or {}).get("adb_wanted", False)) or self.adb_rescue(dev_id)

    async def async_adb_refresh(self, dev_id: str) -> None:
        """Port prüfen, Zustand merken, ggf. auf den Sollwert bringen."""
        from . import adb as adb_mod

        host = ((self.devices.get(dev_id) or {}).get("network") or {}).get("ip")
        st = self.adb.setdefault(dev_id, {})
        before = dict(st)
        st["via"] = self.adb_via(dev_id)
        prev = st.get("listening")
        listening = await adb_mod.async_port_open(host) if host else None
        st["listening"] = listening
        # ab 0.34.1: Änderung von außen (z. B. Android-Einstellungen) wird zum neuen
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
                    self._adb_set_until(dev_id, listening)   # ab 3.2.0b1: also switched on from outside → time limit
                    self._save()
                    _LOGGER.info("adb an %s von außen %s – als Sollwert übernommen", dev_id, "eingeschaltet" if listening else "ausgeschaltet")
            else:
                st["listening"] = prev
        else:
            self._adb_diff.pop(dev_id, None)
        if st != before:
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if listening and not self._has_mac(dev_id):
            self.hass.async_create_task(self.async_learn_mac(dev_id, via_adb=True))
        self.adb_reconcile(dev_id)

    @callback
    def adb_reconcile(self, dev_id: str) -> None:
        """adb auf den Sollwert bringen (Standard: aus); nicht während einer Installation, höchstens alle 60 s."""
        st = self.adb.get(dev_id) or {}
        if not st.get("via") or st.get("listening") is None or dev_id in self.adb_hold or dev_id not in self.online:
            return
        self.adb_expire(dev_id)
        want = self.adb_target(dev_id)
        if st.get("listening") == want:
            return
        now = time.monotonic()
        if now - self._adb_sent.get(dev_id, -1e9) < 60:
            return
        self._adb_sent[dev_id] = now
        self.hass.async_create_task(self.async_apply_adb(dev_id, want))

    async def async_apply_adb(self, dev_id: str, enabled: bool) -> bool:
        """adb schalten über die App (Auftrag set_adb, ab App 1.54)."""
        ok = False
        if self.adb_via(dev_id) == "app":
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

    # ab 3.2.0b1: network adb switched on by hand closes itself again after adb_minutes (0 = stays on). Installation
    # and updates hold adb on their own (adb_hold) and are not affected.
    ADB_MINUTES_DEFAULT = 60

    def adb_minutes(self, dev_id: str) -> int:
        v = (self.devices.get(dev_id) or {}).get("adb_minutes")
        return self.ADB_MINUTES_DEFAULT if not isinstance(v, (int, float)) else max(0, int(v))

    def _adb_set_until(self, dev_id: str, on: bool) -> None:
        dev = self.devices.get(dev_id)
        if dev is None:
            return
        from . import adb as adb_mod  # noqa: PLC0415

        minutes = self.adb_minutes(dev_id)
        # another app (e.g. Glassworks, port 5556) owns network adb there: leave its port alone
        if not on or minutes <= 0 or self.adb_port(dev_id) != adb_mod.PORT:
            dev.pop("adb_until", None)
            return
        dev["adb_until"] = time.time() + minutes * 60
        from homeassistant.helpers.event import async_call_later

        @callback
        def _expire(_now: Any) -> None:
            self.adb_expire(dev_id)

        async_call_later(self.hass, minutes * 60 + 1, _expire)

    @callback
    def adb_expire(self, dev_id: str) -> None:
        """adb switched on by hand and its time is up → switch it off (target off, applied right away)."""
        dev = self.devices.get(dev_id)
        until = (dev or {}).get("adb_until")
        if not dev or not isinstance(until, (int, float)) or time.time() < until:
            return
        dev.pop("adb_until", None)
        if not dev.get("adb_wanted", False):
            return
        dev["adb_wanted"] = False
        self._save()
        _LOGGER.info("adb an %s: Zeit abgelaufen, wird ausgeschaltet", dev_id)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if dev_id in self.online and dev_id not in self.adb_hold and not self.adb_rescue(dev_id):
            self._adb_sent[dev_id] = time.monotonic()
            self.hass.async_create_task(self.async_apply_adb(dev_id, False))

    async def async_set_adb_minutes(self, dev_id: str, minutes: int) -> None:
        await self.async_load()
        dev = self.devices.get(dev_id)
        if dev is None:
            raise DeviceError("device_unknown", "Unknown display")
        dev["adb_minutes"] = max(0, int(minutes))
        if dev.get("adb_wanted"):
            self._adb_set_until(dev_id, True)   # new limit counts from now
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    async def async_set_adb_wanted(self, dev_id: str, on: bool) -> None:
        """Schalter „adb“: Sollwert merken und sofort anwenden."""
        await self.async_load()
        if dev_id not in self.devices:
            raise DeviceError("device_unknown", "Unknown display")
        self.devices[dev_id]["adb_wanted"] = on
        self._adb_set_until(dev_id, on)
        self._save()
        if dev_id not in self.online:
            raise DeviceError("device_offline", "Display is not connected")
        self._adb_sent[dev_id] = time.monotonic()
        if dev_id not in self.adb_hold and not await self.async_apply_adb(dev_id, on or self.adb_rescue(dev_id)):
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
        btp = state.pop("bt_proxy", None)
        ssp = state.pop("sendspin", None)
        wrt = state.pop("webrtc", None)
        health = state.pop("health", None)
        # ab 3.1.8b1 (Int#59, App 3.3.9b2): eigenes Aktivwort geladen? {url, ok, name, error}
        custom = state.pop("voice_custom", None)
        if isinstance(custom, dict):
            from . import assist_satellite
            st = {"url": str(custom.get("url") or "")[:assist_satellite.MAX_URL], "ok": bool(custom.get("ok")),
                  "name": str(custom.get("name") or "")[:60], "error": str(custom.get("error") or "")[:300]}
            if dev.get("voice_custom") != st:
                dev["voice_custom"] = st
                self._save()
                async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
            assist_satellite.async_custom_repair(self.hass, dev_id, display_name(self.hass, dev_id, dev), dev)
        if isinstance(health, dict):
            from . import health as health_mod
            self.health[dev_id] = health
            health_mod.async_apply(self.hass, dev_id, display_name(self.hass, dev_id, dev), health)
            if self.conn is not None and isinstance(health.get("crash"), dict):
                self.conn.crash(dev_id, health["crash"].get("at"))
        if isinstance(ssp, dict):
            # ab 3.3.3b2 (App 3.4.11b2): Sendspin-Player meldet Status, Server und Kopplungs-Token
            st = {"status": str(ssp.get("status") or "")[:80], "server": str(ssp.get("server") or "")[:SENDSPIN_SERVER_MAX],
                  "token": str(ssp.get("token") or "")[:200]}
            if not dev.get("sendspin_seen"):
                dev["sendspin_seen"] = True
                self._save()
            if self.sendspin.get(dev_id) != st:
                self.sendspin[dev_id] = st
                async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if isinstance(wrt, dict):
            # ab 3.3.4b3 (App 3.4.12b3): WebRTC-Modul; want = am Display in den Einstellungen umgeschaltet
            wchg = False
            want = wrt.get("want")
            if isinstance(want, bool) and webrtc_enabled(dev) != want:
                dev["webrtc"] = {"enabled": want}
                wchg = True
            module = wrt.get("module")
            st = {"module": module if module in ("ready", "missing", "loading", "error") else "missing",
                  "size_mb": round(float(wrt.get("size_mb") or 0), 1) if isinstance(wrt.get("size_mb"), (int, float)) else 0,
                  "error": str(wrt.get("error") or "")[:200]}
            if not dev.get("webrtc_seen"):
                dev["webrtc_seen"] = True
                wchg = True
            if wchg:
                self._save()
            if self.webrtc.get(dev_id) != st or wchg:
                self.webrtc[dev_id] = st
                async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if isinstance(btp, dict):
            # ab 3.2.2b1 (App 3.4.2b3): Schalter „Bluetooth proxy“ am ESPHome-Gerät umgelegt → als Einstellung übernehmen
            want = btp.pop("want", None)
            if isinstance(want, bool) and bool(dev.get("bt_proxy", False)) != want:
                dev["bt_proxy"] = want
                self._save()
            self.bt_proxy[dev_id] = btp
            # ab 3.2.2b1: Sprache über das ESPHome-Gerät – Umzug der Sprachentitäten
            from . import esphome_voice

            if esphome_voice.async_check(self.hass, self, dev_id, btp.get("esphome_voice")):
                self.esp_mode_changed(dev_id)
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if isinstance(hw, dict):
            self.hw[dev_id] = {**(self.hw.get(dev_id) or {}), **hw}
            if self.conn is not None and hw.get("last_drop"):
                self.conn.app_drop(dev_id, hw.get("last_drop"))
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
        if isinstance(adb, dict):
            # App meldet die Einstellung adb_enabled und ob sie schalten darf; Port prüft die Integration selbst
            st = self.adb.setdefault(dev_id, {})
            st.update(enabled=bool(adb.get("enabled")), control=bool(adb.get("control")))
            self.hass.async_create_task(self.async_adb_refresh(dev_id))
            if st["enabled"]:
                self.android_sleep_off_later(dev_id)   # ab 3.1.4b8: adb state arrives after the connect
        if stats is not None or screen is not None:
            if stats is not None:
                self.stats[dev_id] = stats
                if self.conn is not None:
                    self.conn.rssi(dev_id, stats.get("wifi_rssi"))
            if screen is not None:
                if self.conn is not None and "on" in screen:
                    self.conn.screen(dev_id, bool(screen.get("on")))
                # ab 2.4.3b1 (HA-Panel#15): App could not put the display to sleep itself (no goToSleep) – Android's
                # timeout counts at least 10 s from the last touch, so "off" by touch stayed black with backlight on
                if screen.get("sleep_adb") and not (self.screen.get(dev_id) or {}).get("sleep_adb") \
                        and (self.adb.get(dev_id) or {}).get("enabled"):
                    self.hass.async_create_task(self._async_sleep_adb(dev_id))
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
            if self.conn is not None:
                self.conn.screen(dev_id, bool((self.screen.get(dev_id) or {}).get("on")))
                self.conn.dropped(dev_id)
            self.online.pop(dev_id)
            self.stats.pop(dev_id, None)
            self.screen.pop(dev_id, None)
            self.hw.pop(dev_id, None)
            self.adb.pop(dev_id, None)
            if dev_id in self.devices:
                self.devices[dev_id]["last_seen"] = dt_util.utcnow().isoformat()
                self._save()
            async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)
            if self.revive is not None:
                self.revive.watch(dev_id)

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


def valid_mac(text: str | None) -> str | None:
    """MAC aus Text (aa:bb:…), ohne Platzhalter von Android (02:00:00:00:00:00) und Nullen."""
    m = re.search(r"\b([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})\b", text or "")
    if not m:
        return None
    mac = m.group(1).lower()
    return None if mac in ("02:00:00:00:00:00", "00:00:00:00:00:00") else mac


def arp_mac(host: str) -> str | None:
    """MAC zu einer IP aus der ARP-Tabelle des HA-Hosts (/proc/net/arp; HA OS: Host-Netz)."""
    try:
        with open("/proc/net/arp", encoding="ascii") as f:
            for line in f.read().splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 4 and parts[0] == host and parts[2] != "0x0":
                    return valid_mac(parts[3])
    except OSError:
        return None
    return None


def get_hub(hass: HomeAssistant) -> DeviceHub:
    if DATA_DEVICES not in hass.data:
        hass.data[DATA_DEVICES] = DeviceHub(hass)
    return hass.data[DATA_DEVICES]
