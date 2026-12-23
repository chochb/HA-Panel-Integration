"""Gemeinsame Basis der Display-Entitäten."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.const import EntityCategory
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SIGNAL_DEVICE_UPDATE, SIGNAL_NEW_DEVICE, SIGNAL_PROVIDERS, device_label, model_name
from .devices import DeviceHub, get_hub
from .ha_compat import display_device


def _mac_free(hass: HomeAssistant, dev_id: str, conn: tuple[str, str]) -> bool:
    """Ab 3.0.1rc3 (HP-140): MAC nur angeben, wenn kein anderes HA-Panel-Gerät sie schon trägt.

    Sonst verweigert HA („identifiers or connections … already registered“) das Anlegen des Geräts samt aller Entitäten – z. B. nach Werkseinstellung
    (neue Kennung, gleiche MAC, altes Gerät noch da) oder bei Emulatoren mit gleicher MAC. Freigabe über die Reparatur
    ließ das Display dann ohne Gerät und Entitäten zurück, bis die Integration neu geladen wurde.
    """
    reg = dr.async_get(hass)
    own = (DOMAIN, dev_id)
    for e in hass.config_entries.async_entries(DOMAIN):
        for d in dr.async_entries_for_config_entry(reg, e.entry_id):
            if conn in d.connections and own not in d.identifiers:
                return False
    return True


class DisplayEntity(Entity):
    """Entität eines Wanddisplays (HA Panel)."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    # Funktion (providers.FUNCTIONS), zu der die Entität gehört; None = immer vorhanden (HP-036)
    _function: str | None = None

    @property
    def feature(self) -> str | None:
        """Abwählbare Funktion (ab 0.45.0, HP-086): relay_1…, input_1, buttons, lux, proximity, temperature, humidity."""
        return self._function if self._function in OPTIONAL else None

    def __init__(self, hub: DeviceHub, dev_id: str, key: str) -> None:
        self.hub = hub
        self.dev_id = dev_id
        self._attr_unique_id = f"{dev_id}_{key}"
        self._attr_translation_key = key
        dev = hub.devices.get(dev_id, {})
        info: dict[str, Any] = {
            "identifiers": {(DOMAIN, dev_id)},
            "manufacturer": "HA Panel",
            "model": model_name(dev.get("model")),
            "sw_version": dev.get("app_version"),
            # ab 3.2.2b1: „Konfigurieren“ in der Geräteinfo öffnet die Seitenleiste HA Panel mit diesem Display
            "configuration_url": f"homeassistant://hapanel?device={dev_id}",
        }
        # Name nur beim ersten Anlegen setzen (ab 0.38.0): vorhandene Gerätenamen (früher vom ShellyElevate-Gerät
        # abgeleitet, „<Name> HA Panel“) bleiben so erhalten.
        if display_device(hub.hass, dev_id) is None:
            info["name"] = device_label((dev.get("name") or dev_id).split(" · ")[0])
        # MAC des Displays (ab App 0.95)
        mac = ((dev.get("network") or {}).get("mac") or "").strip()
        if mac and _mac_free(hub.hass, dev_id, conn := (dr.CONNECTION_NETWORK_MAC, dr.format_mac(mac))):
            info["connections"] = {conn}
        self._attr_device_info = DeviceInfo(**info)

    @property
    def dev(self) -> dict[str, Any]:
        return self.hub.devices.get(self.dev_id, {})

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()  # ab 0.46.0: Mehrfachvererbung (Assist-Satellit, Pipeline-Auswahl)
        for signal in (SIGNAL_DEVICE_UPDATE, f"{SIGNAL_DEVICE_UPDATE}_result"):
            self.async_on_remove(async_dispatcher_connect(self.hass, signal, self._on_update))

    # ab 3.0.0b3: Art im Ablaufprotokoll (trace.py), deren Kontext der Zustand übernimmt (screen | saver | thermostat)
    _trace_kind: str | None = None

    @callback
    def _trace_context(self) -> None:
        if self._trace_kind:
            from . import trace  # noqa: PLC0415

            ctx = trace.get(self.hass).state_context(self.dev_id, self._trace_kind)
            if ctx is not None:
                self.async_set_context(ctx)

    @callback
    def _trace_setting(self) -> None:
        """ab 3.0.0b5: Einstellung (Entitätskategorie Konfiguration) ohne Dienstaufruf geändert → Verlauf + Kontext."""
        if self._trace_kind or self.entity_category != EntityCategory.CONFIG or not self.entity_id or not self.available:
            return
        old = self.hass.states.get(self.entity_id)
        if old is None or old.state in ("unavailable", "unknown"):
            return
        new = self.state
        if new is None:
            return
        new_s = str(new)
        try:
            if float(new_s) == float(old.state):
                return
        except ValueError:
            if new_s == old.state:
                return
        # Änderung durch einen Dienstaufruf (HA, Automation, Seitenleiste per Entität): HA kennt den Auslöser schon
        if self._context is not None and self._context_set is not None and time.time() - self._context_set <= 5:
            return
        from . import trace  # noqa: PLC0415

        self.async_set_context(trace.get(self.hass).setting(self.dev_id, self.entity_id, old.state, new_s))

    @callback
    def _on_update(self, dev_id: str) -> None:
        if dev_id == self.dev_id:
            self._trace_context()
            self._trace_setting()
            self.async_write_ha_state()


class HwEntity(DisplayEntity):
    """Hardware des Displays (ab 0.36.0, HP-039/HP-040); Zustand meldet die App per „hw“."""

    @property
    def _hw(self) -> dict[str, Any]:
        return self.hub.hw.get(self.dev_id) or {}

    @property
    def _info(self) -> dict[str, Any]:
        hw = self.dev.get("hardware")
        return hw if isinstance(hw, dict) else {}


def hw_relays(hub: DeviceHub, dev_id: str) -> int:
    """Anzahl Relais laut App (hardware.relays)."""
    hw = (hub.devices.get(dev_id) or {}).get("hardware")
    return int(hw.get("relays") or 0) if isinstance(hw, dict) else 0


def hw_leds(hub: DeviceHub, dev_id: str) -> int:
    """Anzahl Tasten-LEDs laut App (hardware.leds, ab App 3.4b1, XL)."""
    hw = (hub.devices.get(dev_id) or {}).get("hardware")
    return int(hw.get("leds") or 0) if isinstance(hw, dict) else 0


def hw_buttons(hub: DeviceHub, dev_id: str) -> list[str]:
    """Ereignisquellen laut App (hardware.buttons): button_1…button_4, power, input_1."""
    hw = (hub.devices.get(dev_id) or {}).get("hardware")
    return [b for b in (hw.get("buttons") or []) if isinstance(b, str)] if isinstance(hw, dict) else []


# ab 0.36.0 (HP-039/HP-040): Funktionen, deren Entitäten nur mit ausdrücklichem Anbieter HA Panel entstehen
# (ältere Apps melden sie nicht; ohne Angaben würden sonst dauerhaft nicht verfügbare Entitäten angelegt)
STRICT = frozenset({"lux", "proximity", "temperature", "humidity", "relay", "input", "battery", "camera"})
# ab 0.45.0 (HP-086): in der Konfiguration abwählbare Funktionen (Relais/Eingänge einzeln, siehe feature)
OPTIONAL = frozenset({"lux", "proximity", "temperature", "humidity", "camera"})  # ab 2.1.1: camera abwählbar


def switched_off(hub: DeviceHub, dev_id: str, feature: str | None) -> bool:
    """In der Konfiguration des Displays abgewählt (devices[dev_id]["off"], ab 0.45.0, HP-086)?"""
    if not feature:
        return False
    if feature in ("thermostat", "voice"):  # Thermostat bzw. Sprachassistent (ab 0.46.0) nicht eingeschaltet
        return True
    dev = hub.devices.get(dev_id) or {}
    # ab 0.45.0 (HP-083): das Relais des Thermostats schaltet das Display selbst, kein Schalter in HA
    thermo = dev.get("thermostat") or {}
    if thermo.get("enabled") and feature == f"relay_{int(thermo.get('relay') or 0) + 1}":
        return True
    return feature in (dev.get("off") or [])


def provided(hub: DeviceHub, dev_id: str, function: str | None) -> bool:
    """Gehört die Funktion auf diesem Display zu HA Panel? Ohne bekannte Anbieter (ältere App, noch nie geprüft): ja."""
    if function is None:
        return True
    # ab 2.1.1: Shelly Wall Displays have no usable camera (the X2 HAL lists one anyway): no camera entities there
    if function == "camera":
        from .const import is_shelly

        dev = hub.devices.get(dev_id) or {}
        hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
        if is_shelly(dev) or is_shelly({"model": hw.get("model")}):
            return False
    providers = (hub.devices.get(dev_id) or {}).get("providers")
    if not isinstance(providers, dict):
        return function not in STRICT
    return providers.get(function) == "hapanel"


async def async_setup_display_platform(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
    factory: Callable[[DeviceHub, str], list[Entity]],
) -> None:
    """Entitäten für bekannte Displays anlegen und für neu angemeldete nachziehen.

    Ab 0.30.0 (HP-036): nur Entitäten, deren Funktion HA Panel bereitstellt (provided). Ändern sich die Anbieter eines
    Displays (SIGNAL_PROVIDERS), werden fehlende angelegt und nicht mehr bereitgestellte aus dem Entitätsregister
    entfernt; beim erneuten Anlegen bleibt die Entitäts-ID (gleiche unique_id).
    """
    hub = get_hub(hass)
    await hub.async_load()
    domain = getattr(factory, "__module__", "").rsplit(".", 1)[-1]
    added: set[str] = set()

    from . import layout

    @callback
    def _sync(dev_id: str, readd: bool = False) -> None:
        # ab 3.0.0b1: entferntes Display vergessen, sonst fehlen nach erneuter Einrichtung (gleiche Kennung, ohne
        # HA-Neustart) alle Entitäten, die es vorher schon gab (Befund Onboarding-Simulation)
        if dev_id not in hub.devices:
            for uid in [u for u in added if u.startswith(f"{dev_id}_")]:
                added.discard(uid)
            return
        new: list[Entity] = []
        reg = er.async_get(hass)
        if readd and domain:
            # ab 3.0.1rc3 (HP-140): bekanntes Display ohne HA-Gerät (gelöscht) – Entitäten ohne Registereintrag neu anlegen
            for uid in [u for u in added if u.startswith(f"{dev_id}_")]:
                if reg.async_get_entity_id(domain, DOMAIN, uid) is None:
                    added.discard(uid)
        for ent in factory(hub, dev_id):
            uid = ent.unique_id
            # ab 0.51.1 (HP-091): Einstellungen nur der Seitenleiste ohne Entität (außer „auch im Gerät zeigen“)
            if (provided(hub, dev_id, ent._function) and not switched_off(hub, dev_id, ent.feature)
                    and not layout.panel_only(hub, dev_id, uid)):
                if uid not in added:
                    added.add(uid)
                    new.append(ent)
            else:
                added.discard(uid)
                entity_id = reg.async_get_entity_id(domain, DOMAIN, uid) if domain else None
                if entity_id:
                    reg.async_remove(entity_id)
        _drop_stale(dev_id, {ent.unique_id for ent in factory(hub, dev_id)})
        if new:
            async_add_entities(new)

    @callback
    def _drop_stale(dev_id: str, uids: set[str]) -> None:
        """Ab 0.43.0 (HP-082): Entitäten dieser Plattform, die das Display nicht mehr hat (z. B. Ein/Aus-Taste am X2i,
        entfallene Anzeigedichte), aus dem Register entfernen. Nur mit bekannter Ausstattung (hardware)."""
        if not domain or not isinstance((hub.devices.get(dev_id) or {}).get("hardware"), dict):
            return
        reg = er.async_get(hass)
        device = display_device(hass, dev_id)
        if device is None:
            return
        for e in er.async_entries_for_device(reg, device.id, include_disabled_entities=True):
            if (e.platform == DOMAIN and e.domain == domain and e.unique_id.startswith(f"{dev_id}_")
                    and e.unique_id not in uids):
                added.discard(e.unique_id)
                reg.async_remove(e.entity_id)

    for dev_id in list(hub.devices):
        _sync(dev_id)
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_NEW_DEVICE, _sync))
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_PROVIDERS, _sync))
