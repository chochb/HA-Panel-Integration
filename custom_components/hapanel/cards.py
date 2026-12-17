"""Kartenmenü der Seitenleiste (ab 0.61.0): Karte auf Standard zurücksetzen bzw. auf andere Displays übernehmen.

Je Karte sind die Einstellungen festgelegt: Seitenleisten-Einstellungen (layout.PANEL_ONLY, Standard wie in der App),
Bildschirmschoner (saver.DEFAULTS), Live-Badges (notifications.BADGE_DEFAULTS) und Sprachassistent
(assist_satellite.DEFAULTS). Pro Display und Einstellung gilt: nicht vorhanden oder nicht verfügbar → übersprungen.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

# Standardwerte der App (Screen.kt attach) für die Bildschirm-Einstellungen der Seitenleiste
SETTING_DEFAULTS: dict[str, Any] = {
    "auto_off": False, "screen_saver_delay": 15, "wake_on_touch": True, "proximity_action": "saver",
    "notification_action": "on", "auto_brightness": False, "lux_dark": 1, "lux_bright": 15,
}

CARDS: dict[str, dict[str, tuple[str, ...]]] = {
    "timing": {"settings": ("auto_off", "screen_saver_delay")},
    "wake": {"settings": ("wake_on_touch", "proximity_action", "notification_action")},
    "light": {"settings": ("auto_brightness", "lux_dark", "lux_bright")},
    "saver": {"saver": ("after", "content", "clock", "seconds", "date", "weather", "station_temperature", "station_humidity", "station_rain", "view", "dim", "time_format", "face_style", "border", "ticks", "seconds_motion", "clock_backdrop", "clock_date")},
    "photos": {"saver": ("photo_source", "photos", "photo_entities", "entity_layout", "entity_refresh", "photo_fit", "motif_topics", "photo_interval",
                         "change_timer", "change_phase", "change_weather", "photo_transition", "transition_ms", "weather_fx", "weather_source", "backdrop", "backdrop_opacity", "photo_motifs", "forecast_photo")},
    "infos": {"saver": ("entities", "media", "media_cover", "entity_content", "media_content")},
    "layout": {"saver": ("positions", "sizes")},
    "gestures": {"gestures": ("list", "keys")},
    "badges": {"badges": ("enabled", "row", "views", "pos")},
    "voice": {"voice": ("enabled", "wake_word", "sensitivity", "sound", "tone", "tone_volume", "visual", "color",
                        "wake_word_2", "sensitivity_2", "tone_2", "tone_volume_2", "color_2")},
}


def _values(hass: HomeAssistant, hub: Any, dev_id: str, card: str) -> dict[str, dict[str, Any]]:
    """Aktuelle Werte der Karte eines Displays, gruppiert wie CARDS."""
    from . import assist_satellite, layout, saver  # noqa: PLC0415
    from .notifications import badge_config, get_notifier  # noqa: PLC0415

    dev = hub.devices[dev_id]
    spec = CARDS[card]
    out: dict[str, dict[str, Any]] = {}
    if "settings" in spec:
        desc = layout.describe(hass, hub, dev_id)
        out["settings"] = {k: desc[k]["value"] for k in spec["settings"] if k in desc and desc[k].get("available") and desc[k].get("value") is not None}
    if "saver" in spec:
        cfg = saver.config(dev)
        out["saver"] = {k: cfg[k] for k in spec["saver"]}
    if "badges" in spec:
        try:
            cfg = get_notifier(hass).badge_settings(dev_id)
        except (KeyError, LookupError):
            cfg = badge_config(None)
        out["badges"] = {k: cfg[k] for k in spec["badges"]}
    if "voice" in spec:
        cfg = assist_satellite.config(dev)
        out["voice"] = {k: cfg[k] for k in spec["voice"]}
    if "gestures" in spec:
        from . import gestures  # noqa: PLC0415

        out["gestures"] = {"list": gestures.config(dev), "keys": gestures.keys_config(dev)}
    return out


def _defaults(card: str) -> dict[str, dict[str, Any]]:
    from . import assist_satellite, saver  # noqa: PLC0415
    from .notifications import BADGE_DEFAULTS  # noqa: PLC0415

    from . import gestures  # noqa: PLC0415

    src = {"settings": SETTING_DEFAULTS, "saver": saver.DEFAULTS, "badges": BADGE_DEFAULTS, "voice": assist_satellite.DEFAULTS,
           "gestures": {"list": gestures.normalize(gestures.DEFAULTS), "keys": gestures.normalize_keys(gestures.KEY_DEFAULTS)}}
    return {group: {k: src[group][k] for k in keys} for group, keys in CARDS[card].items()}


async def _apply(hass: HomeAssistant, hub: Any, dev_id: str, values: dict[str, dict[str, Any]]) -> list[str]:
    """Werte setzen; liefert die Einstellungen, die nicht gingen."""
    from . import layout  # noqa: PLC0415
    from .notifications import get_notifier  # noqa: PLC0415

    failed: list[str] = []
    if values.get("settings"):
        desc = layout.describe(hass, hub, dev_id)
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
    return failed


async def async_reset(hass: HomeAssistant, hub: Any, dev_id: str, card: str) -> list[str]:
    return await _apply(hass, hub, dev_id, _defaults(card))


async def async_copy(hass: HomeAssistant, hub: Any, dev_id: str, card: str, targets: list[str]) -> dict[str, list[str]]:
    """Werte der Karte auf andere Displays übernehmen; je Ziel die übersprungenen Einstellungen."""
    values = _values(hass, hub, dev_id, card)
    out: dict[str, list[str]] = {}
    for target in targets:
        if target == dev_id or target not in hub.devices:
            continue
        out[target] = await _apply(hass, hub, target, values)
    return out
