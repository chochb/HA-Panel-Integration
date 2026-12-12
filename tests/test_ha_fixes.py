"""HA-2026.12-Befunde der Systemprüfung: HP-139 (climate native_*), HP-140 (MAC-Kollision)."""

import pytest

pytest.importorskip("homeassistant")

from homeassistant.components.climate import ClimateEntity  # noqa: E402
from homeassistant.helpers import device_registry as dr  # noqa: E402

from custom_components.hapanel import climate  # noqa: E402
from custom_components.hapanel.const import DOMAIN  # noqa: E402
from custom_components.hapanel.entity import _mac_free  # noqa: E402


def test_thermostat_uses_native_names_when_available():
    native = hasattr(ClimateEntity, "native_current_temperature")
    assert climate._NATIVE is native
    own = vars(climate.Thermostat)
    if native:
        assert {"native_current_temperature", "native_target_temperature", "_attr_native_temperature_unit"} <= set(own)
        assert not {"current_temperature", "target_temperature", "_attr_temperature_unit"} & set(own)
    else:
        assert {"current_temperature", "target_temperature", "_attr_temperature_unit"} <= set(own)


async def test_mac_only_when_free(hass):
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    conn = (dr.CONNECTION_NETWORK_MAC, "02:00:00:44:55:66")
    dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={(DOMAIN, "old")}, connections={conn})
    assert _mac_free(hass, "old", conn)  # eigenes Gerät
    assert not _mac_free(hass, "new", conn)  # z. B. nach Werkseinstellung: neue Kennung, gleiche MAC
    assert _mac_free(hass, "new", (dr.CONNECTION_NETWORK_MAC, "02:00:00:00:00:01"))
