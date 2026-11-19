"""Gegenprüfung mit ShellyElevate (Variante A: beide Apps auf dem Display).

ShellyElevate bleibt für Sensoren, Relais, Sprache und Medien zuständig; was HA Panel selbst übernimmt
(App meldet ``takes_over``), muss in ShellyElevate aus sein. Die Einstellungen liest die Prüfung aus dem
Speicher der Integration ``shellyelevateintegration`` (``entry.runtime_data.settings``) – keine eigene
Verbindung. Das ist keine offizielle Schnittstelle: fehlt der Aufbau, lautet das Ergebnis „unreadable“.
Zuordnung Display ↔ ShellyElevate-Gerät: MAC (Geräteregister) vor IP (Host des Eintrags).
"""

from __future__ import annotations

import hashlib
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN
from .i18n import text

ELEVATE_DOMAIN = "shellyelevateintegration"
ISSUE_PREFIX = "elevate_"

# (Einstellung, Sollwert, Übernahme durch HA Panel – None = immer)
RULES: tuple[tuple[str, Any, str | None], ...] = (
    ("liteMode", True, None),             # sonst holt der Kiosk-Wächter die ShellyElevate-Ansicht nach vorn
    ("screenSaver", False, "screen"),      # Ruhezustand, Aufwecken bei Annäherung/Berührung
    ("automaticBrightness", False, "screen"),  # sonst überschreibt ShellyElevate die Helligkeit bei jeder Lichtänderung
    ("nightModeEnabled", False, "night"),
    ("publishSwipeEvents", False, "gestures"),
    ("publishGestureEvents", False, "gestures"),
    ("switchOnSwipe", False, "gestures"),
)


def _find(hass: HomeAssistant, net: dict[str, Any]) -> Any:
    entries = hass.config_entries.async_entries(ELEVATE_DOMAIN)
    if not entries:
        return None
    mac = (net.get("mac") or "").lower()
    if mac:
        device = dr.async_get(hass).async_get_device(connections={(dr.CONNECTION_NETWORK_MAC, dr.format_mac(mac))})
        if device:
            for e in entries:
                if e.entry_id in device.config_entries:
                    return e
    ip = net.get("ip")
    if ip:
        for e in entries:
            if e.data.get("host") == ip:
                return e
    return None


def check(hass: HomeAssistant, dev: dict[str, Any]) -> dict[str, Any]:
    """Ergebnis: status ok | conflicts | not_found | unreadable | no_info, dazu Konflikte (key, ist, soll)."""
    net = dev.get("network") or {}
    if not net:
        return {"status": "no_info"}
    entry = _find(hass, net)
    if entry is None:
        return {"status": "not_found"}
    settings = getattr(getattr(entry, "runtime_data", None), "settings", None)
    if not isinstance(settings, dict) or not settings:
        return {"status": "unreadable", "entry": entry.title}
    takes = set(dev.get("takes_over") or [])
    conflicts = [
        {"key": key, "is": settings[key], "want": want}
        for key, want, needs in RULES
        if (needs is None or needs in takes) and key in settings and settings[key] != want
    ]
    return {"status": "conflicts" if conflicts else "ok", "entry": entry.title, "entry_id": entry.entry_id, "conflicts": conflicts}


def _value(lang: str | None, v: Any) -> str:
    return text(lang, "se_on") if v is True else text(lang, "se_off") if v is False else str(v)


@callback
def async_sync(hass: HomeAssistant, dev_id: str, dev: dict[str, Any], result: dict[str, Any]) -> None:
    """Reparatur des Displays an das Ergebnis angleichen (eine Meldung je Display und Befundlage)."""
    lang = hass.config.language
    name = (dev.get("name") or dev_id).split(" · ")[0]
    wanted: dict[str, tuple[str, dict[str, str]]] = {}
    if result["status"] == "conflicts":
        keys = ",".join(f"{c['key']}={c['want']}" for c in result["conflicts"])
        iid = f"{ISSUE_PREFIX}{dev_id}_{hashlib.sha1(keys.encode()).hexdigest()[:8]}"
        lines = "\n".join(
            f"- **{text(lang, 'se_' + c['key'])}** (`{c['key']}`): {_value(lang, c['is'])} → {_value(lang, c['want'])}"
            for c in result["conflicts"]
        )
        wanted[iid] = ("elevate_conflicts", {"display": name, "entry": result["entry"], "settings": lines, "count": str(len(result["conflicts"]))})
    elif result["status"] == "unreadable":
        wanted[f"{ISSUE_PREFIX}{dev_id}_unreadable"] = ("elevate_unreadable", {"display": name, "entry": result["entry"]})
    reg = ir.async_get(hass)
    for (domain, iid) in list(reg.issues):
        if domain == DOMAIN and iid.startswith(f"{ISSUE_PREFIX}{dev_id}_") and iid not in wanted:
            ir.async_delete_issue(hass, DOMAIN, iid)
    for iid, (key, ph) in wanted.items():
        ir.async_create_issue(hass, DOMAIN, iid, is_fixable=key == "elevate_conflicts", is_persistent=False,
                              severity=ir.IssueSeverity.WARNING, translation_key=key, translation_placeholders=ph,
                              data={"device_id": dev_id})


async def async_fix(hass: HomeAssistant, dev: dict[str, Any]) -> dict[str, Any]:
    """Konflikte über die Aktion shellyelevateintegration.set_settings beheben (offizieller Weg, nur Admin).

    Ergebnis: {"changed": {key: soll}} oder {"error": text}.
    """
    result = check(hass, dev)
    if result["status"] != "conflicts":
        return {"changed": {}}
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), result["entry_id"])
    if not devices:
        return {"error": "no_device"}
    changes = {c["key"]: c["want"] for c in result["conflicts"]}
    try:
        await hass.services.async_call(ELEVATE_DOMAIN, "set_settings", {"device_id": [devices[0].id], "settings": changes}, blocking=True)
    except Exception as err:  # noqa: BLE001 – Fehlertext der fremden Integration an den Dialog weitergeben
        return {"error": str(err) or type(err).__name__}
    return {"changed": changes}
