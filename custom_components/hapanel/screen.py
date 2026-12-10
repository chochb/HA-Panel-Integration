"""Bildschirm des Displays (Funktion „screen“): gemeinsame Basis der Entitäten.

Zustand meldet die App per device/state „screen“ ({available, enabled, on, brightness, delay, wake_proximity,
wake_touch, keep_awake}); Befehle gehen als Auftrag set_screen. Nicht verfügbar, solange die App keinen
Zustand gemeldet hat (getrennt oder App ohne Bildschirmsteuerung).
"""

from __future__ import annotations

from typing import Any

from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN
from .devices import DeviceError
from .entity import DisplayEntity


# Zoom-Stufen (ab 0.39.0, HP-050): Breite in CSS-Pixeln wie im Browser; Dichte = Pixel · 160 / Breite
# Zoom (ab 0.44.0, HP-083): Faktor der Systemdichte in 5-%-Stufen; bedienbar nur mit mindestens einer Spalte
# von 240 CSS-px (ab 0.44.1; eine Abschnittsspalte hat sonst 320) und ohne Dichte unter 1,0 (CSS-Breite höchstens Pixelbreite)
ZOOM_MIN_PCT, ZOOM_MAX_PCT, ZOOM_STEP_PCT = 50, 200, 5
ZOOM_MIN_CSS = 240  # ab 0.44.1: unter einer Spalte (320) noch bedienbar, Karten werden schmaler


def css_width(px: int | None, dpi: int | None) -> int | None:
    """CSS-Breite des Displays bei einer Dichte (dpi); None ohne Pixelbreite."""
    if not px or not dpi:
        return None
    return round(px * 160 / dpi)


def sections_columns(width: int | None) -> int | None:
    """Spalten einer Abschnittsansicht wie hui-sections-view (min. 320 CSS-px, Abstand 8 bzw. 32 ab 600 px, max. 4)."""
    if not width:
        return None
    gap = 8 if width <= 600 else 32
    return max(1, min(4, (width + gap) // (320 + gap)))


class ScreenEntity(DisplayEntity):
    # Funktion für den Anbieter (HP-036): Bildschirm; Helligkeitsautomatik und ihre Eckwerte „brightness“
    _function = "screen"
    @property
    def _screen(self) -> dict[str, Any]:
        return self.hub.screen.get(self.dev_id) or {}

    @property
    def available(self) -> bool:
        return bool(self._screen.get("available"))

    @property
    def _app_available(self) -> bool:
        """Einstellungen der App selbst (Dichte, Zoom): nur Verbindung und gemeldeter Zustand, nicht die Bildschirmsteuerung (HP-050)."""
        return self.dev_id in self.hub.online and bool(self._screen)

    def _density_dpi(self) -> int | None:
        """Wirksame Dichte (App-eigene oder System)."""
        d = self._screen.get("density") or self._screen.get("system_density")
        return int(d) if d else None

    async def _send(self, **changes: Any) -> None:
        # ab 2.4.7b8 (HP-127): Dienstaufruf als Auslöser der folgenden Meldung der App merken (Logbuch, Verlauf)
        from . import trace  # noqa: PLC0415

        trace.get(self.hass).note(self.dev_id, "saver" if "saver" in changes else "screen", self._context)
        try:
            await self.hub.async_set_screen(self.dev_id, changes)
        except (LookupError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=err.key if isinstance(err, DeviceError) else "device_timeout" if isinstance(err, TimeoutError) else "device_unknown",
            ) from err
