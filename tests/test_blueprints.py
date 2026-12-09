"""Mitgelieferte Blueprints (ab 2.4.7, HP-129)."""

import pytest

pytest.importorskip("homeassistant")


def test_blueprints_install(tmp_path) -> None:
    """Mitgelieferte Blueprints (2.4.7): ablegen, unverändert lassen, eigene Änderungen nicht überschreiben."""
    from homeassistant.components.blueprint.models import Blueprint
    from homeassistant.components.blueprint.schemas import BLUEPRINT_SCHEMA
    from homeassistant.util.yaml import load_yaml

    from custom_components.hapanel import blueprints

    assert blueprints.install(str(tmp_path)) == ["script/hapanel/notify.yaml"]
    dst = tmp_path / "blueprints" / "script" / "hapanel" / "notify.yaml"
    bp = Blueprint(load_yaml(dst), expected_domain="script", schema=BLUEPRINT_SCHEMA)
    assert {"displays", "card", "live", "entity"} <= set(bp.inputs)
    assert blueprints.install(str(tmp_path)) == []
    # alte, unveränderte Fassung wird ersetzt
    text = dst.read_text()
    old = text.replace("mode: queued", "mode: single").splitlines(keepends=True)[1:]
    dst.write_text(f"{blueprints.MARK}{blueprints._body_hash(''.join(old))}\n" + "".join(old))
    assert blueprints.install(str(tmp_path)) == ["script/hapanel/notify.yaml"] and dst.read_text() == text
    # von Hand geändert: bleibt
    dst.write_text(text + "# eigen\n")
    assert blueprints.install(str(tmp_path)) == [] and dst.read_text().endswith("# eigen\n")

