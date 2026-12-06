"""Funktionen eines Displays und ob HA Panel sie bereitstellt (ab 0.26.0, HP-035).

Ab 0.38.0 ist HA Panel stand-alone (Entscheidung Maintainer 24.11.2026): kein ShellyElevate, kein Stargate. Eine Funktion
gehört zu HA Panel, sobald die App sie meldet (``hardware.provides`` bzw. ``takes_over``); sonst gibt es sie nicht.
"""

from __future__ import annotations

from typing import Any

FUNCTIONS: tuple[str, ...] = ("start", "screen", "brightness", "lux", "proximity", "temperature", "humidity",
                              "relay", "input", "gestures", "battery", "camera")


def providers(dev: dict[str, Any]) -> dict[str, str | None]:
    """Anbieter je Funktion: ``hapanel`` oder None."""
    hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
    provides = set(hw.get("provides") or []) | set(dev.get("takes_over") or [])
    return {f: "hapanel" if f in provides else None for f in FUNCTIONS}
