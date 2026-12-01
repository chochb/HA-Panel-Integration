"""Überwachung des Thermostat-Sensors (ab 0.48.0).

Zwei Meldungen unter Einstellungen → Reparaturen, je Display, und als Hinweis in der Seitenleiste:
- ble_missing: Thermostat an, Bluetooth-Sensor gewählt, Display verbunden, aber seit [GRACE] kein Messwert per
  Bluetooth (Display nimmt den Wert aus HA oder hat keinen).
- sensor_area: Der Sensor (Entität oder sein Gerät) liegt in einem anderen Bereich als das Display, z. B. weil er
  umgezogen ist.
Geprüft wird alle [INTERVAL] und bei jeder Änderung der Bereiche; Meldungen verschwinden von selbst, wenn es passt.
"""

from __future__ import annotations

from datetime import timedelta
import time
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
from homeassistant.helpers import issue_registry as ir

from . import thermostat
from .const import DOMAIN
from .devices import display_name

INTERVAL = timedelta(minutes=2)
GRACE = 15 * 60  # s ohne Bluetooth-Messwert, bevor gemeldet wird
STALE_AGE = 15 * 60  # Messwert älter als das gilt als fehlend
BLE_KINDS = ("bthome", "switchbot")
ISSUES = ("ble_missing", "sensor_area")


def _area_of_entity(hass: HomeAssistant, entity_id: str) -> str | None:
    ent = er.async_get(hass).async_get(entity_id)
    if ent is None:
        return None
    if ent.area_id:
        return ent.area_id
    device = dr.async_get(hass).async_get(ent.device_id) if ent.device_id else None
    return device.area_id if device else None


def _area_of_display(hass: HomeAssistant, dev_id: str) -> str | None:
    device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, dev_id)})
    return device.area_id if device else None


def _area_name(hass: HomeAssistant, area_id: str | None) -> str:
    area = ar.async_get(hass).async_get_area(area_id) if area_id else None
    return area.name if area else "–"


class ThermoWatch:
    """Hält den Zustand je Display; [problems] liefert die aktuellen Hinweise für Panel und Reparaturen."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self._bad_since: dict[str, float] = {}

    def problems(self, dev_id: str, now: float | None = None) -> dict[str, dict[str, str]]:
        """{issue: Platzhalter} für ein Display; leer, wenn alles passt oder das Thermostat aus ist."""
        dev = self.hub.devices.get(dev_id)
        if dev is None:
            return {}
        cfg = thermostat.config(dev)
        sensor = cfg.get("sensor") or ""
        if not cfg["enabled"] or not sensor or sensor == thermostat.DISPLAY_SENSOR:
            self._bad_since.pop(dev_id, None)
            return {}
        now = time.monotonic() if now is None else now
        name = display_name(self.hass, dev_id, dev) if self.hass is not None else (dev.get("name") or dev_id).split(" · ")[0]
        out: dict[str, dict[str, str]] = {}
        if cfg.get("kind") in BLE_KINDS:
            st = (self.hub.hw.get(dev_id) or {}).get("thermo") or {}
            age = st.get("age")
            ok = st.get("source") == "ble" and (age is None or age < STALE_AGE)
            if dev_id not in self.hub.online or ok:
                self._bad_since.pop(dev_id, None)
            else:
                since = self._bad_since.setdefault(dev_id, now)
                if now - since >= GRACE:
                    out["ble_missing"] = {"display": name, "sensor": sensor, "mac": cfg.get("mac") or "?",
                                          "minutes": str(int((now - since) // 60)),
                                          "source": {"ha": "HA", "display": "Display"}.get(st.get("source"), "keiner")}
        s_area, d_area = _area_of_entity(self.hass, sensor), _area_of_display(self.hass, dev_id)
        if s_area and d_area and s_area != d_area:
            out["sensor_area"] = {"display": name, "sensor": sensor, "sensor_area": _area_name(self.hass, s_area),
                                  "display_area": _area_name(self.hass, d_area)}
        return out

    @callback
    def async_check(self, _now: Any = None) -> None:
        """Reparatur-Meldungen anlegen bzw. entfernen."""
        for dev_id in list(self.hub.devices):
            found = self.problems(dev_id)
            for key in ISSUES:
                iid = f"thermo_{key}_{dev_id}"
                if key in found:
                    ir.async_create_issue(self.hass, DOMAIN, iid, is_fixable=False, is_persistent=False,
                                          severity=ir.IssueSeverity.WARNING, translation_key=f"thermo_{key}",
                                          translation_placeholders=found[key], data={"device_id": dev_id})
                else:
                    ir.async_delete_issue(self.hass, DOMAIN, iid)
