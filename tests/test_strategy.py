"""Automatic dashboards: strategies run in the embedded JavaScript engine against a real HA (strategy/)."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")
pytest.importorskip("quickjs")
pytest.importorskip("hass_frontend")

from homeassistant import config_entries  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import area_registry as ar  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402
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
    for comp in ("http", "homeassistant", "frontend", "lovelace", "config"):
        assert await async_setup_component(hass, comp, {})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    await hass.config_entries.flow.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()
    area = ar.async_get(hass).async_create("Kitchen")
    reg = er.async_get(hass)
    ent = reg.async_get_or_create("light", "demo", "k1", suggested_object_id="kitchen_ceiling")
    reg.async_update_entity(ent.entity_id, area_id=area.id)
    hass.states.async_set(ent.entity_id, "on", {"friendly_name": "Ceiling"})
    hass.states.async_set("sensor.outside", "12", {"unit_of_measurement": "°C", "device_class": "temperature"})


async def _resolve(hass, hass_ws_client, url_path):
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/dashboard/resolve", "url_path": url_path, "language": "en"})
    return await ws.receive_json()


async def test_overview_and_default(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    for path in ("home", "lovelace"):
        msg = await _resolve(hass, hass_ws_client, path)
        assert msg["success"], msg
        res = msg["result"]
        assert res["strategy"] == "home"
        views = res["config"]["views"]
        assert len(views) >= 2
        assert "light.kitchen_ceiling" in str(views)


async def test_builtin_strategies(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    ws = await hass_ws_client(hass)
    n = 0
    for typ in ("areas", "original-states", "map"):
        n += 1
        url = "dash-" + typ.replace("-", "")
        await ws.send_json({"id": n * 10, "type": "lovelace/dashboards/create", "url_path": url, "title": typ, "mode": "storage"})
        assert (await ws.receive_json())["success"]
        await ws.send_json({"id": n * 10 + 1, "type": "lovelace/config/save", "url_path": url, "config": {"strategy": {"type": typ}}})
        assert (await ws.receive_json())["success"]
        msg = await _resolve(hass, hass_ws_client, url)
        assert msg["success"], msg
        views = msg["result"]["config"]["views"]
        assert views and "Error" not in str(views), views
        if typ != "map":
            assert "light.kitchen_ceiling" in str(views)
    msg = await _resolve(hass, hass_ws_client, "no-such-dashboard")
    assert not msg["success"]


async def test_view_strategy_in_normal_dashboard(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "lovelace/dashboards/create", "url_path": "dash-mixed", "title": "m", "mode": "storage"})
    assert (await ws.receive_json())["success"]
    cfg = {"views": [{"title": "Own", "cards": [{"type": "markdown", "content": "x"}]}, {"strategy": {"type": "original-states"}}]}
    await ws.send_json({"id": 2, "type": "lovelace/config/save", "url_path": "dash-mixed", "config": cfg})
    assert (await ws.receive_json())["success"]
    msg = await _resolve(hass, hass_ws_client, "dash-mixed")
    assert msg["success"], msg
    views = msg["result"]["config"]["views"]
    assert len(views) == 2 and views[0]["title"] == "Own"
    if "strategy" in views[1]:
        pytest.skip("frontend of this HA version expands view strategies only while rendering")
    assert "light.kitchen_ceiling" in str(views[1])


def test_hp_card_tags() -> None:
    """Int#55: Grafit cards placed by hand are found at any depth; other custom cards and strategies are not."""
    from custom_components.hapanel.strategy import _hp_card_tags

    cfg = {"views": [
        {"cards": [{"type": "custom:grafit-key", "entity": "lock.x"}, {"type": "custom:mushroom-light-card"}]},
        {"sections": [{"cards": [{"type": "custom:grafit-columns", "cards": [
            {"type": "custom:grafit-glance", "topic": "lights"}, {"type": "custom:grafit-glance", "topic": "climate"}]}]}]},
        {"strategy": {"type": "custom:grafit"}},
    ]}
    assert _hp_card_tags(cfg) == ["grafit-key", "grafit-glance"]
    assert _hp_card_tags({"views": [{"cards": [{"type": "tile", "entity": "light.x"}]}]}) == []
    assert _hp_card_tags({"strategy": {"type": "home"}}) == []


async def _grafit_dashboard(hass, hass_ws_client, url, cfg):
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "lovelace/dashboards/create", "url_path": url, "title": "g", "mode": "storage"})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 2, "type": "lovelace/config/save", "url_path": url, "config": cfg})
    assert (await ws.receive_json())["success"]
    return ws


_GRAFIT_CFG = {"views": [{"title": "Own", "type": "sections", "sections": [{"type": "grid", "cards": [
    {"type": "heading", "heading": "Rooms"},
    {"type": "custom:grafit-room", "area": "kitchen"},
    {"type": "custom:grafit-columns", "cards": [{"type": "custom:grafit-glance", "topic": "lights"}]},
]}]}]}


async def test_grafit_cards_without_resource_stay_unchanged(hass: HomeAssistant, hass_ws_client) -> None:
    """Int#55: without the Grafit resource the stored config comes back unchanged (no error, no strategy)."""
    await _setup(hass)
    await _grafit_dashboard(hass, hass_ws_client, "dash-grafit-none", _GRAFIT_CFG)
    msg = await _resolve(hass, hass_ws_client, "dash-grafit-none")
    assert msg["success"], msg
    assert msg["result"]["strategy"] is None
    assert msg["result"]["config"] == _GRAFIT_CFG


async def test_grafit_cards_in_normal_dashboard(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Int#55: Grafit cards placed by hand in a normal dashboard get their hp (regions, key, live) like in the strategy.

    Opt-in: HAPANEL_GRAFIT_JS = path of grafit-card.js (dnlbbrg/grafit-cards build). Runs on QuickJS, the engine of
    Home Assistant OS (the live context stays open until unload)."""
    import os
    import shutil

    from custom_components.hapanel import strategy

    js = os.environ.get("HAPANEL_GRAFIT_JS")
    if not js:
        pytest.skip("HAPANEL_GRAFIT_JS not set")
    pytest.importorskip("quickjs")
    monkeypatch.setattr(strategy, "_engine_cls", strategy._QuickJS)
    await _setup(hass)
    www = hass.config.path("www", "community", "grafit-cards")
    os.makedirs(www, exist_ok=True)
    shutil.copy(js, os.path.join(www, "grafit-card.js"))
    ws = await _grafit_dashboard(hass, hass_ws_client, "dash-grafit", _GRAFIT_CFG)
    await ws.send_json({"id": 3, "type": "lovelace/resources/create", "res_type": "module",
                        "url": "/local/community/grafit-cards/grafit-card.js?v=1"})
    assert (await ws.receive_json())["success"]
    msg = await _resolve(hass, hass_ws_client, "dash-grafit")
    # the QuickJS worker thread is global: close the kept live context and stop the worker (HA's thread check after the test)
    for entry in hass.config_entries.async_entries(DOMAIN):
        await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    if strategy._JS_POOL is not None:
        await hass.async_add_executor_job(strategy._JS_POOL.shutdown, True)
        strategy._JS_POOL = None
    assert msg["success"], msg
    assert msg["result"]["strategy"] == "cards"
    cards = msg["result"]["config"]["views"][0]["sections"][0]["cards"]
    assert cards[0] == {"type": "heading", "heading": "Rooms"}
    room, glance = cards[1], cards[2]["cards"][0]
    for card, kind in ((room, "grafit-room"), (glance, "grafit-glance")):
        hp = card.get("hp")
        assert hp and hp["grafit"] == kind and hp["live"] and hp["key"], card
        assert hp["regions"], hp


def test_live_card_helpers() -> None:
    """Live cards (Grafit): found by key, replaced in place, ignored when comparing the rest of the config."""
    from custom_components.hapanel.strategy import _live_cards, _replace_live, _without_live

    cfg = {"views": [{"sections": [{"cards": [
        {"type": "custom:grafit-columns", "cards": [
            {"type": "custom:grafit-room", "area": "a", "hp": {"live": True, "key": "g0", "regions": {"head": "<h3>A</h3>"}}},
        ]},
        {"type": "tile", "entity": "light.x", "hp": {"entities": ["light.x"]}},
    ]}]}]}
    assert list(_live_cards(cfg)) == ["g0"]
    before = _without_live(cfg)
    _replace_live(cfg, {"g0": {"live": True, "key": "g0", "regions": {"head": "<h3>B</h3>"}}})
    assert _live_cards(cfg)["g0"]["regions"]["head"] == "<h3>B</h3>"
    assert _without_live(cfg) == before
    cfg["views"][0]["sections"][0]["cards"][1]["entity"] = "light.y"
    assert _without_live(cfg) != before


def test_bridge_answers_become_plain_json() -> None:
    """Service responses and events carry datetime/date objects: they must reach the JavaScript engine as ISO text."""
    import json
    from datetime import date, datetime, timezone

    from custom_components.hapanel.strategy import _plain

    ans = {"response": {"todo.x": {"items": [{"due": date(2026, 12, 9)}]}},
           "at": datetime(2026, 12, 9, 6, 0, tzinfo=timezone.utc)}
    out = _plain(ans)
    json.dumps(out)
    assert out["response"]["todo.x"]["items"][0]["due"] == "2026-12-09"
    assert out["at"].startswith("2026-12-09T06:00:00")


def test_intl_stand_in_for_quickjs() -> None:
    """ab 2.4.6b1 (#36): QuickJS has no Intl – the shim brings a small stand-in (V8 keeps its own)."""
    import os

    import pytest

    quickjs = pytest.importorskip("quickjs")
    from custom_components.hapanel import strategy

    ctx = quickjs.Context()
    with open(os.path.join(os.path.dirname(strategy.__file__), "shim.js"), encoding="utf-8") as f:
        ctx.eval(f.read())
    assert ctx.eval("typeof Intl") == "object"
    assert ctx.eval("new Intl.NumberFormat('de', {maximumFractionDigits: 1}).format(12345.67)") == "12.345,7"
    assert ctx.eval("new Intl.NumberFormat('en').format(1234.5)") == "1,234.5"
    assert ctx.eval("['b','A','c'].sort(new Intl.Collator('de').compare).join()") == "A,b,c"
    assert ctx.eval("typeof Intl.DateTimeFormat().resolvedOptions().timeZone") == "string"


async def test_simon42_climate_group_card(hass: HomeAssistant, hass_ws_client, tmp_path) -> None:
    """simon42 >= 1.5.1: the climate view holds one climate group card per status; hp lists all thermostats + their cards.

    Opt-in: HAPANEL_SIMON42_DIST = dist/ folder of a simon42-dashboard-strategy build (needs PR #577)."""
    import os
    import shutil

    dist = os.environ.get("HAPANEL_SIMON42_DIST")
    if not dist:
        pytest.skip("HAPANEL_SIMON42_DIST not set")
    await _setup(hass)
    www = hass.config.path("www", "community", "simon42-dashboard-strategy")
    os.makedirs(www, exist_ok=True)
    for f in os.listdir(dist):
        if f.endswith(".js"):
            shutil.copy(os.path.join(dist, f), www)
    reg = er.async_get(hass)
    area = ar.async_get(hass).async_get_area_by_name("Kitchen")
    for oid, state, action in (("k_heat", "heat", "heating"), ("k_idle", "heat", "idle"), ("k_off", "off", None)):
        ent = reg.async_get_or_create("climate", "demo", oid, suggested_object_id=oid)
        reg.async_update_entity(ent.entity_id, area_id=area.id)
        hass.states.async_set(ent.entity_id, state, {"hvac_action": action, "hvac_modes": ["off", "heat"], "friendly_name": oid})
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "lovelace/resources/create", "res_type": "js",
                        "url": "/hacsfiles/simon42-dashboard-strategy/simon42-dashboard-strategy.js"})
    assert (await ws.receive_json())["success"]
    for n, by_areas in ((3, False), (5, True)):
        url = f"dash-s42-{n}"
        await ws.send_json({"id": n, "type": "lovelace/dashboards/create", "url_path": url, "title": "s", "mode": "storage"})
        assert (await ws.receive_json())["success"]
        cfg = {"strategy": {"type": "custom:simon42-dashboard", "show_climate_summary": True, "group_climate_by_areas": by_areas}}
        await ws.send_json({"id": n + 1, "type": "lovelace/config/save", "url_path": url, "config": cfg})
        assert (await ws.receive_json())["success"]
        msg = await _resolve(hass, hass_ws_client, url)
        assert msg["success"], msg
        groups = [c for v in msg["result"]["config"]["views"] for s in v.get("sections") or [] for c in s.get("cards") or []
                  if c.get("type") == "custom:simon42-climate-group-card"]
        assert [c["group_type"] for c in groups] == ["heating", "cooling", "idle", "off"], groups
        hp = groups[0]["hp"]
        assert sorted(hp["entities"]) == ["climate.k_heat", "climate.k_idle", "climate.k_off"]
        assert hp["heading"]["heading"].endswith("(1)") and hp["heading"]["icon"] == "mdi:fire"
        tiles = [c for c in hp["cards"] if c["type"] == "tile"]
        assert len(tiles) == 3 and tiles[0]["features"] == [{"type": "climate-hvac-modes"}]
        heads = [c["heading"] for c in hp["cards"] if c["type"] == "heading"]
        assert heads == (["Kitchen"] if by_areas else []), hp["cards"]
