"""Builder-Panel in der Seitenleiste registrieren."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback

from .i18n import text
from .const import (
    DATA_STATIC,
    PANEL_COMPONENT,
    PANEL_ICON,
    PANEL_URL_PATH,
    STATIC_URL,
)

_FRONTEND_DIR = Path(__file__).parent / "frontend"
_MODULE = "hapanel-builder.js"
_ICONS_JS = "hapanel-icons.js"


def _module_hash(name: str = _MODULE) -> str:
    return hashlib.sha1((_FRONTEND_DIR / name).read_bytes()).hexdigest()[:10]


async def async_register(hass: HomeAssistant) -> None:
    """Statischen Pfad (einmalig) und Panel registrieren."""
    if not hass.data.get(DATA_STATIC):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(_FRONTEND_DIR), cache_headers=False)]
        )
        hass.data[DATA_STATIC] = True
    version = await hass.async_add_executor_job(_module_hash)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL_PATH,
        webcomponent_name=PANEL_COMPONENT,
        # Seitenleiste: HA übersetzt Titel eigener Panels nicht je Benutzer -> Systemsprache (die Seite selbst folgt dem Profil)
        sidebar_title=text(hass.config.language, "panel_title"),
        sidebar_icon=PANEL_ICON,
        module_url=f"{STATIC_URL}/{_MODULE}?v={version}",
        require_admin=True,
        config={},
    )
    # Hilfsskript auf allen HA-Seiten: löst Fremdsymbole (ios:, phu: …) für die Displays auf
    icons_version = await hass.async_add_executor_job(_module_hash, _ICONS_JS)
    hass.data[f"{DATA_STATIC}_icons"] = f"{STATIC_URL}/{_ICONS_JS}?v={icons_version}"
    frontend.add_extra_js_url(hass, hass.data[f"{DATA_STATIC}_icons"])


@callback
def async_unregister(hass: HomeAssistant) -> None:
    """Panel entfernen (der statische Pfad bleibt bis zum Neustart bestehen)."""
    frontend.async_remove_panel(hass, PANEL_URL_PATH)
    if url := hass.data.pop(f"{DATA_STATIC}_icons", None):
        frontend.remove_extra_js_url(hass, url)

