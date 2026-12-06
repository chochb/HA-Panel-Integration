"""Abwählbare Funktionen eines Displays (ab 0.45.0, HP-086; Seitenleiste „HA Panel“, config_api.py).

Relais, Eingang, Tasten und Sensoren; abgewählte Funktionen verlieren ihre Entitäten und die App liest/meldet sie
nicht mehr. Gespeichert in devices[dev_id]["off"].
"""

from __future__ import annotations


from .entity import hw_buttons, hw_relays, provided

SENSORS = ("lux", "proximity", "temperature", "humidity", "camera")  # ab 2.1.1: camera


def features(hub, dev_id: str) -> list[str]:
    """Abwählbare Funktionen, die das Display hat (Reihenfolge wie im Formular)."""
    out = [f"relay_{i + 1}" for i in range(hw_relays(hub, dev_id))]
    buttons = hw_buttons(hub, dev_id)
    out += [b for b in buttons if b.startswith("input_")]
    if any(not b.startswith("input_") for b in buttons):
        out.append("buttons")
    out += [s for s in SENSORS if provided(hub, dev_id, s) and (hub.devices.get(dev_id) or {}).get("providers")]
    return out
