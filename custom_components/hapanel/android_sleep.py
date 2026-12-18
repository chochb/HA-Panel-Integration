"""Android's own screen timeout while HA Panel runs (ab 3.1.4b8, HACS review).

HA Panel switches the screen itself (light „Screen“, auto off, screensaver), so Android's own sleep must not compete
(dimmed/black Shelly X1i, Int#32; an NSPanel Pro Gen1 does not wake on touch once Android turned it off, HA-Panel#15).
Both settings are changed once – on install and when switching to HA Panel – and the previous values are kept in the
device entry (``android_sleep``, like ``stargate_ui``). Switching back to Stargate / the original launcher and
uninstalling write them back.
"""

from __future__ import annotations

import logging
import re
from typing import Any

_LOGGER = logging.getLogger(__name__)

KEY = "android_sleep"
TIMEOUT_MAX = 2147483647
STAY_ON_ALL = 7
CHECK_CMD = "settings get system screen_off_timeout; settings get global stay_on_while_plugged_in"
OFF_CMD = f"settings put system screen_off_timeout {TIMEOUT_MAX}; settings put global stay_on_while_plugged_in {STAY_ON_ALL}"

_SETTINGS = (("system", "screen_off_timeout"), ("global", "stay_on_while_plugged_in"))
# values read on install, before the first connect creates the device entry (host → values; memory only)
_pending: dict[str, list[str]] = {}


def parse(out: Any) -> list[str] | None:
    """Both values from CHECK_CMD (a number or "null" = not set); None if the output is not usable."""
    vals = [v.strip() for v in str(out or "").split()]
    if len(vals) != 2 or not all(re.fullmatch(r"-?\d+|null", v) for v in vals):
        return None
    return vals


def app_sleeping(vals: list[str]) -> bool:
    """A timeout of a few seconds is the app's own (it turns some displays off via the timeout), not Android's."""
    return vals[0].lstrip("-").isdigit() and 0 <= int(vals[0]) < 5000


def is_off(vals: list[str]) -> bool:
    return vals == [str(TIMEOUT_MAX), str(STAY_ON_ALL)]


def remember(host: str, vals: list[str] | None) -> None:
    """Install: values before HA Panel changed them, picked up by the first connect (save)."""
    if host and vals and not is_off(vals):
        _pending[host] = vals


def save(dev: dict[str, Any], host: str | None, current: list[str]) -> bool:
    """Keep the previous values once. Returns True if the device entry changed."""
    if KEY in dev:
        return False
    vals = _pending.pop(host, None) if host else None
    dev[KEY] = vals or current
    return True


def restore_cmds(dev: dict[str, Any]) -> list[str]:
    """adb commands that write the saved values back (empty if nothing was saved); forget() once they ran."""
    saved = dev.get(KEY)
    if not isinstance(saved, list) or len(saved) != 2:
        return []
    cmds = []
    for (ns, name), val in zip(_SETTINGS, saved):
        if val == "null":
            cmds.append(f"settings delete {ns} {name}")
        elif re.fullmatch(r"-?\d+", str(val)):
            cmds.append(f"settings put {ns} {name} {int(val)}")
    _LOGGER.debug("Android sleep settings to restore: %s", cmds)
    return cmds


def forget(dev: dict[str, Any]) -> None:
    """Values written back: the next switch to HA Panel saves them anew."""
    dev.pop(KEY, None)
