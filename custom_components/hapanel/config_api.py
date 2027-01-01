"""Seitenleiste „HA Panel“ (ab 0.45.0, HP-084): Konfiguration je Display, die keine eigene Entität braucht.

Bereiche: Funktionen (HP-086, abwählen), Thermostat (HP-083, Sensor, Relais, Voreinstellungen, Zeitplan),
Sprachassistent (HP-085, ab 0.46.0: Aktivwort, Empfindlichkeit, Ton). Dazu „hapanel/device/voice“: Mikrofon vom Display.
Das Panel (frontend/hapanel-panel.js) spricht über diese WebSocket-Befehle (nur Admins). Dazu „hapanel/device/thermostat“:
Änderungen am Display (Zeitplan, Voreinstellungen), auch nachgereicht nach einer Zeit ohne HA.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.core import HomeAssistant, callback

from . import assist_satellite, battery, cards, daynight, esphome_voice, gestures, layout, presence, saver, speaker, thermostat, wizard
from .const import DOMAIN, STATIC_URL, is_shelly
from .devices import OFFLINE_MODES, WEBRTC_ACTIONS, DeviceError, display_name, get_hub, offline_config, sendspin_settings, webrtc_enabled
from .ha_compat import device_entry_ids, display_device

PANEL_URL = "hapanel"
_VERSION = json.loads((Path(__file__).parent / "manifest.json").read_text(encoding="utf-8")).get("version")
PANEL_JS = "hapanel-panel.js"


@callback
def async_register(hass: HomeAssistant) -> None:
    for handler in (ws_config_list, ws_config_trace, ws_config_selfcheck, ws_config_diagnostics, ws_config_profile, ws_config_features, ws_config_sendspin, ws_config_webrtc, ws_config_local, ws_config_thermostat, ws_device_thermostat, ws_device_update,
                    ws_config_voice, ws_config_voice_preview, ws_config_speaker_test, ws_config_timer_sources, ws_config_saver, ws_config_badges, ws_config_presence, ws_config_battery, ws_device_voice, ws_device_dictate, ws_config_away, ws_config_on_device, ws_config_on_device_all, ws_config_notice_ignore, ws_config_wizard, ws_config_auto_mode,
                    ws_config_setting, ws_device_app, ws_config_order, ws_config_card, ws_config_gestures, ws_config_keys, ws_device_gestures,
                    ws_config_pixabay, ws_device_weather_photos, ws_device_motif_photos, ws_device_ambient_media, ws_config_saver_next, ws_device_photo_ban, ws_config_photo_preview, ws_config_photo_ban, ws_config_saver_preview, ws_device_reboot, ws_modes_get, ws_modes_save, ws_modes_delete,
                    ws_modes_override, ws_modes_activate, ws_persons_save, ws_persons_delete, ws_persons_set, ws_persons_sync, ws_modes_indicator):
        websocket_api.async_register_command(hass, handler)
    if getattr(hass, "http", None) is not None:
        from .pixabay import PixabayImageView, PixabayVideoView

        hass.http.register_view(PixabayImageView())
        hass.http.register_view(PixabayVideoView())
        # ab 3.2.8rc2: Klingel-Stream für Lautsprecher (timer_sounds.py)
        from .timer_sounds import MixView, RingView

        hass.http.register_view(RingView())
        hass.http.register_view(MixView())


def _hash() -> str:
    # Panel, Übersetzungsmodul und eine Datei je Sprache (frontend/i18n/*.json) bestimmen die Version im Abruf-URL
    frontend_dir = Path(__file__).parent / "frontend"
    files = [frontend_dir / PANEL_JS, frontend_dir / "hapanel-i18n.js", *sorted((frontend_dir / "i18n").glob("*.json"))]
    return hashlib.sha1(b"".join(f.read_bytes() for f in files)).hexdigest()[:10]


async def async_register_panel(hass: HomeAssistant) -> None:
    """Seitenleisteneintrag (nur Admins); das Skript liegt unter STATIC_URL (icons.py registriert den Pfad)."""
    if PANEL_URL in hass.data.get(frontend.DATA_PANELS, {}):
        return
    version = await hass.async_add_executor_job(_hash)
    await panel_custom.async_register_panel(
        hass, webcomponent_name="hapanel-panel", frontend_url_path=PANEL_URL, sidebar_title="HA Panel",
        sidebar_icon="mdi:tablet-dashboard", module_url=f"{STATIC_URL}/{PANEL_JS}?v={version}", require_admin=True,
        embed_iframe=False,
    )


@callback
def async_unregister_panel(hass: HomeAssistant) -> None:
    frontend.async_remove_panel(hass, PANEL_URL, warn_if_unknown=False)


def _display(hass: HomeAssistant, hub, dev_id: str) -> dict[str, Any]:
    from .display_config import features

    dev = hub.devices.get(dev_id) or {}
    hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
    return {
        "id": dev_id,
        "name": display_name(hass, dev_id, dev),
        "area": _area(hass, dev_id),
        "model": dev.get("model"),
        "online": dev_id in hub.online,
        "app_version": dev.get("app_version"),
        "relays": int(hw.get("relays") or 0),
        "features": features(hub, dev_id),
        "off": list(dev.get("off") or []),
        "local_hidden": list(dev.get("local_hidden") or []),
        "offline": offline_config(dev),
        "thermostat": thermostat.config(dev),
        "thermo_state": (hub.hw.get(dev_id) or {}).get("thermo"),
        # ab 0.48.0: Hinweise der Sensor-Überwachung {ble_missing|sensor_area: Platzhalter}
        "thermo_problems": hub.thermo_watch.problems(dev_id) if getattr(hub, "thermo_watch", None) else {},
        "voice": assist_satellite.config(dev),
        # ab 0.55.0 (HP-043): Bildschirmschoner
        "saver": saver.config(dev),
        "gestures": gestures.config(dev),
        # ab 1.3.0: Tastenbelegung und vorhandene Tasten
        "keys": gestures.keys_config(dev),
        "key_sources": gestures.sources(dev),
        # ab 0.59.0: Dynamic Badges (Live-Aktivitäten als Badges)
        "badges": _badges(hass, dev_id),
        # ab 2.4.0: Anwesenheit (HP-118) und Akkuautomatik (HP-117) mit aktuellem Stand
        "presence": presence.config(dev),
        "presence_state": hub.presence.status(dev_id) if getattr(hub, "presence", None) else {},
        "battery_auto": battery.config(dev),
        "battery_state": hub.battery_auto.status(dev_id) if getattr(hub, "battery_auto", None) else {},
        # ab 3.1.8b1 (Int#59): mit eigener URL auch „custom“ (Name aus dem Manifest) und Ladestand
        "wake_words": assist_satellite.wake_words(dev),
        "voice_custom": {**(dev.get("voice_custom") or {}), "state": assist_satellite.custom_state(dev)},
        "voice_esp": esphome_voice.esp_info(hass, dev),  # ab 3.2.2b1
        "voice_tones": list(assist_satellite.TONES), "voice_think_tones": list(assist_satellite.THINK_TONES),
        "voice_colors": assist_satellite.COLORS,
        # ab 3.2.8b8: Lautsprecher – Vorschlag aus dem Musik-Schoner und ob er gerade erreichbar ist
        "speaker_suggest": speaker.suggestion(dev),
        "speaker_ok": speaker.available(hass, speaker.speaker_of(dev)),
        # ab 3.2.8b9: Zeile „Ankündigungston“ nur bei Music-Assistant-Playern
        "speaker_ma": speaker.is_music_assistant(hass, speaker.speaker_of(dev)),
        # ab 3.3.3b2: Sendspin-Player (App ab 3.4.11b2 meldet ihn: supported); Token nur hier, nicht als Attribut
        "sendspin": {**sendspin_settings(dev), "supported": bool(dev.get("sendspin_seen")),
                     "state": hub.sendspin.get(dev_id) or {}},
        # ab 3.3.4b3 (App 3.4.12b3): WebRTC für Kameras je Display (Modulzustand meldet die App)
        "webrtc": {"enabled": webrtc_enabled(dev), "supported": bool(dev.get("webrtc_seen")), "state": hub.webrtc.get(dev_id) or {}},
        # ab 0.51.0 (HP-091): Entitäten des Displays für die Bereiche Anzeige, Bildschirm, Wartung, Diagnose
        "entities": layout.entities(hass, dev_id),
        # ab 0.51.1: Einstellungen nur der Seitenleiste (ohne Entität) mit Wert und Rahmen
        "settings": layout.describe(hass, hub, dev_id),
        "target": dev.get("target"),
        "panel_only": list(layout.PANEL_ONLY),
        "on_device": layout.on_device(dev),
        # ab 3.1.1b3 (#48, App#57): Hinweise der Übersicht, die der Nutzer für dieses Display ignoriert
        "ignored_notices": [str(k) for k in dev.get("ignored_notices") or []],
        # ab 3.3.3: Einrichtungs-Assistenten – Fortschritt je Assistent, neues Display (Grundeinstellungen anbieten)
        "wizards": wizard.config(dev),
        "setup_pending": wizard.pending(dev),
        "mode": dev.get("mode"),
        # ab 0.51.0 (HP-042): Quelle für Hell/Dunkel „Automatisch“
        "auto_mode": daynight.config(dev),
        # ab 0.53.0 (HP-088): laufende App (hapanel|stargate) und ob es das Display in der Shelly-Integration gibt
        "app": dev.get("app") or "hapanel",
        # ab 1.4.0: Shelly Wall Display? Only then switching to Stargate and the factory reset (Shelly RPC)
        "is_shelly": is_shelly(dev),
        # ab 2.2.3b2: original interface to switch to (stargate | ewelink | companion) and its name
        "original": _original(dev),
        "original_name": _original_name(dev),
        "shelly": _shelly_title(hass, dev),
        # ab 0.53.4: Gerät in HA zum Verlinken (HA Panel oder im Stargate-Betrieb das Shelly-Gerät)
        "ha_device": _ha_device(hass, dev_id, dev),
    }


def _original(dev: dict[str, Any]) -> str:
    from .switchover import original_kind  # noqa: PLC0415

    return original_kind(dev)


def _original_name(dev: dict[str, Any]) -> str:
    from .switchover import ORIGINAL_NAMES  # noqa: PLC0415

    return ORIGINAL_NAMES[_original(dev)]


def _badges(hass: HomeAssistant, dev_id: str) -> dict[str, Any]:
    from .notifications import badge_config, get_notifier  # noqa: PLC0415

    try:
        return get_notifier(hass).badge_settings(dev_id)
    except (KeyError, LookupError):
        return badge_config(None)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/badges", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@callback
def ws_config_badges(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.59.0: Dynamic Badges je Display (an/aus, Leiste anlegen, alle Seiten/Startseite, Einsortierung)."""
    from .notifications import get_notifier  # noqa: PLC0415

    hub = get_hub(hass)
    if msg["device_id"] not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    get_notifier(hass).set_badges(msg["device_id"], msg["changes"])
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


def _ha_device(hass: HomeAssistant, dev_id: str, dev: dict[str, Any]) -> str | None:
    from . import migrate

    if (dev.get("app") or "hapanel") == "stargate":
        pair = migrate.shelly_counterpart(hass, dev.get("network") or {})
        if pair:
            return pair[1].id
    device = display_device(hass, dev_id)
    return device.id if device else None


def _shelly_title(hass: HomeAssistant, dev: dict[str, Any]) -> str | None:
    from . import migrate

    pair = migrate.shelly_counterpart(hass, dev.get("network") or {})
    return pair[0].title if pair else None


def _area(hass: HomeAssistant, dev_id: str) -> str | None:
    """Bereich (Raum) des Displays laut Geräteregister (ab 0.46.1: Reiter der Seitenleiste)."""
    from homeassistant.helpers import area_registry as ar

    device = display_device(hass, dev_id)
    if device is None or not device.area_id:
        return None
    area = ar.async_get(hass).async_get_area(device.area_id)
    return area.name if area else None


def _ordered(hub) -> list[str]:
    ids = list(hub.devices)
    return sorted(ids, key=lambda d: (hub.devices[d].get("order", len(ids) + ids.index(d)), ids.index(d)))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/presence", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@websocket_api.async_response
async def ws_config_presence(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 2.4.0 (HP-118): Anwesenheit je Display (Entitäten, Bereich, Wartezeit, Verhalten)."""
    await _set_cfg(hass, connection, msg, "async_set_presence_config")


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/battery", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@websocket_api.async_response
async def ws_config_battery(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 2.4.0 (HP-117): Akkuautomatik je Display (Steckdose, Ladegrenzen, Schutz bei Trennung)."""
    await _set_cfg(hass, connection, msg, "async_set_battery_config")
    hub = get_hub(hass)
    if getattr(hub, "battery_auto", None):
        hub.battery_auto.async_check(msg["device_id"])


async def _set_cfg(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any], method: str) -> None:
    hub = get_hub(hass)
    try:
        await getattr(hub, method)(msg["device_id"], msg["changes"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    except (TypeError, ValueError) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/order", vol.Required("device_ids"): [str]})
@websocket_api.async_response
async def ws_config_order(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Ab 0.53.8: Reihenfolge der Display-Reiter in der Seitenleiste (Ziehen der Reiter) speichern."""
    hub = get_hub(hass)
    await hub.async_load()
    ids = [d for d in msg["device_ids"] if d in hub.devices]
    ids += [d for d in _ordered(hub) if d not in ids]
    for i, d in enumerate(ids):
        hub.devices[d]["order"] = i
    hub._save()
    connection.send_result(msg["id"], {"device_ids": ids})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/trace", vol.Required("device_id"): str})
@websocket_api.async_response
async def ws_config_trace(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Verlauf des Displays (ab 2.4.7b8, HP-127): neueste zuerst, mit Namen des auslösenden Benutzers bzw. Automation."""
    from . import trace  # noqa: PLC0415

    out = []
    names: dict[str, str] = {}
    for e in trace.get(hass).entries(msg["device_id"]):
        e = dict(e)
        uid = e.pop("user_id", None)
        if uid:
            if uid not in names:
                user = await hass.auth.async_get_user(uid)
                names[uid] = user.name if user and user.name else ""
            if names[uid]:
                e["user"] = names[uid]
        if e.pop("parent_id", None):
            e["automation"] = True
        out.append(e)
    connection.send_result(msg["id"], out)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/selfcheck", vol.Required("device_id"): str})
@websocket_api.async_response
async def ws_config_selfcheck(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Selbstprüfung (ab 3.0.0b2, HP-128): Prüfpunkte mit Name und Hinweis in der Sprache von HA."""
    from . import selfcheck  # noqa: PLC0415
    from .i18n import text  # noqa: PLC0415

    if msg["device_id"] not in get_hub(hass).devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    lang = hass.config.language
    items = await selfcheck.async_run(hass, msg["device_id"])
    for it in items:
        it["name"] = text(lang, "sc_" + it["key"])
        if it["state"] in (selfcheck.WARN, selfcheck.FAIL):
            it["fix"] = text(lang, "sc_" + it["key"] + "_fix")
    connection.send_result(msg["id"], {"state": selfcheck.summary(items), "items": items})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/diagnostics", vol.Required("device_id"): str})
@websocket_api.async_response
async def ws_config_diagnostics(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Knöpfe „Diagnose herunterladen“ und „Fehler melden“ (ab 3.0.1b8, Debug-Strategie Stufe 2).

    download: signierter Pfad des HA-Diagnose-Downloads dieses Displays (gilt 60 s), report: neues GitHub-Issue mit dem
    Formular bug_report.yml, Versionen vorausgefüllt (nur Versionsnummern in der URL).
    """
    from datetime import timedelta  # noqa: PLC0415
    from urllib.parse import urlencode  # noqa: PLC0415

    from homeassistant.components.http.auth import async_sign_path  # noqa: PLC0415
    from homeassistant.const import __version__ as ha_version  # noqa: PLC0415
    from homeassistant.loader import async_get_integration  # noqa: PLC0415

    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    device = display_device(hass, msg["device_id"])
    entry_id = next((e.entry_id for e in hass.config_entries.async_entries(DOMAIN) if e.entry_id in device_entry_ids(device)), None)
    if dev is None or device is None or entry_id is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    integration = await async_get_integration(hass, DOMAIN)
    versions = f"{dev.get('app_version') or '?'} / {integration.version} / {ha_version}"
    path = f"/api/diagnostics/config_entry/{entry_id}/device/{device.id}"
    connection.send_result(msg["id"], {
        "download": async_sign_path(hass, path, timedelta(seconds=60)),
        "report": "https://github.com/chochb/HA-Panel-Integration/issues/new?" + urlencode({"template": "bug_report.yml", "versions": versions}),
        "wiki": "Reporting-Issues",
    })


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/profile", vol.Required("device_id"): str})
@websocket_api.async_response
async def ws_config_profile(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Auf Modell-Standard zurücksetzen (ab 3.0.0b2, HP-123, profile.py)."""
    from . import profile  # noqa: PLC0415

    hub = get_hub(hass)
    if msg["device_id"] not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    await profile.async_reset(hub, msg["device_id"])
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/list"})
@websocket_api.async_response
async def ws_config_list(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    hub = get_hub(hass)
    await hub.async_load()
    # ab 2.4.0: Kartenstil Standard/M3 nur mit installierten M3 Cards (Ressourcen können sich jederzeit ändern)
    from .select import async_check_m3  # noqa: PLC0415
    await async_check_m3(hass)
    helpers = sorted(hass.states.async_entity_ids("schedule"))
    connection.send_result(msg["id"], {
        # ab 0.53.8: Reihenfolge der Reiter wie in der Seitenleiste festgelegt (Feld „order“), neue Displays hinten
        "displays": [_display(hass, hub, d) for d in _ordered(hub)],
        "sensors": thermostat.candidates(hass),
        "helpers": [{"entity_id": h, "name": (hass.states.get(h).attributes.get("friendly_name") or h)} for h in helpers],
        # ab 0.53.5: Version der Integration (Badge in der Seitenleiste)
        "version": _VERSION,
        # ab 3.1.5b3: übertragbare Einstellungen ("gruppe.schlüssel"); ab 3.1.5b4 alle außer NEVER (cards.universe)
        "copy_ids": cards.universe() + cards.mode_ids(hass),
    })


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/features", vol.Required("device_id"): str,
                                  vol.Required("off"): [str]})
@websocket_api.async_response
async def ws_config_features(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    hub = get_hub(hass)
    try:
        await hub.async_set_off(msg["device_id"], msg["off"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/sendspin", vol.Required("device_id"): str,
                                  vol.Optional("enabled"): bool, vol.Optional("unpaired"): bool,
                                  vol.Optional("server"): vol.All(str, vol.Length(max=200))})
@websocket_api.async_response
async def ws_config_sendspin(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sendspin-Player je Display (ab 3.3.3b2): ein/aus, ohne Kopplung zulassen, Server (leer = automatisch)."""
    hub = get_hub(hass)
    try:
        await hub.async_set_sendspin(msg["device_id"], enabled=msg.get("enabled"), unpaired=msg.get("unpaired"),
                                     server=msg.get("server"))
    except DeviceError as err:
        code = websocket_api.ERR_INVALID_FORMAT if err.key == "sendspin_server_invalid" else websocket_api.ERR_NOT_FOUND
        connection.send_error(msg["id"], code, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/webrtc", vol.Required("device_id"): str,
                                  vol.Optional("enabled"): bool, vol.Optional("action"): vol.In(WEBRTC_ACTIONS)})
@websocket_api.async_response
async def ws_config_webrtc(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.3.4b3: WebRTC für Kameras je Display ein/aus; Modul am Display laden oder löschen."""
    hub = get_hub(hass)
    try:
        await hub.async_set_webrtc(msg["device_id"], enabled=msg.get("enabled"), action=msg.get("action"))
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"])


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/local", vol.Required("device_id"): str,
                                  vol.Optional("hidden"): [str], vol.Optional("offline_mode"): vol.In(OFFLINE_MODES),
                                  vol.Optional("offline_wake"): bool})
@websocket_api.async_response
async def ws_config_local(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.3.4a1: Relais in der Lokalen Steuerung am Display aus-/einblenden; ab 3.3.4b1 „Bei HA-Ausfall“."""
    hub = get_hub(hass)
    try:
        await hub.async_set_local(msg["device_id"], msg.get("hidden"), msg.get("offline_mode"), msg.get("offline_wake"))
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/thermostat", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@websocket_api.async_response
async def ws_config_thermostat(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    hub = get_hub(hass)
    try:
        await hub.async_set_thermostat_config(msg["device_id"], msg["changes"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    except (TypeError, ValueError) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/thermostat", vol.Required("device_id"): str,
                                  vol.Optional("schedule"): dict, vol.Optional("presets"): dict,
                                  vol.Optional("default"): str, vol.Optional("enabled"): bool})
@websocket_api.async_response
async def ws_device_thermostat(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Thermostat-Einstellungen vom Display (App ab 1.93). Zeitplan nur, wenn er in der Integration liegt."""
    hub = get_hub(hass)
    await hub.async_load()
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or msg["device_id"] not in hub.online or (dev.get("user_id") and dev.get("user_id") != user_id):
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    changes = {k: msg[k] for k in ("presets", "default", "enabled") if k in msg}
    if "schedule" in msg and thermostat.config(dev)["schedule_source"] == "own":
        changes["schedule"] = msg["schedule"]
    try:
        await hub.async_set_thermostat_config(msg["device_id"], changes)
    except (TypeError, ValueError) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    connection.send_result(msg["id"])


def _own_display(hass: HomeAssistant, connection, dev_id: str) -> dict[str, Any] | None:
    hub = get_hub(hass)
    dev = hub.devices.get(dev_id)
    user_id = connection.user.id if connection.user else None
    if dev is None or dev_id not in hub.online or (dev.get("user_id") and dev.get("user_id") != user_id):
        return None
    return dev


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/update", vol.Required("device_id"): str,
                                  vol.Optional("install", default=False): bool})
@websocket_api.async_response
async def ws_device_update(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Update-Karte der Einstellungsseite (App ab 1.93, HP-077): bereitgestellte Version, Änderungen, Installation
    über den Update-Eintrag (wie „Installieren“ in HA; die App wird dabei ersetzt und startet neu)."""
    from homeassistant.helpers import entity_registry as er

    from . import dist, installer

    await get_hub(hass).async_load()
    dev = _own_display(hass, connection, msg["device_id"])
    if dev is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    # ab 0.57.0: Version nach Update-Kanal des Displays (Beta nur, wenn neuer als stabil)
    info, channel = dist.pick(await installer.async_apk_info(hass),
                              await installer.async_apk_info(hass, dist.channel_names("beta")[1]), dev.get("update_channel"))
    info = info or {}
    entity_id = er.async_get(hass).async_get_entity_id("update", DOMAIN, f"{msg['device_id']}_app_update")
    st = hass.states.get(entity_id) if entity_id else None
    result = {"installed": dev.get("app_version"), "latest": info.get("version"), "summary": info.get("summary"),
              "notes": info.get("notes"), "entity_id": entity_id, "channel": channel,
              "in_progress": bool(st and st.attributes.get("in_progress")), "last_install": dev.get("last_install")}
    if msg["install"]:
        if not entity_id or not info.get("version") or info.get("version") == dev.get("app_version"):
            connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "No update available")
            return
        hass.async_create_task(hass.services.async_call("update", "install", {"entity_id": entity_id}, blocking=False))
        result["started"] = True
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/voice", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@websocket_api.async_response
async def ws_config_voice(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    hub = get_hub(hass)
    try:
        await hub.async_set_voice_config(msg["device_id"], msg["changes"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    except (TypeError, ValueError) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/voice_preview", vol.Required("device_id"): str,
                                  vol.Required("tone"): vol.In((*assist_satellite.TONES, "ack", "soft", "default", "alarm")),
                                  vol.Optional("volume", default=100): vol.All(int, vol.Range(min=0, max=100))})
@callback
def ws_config_voice_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.0.2b1 (HA-Panel#48): Ton beim Aktivwort auf dem Display vorhören (App ab 3.2b1)."""
    hub = get_hub(hass)
    send = hub.online.get(msg["device_id"])
    if send is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Display offline")
        return
    send({"type": "voice_preview", "tone": msg["tone"], "volume": msg["volume"]})
    connection.send_result(msg["id"], {"sent": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/speaker_test", vol.Required("device_id"): str,
                                  vol.Required("entity_id"): vol.All(str, vol.Match(r"^media_player\.[a-z0-9_]+$")),
                                  # ab 3.2.8rc2: nur diesen Timer-Ton einmal abspielen (Knopf „Am Lautsprecher anhören“)
                                  vol.Optional("tone"): str})
@websocket_api.async_response
async def ws_config_speaker_test(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.2.8b8: Gong und kurze Ansage auf dem gewählten Lautsprecher (Knopf „Testen“)."""
    from homeassistant.exceptions import HomeAssistantError

    try:
        if msg.get("tone"):
            await speaker.async_preview_tone(hass, get_hub(hass), msg["device_id"], msg["entity_id"], msg["tone"])
        else:
            await speaker.async_test(hass, get_hub(hass), msg["device_id"], msg["entity_id"])
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "speaker_failed", str(err))
        return
    connection.send_result(msg["id"], {"played": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/timer_sources", vol.Required("device_id"): str})
@websocket_api.async_response
async def ws_config_timer_sources(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.2.8rc4: Vorschläge für „Timer anderer Dienste“: aus Dashboard-Karten (mit Zuordnungen) und erkannte Timer."""
    from . import timer_sources
    from .voice_timer_end import timer_entities

    hub = get_hub(hass)
    own: set[str] = set()
    for dev_id, dev in hub.devices.items():
        own.update(timer_entities(hass, dev_id, dev))
    cards = [s for s in await timer_sources.async_scan_cards(hass) if s["entity"] not in own]
    kinds = {}
    for eid in {*(s["entity"] for s in cards), *timer_sources.candidates(hass, own)}:
        kinds[eid] = timer_sources.detect(hass.states.get(eid))
    connection.send_result(msg["id"], {"cards": cards, "candidates": timer_sources.candidates(hass, own), "kinds": kinds})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/saver", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@websocket_api.async_response
async def ws_config_saver(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    hub = get_hub(hass)
    try:
        await hub.async_set_saver_config(msg["device_id"], msg["changes"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    except (TypeError, ValueError) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/voice", vol.Required("device_id"): str,
                                  vol.Required("op"): vol.In(["start", "audio", "end", "stop", "done"]),
                                  vol.Optional("session"): str, vol.Optional("data"): str,
                                  vol.Optional("wake_word"): str})
@callback
def ws_device_voice(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sprachassistent vom Display (App ab 1.94): start (Aktivwort erkannt), audio (PCM 16 kHz, base64), end, stop,
    done (Ansage fertig)."""
    from homeassistant.helpers.dispatcher import async_dispatcher_send

    if _own_display(hass, connection, msg["device_id"]) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    async_dispatcher_send(hass, assist_satellite.SIGNAL_VOICE, msg["device_id"], msg["op"], msg)
    connection.send_result(msg["id"])


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/gestures", vol.Required("device_id"): str,
                                  vol.Required("gestures"): list})
@websocket_api.async_response
async def ws_config_gestures(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0 (HP-108): Gesten und Kombinationen eines Displays ersetzen (Gesten-Builder der Konfigseite)."""
    hub = get_hub(hass)
    try:
        await hub.async_set_gestures(msg["device_id"], msg["gestures"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/keys", vol.Required("device_id"): str,
                                  vol.Required("keys"): list})
@websocket_api.async_response
async def ws_config_keys(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 1.3.0: Tastenbelegung eines Displays ersetzen."""
    hub = get_hub(hass)
    try:
        await hub.async_set_keys(msg["device_id"], msg["keys"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/gestures", vol.Required("device_id"): str,
                                  vol.Required("gestures"): list})
@websocket_api.async_response
async def ws_device_gestures(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0 (HP-108): in der App geänderte Kombinationen übernehmen (ohne Rücksendung)."""
    if _own_display(hass, connection, msg["device_id"]) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    try:
        await get_hub(hass).async_set_gestures(msg["device_id"], msg["gestures"], from_display=True)
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"])


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/pixabay", vol.Optional("key"): str})
@websocket_api.async_response
async def ws_config_pixabay(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0b4: Pixabay-Schlüssel prüfen und speichern (leer = entfernen); ohne key nur Status."""
    from . import pixabay

    if "key" in msg:
        try:
            await pixabay.async_set_key(hass, msg["key"])
        except pixabay.PixabayError as err:
            connection.send_error(msg["id"], "pixabay", str(err))
            return
    connection.send_result(msg["id"], {"set": bool(pixabay.api_key(hass))})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/weather_photos", vol.Required("device_id"): str,
                                  vol.Required("condition"): str, vol.Optional("phase", default="day"): str,
                                  vol.Optional("orientation", default="landscape"): str, vol.Optional("motif"): str,
                                  vol.Optional("motifs"): [str]})
@websocket_api.async_response
async def ws_device_weather_photos(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0b4: Wetterfotos von Pixabay für den Schoner (url = eigene Auslieferung, by, link)."""
    from . import pixabay

    dev = _own_display(hass, connection, msg["device_id"])
    if dev is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    # ab 0.63.0b3: mehrere Motive (Treffer gemischt)
    motifs = msg.get("motifs") or ([msg["motif"]] if msg.get("motif") else None) or list((dev.get("saver") or {}).get("photo_motifs") or ["landscape"])
    # ab 3.1.5rc5 (HP-144): Jahreszeit und Region des HA-Standorts beachten (Schalter je Display, Standard an)
    local = (dev.get("saver") or {}).get("photo_season", True) is not False
    try:
        photos = []
        for motif in motifs[:4]:
            photos += await pixabay.async_search(hass, msg["condition"], msg["phase"], msg["orientation"], motif=motif, local=local)
    except pixabay.PixabayError as err:
        connection.send_error(msg["id"], "pixabay", str(err))
        return
    connection.send_result(msg["id"], {"photos": photos})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/motif_photos", vol.Required("device_id"): str,
                                  vol.Optional("topic"): str, vol.Optional("topics"): [str], vol.Optional("phase"): str,
                                  vol.Optional("orientation", default="landscape"): str})
@websocket_api.async_response
async def ws_device_motif_photos(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.63.0: Pixabay-Fotos nach Thema für den Schoner (Quelle „Motiv“)."""
    from . import pixabay

    dev = _own_display(hass, connection, msg["device_id"])
    if dev is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    # ab 0.63.0b2: mehrere Themen (Treffer gemischt), optional passend zur Tageszeit
    topics = msg.get("topics") or ([msg["topic"]] if msg.get("topic") else None) or list((dev.get("saver") or {}).get("motif_topics") or ["nature"])
    local = (dev.get("saver") or {}).get("photo_season", True) is not False
    try:
        photos = []
        for topic in topics[:8]:
            photos += await pixabay.async_search_topic(hass, topic, msg["orientation"], msg.get("phase"), local)
    except pixabay.PixabayError as err:
        connection.send_error(msg["id"], "pixabay", str(err))
        return
    connection.send_result(msg["id"], {"photos": photos})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/ambient_media", vol.Required("device_id"): str,
                                  vol.Optional("condition"): str, vol.Optional("phase"): str,
                                  vol.Optional("max_width", default=1280): int, vol.Optional("kind"): str,
                                  vol.Optional("orientation", default="landscape"): str})
@websocket_api.async_response
async def ws_device_ambient_media(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.2.6 (HP-153): Quelle „Ambient“ – Pixabay-Videos und/oder Standbilder (Themen und Art aus den Schoner-Einstellungen).
    Mit condition (Wetter folgen) passend zur Wetterlage, sonst nach Themen; phase grenzt Tag/Nacht ein."""
    from . import pixabay

    dev = _own_display(hass, connection, msg["device_id"])
    if dev is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    saver = dev.get("saver") or {}
    kind = msg.get("kind") or saver.get("ambient_kind") or "mix"
    local = saver.get("photo_season", True) is not False
    try:
        media = await pixabay.async_ambient(hass, list(saver.get("ambient_topics") or []), kind, msg.get("condition"),
                                            msg.get("phase"), msg["max_width"], msg["orientation"], local)
    except pixabay.PixabayError as err:
        connection.send_error(msg["id"], "pixabay", str(err))
        return
    connection.send_result(msg["id"], {"media": media})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/dictate", vol.Required("device_id"): str,
                                  vol.Required("op"): vol.In(["start", "audio", "end", "stop"]),
                                  vol.Required("session"): str, vol.Optional("data"): str})
@callback
def ws_device_dictate(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0 (HP-106): Spracheingabe für Textfelder – start, audio (PCM 16 kHz, base64), end, stop.
    Ergebnis kommt als „dictate_event“ (text, listening_end, error) über die Display-Verbindung."""
    from . import dictate

    if _own_display(hass, connection, msg["device_id"]) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    hub = get_hub(hass)
    dev_id = msg["device_id"]

    def send(payload: dict[str, Any]) -> None:
        if fn := hub.online.get(dev_id):
            fn(payload)

    d = dictate.get(hass, dev_id, send)
    op = msg["op"]
    if op == "start":
        d.start(msg["session"], connection.user.id if connection.user else None)
    elif op == "audio":
        d.audio(msg["session"], msg.get("data"))
    elif op == "end" and msg["session"] == d.session:
        d.end()
    elif op == "stop" and msg["session"] == d.session:
        d.stop()
    connection.send_result(msg["id"])


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/away", vol.Required("away"): bool,
                                  vol.Optional("device_ids"): [str], vol.Optional("preset"): vol.In(["schedule", *thermostat.TEMPS])})
@websocket_api.async_response
async def ws_config_away(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.47.0: Abwesend für alle (oder die genannten) Displays mit Thermostat setzen bzw. aufheben (zurück auf Zeitplan).
    Ergebnis: {done: [dev_id], failed: {dev_id: Grund}}; getrennte Displays landen in failed."""
    hub = get_hub(hass)
    await hub.async_load()
    ids = msg.get("device_ids") or [d for d, dev in hub.devices.items() if thermostat.config(dev)["enabled"]]
    done, failed = [], {}
    for dev_id in ids:
        try:
            # ab 3.2.9a13: preset = Betriebsart der Konfigseite (Zeitplan, Komfort, Eco, Nacht, Abwesend)
            await hub.async_set_thermostat(dev_id, preset=msg.get("preset") or (thermostat.AWAY if msg["away"] else "schedule"))
            done.append(dev_id)
        except (DeviceError, TimeoutError) as err:
            failed[dev_id] = str(err) or "timeout"
    connection.send_result(msg["id"], {"done": done, "failed": failed})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/on_device", vol.Required("device_id"): str,
                                  vol.Required("key"): vol.In(layout.PANEL_ONLY), vol.Required("show"): bool})
@websocket_api.async_response
async def ws_config_on_device(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.51.0 (HP-091): Einstellung der Seitenleiste auch im Gerät zeigen (bzw. dort wieder ausblenden)."""
    hub = get_hub(hass)
    await hub.async_load()
    if msg["device_id"] not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    layout.set_shown(hass, hub, msg["device_id"], msg["key"], msg["show"])
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/notice_ignore", vol.Required("device_id"): str,
                                  vol.Required("key"): vol.All(str, vol.Length(min=1, max=80)), vol.Required("ignore"): bool})
@websocket_api.async_response
async def ws_config_notice_ignore(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.1.1b3 (#48, App#57): Hinweis der Übersicht für ein Display ignorieren bzw. wieder zeigen (key "*" = alle)."""
    hub = get_hub(hass)
    await hub.async_load()
    dev = hub.devices.get(msg["device_id"])
    if dev is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    keys = set(dev.get("ignored_notices") or [])
    if msg["key"] == "*":
        keys = set() if not msg["ignore"] else keys
    elif msg["ignore"]:
        keys.add(msg["key"])
    else:
        keys.discard(msg["key"])
    dev["ignored_notices"] = sorted(keys)[:50]
    hub._save()
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/wizard", vol.Required("device_id"): str,
                                  vol.Required("action"): vol.In(["start", "step", "done", "cancel", "dismiss"]),
                                  vol.Optional("key"): vol.In(list(wizard.KEYS)),
                                  vol.Optional("step"): vol.All(int, vol.Range(min=0, max=wizard.MAX_STEP)),
                                  vol.Optional("ids"): [str]})
@websocket_api.async_response
async def ws_config_wizard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.3.3: Einrichtungs-Assistenten – Start (Stand merken), Schritt, Fertig, Abbrechen (Stand zurück), Hinweis „neues Display“ schließen."""
    hub = get_hub(hass)
    await hub.async_load()
    dev_id = msg["device_id"]
    if dev_id not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    action = msg["action"]
    if action != "dismiss" and not msg.get("key"):
        connection.send_error(msg["id"], "invalid_format", "key required")
        return
    failed: list[str] = []
    if action == "start":
        wizard.start(hass, hub, dev_id, msg["key"], msg.get("ids"))
    elif action == "step":
        wizard.step(hub, dev_id, msg["key"], msg.get("step", 0))
    elif action == "done":
        wizard.done(hub, dev_id, msg["key"])
    elif action == "cancel":
        failed = await wizard.cancel(hass, hub, dev_id, msg["key"])
    else:
        wizard.dismiss(hub, dev_id)
    connection.send_result(msg["id"], {**_display(hass, hub, dev_id), "wizard_failed": failed})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/on_device_all", vol.Required("device_id"): str,
                                  vol.Required("mode"): vol.In(["all", "default"])})
@websocket_api.async_response
async def ws_config_on_device_all(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.0.0rc3: alle Einstellungen im Gerät zeigen bzw. Standard wiederherstellen (Karte System › Ansicht)."""
    hub = get_hub(hass)
    await hub.async_load()
    if msg["device_id"] not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    layout.set_all(hass, hub, msg["device_id"], msg["mode"])
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/auto_mode", vol.Required("device_id"): str,
                                  vol.Required("changes"): dict})
@websocket_api.async_response
async def ws_config_auto_mode(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.51.0 (HP-042): Quelle für Hell/Dunkel „Automatisch“ (switch | sun | times, dark/light HH:MM)."""
    hub = get_hub(hass)
    try:
        await hub.async_set_auto_mode(msg["device_id"], msg["changes"])
    except DeviceError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    except (TypeError, ValueError) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/setting", vol.Required("device_id"): str,
                                  vol.Required("key"): vol.In(layout.PANEL_ONLY + layout.EXTRA), vol.Optional("value"): vol.Any(bool, int, float, str)})
@websocket_api.async_response
async def ws_config_setting(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.51.1 (HP-091): Einstellung der Seitenleiste setzen bzw. Taste auslösen (ohne eigene Entität)."""
    from homeassistant.exceptions import HomeAssistantError

    hub = get_hub(hass)
    await hub.async_load()
    if msg["device_id"] not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    from . import trace  # noqa: PLC0415

    trace.get(hass).note_panel(msg["device_id"], connection.context(msg))
    try:
        await layout.async_set(hass, hub, msg["device_id"], msg["key"], msg.get("value"))
    except (HomeAssistantError, LookupError, TimeoutError, ValueError) as err:
        connection.send_error(msg["id"], "failed", str(err) or type(err).__name__)
        return
    connection.send_result(msg["id"], _display(hass, hub, msg["device_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/card", vol.Required("device_id"): str,
                                  vol.Optional("card"): vol.Any(vol.In(list(cards.CARDS)), [vol.In(list(cards.CARDS))]),
                                  vol.Required("action"): vol.In(["reset", "copy", "preview", "undo"]),
                                  vol.Optional("targets", default=[]): [str],
                                  # ab 3.1.5b3: Ids "gruppe.schlüssel" – only: nur diese übertragen; exclude: je Ziel auslassen
                                  vol.Optional("only"): [str], vol.Optional("exclude"): {str: [str]}})
@websocket_api.async_response
async def ws_config_card(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0: Kartenmenü – Karte auf Standard zurücksetzen bzw. auf andere Displays übernehmen.

    ab 3.1.5b3: preview (Prüfung je Ziel, schreibt nichts), copy mit Ausschlüssen, undo (letzte Änderung je Ziel).
    """
    hub = get_hub(hass)
    await hub.async_load()
    if msg["device_id"] not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    # ab 3.1.5b4: ohne Karte gelten die Ids aus only (Kopieren je Abschnitt, Angebot nach einer Änderung)
    card = msg.get("card") or []
    if not card and not (msg.get("only") and msg["action"] in ("preview", "copy")) and msg["action"] != "undo":
        connection.send_error(msg["id"], "invalid_format", "card or only required")
        return
    try:
        if msg["action"] == "preview":
            connection.send_result(msg["id"], {"preview": cards.preview(hass, hub, msg["device_id"], [card] if isinstance(card, str) else card,
                                                                        msg["targets"], msg.get("only"))})
            return
        result: dict[str, Any] = {}
        if msg["action"] == "reset":
            skipped = {msg["device_id"]: await cards.async_reset(hass, hub, msg["device_id"], card)}
        elif msg["action"] == "undo":
            result["undone"] = await cards.async_undo(hass, hub, msg["targets"] or [msg["device_id"]])
            skipped = {}
        else:
            res = await cards.async_copy(hass, hub, msg["device_id"], card, msg["targets"], msg.get("exclude"), msg.get("only"))
            skipped = {t: r["skipped"] for t, r in res.items()}
            result["excluded"] = {t: r["excluded"] for t, r in res.items() if r["excluded"]}
    except (DeviceError, TypeError, ValueError) as err:
        connection.send_error(msg["id"], "failed", str(err) or type(err).__name__)
        return
    connection.send_result(msg["id"], {**_display(hass, hub, msg["device_id"]), **result, "skipped": {k: v for k, v in skipped.items() if v}})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/app", vol.Required("device_id"): str,
                                  vol.Required("action"): vol.In(["stargate", "hapanel", "uninstall", "factory_reset"])})
@websocket_api.async_response
async def ws_device_app(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Ab 0.53.0 (HP-088 Teil B): zu Shelly Stargate/HA Panel umschalten, HA Panel deinstallieren, Werkseinstellung."""
    from . import switchover

    hub = get_hub(hass)
    await hub.async_load()
    dev_id = msg["device_id"]
    if dev_id not in hub.devices:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    if msg["action"] == "factory_reset" and not is_shelly(hub.devices[dev_id]):
        connection.send_error(msg["id"], websocket_api.ERR_NOT_SUPPORTED, "Only available on Shelly Wall Displays")
        return
    run = {"stargate": switchover.async_to_stargate, "hapanel": switchover.async_to_hapanel,
           "uninstall": switchover.async_uninstall, "factory_reset": switchover.async_factory_reset}[msg["action"]]
    try:
        await run(hass, dev_id)
    except Exception as err:  # noqa: BLE001 – Fehler in der Seitenleiste zeigen
        connection.send_error(msg["id"], websocket_api.ERR_UNKNOWN_ERROR, str(err) or type(err).__name__)
        return
    if dev_id not in hub.devices:
        connection.send_result(msg["id"], {"id": dev_id, "removed": True})
        return
    connection.send_result(msg["id"], _display(hass, hub, dev_id))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/saver_next", vol.Required("device_id"): str,
                                  vol.Optional("ban", default=False): bool, vol.Optional("weather"): str,
                                  vol.Optional("phase"): vol.In(["", "dawn", "day", "dusk", "night", "twilight_am", "sunrise", "sunset", "twilight_pm"])})
@callback
def ws_config_saver_next(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0b9: Schoner auf dem Display zum nächsten Bild; ban = aktuelles Pixabay-Bild nie wieder zeigen."""
    send = get_hub(hass).online.get(msg["device_id"])
    if send is None:
        connection.send_error(msg["id"], "offline", "Display not connected")
        return
    if "phase" in msg:
        # ab 1.1.0b3: Tageszeit testen (App ab 2.32b3), leer = echter Sonnenstand
        send({"type": "saver_test", "phase": msg["phase"]})
    elif "weather" in msg:
        # ab 0.63.0b7: Wetterzustand testen (App ab 2.30b6), leer = echtes Wetter
        send({"type": "saver_test", "weather": msg["weather"]})
    else:
        send({"type": "saver_next", "ban": msg["ban"]})
    connection.send_result(msg["id"], {"sent": True})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/photo_ban", vol.Required("device_id"): str,
                                  vol.Required("url"): str})
@websocket_api.async_response
async def ws_device_photo_ban(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 0.61.0b9: Display meldet das gerade gezeigte Bild als unpassend (nur Pixabay-Bilder)."""
    from . import pixabay

    if _own_display(hass, connection, msg["device_id"]) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    connection.send_result(msg["id"], {"banned": await pixabay.async_ban(hass, msg["url"])})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/photo_preview", vol.Required("device_id"): str,
                                  vol.Required("source"): vol.In(["repo", "pixabay", "motif"]),
                                  vol.Optional("condition", default="sunny"): str, vol.Optional("phase", default="day"): str,
                                  vol.Optional("orientation", default="landscape"): str})
@websocket_api.async_response
async def ws_config_photo_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.1.7b1: Vorschau der Schonerfotos in der Konfigseite – dieselbe Auswahl wie am Display (Wetter, Tageszeit,
    Motiv, Jahreszeit/Region), je Bild die Schlagworte mit Grund. Display muss nicht verbunden sein."""
    from . import pixabay

    dev = get_hub(hass).devices.get(msg["device_id"])
    if dev is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    cfg = dev.get("saver") or {}
    local = cfg.get("photo_season", True) is not False
    season, zone = pixabay.local_context(hass)
    cond, phase = msg["condition"], msg["phase"]
    try:
        if msg["source"] == "repo":
            photos = await pixabay.async_repo_photos(hass)
        elif msg["source"] == "pixabay":
            photos = []
            for motif in list(cfg.get("photo_motifs") or ["landscape"])[:4]:
                for p in await pixabay.async_search(hass, cond, phase, msg["orientation"], motif=motif, local=local):
                    photos.append({**p, "motif": motif, "tags": pixabay.tag_kinds(p.get("tags", ""), cond, phase,
                                                                              season if local else None, zone if local else None, motif)})
        else:
            photos = []
            for topic in list(cfg.get("motif_topics") or ["nature"])[:8]:
                for p in await pixabay.async_search_topic(hass, topic, msg["orientation"], phase if cfg.get("change_phase") else None, local):
                    photos.append({**p, "motif": topic, "tags": pixabay.tag_kinds(p.get("tags", ""), None, phase if cfg.get("change_phase") else None,
                                                                              season if local else None, zone if local else None, topic=topic)})
    except pixabay.PixabayError as err:
        connection.send_error(msg["id"], "pixabay", str(err))
        return
    connection.send_result(msg["id"], {"photos": photos, "season": season if local else None, "zone": zone if local else None,
                                       "local": local})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/saver_preview", vol.Required("device_id"): str,
                                  vol.Optional("content"): vol.In(list(saver.CONTENTS)),
                                  vol.Optional("photo_source"): vol.In(["weather", "motif", "own", "entities", "ambient"]),
                                  vol.Optional("weather_source"): vol.In(["repo", "pixabay"]),
                                  vol.Optional("music_view"): bool, vol.Optional("weather"): str, vol.Optional("phase"): str})
@websocket_api.async_response
async def ws_config_saver_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.1.7b1: Schoner-Vorschau als Bild vom Display (App ab 3.3.8b1). Die App baut den Schoner unsichtbar mit ihren
    Einstellungen und den Abweichungen (Inhalt, Fotoquelle, Wetter, Tageszeit) auf und schickt ein JPEG zurück."""
    over = {k: msg[k] for k in ("content", "photo_source", "weather_source", "music_view") if k in msg}
    payload: dict[str, Any] = {"type": "saver_preview", "config": over}
    for k in ("weather", "phase"):
        if msg.get(k):
            payload[k] = msg[k]
    try:
        res = await get_hub(hass).async_request(msg["device_id"], payload, timeout=20.0)
    except DeviceError as err:
        connection.send_error(msg["id"], "offline", str(err))
        return
    except TimeoutError:
        connection.send_error(msg["id"], "timeout", "No answer from the display (app 3.3.8 or newer needed)")
        return
    img = res.get("image")
    connection.send_result(msg["id"], {"image": f"data:image/jpeg;base64,{img}" if img else None, "note": res.get("error_key")})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/config/photo_ban", vol.Required("url"): str})
@websocket_api.async_response
async def ws_config_photo_ban(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.1.7b1: Pixabay-Bild aus der Vorschau nie wieder zeigen (wie „Nie wieder zeigen“ am laufenden Schoner)."""
    from . import pixabay

    connection.send_result(msg["id"], {"banned": await pixabay.async_ban(hass, msg["url"])})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/device/reboot", vol.Required("device_id"): str})
@websocket_api.async_response
async def ws_device_reboot(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.0.2b6: the display asks for its own reboot (settings, gesture, key); Android only allows it via adb."""
    if _own_display(hass, connection, msg["device_id"]) is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown display")
        return
    try:
        await get_hub(hass).async_reboot(msg["device_id"])
    except DeviceError as err:
        connection.send_error(msg["id"], err.key, str(err))
        return
    except Exception as err:  # noqa: BLE001 – adb errors are shown on the display
        connection.send_error(msg["id"], websocket_api.ERR_UNKNOWN_ERROR, str(err) or type(err).__name__)
        return
    connection.send_result(msg["id"], {"rebooting": True})


# --- Modi (ab 3.1.0, modes.py) ------------------------------------------------------------------------------------


def _modes_result(hass: HomeAssistant, device_id: str | None) -> dict[str, Any]:
    from . import modes  # noqa: PLC0415

    hub = get_hub(hass)
    m = modes.get_manager(hass)
    out: dict[str, Any] = {
        "standard": m.name(modes.STANDARD),
        "modes": m.modes,
        "states": {dev_id: m.state(dev_id) for dev_id in hub.devices},
        # ab 3.2.9a18: Benutzer (Kennung „p_…“; „guest“ = Display-Standard) + Anzeige am Display
        "guest": m.person_name(modes.GUEST),
        "persons": [{**p, "picture": m._picture(p)} for p in m.persons],
        "person_states": {dev_id: m.person_state(dev_id) for dev_id in hub.devices},
    }
    if device_id and device_id in hub.devices:
        out["indicator"] = m.indicator(device_id)
    if device_id and device_id in hub.devices:
        out["catalog"] = m.catalog(device_id)
    return out


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/modes/get", vol.Optional("device_id"): str})
@websocket_api.async_response
async def ws_modes_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    await get_hub(hass).async_load()
    connection.send_result(msg["id"], _modes_result(hass, msg.get("device_id")))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/modes/save", vol.Optional("device_id"): str,
                                  vol.Optional("mode_id"): str, vol.Optional("name"): str, vol.Optional("icon"): str,
                                  vol.Optional("color"): str, vol.Optional("schedule"): vol.Any(None, str),
                                  vol.Optional("schedule_displays"): [str]})
@websocket_api.async_response
async def ws_modes_save(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    from . import modes  # noqa: PLC0415

    await get_hub(hass).async_load()
    data = {k: msg[k] for k in ("name", "icon", "color", "schedule", "schedule_displays") if k in msg}
    if msg.get("mode_id"):
        data["id"] = msg["mode_id"]
    try:
        await modes.get_manager(hass).async_save_mode(data)
    except ValueError as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    connection.send_result(msg["id"], _modes_result(hass, msg.get("device_id")))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/modes/delete", vol.Required("mode_id"): str,
                                  vol.Optional("device_id"): str})
@websocket_api.async_response
async def ws_modes_delete(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    from . import modes  # noqa: PLC0415

    await get_hub(hass).async_load()
    await modes.get_manager(hass).async_delete_mode(msg["mode_id"])
    connection.send_result(msg["id"], _modes_result(hass, msg.get("device_id")))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/modes/override", vol.Required("mode_id"): str,
                                  vol.Required("key"): str, vol.Optional("value"): vol.Any(None, bool, int, float, str, [str]),
                                  vol.Optional("only_device"): str, vol.Optional("device_id"): str})
@websocket_api.async_response
async def ws_modes_override(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Abweichung eines Modus setzen (mode_id „standard“ = Standardwert des Displays device_id)."""
    from . import modes  # noqa: PLC0415

    await get_hub(hass).async_load()
    m = modes.get_manager(hass)
    try:
        if msg["mode_id"] == modes.STANDARD:
            if not msg.get("device_id"):
                raise ValueError("device_id required")
            await m.async_set_standard(msg["device_id"], msg["key"], msg.get("value"))
        else:
            await m.async_set_override(msg["mode_id"], msg["key"], msg.get("value"), msg.get("only_device"))
    except (ValueError, LookupError, DeviceError) as err:
        connection.send_error(msg["id"], "invalid", str(err) or type(err).__name__)
        return
    connection.send_result(msg["id"], _modes_result(hass, msg.get("device_id")))


async def _persons_call(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any], coro_fn) -> None:
    from . import modes  # noqa: PLC0415

    await get_hub(hass).async_load()
    try:
        await coro_fn(modes.get_manager(hass))
    except (ValueError, LookupError) as err:
        connection.send_error(msg["id"], "invalid", str(err) or type(err).__name__)
        return
    connection.send_result(msg["id"], _modes_result(hass, msg.get("device_id")))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/persons/save", vol.Optional("device_id"): str,
                                  vol.Optional("person_id"): str, vol.Optional("name"): str, vol.Optional("icon"): str,
                                  vol.Optional("color"): str, vol.Optional("entity"): vol.Any(None, str),
                                  vol.Optional("image"): vol.Any(None, str), vol.Optional("image_url"): vol.Any(None, str)})
@websocket_api.async_response
async def ws_persons_save(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.2.9a18: Benutzer anlegen (ohne person_id) oder Name/Symbol/Farbe/Person ändern; ab 3.3.0a2 Bild (image)."""
    data = {k: msg[k] for k in ("name", "icon", "color", "entity", "image", "image_url") if k in msg}
    if msg.get("person_id"):
        data["id"] = msg["person_id"]
    await _persons_call(hass, connection, msg, lambda m: m.async_save_person(data))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/persons/delete", vol.Required("person_id"): str,
                                  vol.Optional("device_id"): str})
@websocket_api.async_response
async def ws_persons_delete(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    await _persons_call(hass, connection, msg, lambda m: m.async_delete_person(msg["person_id"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/persons/set", vol.Required("device_id"): str,
                                  vol.Required("person_id"): str})
@websocket_api.async_response
async def ws_persons_set(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    await _persons_call(hass, connection, msg, lambda m: m.async_set_person(msg["device_id"], msg["person_id"], "manual"))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/persons/sync", vol.Optional("device_id"): str})
@websocket_api.async_response
async def ws_persons_sync(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    async def run(m):
        m.sync_persons()
    await _persons_call(hass, connection, msg, run)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/modes/indicator", vol.Required("device_id"): str,
                                  vol.Required("values"): dict})
@websocket_api.async_response
async def ws_modes_indicator(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.2.9a18: Karte „Am Display“ (Kreis/Badge, Lage, Größe, Antippen) je Display."""
    await _persons_call(hass, connection, msg, lambda m: m.async_set_indicator(msg["device_id"], msg["values"]))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/modes/activate", vol.Required("device_id"): str,
                                  vol.Required("mode_id"): str, vol.Optional("minutes"): vol.Coerce(int)})
@websocket_api.async_response
async def ws_modes_activate(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    from datetime import timedelta  # noqa: PLC0415

    from . import modes  # noqa: PLC0415

    await get_hub(hass).async_load()
    m = modes.get_manager(hass)
    until = m.until_from(timedelta(minutes=msg["minutes"]), None) if msg.get("minutes") else None
    try:
        await m.async_activate(msg["device_id"], msg["mode_id"], "manual", until)
    except (ValueError, LookupError) as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    connection.send_result(msg["id"], _modes_result(hass, msg["device_id"]))
