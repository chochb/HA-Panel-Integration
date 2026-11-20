"""WebSocket-Befehle des Panel-Builders.

Lesen und Schreiben der Dashboards übernimmt das Frontend über die offiziellen
Lovelace-Befehle. Hier liegen nur Prüfung, Bereinigung und Sicherungen.
"""

from __future__ import annotations

from typing import Any
import uuid

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import analyzer, approval
from .devices import DeviceError, get_hub
from .i18n import lang_of, text
from .const import DOMAIN, BACKUPS_PER_DASHBOARD, DATA_CAPS, DATA_STORE, STORAGE_KEY, STORAGE_VERSION


@callback
def async_register(hass: HomeAssistant) -> None:
    """Befehle registrieren."""
    for handler in (
        ws_capabilities, ws_analyze, ws_apply, ws_backup_save, ws_backup_list, ws_backup_get,
        ws_device_subscribe, ws_device_result, ws_devices, ws_preview, ws_device_set_dashboard, ws_device_navigate, ws_device_state, ws_device_set_theme,
        ws_report, ws_ignore, ws_fix, ws_icons_missing, ws_icons_store, ws_icons_get, ws_timer_presets,
    ):
        websocket_api.async_register_command(hass, handler)


async def _caps(hass: HomeAssistant) -> dict[str, Any]:
    if DATA_CAPS not in hass.data:
        hass.data[DATA_CAPS] = await hass.async_add_executor_job(analyzer.load_capabilities)
    return hass.data[DATA_CAPS]


def _error(connection: websocket_api.ActiveConnection, msg_id: int, code: str, key: str, message: str, **placeholders: str) -> None:
    """Fehler mit englischem Text (HA-Konvention) und Übersetzungsschlüssel.

    Die Seite „Wanddisplays“ zeigt je Schlüssel den Text in der Sprache des Benutzers (frontend/src/i18n, err_<key>);
    dieselben Schlüssel stehen unter exceptions in strings.json. Andere Clients sehen den englischen Text.
    """
    connection.send_error(
        msg_id, code, message, translation_domain=DOMAIN, translation_key=key, translation_placeholders=placeholders or None
    )


def _device_error(connection: websocket_api.ActiveConnection, msg_id: int, err: LookupError) -> None:
    key = err.key if isinstance(err, DeviceError) else "device_unknown"
    _error(connection, msg_id, websocket_api.ERR_NOT_FOUND, key, str(err))


def _store(hass: HomeAssistant) -> Store:
    if DATA_STORE not in hass.data:
        hass.data[DATA_STORE] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    return hass.data[DATA_STORE]


async def _backups(hass: HomeAssistant) -> list[dict[str, Any]]:
    data = await _store(hass).async_load() or {}
    return list(data.get("backups", []))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/capabilities"})
@websocket_api.async_response
async def ws_capabilities(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Fähigkeitsliste der App."""
    connection.send_result(msg["id"], await _caps(hass))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/analyze",
        vol.Required("config"): dict,
        vol.Optional("url_path"): vol.Any(str, None),
        vol.Optional("language"): str,
    }
)
@websocket_api.async_response
async def ws_analyze(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Dashboard-Konfiguration prüfen."""
    caps = await _caps(hass)
    lang = msg.get("language") or hass.config.language
    connection.send_result(msg["id"], analyzer.analyze(msg["config"], msg.get("url_path"), caps, None, lang))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/apply",
        vol.Required("config"): dict,
        vol.Required("targets"): [[vol.Any(str, int)]],
        vol.Optional("replace", default=[]): [{vol.Required("path"): [vol.Any(str, int)], vol.Required("card"): dict}],
    }
)
@callback
def ws_apply(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Bereinigte Konfiguration berechnen (speichert nichts)."""
    connection.send_result(msg["id"], {"config": analyzer.apply_removals(msg["config"], msg["targets"], msg["replace"])})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/backup/save",
        vol.Required("url_path"): str,
        vol.Required("config"): dict,
        vol.Optional("title", default=""): str,
        vol.Optional("reason", default=""): str,
    }
)
@websocket_api.async_response
async def ws_backup_save(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sicherung anlegen; je Dashboard bleiben die neuesten Einträge erhalten."""
    entry = await async_save_backup(hass, msg["url_path"], msg["config"], msg["title"], msg["reason"])
    connection.send_result(msg["id"], {"id": entry["id"], "created": entry["created"]})


async def async_save_backup(hass: HomeAssistant, url_path: str, config: dict[str, Any], title: str, reason: str) -> dict[str, Any]:
    """Sicherung eines Dashboards anlegen (auch für Reparaturen)."""
    backups = await _backups(hass)
    entry = {
        "id": uuid.uuid4().hex,
        "url_path": url_path,
        "title": title,
        "reason": reason,
        "created": dt_util.utcnow().isoformat(),
        "config": config,
    }
    backups.append(entry)
    same = [b for b in backups if b["url_path"] == url_path]
    drop = {b["id"] for b in same[:-BACKUPS_PER_DASHBOARD]}
    backups = [b for b in backups if b["id"] not in drop]
    await _store(hass).async_save({"backups": backups})
    return entry


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/backup/list", vol.Optional("url_path"): str})
@websocket_api.async_response
async def ws_backup_list(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sicherungen ohne Inhalt, neueste zuerst."""
    backups = await _backups(hass)
    if msg.get("url_path"):
        backups = [b for b in backups if b["url_path"] == msg["url_path"]]
    result = [{k: v for k, v in b.items() if k != "config"} for b in reversed(backups)]
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/backup/get", vol.Required("backup_id"): str})
@websocket_api.async_response
async def ws_backup_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Eine Sicherung mit Inhalt."""
    for b in await _backups(hass):
        if b["id"] == msg["backup_id"]:
            connection.send_result(msg["id"], b)
            return
    _error(connection, msg["id"], websocket_api.ERR_NOT_FOUND, "backup_not_found", "Backup not found")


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
        # ab App 0.95: {ip, mac} für die Zuordnung zu ShellyElevate; Funktionen, die die App selbst übernimmt
        vol.Optional("network"): {vol.Optional("ip"): str, vol.Optional("mac"): str},
        vol.Optional("takes_over"): [str],
        # ab App 1.04: Schlüssel des Displays ("" = noch keiner); fehlt das Feld, ist die App älter (approval.py)
        vol.Optional("key"): str,
        # ab App 1.05: Zugangsart {type: refresh|token, client_id} – die Integration stellt den Refresh-Token aus (login.py)
        vol.Optional("login"): dict,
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
    result: dict[str, Any] = {"night": bool(dev.get("night", False)), "debug": bool(dev.get("debug", False)),
                              "screen": dev.get("screen") or {}}
    if new_key:
        result["key"] = new_key
    if dev.get("mode"):
        result["mode"] = dev["mode"]
    connection.send_result(msg_id, result)
    # Zugang prüfen bzw. neu ausstellen (Benutzer „Shelly Elevate“), nicht blockierend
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
        vol.Optional("debug_result"): dict,
        vol.Optional("stats"): {str: vol.Any(int, float, None)},
        # ab App 0.98: Bildschirm-Zustand und geänderte Übernahmen
        vol.Optional("screen"): dict,
        vol.Optional("takes_over"): [str],
    }
)
@websocket_api.async_response
async def ws_device_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Display meldet geänderten Zustand (ab App 0.27: Theme). Nur der Benutzer, mit dem es angemeldet ist."""
    try:
        await get_hub(hass).async_update_state(msg["device_id"], connection.user.id if connection.user else None,
                                               theme=msg.get("theme"), debug_result=msg.get("debug_result"),
                                               stats=msg.get("stats"), screen=msg.get("screen"),
                                               takes_over=msg.get("takes_over"))
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"])


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/set_theme",
        vol.Required("device_id"): str,
        vol.Required("theme"): str,
        vol.Required("mode"): vol.In(["light", "dark", "auto"]),
    }
)
@websocket_api.async_response
async def ws_device_set_theme(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Theme und Modus für ein Display (ab 0.18.0): Theme an jede Ansicht seines Dashboards (HA-Standard `theme`,
    mit Sicherung), Modus je Display in der Integration. Ältere Apps lesen das Theme aus dem Profil (bleibt unverändert)."""
    from .checker import async_load_dashboard, dashboard_title, lovelace_dashboards

    hub = get_hub(hass)
    await hub.async_load()
    dev = hub.devices.get(msg["device_id"])
    if dev is None:
        _error(connection, msg["id"], websocket_api.ERR_NOT_FOUND, "device_unknown", "Unknown display")
        return
    url = dev.get("target") or dev.get("dashboard") or ""
    cfg = await async_load_dashboard(hass, url) if url else None
    if cfg is None or url not in lovelace_dashboards(hass):
        _error(connection, msg["id"], websocket_api.ERR_NOT_FOUND, "dashboard_not_found", "Dashboard not found")
        return
    theme = msg["theme"]
    views = cfg.get("views") or []
    if any((v.get("theme") or "") != theme for v in views if isinstance(v, dict)):
        await async_save_backup(hass, url, cfg, dashboard_title(hass, url), "vor Theme")
        for v in views:
            if not isinstance(v, dict):
                continue
            if theme:
                v["theme"] = theme
            else:
                v.pop("theme", None)
        await lovelace_dashboards(hass)[url].async_save(cfg)
    await hub.async_set_mode(msg["device_id"], msg["mode"])
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/devices"})
@websocket_api.async_response
async def ws_devices(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Bekannte Displays mit Online-Status; dazu HA-Gerät, Entitäten (Schlüssel → entity_id) und ShellyElevate-Zuordnung
    für den Reiter „Display“ der Seite (ab 0.16.0)."""
    from homeassistant.helpers import device_registry as dr

    from . import elevate

    hub = get_hub(hass)
    devices = await hub.async_list()
    entries = hass.config_entries.async_entries(DOMAIN)
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    reg_entities = [e for entry in entries for e in er.async_entries_for_config_entry(ent_reg, entry.entry_id)]
    reg_devices = [d for entry in entries for d in dr.async_entries_for_config_entry(dev_reg, entry.entry_id)]
    for d in devices:
        dev_id = d["device_id"]
        prefix = f"{dev_id}_"
        d["entities"] = {e.unique_id[len(prefix):]: e.entity_id for e in reg_entities if e.unique_id.startswith(prefix)}
        d["ha_device_id"] = next((x.id for x in reg_devices if (DOMAIN, dev_id) in x.identifiers), None)
        res = hub.elevate.get(dev_id) or {}
        linked = elevate.find_device(hass, hub.devices.get(dev_id, {}))
        d["elevate"] = {"status": res.get("status"), "entry": res.get("entry"), "device_id": linked.id if linked else None}
    connection.send_result(msg["id"], devices)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/preview",
        vol.Required("device_id"): str,
        vol.Optional("source", default="config"): vol.In(["config", "screen"]),
        vol.Optional("config"): dict,
        vol.Optional("view", default=0): int,
        vol.Optional("scale", default=1.0): vol.All(vol.Coerce(float), vol.Range(min=0.1, max=1.0)),
        vol.Optional("quality", default=85): vol.All(int, vol.Range(min=30, max=95)),
        vol.Optional("full", default=False): bool,
        vol.Optional("popup", default=""): str,
    }
)
@websocket_api.async_response
async def ws_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Echtbild vom Display: Entwurf rendern lassen (source=config) oder aktuellen Bildschirm (source=screen)."""
    if msg["source"] == "config" and "config" not in msg:
        _error(connection, msg["id"], websocket_api.ERR_INVALID_FORMAT, "config_missing", "config is missing")
        return
    payload = {
        "type": "render", "source": msg["source"], "view": msg["view"], "scale": msg["scale"], "quality": msg["quality"],
        "full": msg["full"], "popup": msg["popup"],
    }
    if msg["source"] == "config":
        payload["config"] = msg["config"]
    try:
        result = await get_hub(hass).async_request(msg["device_id"], payload)
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    except TimeoutError:
        _error(connection, msg["id"], websocket_api.ERR_TIMEOUT, "device_timeout", "Display did not respond in time")
        return
    if result.get("error"):
        if result.get("error_key"):
            # App ab 0.21: bekannter Fehler mit Schlüssel; ohne Übersetzung zeigt die Seite den englischen Text der App
            _error(connection, msg["id"], websocket_api.ERR_UNKNOWN_ERROR, f"app_{result['error_key']}", str(result["error"]),
                   detail=str(result.get("error_detail") or ""))
        else:
            # ältere App: Freitext; die Seite stellt „Display meldet einen Fehler“ voran
            _error(connection, msg["id"], websocket_api.ERR_UNKNOWN_ERROR, "device_error", str(result["error"]), error=str(result["error"]))
        return
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/set_dashboard",
        vol.Required("device_id"): str,
        vol.Required("url_path"): str,
    }
)
@websocket_api.async_response
async def ws_device_set_dashboard(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Dem Display ein anderes Dashboard zuweisen; die App lädt danach neu."""
    try:
        await get_hub(hass).async_set_target(msg["device_id"], msg["url_path"])
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/device/navigate",
        vol.Required("device_id"): str,
        vol.Required("path"): str,
    }
)
@websocket_api.async_response
async def ws_device_navigate(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Display auf eine Ansicht/Unteransicht/ein Pop-up (#hash) umschalten (Vergleichsansicht)."""
    try:
        await get_hub(hass).async_request(msg["device_id"], {"type": "navigate", "path": msg["path"]}, timeout=5)
    except LookupError as err:
        _device_error(connection, msg["id"], err)
        return
    except TimeoutError:
        _error(connection, msg["id"], websocket_api.ERR_TIMEOUT, "device_timeout", "Display did not respond in time")
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/report",
        vol.Required("device_id"): str,
        vol.Optional("refresh", default=False): bool,
        vol.Optional("language"): str,
    }
)
@websocket_api.async_response
async def ws_report(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Prüfergebnis eines Displays (Prüfliste) inkl. ignorierter Befunde.

    language (optional, Sprache des HA-Benutzers): Weicht sie von der Sprache der letzten Prüfung ab
    (Systemsprache), wird die gespeicherte Konfiguration ohne neue Prüfung in dieser Sprache ausgewertet.
    Die Kennungen der Befunde sind sprachunabhängig; Ignorieren gilt also weiter.
    """
    from .checker import dashboard_title, get_checker

    checker = get_checker(hass)
    res = checker.results.get(msg["device_id"])
    if res is None or msg["refresh"]:
        res = await checker.async_check(msg["device_id"])
    if res is None:
        _error(connection, msg["id"], websocket_api.ERR_NOT_FOUND, "device_unknown", "Unknown display")
        return
    url = res.get("dashboard") or ""
    analysis = res.get("analysis")
    error = res.get("error")
    if lang := msg.get("language"):
        code = lang_of(lang)
        if analysis and res.get("config") is not None and analysis.get("language") != code:
            caps = await checker.caps_for(msg["device_id"])
            analysis = analyzer.analyze(res["config"], url, caps, set(checker.icons), lang, checker.theme_info(res.get("theme")))
        if isinstance(res.get("error_msg"), list):
            error = text(lang, res["error_msg"][0], **res["error_msg"][1])
    connection.send_result(msg["id"], {
        "dashboard": url,
        "title": dashboard_title(hass, url) if url else "",
        "checked": res.get("checked"),
        "error": error,
        "analysis": analysis,
        "ignored": sorted(checker.ignored.get(url, set())),
    })


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "hapanel/ignore", vol.Required("url_path"): str, vol.Required("keys"): [str], vol.Optional("ignored", default=True): bool}
)
@websocket_api.async_response
async def ws_ignore(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Befunde ignorieren bzw. wieder anzeigen."""
    from .checker import get_checker

    await get_checker(hass).async_set_ignored(msg["url_path"], msg["keys"], msg["ignored"])
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/fix",
        vol.Required("url_path"): str,
        vol.Optional("remove", default=[]): [[vol.Any(str, int)]],
        vol.Optional("replace", default=[]): [{vol.Required("path"): [vol.Any(str, int)], vol.Required("card"): dict}],
    }
)
@websocket_api.async_response
async def ws_fix(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Karten ersetzen/entfernen: Sicherung anlegen, Dashboard speichern (löst Neuprüfung aus)."""
    from .checker import async_load_dashboard, dashboard_title, lovelace_dashboards

    url = msg["url_path"]
    config = await async_load_dashboard(hass, url)
    if config is None:
        _error(connection, msg["id"], websocket_api.ERR_NOT_FOUND, "dashboard_not_found", "Dashboard does not exist")
        return
    await async_save_backup(hass, url, config, dashboard_title(hass, url), "vor Änderung aus der Prüfliste")
    cleaned = analyzer.apply_removals(config, msg["remove"], msg["replace"])
    await lovelace_dashboards(hass)[url].async_save(cleaned)
    connection.send_result(msg["id"], {"ok": True})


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
