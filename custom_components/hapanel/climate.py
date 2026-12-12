"""Klima-Entität „Thermostat“ des Displays (ab 0.45.0, HP-083): zeigt und steuert die Regelung auf dem Display."""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACAction, HVACMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .devices import DeviceError
from .entity import HwEntity, async_setup_display_platform, hw_relays
from . import thermostat

PRESET_MODES = ["schedule", *thermostat.TEMPS]
# ab 3.0.1rc3 (HP-139): HA 2026.12 erwartet native_* (alte Namen hören mit 2027.11 auf); ältere HA kennen nur die alten
_NATIVE = hasattr(ClimateEntity, "native_current_temperature")


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [Thermostat(hub, dev_id)])


class Thermostat(HwEntity, ClimateEntity):
    """Nur mit eingeschaltetem Thermostat (Konfiguration „HA Panel“ in der Seitenleiste) und Relais am Display."""

    _trace_kind = "thermostat"
    _function = "relay"
    if _NATIVE:
        _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    else:  # HA < 2026.12
        _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.HEAT, HVACMode.OFF]
    _attr_preset_modes = PRESET_MODES
    _attr_target_temperature_step = 0.5
    _attr_supported_features = (ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.PRESET_MODE
                                | ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF)

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "thermostat")

    @property
    def feature(self) -> str | None:
        # vorhanden, solange das Thermostat eingeschaltet ist und das Display ein Relais hat (switched_off-Gegenstück)
        cfg = thermostat.config(self.dev)
        return None if cfg["enabled"] and hw_relays(self.hub, self.dev_id) > cfg["relay"] else "thermostat"

    @property
    def _t(self) -> dict[str, Any]:
        t = self._hw.get("thermo")
        return t if isinstance(t, dict) else {}

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and bool(self._t)

    @property
    def min_temp(self) -> float:
        return float(thermostat.config(self.dev)["min_temp"])

    @property
    def max_temp(self) -> float:
        return float(thermostat.config(self.dev)["max_temp"])

    @property
    def hvac_mode(self) -> HVACMode | None:
        return HVACMode.OFF if self._t.get("mode") == "off" else HVACMode.HEAT if self._t else None

    @property
    def hvac_action(self) -> HVACAction | None:
        a = self._t.get("action")
        return {"heating": HVACAction.HEATING, "idle": HVACAction.IDLE, "off": HVACAction.OFF}.get(a)

    @property
    def preset_mode(self) -> str | None:
        p = self._t.get("preset")
        return p if p in PRESET_MODES else None

    def _current(self) -> float | None:
        return self._t.get("current")

    def _target(self) -> float | None:
        return self._t.get("target")

    if _NATIVE:
        @property
        def native_current_temperature(self) -> float | None:
            return self._current()

        @property
        def native_target_temperature(self) -> float | None:
            return self._target()
    else:  # HA < 2026.12
        @property
        def current_temperature(self) -> float | None:
            return self._current()

        @property
        def target_temperature(self) -> float | None:
            return self._target()

    @property
    def current_humidity(self) -> float | None:
        return self._t.get("humidity")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        t = self._t
        return {"quelle": t.get("source"), "messwert_alter_s": t.get("age"), "manuell_bis": t.get("until"),
                "sensor": thermostat.config(self.dev)["sensor"] or None}

    async def _send(self, **changes: Any) -> None:
        from . import trace  # noqa: PLC0415

        trace.get(self.hass).note(self.dev_id, "thermostat", self._context)
        try:
            await self.hub.async_set_thermostat(self.dev_id, **changes)
        except (DeviceError, TimeoutError) as err:
            key = err.key if isinstance(err, DeviceError) else "device_offline"
            raise HomeAssistantError(str(err), translation_domain=DOMAIN, translation_key=key) from err

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        await self._send(mode="off" if hvac_mode == HVACMode.OFF else "heat")

    async def async_turn_on(self) -> None:
        await self._send(mode="heat")

    async def async_turn_off(self) -> None:
        await self._send(mode="off")

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self._send(preset=preset_mode)

    async def async_set_temperature(self, **kwargs: Any) -> None:
        if (t := kwargs.get(ATTR_TEMPERATURE)) is not None:
            await self._send(target=float(t))
