"""Setup wizards of the settings page (from 3.3.3): progress per display and the state to return to on cancel.

A wizard only shows rows that exist in the cards of the settings page; the integration keeps
- per display and wizard: the current step and whether it was finished (stored with the display),
- while a wizard is open: the values of its settings from before it started (in memory), so that
  "Cancel" can put them back,
- for a display that connected for the first time: the flag ``setup_pending`` (basic settings offered on their own).
"""

from __future__ import annotations

import time
from typing import Any

from homeassistant.core import HomeAssistant

from . import cards

KEYS = ("basic", "saver", "modes", "timer", "badges", "voice", "thermostat", "presence")
MAX_STEP = 20
SNAPSHOT_SECONDS = 6 * 3600

# (display, wizard) → (time, step before, values before, deselected functions before)
_SNAP: dict[tuple[str, str], tuple[float, int, dict[str, dict[str, Any]], list[str] | None]] = {}


def config(dev: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Progress of all wizards of a display: {key: {"step": n, "done": bool}}."""
    raw = dev.get("wizards") if isinstance(dev.get("wizards"), dict) else {}
    out: dict[str, dict[str, Any]] = {}
    for key in KEYS:
        one = raw.get(key) if isinstance(raw.get(key), dict) else {}
        try:
            step = max(0, min(MAX_STEP, int(one.get("step") or 0)))
        except (TypeError, ValueError):
            step = 0
        out[key] = {"step": step, "done": bool(one.get("done"))}
    return out


def pending(dev: dict[str, Any]) -> bool:
    """New display whose basic settings were neither finished nor dismissed."""
    return bool(dev.get("setup_pending")) and not config(dev)["basic"]["done"]


def can_cancel(dev_id: str, key: str) -> bool:
    snap = _SNAP.get((dev_id, key))
    return bool(snap and time.monotonic() - snap[0] < SNAPSHOT_SECONDS)


def _store(hub: Any, dev: dict[str, Any], key: str, **changes: Any) -> None:
    all_ = config(dev)
    all_[key].update(changes)
    dev["wizards"] = {k: v for k, v in all_.items() if v["step"] or v["done"]}
    hub._save()


def start(hass: HomeAssistant, hub: Any, dev_id: str, key: str, ids: list[str] | None) -> None:
    """Remember the values of the wizard's settings; an older snapshot of the same wizard stays (reopened wizard)."""
    dev = hub.devices[dev_id]
    if not can_cancel(dev_id, key):
        known = set(cards.universe())
        wanted = [i for i in (ids or []) if i in known]
        values = cards._values(hass, hub, dev_id, [], wanted) if wanted else {}
        off = list(dev.get("off") or []) if key == "basic" else None
        _SNAP[(dev_id, key)] = (time.monotonic(), config(dev)[key]["step"], values, off)
    # opening a finished wizard again starts at its first step
    if config(dev)[key]["done"]:
        _store(hub, dev, key, step=0)


def step(hub: Any, dev_id: str, key: str, number: int) -> None:
    _store(hub, hub.devices[dev_id], key, step=max(0, min(MAX_STEP, int(number))))


def done(hub: Any, dev_id: str, key: str) -> None:
    dev = hub.devices[dev_id]
    _SNAP.pop((dev_id, key), None)
    if key == "basic":
        dev.pop("setup_pending", None)
    _store(hub, dev, key, step=0, done=True)


def dismiss(hub: Any, dev_id: str) -> None:
    """„Later“: the note for a new display goes away, the wizards stay available."""
    dev = hub.devices[dev_id]
    if dev.pop("setup_pending", None) is not None:
        hub._save()


async def cancel(hass: HomeAssistant, hub: Any, dev_id: str, key: str) -> list[str]:
    """Put the settings back to the state from before the wizard; returns what could not be restored."""
    dev = hub.devices[dev_id]
    snap = _SNAP.pop((dev_id, key), None)
    if not snap or time.monotonic() - snap[0] >= SNAPSHOT_SECONDS:
        return []
    _, before, values, off = snap
    failed = await cards._apply(hass, hub, dev_id, values)
    if off is not None and sorted(off) != sorted(dev.get("off") or []):
        try:
            await hub.async_set_off(dev_id, off)
        except Exception:  # noqa: BLE001 - the rest is restored anyway
            failed.append("features")
    _store(hub, dev, key, step=before)
    return failed
