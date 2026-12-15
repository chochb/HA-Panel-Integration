"""Shelly-Firmware und adb (ab 3.1.1b8, ab 3.1.2b1 nur noch 2.8.6).

Mit Shelly-Firmware 2.8.6 wurde gemeldet, dass sich adb am Wall Display nicht über „Über das Gerät“ freischalten
lässt (Tippfolge wirkungslos, ShellyElevate#125, Int#49). In 2.8.7 ist die Freischaltung (Stargate
PageSettings.checkSequence, H F H H F F F F, alle Modelle) gegenüber 2.8.5 unverändert (Code-Vergleich). Ob 2.8.6
wirklich anders war, ist offen; gewarnt wird daher nur noch vor 2.8.6:

- Einrichtung, Schritt adb: Firmware per Shelly-RPC (``Shelly.GetDeviceInfo``, ohne adb) lesen; auf 2.8.6 zu 2.8.7
  raten, sonst kein Hinweis.
- Reparaturmeldung (nur Hinweis): Die Integration „shelly“ bietet für ein Wall Display ohne HA Panel 2.8.6 an.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

REPORTED_LOCKED = {(2, 8, 6)}  # Firmware, für die eine wirkungslose Tippfolge gemeldet wurde
ISSUE_PREFIX = "fw_adb_"
WIKI_URL = "https://github.com/chochb/HA-Panel-Integration/wiki/Installation"
_FW_SUFFIX = "-sys-fwupdate"  # unique_id der Firmware-Update-Entität der Integration „shelly“ (stabil, nicht Beta)
_VER_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def parse(version: Any) -> tuple[int, int, int] | None:
    """„2.8.5“, „20261108-215335/2.8.5-b566114e7“ → (2, 8, 5); sonst None."""
    if not isinstance(version, str):
        return None
    text = version.rsplit("/", 1)[-1]
    m = _VER_RE.search(text)
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def fmt(ver: tuple[int, int, int] | None) -> str:
    return ".".join(map(str, ver)) if ver else "?"


def locked(ver: tuple[int, int, int] | None) -> bool:
    """Firmware, auf der die Tippfolge-Freischaltung als wirkungslos gemeldet wurde (2.8.6)?"""
    return ver is not None and ver in REPORTED_LOCKED


async def async_firmware(hass: HomeAssistant, host: str) -> tuple[int, int, int] | None:
    """Firmware eines Wall Displays per Shelly-RPC; None, wenn nicht lesbar (kein Shelly, Passwort, offline)."""
    if not host:
        return None
    try:
        async with async_get_clientsession(hass).get(f"http://{host}/rpc/Shelly.GetDeviceInfo", timeout=4) as resp:
            if resp.status != 200:
                return None
            info = await resp.json(content_type=None)
    except Exception as err:  # noqa: BLE001 – kein Shelly oder nicht erreichbar: dann eben ohne Hinweis
        _LOGGER.debug("Shelly.GetDeviceInfo %s: %s", host, err)
        return None
    if not isinstance(info, dict):
        return None
    return parse(info.get("ver")) or parse(info.get("fw_id"))


def setup_note(lang: str, ver: tuple[int, int, int] | None) -> str:
    """Hinweis für den Einrichtungsschritt adb (leer, wenn Firmware unbekannt)."""
    from .i18n import text

    if ver is None or not locked(ver):
        return ""
    return "\n\n" + text(lang, "onb_fw_locked", version=fmt(ver), wiki=WIKI_URL)


def _update_entities(hass: HomeAssistant, device_id: str) -> list[str]:
    reg = er.async_get(hass)
    return [e.entity_id for e in er.async_entries_for_device(reg, device_id)
            if e.platform == "shelly" and e.domain == "update" and (e.unique_id or "").endswith(_FW_SUFFIX)]


def _risky_update(hass: HomeAssistant, entity_id: str) -> tuple[str, str] | None:
    """(installiert, angeboten), wenn das angebotene Update adb-Freischaltung kosten würde."""
    state = hass.states.get(entity_id)
    if state is None or state.state != "on":
        return None
    inst, latest = parse(state.attributes.get("installed_version")), parse(state.attributes.get("latest_version"))
    if inst is None or latest is None or locked(inst) or not locked(latest):
        return None
    return fmt(inst), fmt(latest)


@callback
def async_sync(hass: HomeAssistant) -> None:
    """Hinweise „Firmware nicht aktualisieren“ an Wall Displays ohne HA Panel anpassen."""
    from .devices import get_hub
    from . import onboard

    hub = get_hub(hass)
    reg = dr.async_get(hass)
    wanted: dict[str, dict[str, str]] = {}
    for cand in onboard.candidates(hass):
        if onboard.has_panel_at(hub, cand["host"], cand["mac"]):
            continue
        for dev in dr.async_entries_for_config_entry(reg, cand["entry_id"]):
            for entity_id in _update_entities(hass, dev.id):
                risky = _risky_update(hass, entity_id)
                if risky:
                    key = (cand["mac"] or cand["host"]).replace(":", "").replace(".", "_")
                    wanted[ISSUE_PREFIX + key] = {"display": cand["title"], "installed": risky[0], "latest": risky[1],
                                                  "entity": entity_id}
    for issue_id, ph in wanted.items():
        ir.async_create_issue(hass, DOMAIN, issue_id, is_fixable=False, is_persistent=False,
                              severity=ir.IssueSeverity.WARNING, translation_key="fw_adb",
                              translation_placeholders=ph, learn_more_url=WIKI_URL)
    for domain, issue_id in list(ir.async_get(hass).issues):
        if domain == DOMAIN and issue_id.startswith(ISSUE_PREFIX) and issue_id not in wanted:
            ir.async_delete_issue(hass, DOMAIN, issue_id)


@callback
def async_setup(hass: HomeAssistant) -> Any:
    """Auf Firmware-Update-Entitäten der Integration „shelly“ hören; gibt die Abmeldung zurück."""

    @callback
    def _changed(event: Event) -> None:
        entity_id = event.data.get("entity_id") or ""
        if not entity_id.startswith("update."):
            return
        entry = er.async_get(hass).async_get(entity_id)
        if entry is None or entry.platform != "shelly" or not (entry.unique_id or "").endswith(_FW_SUFFIX):
            return
        async_sync(hass)

    return hass.bus.async_listen(EVENT_STATE_CHANGED, _changed)
