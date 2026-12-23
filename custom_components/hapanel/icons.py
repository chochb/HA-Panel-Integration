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

from .const import DATA_AGENDA_URL, DATA_ICONS_URL, DATA_STATIC, STATIC_URL

_FRONTEND_DIR = Path(__file__).parent / "frontend"
_ICONS_JS = "hapanel-icons.js"
# ab 3.2.2b4: eigene Karte „Termine & To-dos“ (custom:hapanel-agenda-card), auf allen HA-Seiten geladen
_AGENDA_JS = "hapanel-agenda-card.js"


def _hash(name: str = _ICONS_JS) -> str:
    return hashlib.sha1((_FRONTEND_DIR / name).read_bytes()).hexdigest()[:10]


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
    agenda = await hass.async_add_executor_job(_hash, _AGENDA_JS)
    hass.data[DATA_AGENDA_URL] = f"{STATIC_URL}/{_AGENDA_JS}?v={agenda}"
    frontend.add_extra_js_url(hass, hass.data[DATA_AGENDA_URL])


@callback
def async_unregister(hass: HomeAssistant) -> None:
    """Skript entfernen (der statische Pfad bleibt bis zum Neustart bestehen)."""
    for key in (DATA_ICONS_URL, DATA_AGENDA_URL):
        if url := hass.data.pop(key, None):
            frontend.remove_extra_js_url(hass, url)
