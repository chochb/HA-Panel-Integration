"""Einrichtung von HA Panel: ein Eintrag; Displays per IP über die Optionen (ab 0.35.0, HP-038)."""

from __future__ import annotations

import ipaddress
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import SelectOptionDict, SelectSelector, SelectSelectorConfig, SelectSelectorMode

from .const import DOMAIN
from .dist import CONF_APK_SOURCE, CONF_APK_SOURCE_BETA, DEFAULT_APK_SOURCE
from .setup_flow import StandaloneSteps


class HaPanelConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ein einziger Eintrag; Displays kommen über die App-Anmeldung bzw. die Einrichtung dazu."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="HA Panel", data={})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return HaPanelOptionsFlow()


class HaPanelOptionsFlow(StandaloneSteps, OptionsFlow):
    """Optionen: Quelle für neue App-Versionen (dist.py, ab 0.27.0); Display einrichten (ab 0.35.0)."""

    def __init__(self) -> None:
        self.host = ""
        self.title = ""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="init", menu_options=["source", "add_display"])

    async def async_step_source(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data={**self.config_entry.options,
                                                 CONF_APK_SOURCE: (user_input.get(CONF_APK_SOURCE) or "").strip(),
                                                 CONF_APK_SOURCE_BETA: (user_input.get(CONF_APK_SOURCE_BETA) or "").strip()})
        opts = self.config_entry.options
        return self.async_show_form(step_id="source", data_schema=vol.Schema({
            vol.Optional(CONF_APK_SOURCE, description={"suggested_value": opts.get(CONF_APK_SOURCE, DEFAULT_APK_SOURCE)}): str,
            # ab 0.57.0: Beta-Kanal; leer = bei GitHub-Quelle automatisch Pre-Releases
            vol.Optional(CONF_APK_SOURCE_BETA, description={"suggested_value": opts.get(CONF_APK_SOURCE_BETA, "")}): str}),
            description_placeholders={"example_local": "http://192.0.2.10:8790/dist",
                                      "example_github": "https://github.com/chochb/HA-Panel/releases/latest/download"})

    async def async_step_add_display(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Display per IP (Vorschläge: Wall Displays der Integration „shelly“)."""
        from . import onboard

        cands = {c["host"]: c for c in onboard.candidates(self.hass)}
        errors: dict[str, str] = {}
        if user_input is not None:
            host = str(user_input.get("host") or "").strip()
            try:
                ipaddress.ip_address(host)
            except ValueError:
                errors["host"] = "invalid_host"
            else:
                cand = cands.get(host) or {}
                self.host = host
                self.title = str(user_input.get("name") or "").strip() or cand.get("title") or host
                self.area = cand.get("area")
                return await self.async_step_adb()
        options = [SelectOptionDict(value=h, label=f"{c['title']} ({h})") for h, c in cands.items()]
        return self.async_show_form(step_id="add_display", errors=errors, data_schema=vol.Schema({
            vol.Required("host"): SelectSelector(SelectSelectorConfig(options=options, custom_value=True, mode=SelectSelectorMode.DROPDOWN)),
            vol.Optional("name"): str,
        }))

    def _finish(self) -> ConfigFlowResult:
        return self.async_create_entry(data=dict(self.config_entry.options))
