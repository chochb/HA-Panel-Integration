"""Shelly-Firmware und adb (fw_guard.py, ab 3.1.1b8)."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.core import HomeAssistant  # noqa: E402

from custom_components.hapanel import fw_guard  # noqa: E402

from test_integration import DOMAIN, _auto_custom, _no_approval, _setup  # noqa: E402,F401 – Fixtures mitnehmen


def test_parse_and_locked() -> None:
    assert fw_guard.parse("2.8.5") == (2, 8, 5)
    assert fw_guard.parse("20261108-215335/2.8.5-b566114e7") == (2, 8, 5)
    assert fw_guard.parse("20261208-101010/2.10.0-abc") == (2, 10, 0)
    assert fw_guard.parse(None) is None and fw_guard.parse("beta") is None
    assert not fw_guard.locked((2, 8, 5)) and fw_guard.locked((2, 8, 6)) and not fw_guard.locked((2, 8, 7))
    assert not fw_guard.locked(None)


async def test_setup_note_in_adb_step(hass: HomeAssistant, monkeypatch) -> None:
    from custom_components.hapanel import adb as adb_mod

    await _setup(hass)
    hass.config.language = "de"
    seen: list[str] = []

    async def _closed(host, timeout=5.0):
        return False

    async def _fw(_hass, host):
        seen.append(host)
        return (2, 8, 5) if host.endswith(".5") else (2, 8, 6) if host.endswith(".6") else None

    monkeypatch.setattr(adb_mod, "async_port_open", _closed)
    monkeypatch.setattr(fw_guard, "async_firmware", _fw)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    notes = {}
    for host in ("192.0.2.5", "192.0.2.6", "192.0.2.7"):
        res = await hass.config_entries.options.async_init(entry.entry_id)
        res = await hass.config_entries.options.async_configure(res["flow_id"], {"next_step_id": "add_display"})
        res = await hass.config_entries.options.async_configure(res["flow_id"], {"host": host})
        assert res["step_id"] == "adb"
        notes[host] = res["description_placeholders"]["fw_note"]
        # erneut prüfen liest die Firmware nicht noch einmal
        res = await hass.config_entries.options.async_configure(res["flow_id"], {})
        assert res["errors"] == {"base": "unreachable"} and res["description_placeholders"]["fw_note"] == notes[host]
        hass.config_entries.options.async_abort(res["flow_id"])
    assert seen == ["192.0.2.5", "192.0.2.6", "192.0.2.7"]
    # ab 3.1.2b1: nur 2.8.6 bekommt einen Hinweis (auf 2.8.7 aktualisieren)
    assert notes["192.0.2.5"] == ""
    assert "2.8.6" in notes["192.0.2.6"] and "2.8.7" in notes["192.0.2.6"] and fw_guard.WIKI_URL in notes["192.0.2.6"]
    assert notes["192.0.2.7"] == ""


async def test_repair_for_risky_shelly_update(hass: HomeAssistant) -> None:
    from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import onboard

    await _setup(hass)
    sh = MockConfigEntry(domain="shelly", title="Wall Display XL", data={"host": "192.0.2.110"})
    sh.add_to_hass(hass)
    dev = dr.async_get(hass).async_get_or_create(config_entry_id=sh.entry_id, identifiers={("shelly", "wdxl")},
                                                 name="Wall Display XL", model="Shelly Wall Display XL",
                                                 connections={(dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:10")})
    upd = er.async_get(hass).async_get_or_create("update", "shelly", "wdxl-sys-fwupdate", config_entry=sh, device_id=dev.id)
    issue_id = fw_guard.ISSUE_PREFIX + "aabbccddee10"

    def _state(installed: str, latest: str) -> None:
        hass.states.async_set(upd.entity_id, "on" if installed != latest else "off",
                              {"installed_version": installed, "latest_version": latest})

    _state("20261108-215335/2.8.5-b566114e7", "20261208-104153/2.8.6-aaaa")
    await hass.async_block_till_done()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue is not None and issue.translation_key == "fw_adb" and not issue.is_fixable
    assert issue.translation_placeholders["installed"] == "2.8.5" and issue.translation_placeholders["latest"] == "2.8.6"

    # Update innerhalb der Grenze: kein Hinweis
    _state("2.8.4", "2.8.5")
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None
    # Update auf 2.8.7: Tippfolge unverändert, kein Hinweis (ab 3.1.2b1)
    _state("2.8.5", "2.8.7")
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None
    # schon auf 2.8.6 (Update 2.8.7): kein Hinweis
    _state("2.8.6", "2.8.7")
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None

    # HA Panel ist installiert (adb an): kein Hinweis
    _state("2.8.5", "2.8.6")
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None
    orig = onboard.has_panel_at
    onboard.has_panel_at = lambda hub, host, mac="": host == "192.0.2.110"
    try:
        fw_guard.async_sync(hass)
        assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None
    finally:
        onboard.has_panel_at = orig
