"""Werkseinstellungen je Modelltyp (ab 3.0.0b2, Paket C / HP-123).

Der Einrichtungs-Assistent (config_flow.py) schlägt sie nach der ersten Anmeldung vor, jede Zeile abwählbar; die
Seitenleiste setzt ein Display damit „Auf Modell-Standard zurück“ (WS hapanel/config/profile).
Typen wie discovery.kind_of: shelly, nspanel, tablet. Nur Funktionen, die das Display hat, werden angeboten.

- proximity: Annäherungssensor weckt den Bildschirm
- saver: Bildschirmschoner an (Inhalt je Typ: Fotos zum Wetter bzw. Uhr auf kleinen Displays)
- battery: Akkuautomatik (nur mit Akku)
- thermostat: Thermostat lokal (nur mit Temperatursensor; aus, weil es Relais 1 schaltet)
Relais, Eingang und Tasten sind ohnehin an (Funktionen abwählen bleibt in der Seitenleiste); Android-Bildschirmruhe
schaltet die Integration bei Shelly und NSPanel beim Verbinden aus (devices.async_android_sleep_off).
"""

from __future__ import annotations

from typing import Any

from .entity import provided

PROFILES: dict[str, dict[str, bool]] = {
    "shelly": {"proximity": True, "saver": True, "battery": False, "thermostat": False},
    "nspanel": {"proximity": True, "saver": True, "battery": False, "thermostat": False},
    "tablet": {"proximity": True, "saver": True, "battery": True, "thermostat": False},
}
SAVER_CONTENT = {"shelly": "photos", "nspanel": "clock", "tablet": "photos"}
_NEEDS = {"proximity": "proximity", "battery": "battery", "thermostat": "temperature", "saver": None}


def kind(hub: Any, dev_id: str) -> str:
    from .discovery import kind_of

    dev = hub.devices.get(dev_id) or {}
    hw = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
    return kind_of(dev.get("model") or hw.get("model"))


def options(hub: Any, dev_id: str) -> dict[str, bool]:
    """Angebotene Werkseinstellungen mit Vorgabe (nur, was das Display hat)."""
    dev = hub.devices.get(dev_id) or {}
    # ohne bekannte Anbieter (App meldet sie erst nach der ersten Anmeldung) nichts Hardwareabhängiges vorschlagen
    known = isinstance(dev.get("providers"), dict)
    out: dict[str, bool] = {}
    for key, on in PROFILES[kind(hub, dev_id)].items():
        need = _NEEDS[key]
        if need is None or (known and provided(hub, dev_id, need)):
            out[key] = on
    return out


async def async_apply(hub: Any, dev_id: str, chosen: dict[str, bool]) -> list[str]:
    """Gewählte Werte setzen; liefert die gesetzten Schlüssel. Fehler einzelner Bereiche brechen nicht ab."""
    from .devices import DeviceError

    offered = options(hub, dev_id)
    done: list[str] = []
    for key, on in chosen.items():
        if key not in offered:
            continue
        try:
            if key == "proximity":
                target = "on" if on else "none"
                await hub.async_set_screen(dev_id, {"proximity_target": target, "proximity_action": "saver" if on else "none",
                                                    "wake_proximity": bool(on)})
            elif key == "saver":
                changes: dict[str, Any] = {"enabled": bool(on)}
                if on:
                    changes["content"] = SAVER_CONTENT[kind(hub, dev_id)]
                    if changes["content"] == "photos":
                        changes["photo_source"] = "weather"
                await hub.async_set_saver_config(dev_id, changes)
            elif key == "battery":
                await hub.async_set_battery_config(dev_id, {"enabled": bool(on)})
            elif key == "thermostat":
                await hub.async_set_thermostat_config(dev_id, {"enabled": bool(on)})
        except (DeviceError, ValueError, TypeError):
            continue
        done.append(key)
    return done


async def async_reset(hub: Any, dev_id: str) -> list[str]:
    """Auf Modell-Standard zurücksetzen (Seitenleiste)."""
    return await async_apply(hub, dev_id, options(hub, dev_id))
