"""Freigabe neuer Displays und Schlüssel je Display (ab 0.15.0).

Alle Displays melden sich mit demselben HA-Benutzer an; die Gerätekennung (ANDROID_ID) allein beweist nichts.
- Unbekanntes Display: nur vorgemerkt (kein Gerät, keine Aufträge); ab 3.0.0b2 „Entdeckt“ mit Assistent (discovery.py),
  vorher Reparatur „Neues Display“ mit Freigeben/Ablehnen.
- Freigabe: ein zufälliger Schlüssel geht einmal an die App (Ereignis „approved“); gespeichert wird nur sein SHA-256.
- Bekanntes Display: Anmeldung nur mit passendem Schlüssel. Sonst wird die Anmeldung vorgemerkt, das verbundene
  Display bleibt verbunden; Reparatur „Anmeldung ohne gültigen Schlüssel“ (Freigeben = neuer Schlüssel für diese Anmeldung).
- Übergang: bekanntes Display ohne gespeicherten Schlüssel (vor 0.15) bekommt ihn bei der nächsten Anmeldung, wenn die
  App Schlüssel kennt (Feld „key“, ab App 1.04). Ältere Apps ohne das Feld laufen dort wie bisher; neue Displays brauchen 1.04.
- Abgelehnt: bis zum HA-Neustart keine neue Meldung für diese Kennung.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

ISSUE_PREFIX = "pending_"

# Ergebnis der Prüfung einer Anmeldung
OK = "ok"                # verbinden
PENDING = "pending"      # unbekannt: vormerken, Freigabe abwarten
DENIED = "denied"        # bekannt, Schlüssel fehlt oder falsch: vormerken, Freigabe abwarten
REJECTED = "rejected"    # abgelehnt (bis HA-Neustart)
TOO_OLD = "too_old"      # unbekannt und App ohne Schlüssel-Unterstützung


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def new_key() -> str:
    return secrets.token_urlsafe(32)


def decide(known: bool, stored: str | None, key: str | None, rejected: bool) -> str:
    """key None = App ohne Schlüssel-Unterstützung (vor 1.04); "" = App kennt Schlüssel, hat aber noch keinen."""
    if stored:
        if key and hmac.compare_digest(hash_key(key), stored):
            return OK
        return REJECTED if rejected else DENIED
    if known:
        return OK  # Übergang: Schlüssel wird bei OK ausgegeben, wenn die App ihn annehmen kann
    if rejected:
        return REJECTED
    return PENDING if key is not None else TOO_OLD


@callback
def async_sync(hass: HomeAssistant, hub: Any, dev_id: str) -> None:
    """Reparatur zur vorgemerkten Anmeldung eines Displays anlegen oder entfernen."""
    from .const import device_label, model_name
    from .devices import display_name

    from . import discovery

    iid = f"{ISSUE_PREFIX}{dev_id}"
    p = hub.pending.get(dev_id)
    if p is None:
        ir.async_delete_issue(hass, DOMAIN, iid)
        discovery.async_withdraw(hass, dev_id)
        return
    info = p["info"]
    net = info.get("network") or {}
    known = p["kind"] == DENIED
    # Gerätename statt Android-Codename auch bei neuen Displays („Blake“ → „Shelly Wall Display XL“)
    name = display_name(hass, dev_id, hub.devices.get(dev_id) or info) if known else device_label((info.get("name") or dev_id).split(" · ")[0])
    ph = {
        "display": name,
        "model": model_name(info.get("model")) or "?",
        "ip": net.get("ip") or "?",
        "mac": net.get("mac") or "?",
        "user": info.get("user_name") or "?",
        "app_version": info.get("app_version") or "?",
        "device_id": dev_id,
    }
    if not known:
        # ab 3.0.0b2 (Paket C): neues Display als „Entdeckt“ (Assistent mit Freigabe) statt Reparatur „Neues Display“
        ir.async_delete_issue(hass, DOMAIN, iid)
        discovery.async_offer(hass, dev_id, {"kind": "login", "device_id": dev_id, "title": name,
                                             "model": info.get("model"), "host": net.get("ip") or "", "mac": net.get("mac") or ""})
        return
    ir.async_create_issue(
        hass, DOMAIN, iid, is_fixable=True, is_persistent=False, severity=ir.IssueSeverity.WARNING,
        translation_key="device_key" if known else "device_new", translation_placeholders=ph, data={"device_id": dev_id},
    )
