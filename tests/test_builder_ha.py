"""Dashboard builder in a real HA test instance: WebSocket commands, writing the dashboard, derived entities."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant import config_entries  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import area_registry as ar, entity_registry as er, floor_registry as fr  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402

DOMAIN = "hapanel"


@pytest.fixture(autouse=True)
def _auto_custom(enable_custom_integrations):
    import sys
    from pathlib import Path

    import custom_components

    ours = str(Path(__file__).parents[1] / "custom_components")
    if ours not in list(custom_components.__path__):
        custom_components.__path__.append(ours)
    sys.modules.pop("custom_components.hapanel", None)
    yield


async def _setup(hass: HomeAssistant):
    assert await async_setup_component(hass, "http", {})
    assert await async_setup_component(hass, "homeassistant", {})
    assert await async_setup_component(hass, "lovelace", {})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    return result["result"]


def _house(hass: HomeAssistant) -> None:
    floor = fr.async_get(hass).async_create("Wohnung")
    areas = ar.async_get(hass)
    wz = areas.async_create("Wohnzimmer")
    areas.async_update(wz.id, floor_id=floor.floor_id)
    reg = er.async_get(hass)
    for domain, oid, dc in (("light", "decke", None), ("climate", "heizung", None), ("binary_sensor", "fenster", "window"),
                            ("sensor", "co2", "carbon_dioxide"), ("sensor", "temperatur", "temperature")):
        e = reg.async_get_or_create(domain, "demo", f"wz_{oid}", suggested_object_id=f"wohnzimmer_{oid}",
                                    original_device_class=dc)
        reg.async_update_entity(e.entity_id, area_id=wz.id)
    hass.states.async_set("light.wohnzimmer_decke", "on", {"friendly_name": "Decke", "supported_color_modes": ["brightness"]})
    hass.states.async_set("climate.wohnzimmer_heizung", "heat", {"hvac_action": "heating"})
    hass.states.async_set("binary_sensor.wohnzimmer_fenster", "on", {"device_class": "window"})
    hass.states.async_set("sensor.wohnzimmer_co2", "800", {"device_class": "carbon_dioxide"})
    hass.states.async_set("sensor.wohnzimmer_temperatur", "21", {"device_class": "temperature", "unit_of_measurement": "°C"})
    hass.states.async_set("person.anna", "home")


async def _ws(ws, i, **msg):
    await ws.send_json({"id": i, **msg})
    return await ws.receive_json()


async def test_builder_generate_entities_restore(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    _house(hass)
    ws = await hass_ws_client(hass)

    res = await _ws(ws, 1, type="hapanel/builder/get")
    assert res["success"], res
    info = res["result"]
    assert info["settings"]["url_path"] == "hapanel-home" and not info["dashboard_exists"]
    assert info["summary"]["floors"][0]["rooms"][0]["name"] == "Wohnzimmer"

    # without dashboard: clear error
    res = await _ws(ws, 2, type="hapanel/builder/generate")
    assert not res["success"] and res["error"]["code"] == "builder_no_dashboard"

    # the panel creates the dashboard with HA's own command, then generates
    res = await _ws(ws, 3, type="lovelace/dashboards/create", url_path="hapanel-home", title="Zuhause", mode="storage")
    assert res["success"], res
    res = await _ws(ws, 4, type="hapanel/builder/generate")
    assert res["success"], res
    assert res["result"]["views"] == 3  # home, security, room
    await hass.async_block_till_done()

    cfg = await _ws(ws, 5, type="lovelace/config", url_path="hapanel-home")
    views = cfg["result"]["views"]
    assert [v["path"] for v in views] == ["home", "security", "wohnzimmer"]

    # derived entities exist after the first build and follow the states
    assert hass.states.get("binary_sensor.hapanel_wohnzimmer_window_heating").state == "on"
    assert hass.states.get("binary_sensor.hapanel_wohnzimmer_ventilate").state == "off"
    assert hass.states.get("sensor.hapanel_lights_on").state == "1"
    assert hass.states.get("sensor.hapanel_open").state == "1"
    hass.states.async_set("light.wohnzimmer_decke", "off", {"supported_color_modes": ["brightness"]})
    hass.states.async_set("binary_sensor.wohnzimmer_fenster", "off", {"device_class": "window"})
    hass.states.async_set("sensor.wohnzimmer_co2", "1600", {"device_class": "carbon_dioxide"})
    await hass.async_block_till_done()
    assert hass.states.get("sensor.hapanel_lights_on").state == "0"
    assert hass.states.get("binary_sensor.hapanel_wohnzimmer_window_heating").state == "off"
    assert hass.states.get("binary_sensor.hapanel_wohnzimmer_ventilate").state == "on"
    assert er.async_get(hass).async_get("binary_sensor.hapanel_wohnzimmer_ventilate").area_id == "wohnzimmer"

    # second build references the derived entities; previous version is kept and can be restored
    res = await _ws(ws, 6, type="hapanel/builder/save", settings={"tiles": "mushroom", "rooms": "bubble"})
    assert res["success"] and res["result"]["settings"]["tiles"] == "mushroom"
    res = await _ws(ws, 7, type="hapanel/builder/generate")
    assert res["success"], res
    cfg = await _ws(ws, 8, type="lovelace/config", url_path="hapanel-home")
    text = str(cfg["result"])
    assert "binary_sensor.hapanel_wohnzimmer_window_heating" in text and "sensor.hapanel_lights_on" in text
    assert res["result"]["info"]["backups"] == 1
    res = await _ws(ws, 9, type="hapanel/builder/restore")
    assert res["success"], res
    cfg = await _ws(ws, 10, type="lovelace/config", url_path="hapanel-home")
    assert [v["path"] for v in cfg["result"]["views"]] == ["home", "security", "wohnzimmer"]

    # notices off: derived entities are removed
    res = await _ws(ws, 11, type="hapanel/builder/save", settings={"notices": False})
    assert res["success"]
    await hass.async_block_till_done()
    assert hass.states.get("sensor.hapanel_lights_on") is None
    assert er.async_get(hass).async_get("binary_sensor.hapanel_wohnzimmer_ventilate") is None


async def test_builder_refuses_foreign_dashboard(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    _house(hass)
    ws = await hass_ws_client(hass)
    assert (await _ws(ws, 1, type="lovelace/dashboards/create", url_path="hapanel-home", title="X", mode="storage"))["success"]
    own = {"views": [{"title": "Mine", "cards": []}]}
    assert (await _ws(ws, 2, type="lovelace/config/save", url_path="hapanel-home", config=own))["success"]
    res = await _ws(ws, 3, type="hapanel/builder/generate")
    assert not res["success"] and res["error"]["code"] == "builder_foreign_dashboard"
    res = await _ws(ws, 4, type="hapanel/builder/generate", force=True)
    assert res["success"], res
    assert res["result"]["info"]["backups"] == 1


async def test_builder_service_and_admin(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    await _setup(hass)
    _house(hass)
    ws = await hass_ws_client(hass)
    assert (await _ws(ws, 1, type="lovelace/dashboards/create", url_path="hapanel-home", title="X", mode="storage"))["success"]
    resp = await hass.services.async_call(DOMAIN, "build_dashboard", {}, blocking=True, return_response=True)
    assert resp["url_path"] == "hapanel-home"
    hass_admin_user.groups = []
    res = await _ws(ws, 2, type="hapanel/builder/get")
    assert not res["success"] and res["error"]["code"] == "unauthorized"
