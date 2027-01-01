"""WebSocket-Befehle für die Displays und das Symbolskript.

Die Seite „Wanddisplays“ und ihre Befehle sind seit 0.19.0 entfernt (Entwicklerteile
liegen in der Entwicklungsumgebung). Hier bleiben Anmeldung, Rückmeldungen und Zustand
der Displays, Fremdsymbole und Timer-Voreinstellungen.
"""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import Context, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from . import approval
from .devices import DeviceError, display_name, get_hub
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@callback
def async_register(hass: HomeAssistant) -> None:
    """Befehle registrieren."""
    for handler in (
        ws_device_subscribe, ws_device_result, ws_device_state, ws_device_event, ws_device_gesture, ws_device_trace, ws_device_log, ws_device_call_service, ws_device_settings, ws_device_notification, ws_device_mode, ws_device_person, ws_device_timer, ws_device_speaker,
        ws_icons_missing, ws_icons_store, ws_icons_get, ws_timer_presets, ws_dashboard_resolve, ws_esp_list, ws_esp_set, ws_esp_override,
    ):
        websocket_api.async_register_command(hass, handler)


def _error(connection: websocket_api.ActiveConnection, msg_id: int, code: str, key: str, message: str, **placeholders: str) -> None:
    """Fehler mit englischem Text (HA-Konvention) und Übersetzungsschlüssel (exceptions in strings.json)."""
    connection.send_error(
        msg_id, code, message, translation_domain=DOMAIN, translation_key=key, translation_placeholders=placeholders or None
    )


def _device_error(connection: websocket_api.ActiveConnection, msg_id: int, err: LookupError) -> None:
    key = err.key if isinstance(err, DeviceError) else "device_unknown"
    _error(connection, msg_id, websocket_api.ERR_NOT_FOUND, key, str(err))


# --- Geräte (Displays) ---------------------------------------------------------------
# Die Gerätebefehle sind ohne require_admin: das Display meldet sich mit einem eigenen (Nicht-Admin-)Benutzer an.
# Abgesichert über Freigabe und Schlüssel je Display (approval.py, ab 0.15.0).


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/subscribe",
        vol.Required("device_id"): str,
        vol.Optional("name", default=""): str,
        vol.Optional("model", default=""): str,
        vol.Optional("width", default=0): int,
        vol.Optional("height", default=0): int,
        vol.Optional("density", default=1.0): vol.Coerce(float),
        vol.Optional("app_version", default=""): str,
        vol.Optional("dashboard", default=""): str,
        # ab App 0.16: was die App darstellen kann (Aufbau wie capabilities.json)
        vol.Optional("capabilities"): dict,
        # ab App 0.27: Theme-Stand aus dem Profil des Display-Benutzers {theme, mode, effective, dark}
        vol.Optional("theme"): dict,
        # ab App 0.95: {ip, mac} (adb, Kandidaten); Funktionen, die die App selbst übernimmt
        vol.Optional("network"): {vol.Optional("ip"): str, vol.Optional("mac"): str},
        vol.Optional("takes_over"): [str],
        # ab App 1.04: Schlüssel des Displays ("" = noch keiner); fehlt das Feld, ist die App älter (approval.py)
        vol.Optional("key"): str,
        # ab App 1.05: Zugangsart {type: refresh|token, client_id} – die Integration stellt den Refresh-Token aus (login.py)
        vol.Optional("login"): dict,
        # ab App 1.50: {provides: [...], …} – Anbieter je Funktion (providers.py)
        vol.Optional("hardware"): dict,
        vol.Optional("adb"): dict,
        # ab App 1.57 (HP-039/HP-040): Sensoren, Relais, Eingang
        vol.Optional("hw"): dict,
    }
)
@websocket_api.async_response
async def ws_device_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Display meldet sich an und erhält Aufträge als Ereignisse dieses Abos."""
    hub = get_hub(hass)
    msg_id = msg["id"]
    info = {k: msg[k] for k in ("device_id", "name", "model", "width", "height", "density", "app_version", "dashboard")}
    # immer setzen: meldet sich eine ältere App ohne Fähigkeiten an, gelten wieder die gebündelten
    info["capabilities"] = msg.get("capabilities") if isinstance(msg.get("capabilities"), dict) else None
    info["theme"] = msg.get("theme") if isinstance(msg.get("theme"), dict) else None
    info["network"] = msg.get("network") or None
    info["takes_over"] = msg.get("takes_over") or []
    info["hardware"] = msg.get("hardware") if isinstance(msg.get("hardware"), dict) else None
    info["user_id"] = connection.user.id if connection.user else None
    info["user_name"] = connection.user.name if connection.user else None

    @callback
    def send(payload: dict[str, Any]) -> None:
        connection.send_message(websocket_api.event_message(msg_id, payload))

    # Freigabe und Schlüssel (approval.py): alle Displays nutzen denselben HA-Benutzer
    await hub.async_load()
    dev_id = info["device_id"]
    status, new_key = hub.authorize(dev_id, msg.get("key"))
    if status == approval.REJECTED:
        _error(connection, msg_id, websocket_api.ERR_UNAUTHORIZED, "device_rejected", "Display was rejected")
        return
    if status == approval.TOO_OLD:
        _error(connection, msg_id, websocket_api.ERR_NOT_SUPPORTED, "device_app_too_old", "New displays need HA Panel 1.04 or later")
        return
    if status in (approval.PENDING, approval.DENIED):
        hub.add_pending(dev_id, info, send, status)

        @callback
        def unsub_pending() -> None:
            hub.drop_pending(dev_id, send)

        connection.subscriptions[msg_id] = unsub_pending
        connection.send_result(msg_id, {"pending": True, "reason": "new" if status == approval.PENDING else "key"})
        return

    await hub.async_connected(info, send)

    @callback
    def unsub() -> None:
        hub.disconnected(info["device_id"], send)

    connection.subscriptions[msg_id] = unsub
    # Schalter „Dunkelmodus“ gleich mitgeben; Änderungen kommen danach als Auftrag set_night
    dev = hub.devices.get(info["device_id"], {})
    # ab 3.3.4b2: Einstellungszugang immer ausdrücklich mitgeben – fehlte der Schlüssel (nie umgestellt = „Immer“),
    # behielt die App eine alte, lokal gespeicherte Sperre mit PIN, während HA „Immer“ zeigte
    screen = {"settings_access": "always", "settings_pin_hash": "", "settings_pin_salt": "", **(dev.get("screen") or {})}
    result: dict[str, Any] = {"night": bool(dev.get("night", False)), "screen": screen}
    if new_key:
        result["key"] = new_key
    if dev.get("mode"):
        result["mode"] = dev["mode"]
    # Titelleiste (ab 0.22.0, App ab 1.20); ältere Apps ignorieren den Schlüssel
    result["header"] = bool(dev.get("header", True))
    # Grundtheme (ab 0.23.0, App ab 1.22); immer mitgeben, "" = nicht gewählt (App setzt einen gespeicherten Wert zurück)
    result["theme"] = dev.get("base_theme") or ""
    # Bluetooth-Proxy (ab 0.54.0, App ab 2.13); immer mitgeben, damit ein ausgeschalteter Proxy auch aus bleibt
    if dev:
        result["bt_proxy"] = hub.bt_proxy_config(info["device_id"])
        # ab 3.3.3b2 (App 3.4.11b2): Sendspin-Player; immer mitgeben, damit ein ausgeschalteter Player aus bleibt
        result["sendspin"] = hub.sendspin_config(info["device_id"])
        # ab 3.3.4b3 (App 3.4.12b3): WebRTC für Kameras, nur wenn schon gewählt – sonst meldet die App ihren Stand
        # (Displays, die WebRTC schon unter 3.4.11b3 nutzen, bleiben an)
        if isinstance(dev.get("webrtc"), dict):
            result["webrtc"] = hub.webrtc_config(info["device_id"])
    # Modus (ab 3.1.0, App ab 3.1: Chip + Schnellwahl); Änderungen kommen danach als Auftrag op_mode
    if dev:
        from .modes import get_manager

        result["op_mode"] = get_manager(hass).payload(info["device_id"])
    connection.send_result(msg_id, result)
    # offene Mitteilungen zustellen (ab 0.41.0, HP-074); ältere Apps ignorieren den Auftrag
    from .notifications import get_notifier

    get_notifier(hass).sync(dev_id)
    # ab 3.2.7b3: laufende Timer anderer Displays (Option „Timer anderer Displays zeigen“)
    from .timer_mirror import get_mirror

    get_mirror(hass).sync(dev_id)
    # Zugang prüfen bzw. neu ausstellen (Benutzer „HA Panel“), nicht blockierend
    if "login" in msg:
        from . import login as login_mod
        from .devices import display_name

        hass.async_create_task(login_mod.async_ensure(hass, hub, dev_id, msg.get("login"), display_name(hass, dev_id, dev)))


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/render_result",
        vol.Required("request_id"): str,
        vol.Optional("image"): str,
        vol.Optional("width"): int,
        vol.Optional("height"): int,
        vol.Optional("duration_ms"): int,
        vol.Optional("error"): str,
        # ab App 0.21: Schlüssel und Einzelheit zum Fehler (übersetzt als exceptions app_<key>)
        vol.Optional("error_key"): str,
        vol.Optional("error_detail"): str,
        # Rückmeldungen von Aufträgen ohne Bild (navigate, set_dashboard)
        vol.Optional("ok"): bool,
        vol.Optional("dashboard"): str,
        # ab 1.1.0: hardware report of the app (2.32, diagnostics)
        vol.Optional("report"): dict,
    }
)
@callback
def ws_device_result(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Ergebnis eines Auftrags vom Display."""
    data = {k: v for k, v in msg.items() if k not in ("id", "type", "request_id")}
    if get_hub(hass).result(msg["request_id"], data):
        connection.send_result(msg["id"])
    else:
        _error(connection, msg["id"], websocket_api.ERR_NOT_FOUND, "request_unknown", "Request unknown or expired")


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/state",
        vol.Required("device_id"): str,
        vol.Optional("theme"): dict,
        # bis 0.18.x Ergebnis des Debug „Vorladen“; ältere Apps senden es noch, wird ignoriert
        vol.Optional("debug_result"): dict,
        vol.Optional("stats"): {str: vol.Any(int, float, None)},
        # ab App 0.98: Bildschirm-Zustand und geänderte Übernahmen
        vol.Optional("screen"): dict,
        vol.Optional("takes_over"): [str],
        # ab App 1.50: Hardware-Angaben (provides, …)
        vol.Optional("hardware"): dict,
        vol.Optional("adb"): dict,
        # ab App 1.57 (HP-039/HP-040): Sensoren, Relais, Eingang
        vol.Optional("hw"): dict,
        # ab App 2.13 (HP-095): Bluetooth-Proxy {enabled, status, port, ads, client, name}
        vol.Optional("bt_proxy"): dict,
        # ab 3.3.3b2 (App 3.4.11b2): Sendspin-Player {status, server, token}
        vol.Optional("sendspin"): dict,
        # ab 3.3.4b3 (App 3.4.12b3): WebRTC-Modul {want, module, size_mb, error}
        vol.Optional("webrtc"): dict,
        # ab 3.1.3b6 (Int#56, App 3.3.4b7): Absturz, sicherer Modus, fehlerhafte Karten → Reparaturen
        vol.Optional("health"): dict,
        # ab 3.1.8b1 (Int#59, App 3.3.9b2): eigenes Aktivwort {url, ok, name, error}
        vol.Optional("voice_custom"): dict,
    }
)
@websocket_api.async_response
async def ws_device_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Display meldet geänderten Zustand (ab App 0.27: Theme). Nur der Benutzer, mit dem es angemeldet ist."""
    try:
        await get_hub(hass).async_update_state(msg["device_id"], connection.user.id if connection.user else None,
                                               theme=msg.get("theme"),
                                               stats=msg.get("stats"), screen=msg.get("screen"),
                                               takes_over=msg.get("takes_over"), hardware=msg.get("hardware"),
                                               adb=msg.get("adb"), hw=msg.get("hw"), bt_proxy=msg.get("bt_proxy"), sendspin=msg.get("sendspin"), webrtc=msg.get("webrtc"),
                                               health=msg.get("health"), voice_custom=msg.get("voice_custom"))
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/event",
        vol.Required("device_id"): str,
        vol.Required("source"): str,
        vol.Required("press"): vol.In(["short", "double", "triple", "long"]),
    }
)
@callback
def ws_device_event(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Tastendruck am Display (ab App 1.57, HP-040): Taste 1–4, Ein/Aus, Eingang."""
    try:
        get_hub(hass).device_event(msg["device_id"], connection.user.id if connection.user else None, msg["source"], msg["press"])
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/gesture",
        vol.Required("device_id"): str,
        vol.Required("kind"): vol.In(["swipe", "tap", "combo"]),
        vol.Required("gesture"): vol.All(str, vol.Length(min=1, max=64)),
    }
)
@callback
def ws_device_gesture(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Geste am Display (ab App 1.99, HP-068): Wischen mit 2–3 Fingern, gespeicherte Kombination."""
    try:
        get_hub(hass).device_gesture(msg["device_id"], connection.user.id if connection.user else None, msg["kind"], msg["gesture"])
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/log",
        vol.Required("device_id"): str,
        vol.Required("lines"): [str],
    }
)
@callback
def ws_device_log(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Log-Zeilen der App im Modus „ausführlich“ (ab App 3.1b7, debuglog.py) ins HA-Log."""
    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], DeviceError("device_unknown", "Unknown display"))
        return
    from . import debuglog  # noqa: PLC0415

    debuglog.log_lines(display_name(hass, msg["device_id"], dev), msg["lines"])
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/trace",
        vol.Required("device_id"): str,
        vol.Required("event"): dict,
    }
)
@callback
def ws_device_trace(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Ablaufprotokoll (ab App 2.54b10, HP-127): Bildschirm, Schoner oder Thermostat geändert, mit Auslöser."""
    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], DeviceError("device_unknown", "Unknown display"))
        return
    from . import trace  # noqa: PLC0415

    trace.get(hass).add(msg["device_id"], msg["event"])
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/call_service",
        vol.Required("device_id"): str,
        vol.Required("domain"): str,
        vol.Required("service"): str,
        vol.Optional("target"): dict,
        vol.Optional("service_data"): dict,
    }
)
@websocket_api.async_response
async def ws_device_call_service(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Aktion im Namen eines Displays (ab 3.0.0rc4, HP-127): wie call_service, aber HA nennt das Display.

    Zuerst geht das Ereignis hapanel_trace (kind „action“) mit demselben Kontext raus; HA nimmt das erste Ereignis
    eines Kontexts als Ursprung, im Logbuch steht dann bei der Zustandsänderung „ausgelöst durch <Display> …“.
    """
    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], DeviceError("device_unknown", "Unknown display"))
        return
    from homeassistant.exceptions import HomeAssistantError, ServiceNotFound, ServiceValidationError, Unauthorized  # noqa: PLC0415

    from . import trace  # noqa: PLC0415

    domain, service = msg["domain"], msg["service"]
    target = msg.get("target") or None
    data = msg.get("service_data") or {}
    # Ohne Benutzer: HA nennt sonst den App-Benutzer („HA Panel“) als Auslöser statt des Displays (Benutzer geht in
    # „Was ist passiert“ vor). Ohne Benutzer entfallen HAs Rechteprüfungen, deshalb nur, wenn sie nichts verbieten würden.
    ctx = Context() if _unrestricted(hass, connection.user, domain, service) else connection.context(msg)
    # ohne entity_id: der Eintrag hängt am Display, die Zustandsänderung der Entität verweist darauf
    ev = {"kind": "action", "state": "call", "device_id": msg["device_id"], "service": f"{domain}.{service}", "target": _first_entity(target, data)}
    hass.bus.async_fire(trace.EVENT, ev, context=ctx)
    try:
        await hass.services.async_call(domain, service, data, blocking=True, context=ctx, target=target)
    except ServiceNotFound:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Service not found.")
    except vol.Invalid as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
    except Unauthorized:
        connection.send_error(msg["id"], websocket_api.ERR_UNAUTHORIZED, "Unauthorized")
    except ServiceValidationError as err:
        connection.send_error(msg["id"], websocket_api.ERR_SERVICE_VALIDATION_ERROR, str(err))
    except HomeAssistantError as err:
        connection.send_error(msg["id"], websocket_api.ERR_HOME_ASSISTANT_ERROR, str(err))
    except Exception as err:  # noqa: BLE001
        _LOGGER.exception("Fehler bei %s.%s vom Display", domain, service)
        connection.send_error(msg["id"], websocket_api.ERR_UNKNOWN_ERROR, str(err))
    else:
        connection.send_result(msg["id"], {"context": ctx})


def _unrestricted(hass: HomeAssistant, user: Any, domain: str, service: str) -> bool:
    """Darf der Benutzer diese Aktion ohne Einschränkung? (Admin, oder Steuerrecht für alle Entitäten und keine Admin-Aktion)."""
    if user is None or user.is_admin:
        return True
    try:
        if not user.permissions.access_all_entities("control"):
            return False
        job = hass.services.async_services_internal().get(domain, {}).get(service)
        target = getattr(getattr(job, "job", None), "target", None)
        return getattr(getattr(target, "func", None), "__name__", "") != "_async_admin_handler"
    except Exception:  # noqa: BLE001
        return False


def _first_entity(target: dict[str, Any] | None, data: dict[str, Any]) -> str | None:
    """Erste Entität aus Ziel oder Daten (für den Logbuch-Eintrag)."""
    for src in (target or {}, data):
        ids = src.get("entity_id")
        if isinstance(ids, str) and ids and ids != "all":
            return ids.split(",")[0].strip()
        if isinstance(ids, list) and ids and isinstance(ids[0], str):
            return ids[0]
    return None


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/settings",
        vol.Required("device_id"): str,
        vol.Optional("screen"): dict,
        vol.Optional("mode"): vol.In(["auto", "light", "dark"]),
        vol.Optional("theme"): str,
        vol.Optional("header"): bool,
        vol.Optional("night"): bool,
    }
)
@websocket_api.async_response
async def ws_device_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Einstellung am Display geändert (ab 0.40.0, Einstellungsseite der App): wie die Entitäten speichern."""
    settings = {k: msg[k] for k in ("screen", "mode", "theme", "header", "night") if k in msg}
    try:
        await get_hub(hass).async_local_settings(msg["device_id"], connection.user.id if connection.user else None, settings)
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/notification",
        vol.Required("device_id"): str,
        vol.Required("op"): vol.In(["action", "dismiss", "mute", "badges"]),
        vol.Optional("badges"): dict,
        vol.Optional("tag", default=""): str,
        vol.Optional("until"): vol.Coerce(int),
        vol.Optional("action"): str,
        vol.Optional("reply"): str,
        vol.Optional("duration"): vol.All(vol.Coerce(int), vol.Range(min=1, max=4 * 3600)),
        # ab 3.2.8rc2 (App ab 3.4.7rc1): Ablaufmeldung per Sprache bestätigt („Stopp“/Aktivwort beim Klingeln)
        vol.Optional("source"): vol.In(["display", "voice"]),
    }
)
@callback
def ws_device_notification(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Taste oder Wegwischen an einer Mitteilung (ab 0.41.0, HP-074): Ereignisse wie die Companion App."""
    from .notifications import get_notifier

    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or msg["device_id"] not in hub.online or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], LookupError())
        return
    if msg["op"] == "badges":
        # ab 0.59.0: Dynamic-Badge-Einstellungen am Display geändert
        get_notifier(hass).set_badges(msg["device_id"], msg.get("badges") or {}, from_display=True)
    elif msg["op"] == "mute":
        # ab 0.42.0: Stumm am Display gesetzt/aufgehoben → Schalter
        get_notifier(hass).set_mute(msg["device_id"], msg.get("until", 0), from_display=True)
    else:
        get_notifier(hass).feedback(msg["device_id"], msg["op"], msg["tag"], msg.get("action"), msg.get("reply"),
                                    msg.get("duration"), msg.get("source") or "display")
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/timer",
        vol.Required("device_id"): str,
        vol.Required("op"): vol.In(["started", "updated", "cancelled", "finished", "create"]),
        vol.Optional("name", default=""): vol.All(str, vol.Length(max=100)),
        vol.Optional("duration", default=0): vol.All(vol.Coerce(int), vol.Range(min=0, max=24 * 3600)),
        vol.Optional("left", default=0): vol.All(vol.Coerce(int), vol.Range(min=0, max=24 * 3600)),
        vol.Optional("timer_id", default=""): vol.All(str, vol.Length(max=64)),
        # ab 3.2.8b5 (App ab 3.4.7b7): lokaler Timer angehalten → Spiegel zeigen ihn pausiert
        vol.Optional("active", default=True): bool,
    }
)
@websocket_api.async_response
async def ws_device_timer(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Lokaler Timer der App (ab 3.2.7b3, App ab 3.4.6rc4): Stand an Spiegel-Displays, Ablauf → hapanel_timer_finished.

    Ab 3.2.8b3 (App ab 3.4.7b5) op ``create``: Timer in der Timer-Liste des Displays anlegen (zentrale Stelle). Ohne
    Timer-Liste Fehler ``no_timer_list`` – die App startet dann einen lokalen Timer wie bisher.
    """
    from . import voice_timer_end
    from .timer_mirror import get_mirror

    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or msg["device_id"] not in hub.online or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], LookupError())
        return
    if msg["op"] == "create":
        from homeassistant.exceptions import HomeAssistantError  # noqa: PLC0415

        if not 1 <= msg["duration"] <= 24 * 3600:
            connection.send_error(msg["id"], "invalid_duration", "Duration must be 1 s to 24 h")
            return
        try:
            entity_id = await voice_timer_end.async_create_timer(hass, msg["device_id"], dev, msg["duration"], msg["name"])
        except (HomeAssistantError, vol.Invalid) as err:
            connection.send_error(msg["id"], "create_failed", str(err))
            return
        if entity_id is None:
            connection.send_error(msg["id"], "no_timer_list", "Display has no timer list")
            return
        connection.send_result(msg["id"], {"entity_id": entity_id})
        return
    if msg["timer_id"]:
        get_mirror(hass).update(msg["device_id"], msg["op"], msg["timer_id"], msg["name"], msg["duration"], msg["left"],
                                msg["op"] != "finished" and msg["active"])
    if msg["op"] == "finished":
        voice_timer_end.fire_finished(hass, msg["device_id"], msg["name"], msg["duration"], "local", msg["timer_id"])
        # ab 3.2.8b8: auf dem Lautsprecher; hat die App wegen „Lautsprecher“ geschwiegen und er spielt nicht, klingelt das Display
        hass.async_create_task(voice_timer_end.async_speaker_end(hass, hub, msg["device_id"], msg["name"], msg["timer_id"],
                                                                 msg["duration"], local=True))
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/speaker",
        vol.Required("device_id"): str,
        vol.Required("urls"): vol.All([vol.All(str, vol.Length(min=1, max=2000))], vol.Length(min=1, max=4)),
        vol.Optional("text", default=""): vol.All(str, vol.Length(max=4000)),
    }
)
@websocket_api.async_response
async def ws_device_speaker(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sprachantwort/Ansage des Displays auf seinem Lautsprecher (ab 3.2.8b8, App ab 3.4.7b8).

    Antwortet erst, wenn der Lautsprecher fertig ist (die App hört danach bei Rückfragen wieder zu). Fehler
    ``no_speaker`` (keiner gewählt / nicht erreichbar) oder ``speaker_failed`` – die App spielt dann selbst."""
    from homeassistant.exceptions import HomeAssistantError  # noqa: PLC0415

    from . import speaker  # noqa: PLC0415

    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or msg["device_id"] not in hub.online or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], LookupError())
        return
    entity_id = speaker.speaker_of(dev)
    if not entity_id or not speaker.available(hass, entity_id):
        connection.send_error(msg["id"], "no_speaker", "No speaker selected or speaker not available")
        return
    try:
        # ab 3.2.8rc1: Ansage oder Sprachantwort? (Ankündigungston „Nicht bei Sprachantworten“)
        chime = speaker.chime_for(speaker.chime_of(dev), speaker.is_announcing(hass, msg["device_id"], dev))
        await speaker.async_play(hass, entity_id, msg["urls"], msg["text"], chime=chime)
    except (HomeAssistantError, vol.Invalid) as err:
        _LOGGER.warning("Lautsprecher %s für %s: %s", entity_id, msg["device_id"], err)
        connection.send_error(msg["id"], "speaker_failed", str(err))
        return
    connection.send_result(msg["id"], {"entity_id": entity_id})


@websocket_api.websocket_command(
    {vol.Required("type"): "hapanel/device/mode", vol.Required("device_id"): str, vol.Required("mode_id"): str,
     vol.Optional("minutes"): vol.Coerce(int)}
)
@websocket_api.async_response
async def ws_device_mode(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Schnellwahl am Display (ab 3.1.0, App ab 3.1): Modus umschalten, optional für minutes Minuten."""
    from datetime import timedelta

    from .modes import get_manager

    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or msg["device_id"] not in hub.online or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], LookupError())
        return
    m = get_manager(hass)
    until = m.until_from(timedelta(minutes=msg["minutes"]), None) if msg.get("minutes") else None
    try:
        await m.async_activate(msg["device_id"], msg["mode_id"], "display", until)
    except (ValueError, LookupError) as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"], m.state(msg["device_id"]))


@websocket_api.websocket_command(
    {vol.Required("type"): "hapanel/device/person", vol.Required("device_id"): str, vol.Required("person_id"): str}
)
@websocket_api.async_response
async def ws_device_person(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ab 3.2.9a18 (App ≥ 3.4.9a2): Benutzer am Display wechseln (Antippen des Symbols, Geste/Taste, Schoner-Rückfall).
    Die PIN-Prüfung beim Wechsel zu mehr Rechten macht die App (Hash der Einstellungs-PIN)."""
    from .modes import get_manager

    hub = get_hub(hass)
    dev = hub.devices.get(msg["device_id"])
    user_id = connection.user.id if connection.user else None
    if dev is None or msg["device_id"] not in hub.online or (dev.get("user_id") and user_id != dev.get("user_id")):
        _device_error(connection, msg["id"], LookupError())
        return
    m = get_manager(hass)
    try:
        await m.async_set_person(msg["device_id"], msg["person_id"], "display")
    except (ValueError, LookupError) as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"], m.person_state(msg["device_id"]))


# --- Fremdsymbole (ios:, phu: …): im Browser aufgelöst, von der App gezeichnet ---


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/icons/missing"})
@websocket_api.async_response
async def ws_icons_missing(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Fremdsymbole der zugewiesenen Dashboards, deren Pfad noch fehlt."""
    from .checker import get_checker  # noqa: PLC0415 - vermeidet Importzyklus

    checker = get_checker(hass)
    await checker.async_load()
    connection.send_result(msg["id"], {"missing": checker.missing_icons()})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/icons/store",
        vol.Required("icons"): {str: {vol.Required("viewBox"): str, vol.Required("path"): str}},
    }
)
@websocket_api.async_response
async def ws_icons_store(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Im Browser aufgelöste Symbole übernehmen."""
    from .checker import get_checker  # noqa: PLC0415

    icons = {k.strip(): v for k, v in msg["icons"].items() if ":" in k and len(v["path"]) < 200_000}
    connection.send_result(msg["id"], {"stored": await get_checker(hass).async_store_icons(icons)})


@websocket_api.websocket_command({vol.Required("type"): "hapanel/icons/get", vol.Optional("names"): [str]})
@websocket_api.async_response
async def ws_icons_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Symbolpfade für die App (wie die übrigen Gerätebefehle ohne Admin)."""
    from .checker import get_checker  # noqa: PLC0415

    checker = get_checker(hass)
    await checker.async_load()
    names = msg.get("names")
    icons = checker.icons if names is None else {n: checker.icons[n] for n in names if n in checker.icons}
    connection.send_result(msg["id"], {"icons": icons})


# --- Registry-Optionen, die das Display (Nicht-Admin) selbst nicht lesen darf ---


@websocket_api.websocket_command({vol.Required("type"): "hapanel/timer_presets"})
@callback
def ws_timer_presets(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Voreinstellungen der Timer (Entitätsoptionen timer.presets, Sekunden) für die Kachelfunktion timer-presets.

    Bewusst ohne require_admin: HA liest sie im Frontend aus config/entity_registry/list (nur Admin);
    das Display meldet sich mit einem Nicht-Admin-Benutzer an. Herausgegeben werden nur diese Zahlen.
    """
    out: dict[str, list[int]] = {}
    for entry in er.async_get(hass).entities.values():
        if entry.domain != "timer":
            continue
        presets = ((entry.options or {}).get("timer") or {}).get("presets")
        if isinstance(presets, list):
            vals = sorted({int(float(p)) for p in presets if isinstance(p, (int, float, str)) and str(p).replace(".", "", 1).isdigit() and float(p) > 0})
            if vals:
                out[entry.entity_id] = vals
    connection.send_result(msg["id"], {"presets": out})


# --- Automatische Dashboards (ab 1.4.0, strategy/) ----------------------------------------------


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/dashboard/resolve",
        vol.Required("url_path"): str,
        vol.Optional("language", default=""): str,
    }
)
@websocket_api.async_response
async def ws_dashboard_resolve(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Strategie-Dashboard (automatisch erzeugt, Übersicht, eigene Strategien) als fertige Lovelace-Konfiguration."""
    from .strategy import StrategyError, get_engine

    refresh = hass.auth.async_get_refresh_token(connection.refresh_token_id) if connection.refresh_token_id else None
    language = msg["language"] or hass.config.language or "en"
    try:
        res = await get_engine(hass).async_resolve(connection.user, refresh, msg["url_path"], language)
    except StrategyError as err:
        connection.send_error(msg["id"], err.code, str(err))
        return
    except Exception as err:  # noqa: BLE001 - Strategie-Code ist fremd; Fehler als Antwort statt Abbruch
        _LOGGER.exception("Dashboard %s nicht auflösbar", msg["url_path"])
        connection.send_error(msg["id"], "failed", str(err))
        return
    connection.send_result(msg["id"], res)


# ab 3.2.0: ESP-Displays (Firmware HA Panel ESP) – Liste und Dashboard-Wahl, nur Admin (Konfigseite)
@websocket_api.websocket_command({vol.Required("type"): "hapanel/esp/list"})
@websocket_api.require_admin
@callback
def ws_esp_list(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ESP-Displays mit Dashboard, Ansicht, Layout-Kennung und ausgelassenen Karten."""
    from .esp_display import get_manager

    manager = get_manager(hass)
    connection.send_result(msg["id"], [
        {"device_id": d.device_id, "name": d.name, "node": d.node, "dashboard": d.dashboard, "view": d.view,
         "online": manager.online(d), "layout_id": d.layout_id, "entities": sorted(d.entities),
         "layout": d.layout, "hidden": d.hidden, "overrides": manager.overrides(d.device_id),
         "skipped": [{"view": s.view, "card": s.card, "reason": s.reason} for s in d.skipped]}
        for d in manager.displays.values()
    ])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/esp/set",
        vol.Required("device_id"): str,
        vol.Required("dashboard"): str,
        vol.Optional("view"): vol.Any(str, None),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_esp_set(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Dashboard (und optional Ansicht) eines ESP-Displays wählen; das Layout geht sofort raus."""
    from .esp_display import get_manager

    await get_manager(hass).async_set(msg["device_id"], msg["dashboard"], msg.get("view"))
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/esp/override",
        vol.Required("device_id"): str,
        vol.Required("entity"): str,
        # {"hide": bool, "w": 1–4, "n": name}; null or {} = back to what the dashboard says
        vol.Required("value"): vol.Any(dict, None),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_esp_override(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """ESP-Anpassung einer Entität (ausblenden, Breite, Name) – nur fürs ESP-Display, das Dashboard bleibt unverändert."""
    from .esp_display import get_manager

    manager = get_manager(hass)
    if msg["device_id"] not in manager.displays:
        connection.send_error(msg["id"], "not_found", "ESP display not found")
        return
    await manager.async_override(msg["device_id"], msg["entity"], msg["value"])
    connection.send_result(msg["id"])
