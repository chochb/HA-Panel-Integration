"""Verbindungsanalyse (connwatch.py, ab 3.3.3): Ursache je Abbruch, Reparatur ab THRESHOLD in 24 h."""

import time
from types import SimpleNamespace

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402

from custom_components.hapanel import connwatch  # noqa: E402
from custom_components.hapanel.const import DOMAIN  # noqa: E402


def test_parse_at() -> None:
    assert connwatch.parse_at("2026-12-31T18:00:00+0100") == connwatch.parse_at("2026-12-31T17:00:00Z")
    assert connwatch.parse_at(1765900000) == 1765900000.0
    assert connwatch.parse_at("kaputt") is None
    assert connwatch.parse_at(None) is None


def test_classify() -> None:
    assert connwatch.classify({"restart": True, "crash": True}) == "restart"
    assert connwatch.classify({"crash": True, "peers": 2}) == "crash"
    assert connwatch.classify({"peers": 1, "since_on": 5}) == "network"
    assert connwatch.classify({"since_on": 12}) == "wake"
    assert connwatch.classify({"since_on": 600, "rssi": -80}) == "signal"
    assert connwatch.classify({"since_on": 600, "rssi": -50}) == "other"


def test_version() -> None:
    assert connwatch._ver("3.4.1b9") < connwatch.FIXED_WAKE <= connwatch._ver("3.4.2b2")
    assert connwatch._ver("3.4.11a1") > connwatch.FIXED_WAKE
    assert connwatch._ver("x") == ()


def _watch(hass: HomeAssistant, app: str = "3.4.10b1") -> connwatch.ConnWatch:
    hub = SimpleNamespace(devices={"bad": {"name": "Bad", "app_version": app}, "az": {"name": "AZ", "app_version": app}})
    w = connwatch.ConnWatch(hass, hub)
    w.started = time.time() - 3600
    return w


def _issue(hass: HomeAssistant, dev: str = "bad"):
    return ir.async_get(hass).async_get_issue(DOMAIN, connwatch.ISSUE + dev)


async def test_wake_repair_and_clear(hass: HomeAssistant) -> None:
    w = _watch(hass)
    now = time.time()
    for i in range(connwatch.THRESHOLD - 1):
        t = now - 3000 + i * 300
        w.screen("bad", True, t - 15)
        w.dropped("bad", t)
        w.back("bad", t + 8)
        w.app_drop("bad", {"at": t + 1, "reason": "Fehler: timeout"})
        w.screen("bad", False, t + 100)
    assert _issue(hass) is None
    t = now - 100
    w.screen("bad", True, t - 10)
    w.dropped("bad", t)
    w.app_drop("bad", {"at": t + 1, "reason": "Fehler: timeout"})
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_wake"
    assert issue.translation_placeholders["count"] == str(connwatch.THRESHOLD)
    s = w.summary("bad")
    assert s["cause"] == "wake" and s["max_off_s"] == 8
    # alles älter als 24 h → stabil → Reparatur weg
    for e in w.log["bad"]:
        e["t"] -= connwatch.WINDOW_S
    w.evaluate_all()
    assert _issue(hass) is None


async def test_app_drop_merges_and_old_app(hass: HomeAssistant) -> None:
    w = _watch(hass, app="3.4.1")
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        t = now - 4000 + i * 600
        w.dropped("bad", t)
        # App meldet dieselbe Trennung nach dem Wiederverbinden (mit Grund, Sekunden seit Bildschirm an)
        w.app_drop("bad", {"at": t + 3, "reason": "Fehler: timeout", "offline_s": 12, "since_on": 14})
        w.app_drop("bad", {"at": t + 3, "reason": "doppelt"})  # gleiche Meldung zählt nur einmal
    assert len(w.log["bad"]) == connwatch.THRESHOLD
    assert all(e["reason"] == "Fehler: timeout" and e["since_on"] == 14 for e in w.log["bad"])
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_update"
    assert "Fehler: timeout (5×)" in issue.translation_placeholders["reasons"]


async def test_restart_and_network(hass: HomeAssistant) -> None:
    w = _watch(hass)
    now = time.time()
    # Trennungen vor dem Start der Integration = HA-Neustart, zählen nicht
    for i in range(6):
        w.app_drop("bad", {"at": w.started - 6000 + i * 1000, "reason": "Broken pipe"})
    assert w.summary("bad")["count"] == 0 and w.summary("bad")["restarts"] == 6
    assert _issue(hass) is None
    # beide Displays gleichzeitig → Netzwerk
    for i in range(connwatch.THRESHOLD):
        t = now - 3000 + i * 400
        w.dropped("az", t)
        w.dropped("bad", t + 5)
    assert w.summary("bad")["cause"] == "network"
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_network"


async def test_crash_and_app_only_drop(hass: HomeAssistant) -> None:
    w = _watch(hass)
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        t = now - 3000 + i * 400
        # nur die App merkt die Trennung (HA nicht), danach Absturzmeldung zur selben Zeit
        w.app_drop("bad", {"at": t, "reason": "Fehler: timeout", "rssi": -60})
        w.crash("bad", t + 30)
    assert all(e["src"] == "app" and e["crash"] for e in w.log["bad"])
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_crash"
    w.forget("bad")
    assert _issue(hass) is None and "bad" not in w.log


async def test_ignores_stopping(hass: HomeAssistant) -> None:
    w = _watch(hass)
    hass.set_state(__import__("homeassistant.core", fromlist=["CoreState"]).CoreState.stopping)
    w.dropped("bad")
    assert not w.log.get("bad")
    hass.set_state(__import__("homeassistant.core", fromlist=["CoreState"]).CoreState.running)


async def test_signal(hass: HomeAssistant) -> None:
    w = _watch(hass)
    w.rssi("bad", -82)
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        w.dropped("bad", now - 3000 + i * 400)
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_signal"
    d = w.diagnostics("bad")
    assert d["summary"]["count"] == connwatch.THRESHOLD and d["events"][0]["cause"] == "signal"


async def test_app_update_not_counted(hass: HomeAssistant) -> None:
    w = _watch(hass, app="3.4.8")
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        w.dropped("bad", now - 300 + i * 30)
    assert _issue(hass) is not None
    w.hub.devices["bad"]["app_version"] = "3.4.10b2"
    w.back("bad", now)
    assert w.summary("bad")["count"] == 0 and _issue(hass) is None
    assert all(connwatch.classify(e) == "update" for e in w.log["bad"])


async def test_restarts_after_update_not_counted(hass: HomeAssistant) -> None:
    """Installation mit mehreren Neustarts: auch Abbrüche schon mit neuer Version zählen nicht."""
    w = _watch(hass, app="3.4.10")
    now = time.time()
    w.dropped("bad", now - 200)
    w.hub.devices["bad"]["app_version"] = "3.4.10b2"
    w.back("bad", now - 180)
    for i in range(connwatch.THRESHOLD):
        w.dropped("bad", now - 170 + i * 30)
        w.back("bad", now - 160 + i * 30)
    assert w.summary("bad")["count"] == 0 and _issue(hass) is None
    # außerhalb des Fensters zählt wieder alles
    w.dropped("bad", now + connwatch.UPDATE_S + 60)
    w.back("bad", now + connwatch.UPDATE_S + 70)
    assert connwatch.classify(w.log["bad"][-1]) != "update"


async def test_app_restart_details(hass: HomeAssistant) -> None:
    """HA verliert die Verbindung, die App meldet keinen Abbruch → App/Display neu gestartet; Reparatur nennt Zeiten."""
    w = _watch(hass)
    hass.config.language = "de"
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        t = now - 6000 + i * 300
        w.dropped("bad", t)
        w.back("bad", t + 20)
    assert w.summary("bad")["cause"] == "app_restart"
    w._evaluate("bad")  # Neubewertung nach SETTLE_S (async_call_later bzw. stündlich)
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_crash"
    ph = issue.translation_placeholders
    assert ph["pattern"] == f"{connwatch.THRESHOLD}× App oder Display neu gestartet"
    assert ph["details"].count("\n") == connwatch.THRESHOLD - 1 and "20 s offline" in ph["details"]
    # noch frisch (App könnte ihren Abbruch gleich melden) → noch nicht als Neustart gewertet
    assert connwatch.classify({"t": now, "src": "ha", "off_s": 5}, now + 10) == "other"


async def test_selfcheck_item(hass: HomeAssistant) -> None:
    w = _watch(hass)
    hass.data.setdefault(DOMAIN, {})["connwatch"] = w
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        w.dropped("bad", now - 6000 + i * 300)
        w.app_drop("bad", {"at": now - 6000 + i * 300 + 1, "reason": "Fehler: timeout", "rssi": -82})
    s = w.summary("bad")
    pattern, _ = connwatch.describe(s, "de")
    assert s["count"] == connwatch.THRESHOLD and pattern == f"{connwatch.THRESHOLD}× schwaches WLAN"


async def test_roaming(hass: HomeAssistant) -> None:
    w = _watch(hass)
    hass.config.language = "de"
    now = time.time()
    for i in range(connwatch.THRESHOLD):
        t = now - 6000 + i * 300
        w.dropped("bad", t)
        w.back("bad", t + 6)
        w.app_drop("bad", {"at": t + 1, "reason": "Fehler: timeout", "band": 5, "link_mbps": 433, "ap": "a1b2c3", "ap_after": "d4e5f6"})
    issue = _issue(hass)
    assert issue is not None and issue.translation_key == "conn_roaming"
    assert "5 GHz" in issue.translation_placeholders["details"]
    assert "Roaming" in issue.translation_placeholders["pattern"]
