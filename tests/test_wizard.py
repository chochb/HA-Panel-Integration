"""Setup wizards (3.3.3): progress per display, new-display flag and "Cancel" restoring the values from before."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import cards, wizard  # noqa: E402
from custom_components.hapanel import devices  # noqa: E402


class _Hub:
    def __init__(self, devices):
        self.devices = devices
        self.saved = 0
        self.off_calls = []

    def _save(self):
        self.saved += 1

    async def async_set_off(self, dev_id, off):
        self.off_calls.append((dev_id, list(off)))
        self.devices[dev_id]["off"] = list(off)


@pytest.fixture(autouse=True)
def _clean():
    wizard._SNAP.clear()
    yield
    wizard._SNAP.clear()


def _patch(monkeypatch, table, applied):
    monkeypatch.setattr(cards, "universe", lambda: ["settings.a", "settings.b"])
    monkeypatch.setattr(cards, "_values", lambda hass, hub, dev_id, groups, ids: {"settings": {i.split(".")[1]: table[i.split(".")[1]] for i in ids}})

    async def apply(hass, hub, dev_id, values):
        applied.append(values)
        return []

    monkeypatch.setattr(cards, "_apply", apply)


def test_config_defaults_and_garbage() -> None:
    assert wizard.config({}) == {k: {"step": 0, "done": False} for k in wizard.KEYS}
    cfg = wizard.config({"wizards": {"saver": {"step": "x", "done": 1}, "voice": {"step": 99}, "other": {"step": 3}}})
    assert cfg["saver"] == {"step": 0, "done": True}
    assert cfg["voice"]["step"] == wizard.MAX_STEP
    assert "other" not in cfg


def test_progress_is_stored_and_archived(monkeypatch) -> None:
    _patch(monkeypatch, {"a": 1, "b": 2}, [])
    hub = _Hub({"d1": {}})
    wizard.start(None, hub, "d1", "saver", ["settings.a", "nope.x"])
    wizard.step(hub, "d1", "saver", 3)
    assert hub.devices["d1"]["wizards"] == {"saver": {"step": 3, "done": False}}
    wizard.done(hub, "d1", "saver")
    assert wizard.config(hub.devices["d1"])["saver"] == {"step": 0, "done": True}
    assert not wizard.can_cancel("d1", "saver")
    assert hub.saved >= 2
    assert "wizards" in devices.DeviceHub.ARCHIVE_KEYS


def test_new_display_flag(monkeypatch) -> None:
    _patch(monkeypatch, {"a": 1, "b": 2}, [])
    hub = _Hub({"d1": {"setup_pending": True}, "d2": {"setup_pending": True}})
    assert wizard.pending(hub.devices["d1"])
    wizard.dismiss(hub, "d1")
    assert not wizard.pending(hub.devices["d1"])
    wizard.start(None, hub, "d2", "basic", [])
    wizard.done(hub, "d2", "basic")
    assert "setup_pending" not in hub.devices["d2"]


async def test_cancel_restores_values_and_features(monkeypatch) -> None:
    table = {"a": 1, "b": 2}
    applied: list = []
    _patch(monkeypatch, table, applied)
    hub = _Hub({"d1": {"off": ["relay"], "wizards": {"basic": {"step": 2, "done": False}}}})
    wizard.start(None, hub, "d1", "basic", ["settings.a", "settings.b"])
    assert wizard.can_cancel("d1", "basic")
    # changes made in the wizard; opening it again must not overwrite the snapshot
    table["a"] = 9
    hub.devices["d1"]["off"] = ["relay", "ble"]
    wizard.step(hub, "d1", "basic", 4)
    wizard.start(None, hub, "d1", "basic", ["settings.a", "settings.b"])
    failed = await wizard.cancel(None, hub, "d1", "basic")
    assert failed == []
    assert applied == [{"settings": {"a": 1, "b": 2}}]
    assert hub.off_calls == [("d1", ["relay"])]
    assert wizard.config(hub.devices["d1"])["basic"]["step"] == 2
    # a second cancel has nothing to restore
    assert await wizard.cancel(None, hub, "d1", "basic") == []
    assert len(applied) == 1


def test_reopening_a_finished_wizard_starts_at_step_one(monkeypatch) -> None:
    _patch(monkeypatch, {"a": 1, "b": 2}, [])
    hub = _Hub({"d1": {"wizards": {"voice": {"step": 0, "done": True}}}})
    wizard.start(None, hub, "d1", "voice", ["settings.a"])
    assert wizard.config(hub.devices["d1"])["voice"] == {"step": 0, "done": True}
