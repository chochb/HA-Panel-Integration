"""Builder-Panel in der Seitenleiste registrieren."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback

from .const import (
    DATA_STATIC,
    PANEL_COMPONENT,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL_PATH,
    STATIC_URL,
)

_FRONTEND_DIR = Path(__file__).parent / "frontend"
_MODULE = "hapanel-builder.js"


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
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        module_url=f"{STATIC_URL}/{_MODULE}?v={version}",
        require_admin=True,
        config={},
    )


@callback
def async_unregister(hass: HomeAssistant) -> None:
    """Panel entfernen (der statische Pfad bleibt bis zum Neustart bestehen)."""
    frontend.async_remove_panel(hass, PANEL_URL_PATH)

