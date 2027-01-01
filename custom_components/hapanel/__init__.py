"""HA Panel – Integration für die native Wanddisplay-App HA Panel.

Jedes Display ist ein HA-Gerät: Auswahl „Dashboard“ (Soll liegt in der Integration),
Sensor „Probleme“, Verbindung. Das zugewiesene Dashboard wird regelmäßig gegen die
Fähigkeiten der App geprüft; Befunde stehen als Reparaturen in HA.
"""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import SIGNAL_CONFIG_ENTRY_CHANGED, ConfigEntry, ConfigEntryChange
from homeassistant.core import CoreState, Event, HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError, Unauthorized
import voluptuous as vol
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.typing import ConfigType

# Every module that is otherwise imported on demand is imported here: the package import runs in the executor,
# an import inside an async function would run on the event loop (config_api reads manifest.json at import).
from . import (  # noqa: F401 - preloaded
    adb, analyzer, approval, esp_display, assist_satellite, blueprints, battery, config_api, daynight, dictate, display_config, dist, gestures,
    icons, installer, layout, login, migrate, notifications, onboard, pixabay, presence, saver, setup_flow, strategy,
    stylecheck, switchover, thermo_watch, thermostat, websocket_api,
)
from .checker import get_checker
from . import providers as providers_mod
from .const import DOMAIN, HUB_UNIQUE_ID, PLATFORMS, SIGNAL_DEVICE_UPDATE, SIGNAL_PROVIDERS, hub_entries
from .devices import get_hub

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """WS-Befehle und Aktionen einmalig registrieren."""
    websocket_api.async_register(hass)
    config_api.async_register(hass)

    async def _install(call: ServiceCall) -> ServiceResponse:
        """HA Panel auf einem Display per IP installieren bzw. aktualisieren (nur Admin)."""
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None or not user.is_admin:
                raise Unauthorized(context=call.context)
        return await installer.async_install(hass, call.data["host"], call.data.get("dashboard"), call.data.get("update_only", False),
                                             title=call.data.get("name"))

    async def _fetch_update(call: ServiceCall) -> ServiceResponse:
        """Neue App-Version sofort von der eingestellten Quelle holen (ab 0.27.0)."""
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None or not user.is_admin:
                raise Unauthorized(context=call.context)
        entries = hub_entries(hass)
        source = dist.apk_source(entries[0].options) if entries else None
        if not source:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="fetch_no_source")
        try:
            return await dist.async_fetch_all(hass, entries[0].options)
        except dist.FetchError as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="fetch_failed",
                                     translation_placeholders={"error": str(err)}) from err

    hass.services.async_register(DOMAIN, "fetch_update", _fetch_update, supports_response=SupportsResponse.OPTIONAL)

    async def _notify(call: ServiceCall) -> None:
        """Mitteilung an ein oder mehrere Displays (ab 2.4.7, HP-129): Ziel Gerät/Bereich statt notify.hapanel_<name>;
        Grundlage für den mitgelieferten Blueprint."""
        from homeassistant.helpers import device_registry as dr

        # Ziel selbst auflösen (Geräte und Bereiche): der Service-Helfer dafür ist zwischen HA-Versionen umgezogen
        reg = dr.async_get(hass)
        devs = [reg.async_get(d) for d in cv.ensure_list(call.data.get("device_id"))]
        for area in cv.ensure_list(call.data.get("area_id")):
            devs += dr.async_entries_for_area(reg, area)
        ids = {i[1] for dev in devs if dev for i in dev.identifiers if i[0] == DOMAIN}
        if not ids:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="notify_no_display")
        notifier = notifications.get_notifier(hass)
        for dev_id in sorted(ids):
            await notifier.async_send(dev_id, call.data["message"], call.data.get("title"), call.data.get("data"))

    hass.services.async_register(
        DOMAIN, "notify", _notify,
        schema=vol.Schema({vol.Required("message"): cv.string, vol.Optional("title"): cv.string,
                           vol.Optional("data"): dict}, extra=vol.ALLOW_EXTRA),
    )
    blueprints.async_install(hass)

    async def _adb_pair(call: ServiceCall) -> ServiceResponse:
        """Eigenen adb-Zugang am Display freigeben lassen (ab 0.31.0): verbinden und bis zu 60 s auf „Zulassen“ warten."""
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None or not user.is_admin:
                raise Unauthorized(context=call.context)
        from homeassistant.helpers import device_registry as dr, issue_registry as ir

        from . import adb

        device = dr.async_get(hass).async_get(call.data["device_id"])
        dev_id = next((i[1] for i in (device.identifiers if device else ()) if i[0] == DOMAIN), None)
        hub = get_hub(hass)
        await hub.async_load()
        host = ((hub.devices.get(dev_id) or {}).get("network") or {}).get("ip") if dev_id else None
        if not host:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="install_no_id")
        from .installer import adb_open

        async with adb_open(hass, dev_id, host):
            state = await adb.async_check(hass, host, auth_timeout=60.0)
        if state != "ok":
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="adb_pair_failed", translation_placeholders={"state": state})
        ir.async_delete_issue(hass, DOMAIN, f"adb_unauthorized_{host}")
        return {"host": host, "state": state}

    async def _set_mode(call: ServiceCall) -> None:
        """Modus je Display umschalten (ab 3.1.0); optional für eine Dauer bzw. bis zu einem Zeitpunkt."""
        from homeassistant.helpers import device_registry as dr

        from . import modes

        reg = dr.async_get(hass)
        devs = [reg.async_get(d) for d in cv.ensure_list(call.data.get("device_id"))]
        for area in cv.ensure_list(call.data.get("area_id")):
            devs += dr.async_entries_for_area(reg, area)
        ids = {i[1] for dev in devs if dev for i in dev.identifiers if i[0] == DOMAIN}
        if not ids:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="notify_no_display")
        await get_hub(hass).async_load()
        manager = modes.get_manager(hass)
        mode_id = manager.by_name(call.data["mode"])
        if mode_id is None:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="mode_unknown",
                                         translation_placeholders={"mode": call.data["mode"]})
        until = manager.until_from(call.data.get("duration"), call.data.get("until"))
        for dev_id in sorted(ids):
            await manager.async_activate(dev_id, mode_id, "automation", until)

    async def _set_person(call: ServiceCall) -> None:
        """ab 3.2.9a18: Benutzer je Display wechseln (Name, Kennung oder person.*; „Kein Benutzer“/none = Display-Standard)."""
        from homeassistant.helpers import device_registry as dr

        from . import modes

        reg = dr.async_get(hass)
        devs = [reg.async_get(d) for d in cv.ensure_list(call.data.get("device_id"))]
        for area in cv.ensure_list(call.data.get("area_id")):
            devs += dr.async_entries_for_area(reg, area)
        ids = {i[1] for dev in devs if dev for i in dev.identifiers if i[0] == DOMAIN}
        if not ids:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="notify_no_display")
        await get_hub(hass).async_load()
        manager = modes.get_manager(hass)
        pid = manager.person_by_name(call.data["person"])
        if pid is None:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="mode_unknown",
                                         translation_placeholders={"mode": call.data["person"]})
        for dev_id in sorted(ids):
            await manager.async_set_person(dev_id, pid, "automation")

    hass.services.async_register(
        DOMAIN, "set_person", _set_person,
        schema=vol.Schema({vol.Required("person"): cv.string}, extra=vol.ALLOW_EXTRA),
    )
    hass.services.async_register(
        DOMAIN, "set_mode", _set_mode,
        schema=vol.Schema({vol.Required("mode"): cv.string, vol.Optional("duration"): cv.positive_time_period,
                           vol.Optional("until"): cv.datetime}, extra=vol.ALLOW_EXTRA),
    )

    async def _start_timer(call: ServiceCall) -> None:
        """Timer am Display starten (ab 3.2.7b3, App ab 3.4.6rc4) – derselbe Timer wie per Geste/Einstellungen.

        Ab 3.2.8b3: in der Timer-Liste des Displays (zentrale Stelle, wie timer_list.create_timer); nur ohne Timer-Liste
        (HA vor 2026.12) als lokaler Timer der App.
        """
        from .voice_timer_end import async_create_timer

        from homeassistant.helpers import device_registry as dr

        reg = dr.async_get(hass)
        devs = [reg.async_get(d) for d in cv.ensure_list(call.data.get("device_id"))]
        for area in cv.ensure_list(call.data.get("area_id")):
            devs += dr.async_entries_for_area(reg, area)
        ids = {i[1] for dev in devs if dev for i in dev.identifiers if i[0] == DOMAIN}
        if not ids:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="notify_no_display")
        hub = get_hub(hass)
        seconds = int(call.data["duration"].total_seconds())
        if not 1 <= seconds <= 24 * 3600:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="timer_duration")
        sent = 0
        for dev_id in sorted(ids):
            if await async_create_timer(hass, dev_id, hub.devices.get(dev_id), seconds, call.data.get("name", "")):
                sent += 1
            elif send := hub.online.get(dev_id):
                send({"type": "timer_start", "duration": seconds, "name": call.data.get("name", "")})
                sent += 1
        if not sent:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="timer_offline")

    hass.services.async_register(
        DOMAIN, "start_timer", _start_timer,
        schema=vol.Schema({vol.Required("duration"): cv.positive_time_period, vol.Optional("name", default=""): cv.string},
                          extra=vol.ALLOW_EXTRA),
    )

    def _online_targets(call: ServiceCall) -> list[Any]:
        """Verbundene Displays des Ziels (Geräte und Bereiche) als Sendefunktionen; Fehler, wenn keines gewählt oder verbunden ist."""
        from homeassistant.helpers import device_registry as dr

        reg = dr.async_get(hass)
        devs = [reg.async_get(d) for d in cv.ensure_list(call.data.get("device_id"))]
        for area in cv.ensure_list(call.data.get("area_id")):
            devs += dr.async_entries_for_area(reg, area)
        ids = {i[1] for dev in devs if dev for i in dev.identifiers if i[0] == DOMAIN}
        if not ids:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="notify_no_display")
        online = get_hub(hass).online
        sends = [online[d] for d in sorted(ids) if d in online]
        if not sends:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="timer_offline")
        return sends

    async def _navigate(call: ServiceCall) -> None:
        """Ansicht am Display öffnen (ab 3.2.9b1, App ab 3.4.8b3, Int#72); optional nach einer Zeit zurück zur vorigen Ansicht."""
        back = call.data.get("return_after")
        payload = {"type": "navigate", "path": call.data["path"]}
        if back:
            payload["return_after"] = int(back.total_seconds())
        for send in _online_targets(call):
            send(payload)

    hass.services.async_register(
        DOMAIN, "navigate", _navigate,
        schema=vol.Schema({vol.Required("path"): vol.All(cv.string, vol.Length(min=1)),
                           vol.Optional("return_after"): vol.All(cv.positive_time_period,
                                                                 vol.Range(max=timedelta(hours=24)))},
                          extra=vol.ALLOW_EXTRA),
    )

    async def _show_camera(call: ServiceCall) -> None:
        """Live-Bild einer Kamera als Vollbild über der aktuellen Ansicht (ab 3.2.9b1, App ab 3.4.8b3, Int#73).
        Tippen schließt; nach duration schließt es von selbst; gleicher tag ersetzt, notify clear_notification mit tag schließt."""
        payload = {"type": "show_camera", "entity_id": call.data["entity_id"], "tag": call.data.get("tag", "")}
        if dur := call.data.get("duration"):
            payload["duration"] = int(dur.total_seconds())
        for send in _online_targets(call):
            send(payload)

    hass.services.async_register(
        DOMAIN, "show_camera", _show_camera,
        schema=vol.Schema({vol.Required("entity_id"): cv.entity_domain("camera"),
                           vol.Optional("duration"): vol.All(cv.positive_time_period,
                                                             vol.Range(max=timedelta(hours=1))),
                           vol.Optional("tag", default=""): cv.string},
                          extra=vol.ALLOW_EXTRA),
    )

    hass.services.async_register(DOMAIN, "adb_pair", _adb_pair, schema=vol.Schema({vol.Required("device_id"): cv.string}),
                                 supports_response=SupportsResponse.OPTIONAL)

    hass.services.async_register(
        DOMAIN, "install", _install,
        schema=vol.Schema({vol.Required("host"): cv.string, vol.Optional("name"): cv.string,
                           vol.Optional("dashboard"): cv.string, vol.Optional("update_only", default=False): cv.boolean}),
        supports_response=SupportsResponse.OPTIONAL,
    )
    return True


def _platforms() -> list[str]:
    """Plattformen; ab 3.2.8b3 die Timer-Liste je Display, wenn HA die Domäne timer_list kennt (ab 2026.12)."""
    from .timer_list import supported

    return [*PLATFORMS, "timer_list"] if supported() else list(PLATFORMS)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Symbolskript, Display-Entitäten und Prüfung einrichten."""
    # Ab 0.25.0 keine eigenen Dashboard-Sicherungen mehr (Wiederherstellen gab es seit 0.19.0 nicht): alte Datei entfernen
    from homeassistant.helpers.storage import Store

    from .const import OLD_BACKUPS_STORAGE_KEY, STORAGE_VERSION

    await Store(hass, STORAGE_VERSION, OLD_BACKUPS_STORAGE_KEY).async_remove()
    # ab 3.0.0b2 (Paket C): Hub mit fester Kennung, damit Discovery-Abläufe je Display daneben laufen können
    if entry.unique_id is None:
        hass.config_entries.async_update_entry(entry, unique_id=HUB_UNIQUE_ID)
    await get_hub(hass).async_load()
    await icons.async_register(hass)
    # ab 0.45.0 (HP-084): Seitenleiste „HA Panel“ (Konfiguration je Display), Zeitplan-Helfer der Thermostate (HP-083)
    from . import config_api, thermostat as thermostat_mod

    await config_api.async_register_panel(hass)
    helper_watch = thermostat_mod.HelperWatch(hass, get_hub(hass))
    helper_watch.sync()
    entry.async_on_unload(async_dispatcher_connect(hass, f"{DOMAIN}_thermostat_config", helper_watch.sync))
    entry.async_on_unload(helper_watch.stop)
    # ab 3.0.1b8 (Debug-Strategie Stufe 2): HAs „Debug-Protokollierung“ schaltet die Displays auf „ausführlich“
    from . import debuglog

    entry.async_on_unload(debuglog.async_setup(hass, get_hub(hass)))
    # ab 3.1.0: Modi – alte Auswahl Hell/Dunkel umbenennen (vor den Plattformen), Zeitpläne/Dauer nach dem Start
    from homeassistant.helpers.start import async_at_started

    from . import modes

    await modes.async_migrate_theme_entity(hass)
    manager = modes.get_manager(hass)
    # callback: ein schlichtes lambda liefe als HassJob im Executor (fremder Thread)
    entry.async_on_unload(async_at_started(hass, callback(lambda _h: manager.start())))
    entry.async_on_unload(manager.stop)
    # ab 3.2.0: ESP-Displays (ESPHome-Firmware HA Panel ESP) – Layout, Zustände, Tipps
    esp = esp_display.get_manager(hass)
    entry.async_on_unload(async_at_started(hass, callback(lambda _h: hass.async_create_task(esp.async_start()))))
    entry.async_on_unload(esp.stop)
    # ab 3.2.3b3: Wache – HA Panel nach fremdem Force-Stop (z. B. Shelly Stargate) per adb wieder starten
    from .revive import Revive

    rev_hub = get_hub(hass)
    rev_hub.revive = Revive(hass, rev_hub)

    @callback
    def _revive_start(_h: HomeAssistant) -> None:
        for dev_id in list(rev_hub.devices):
            rev_hub.revive.watch(dev_id)

    @callback
    def _revive_stop() -> None:
        rev_hub.revive.stop()
        rev_hub.revive = None

    entry.async_on_unload(async_at_started(hass, _revive_start))
    entry.async_on_unload(_revive_stop)
    # ab 3.3.3: Verbindungsanalyse – wiederholte Abbrüche je Display als Reparatur mit Empfehlung
    from .connwatch import ConnWatch

    watch = ConnWatch(hass, rev_hub)
    await watch.async_load()
    hass.data.setdefault(DOMAIN, {})["connwatch"] = watch
    rev_hub.conn = watch

    @callback
    def _conn_stop() -> None:
        watch.stop()
        rev_hub.conn = None
        hass.data.get(DOMAIN, {}).pop("connwatch", None)

    entry.async_on_unload(async_at_started(hass, callback(lambda _h: watch.start())))
    entry.async_on_unload(_conn_stop)
    await hass.config_entries.async_forward_entry_setups(entry, _platforms())
    checker = get_checker(hass)
    checker.async_start()
    hub = get_hub(hass)

    # Mitteilungen (ab 0.41.0, HP-074/HP-075): Dienst notify.hapanel_<display> je bekanntem Display
    from .devices import display_name
    from .notifications import get_notifier, notify_display_name

    notifier = get_notifier(hass)
    await notifier.async_load()

    @callback
    def _notify_services(dev_id: str | None = None) -> None:
        for d in ([dev_id] if dev_id else list(hub.devices)):
            if d in hub.devices:
                notifier.register(d, notify_display_name(hass, d, display_name(hass, d, hub.devices[d])))

    _notify_services()
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, _notify_services))
    entry.async_on_unload(notifier.async_unload)

    # ab 0.48.0: Thermostat-Sensor überwachen (Bluetooth-Empfang, Bereich), Meldungen unter Reparaturen
    from homeassistant.helpers import area_registry as _ar, device_registry as _dr, entity_registry as _er
    from .thermo_watch import INTERVAL as _WATCH_INTERVAL, ThermoWatch

    hub.thermo_watch = ThermoWatch(hass, hub)
    entry.async_on_unload(async_track_time_interval(hass, hub.thermo_watch.async_check, _WATCH_INTERVAL))
    for _ev in (_ar.EVENT_AREA_REGISTRY_UPDATED, _dr.EVENT_DEVICE_REGISTRY_UPDATED, _er.EVENT_ENTITY_REGISTRY_UPDATED,
                f"{DOMAIN}_thermostat_config"):
        if _ev.startswith(DOMAIN):
            entry.async_on_unload(async_dispatcher_connect(hass, _ev, hub.thermo_watch.async_check))
        else:
            entry.async_on_unload(hass.bus.async_listen(_ev, hub.thermo_watch.async_check))

    # ab 0.51.0 (HP-042): Hell/Dunkel automatisch nach Sonnenstand oder Uhrzeit
    from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
    from .daynight import DayNight

    hub.daynight = DayNight(hass, hub)
    entry.async_on_unload(async_track_time_change(hass, hub.daynight.async_check, second=0))
    entry.async_on_unload(async_track_state_change_event(hass, ["sun.sun"], hub.daynight.async_check))
    hub.daynight.async_check()

    # ab 2.4.0 (HP-118): Anwesenheit je Display; (HP-117) Akkuautomatik über eine Steckdose
    from .battery import INTERVAL as _BAT_INTERVAL, BatteryAuto
    from .presence import PresenceWatch

    hub.presence = PresenceWatch(hass, hub)
    entry.async_on_unload(hub.presence.start())
    for _ev in (_ar.EVENT_AREA_REGISTRY_UPDATED, _dr.EVENT_DEVICE_REGISTRY_UPDATED, _er.EVENT_ENTITY_REGISTRY_UPDATED):
        entry.async_on_unload(hass.bus.async_listen(_ev, hub.presence.refresh))
    hub.battery_auto = BatteryAuto(hass, hub)
    entry.async_on_unload(async_track_time_interval(hass, hub.battery_auto.async_check, _BAT_INTERVAL))
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, hub.battery_auto.async_check))

    # ab 0.38.0 stand-alone: Meldungen aus der Zeit mit ShellyElevate entfernen
    for domain, iid in list(ir.async_get(hass).issues):
        if domain == DOMAIN and iid.startswith(("elevate_", "adb_fallback_")):
            ir.async_delete_issue(hass, DOMAIN, iid)

    hw_sig: dict[str, tuple] = {
        d: (tuple(v["hardware"].get("buttons") or []), v["hardware"].get("relays"), v["hardware"].get("leds"))
        for d, v in hub.devices.items() if isinstance(v.get("hardware"), dict)
    }

    @callback
    def _providers(dev_id: str) -> None:
        """Anbieter je Funktion (HP-036) aus den Angaben der App; Anlass: Anmeldung oder Zustandsmeldung."""
        dev = hub.devices.get(dev_id)
        if dev is None or dev_id not in hub.online or not isinstance(dev.get("hardware"), dict):
            return  # ohne Angaben der App (vor 1.50) bleibt es bei „unbekannt“
        result = providers_mod.providers(dev)
        # ab 0.43.0 (HP-082): auch geänderte Ausstattung (Tasten, Relais) gleicht die Entitäten ab
        hw = dev["hardware"]
        sig = (tuple(hw.get("buttons") or []), hw.get("relays"), hw.get("leds"))
        if dev.get("providers") != result or hw_sig.get(dev_id, sig) != sig:
            dev["providers"] = result
            hub._save()
            hw_sig[dev_id] = sig
            async_dispatcher_send(hass, SIGNAL_PROVIDERS, dev_id)
        hw_sig[dev_id] = sig

    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, _providers))

    # ab 3.2.2b1: Sprache über das ESPHome-Gerät – Moduswechsel auch ohne Meldung des Displays (Eintrag deaktiviert)
    from . import esphome_voice

    entry.async_on_unload(esphome_voice.async_setup(hass, hub, hub.esp_mode_changed))

    # ab 3.2.6b9: Ende eines Sprach-Timers (timer_list des Displays) als Mitteilung mit Timer-Tasten
    from . import voice_timer_end

    vte = voice_timer_end.VoiceTimerEnd(hass, hub)
    entry.async_on_unload(vte.async_setup())
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, lambda _dev_id: vte.rescan()))

    # ab 3.2.8rc4: Timer anderer Dienste (timer_sources.py) – wie Timer anderer Displays auf den gewählten Displays
    from . import timer_sources
    from .timer_mirror import get_mirror

    sources = timer_sources.TimerSources(hass, hub, get_mirror(hass).external)
    hass.data[timer_sources.DATA] = sources
    sources.reload()
    @callback
    def _sources_stop() -> None:
        sources.stop()
        hass.data.pop(timer_sources.DATA, None)

    entry.async_on_unload(_sources_stop)
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, lambda _dev_id: sources.reload()))

    # Neue Displays (onboard.py): Wall Displays der Integration „shelly“ ohne HA Panel als Reparatur „HA Panel einrichten“
    from . import onboard

    @callback
    def _onboard(*_args) -> None:
        if hass.state is CoreState.running:
            onboard.async_sync(hass)

    @callback
    def _entry_changed(_change: ConfigEntryChange, changed: ConfigEntry) -> None:
        if changed.domain == onboard.SHELLY_DOMAIN:
            _onboard()

    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_DEVICE_UPDATE, _onboard))
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_CONFIG_ENTRY_CHANGED, _entry_changed))
    # ab 3.1.1b8: Firmware-Updates der Wall Displays ohne HA Panel beobachten (fw_guard.py)
    from . import fw_guard

    entry.async_on_unload(fw_guard.async_setup(hass))

    async def _first_check(_event: Event | None = None) -> None:
        onboard.async_sync(hass)
        await checker.async_check_all()

    # Neue App-Versionen von der Quelle holen (dist.py, ab 0.27.0): beim Start und alle 15 min
    from . import dist

    async def _fetch(_now: Any = None) -> None:
        if not dist.apk_source(entry.options):
            return
        try:
            await dist.async_fetch_all(hass, entry.options)
        except dist.FetchError as err:
            _LOGGER.warning("Neue HA-Panel-Version nicht abrufbar: %s", err)
        except Exception as err:  # noqa: BLE001 – ab 2.2.3 default source GitHub: never break setup over the network
            _LOGGER.warning("Neue HA-Panel-Version nicht abrufbar: %s", err or type(err).__name__)

    entry.async_on_unload(async_track_time_interval(hass, _fetch, dist.INTERVAL))

    entry.async_on_unload(entry.add_update_listener(lambda h, e: _fetch()))

    # ab 3.0.1rc3 (HP-141): async_at_started statt async_listen_once + async_on_unload – das Abmelden eines schon
    # gefeuerten Einmal-Listeners meldete beim Neuladen „Unable to remove unknown job listener“
    async def _started(_hass: HomeAssistant) -> None:
        hass.async_create_task(_first_check())
        await _fetch()

    entry.async_on_unload(async_at_started(hass, _started))
    return True


async def async_remove_config_entry_device(hass: HomeAssistant, entry: ConfigEntry, device: Any) -> bool:
    """„Gerät löschen“ in HA (ab 0.55.1): Display aus HA Panel entfernen, ohne es anzufassen.

    Die App bleibt auf dem Display; meldet sie sich wieder, erscheint die Reparatur „Neues Display“. Sauber mit App:
    Seitenleiste → App → „HA Panel deinstallieren“.
    """
    from . import switchover

    # ab 3.0.1rc3 (HP-140): alle Kennungen des Geräts – ein (z. B. per gleicher MAC) zusammengelegtes Gerät trägt mehrere;
    # bisher wurde nur das erste Display vergessen, das zweite blieb bekannt, aber ohne Gerät und Entitäten
    dev_ids = sorted(i for d, i in device.identifiers if d == DOMAIN)
    hub = get_hub(hass)
    for dev_id in dev_ids:
        if dev_id in hub.online and (hub.devices.get(dev_id) or {}).get("app") != "stargate":
            raise HomeAssistantError("Display ist verbunden: bitte in der Seitenleiste HA Panel → App → „HA Panel deinstallieren“ verwenden")
    for dev_id in dev_ids:
        await switchover.async_forget(hass, dev_id, remove_device=False)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Symbolskript, Entitäten und Prüfung entfernen."""
    get_checker(hass).async_stop()
    icons.async_unregister(hass)
    from . import config_api

    config_api.async_unregister_panel(hass)
    # automatische Dashboards (ab 1.4.0): Ereignis-Abos beenden, Zwischenspeicher verwerfen
    from .strategy import DATA_KEY as STRATEGY_KEY

    if (eng := hass.data.pop(STRATEGY_KEY, None)) is not None:
        eng.async_stop()
    return await hass.config_entries.async_unload_platforms(entry, _platforms())
