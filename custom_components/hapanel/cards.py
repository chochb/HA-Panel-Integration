"""Kartenmenü der Seitenleiste (ab 0.61.0): Karte auf Standard zurücksetzen bzw. auf andere Displays übernehmen.

Je Karte sind die Einstellungen festgelegt: Seitenleisten-Einstellungen (layout, Standard wie in der App),
Bildschirmschoner (saver.DEFAULTS), Live-Badges (notifications.BADGE_DEFAULTS) und Sprachassistent
(assist_satellite.DEFAULTS). Pro Display und Einstellung gilt: nicht vorhanden oder nicht verfügbar → übersprungen.

ab 3.1.5b3: Vor dem Übertragen wird je Ziel geprüft (check), was dort nicht wirkt oder etwas bricht:
- block: würde das Ziel kaputt machen (nichts weckt mehr, Ansicht eines anderen Dashboards) → nie übertragen
- skip: Einstellung fehlt am Ziel oder ihr Sensor ist abgewählt → übersprungen
- hint: wirkt am Ziel anders oder ist raum-/modellbezogen → Vorschau zeigt sie, exclude sagt, ob sie standardmäßig fehlt
Ids der Einstellungen in Prüfung und Ausschluss: "<gruppe>.<schlüssel>" (z. B. "saver.view", "settings.zoom").
Vor dem Schreiben wird der alte Stand je Ziel gesichert; „Rückgängig“ stellt ihn UNDO_SECONDS lang wieder her.
"""

from __future__ import annotations

import time
from typing import Any

from homeassistant.core import HomeAssistant

# Standardwerte der App (Screen.kt attach) für die Bildschirm-Einstellungen der Seitenleiste
SETTING_DEFAULTS: dict[str, Any] = {
    "auto_off": False, "screen_saver_delay": 15, "wake_on_touch": True, "proximity_action": "saver",
    "notification_action": "on", "auto_brightness": False, "lux_dark": 1, "lux_bright": 15,
    # ab 3.1.5b3: Dashboard und Aussehen
    "home_on_wake": False, "home_view": "", "prebuild_pages": "auto", "theme": "system", "theme_mode": "auto",
    "header": True, "zoom": "system", "animations": True, "sub_back": True, "sub_back_views": {}, "popup": {}, "touch_sound": False,
    # ab 3.2.4 (Int#67/#69): Webinhalte
    "web_iframe": "local", "web_cards": False,
    # ab 3.2.6b1 (HP-157): größere Tippfläche um kleine Elemente
    "tap_assist": "normal",
}

BADGE_KEYS = ("enabled", "row", "views", "pos", "mode", "saver", "saver_tap", "badge_tap", "saver_mode", "saver_line",
              "music_tap", "music_path", "music_card", "weather_tap", "weather_path", "weather_card",
              "timer_tap", "timer_path", "timer_card")  # ab 3.2.8b3

CARDS: dict[str, dict[str, tuple[str, ...]]] = {
    # ab 3.2.9 (Menüs neu): Karten wie in Bildschirm – „Schoner nach“ in Ohne Berührung, „Im Schoner“ in Helligkeit,
    # „Nach dem Aufwachen“ in Aufwecken und wach halten
    "timing": {"settings": ("auto_off", "screen_saver_delay"), "saver": ("after",)},
    "wake": {"settings": ("wake_on_touch", "proximity_action", "notification_action", "home_on_wake", "home_view")},
    "light": {"settings": ("auto_brightness", "lux_dark", "lux_bright"), "saver": ("dim",)},
    "saver": {"saver": ("content", "clock", "seconds", "date", "weather", "station_temperature", "station_humidity", "station_rain", "view", "tap_through", "page_weather", "time_format", "face_style", "border", "ticks", "seconds_motion", "clock_backdrop", "clock_date", "clock_font", "clock_color", "burn_shift",
                        "gestures")},  # gesture_actions ab 3.2.9a12 in der Gestenliste (where=saver)
    "photos": {"saver": ("photo_source", "photos", "photo_entities", "entity_layout", "entity_refresh", "photo_fit", "motif_topics", "ambient_topics", "ambient_kind", "ambient_weather", "ambient_quality", "photo_interval",
                         "change_timer", "change_phase", "change_weather", "photo_transition", "transition_ms", "weather_fx", "weather_source", "backdrop", "backdrop_opacity", "photo_motifs", "photo_season")},
    "infos": {"saver": ("entities", "media", "media_cover", "music_view", "music_who", "music_auto", "music_entities", "music_apps", "music_bg", "music_glass", "music_photo_tint", "music_no_cover_photo", "music_clock_pos", "music_weather_pos", "music_badges_pos", "music_source", "music_source_style", "music_source_pos", "music_source_edge", "entity_content", "media_content", "entity_multiline", "entity_names",
                        "agenda_calendars", "agenda_todos", "agenda_before", "agenda_after", "agenda_until", "agenda_todo_without_due",
                        "agenda_keep_overdue", "agenda_max", "agenda_days_ahead", "agenda_style", "agenda_tap", "agenda_sources")},
    "layout": {"saver": ("positions", "sizes", "who")},
    "gestures": {"gestures": ("list", "keys")},
    "badges": {"badges": BADGE_KEYS},
    "voice": {"voice": ("enabled", "wake_word", "sensitivity", "sound", "tone", "tone_volume", "think_tone", "think_tone_volume", "visual", "color",
                        "wake_word_2", "sensitivity_2", "tone_2", "tone_volume_2", "color_2", "custom_url",
                        "auto_gain", "noise_suppression", "mic_volume", "display_gain_db", "speaker", "speaker_voice", "speaker_chime")},
    # ab 3.2.7b3: eigene Karte „Timer“ im Bereich Timer (Schlüssel bleiben in voice)
    "timer": {"voice": ("timer_end", "timer_sound", "timer_sound_url", "timer_ring", "timer_edge", "timer_mirror", "timer_mirror_presence", "timer_origin_presence", "timer_mirror_room", "timer_sources", "speaker_timer", "speaker_timer_kind", "speaker_timer_chime", "speaker_ring_volume")},
    # ab 3.1.5b3: Bereich Dashboard und Aussehen
    # ab 3.2.9 (Menüs neu): fünf Karten wie auf der Seite – Dashboard, Aussehen, Pop-ups, Bedienung, Webinhalte
    "dash": {"settings": ("dashboard", "header", "sub_back", "sub_back_views", "zoom", "prebuild_pages")},
    "look": {"settings": ("theme", "theme_mode", "animations")},
    "popup": {"settings": ("popup",)},
    "touch": {"settings": ("touch_sound", "tap_assist")},
    "web": {"settings": ("web_iframe",)},
}

# Bewusst nie übertragen (Gerät, Raum, Sicherheit, Hauptschalter, Befehle). tests/test_cards.py prüft, dass jede
# Einstellung entweder in CARDS oder hier steht – neue Einstellungen müssen sich für eine Seite entscheiden.
NEVER: dict[str, tuple[str, ...]] = {
    "settings": ("web_cards",  # ab 3.2.4: hängt an der Hardware des Displays
                 "adb", "restart_app", "reboot", "reset_ignored", "problems", "bt_proxy", "sendspin", "webrtc", "update_channel", "screen", "saver",
                 "android_settings", "temp_offset", "settings_access", "settings_pin", "app_update", "auto_mode_source",
                 "adb_port"),
    "saver": ("enabled", "gesture_actions"),  # gesture_actions ab 3.2.9a12 in der Gestenliste
    "voice": ("paused",),  # 3.2.6: set by modes (Do not disturb/Sleep), state of this display
}
# ab 3.1.5b4: weitere Gruppen, die nur je Abschnitt (ids) übertragen werden – Schlüssel wie im jeweiligen Modul
EXTRA_GROUPS = ("presence", "battery", "auto_mode", "thermostat")
# ab 3.1.5b6: Thermostat über das Kopierfenster; Relais, Sensor, Korrektur und Ein/Aus gehören zum Gerät und bleiben
THERMO_KEYS = ("schedule", "presets", "default", "hysteresis", "offline_front")

# Raumbezogen (Entitäten des Raums, Lichtverhältnisse): standardmäßig ausgelassen, in der Vorschau wählbar
ROOM = {"saver.photo_entities", "saver.entities", "saver.media", "saver.entity_names", "settings.lux_dark", "settings.lux_bright",
        "presence.target", "battery.switch", "voice.speaker"}
UNDO_SECONDS = 600
_UNDO: dict[str, tuple[float, dict[str, dict[str, Any]]]] = {}


def mode_ids(hass: HomeAssistant) -> list[str]:
    """ab 3.1.5b5: Modi sind je Display; jeder Modus ist eine übertragbare Id „modes.<id>“ (dynamisch, nicht in universe)."""
    from .modes import get_manager  # noqa: PLC0415

    try:
        return [f"modes.{m['id']}" for m in get_manager(hass).modes]
    except Exception:  # noqa: BLE001 - ohne Modi nichts zu übertragen
        return []


def universe() -> list[str]:
    """ab 3.1.5b4: alle übertragbaren Ids ("gruppe.schlüssel"); jede steht in einem Abschnitt der Seitenleiste (ids: [...])."""
    from . import assist_satellite, battery, config_entities, daynight, layout, presence, saver  # noqa: PLC0415
    from .notifications import BADGE_DEFAULTS  # noqa: PLC0415

    groups = {
        "settings": (set(layout.PANEL_ONLY) | set(layout.EXTRA) | set(layout.BOTH) | set(SETTING_DEFAULTS)
                     | {k for spec in CARDS.values() for k in spec.get("settings", ())}) - set(config_entities.KEYS),
        "saver": set(saver.DEFAULTS), "badges": set(BADGE_DEFAULTS), "voice": set(assist_satellite.DEFAULTS),
        "gestures": {"list", "keys"}, "presence": set(presence.DEFAULTS), "battery": set(battery.DEFAULTS),
        "auto_mode": set(daynight.DEFAULT), "thermostat": set(THERMO_KEYS),
    }
    return sorted(f"{g}.{k}" for g, ks in groups.items() for k in ks if k not in NEVER.get(g, ()))


def cards_of(keys: list[str]) -> list[str]:
    """Karten, die diese Ids ("gruppe.schlüssel") enthalten."""
    out = []
    for card, spec in CARDS.items():
        if any(f"{g}.{k}" in keys for g, ks in spec.items() for k in ks) and card not in out:
            out.append(card)
    return out


def _settings(hass: HomeAssistant, hub: Any, dev_id: str, keys: tuple[str, ...] | list[str]) -> dict[str, dict[str, Any]]:
    """{Schlüssel: {available, value}} – wie layout.describe, auch für Einstellungen mit eigener Entität (theme, header, zoom)."""
    from . import layout  # noqa: PLC0415
    from .entity import provided  # noqa: PLC0415

    desc = layout.describe(hass, hub, dev_id)
    out: dict[str, dict[str, Any]] = {}
    for key in keys:
        if key in desc:
            out[key] = desc[key]
            continue
        try:
            domain, ent = layout._entity(hass, hub, dev_id, key)  # noqa: SLF001
        except Exception:  # noqa: BLE001 - eine Einstellung darf den Rest nicht verhindern
            continue
        if ent is None or not provided(hub, dev_id, getattr(ent, "_function", None)):
            continue
        try:
            value = bool(ent.is_on) if domain in ("switch", "light") else ent.current_option if domain == "select" else ent.native_value
            out[key] = {"available": bool(ent.available), "value": value}
        except Exception:  # noqa: BLE001
            continue
    return out


def _spec_of(ids: list[str]) -> dict[str, tuple[str, ...]]:
    spec: dict[str, list[str]] = {}
    for i in ids:
        g, _, k = i.partition(".")
        if k and k not in NEVER.get(g, ()) and k not in spec.setdefault(g, []):
            spec[g].append(k)
    return {g: tuple(ks) for g, ks in spec.items()}


def _values(hass: HomeAssistant, hub: Any, dev_id: str, cards: list[str], ids: list[str] | None = None) -> dict[str, dict[str, Any]]:
    """Aktuelle Werte der Karten eines Displays, gruppiert wie CARDS; ab 3.1.5b4 statt Karten auch einzelne Ids."""
    from . import assist_satellite, battery, daynight, presence, saver  # noqa: PLC0415
    from .notifications import badge_config, get_notifier  # noqa: PLC0415

    dev = hub.devices[dev_id]
    out: dict[str, dict[str, Any]] = {}
    specs = [CARDS[card] for card in cards] + ([_spec_of(ids)] if ids else [])
    for spec in specs:
        for group, mod in (("presence", presence), ("battery", battery), ("auto_mode", daynight)):
            if group in spec:
                cfg = mod.config(dev)
                out.setdefault(group, {}).update({k: cfg[k] for k in spec[group] if k in cfg})
        if "settings" in spec:
            desc = _settings(hass, hub, dev_id, spec["settings"])
            out.setdefault("settings", {}).update(
                {k: desc[k]["value"] for k in spec["settings"] if k in desc and desc[k].get("available") and desc[k].get("value") is not None})
        if "saver" in spec:
            cfg = saver.config(dev)
            out.setdefault("saver", {}).update({k: cfg[k] for k in spec["saver"] if k in cfg})
        if "badges" in spec:
            try:
                cfg = get_notifier(hass).badge_settings(dev_id)
            except (KeyError, LookupError):
                cfg = badge_config(None)
            out.setdefault("badges", {}).update({k: cfg[k] for k in spec["badges"] if k in cfg})
        if "voice" in spec:
            cfg = assist_satellite.config(dev)
            out.setdefault("voice", {}).update({k: cfg[k] for k in spec["voice"] if k in cfg})
        if "gestures" in spec:
            from . import gestures  # noqa: PLC0415

            both = {"list": gestures.config(dev), "keys": gestures.keys_config(dev)}
            out.setdefault("gestures", {}).update({k: both[k] for k in spec["gestures"] if k in both})
        if "thermostat" in spec:
            from . import thermostat  # noqa: PLC0415

            cfg = thermostat.config(dev)
            both = {**{k: cfg[k] for k in THERMO_KEYS if k in cfg},
                    "schedule": {"schedule_source": cfg["schedule_source"], "helper": cfg["helper"], "schedule": cfg["schedule"]}}
            out.setdefault("thermostat", {}).update({k: both[k] for k in spec["thermostat"] if k in both})
        if "modes" in spec:
            # ab 3.1.5b5: „modes.<id>“ = alle Abweichungen dieses Modus an diesem Display
            from .modes import get_manager  # noqa: PLC0415

            mm = getattr(hub, "mode_manager", None) or get_manager(hass)
            out.setdefault("modes", {}).update({k: mm.overrides(k, dev_id) for k in spec["modes"] if mm.get(k)})
    return out


def _defaults(cards: list[str]) -> dict[str, dict[str, Any]]:
    from . import assist_satellite, gestures, saver  # noqa: PLC0415
    from .notifications import BADGE_DEFAULTS  # noqa: PLC0415

    src = {"settings": SETTING_DEFAULTS, "saver": saver.DEFAULTS, "badges": BADGE_DEFAULTS, "voice": assist_satellite.DEFAULTS,
           "gestures": {"list": gestures.normalize(gestures.DEFAULTS), "keys": gestures.normalize_keys(gestures.KEY_DEFAULTS)}}
    out: dict[str, dict[str, Any]] = {}
    for card in cards:
        for group, keys in CARDS[card].items():
            # Dashboard (Auswahl aus HA) hat keinen festen Standard: beim Zurücksetzen bleibt es
            out.setdefault(group, {}).update({k: src[group][k] for k in keys if k in src[group]})
    return out


def _filter(values: dict[str, dict[str, Any]], drop: set[str]) -> dict[str, dict[str, Any]]:
    return {g: {k: v for k, v in kv.items() if f"{g}.{k}" not in drop} for g, kv in values.items()}


def _ids(values: dict[str, dict[str, Any]]) -> list[str]:
    return [f"{g}.{k}" for g, kv in values.items() for k in kv]


def check(hass: HomeAssistant, hub: Any, src_id: str, target: str, values: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Was das Übertragen von values auf target bewirkt: [{id, level: block|skip|hint, reason, exclude, detail?}]."""
    from . import gestures, saver  # noqa: PLC0415

    tdev = hub.devices.get(target) or {}
    sdev = hub.devices.get(src_id) or {}
    off = set(tdev.get("off") or [])
    out: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(id_: str, level: str, reason: str, exclude: bool, **extra: Any) -> None:
        if id_ in seen:
            return
        seen.add(id_)
        out.append({"id": id_, "level": level, "reason": reason, "exclude": exclude, **extra})

    sv = values.get("settings", {})
    wake_keys = ("wake_on_touch", "proximity_action", "notification_action")
    tset = _settings(hass, hub, target, list({*sv, *wake_keys, "dashboard"}))
    # 1. fehlt am Ziel oder Sensor abgewählt
    for key in sv:
        if key not in tset or not tset[key].get("available"):
            add(f"settings.{key}", "skip", "missing", True)
    for key, feat in (("proximity_action", "proximity"), ("auto_brightness", "lux"), ("lux_dark", "lux"), ("lux_bright", "lux")):
        if key in sv and feat in off:
            add(f"settings.{key}", "skip", "feature_off", True)
    copied = {k: v for k, v in sv.items() if f"settings.{k}" not in seen}

    # 2. nichts weckt mehr (Regel „Aufwecken“): nur, wenn die Übertragung es verursacht
    def wakes(src: dict[str, Any]) -> bool:
        if "wake_on_touch" not in tset:
            return True
        def val(k: str) -> Any:
            return src[k] if k in src else (tset.get(k) or {}).get("value")
        if val("wake_on_touch") is not False:
            return True
        prox = "proximity_action" in tset and "proximity" not in off and val("proximity_action") not in (None, "none")
        notif = "notification_action" in tset and val("notification_action") not in (None, "none")
        return bool(prox or notif)

    if wakes({}) and not wakes(copied):
        for key in wake_keys:
            if key in copied and copied[key] in (False, "none"):
                add(f"settings.{key}", "block", "no_wake", True)
        copied = {k: v for k, v in copied.items() if f"settings.{k}" not in seen}

    tsaver = saver.config(tdev)
    vs = values.get("saver", {})
    prox_eff = copied.get("proximity_action", (tset.get("proximity_action") or {}).get("value"))
    prox_on = prox_eff == "on" and "proximity" not in off and "proximity_action" in tset
    # 3. Gesten im Schoner vs. Annäherung weckt ins Dashboard
    if tsaver["enabled"] and prox_on:
        if vs.get("gestures"):
            add("saver.gestures", "hint", "gestures_proximity", True)
        elif "proximity_action" in copied and tsaver.get("gestures") and "gestures" not in vs:
            add("settings.proximity_action", "hint", "gestures_proximity_target", False)
    # 4. Schoner am Ziel aus
    if not tsaver["enabled"]:
        for key in ("proximity_action", "notification_action"):
            if copied.get(key) == "saver":
                add(f"settings.{key}", "hint", "saver_off", False)
        if values.get("badges", {}).get("saver"):
            add("badges.saver", "hint", "saver_off", False)
        if vs:
            add("saver.*", "hint", "saver_off_ready", False)
    elif vs and (tdev.get("presence") or {}).get("enabled") and (tdev.get("presence") or {}).get("present") == "on":
        add("saver.*", "hint", "saver_presence", False)
    # 5. Tasten, die das Ziel nicht hat
    keys = values.get("gestures", {}).get("keys")
    if keys:
        have = set(gestures.sources(tdev))
        missing = sorted({k["source"] for k in keys if k.get("source") not in have})
        if missing:
            add("gestures.keys", "hint", "keys_missing", False, detail=missing)
    # 6. Ansichten/Seiten eines anderen Dashboards
    src_dash = (_settings(hass, hub, src_id, ["dashboard"]).get("dashboard") or {}).get("value")
    tgt_dash = copied.get("dashboard", (tset.get("dashboard") or {}).get("value"))
    if src_dash != tgt_dash:
        paths = [("saver.view", vs.get("view")), ("badges.views", values.get("badges", {}).get("views")),
                 ("settings.home_view", sv.get("home_view")), ("badges.music_path", values.get("badges", {}).get("music_path")),
                 ("badges.weather_path", values.get("badges", {}).get("weather_path"))]
        for id_, val in paths:
            if val:
                add(id_, "block", "other_dashboard", True)
    # 6b. Akkuautomatik nur auf Displays mit Akku; Anwesenheits-Reaktionen wirken nur mit Anwesenheit am Ziel
    if values.get("battery") and not _has_battery(hub, target):
        for k in values["battery"]:
            add(f"battery.{k}", "skip", "missing", True)
    vp = values.get("presence", {})
    if any(k in vp for k in ("absent", "present", "live")) and not vp.get("enabled") and not (tdev.get("presence") or {}).get("enabled"):
        add("presence.*", "hint", "presence_off", False)
    # 6c. Thermostat am Ziel aus: Werte werden gespeichert und gelten, sobald es an ist
    if values.get("thermostat") and not (tdev.get("thermostat") or {}).get("enabled"):
        add("thermostat.*", "hint", "thermo_off", False)
    # 7. Zoom nur zwischen gleichen Modellen
    if "zoom" in copied and sdev.get("model") != tdev.get("model"):
        add("settings.zoom", "hint", "model", True)
    # 8. raumbezogen: nur nennen, wenn der Wert am Ziel ein anderer wäre
    tvals: dict[str, dict[str, Any]] | None = None
    for id_ in ROOM:
        g, k = id_.split(".")
        if k not in values.get(g, {}) or id_ in seen:
            continue
        if tvals is None:
            from . import battery, presence  # noqa: PLC0415

            tvals = {"saver": tsaver, "settings": {kk: (vv or {}).get("value") for kk, vv in tset.items()},
                     "presence": presence.config(tdev), "battery": battery.config(tdev)}
        if values[g][k] != tvals.get(g, {}).get(k) and values[g][k] not in ("", [], {}, None):
            add(id_, "hint", "room", True)
    return out


def _has_battery(hub: Any, dev_id: str) -> bool:
    from .display_config import features  # noqa: PLC0415

    try:
        return "battery" in features(hub, dev_id)
    except Exception:  # noqa: BLE001 - im Zweifel übertragen (Akkuautomatik wirkt ohne Akku einfach nicht)
        return True


def preview(hass: HomeAssistant, hub: Any, dev_id: str, cards: list[str], targets: list[str], only: list[str] | None = None) -> dict[str, list[dict[str, Any]]]:
    # ab 3.1.5b4: ohne Karten gelten nur die Ids (Kopieren je Abschnitt)
    values = _values(hass, hub, dev_id, cards, None if cards else only)
    if only:
        values = _filter(values, set(_ids(values)) - set(only))
    return {t: check(hass, hub, dev_id, t, values) for t in targets if t != dev_id and t in hub.devices}


async def _apply(hass: HomeAssistant, hub: Any, dev_id: str, values: dict[str, dict[str, Any]]) -> list[str]:
    """Werte setzen; liefert die Einstellungen, die nicht gingen."""
    from . import layout  # noqa: PLC0415
    from .notifications import get_notifier  # noqa: PLC0415

    failed: list[str] = []
    if values.get("settings"):
        desc = _settings(hass, hub, dev_id, list(values["settings"]))
        for key, value in values["settings"].items():
            if key not in desc or not desc[key].get("available"):
                failed.append(key)
                continue
            if desc[key].get("value") == value:
                continue
            try:
                await layout.async_set(hass, hub, dev_id, key, value)
            except Exception:  # noqa: BLE001 - eine Einstellung darf den Rest nicht verhindern
                failed.append(key)
    if values.get("saver"):
        await hub.async_set_saver_config(dev_id, values["saver"])
    if values.get("badges"):
        get_notifier(hass).set_badges(dev_id, values["badges"])
    if values.get("voice"):
        await hub.async_set_voice_config(dev_id, values["voice"])
    if values.get("gestures"):
        if "list" in values["gestures"]:
            await hub.async_set_gestures(dev_id, values["gestures"]["list"])
        if "keys" in values["gestures"]:
            await hub.async_set_keys(dev_id, values["gestures"]["keys"])
    if values.get("presence"):
        await hub.async_set_presence_config(dev_id, values["presence"])
    if values.get("battery"):
        await hub.async_set_battery_config(dev_id, values["battery"])
    if values.get("auto_mode"):
        await hub.async_set_auto_mode(dev_id, values["auto_mode"])
    if values.get("thermostat"):
        changes = {k: v for k, v in values["thermostat"].items() if k != "schedule"}
        sched = values["thermostat"].get("schedule")
        if isinstance(sched, dict):
            changes.update({k: sched[k] for k in ("schedule_source", "helper") if k in sched})
            if sched.get("schedule_source", "own") == "own" and "schedule" in sched:
                changes["schedule"] = sched["schedule"]
        try:
            await hub.async_set_thermostat_config(dev_id, changes)
        except (TypeError, ValueError):
            failed.extend(values["thermostat"])
    if values.get("modes"):
        from .modes import get_manager  # noqa: PLC0415

        mm = getattr(hub, "mode_manager", None) or get_manager(hass)
        for mode_id, ov in values["modes"].items():
            try:
                await mm.async_set_display(mode_id, dev_id, ov)
            except ValueError:
                failed.append(mode_id)
    return failed


async def async_reset(hass: HomeAssistant, hub: Any, dev_id: str, card: str | list[str]) -> list[str]:
    cards = [card] if isinstance(card, str) else list(card)
    _UNDO[dev_id] = (time.monotonic(), _values(hass, hub, dev_id, cards))
    return await _apply(hass, hub, dev_id, _defaults(cards))


async def async_copy(hass: HomeAssistant, hub: Any, dev_id: str, card: str | list[str], targets: list[str],
                     exclude: dict[str, list[str]] | None = None, only: list[str] | None = None) -> dict[str, dict[str, Any]]:
    """Werte der Karten auf andere Displays übernehmen.

    exclude: je Ziel die Ids, die der Nutzer auslässt (fehlt ein Ziel: Standard der Prüfung). only: nur diese Ids.
    Liefert je Ziel {skipped: [schlüssel], excluded: [{id, reason}], written: n}.
    """
    cards = [card] if isinstance(card, str) else list(card or [])
    ids = None if cards else only
    values = _values(hass, hub, dev_id, cards, ids)
    if only:
        values = _filter(values, set(_ids(values)) - set(only))
    out: dict[str, dict[str, Any]] = {}
    for target in targets:
        if target == dev_id or target not in hub.devices:
            continue
        findings = check(hass, hub, dev_id, target, values)
        user = None if exclude is None else exclude.get(target)
        drop: set[str] = set()
        excluded: list[dict[str, Any]] = []
        for f in findings:
            gone = f["level"] in ("block", "skip") or (f["exclude"] if user is None else f["id"] in user)
            if gone and f["level"] != "skip" and not f["id"].endswith(".*"):
                excluded.append({"id": f["id"], "reason": f["reason"]})
            if gone and not f["id"].endswith(".*"):
                drop.add(f["id"])
        if user:
            drop |= {i for i in user if not i.endswith(".*")}
        vals = _filter(values, drop)
        now = _values(hass, hub, target, cards, ids)
        before = _filter(now, set(_ids(now)) - set(_ids(vals)))
        _UNDO[target] = (time.monotonic(), before)
        skipped = [f["id"].split(".", 1)[1] for f in findings if f["level"] == "skip"]
        skipped += [k for k in await _apply(hass, hub, target, vals) if k not in skipped]
        out[target] = {"skipped": skipped, "excluded": excluded, "written": len(_ids(vals))}
    return out


def undo_available(dev_id: str) -> bool:
    entry = _UNDO.get(dev_id)
    return bool(entry and time.monotonic() - entry[0] < UNDO_SECONDS)


async def async_undo(hass: HomeAssistant, hub: Any, targets: list[str]) -> list[str]:
    """Letzte Übertragung/Zurücksetzung je Ziel rückgängig (innerhalb UNDO_SECONDS). Liefert die zurückgestellten Ziele."""
    done = []
    for target in targets:
        if target in hub.devices and undo_available(target):
            _, before = _UNDO.pop(target)
            await _apply(hass, hub, target, before)
            done.append(target)
    return done
