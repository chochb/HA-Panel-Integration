"""Abgleich mit der Integration „shelly“ nach dem Wechsel auf HA Panel (ab 0.53.0, HP-088 Teil A).

Hat ein HA-Panel-Display (MAC bzw. IP) ein Gegenstück in der Shelly-Integration, zeigt die Reparatur
„Wechsel von Shelly abschließen“:
- Zuordnung Shelly-Entität → HA-Panel-Entität (Relais, Eingang, Temperatur, Luftfeuchtigkeit, Helligkeit)
- Automationen, Skripte, Szenen, Gruppen und Helfer, die die Shelly-Entitäten nutzen
Beheben:
- Shelly-Eintrag des Displays deaktivieren
- Entitäts-IDs übernehmen: Shelly-Entitäten bekommen die Endung „_shelly“, die HA-Panel-Entitäten ihre bisherigen IDs.
  Damit laufen Automationen, Skripte, Helfer und Dashboards ohne Änderung weiter (Benennung wie in der Shelly-Integration).
Erledigt bzw. abgelehnt wird je Display gemerkt (Feld „shelly_done“), damit die Meldung nicht wiederkommt.
"""

from __future__ import annotations

import json
import re
from typing import Any

import voluptuous as vol

from homeassistant.components.repairs import RepairsFlow
from homeassistant.config_entries import ConfigEntry, ConfigEntryDisabler
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir

from .const import DOMAIN

SHELLY_DOMAIN = "shelly"
ISSUE_PREFIX = "migrate_"
SUFFIX = "_shelly"
_SENSOR_KEYS = {"temperature": "temperature", "humidity": "humidity", "illuminance": "lux"}


def _is_wall_display(device: dr.DeviceEntry) -> bool:
    text = f"{device.model or ''} {getattr(device, 'model_id', None) or ''}".lower()
    return "wall display" in text or "sawd" in text


def _dev_mac(device: dr.DeviceEntry) -> str:
    return next((dr.format_mac(v) for k, v in device.connections if k == dr.CONNECTION_NETWORK_MAC), "")


def shelly_counterpart(hass: HomeAssistant, net: dict[str, Any]) -> tuple[ConfigEntry, dr.DeviceEntry] | None:
    """Shelly-Eintrag und -Gerät zu einem Display (MAC, sonst IP); auch deaktivierte Einträge."""
    mac = dr.format_mac(net["mac"]) if net.get("mac") else ""
    ip = net.get("ip")
    reg = dr.async_get(hass)
    for entry in hass.config_entries.async_entries(SHELLY_DOMAIN):
        dev = next((d for d in dr.async_entries_for_config_entry(reg, entry.entry_id) if _is_wall_display(d)), None)
        if dev is None:
            continue
        if (mac and _dev_mac(dev) == mac) or (ip and entry.data.get("host") == ip):
            return entry, dev
    return None


def panel_key(ent: er.RegistryEntry) -> str | None:
    """Funktion von HA Panel zu einer Shelly-Entität (Schlüssel wie in der unique_id von HA Panel)."""
    uid = ent.unique_id or ""
    if ent.domain == "switch" and (m := re.search(r"-switch:(\d+)$", uid)):
        return f"relay_{int(m.group(1)) + 1}"
    if ent.domain == "binary_sensor" and (m := re.search(r"-input:(\d+)", uid)):
        return f"input_{int(m.group(1)) + 1}"
    if ent.domain == "sensor":
        dc = str(ent.device_class or ent.original_device_class or "")
        return _SENSOR_KEYS.get(dc)
    return None


def entity_map(hass: HomeAssistant, shelly_device_id: str, dev_id: str) -> dict[str, str]:
    """Shelly-Entität → HA-Panel-Entität; bereits übernommene (Endung „_shelly“) entfallen."""
    reg = er.async_get(hass)
    out: dict[str, str] = {}
    for ent in er.async_entries_for_device(reg, shelly_device_id, include_disabled_entities=True):
        if ent.platform != SHELLY_DOMAIN or ent.entity_id.endswith(SUFFIX):
            continue
        key = panel_key(ent)
        target = reg.async_get_entity_id(ent.domain, DOMAIN, f"{dev_id}_{key}") if key else None
        if target and target not in out.values():
            out[ent.entity_id] = target
    return out


def consumers(hass: HomeAssistant, entity_ids: list[str]) -> list[str]:
    """Automationen, Skripte, Szenen, Gruppen und Helfer (Konfigurationseinträge), die eine der Entitäten nutzen."""
    found: list[str] = []

    def add(kind: str, ids: list[str]) -> None:
        for i in ids:
            state = hass.states.get(i)
            label = f"{kind}: {state.name if state else i} ({i})"
            if label not in found:
                found.append(label)

    for eid in entity_ids:
        for kind, mod, fn in (("Automation", "automation", "automations_with_entity"), ("Skript", "script", "scripts_with_entity"),
                              ("Szene", "scene", "scenes_with_entity"), ("Gruppe", "group", "groups_with_entity")):
            try:
                module = __import__(f"homeassistant.components.{mod}", fromlist=[fn])
                add(kind, list(getattr(module, fn)(hass, eid)))
            except Exception:  # noqa: BLE001 – Komponente nicht geladen
                continue
    if entity_ids:
        pattern = re.compile("|".join(re.escape(e) for e in entity_ids))
        for entry in hass.config_entries.async_entries():
            if entry.domain in (SHELLY_DOMAIN, DOMAIN):
                continue
            if pattern.search(json.dumps({**entry.data, **entry.options}, default=str)):
                label = f"Helfer: {entry.title} ({entry.domain})"
                if label not in found:
                    found.append(label)
    return found


def take_over_ids(hass: HomeAssistant, mapping: dict[str, str]) -> list[list[str]]:
    """Shelly-Entitäten auf „…_shelly“ umbenennen, HA-Panel-Entitäten bekommen deren IDs.

    Liefert je Paar [übernommene ID, bisherige HA-Panel-ID, neue Shelly-ID] (für das Zurückschalten, switchover.py).
    """
    reg = er.async_get(hass)
    done: list[list[str]] = []
    for old, panel in mapping.items():
        if reg.async_get(old) is None or reg.async_get(panel) is None:
            continue
        free, n = f"{old}{SUFFIX}", 2
        while reg.async_get(free) is not None or hass.states.get(free) is not None:
            free, n = f"{old}{SUFFIX}_{n}", n + 1
        reg.async_update_entity(old, new_entity_id=free)
        reg.async_update_entity(panel, new_entity_id=old)
        done.append([old, panel, free])
    return done


@callback
def async_sync(hass: HomeAssistant) -> None:
    """Meldungen „Wechsel von Shelly abschließen“ an den Bestand anpassen."""
    from .devices import display_name, get_hub

    hub = get_hub(hass)
    wanted: set[str] = set()
    for dev_id, dev in hub.devices.items():
        if dev.get("shelly_done"):
            continue
        pair = shelly_counterpart(hass, dev.get("network") or {})
        if pair is None:
            continue
        entry, sdev = pair
        mapping = entity_map(hass, sdev.id, dev_id)
        if not mapping and entry.disabled_by:
            continue
        iid = f"{ISSUE_PREFIX}{dev_id}"
        wanted.add(iid)
        ir.async_create_issue(
            hass, DOMAIN, iid, is_fixable=True, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="shelly_migrate",
            translation_placeholders={"display": display_name(hass, dev_id, dev), "count": str(len(mapping))},
            data={"device_id": dev_id},
        )
    for domain, iid in list(ir.async_get(hass).issues):
        if domain == DOMAIN and iid.startswith(ISSUE_PREFIX) and iid not in wanted:
            ir.async_delete_issue(hass, DOMAIN, iid)


class MigrateFixFlow(RepairsFlow):
    """Beheben: Zuordnung und Nutzer zeigen; Shelly-Eintrag deaktivieren und/oder Entitäts-IDs übernehmen."""

    def __init__(self, issue_id: str, dev_id: str) -> None:
        # eigenes Attribut: HA setzt issue_id selbst, direktes Setzen ist ab 2026.12 veraltet (HP-142)
        self._issue = issue_id
        self.dev_id = dev_id

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from .devices import display_name, get_hub

        hub = get_hub(self.hass)
        dev = hub.devices.get(self.dev_id)
        pair = shelly_counterpart(self.hass, (dev or {}).get("network") or {}) if dev else None
        if pair is None:
            ir.async_delete_issue(self.hass, DOMAIN, self._issue)
            return self.async_abort(reason="missing")
        entry, sdev = pair
        mapping = entity_map(self.hass, sdev.id, self.dev_id)
        if user_input is not None:
            if user_input.get("disable_shelly") and not entry.disabled_by:
                await self.hass.config_entries.async_set_disabled_by(entry.entry_id, ConfigEntryDisabler.USER)
            if user_input.get("take_ids") and mapping:
                dev["id_swap"] = [*(dev.get("id_swap") or []), *take_over_ids(self.hass, mapping)]
            dev["shelly_done"] = True
            hub._save()  # noqa: SLF001 – Gerätedaten wie in devices.py
            ir.async_delete_issue(self.hass, DOMAIN, self._issue)
            return self.async_create_entry(data={})
        rows = "\n".join(f"- `{s}` → `{p}`" for s, p in mapping.items()) or "- (keine)"
        users = "\n".join(f"- {c}" for c in consumers(self.hass, list(mapping))) or "- (keine)"
        schema: dict[Any, Any] = {}
        if not entry.disabled_by:
            schema[vol.Optional("disable_shelly", default=True)] = bool
        if mapping:
            schema[vol.Optional("take_ids", default=True)] = bool
        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema), description_placeholders={
            "display": display_name(self.hass, self.dev_id, dev), "shelly": entry.title,
            "state": "deaktiviert" if entry.disabled_by else "aktiv", "map": rows, "users": users})
