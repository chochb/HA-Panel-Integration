"""Dashboard builder (pure Python, without HA): model, rules, rendering, analyzer check."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "hapanel"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=None)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# load the builder package without importing custom_components.hapanel (needs HA)
_pkg_spec = importlib.util.spec_from_file_location("hp_builder", ROOT / "builder" / "__init__.py",
                                                   submodule_search_locations=[str(ROOT / "builder")])
_pkg = importlib.util.module_from_spec(_pkg_spec)
sys.modules["hp_builder"] = _pkg
_pkg_spec.loader.exec_module(_pkg)
settings_mod = _load("hp_builder.settings", ROOT / "builder" / "settings.py")
model = _load("hp_builder.model", ROOT / "builder" / "model.py")
render_mod = _load("hp_builder.render", ROOT / "builder" / "render.py")
analyzer = _load("hapanel_analyzer_b", ROOT / "analyzer.py")
# capabilities reported by a current app (2.26)
CAPS = json.loads((Path(__file__).with_name("capabilities_app.json")).read_text(encoding="utf-8"))


def ent(eid, area=None, device=None, platform="demo", dc=None, category=None, hidden=False, name=None, main=True):
    return {"entity_id": eid, "device_id": device, "area_id": area, "platform": platform, "name": name, "hidden": hidden,
            "disabled": False, "category": category, "device_class": dc, "main": main}


def st(state, **attrs):
    return {"state": state, "attributes": attrs}


def snapshot():
    entities = [
        ent("light.wohnzimmer_decke", device="d1"),
        ent("light.wohnzimmer_stehlampe", area="wohnzimmer"),
        ent("climate.wohnzimmer", area="wohnzimmer"),
        ent("binary_sensor.wohnzimmer_fenster", area="wohnzimmer", dc="window"),
        ent("sensor.wohnzimmer_temperatur", area="wohnzimmer", dc="temperature"),
        ent("sensor.wohnzimmer_co2", area="wohnzimmer", dc="carbon_dioxide"),
        ent("switch.wohnzimmer_steckdose", area="wohnzimmer"),
        ent("switch.wohnzimmer_kindersicherung", area="wohnzimmer", category="config"),
        ent("sensor.wohnzimmer_batterie", area="wohnzimmer", dc="battery", category="diagnostic"),
        ent("cover.wohnzimmer_rollo", area="wohnzimmer"),
        ent("media_player.wohnzimmer_homepod", area="wohnzimmer"),
        ent("scene.wohnzimmer_abend", area="wohnzimmer"),
        ent("light.bad_spiegel", area="badezimmer"),
        ent("sensor.bad_feuchte", area="badezimmer", dc="humidity"),
        ent("light.garten_lichterkette", area="garten"),
        ent("lock.haustuer", area="flur"),
        ent("binary_sensor.flur_haustuer", area="flur", dc="door"),
        ent("binary_sensor.flur_rauchmelder", area="flur", dc="smoke"),
        ent("camera.eingang", area="flur"),
        ent("light.versteckt", area="versteckt"),
        ent("scene.gute_nacht"),
        ent("person.christoph"),
        ent("weather.forecast_home"),
        ent("sensor.u_alt_mariendorf", platform="berlin_transport"),
        ent("sensor.rotkopfweg", platform="berlin_transport"),
        ent("update.something", area="wohnzimmer"),
        ent("switch.tv_bluetooth", device="tv", main=False),
        ent("switch.tv_mute", device="tv", main=False),
        ent("media_player.tv", device="tv"),
        ent("switch.plug_relay", device="plug", main=False),
        ent("switch.plug_led", device="plug", main=False),
        ent("sensor.plug_power", device="plug", dc="power"),
        ent("light.display_screen", area="wohnzimmer", platform="hapanel"),
    ]
    states = {e["entity_id"]: st("off") for e in entities}
    states.update({
        "light.wohnzimmer_decke": st("on", friendly_name="Decke", supported_color_modes=["brightness"]),
        "light.wohnzimmer_stehlampe": st("off", friendly_name="Stehlampe", supported_color_modes=["onoff"]),
        "climate.wohnzimmer": st("heat", hvac_action="heating", friendly_name="Heizung"),
        "binary_sensor.wohnzimmer_fenster": st("on", device_class="window"),
        "sensor.wohnzimmer_temperatur": st("21.5", device_class="temperature", unit_of_measurement="°C"),
        "sensor.wohnzimmer_co2": st("1500", device_class="carbon_dioxide"),
        "sensor.wohnzimmer_batterie": st("15", device_class="battery"),
        "sensor.bad_feuchte": st("75", device_class="humidity"),
        "media_player.wohnzimmer_homepod": st("unavailable"),
    })
    return {
        "lang": "de",
        "floors": [{"floor_id": "eg", "name": "Wohnung", "icon": "mdi:home", "level": 0}],
        "areas": [
            {"area_id": "wohnzimmer", "name": "Wohnzimmer", "icon": "mdi:sofa", "floor_id": "eg"},
            {"area_id": "badezimmer", "name": "Badezimmer", "icon": None, "floor_id": "eg"},
            {"area_id": "flur", "name": "Flur", "icon": None, "floor_id": "eg"},
            {"area_id": "garten", "name": "Garten", "icon": None, "floor_id": None},
            {"area_id": "versteckt", "name": "versteckt", "icon": None, "floor_id": None},
            {"area_id": "leer", "name": "Leer", "icon": None, "floor_id": "eg"},
        ],
        "devices": {"d1": {"name": "Decke", "area_id": "wohnzimmer"}, "tv": {"name": "TV", "area_id": "wohnzimmer"},
                "plug": {"name": "Steckdose", "area_id": "wohnzimmer"}},
        "entities": entities,
        "states": states,
        "resources": ["mushroom", "bubble", "berlin_transport"],
    }


def settings(**kw):
    return settings_mod.normalize({"hidden_areas": ["versteckt"], **kw})


def test_settings_normalize():
    s = settings_mod.normalize({"url_path": "Bad Path", "tiles": "x", "hidden_text": "Akku, Test", "rooms": "bubble"})
    assert s["url_path"] == "hapanel-home" and s["tiles"] == "standard" and s["rooms"] == "bubble"
    assert s["hidden_text"] == ["akku", "test"]


def test_model_rooms_floors_and_order():
    h = model.build(snapshot(), settings())
    assert [f.name for f in h.floors] == ["Wohnung", "Draußen"]
    assert [r.area_id for r in h.floors[0].rooms] == ["wohnzimmer", "badezimmer", "flur"]  # leer has no content
    assert "versteckt" not in h.rooms
    wz = h.rooms["wohnzimmer"]
    assert wz.groups["light"] == ["light.wohnzimmer_decke", "light.wohnzimmer_stehlampe"]  # device area counts
    assert "switch.wohnzimmer_kindersicherung" not in wz.groups["switch"]  # config entity
    # settings switches of a TV are left out, a socket with power measurement keeps its switches
    assert "switch.tv_mute" not in wz.groups["switch"] and "switch.plug_relay" in wz.groups["switch"]
    assert "light.display_screen" not in wz.groups["light"]  # own display entities
    assert wz.readings == {"temperature": "sensor.wohnzimmer_temperatur", "carbon_dioxide": "sensor.wohnzimmer_co2"}
    assert wz.can_window_heating and wz.can_ventilate
    assert h.scenes == ["scene.gute_nacht"] and h.persons == ["person.christoph"] and h.weather == "weather.forecast_home"
    assert h.transport_platform == "berlin_transport" and len(h.transport) == 2
    assert "sensor.wohnzimmer_batterie" in h.batteries
    assert h.openings == ["binary_sensor.flur_haustuer", "binary_sensor.wohnzimmer_fenster"]


def test_hidden_text_and_platform():
    h = model.build(snapshot(), settings(hidden_text=["stehlampe"], hidden_platforms=["berlin_transport"]))
    assert h.rooms["wohnzimmer"].groups["light"] == ["light.wohnzimmer_decke"]
    assert h.transport == []


def test_rules():
    snap = snapshot()
    s = snap["states"]
    h = model.build(snap, settings())
    wz = h.rooms["wohnzimmer"]
    assert model.window_heating(s, wz.windows, wz.climates)
    assert not model.ventilate(s, wz.air, wz.windows)  # window already open
    bad = h.rooms["badezimmer"]
    assert model.ventilate(s, bad.air, bad.windows)  # humidity 75 %
    s["binary_sensor.wohnzimmer_fenster"] = st("off", device_class="window")
    assert model.ventilate(s, wz.air, wz.windows)  # CO2 1500
    assert not model.window_heating(s, wz.windows, wz.climates)
    items = model.maintenance_items(s, h)
    assert "sensor.wohnzimmer_batterie" in items and "media_player.wohnzimmer_homepod" in items


def _cards(cfg):
    out = []

    def walk(c):
        if isinstance(c, dict):
            if "type" in c and isinstance(c["type"], str) and c["type"] not in ("grid", "sections"):
                out.append(c["type"])
            for v in c.values():
                walk(v)
        elif isinstance(c, list):
            for v in c:
                walk(v)
    walk(cfg)
    return out


@pytest.mark.parametrize("tiles,rooms", [("standard", "subview"), ("mushroom", "subview"), ("bubble", "bubble"),
                                         ("standard", "bubble"), ("mushroom", "bubble")])
def test_render_styles(tiles, rooms):
    snap = snapshot()
    s = settings(tiles=tiles, rooms=rooms)
    h = model.build(snap, s)
    cfg = render_mod.render(h, s, snap["states"])
    paths = [v["path"] for v in cfg["views"]]
    assert paths[:2] == ["home", "security"]
    if rooms == "subview":
        assert paths[2:] == ["wohnzimmer", "badezimmer", "flur", "garten"]
        assert all(v.get("subview") for v in cfg["views"][2:])
    else:
        assert len(paths) == 2
        popups = cfg["views"][0]["sections"][-1]["cards"]
        assert [p["hash"] for p in popups] == ["#wohnzimmer", "#badezimmer", "#flur", "#garten"]
    types = _cards(cfg)
    assert "custom:berlin-transport-card" in types
    if tiles == "mushroom":
        assert "custom:mushroom-light-card" in types and "custom:mushroom-chips-card" in types
    if tiles == "bubble":
        assert "custom:bubble-card" in types
    json.dumps(cfg)  # serialisable


def test_render_without_custom_cards_falls_back():
    snap = snapshot()
    snap["resources"] = []
    s = settings(tiles="mushroom", rooms="bubble")
    cfg = render_mod.render(model.build(snap, s), s, snap["states"])
    types = _cards(cfg)
    assert not any(t.startswith("custom:") for t in types)
    assert "entities" in types  # transport as entities card


def test_render_derived_only_when_present():
    snap = snapshot()
    s = settings()
    cfg = render_mod.render(model.build(snap, s), s, snap["states"], derived=set())
    text = json.dumps(cfg)
    assert "hapanel_" not in text
    cfg = render_mod.render(model.build(snap, s), s, snap["states"], derived=None)
    text = json.dumps(cfg)
    assert model.window_heating_id("wohnzimmer") in text and model.LIGHTS_ON in text


@pytest.mark.parametrize("tiles,rooms", [("standard", "subview"), ("mushroom", "subview"), ("bubble", "bubble")])
def test_render_passes_analyzer(tiles, rooms):
    """Everything the builder writes must be renderable by the app (no findings with a removal target)."""
    snap = snapshot()
    s = settings(tiles=tiles, rooms=rooms)
    cfg = render_mod.render(model.build(snap, s), s, snap["states"])
    tree = analyzer.analyze(cfg, s["url_path"], CAPS, lang="en")
    flat = analyzer._flatten(tree["tree"])
    bad = [f for f in flat if f.get("level") != "ok"]
    assert tree["summary"]["cards_by_level"]["ok"] == tree["summary"]["cards"]
    assert not bad, json.dumps(bad, ensure_ascii=False, indent=1)[:3000]
