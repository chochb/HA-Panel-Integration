"""ESP displays (3.2.0): dashboard -> tile layout, tap -> service call."""

from types import SimpleNamespace

from custom_components.hapanel.esp_display import action_call, clean_override, translate


def _state(**attrs):
    return SimpleNamespace(attributes=attrs)


STATES = {
    "light.decke": _state(friendly_name="Decke", supported_color_modes=["brightness"]),
    "light.flur": _state(friendly_name="Flur", supported_color_modes=["onoff"]),
    "sensor.temp": _state(friendly_name="Temperatur", unit_of_measurement="°C"),
    "switch.tv": _state(friendly_name="TV"),
    "scene.kino": _state(friendly_name="Kino"),
}


def test_sections_view_becomes_page_with_placed_tiles():
    config = {"views": [{"title": "Wohnzimmer", "sections": [{"cards": [
        {"type": "heading", "heading": "Licht"},
        {"type": "tile", "entity": "light.decke"},
        {"type": "tile", "entity": "light.flur", "name": "Gang"},
        {"type": "entities", "entities": ["sensor.temp", {"entity": "switch.tv", "name": "Fernseher"}]},
        {"type": "markdown", "content": "hi"},
        {"type": "custom:mushroom-entity-card", "entity": "scene.kino"},
    ]}]}]}
    result = translate(config, STATES, (3, 3))
    page = result.layout["pages"][0]
    assert page["title"] == "Wohnzimmer"
    tiles = page["tiles"]
    assert tiles[0] == {"k": "heading", "n": "Licht", "c": 0, "r": 0, "w": 3, "h": 1}
    assert tiles[1] == {"e": "light.decke", "k": "light", "n": "Decke", "c": 0, "r": 1, "w": 2, "h": 1}
    assert tiles[2]["n"] == "Gang" and tiles[2]["w"] == 1  # on/off light: no slider, one cell
    assert [t["k"] for t in tiles[3:]] == ["sensor", "switch", "scene"]
    assert tiles[4]["n"] == "Fernseher"
    assert result.entities == {"light.decke", "light.flur", "sensor.temp", "switch.tv", "scene.kino"}
    assert [(s.card, s.reason) for s in result.skipped] == [("markdown", "unsupported")]


def test_full_page_continues_on_next_page_and_id_is_stable():
    cards = [{"type": "tile", "entity": "switch.tv"} for _ in range(11)]
    config = {"views": [{"title": "Viel", "cards": cards}]}
    first = translate(config, STATES, (3, 3))
    assert [len(p["tiles"]) for p in first.layout["pages"]] == [9, 2]
    assert all(p["title"] == "Viel" for p in first.layout["pages"])
    assert translate(config, STATES, (3, 3)).layout["id"] == first.layout["id"]


def test_strategy_view_and_page_limit_are_reported():
    config = {"views": [{"strategy": {"type": "x"}, "title": "Auto"}]
              + [{"title": f"V{i}", "cards": [{"type": "tile", "entity": "switch.tv"}]} for i in range(9)]}
    result = translate(config, STATES, (3, 3))
    assert len(result.layout["pages"]) == 8
    reasons = [s.reason for s in result.skipped]
    assert reasons[0] == "strategy_view" and reasons[-1] == "too_many_pages"


def test_action_call_fits_entity():
    assert action_call("light.decke", "toggle", "0") == ("light", "toggle", {"entity_id": "light.decke"})
    assert action_call("light.decke", "brightness", "180.0") == (
        "light", "turn_on", {"entity_id": "light.decke", "brightness": 180})
    assert action_call("light.decke", "brightness", "0") == ("light", "turn_off", {"entity_id": "light.decke"})
    assert action_call("scene.kino", "activate", 0) == ("scene", "turn_on", {"entity_id": "scene.kino"})
    assert action_call("button.klingel", "activate", 0) == ("button", "press", {"entity_id": "button.klingel"})
    assert action_call("sensor.temp", "toggle", 0) is None  # a sensor is never switched
    assert action_call("lock.tuer", "toggle", 0) is None


def test_overrides_hide_widen_rename_without_touching_the_dashboard():
    config = {"views": [{"title": "Wohnzimmer", "cards": [
        {"type": "tile", "entity": "light.decke"},
        {"type": "tile", "entity": "switch.tv"},
        {"type": "tile", "entity": "sensor.temp"},
    ]}]}
    overrides = {"light.decke": {"hide": True}, "switch.tv": {"w": 3, "n": "Fernseher"}}
    result = translate(config, STATES, (3, 3), overrides=overrides)
    tiles = result.layout["pages"][0]["tiles"]
    assert [t["e"] for t in tiles] == ["switch.tv", "sensor.temp"]
    assert tiles[0]["w"] == 3 and tiles[0]["n"] == "Fernseher"
    assert result.hidden == [{"e": "light.decke", "n": "Decke", "view": "Wohnzimmer"}]
    assert "light.decke" not in result.entities  # a hidden tile cannot be switched from the display
    assert translate(config, STATES, (3, 3), overrides={"switch.tv": {"w": 9}}).layout["pages"][0]["tiles"][1]["w"] == 3


def test_clean_override_keeps_only_known_values():
    assert clean_override({"hide": True, "w": 2, "n": "  TV ", "x": 1}) == {"hide": True, "w": 2, "n": "TV"}
    assert clean_override({"hide": False, "w": 0, "n": ""}) is None
    assert clean_override({"w": True}) is None
    assert clean_override(None) is None
