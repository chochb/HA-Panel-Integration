"""Einrichtung von HA Panel (Schritt 1: nur der Builder, ohne Geräte)."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback

from .const import DOMAIN
from .dist import CONF_APK_SOURCE


class HaPanelConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ein einziger Eintrag; Geräte (Displays) kommen in einem späteren Schritt dazu."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="HA Panel", data={})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return HaPanelOptionsFlow()


class HaPanelOptionsFlow(OptionsFlow):
    """Optionen (ab 0.27.0): Quelle für neue App-Versionen (dist.py)."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data={CONF_APK_SOURCE: (user_input.get(CONF_APK_SOURCE) or "").strip()})
        current = self.config_entry.options.get(CONF_APK_SOURCE, "")
        return self.async_show_form(step_id="init", data_schema=vol.Schema(
            {vol.Optional(CONF_APK_SOURCE, description={"suggested_value": current}): str}))
