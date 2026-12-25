"""Verschachtelte card_mod/uix-Pfade nach dem Stil-Standard der App (ab 3.2.4b4, HA-Panel#83)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "hapanel_stylecheck_nested", Path(__file__).parents[1] / "custom_components" / "hapanel" / "stylecheck.py"
)
stylecheck = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(stylecheck)

NESTED = {"card_mod": {
    "ha-tile-info$": "",
    "hui-card-features$/hui-card-feature$/<feature>$": "",
    "hui-card-features$/hui-card-feature$/<feature>$/ha-control-button$": "",
    "hui-card-features$/hui-card-feature$/<feature>$/ha-control-select$": "",
}}
STD = {"properties": ["--*", "background", "color"], "selectors": {"card_mod": {"ha-card": ""}}, "templates": {"jinja": ""},
       "nested": NESTED}

FOUNDRY_STYLE = {
    ".": "ha-card { background: red }",
    "hui-card-features $": {
        "hui-card-feature $": {
            "hui-cover-open-close-card-feature $": {
                "ha-control-button $": "{% if true %} .button { --control-button-background-color: black } {% endif %}",
            },
            "hui-cover-tilt-favorite-card-feature $": "ha-control-select { color: white }",
            "spook-action-buttons-feature $": ".buttons button { background: rgba(0,0,0,0.8) }",
        },
    },
}


def test_supported_feature_paths_not_reported():
    res = stylecheck.outside(STD, "card_mod", {"style": FOUNDRY_STYLE})
    assert res["nested"] == []


def test_other_nested_paths_reported():
    style = {**FOUNDRY_STYLE, "ha-markdown $": "h1 { color: red }",
             "hui-card-features $": {"hui-card-feature $": {"hui-cover-open-close-card-feature $": {"ha-svg-icon $": "x"}}}}
    res = stylecheck.outside(STD, "card_mod", {"style": style})
    assert res["nested"] == ["ha-markdown$", "hui-card-features$ › hui-card-feature$ › hui-cover-open-close-card-feature$ › ha-svg-icon$"]


def test_feature_placeholder_does_not_match_containers():
    style = {"hui-card-features $": {"hui-card-feature $": {"hui-card-feature $": "x"}}}
    assert stylecheck.outside(STD, "card_mod", {"style": style})["nested"] == ["hui-card-features$ › hui-card-feature$ › hui-card-feature$"]


def test_older_app_without_nested_reports_all_keys():
    std = {k: v for k, v in STD.items() if k != "nested"}
    assert stylecheck.outside(std, "card_mod", {"style": FOUNDRY_STYLE})["nested"] == ["hui-card-features $"]
