"""Hilfsskript für Fremdsymbole (ios:, phu: …) auf allen HA-Seiten registrieren.

Das Skript läuft im Browser eines Admins, fragt die Integration nach fehlenden Symbolen
(hapanel/icons/missing), löst sie über die geladenen Symbolsätze auf und speichert sie
(hapanel/icons/store). Die App holt die Pfade über hapanel/icons/get.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback

from .const import DATA_ICONS_URL, DATA_STATIC, STATIC_URL

_FRONTEND_DIR = Path(__file__).parent / "frontend"
_ICONS_JS = "hapanel-icons.js"


def _hash() -> str:
    return hashlib.sha1((_FRONTEND_DIR / _ICONS_JS).read_bytes()).hexdigest()[:10]


async def async_register(hass: HomeAssistant) -> None:
    """Statischen Pfad (einmalig) und Skript registrieren."""
    if not hass.data.get(DATA_STATIC):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(_FRONTEND_DIR), cache_headers=False)]
        )
        hass.data[DATA_STATIC] = True
    version = await hass.async_add_executor_job(_hash)
    hass.data[DATA_ICONS_URL] = f"{STATIC_URL}/{_ICONS_JS}?v={version}"
    frontend.add_extra_js_url(hass, hass.data[DATA_ICONS_URL])


@callback
def async_unregister(hass: HomeAssistant) -> None:
    """Skript entfernen (der statische Pfad bleibt bis zum Neustart bestehen)."""
    if url := hass.data.pop(DATA_ICONS_URL, None):
        frontend.remove_extra_js_url(hass, url)
