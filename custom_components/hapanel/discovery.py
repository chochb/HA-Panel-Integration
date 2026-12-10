"""Neue Displays über die HA-Discovery anbieten (ab 3.0.0b2, Paket C / HP-122).

Statt Reparaturen („HA Panel einrichten“, „Neues Display“) erscheinen neue Displays unter Einstellungen › Geräte &
Dienste als „Entdeckt“. Der Assistent (config_flow.HaPanelConfigFlow) läuft im HA-Dialog:
- ``shelly``: Wall Display der Shelly-Integration ohne HA Panel (onboard.candidates) → adb, Installation, Übernahme.
- ``login``: App, die sich angemeldet hat und noch nicht freigegeben ist (hub.pending) → Freigabe.
Kennung je Ablauf: ``display_<mac|host|device_id>``; „Ignorieren“ in HA merkt sich das Display wie gewohnt.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import SOURCE_INTEGRATION_DISCOVERY
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import discovery_flow

from .const import DOMAIN, MODEL_VENDORS, is_shelly

PREFIX = "display_"


def uid(key: str) -> str:
    return f"{PREFIX}{key.lower()}"


def kind_of(model: str | None) -> str:
    """Modelltyp für Modellkarte und Werkseinstellungen: shelly, nspanel oder tablet."""
    if is_shelly({"model": model}):
        return "shelly"
    return "nspanel" if MODEL_VENDORS.get(str(model or "")) == "Sonoff" else "tablet"


def _flows(hass: HomeAssistant, unique_id: str) -> list[dict[str, Any]]:
    return [f for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN, include_uninitialized=True)
            if (f.get("context") or {}).get("unique_id") == unique_id]


@callback
def async_offer(hass: HomeAssistant, key: str, data: dict[str, Any]) -> None:
    """Display als „Entdeckt“ anbieten (doppelte Abläufe verwirft HA über die Kennung)."""
    if _flows(hass, uid(key)):
        return
    discovery_flow.async_create_flow(hass, DOMAIN, context={"source": SOURCE_INTEGRATION_DISCOVERY},
                                     data={**data, "key": key})


@callback
def async_withdraw(hass: HomeAssistant, key: str) -> None:
    """Angebot zurückziehen (Display weg, abgelehnt oder anderweitig eingerichtet).

    Ein Ablauf, den gerade jemand durchläuft (Kontext „hp_busy“, ab der Modellkarte), bleibt: er führt selbst zu Ende.
    """
    for flow in _flows(hass, uid(key)):
        if not (flow.get("context") or {}).get("hp_busy"):
            hass.config_entries.flow.async_abort(flow["flow_id"])


@callback
def offered(hass: HomeAssistant) -> set[str]:
    """Kennungen der offenen Display-Abläufe."""
    return {str((f.get("context") or {}).get("unique_id")) for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN)
            if str((f.get("context") or {}).get("unique_id") or "").startswith(PREFIX)}
