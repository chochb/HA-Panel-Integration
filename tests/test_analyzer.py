"""Tests für den Analyzer (ohne Home Assistant lauffähig)."""

import copy
import importlib.util
import json
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "analyzer", Path(__file__).parents[1] / "custom_components" / "hapanel" / "analyzer.py"
)
analyzer = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(analyzer)



# Fähigkeiten einer App (Stand der früher gebündelten capabilities.json); seit 0.19.0 meldet sie das Display selbst
CAPS = json.loads(Path(__file__).with_name("capabilities.json").read_text(encoding="utf-8"))


def analyze_de(*args, **kwargs):
    """Die Erwartungen unten prüfen deutsche Texte; ohne Angabe gelten die Test-Fähigkeiten."""
    if len(args) < 3 and "caps" not in kwargs:
        kwargs["caps"] = copy.deepcopy(CAPS)
    return analyzer.analyze(*args, lang="de", **kwargs)


CONFIG = {
    "kiosk_mode": {"hide_sidebar": True},
    "views": [
        {
            "title": "Start",
            "type": "sections",
            "background": {"opacity": 33},
            "badges": [
                {"type": "entity", "entity": "light.a", "color": "red"},
                {"type": "shortcut", "tap_action": {"action": "navigate", "navigation_path": "/profile"}},
                {"type": "mushroom-chip"},
            ],
            "sections": [
                {
                    "type": "grid",
                    "column_span": 2,
                    "cards": [
                        {
                            "type": "tile",
                            "entity": "light.a",
                            "icon": "ios:lamp",
                            "color": "amber",
                            "grid_options": {"columns": 6, "rows": 1, "min_rows": 1},
                            "features": [{"type": "light-brightness"}, {"type": "bar-gauge"}],
                            "tap_action": {"action": "url", "url_path": "https://x"},
                            "visibility": [{"condition": "location", "locations": ["home"]}],
                        },
                        {"type": "entities", "entities": ["light.a"]},
                        {"type": "thermostat", "entity": "climate.x", "show_current_as_primary": True},
                        {
                            "type": "custom:bubble-card",
                            "card_type": "button",
                            "name": "Radio",
                            "tap_action": {"action": "navigate", "navigation_path": "#radio"},
                            "sub_button": {"main": [{"entity": "button.b", "hide_when_parent_unavailable": False}], "bottom": []},
                        },
                        {
                            "type": "custom:bubble-card",
                            "card_type": "pop-up",
                            "hash": "#radio",
                            "popup_mode": "adaptive-dialog",
                            "cards": [{"type": "picture", "image": {"media_content_id": "media-source://x", "metadata": {"a": 1}}}],
                        },
                        {"type": "clock", "clock_style": "analog", "date_format": ["day-2-digit", "weekday-narrow"]},
                    ],
                }
            ],
        },
        {"title": "Unter", "path": "unter", "subview": True, "cards": [{"type": "markdown", "content": "x", "title": "T"}]},
    ],
}


def _all(tree):
    out = list(tree["findings"])
    for c in tree["children"]:
        out += _all(c)
    return out


def _by_where(res):
    return {f["where"]: f for f in _all(res["tree"])}


def test_summary_and_levels():
    res = analyze_de(CONFIG, "db-test")
    assert res["app_version"] == "0.15"
    assert res["summary"]["level"] == "unsupported"
    assert res["summary"]["cards"] == 8  # 6 im Abschnitt + Bild im Pop-up + Markdown


def test_card_and_option_findings():
    f = _by_where(analyze_de(CONFIG, "db-test"))
    sec = "views[0].sections[0]"
    assert "kiosk_mode" not in f  # ab 3.1.3b3: Option von kiosk-mode, kein Befund
    assert f["views[0].background"]["level"] == "superfluous"
    assert f[f"{sec}.column_span"]["level"] == "unsupported"
    assert f"{sec}.cards[0].color" not in f  # Kachelfarbe seit App 0.11 unterstützt
    assert f[f"{sec}.cards[0].grid_options.min_rows"]["level"] == "superfluous"
    assert f[f"{sec}.cards[0].features[1]"]["level"] == "unsupported"
    # nicht unterstützte Aktion und Bedingung: entfernbar, aber standardmäßig nicht
    assert f[f"{sec}.cards[0].tap_action"]["default"] is False
    assert f[f"{sec}.cards[0].visibility[0]"]["default"] is False
    assert f[f"{sec}.cards[1]"]["level"] == "unsupported"  # entities
    assert f[f"{sec}.cards[1]"]["default"] is True
    assert f[f"{sec}.cards[3].sub_button.bottom"]["level"] == "unsupported"
    assert f[f"{sec}.cards[3].sub_button.main[0].hide_when_parent_unavailable"]["level"] == "unsupported"
    assert f[f"{sec}.cards[4].popup_mode"]["level"] == "superfluous"
    assert f[f"{sec}.cards[4].cards[0].image.metadata"]["level"] == "superfluous"
    assert f[f"{sec}.cards[5].date_format[1]"]["level"] == "partial"
    assert f["views[0].badges[0].color"]["level"] == "unsupported"
    assert f["views[0].badges[1].tap_action"]["level"] == "unsupported"  # /profile verlässt das Dashboard
    assert f["views[0].badges[2]"]["level"] == "unsupported"
    assert f["views[1].cards[0].title"]["level"] == "unsupported"


def test_partial_messages_without_target():
    msgs = [x for x in _all(analyze_de(CONFIG, "db-test")["tree"]) if x["level"] == "partial" and x["target"] is None]
    text = " ".join(m["message"] for m in msgs)
    assert "ios:" in text
    assert "Rundregler" not in text  # Thermostat seit App 0.9 nativ
    assert "Analoguhr" in text
    assert "einspaltig" in text  # Unteransicht ohne Typ = masonry


def test_navigation_targets():
    cfg = {"views": [
        {"type": "sections", "path": "a", "sections": [{"cards": [
            {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "/db-test/b"}},
            {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "/db-test/1"}},
            {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "/db-test/fehlt"}},
            {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "/anderes/b"}},
            {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "#nirgends"}},
        ]}]},
        {"type": "sections", "path": "b"},
    ]}
    f = _by_where(analyze_de(cfg, "db-test"))
    base = "views[0].sections[0].cards"
    assert f"{base}[0].tap_action" not in f
    assert f"{base}[1].tap_action" not in f
    assert f[f"{base}[2].tap_action"]["level"] == "unsupported"
    assert f[f"{base}[3].tap_action"]["level"] == "unsupported"
    assert f[f"{base}[4].tap_action"]["level"] == "unsupported"


def test_m3_popup_hash_is_a_target():
    cfg = {"views": [{"type": "sections", "path": "a", "sections": [{"cards": [
        {"type": "custom:m3-popup-card", "hash": "#Einkaufsliste", "cards": []},
        {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "#Einkaufsliste"}},
    ]}]}]}
    f = _by_where(analyze_de(cfg, "db-test"))
    assert "views[0].sections[0].cards[1].tap_action" not in f


def test_supported_config_is_clean():
    cfg = {"views": [{"type": "sections", "title": "X", "sections": [{"type": "grid", "cards": [
        {"type": "tile", "entity": "light.a", "features": [{"type": "light-brightness"}], "features_position": "inline",
         "grid_options": {"columns": 12, "rows": 1}, "icon_tap_action": {"action": "toggle"},
         "visibility": [{"condition": "or", "conditions": [{"condition": "state", "entity": "light.a", "state": "on"}]}]},
        {"type": "heading", "heading": "H", "heading_style": "subtitle", "icon": "mdi:home"},
    ]}]}]}
    res = analyze_de(cfg, "db")
    assert res["summary"]["level"] == "ok"
    assert res["summary"]["findings"] == 0


def test_apply_removals_default_targets():
    res = analyze_de(CONFIG, "db-test")
    targets = [x["target"] for x in _all(res["tree"]) if x["default"]]
    original = copy.deepcopy(CONFIG)
    cleaned = analyzer.apply_removals(CONFIG, targets)
    assert CONFIG == original  # Original unverändert
    assert cleaned["kiosk_mode"] == {"hide_sidebar": True}  # bleibt (App liest hide_header)
    cards = cleaned["views"][0]["sections"][0]["cards"]
    assert [c["type"] for c in cards] == ["tile", "thermostat", "custom:bubble-card", "custom:bubble-card", "clock"]
    assert "color" in cards[0] and "tap_action" in cards[0]  # Farbe unterstützt, Aktion bleibt (default False)
    assert cards[0]["features"] == [{"type": "light-brightness"}]
    # zweiter Durchlauf: nur noch Befunde ohne Standard-Entfernung
    again = analyze_de(cleaned, "db-test")
    assert not [x for x in _all(again["tree"]) if x["default"]]


def test_invalid_input():
    res = analyze_de({"views": ["x", {"sections": ["y"]}]}, None)
    assert res["summary"]["level"] == "unsupported"
    assert analyze_de(None, None)["summary"]["cards"] == 0


def test_paths_keep_original_view_index():
    res = analyze_de({"views": ["x", {"type": "sections", "kiosk": 1}]}, None)
    f = _by_where(res)
    assert f["views[0]"]["level"] == "unsupported"
    assert "views[1].kiosk" in f


def test_tile_replacement():
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [
        {"type": "entities", "entities": ["light.a", {"entity": "switch.b", "name": "B"}, {"type": "divider"}]},
        {"type": "custom:foo-card", "entity": "sensor.c", "grid_options": {"columns": 6, "rows": 3}},
        {"type": "custom:bar-card", "title": "ohne Entität"},
    ]}]}]}
    res = analyze_de(cfg, "db-x")
    f = {x["where"]: x for x in _all(res["tree"])}
    sec = "views[0].sections[0]"
    stack = f[f"{sec}.cards[0]"]["replacement"]
    assert stack == {"type": "vertical-stack", "cards": [
        {"type": "tile", "entity": "light.a"}, {"type": "tile", "entity": "switch.b", "name": "B"}]}
    assert f[f"{sec}.cards[1]"]["replacement"] == {"type": "tile", "entity": "sensor.c", "grid_options": {"columns": 6}}
    assert "replacement" not in f[f"{sec}.cards[2]"]
    repl = [{"path": f[f"{sec}.cards[1]"]["target"], "card": f[f"{sec}.cards[1]"]["replacement"]}]
    out = analyzer.apply_removals(cfg, [f[f"{sec}.cards[2]"]["target"]], repl)
    cards = out["views"][0]["sections"][0]["cards"]
    assert [c["type"] for c in cards] == ["entities", "tile"]
    assert cfg["views"][0]["sections"][0]["cards"][1]["type"] == "custom:foo-card"  # Original unverändert
    again = analyze_de(out, "db-x")
    assert all(x["where"] != f"{sec}.cards[1]" or x["level"] != "unsupported" for x in _all(again["tree"]))


def test_name_object_supported():
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [
        {"type": "tile", "entity": "light.a", "name": [{"type": "area"}, {"type": "entity"}]},
        {"type": "tile", "entity": "light.b", "name": {"type": "foo"}},
    ]}]}]}
    res = analyze_de(cfg, "x")
    msgs = [f["message"] for c in res["tree"]["children"][0]["children"][0]["children"] for f in c["findings"]]
    assert not any("Namensteil" in m and "area" in m for m in msgs)
    assert any("Namensteil „foo“" in m for m in msgs)


def test_custom_icons_known():
    cfg = {"views": [{"type": "sections", "icon": "ios:washer", "sections": [{"type": "grid", "cards": [
        {"type": "tile", "entity": "light.a", "icon": "ios:lamp-desk"},
        {"type": "tile", "entity": "light.b", "icon": "mdi:lamp"},
        {"type": "custom:mushroom-template-card", "icon": "{{ 'ios:x' }}"},
    ]}]}]}
    assert analyzer.custom_icons(cfg) == {"ios:washer", "ios:lamp-desk"}
    def msgs(res):
        out = []
        def walk(n):
            out.extend(f["message"] for f in n["findings"])
            for c in n["children"]:
                walk(c)
        walk(res["tree"])
        return " ".join(out)
    assert "ios:lamp-desk" in msgs(analyze_de(cfg, "x"))
    known = msgs(analyze_de(cfg, "x", known_icons={"ios:lamp-desk"}))
    assert "ios:lamp-desk" not in known and "ios:washer" in known


def test_conditional_card():
    caps = copy.deepcopy(CAPS)
    caps = copy.deepcopy(caps)
    caps["cards"]["conditional"] = {"keys": ["conditions", "card"]}
    caps["conditions"][""] = ["entity", "entity_id", "state", "state_not"]
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [{
        "type": "conditional",
        "conditions": [{"entity": "light.a", "state": "on"}, {"condition": "state", "entity": "light.b", "state": "off"}],
        "card": {"type": "unbekannt"},
    }]}]}]}
    res = analyze_de(cfg, "x", caps)
    findings = analyzer._flatten(res["tree"])
    wheres = [f["where"] for f in findings]
    assert any("cards[0].card" in w for w in wheres), wheres  # innere Karte wird geprüft
    assert not any("altes Format" in f["message"] or "alten Format" in f["message"] for f in findings)
    # ohne Unterstützung des alten Formats (ältere App) bleibt der Hinweis
    del caps["conditions"][""]
    res = analyze_de(cfg, "x", caps)
    assert any("alten Format" in f["message"] for f in analyzer._flatten(res["tree"]))


def test_languages_and_stable_keys():
    """Gleiche Befunde in jeder Sprache, Kennung (für Ignorieren) sprachunabhängig; unbekannte Sprache -> Englisch."""
    de = analyzer._flatten(analyze_de(CONFIG, "db-test")["tree"])
    en = analyzer._flatten(analyzer.analyze(CONFIG, "db-test", CAPS, lang="en")["tree"])
    xx = analyzer._flatten(analyzer.analyze(CONFIG, "db-test", CAPS, lang="xx-YY")["tree"])
    assert [f["key"] for f in de] == [f["key"] for f in en] == [f["key"] for f in xx]
    assert [f["message"] for f in en] == [f["message"] for f in xx]
    assert any(a["message"] != b["message"] for a, b in zip(de, en))
    assert all("„" not in f["message"] for f in en)
    # Kennung bis 0.5 (Ort + deutscher Text) bleibt ableitbar
    assert all(analyzer.legacy_key(f) == f"{f['where']}|{f['message']}" for f in de)


def test_spec_messages_by_language():
    caps = copy.deepcopy(CAPS)
    cfg = {"views": [{"type": "masonry", "cards": []}]}
    msg = lambda lang: [f["message"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", caps, lang=lang)["tree"])]
    assert any("einspaltig" in m for m in msg("de"))
    assert any("single column" in m for m in msg("en"))


def test_key_independent_of_spec_texts():
    """Texte aus der Fähigkeitsliste (alte App: deutsch, neue: Sprachobjekt) ändern die Kennung nicht."""
    caps = copy.deepcopy(CAPS)
    cfg = {"views": [{"type": "masonry", "cards": []}]}
    k1 = [f["key"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", caps)["tree"])]
    old = copy.deepcopy(caps)
    old["view"]["values"]["type"]["message"] = old["view"]["values"]["type"]["message"]["de"]
    k2 = [f["key"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", old)["tree"])]
    assert k1 == k2


def test_theme_findings():
    """Theme-Abschnitt: Muster aus den Fähigkeiten, nicht lesbare Werte, ungelesene Variablen."""
    caps = copy.deepcopy(CAPS)
    caps["theme"] = {
        "unsupported": {"card-mod-*": {"en": "no css", "de": "kein CSS"}},
        "partial": {"*box-shadow*": {"en": "no shadow", "de": "kein Schatten"}},
    }
    theme = {"effective": "Glas", "dark": False, "check": {
        "keys": ["card-mod-card", "card-mod-root", "ha-card-box-shadow", "primary-color", "foo-color", "lovelace-background"],
        "used": ["primary-color", "lovelace-background", "ha-card-box-shadow"],
        "unparsed": {"lovelace-background": "radial-gradient(red, blue)"},
    }}
    res = analyzer.analyze({"views": []}, "x", caps, None, "de", theme)
    node = [c for c in res["tree"]["children"] if c["kind"] == "theme"][0]
    msgs = {f["level"]: f["message"] for f in node["findings"]}
    assert node["label"] == "Theme · Glas (hell)"
    assert "card-mod-card, card-mod-root: kein CSS" == msgs["unsupported"]
    assert any("radial-gradient" in f["message"] for f in node["findings"])
    assert "foo-color" in msgs["superfluous"] and "primary-color" not in msgs["superfluous"]
    # Muster ohne Text: vollständig umgesetzt – schützt vor dem allgemeineren Muster, ohne Meldung
    caps["theme"]["partial"] = {"ha-card-box-shadow": None, "*box-shadow*": {"en": "no shadow", "de": "kein Schatten"}}
    theme["check"]["keys"].append("bubble-box-shadow")
    res = analyzer.analyze({"views": []}, "x", caps, None, "de", theme)
    node = [c for c in res["tree"]["children"] if c["kind"] == "theme"][0]
    partial = [f["message"] for f in node["findings"] if f["level"] == "partial" and "kein Schatten" in f["message"]]
    assert partial == ["bubble-box-shadow: kein Schatten"]
    # Platzhalter-Muster treffen gelesene Variablen nicht (ha-card-box-shadow ist in used)
    caps["theme"]["partial"] = {"*box-shadow*": {"en": "no shadow", "de": "kein Schatten"}}
    res = analyzer.analyze({"views": []}, "x", caps, None, "de", theme)
    node = [c for c in res["tree"]["children"] if c["kind"] == "theme"][0]
    assert [f["message"] for f in node["findings"] if "kein Schatten" in f["message"]] == ["bubble-box-shadow: kein Schatten"]
    # genau benannte „teilweise“-Einträge gelten auch ohne Eintrag in known_vars (card-mod liest direkt aus dem Theme)
    caps["theme"] = {"unsupported": {"card-mod-*": {"en": "no css", "de": "kein CSS"}},
                     "partial": {"card-mod-card": {"en": "partly", "de": "teilweise"}}}
    res = analyzer.analyze({"views": []}, "x", caps, None, "de", {**theme, "known_vars": {"primary-color"}})
    node = [c for c in res["tree"]["children"] if c["kind"] == "theme"][0]
    found = [(f["level"], f["message"]) for f in node["findings"]]
    assert ("partial", "card-mod-card: teilweise") in found and ("unsupported", "card-mod-root: kein CSS") in found
    # "level": "hint" stuft „teilweise“ zum Hinweis herab
    caps["theme"]["partial"] = {"card-mod-card": {"en": "partly", "de": "teilweise", "level": "hint"}}
    res = analyzer.analyze({"views": []}, "x", caps, None, "de", {**theme, "known_vars": {"primary-color"}})
    node = [c for c in res["tree"]["children"] if c["kind"] == "theme"][0]
    assert ("superfluous", "card-mod-card: teilweise") in [(f["level"], f["message"]) for f in node["findings"]]
    # ohne Theme-Stand kein Abschnitt
    assert not [c for c in analyzer.analyze({"views": []}, "x", caps, None, "de")["tree"]["children"] if c["kind"] == "theme"]


def test_heading_badges():
    """Badges in heading-Karten werden gegen die Typen aus der Karten-Spezifikation (``badges``) geprüft."""
    caps = copy.deepcopy(CAPS)
    caps["cards"]["heading"] = {
        "keys": ["heading", "badges", "entities"],
        "badges": {
            "keys": ["badges", "entities"],
            "types": {"entity": {"keys": ["entity", "color"]}, "button": {"keys": ["icon", "text", "tap_action"]}},
        },
    }
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [{
        "type": "heading",
        "heading": "H",
        "badges": [
            {"type": "button", "icon": "mdi:x", "text": "A", "tap_action": {"action": "toggle"}, "visibility": []},
            {"type": "button", "icon": "mdi:x", "foo": 1},
            {"entity": "light.a", "color": "red"},
            {"type": "custom:x"},
        ],
        "entities": ["light.b"],
    }]}]}]}
    f = _by_where(analyze_de(cfg, "x", caps))
    card = "views[0].sections[0].cards[0]"
    assert f"{card}.badges[0]" not in f and not any(w.startswith(f"{card}.badges[0].") for w in f)
    assert f[f"{card}.badges[1].foo"]["level"] == "unsupported"
    assert not any(w.startswith(f"{card}.badges[2]") for w in f)  # Typ entity als Standard
    assert f[f"{card}.badges[3]"]["level"] == "unsupported"
    assert not any(w.startswith(f"{card}.entities") for w in f)  # Altform, Zeichenkette = entity
    # ältere App ohne Badge-Spezifikation: Schlüssel badges geht nicht
    del caps["cards"]["heading"]["badges"]
    caps["cards"]["heading"]["keys"] = ["heading"]
    f = _by_where(analyze_de(cfg, "x", caps))
    assert f[f"{card}.badges"]["level"] == "unsupported"


def test_bubble_sub_button_areas_and_groups():
    """Bereiche und Gruppen der bubble-Unterknöpfe nach der Meldung der App (areas, group_keys)."""
    caps = copy.deepcopy(CAPS)
    caps["bubble"]["sub_button"] = {"keys": ["entity", "icon", "sub_button_type"], "areas": ["main", "bottom"],
                                    "group_keys": ["group", "name", "justify_content"]}
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [{
        "type": "custom:bubble-card", "card_type": "button", "entity": "light.a",
        "sub_button": {
            "main": [{"entity": "button.b"}],
            "bottom": [{"group": [{"entity": "select.s", "sub_button_type": "select"}, {"entity": "x.y", "foo": 1}],
                        "justify_content": "flex-end", "bar": 2}],
            "top": [],
        },
    }]}]}]}
    f = _by_where(analyze_de(cfg, "x", caps))
    c = "views[0].sections[0].cards[0].sub_button"
    assert f"{c}.bottom" not in f
    assert f[f"{c}.top"]["level"] == "unsupported"
    assert f[f"{c}.bottom[0].bar"]["level"] == "unsupported"
    assert f[f"{c}.bottom[0].group[1].foo"]["level"] == "unsupported"
    assert f"{c}.bottom[0].group[0].sub_button_type" not in f


def test_theme_unused_only_known_vars():
    """Nicht gelesene Theme-Variablen werden nur gemeldet, wenn HA sie selbst auswertet (known_vars)."""
    caps = copy.deepcopy(CAPS)
    caps["theme"] = {"unsupported": {}, "partial": {}, "ignored": []}
    info = {"effective": "T", "dark": True, "check": {"keys": ["a-color", "theme-intern", "b-color"], "used": ["b-color"], "unparsed": {}}}
    cfg = {"views": [{"type": "sections", "sections": []}]}
    flat = analyzer._flatten(analyze_de(cfg, "x", caps, theme=info)["tree"])
    msg = [f["message"] for f in flat if f["where"] == "theme"]
    assert any("theme-intern" in m and "a-color" in m for m in msg)
    flat = analyzer._flatten(analyze_de(cfg, "x", caps, theme={**info, "known_vars": {"a-color", "b-color"}})["tree"])
    msg = [f["message"] for f in flat if f["where"] == "theme"]
    assert any("a-color" in m for m in msg) and not any("theme-intern" in m for m in msg)
    caps["theme"]["partial"] = {"*-filter": {"en": "x", "de": "x"}}
    info2 = {**info, "check": {"keys": ["ha-x-filter", "intern-filter"], "used": [], "unparsed": {}}, "known_vars": {"ha-x-filter"}}
    msg = [f["message"] for f in analyzer._flatten(analyze_de(cfg, "x", caps, theme=info2)["tree"]) if f["where"] == "theme"]
    assert any("ha-x-filter" in m for m in msg) and not any("intern-filter" in m for m in msg)


def test_template_icons():
    """Symbole aus Vorlagen: alle Zweige, keine mdi:, keine Uhrzeiten oder Adressen."""
    template_icons = analyzer.template_icons

    cfg = {"views": [{"cards": [
        {"type": "custom:mushroom-template-card",
         "icon": "{% if is_state('binary_sensor.tuer', 'on') %}ios:door-open{% else %}ios:door{% endif %}"},
        {"type": "custom:mushroom-template-card", "icon": "{{ 'phu:ikea-lamp' if now().strftime('%H:%M') > '08:00' else 'mdi:lamp' }}"},
        {"type": "tile", "icon": "ios:fest", "name": "{{ 'x:y' }}"},
    ]}]}
    assert template_icons(cfg) == {"ios:door-open", "ios:door", "phu:ikea-lamp"}


def test_findings_markdown_positions():
    """Gleich benannte Elemente bekommen ihre Lage, einmalige nicht (braucht HA: läuft nur im Container-Test, nicht in GitHub)."""
    import pytest

    pytest.importorskip("homeassistant")
    from custom_components.hapanel.issues import findings_markdown

    def entry(label, path):
        return {"node": {"label": label, "level": "partial", "path": path}, "findings": [{"message": "m"}]}

    cfg = {"views": [{"title": "Arbeitszimmer"}, {"path": "klima"}]}
    md = findings_markdown([entry("Licht", ["views", 0, "sections", 0, "cards", 1]),
                            entry("Licht", ["views", 1, "sections", 0, "cards", 3]),
                            entry("Uhr", ["views", 0, "sections", 0, "cards", 0])], "de", cfg)
    assert "**Arbeitszimmer, Nr. 2: Licht**" in md and "**klima, Nr. 4: Licht**" in md and "**Uhr**" in md  # ab 0.25.0 Lage vorn


STYLE = json.loads((Path(__file__).parents[2] / "hapanel" / "app" / "src" / "main" / "assets" / "style-standard.json").read_text(encoding="utf-8")) \
    if (Path(__file__).parents[2] / "hapanel" / "app" / "src" / "main" / "assets" / "style-standard.json").exists() else {
    "properties": ["--*", "background", "background-color", "color", "border", "border-radius", "opacity", "box-shadow",
                   "font-size", "font-weight", "backdrop-filter", "content", "animation", "animation-name"],
    "selectors": {"card_mod": {"ha-card": "", ":host": "", "ha-state-icon": "", "ha-card::before": "", "mushroom-shape-icon": ""},
                  "bubble": {".bubble-button-card-container": "", ".bubble-name": "", ".bubble-icon": "", ".bubble-pop-up": "",
                             ".bubble-sub-button-N": ""}},
    "templates": {"jinja": "", "js-einfach": ""},
    "patterns": {"popup-top": ""},
}


def _style_findings(card, with_style=True):
    caps = copy.deepcopy(CAPS)
    if with_style:
        caps["style"] = STYLE
    caps["bubble"]["button"]["keys"].append("styles")
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [card]}]}]}
    res = analyzer.analyze(cfg, "x", caps, lang="de")
    return [f["message"] for f in analyzer._flatten(res["tree"])]


def test_style_standard_card_mod():
    """Mit Stil-Standard: card_mod innerhalb → kein Befund (auch kein allgemeiner „teilweise“-Text); außerhalb → Befund mit Einträgen."""
    inside = {"type": "markdown", "content": "x", "card_mod": {"style": "ha-card { background: red; border-radius: 4px; opacity: 0.5 }"}}
    msgs = _style_findings(inside)
    assert not any("Stil" in m or "card_mod" in m for m in msgs), msgs
    out = {"type": "markdown", "content": "x", "card_mod": {"style": "ha-card { padding: 4px; color: red } .title { margin: 0 }"}}
    msgs = _style_findings(out)
    hit = [m for m in msgs if "außerhalb des Stil-Standards" in m]
    assert hit and "padding" in hit[0] and ".title" in hit[0] and "margin" in hit[0] and "color" not in hit[0], msgs
    nested = {"type": "markdown", "content": "x", "card_mod": {"style": {"ha-markdown$": "h1 { color: red }"}}}
    assert any("verschachtelten" in m for m in _style_findings(nested))
    # ohne Stil-Standard (ältere App): weiter der allgemeine Text der Fähigkeiten
    assert any("Hintergrundfarbe" in m for m in _style_findings(out, with_style=False))



def test_style_standard_uix():
    """Int#45: „uix“ (UIX, Nachfolger von card-mod) wird wie card_mod geprüft, kein „unbekannter Schlüssel“ (App ab 3.3.1)."""
    global STYLE
    old_app = {k: v for k, v in STYLE.items() if k != "uix"}
    saved, STYLE = STYLE, {**old_app, "card_mod_all": True}
    try:
        assert any("„uix“" in m for m in _style_findings({"type": "markdown", "content": "x", "uix": {"style": "ha-card { color: red }"}}))
        STYLE = {**STYLE, "uix": True}
        _test_uix_supported()
    finally:
        STYLE = saved


def _test_uix_supported():
    inside = {"type": "markdown", "content": "x", "uix": {"style": "ha-card { background: red; border-radius: 4px }"}}
    msgs = _style_findings(inside)
    assert not any("uix" in m or "Stil" in m for m in msgs), msgs
    out = {"type": "markdown", "content": "x", "uix": {"style": "ha-card { padding: 4px }"}}
    hit = [m for m in _style_findings(out) if "außerhalb des Stil-Standards" in m]
    assert hit and "padding" in hit[0], hit

stylecheck = analyzer.stylecheck


def test_style_standard_keyframes():
    """Int#40: @keyframes-Schritte sind keine Selektoren, ihre Eigenschaften (transform …) werden nicht gemeldet."""
    css = ("{% if is_state('switch.x', 'on') %}@keyframes hp-lade { 0% { opacity: 1; transform: scale(1); } "
           "50% { opacity: 0.55; transform: scale(1.06); } 100% { opacity: 1; transform: scale(1); } }\n"
           "mushroom-shape-icon { animation: hp-lade 3s ease-in-out infinite; }{% endif %}")
    card = {"type": "custom:mushroom-template-card", "primary": "x", "card_mod": {"style": css}}
    found = stylecheck.analyze(css)
    assert found["sel"] == {"mushroom-shape-icon"} and found["prop"] == {"animation"}, found
    assert stylecheck.outside(STYLE, "card_mod", card["card_mod"]) == {"prop": [], "sel": [], "tpl": [], "nested": []}
    # @media wird ebenso übersprungen, Regeln daneben bleiben
    assert stylecheck.analyze("@media (max-width: 600px) { ha-card { padding: 0 } } ha-card { color: red }")["prop"] == {"color"}


def test_style_standard_bubble_js():
    simple = {"type": "custom:bubble-card", "card_type": "button", "name": "a",
              "styles": ".bubble-name { color: ${state === 'on' ? 'red' : 'blue'} !important; }"}
    assert not any("Stil" in m for m in _style_findings(simple))
    complex_ = {"type": "custom:bubble-card", "card_type": "button", "name": "a",
                "styles": ".bubble-name { color: ${hass.states['x'].state.includes('a') ? 'red' : 'blue'}; } .bubble-sub-button-1 { display: none }"}
    hit = [m for m in _style_findings(complex_) if "außerhalb" in m]
    assert hit and "js-komplex" in hit[0] and "display" in hit[0] and ".bubble-sub-button-1" not in hit[0], hit


def test_style_standard_popup_top_pattern():
    """Muster „Pop-up von oben“: top/bottom/transform und die Rundung des Hintergrunds gehören zum Muster."""
    caps = copy.deepcopy(CAPS)
    caps["style"] = STYLE
    caps["bubble"]["pop-up"]["keys"].append("styles")
    styles = (".bubble-pop-up:not(.editor) { top: 0 !important; bottom: auto !important; border-radius: 0 0 32px 32px !important; }\n"
              ".bubble-pop-up:not(.editor) .bubble-pop-up-background { border-radius: 0 0 32px 32px !important; }\n"
              ".bubble-pop-up.is-popup-closed:not(.editor) { transform: translate3d(0, -100%, 0) !important; }")
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [
        {"type": "custom:bubble-card", "card_type": "pop-up", "hash": "#r", "styles": styles}]}]}]}
    msgs = [f["message"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", caps, lang="de")["tree"])]
    assert not any("Stil-Standard" in m for m in msgs), msgs
    # ohne translate kein Muster: top/bottom liegen außerhalb
    cfg["views"][0]["sections"][0]["cards"][0]["styles"] = ".bubble-pop-up { top: 0; bottom: auto }"
    msgs = [f["message"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", caps, lang="de")["tree"])]
    assert any("Stil-Standard" in m and "top" in m for m in msgs), msgs


def test_navigation_relative_and_ha_pages():
    """ab 1.4.0b9: relative Ziele, „?…“ und HA-Seiten/andere Dashboards (ab App 2.35b4) sind kein Befund; „hp“ wird übergangen."""
    caps = copy.deepcopy(CAPS)
    caps["app_version"] = "2.35b4"
    nav = lambda p: {"type": "button", "hp": {"x": 1}, "tap_action": {"action": "navigate", "navigation_path": p}}
    cfg = {"views": [{"path": "start", "cards": [nav("sub?x=1"), nav("/light?historyBack=1"), nav("/dashboard-x/0"), nav("/db-test/sub#a")]},
                     {"path": "sub", "subview": True, "cards": []}]}
    text = json.dumps(analyze_de(cfg, "db-test", caps), ensure_ascii=False)
    assert "außerhalb" not in text and "„hp“" not in text and "fehlt" not in text
    caps["app_version"] = "2.35b3"
    assert "außerhalb" in json.dumps(analyze_de(cfg, "db-test", caps), ensure_ascii=False)


def test_auto_dashboard_ignores_ha_internal_links():
    """ab 1.4.0rc1: im automatischen Dashboard zählen Links auf HA-Einstellungsseiten und fire-dom-event nicht."""
    caps = copy.deepcopy(CAPS)
    cfg = {"views": [{"path": "o", "cards": [
        {"type": "button", "tap_action": {"action": "navigate", "navigation_path": "/config/devices/device/x"}},
        {"type": "button", "tap_action": {"action": "fire-dom-event", "home_panel": {}}}]}]}
    base = analyze_de(cfg, "home", caps, auto=True)["summary"]["findings"]   # Ansichtstyp der Test-Fähigkeiten bleibt
    assert analyze_de(cfg, "home", caps)["summary"]["findings"] == base + 2


def test_panel_view_with_one_card_is_clean():
    """ab 2.1.1: Panel-Ansicht mit einer Karte sieht auf dem Display gleich aus (HA zeigt nur die erste Karte)."""
    one = {"views": [{"path": "p", "type": "panel", "cards": [{"type": "markdown", "content": "x"}]}]}
    two = {"views": [{"path": "p", "type": "panel", "cards": [{"type": "markdown", "content": "x"}, {"type": "markdown", "content": "y"}]}]}
    assert "Ansichtstyp" not in json.dumps(analyze_de(one, "db"), ensure_ascii=False)
    assert "Ansichtstyp" in json.dumps(analyze_de(two, "db"), ensure_ascii=False)


def test_starting_placeholder_ignored_on_auto_dashboards():
    """HA-Panel#15: the "starting" placeholder of HA's strategies is no finding on automatic dashboards."""
    caps = json.loads((Path(__file__).parent / "capabilities.json").read_text())
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [{"type": "starting"}]}]}]}
    res = analyzer.analyze(cfg, "home", caps, auto=True)
    assert res["summary"]["findings"] == 0 and res["summary"]["cards"] == 0


def test_view_at_root_one_finding():
    """2.4.3b3 (HA-Panel#15): view YAML at the top level → one clear finding instead of "type/cards/sections unknown"."""
    res = analyze_de({"type": "sections", "sections": [], "cards": []}, "db")
    txt = json.dumps(res, ensure_ascii=False)
    assert "Keine Ansichten" in txt and "kennt das Display nicht" not in txt
    assert res["summary"]["findings"] == 1


def test_haptic_options_are_known():
    """2.4.7b9: Haptik-/Vibrationsoptionen gelten bei allen Karten als bekannt (Display ohne Vibrationsmotor)."""
    cfg = {"views": [{"title": "H", "cards": [
        {"type": "tile", "entity": "light.a", "haptics": True, "hold_haptic": "heavy", "vibrate": 1,
         "tap_action": {"action": "toggle", "haptic": "success"}, "foo_unknown": 1},
    ]}]}
    f = _by_where(analyze_de(cfg, "db-h"))
    where = " ".join(f)
    assert "haptic" not in where and "vibrat" not in where
    assert f["views[0].cards[0].foo_unknown"]["level"] == "unsupported"


def test_card_mod_all_cards():
    """App 3.0b1 (HP-126): mit „card_mod_all“ gilt card_mod an jeder Karte, nicht nur dort, wo die Karte es angibt."""
    card = {"type": "tile", "entity": "light.x", "card_mod": {"style": "ha-card { border-radius: 4px }"}}
    global STYLE
    old = STYLE
    try:
        STYLE = {**old, "card_mod_all": True}
        assert not any("card_mod" in m for m in _style_findings(card)), _style_findings(card)
        STYLE = {**old, "card_mod_all": False}
        assert any("card_mod" in m for m in _style_findings(card))
    finally:
        STYLE = old


def test_nested_value_rules():
    """ab 3.0.3b3: Wertregeln für Unterobjekte („show.points“) – nur gemeldet, wenn der Wert wirklich genutzt wird (Int#42)."""
    caps = copy.deepcopy(CAPS)
    caps["cards"]["custom:mini-graph-card"] = {
        "keys": ["entities", "show"],
        "values": {"show.points": {"allowed": [True, False], "partial": ["hover"], "message": {"en": "no hover", "de": "kein Hover"}}},
    }

    def levels(show):
        card = {"type": "custom:mini-graph-card", "entities": ["sensor.a"], "show": show}
        res = analyzer.analyze({"views": [{"cards": [card]}]}, "x", caps, None, "de")
        return [(f["level"], f["message"]) for f in analyzer._flatten(res["tree"])
                if f["level"] in ("partial", "unsupported") and "masonry" not in f["message"]]

    assert levels({"points": False, "labels": True}) == []
    hover = levels({"points": "hover"})
    assert len(hover) == 1 and hover[0][0] == "partial" and "kein Hover" in hover[0][1]
    assert [lv for lv, _ in levels({"points": "x"})] == ["unsupported"]


def test_value_rule_as_plain_list():
    """ab 3.2.6b3 (HA-Panel#86): App 3.4.5 meldet stack-in-card „mode“ als bloße Liste – kein Abbruch, Liste gilt als erlaubt."""
    caps = copy.deepcopy(CAPS)
    caps["cards"]["custom:stack-in-card"] = {"keys": ["cards", "mode", "title"], "values": {"mode": ["vertical", "horizontal"], "odd": 5}}

    def levels(mode):
        card = {"type": "custom:stack-in-card", "mode": mode, "odd": 1, "cards": [{"type": "markdown", "content": "x"}]}
        res = analyzer.analyze({"views": [{"cards": [card]}]}, "x", caps, None, "de")
        return [f["level"] for f in analyzer._flatten(res["tree"])
                if f["level"] in ("partial", "unsupported") and "masonry" not in f["message"] and "odd" not in f["message"]]

    assert levels("horizontal") == []
    assert levels("diagonal") == ["unsupported"]


def test_foreign_and_root_keys_without_findings():
    """ab 3.1.3b3: kiosk_mode (Dashboard + Ansicht) und unbekannte Dashboard-Schlüssel erzeugen keinen Befund."""
    cfg = {"kiosk_mode": {"hide_header": True}, "backup_2026_12_15_views": [{"title": "alt"}],
           "views": [{"type": "sections", "title": "S", "kiosk_mode": {"user_settings": []}, "sections": []}]}
    res = analyze_de(cfg, "db")
    f = _by_where(res)
    assert "kiosk_mode" not in f and "backup_2026_12_15_views" not in f and "views[0].kiosk_mode" not in f
    # unbekannte Ansichts-Optionen werden weiter gemeldet
    f2 = _by_where(analyze_de({"views": [{"type": "sections", "kiosk": 1, "sections": []}]}, "db"))
    assert "views[0].kiosk" in f2


def test_card_spec_style_extension():
    """ab 3.1.3b3: eine Kartenspezifikation kann den Stil-Standard erweitern (m3-nav-card: Trenner an .item:last-child)."""
    caps = copy.deepcopy(CAPS)
    caps["style"] = {"card_mod_all": True, "properties": ["background", "color"], "selectors": {"card_mod": {"ha-card": ""}},
                     "templates": {}, "patterns": {}}
    caps["cards"]["custom:nav-x"] = {"keys": ["items"], "style": {"selectors": [".item", ".item:last-child", ".item:nth-child(N)"],
                                                         "properties": ["background-image", "background-size"]}}
    css = ".item:last-child { background-image: linear-gradient(red, red); background-size: 1px 60%; }\n.item:nth-child(2) { background-size: 2px }"
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [
        {"type": "custom:nav-x", "items": [], "card_mod": {"style": css}},
        {"type": "custom:other-x", "card_mod": {"style": css}}]}]}]}
    caps["cards"]["custom:other-x"] = {"keys": []}
    f = _by_where(analyze_de(cfg, "db", caps=caps))
    sec = "views[0].sections[0]"
    assert not [w for w in f if w.startswith(f"{sec}.cards[0]")]
    other = [x for w, x in f.items() if w.startswith(f"{sec}.cards[1]")]
    assert len(other) == 1 and other[0]["level"] == "partial"
    assert "background-image" in other[0]["message"] and ".item:last-child" in other[0]["message"]


def _msgs(res):
    return [f["message"] for f in analyzer._flatten(res["tree"])]


def test_entity_filter_conditions_short_form_is_no_old_format():
    """3.1.4b3: „{state: on}“ in entity-filter (Badge und Karte) gilt je Entität – kein „altes Format“."""
    caps = copy.deepcopy(CAPS)
    caps["conditions"][""] = ["entity", "entity_id", "state", "state_not"]
    caps["cards"]["entity-filter"] = {"keys": ["entities", "conditions", "state_filter", "card", "show_empty"]}
    caps["badges"]["entity-filter"] = {"keys": ["entities", "conditions", "state_filter"]}
    caps["cards"]["conditional"] = {"keys": ["conditions", "card"]}
    caps["cards"]["entities"] = {"keys": ["entities"]}
    cfg = {"views": [{"type": "sections", "badges": [
        {"type": "entity-filter", "entities": ["light.a"], "conditions": [{"state": "on"}]}],
        "sections": [{"type": "grid", "cards": [
            {"type": "entity-filter", "entities": ["light.a"], "conditions": [{"state_not": "off"}], "card": {"type": "entities"}},
            {"type": "conditional", "conditions": [{"state": "on"}], "card": {"type": "entities"}}]}]}]}
    msgs = _msgs(analyze_de(cfg, "dash", caps))
    old = [m for m in msgs if "alten Format" in m]
    assert len(old) == 1, msgs   # nur die conditional-Karte ohne Entität


def test_button_card_js_icon_template_no_foreign_icon():
    caps = copy.deepcopy(CAPS)
    caps["cards"]["custom:button-card"] = {"keys": ["icon", "name"]}
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [
        {"type": "custom:button-card", "icon": "[[[return x > 0 ? 'mdi:counter' : 'mdi:alert';]]]"}]}]}]}
    assert not any("Symbol" in m for m in _msgs(analyze_de(cfg, "dash", caps)))


def test_newer_app_note():
    """3.1.4b3: kennt eine neuere App (anderes Display) die Option, steht das am Befund."""
    old = copy.deepcopy(CAPS)
    old["app_version"] = "3.3.4"
    old["cards"]["custom:x"] = {"keys": ["entity"]}
    new = copy.deepcopy(old)
    new["app_version"] = "3.3.5b1"
    new["cards"]["custom:x"] = {"keys": ["entity", "shortcut_scope"]}
    cfg = {"views": [{"type": "sections", "sections": [{"type": "grid", "cards": [
        {"type": "custom:x", "entity": "media_player.a", "shortcut_scope": "user", "foo": 1}]}]}]}
    res = analyze_de(cfg, "dash", old)
    devs = {"a": {"capabilities": old, "app_version": "3.3.4"}, "b": {"capabilities": new, "app_version": "3.3.5b1"},
            "c": {"capabilities": None, "app_version": "9.0"}}
    ver, caps = analyzer.newer_caps(devs, "3.3.4")
    assert ver == "3.3.5b1"
    assert analyzer.newer_caps(devs, "3.3.5b1") is None
    n = analyzer.mark_newer(res, analyzer.analyze(cfg, "dash", caps, lang="de"), ver, "de")
    assert n == 1
    msgs = _msgs(res)
    assert any("shortcut_scope" in m and "3.3.5b1" in m and "Beta" in m for m in msgs), msgs
    assert any("„foo“" in m and "3.3.5b1" not in m for m in msgs), msgs
def test_confirmation_button_texts_by_app_version():
    """confirm_text/dismiss_text liest die App ab 3.3.5b4 (HA-Panel#66), ältere melden sie."""
    cfg = {"views": [{"cards": [{"type": "tile", "entity": "light.a", "tap_action": {
        "action": "toggle", "confirmation": {"text": "Sicher?", "confirm_text": "Ja", "dismiss_text": "Nein"}}}]}]}

    def msgs(version):
        caps = copy.deepcopy(CAPS)
        caps["app_version"] = version
        return [f["message"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", caps, lang="en")["tree"])
                if "confirm_text" in f["message"] or "dismiss_text" in f["message"]]

    assert len(msgs("3.3.5b3")) == 2
    assert msgs("3.3.5b4") == []
    assert msgs("3.4") == []


def test_confirmation_exemptions_by_app_version():
    """exemptions liest die App ab 3.3.5b8, ältere melden sie."""
    cfg = {"views": [{"cards": [{"type": "tile", "entity": "light.a", "tap_action": {
        "action": "toggle", "confirmation": {"text": "Sicher?", "exemptions": [{"user": "abc"}]}}}]}]}

    def msgs(version):
        caps = copy.deepcopy(CAPS)
        caps["app_version"] = version
        return [f["message"] for f in analyzer._flatten(analyzer.analyze(cfg, "x", caps, lang="en")["tree"])
                if "exemptions" in f["message"]]

    assert len(msgs("3.3.5b5")) == 1
    assert msgs("3.3.5b8") == []


def test_navigation_to_default_dashboard_lovelace():
    """ab 3.3.4b4 (HA-Panel#109): „/lovelace/ansicht“ und „/map“ öffnet die App ab 3.4.12b4 – kein Befund mehr."""
    caps = copy.deepcopy(CAPS)
    caps["app_version"] = "3.4.12b4"
    nav = lambda p: {"type": "button", "tap_action": {"action": "navigate", "navigation_path": p}}
    cfg = {"views": [{"path": "start", "cards": [nav("/lovelace/muell"), nav("/map")]}]}
    assert "außerhalb" not in json.dumps(analyze_de(cfg, "db-test", caps), ensure_ascii=False)
    caps["app_version"] = "3.4.12b3"
    assert "außerhalb" in json.dumps(analyze_de(cfg, "db-test", caps), ensure_ascii=False)


def test_xiaomi_map_conditions_are_card_options():
    """ab 3.3.4b4 (HA-Panel#99): `conditions` der Xiaomi-Karte (entity/value) sind keine Lovelace-Bedingungen."""
    caps = copy.deepcopy(CAPS)
    caps["cards"]["custom:xiaomi-vacuum-map-card"] = {"keys": ["entity", "map_source", "conditions", "additional_presets"]}
    caps["conditions"][""] = ["entity", "state", "state_not"]   # altes Format wie in der App
    card = {"type": "custom:xiaomi-vacuum-map-card", "entity": "vacuum.r", "map_source": {"camera": "camera.m"},
            "conditions": [{"entity": "select.map", "value": "EG"}]}
    text = json.dumps(analyze_de({"views": [{"path": "v", "cards": [card]}]}, "db-test", caps), ensure_ascii=False)
    assert "„value“" not in text
