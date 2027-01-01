"""Aufteilung der Einstellungen zwischen Geräteseite und Seitenleiste „HA Panel“ (ab 0.51.0, HP-091).

- BOTH: Entitäten im Gerät, in der Seitenleiste bedienbar (Softwareupdate, Modus, Theme,
  Titelleiste, Zoom, Diagnose).
- PANEL_ONLY: nur in der Seitenleiste. Ab 0.51.1 ohne Entität (nicht nur ausgeblendet): sie stehen damit nicht in
  Automationen, Dashboards oder der Entitätsliste. Je Display und Eintrag kann man sie per Symbol an der Einstellung
  „auch im Gerät zeigen“ (devices[id]["on_device"]); dann entsteht die Entität wieder (gleiche unique_id und ID).
Die Seitenleiste liest und setzt sie über [describe]/[async_set] (WS hapanel/config/setting), mit derselben Logik wie
die Entitäten (Entitätsobjekt ohne Registrierung).
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from . import config_entities
from .const import DOMAIN
from .ha_compat import display_device

PANEL_ONLY = (
    "adb", "restart_app", "reboot", "auto_brightness", "wake_on_touch", "screen_saver_delay",
    "lux_dark", "lux_bright", "dashboard", "reset_ignored", "problems", "home_on_wake", "theme_mode", "bt_proxy",
    "sendspin",  # ab 3.3.3b2: Sendspin-Player (App ab 3.4.11b2)
    "webrtc",  # ab 3.3.4b3: WebRTC für Kameras (App ab 3.4.12b3)
    "update_channel",  # ab 0.57.0: Beta-Kanal je Display
    "proximity_action",  # ab 0.58.0 (HP-098): ersetzt in der Seitenleiste wake_on_proximity
    # ab 0.59.0 (Bildschirmlogik neu): Automatisch ausschalten, Bei Mitteilung; Steuerung Display (Licht) und
    # Bildschirmschoner (Schalter) mit Entität als Vorgabe (DEFAULT_ON, abwählbar)
    "auto_off", "notification_action", "screen", "saver",
    "android_settings",  # ab 2.2.3 (#28): Android-Einstellungen auf dem Display öffnen
    "touch_sound",  # ab 2.4.7b9: Tippton (App ab 2.54b10)
    "animations",  # ab 3.0.2b5 (Int#40): card_mod-Animationen (App ab 3.2)
    "sub_back",  # ab 3.1.5b9 (HP-150): Zurück-Knopf auf Unterseiten (App ab 3.3.6b6)
    "temp_offset",  # ab 3.1.1b6 (HA-Panel#53): Korrektur des Display-Temperatursensors (App ab 3.3.2b7)
    # ab 3.0.0rc3: Schoner, Anwesenheit, Akkuautomatik, Sprachassistent, Quelle „Automatisch“ (config_entities.py)
    *config_entities.KEYS,
)
# ab 0.59.0: Steuer-Entitäten, die ohne Abwahl im Gerät stehen (devices[id]["off_device"] = abgewählt)
DEFAULT_ON = ("screen", "saver")
# ab 0.51.1 (HP-090): Seite beim Einschalten ("" = Startseite, sonst Pfad oder Nummer der Ansicht); nur Seitenleiste,
# ohne Entität und ohne „auch im Gerät“ (Auswahl hängt vom Dashboard ab)
EXTRA = ("home_view", "prebuild_pages", "settings_access", "settings_pin", "sub_back_views", "popup",
         "adb_port",  # ab 3.1.8b3: adb-Port je Display (Vorgabe 5555, z. B. 5556 neben Glassworks)
         "web_iframe", "web_cards",  # ab 3.2.4 (Int#67/#69): Webinhalte (App ab 3.4.4)
         "tap_assist")  # ab 3.2.6b1 (HP-157): größere Tippfläche um kleine Elemente (App ab 3.4.6b3)
# ab 3.2.4 (Int#69): iframe-Karte – "off" | "local" (HA, /local, Heimnetz) | "all"
WEB_IFRAME = ("off", "local", "all")
# ab 3.2.6b1 (HP-157): Tippfläche um kleine Elemente – "off" | "normal" (bis 48 dp) | "large" (bis 64 dp)
TAP_ASSIST = ("off", "normal", "large")
# ab 3.1.1b5 (HA-Panel#56): Zugriff auf die lokalen Einstellungen des Displays (App ab 3.3.2b6). Gespeichert in den
# Bildschirmeinstellungen (gehen bei jedem Verbinden mit); die PIN nur als Hash mit Salz (SHA-256), nie im Klartext.
# ab 3.1.2b1 (Int#54): „Immer, mit PIN“ (always_pin)
SETTINGS_ACCESS = ("always", "always_pin", "offline", "offline_pin", "never")
PIN_MODES = {"always_pin": "always", "offline_pin": "offline"}
PIN_MIN, PIN_MAX = 4, 8
# ab 3.1.5b9 (HP-150): Zurück-Knopf je Unterseite – Abweichungen von der Vorgabe `sub_back`, Schlüssel
# "<dashboard>/<pfad oder nummer>" bzw. "~temp" (vorübergehend gezeigte Dashboards); App ab 3.3.6b6
SUB_BACK_MAX, SUB_BACK_KEY_MAX = 500, 300


def sub_back_views(value: Any) -> dict[str, bool]:
    """Abweichungen prüfen: JSON-Text oder Objekt {schlüssel: bool}."""
    import json  # noqa: PLC0415

    if value in (None, ""):
        return {}
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, dict):
        raise ValueError("sub_back_views must be an object")
    out = {str(k): bool(v) for k, v in value.items() if isinstance(v, bool) and 0 < len(str(k)) <= SUB_BACK_KEY_MAX}
    if len(out) > SUB_BACK_MAX:
        raise ValueError(f"at most {SUB_BACK_MAX} subviews")
    return out
# ab 3.1.5rc3 (HP-151): Aussehen der Pop-ups von HA Panel je Display (App ab 3.3.6b9 PopupStyle); ersetzt den
# Kartenstil Standard/M3. Je Karte abweichend über `hapanel_popup:` im YAML der Karte.
# Ab 3.2.2b3 schließen Pop-ups standardmäßig nach 60 s ohne Berührung (App ab 3.4.2b4); 0 = nie (wird als Abweichung gespeichert).
POPUP_DEFAULTS: dict[str, Any] = {"position": "center", "width": 0, "height": 0, "radius": 28, "blur": 0, "dim": 50,
                                  "opacity": 100, "color": "card", "close_outside": True, "auto_close": 60}
POPUP_RANGES = {"width": (0, 100), "height": (0, 100), "radius": (0, 60), "blur": (0, 40), "dim": (0, 90),
                "opacity": (20, 100), "auto_close": (0, 3600)}


def popup_style(value: Any) -> dict[str, Any]:
    """Pop-up-Einstellungen prüfen (JSON-Text oder Objekt); gespeichert werden nur Abweichungen von der Vorgabe."""
    import json  # noqa: PLC0415
    import re  # noqa: PLC0415

    if value in (None, ""):
        return {}
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, dict):
        raise ValueError("popup must be an object")
    out: dict[str, Any] = {}
    for k, v in value.items():
        if k == "position" and v in ("center", "sheet"):
            out[k] = v
        elif k == "color" and isinstance(v, str) and (v in ("card", "theme") or re.fullmatch(r"#[0-9a-fA-F]{6}", v)):
            out[k] = v
        elif k == "close_outside" and isinstance(v, bool):
            out[k] = v
        elif k in POPUP_RANGES and isinstance(v, (int, float)) and not isinstance(v, bool):
            lo, hi = POPUP_RANGES[k]
            out[k] = int(max(lo, min(hi, v)))
    return {k: v for k, v in out.items() if v != POPUP_DEFAULTS[k]}


PREBUILD_MAX = 16
BOTH = ("app_update", "theme", "header", "zoom")
DIAGNOSE = ("connected", "ram", "app_ram", "app_cpu", "loadavg")


def key_of(dev_id: str, unique_id: str) -> str | None:
    prefix = f"{dev_id}_"
    return unique_id[len(prefix):] if unique_id.startswith(prefix) else None


def on_device(dev: dict[str, Any]) -> list[str]:
    hidden = dev.get("off_device") or []
    return [k for k in (dev.get("on_device") or []) if k in PANEL_ONLY and k not in DEFAULT_ON] + [k for k in DEFAULT_ON if k not in hidden]


def panel_only(hub: Any, dev_id: str, unique_id: str | None) -> bool:
    """Entität gehört nur in die Seitenleiste (und soll nicht im Gerät stehen) → nicht anlegen bzw. entfernen."""
    key = key_of(dev_id, unique_id or "")
    return key in PANEL_ONLY and key not in on_device(hub.devices.get(dev_id) or {})


@callback
def entities(hass: HomeAssistant, dev_id: str) -> dict[str, str]:
    """{Schlüssel: entity_id} der Entitäten dieses Displays (Relais/Eingänge mit Nummer: relay_1 …)."""
    device = display_device(hass, dev_id)
    if device is None:
        return {}
    out: dict[str, str] = {}
    for e in er.async_entries_for_device(er.async_get(hass), device.id, include_disabled_entities=False):
        if e.platform == DOMAIN and (k := key_of(dev_id, e.unique_id)):
            out[k] = e.entity_id
    return out


def _entity(hass: HomeAssistant, hub: Any, dev_id: str, key: str):
    """(Domäne, Entitätsobjekt) für eine Einstellung der Seitenleiste – ohne Registrierung, nur für Wert und Befehl."""
    from . import button, light, number, select, sensor, switch  # noqa: PLC0415 - Importzyklus

    ent = None
    domain = None
    if key == "screen":  # ab 0.59.0: Display an/aus
        domain, ent = "light", light.ScreenLight(hub, dev_id)
    elif key == "saver":  # ab 0.59.0: nur bei eingeschaltetem Bildschirmschoner
        if switch.saver_enabled(hub, dev_id):
            domain, ent = "switch", switch.SaverSwitch(hub, dev_id)
    elif key == "adb":
        domain, ent = "switch", switch.AdbSwitch(hub, dev_id)
    elif key == "bt_proxy":  # ab 0.54.0 (HP-095)
        domain, ent = "switch", switch.BtProxySwitch(hub, dev_id)
    elif key == "sendspin":  # ab 3.3.3b2
        domain, ent = "switch", switch.SendspinSwitch(hub, dev_id)
    elif key == "webrtc":  # ab 3.3.4b3
        domain, ent = "switch", switch.WebRtcSwitch(hub, dev_id)
    elif key in {k for _, k, _ in switch.SCREEN_SWITCHES}:
        setting, _, icon = next(d for d in switch.SCREEN_SWITCHES if d[1] == key)
        domain, ent = "switch", switch.ScreenSwitch(hub, dev_id, setting, key, icon)
    elif key in ("restart_app", "reboot"):
        domain, ent = "button", button.RestartButton(hub, dev_id, key)
    elif key == "reset_ignored":
        domain, ent = "button", button.ResetIgnoredButton(hub, dev_id)
    elif key == "android_settings":
        domain, ent = "button", button.AndroidSettingsButton(hub, dev_id)
    elif key == "screen_saver_delay":
        domain, ent = "number", number.ScreenDelay(hub, dev_id)
    elif key == "temp_offset":
        domain, ent = "number", number.TempOffset(hub, dev_id)
    elif key in {d[1] for d in number.SETTINGS}:
        domain, ent = "number", number.ScreenSetting(hub, dev_id, *next(d for d in number.SETTINGS if d[1] == key))
    elif key == "theme_mode":  # ab 0.51.2: Modus optional im Gerät (für eigene Automationen)
        domain, ent = "select", select.ModeSelect(hub, dev_id)
    elif key == "dashboard":
        domain, ent = "select", select.DashboardSelect(hub, dev_id)
    elif key == "theme":  # ab 3.1.5b3: für das Übertragen (cards.py); eigene Entität, nicht in describe
        domain, ent = "select", select.ThemeSelect(hub, dev_id)
    elif key == "zoom":
        domain, ent = "select", select.ZoomSelect(hub, dev_id)
    elif key == "header":
        domain, ent = "switch", switch.HeaderSwitch(hub, dev_id)
    elif key == "update_channel":
        domain, ent = "select", select.UpdateChannelSelect(hub, dev_id)
    elif key == "proximity_action":
        domain, ent = "select", select.ProximitySelect(hub, dev_id)
    elif key == "notification_action":
        domain, ent = "select", select.NotificationSelect(hub, dev_id)
    elif key == "problems":
        domain, ent = "sensor", sensor.Problems(hub, dev_id)
    elif key in config_entities.BY_KEY:
        domain, ent = config_entities.entity(hub, dev_id, key)
    if ent is not None:
        ent.hass = hass
    return domain, ent


def describe(hass: HomeAssistant, hub: Any, dev_id: str) -> dict[str, dict[str, Any]]:
    """Wert und Rahmen je PANEL_ONLY-Einstellung (für die Seitenleiste)."""
    out: dict[str, dict[str, Any]] = {}
    for key in PANEL_ONLY:
        try:
            domain, ent = _entity(hass, hub, dev_id, key)
        except Exception:  # noqa: BLE001 - eine Einstellung darf die Liste nicht verhindern
            continue
        if ent is None:
            continue
        from .entity import provided  # noqa: PLC0415

        if not provided(hub, dev_id, ent._function):
            continue
        d: dict[str, Any] = {"domain": domain, "available": bool(ent.available)}
        if domain in ("switch", "light"):
            d["value"] = bool(ent.is_on)
        elif domain == "number":
            d.update(value=ent.native_value, min=ent.native_min_value, max=ent.native_max_value, step=ent.native_step,
                     unit=ent.native_unit_of_measurement)
        elif domain == "select":
            d.update(value=ent.current_option, options=list(ent.options))
        elif domain == "sensor":
            d.update(value=ent.native_value, attributes=ent.extra_state_attributes if ent.available else {})
        elif key == "reset_ignored":  # ab 0.60.0b6: Anzahl, damit die Seitenleiste zeigt, ob es etwas zurückzusetzen gibt
            from . import button  # noqa: PLC0415

            d["value"] = button.ignored_count(hass, (hub.devices.get(dev_id) or {}).get("target"))
        out[key] = d
    scr = {**((hub.devices.get(dev_id) or {}).get("screen") or {}), **(hub.screen.get(dev_id) or {})}
    out["home_view"] = {"domain": "view", "available": True, "value": str(scr.get("home_view") or "")}
    out["sub_back_views"] = {"domain": "subviews", "available": True, "value": dict(scr.get("sub_back_views") or {})}
    out["popup"] = {"domain": "popup", "available": True, "value": {**POPUP_DEFAULTS, **(scr.get("popup") or {})}}
    # ab 1.4.0b8: vorgebaute Seiten (Unteransichten im Leerlauf); "auto" = nach Gerätespeicher (2/4/6)
    pb = scr.get("prebuild_pages")
    out["prebuild_pages"] = {"domain": "count", "available": True, "value": "auto" if pb is None or pb == "" or int(pb) < 0 else str(int(pb)),
                             "options": ["auto"] + [str(i) for i in range(PREBUILD_MAX + 1)]}
    # ab 3.1.1b5 (HA-Panel#56)
    stored = (hub.devices.get(dev_id) or {}).get("screen") or {}
    out["settings_access"] = {"domain": "select", "available": True, "value": stored.get("settings_access") or "always",
                              "options": list(SETTINGS_ACCESS)}
    out["settings_pin"] = {"domain": "pin", "available": True, "value": bool(stored.get("settings_pin_hash"))}
    # ab 3.2.4 (Int#67/#69): Webinhalte; die App meldet in den Fähigkeiten, ob ihre Hardware das trägt
    web = ((hub.devices.get(dev_id) or {}).get("capabilities") or {}).get("webview")
    web = web if isinstance(web, dict) else {}
    out["web_iframe"] = {"domain": "select", "available": bool(web.get("iframe")), "value": scr.get("web_iframe") or "local",
                         "options": list(WEB_IFRAME), "reason": "" if web else "app_old"}
    out["web_cards"] = {"domain": "switch", "available": bool(web.get("cards")), "value": bool(scr.get("web_cards")),
                        "reason": "app_old" if not web else str(web.get("reason") or ""),
                        "ram_mb": web.get("ram_mb"), "webview": web.get("version"),
                        "min_ram_mb": web.get("cards_min_ram_mb"), "min_webview": web.get("cards_min_webview")}
    # ab 3.2.6b1 (HP-157): ältere Apps ignorieren den Schlüssel (Vorgabe in der App ebenfalls „normal“)
    out["tap_assist"] = {"domain": "select", "available": True, "value": scr.get("tap_assist") or "normal",
                         "options": list(TAP_ASSIST)}
    from . import adb as adb_mod  # noqa: PLC0415

    out["adb_port"] = {"domain": "port", "available": True, "value": hub.adb_port(dev_id), "default": adb_mod.PORT,
                       "min": adb_mod.PORT_MIN, "max": adb_mod.PORT_MAX}
    return out


def pin_hash(pin: str) -> tuple[str, str]:
    """(Hash, Salz) einer PIN: SHA-256 aus Salz + PIN, wie die App sie prüft."""
    import hashlib  # noqa: PLC0415
    import secrets  # noqa: PLC0415

    salt = secrets.token_hex(8)
    return hashlib.sha256((salt + pin).encode()).hexdigest(), salt


async def async_set(hass: HomeAssistant, hub: Any, dev_id: str, key: str, value: Any) -> None:
    if key == "home_view":
        await hub.async_set_screen(dev_id, {"home_view": str(value or "")})
        return
    if key == "settings_access":
        mode = str(value or "always")
        if mode not in SETTINGS_ACCESS:
            raise ValueError(f"unknown policy {mode}")
        stored = (hub.devices.get(dev_id) or {}).get("screen") or {}
        if mode in PIN_MODES and not stored.get("settings_pin_hash"):
            raise ValueError("Set a PIN first")
        await hub.async_set_screen(dev_id, {"settings_access": mode})
        return
    if key == "settings_pin":
        pin = str(value or "").strip()
        if not pin:
            # PIN entfernen: „… mit PIN“ wird zur Regel ohne PIN („Immer“ bzw. „Nur ohne Verbindung“)
            stored = (hub.devices.get(dev_id) or {}).get("screen") or {}
            changes: dict[str, Any] = {"settings_pin_hash": "", "settings_pin_salt": ""}
            if stored.get("settings_access") in PIN_MODES:
                changes["settings_access"] = PIN_MODES[stored["settings_access"]]
            await hub.async_set_screen(dev_id, changes)
            return
        if not pin.isdigit() or not PIN_MIN <= len(pin) <= PIN_MAX:
            raise ValueError(f"PIN must be {PIN_MIN} to {PIN_MAX} digits")
        h, salt = pin_hash(pin)
        await hub.async_set_screen(dev_id, {"settings_pin_hash": h, "settings_pin_salt": salt})
        return
    if key == "sub_back_views":
        await hub.async_set_screen(dev_id, {"sub_back_views": sub_back_views(value)})
        return
    if key == "popup":
        await hub.async_set_screen(dev_id, {"popup": popup_style(value)})
        return
    if key == "adb_port":
        await hub.async_set_adb_port(dev_id, value)
        return
    if key == "web_iframe":
        mode = str(value or "local")
        if mode not in WEB_IFRAME:
            raise ValueError(f"unknown mode {mode}")
        await hub.async_set_screen(dev_id, {"web_iframe": mode})
        return
    if key == "tap_assist":
        mode = str(value or "normal")
        if mode not in TAP_ASSIST:
            raise ValueError(f"unknown level {mode}")
        await hub.async_set_screen(dev_id, {"tap_assist": mode})
        return
    if key == "web_cards":
        await hub.async_set_screen(dev_id, {"web_cards": bool(value)})
        return
    if key == "prebuild_pages":
        n = -1 if value in (None, "", "auto") else max(-1, min(PREBUILD_MAX, int(float(value))))
        await hub.async_set_screen(dev_id, {"prebuild_pages": n})
        return
    domain, ent = _entity(hass, hub, dev_id, key)
    if ent is None:
        raise ValueError(f"unknown setting {key}")
    if domain in ("switch", "light"):
        await (ent.async_turn_on() if value else ent.async_turn_off())
    elif domain == "number":
        await ent.async_set_native_value(float(value))
    elif domain == "select":
        await ent.async_select_option(str(value))
    elif domain == "button":
        await ent.async_press()
    else:
        raise ValueError(f"{key} is read-only")


@callback
def set_shown(hass: HomeAssistant, hub: Any, dev_id: str, key: str, show: bool) -> None:
    """Symbol „auch im Gerät zeigen“ der Seitenleiste: Entität anlegen bzw. ganz entfernen."""
    from homeassistant.helpers.dispatcher import async_dispatcher_send  # noqa: PLC0415

    from .const import SIGNAL_PROVIDERS  # noqa: PLC0415

    dev = hub.devices[dev_id]
    if key in DEFAULT_ON:
        hidden = set(dev.get("off_device") or [])
        hidden.discard(key) if show else hidden.add(key)
        dev["off_device"] = sorted(hidden)
    else:
        keys = set(dev.get("on_device") or []) - set(DEFAULT_ON)
        keys.add(key) if show else keys.discard(key)
        dev["on_device"] = sorted(keys)
    hub._save()
    async_dispatcher_send(hass, SIGNAL_PROVIDERS, dev_id)


@callback
def set_all(hass: HomeAssistant, hub: Any, dev_id: str, mode: str) -> None:
    """ab 3.0.0rc3: alle Einstellungen auch im Gerät zeigen ("all") oder Auslieferungszustand ("default":
    nur Display und Schoner als Entität, alles andere nur in der Konfigseite)."""
    from homeassistant.helpers.dispatcher import async_dispatcher_send  # noqa: PLC0415

    from .const import SIGNAL_PROVIDERS  # noqa: PLC0415

    dev = hub.devices[dev_id]
    dev["on_device"] = sorted(k for k in PANEL_ONLY if k not in DEFAULT_ON) if mode == "all" else []
    dev["off_device"] = []
    hub._save()
    async_dispatcher_send(hass, SIGNAL_PROVIDERS, dev_id)
