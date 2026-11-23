"""Gegenprüfung mit ShellyElevate (Variante A: beide Apps auf dem Display).

ShellyElevate bleibt für Sensoren, Relais, Sprache und Medien zuständig; was HA Panel selbst übernimmt
(App meldet ``takes_over``), muss in ShellyElevate aus sein. Die Einstellungen liest die Prüfung aus dem
Speicher der Integration ``shellyelevateintegration`` (``entry.runtime_data.settings``) – keine eigene
Verbindung. Das ist keine offizielle Schnittstelle: fehlt der Aufbau, lautet das Ergebnis „unreadable“.

Start: Ab App 1.39 startet HA Panel sich selbst (Startmeldung des Systems, eigener Wächter) und meldet das als
``start`` in ``takes_over`` – aber nur, wenn es nachweislich funktioniert (Startmeldung in diesem Systemstart
erhalten, ab Android 10 Recht „Über anderen Apps einblenden“). Dann gehört ShellyElevate in den Lite-Modus,
damit nicht zwei Wächter um den Vordergrund streiten.
Sonst startet ShellyElevate HA Panel nach einem Neustart des Displays und hält es vorn – über sein
Anzeigemodul „app“ (``displayModule=app``, ``app.package``, ``app.keepInFront``). Das wirkt nur ohne
Lite-Modus: Im Lite-Modus überspringt ShellyElevate beim Booten die Oberfläche und der Wächter ruht.
Kennt ShellyElevate das Anzeigemodul nicht (``displayModule`` fehlt), gilt die alte Regel „Lite-Modus an“.
Zuordnung Display ↔ ShellyElevate-Gerät: MAC (Geräteregister) vor IP (Host des Eintrags).
"""

from __future__ import annotations

import hashlib
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN
from .devices import display_name
from .i18n import text

ELEVATE_DOMAIN = "shellyelevateintegration"
ISSUE_PREFIX = "elevate_"

PANEL_PACKAGE = "io.github.chochb.hapanel"

# (Einstellung, Sollwert, Übernahme durch HA Panel – None = immer). Reihenfolge = Reihenfolge beim Beheben:
# erst das Anzeigemodul, dann Lite-Modus aus – sonst käme kurz die ShellyElevate-Ansicht nach vorn.
START_RULES: tuple[tuple[str, Any, str | None], ...] = (
    ("displayModule", "app", None),
    ("app.package", PANEL_PACKAGE, None),
    ("app.keepInFront", True, None),      # Wächter holt HA Panel zurück, wenn der Launcher vorn ist
    ("liteMode", False, None),            # im Lite-Modus startet ShellyElevate beim Booten nichts
)
# HA Panel startet selbst (takes_over „start“): ShellyElevate startet nichts
SELF_START_RULES: tuple[tuple[str, Any, str | None], ...] = (("liteMode", True, None),)
# ShellyElevate ohne Anzeigemodule: nur verhindern, dass der Kiosk-Wächter die eigene Ansicht nach vorn holt
LEGACY_START_RULES: tuple[tuple[str, Any, str | None], ...] = (("liteMode", True, None),)
TAKEOVER_RULES: tuple[tuple[str, Any, str | None], ...] = (
    ("screenSaver", False, "screen"),      # Ruhezustand, Aufwecken bei Annäherung/Berührung
    ("automaticBrightness", False, "screen"),  # sonst überschreibt ShellyElevate die Helligkeit bei jeder Lichtänderung
    ("nightModeEnabled", False, "night"),
)
# fehlt die Einstellung, gilt sie als leer (statt übersprungen zu werden)
REQUIRED = {"app.package"}


def rules(settings: dict[str, Any], takes: set[str] | frozenset[str] = frozenset()) -> tuple[tuple[str, Any, str | None], ...]:
    if "start" in takes:
        start = SELF_START_RULES
    else:
        start = START_RULES if "displayModule" in settings else LEGACY_START_RULES
    return start + TAKEOVER_RULES


def _mac(net: dict[str, Any]) -> str:
    mac = (net.get("mac") or "").strip()
    return dr.format_mac(mac) if mac else ""


def _find(hass: HomeAssistant, net: dict[str, Any]) -> Any:
    """Eintrag von shellyelevateintegration zu einem Display: MAC (Geräte des Eintrags) vor IP (Host)."""
    # Deaktivierter Eintrag zählt wie kein Eintrag (0.31.2): ShellyElevate ist in HA dann nicht aktiv
    entries = [e for e in hass.config_entries.async_entries(ELEVATE_DOMAIN) if not e.disabled_by]
    if not entries:
        return None
    mac = _mac(net)
    if mac:
        reg = dr.async_get(hass)
        for e in entries:
            for device in dr.async_entries_for_config_entry(reg, e.entry_id):
                if (dr.CONNECTION_NETWORK_MAC, mac) in device.connections:
                    return e
    ip = net.get("ip")
    if ip:
        for e in entries:
            if e.data.get("host") == ip:
                return e
    return None


def find_device(hass: HomeAssistant, dev: dict[str, Any]) -> dr.DeviceEntry | None:
    """ShellyElevate-Gerät (HA-Geräteregister) zu einem Display – für den Verweis „verbunden über“ und Aktionen."""
    net = dev.get("network") or {}
    entry = _find(hass, net) if net else None
    if entry is None:
        return None
    # ohne eigene Geräte: HA vor 2026.8 führt Geräte mit gleicher MAC über Integrationen hinweg zusammen
    devices = [d for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
               if not any(i[0] == DOMAIN for i in d.identifiers)]
    mac = _mac(net)
    return next((d for d in devices if mac and (dr.CONNECTION_NETWORK_MAC, mac) in d.connections), devices[0] if devices else None)


# Funktionen eines Displays und wer sie bereitstellt (ab 0.26.0, HP-035). Lautsprecher und Mikrofon bleiben immer bei
# ShellyElevate (Entscheidung 22.11.2026); alles andere übernimmt HA Panel, sobald die App es kann (hardware.provides).
FUNCTIONS: tuple[str, ...] = ("start", "screen", "brightness", "lux", "proximity", "temperature", "humidity",
                              "relay", "input", "climate", "gesture", "ble", "audio", "voice")
ELEVATE_ONLY = frozenset({"audio", "voice"})
# ab 0.36.1 (Maintainer 23.11.2026): Hardware-Funktionen behält ShellyElevate, solange es läuft – HA Panel liefert sie nur
# eigenständig, damit keine doppelten Entitäten entstehen. Start, Bildschirm, Helligkeit übernimmt HA Panel weiterhin.
ELEVATE_FIRST = frozenset({"lux", "proximity", "temperature", "humidity", "relay", "input", "climate", "gesture", "ble"})


def mode(dev: dict[str, Any], status: str) -> dict[str, Any]:
    """Betriebsart: elevate (Eintrag und App), standalone (keins von beiden), mixed (nur eins) – dazu Anbieter je Funktion.

    Ohne Angaben der App (vor 1.50) entscheidet allein der Eintrag von shellyelevateintegration.
    """
    entry = status not in ("not_found", "no_info")
    hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else None
    app = (hw.get("elevate") or {}).get("installed") if hw else None
    if status == "no_info":
        entry = bool(app)            # ohne Netzangaben keine Zuordnung möglich: App-Angabe zählt
    if app is None or app == entry:
        m, detail = ("elevate" if entry else "standalone"), None
    else:
        m, detail = "mixed", ("entry_without_app" if entry else "app_without_entry")
    provides = set((hw or {}).get("provides") or []) | set(dev.get("takes_over") or [])
    elevate_on = m == "elevate" or (m == "mixed" and app)
    providers = {
        f: "elevate" if elevate_on and f in ELEVATE_FIRST
        else "hapanel" if f in provides and f not in ELEVATE_ONLY else ("elevate" if elevate_on else None)
        for f in FUNCTIONS
    }
    return {"mode": m, "mode_detail": detail, "providers": providers}


def check(hass: HomeAssistant, dev: dict[str, Any]) -> dict[str, Any]:
    """Gegenprüfung (_check) mit Betriebsart und Anbietern (mode)."""
    result = _check(hass, dev)
    return {**result, **mode(dev, result["status"])}


def _check(hass: HomeAssistant, dev: dict[str, Any]) -> dict[str, Any]:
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
        {"key": key, "is": settings.get(key, ""), "want": want}
        for key, want, needs in rules(settings, takes)
        if (needs is None or needs in takes) and (key in settings or key in REQUIRED) and settings.get(key, "") != want
    ]
    return {"status": "conflicts" if conflicts else "ok", "entry": entry.title, "entry_id": entry.entry_id, "conflicts": conflicts}


def _value(lang: str | None, v: Any) -> str:
    return text(lang, "se_on") if v is True else text(lang, "se_off") if v is False else f"`{v}`" if v != "" else "–"


@callback
def async_sync(hass: HomeAssistant, dev_id: str, dev: dict[str, Any], result: dict[str, Any]) -> None:
    """Reparatur des Displays an das Ergebnis angleichen (eine Meldung je Display und Befundlage)."""
    lang = hass.config.language
    name = display_name(hass, dev_id, dev)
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
    if result.get("mode") == "mixed":
        key = "elevate_mixed_app" if result.get("mode_detail") == "app_without_entry" else "elevate_mixed_entry"
        wanted[f"{ISSUE_PREFIX}{dev_id}_mixed"] = (key, {"display": name, "entry": result.get("entry") or "–"})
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
    device = find_device(hass, dev)
    if device is None:
        return {"error": "no_device"}
    changes = {c["key"]: c["want"] for c in result["conflicts"]}
    try:
        await hass.services.async_call(ELEVATE_DOMAIN, "set_settings", {"device_id": [device.id], "settings": changes}, blocking=True)
    except Exception as err:  # noqa: BLE001 – Fehlertext der fremden Integration an den Dialog weitergeben
        return {"error": str(err) or type(err).__name__}
    return {"changed": changes}
