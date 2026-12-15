"""Einrichtung von HA Panel (ab 0.35.0, HP-038; Assistent ab 3.0.0b2, Paket C / HP-122, HP-123, HP-128).

- Hub: ein Eintrag mit fester Kennung („hub“). Ohne Hub legt „Integration hinzufügen“ ihn an.
- Displays: als „Entdeckt“ (discovery.py: Wall Displays der Shelly-Integration, angemeldete Apps ohne Freigabe) oder von
  Hand über „Integration hinzufügen“ bei vorhandenem Hub (Auswahl bzw. IP). Der Assistent:
  Modellkarte → adb (Anleitung für dieses Modell) → Freigabe → Dashboard → Installieren (bzw. bei angemeldeter App:
  Freigeben) → warten bis verbunden → Funktionen (Werkseinstellungen je Typ, profile.py) → Übernahme der Shelly-Entitäten
  → Selbstprüfung (selfcheck.py) → fertig. Der Ablauf legt keinen eigenen Eintrag an (endet mit „display_ready“), das
  Display hängt am Hub.
"""

from __future__ import annotations

import asyncio
import ipaddress
import time
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryDisabler, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import SelectOptionDict, SelectSelector, SelectSelectorConfig, SelectSelectorMode

from .const import DOMAIN, HUB_UNIQUE_ID, hub_entries, model_name
from .dist import CONF_APK_SOURCE, CONF_APK_SOURCE_BETA, DEFAULT_APK_SOURCE
from .setup_flow import StandaloneSteps

ONLINE_TIMEOUT = 180.0  # s nach der Installation bzw. Freigabe, bis das Display verbunden sein muss
POLL = 2.0  # s zwischen zwei Blicken, ob das Display verbunden ist
SETTLE = 3.0  # s nach der Verbindung: Entitäten und Anbieter kommen mit der ersten Zustandsmeldung
TAKEOVER = ("take_over", "parallel", "disable")


class HaPanelConfigFlow(StandaloneSteps, ConfigFlow, domain=DOMAIN):
    """Hub anlegen; Displays über den Assistenten einrichten."""

    VERSION = 1

    def __init__(self) -> None:
        self.host = ""
        self.title = ""
        self.area: str | None = None
        self.mac = ""
        self.model: str | None = None
        self.kind = "tablet"
        self.source_kind = "ip"  # shelly | login | ip
        self.shelly_entry_id: str | None = None
        self.dev_id: str | None = None
        self._wait_task: Any = None
        self._functions_shown = False
        self._takeover_shown = False
        self._checks: list[dict[str, str]] | None = None

    # --- Hub ---

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if hub_entries(self.hass):
            return await self.async_step_pick()
        if user_input is not None:
            await self.async_set_unique_id(HUB_UNIQUE_ID)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="HA Panel", data={})
        return self.async_show_form(step_id="user")

    # --- Display wählen (von Hand) bzw. entdeckt ---

    async def async_step_pick(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Display auswählen: entdeckte (Shelly, angemeldete Apps) oder IP eintippen."""
        from . import onboard
        from .approval import PENDING
        from .devices import get_hub

        hub = get_hub(self.hass)
        choices: dict[str, dict[str, Any]] = {}
        for dev_id, p in hub.pending.items():
            if p["kind"] == PENDING:
                info = p["info"]
                net = info.get("network") or {}
                choices[f"login:{dev_id}"] = {"kind": "login", "device_id": dev_id, "title": _login_title(info, dev_id),
                                              "model": info.get("model"), "host": net.get("ip") or "", "mac": net.get("mac") or ""}
        for cand in onboard.candidates(self.hass):
            if not onboard.has_panel_at(hub, cand["host"], cand["mac"]):
                choices[f"shelly:{cand['host']}"] = {"kind": "shelly", "host": cand["host"], "mac": cand["mac"], "title": cand["title"],
                                                     "area": cand["area"], "shelly_entry_id": cand["entry_id"], "model": cand.get("model")}
        errors: dict[str, str] = {}
        if user_input is not None:
            sel = str(user_input.get("display") or "").strip()
            data = choices.get(sel)
            if data is None:
                try:
                    ipaddress.ip_address(sel)
                except ValueError:
                    errors["display"] = "invalid_host"
                else:
                    data = {"kind": "ip", "host": sel, "title": str(user_input.get("name") or "").strip() or sel}
            if data is not None:
                key = data.get("mac") or data.get("device_id") or data["host"]
                await self.async_set_unique_id(_uid(key), raise_on_progress=False)
                self._abort_if_unique_id_configured()
                self._load(data)
                return await self.async_step_card()
        options = [SelectOptionDict(value=k, label=f"{d['title']} ({d.get('host') or '?'})") for k, d in choices.items()]
        return self.async_show_form(step_id="pick", errors=errors, data_schema=vol.Schema({
            vol.Required("display"): SelectSelector(SelectSelectorConfig(options=options, custom_value=True, mode=SelectSelectorMode.DROPDOWN)),
            vol.Optional("name"): str,
        }))

    async def async_step_integration_discovery(self, discovery_info: dict[str, Any]) -> ConfigFlowResult:
        if not hub_entries(self.hass):
            return self.async_abort(reason="no_hub")
        await self.async_set_unique_id(_uid(discovery_info["key"]))
        self._abort_if_unique_id_configured()
        self._load(discovery_info)
        self.context["hp_kind"] = self.source_kind
        self.context["title_placeholders"] = {"name": self.title}
        return await self.async_step_card()

    def _load(self, data: dict[str, Any]) -> None:
        from .discovery import kind_of

        self.source_kind = data.get("kind") or "ip"
        self.host = data.get("host") or ""
        self.mac = data.get("mac") or ""
        self.title = data.get("title") or self.host
        self.area = data.get("area")
        self.model = data.get("model")
        self.shelly_entry_id = data.get("shelly_entry_id")
        self.dev_id = data.get("device_id")
        self.kind = "shelly" if self.source_kind == "shelly" else kind_of(self.model) if self.model else "tablet"

    def _lang(self) -> str:
        return self.hass.config.language

    def _ph(self) -> dict[str, str]:
        from .i18n import text

        return {"display": self.title or self.host, "ip": self.host or "?", "guide": text(self._lang(), f"onb_adb_{self.kind}"),
                "fw_note": self._fw_note or ""}

    # --- Modellkarte ---

    async def async_step_card(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Was HA Panel auf diesem Modell ersetzt, was bleibt, wie es zurückgeht (HP-122)."""
        from .i18n import text

        if user_input is None:
            lang = self._lang()
            return self.async_show_form(step_id="card", data_schema=vol.Schema({}), description_placeholders={
                **self._ph(),
                "model": (model_name(self.model) or self.model) if self.model else text(lang, "onb_model_unknown"),
                "replaces": text(lang, f"onb_card_{self.kind}_replaces"),
                "stays": text(lang, f"onb_card_{self.kind}_stays"),
                "back": text(lang, f"onb_card_{self.kind}_back"),
                "limits": text(lang, f"onb_card_{self.kind}_limits"),
            })
        # ab jetzt nicht mehr zurückziehen (discovery.async_withdraw), auch wenn die App kurz trennt
        self.context["hp_busy"] = True
        if self.source_kind == "login":
            return await self.async_step_login()
        return await self.async_step_adb()

    # --- angemeldete App: freigeben ---

    async def async_step_login(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="login", menu_options=["approve", "reject"], description_placeholders=self._ph())

    async def async_step_approve(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        from .devices import get_hub

        if not self.dev_id or not await get_hub(self.hass).async_approve(self.dev_id):
            return self.async_abort(reason="missing_login", description_placeholders=self._ph())
        return await self.async_step_wait()

    async def async_step_reject(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        from .devices import get_hub

        if self.dev_id:
            get_hub(self.hass).reject(self.dev_id)
        return self.async_abort(reason="rejected", description_placeholders=self._ph())

    # --- nach der Installation: warten, Funktionen, Übernahme, Selbstprüfung ---

    async def async_step_done(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Installiert (StandaloneSteps.async_step_install): Meldung ruht, dann auf die App warten."""
        from . import onboard

        for k in (self.shelly_entry_id, self.host):
            if k:
                onboard.mark_installed(k)
        return await self.async_step_wait()

    def _find_device(self) -> str | None:
        from homeassistant.helpers import device_registry as dr

        from .devices import get_hub

        hub = get_hub(self.hass)
        if self.dev_id and self.dev_id in hub.online:
            return self.dev_id
        mac = dr.format_mac(self.mac) if self.mac else ""
        for dev_id, dev in hub.devices.items():
            net = dev.get("network") or {}
            if dev_id not in hub.online:
                continue
            if (mac and net.get("mac") and dr.format_mac(net["mac"]) == mac) or (self.host and net.get("ip") == self.host):
                return dev_id
        return None

    def _settled(self, dev_id: str) -> bool:
        from .checker import get_checker
        from .devices import get_hub

        dev = get_hub(self.hass).devices.get(dev_id) or {}
        res = get_checker(self.hass).results.get(dev_id) or {}
        return isinstance(dev.get("providers"), dict) and ("analysis" in res or "error" in res)

    async def async_step_wait(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._wait_task is None:
            async def _run() -> None:
                end = time.monotonic() + ONLINE_TIMEOUT
                while time.monotonic() < end:
                    found = self._find_device()
                    if found:
                        self.dev_id = found
                        # Ausstattung und Anbieter (Funktionen, Selbstprüfung) kommen mit den ersten Meldungen der App
                        # und die Prüfung des Dashboards gegen dieses Display (bis zu 20 s)
                        settle = time.monotonic() + 7 * SETTLE
                        await asyncio.sleep(SETTLE)
                        while time.monotonic() < settle and not self._settled(found):
                            await asyncio.sleep(POLL)
                        return
                    await asyncio.sleep(POLL)

            self._wait_task = self.hass.async_create_task(_run())
        if not self._wait_task.done():
            return self.async_show_progress(step_id="wait", progress_action="wait", progress_task=self._wait_task,
                                            description_placeholders=self._ph())
        return self.async_show_progress_done(next_step_id="functions" if self._find_device() else "not_online")

    async def async_step_not_online(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_abort(reason="not_online", description_placeholders=self._ph())

    async def async_step_functions(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Werkseinstellungen je Modelltyp (HP-123), abwählbar."""
        from . import profile
        from .devices import get_hub

        hub = get_hub(self.hass)
        if not self.dev_id:
            return await self.async_step_not_online()
        opts = profile.options(hub, self.dev_id)
        if not opts:
            return await self.async_step_takeover()
        # nach „progress_done“ reicht HA eine frühere Eingabe weiter: nur nach eigenem Formular auswerten
        if user_input is None or not self._functions_shown:
            self._functions_shown = True
            return self.async_show_form(step_id="functions", description_placeholders=self._ph(),
                                        data_schema=vol.Schema({vol.Optional(k, default=v): bool for k, v in opts.items()}))
        await profile.async_apply(hub, self.dev_id, {k: bool(user_input.get(k, False)) for k in opts})
        return await self.async_step_takeover()

    async def async_step_takeover(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Shelly-Gegenstück: Entitäts-IDs übernehmen (Empfehlung), parallel betreiben oder nur deaktivieren."""
        from . import migrate
        from .devices import get_hub

        hub = get_hub(self.hass)
        dev = hub.devices.get(self.dev_id or "") or {}
        pair = None if dev.get("shelly_done") else migrate.shelly_counterpart(self.hass, dev.get("network") or {})
        if pair is None:
            return await self.async_step_selfcheck()
        entry, sdev = pair
        mapping = migrate.entity_map(self.hass, sdev.id, self.dev_id or "")
        modes = [m for m in TAKEOVER if m != "take_over" or mapping]
        if user_input is None or not self._takeover_shown or user_input.get("mode") not in modes:
            self._takeover_shown = True
            rows = "\n".join(f"- `{s}` → `{p}`" for s, p in mapping.items()) or "- –"
            users = "\n".join(f"- {c}" for c in migrate.consumers(self.hass, list(mapping))) or "- –"
            return self.async_show_form(step_id="takeover", description_placeholders={
                **self._ph(), "shelly": entry.title, "map": rows, "users": users},
                data_schema=vol.Schema({vol.Required("mode", default=modes[0]): SelectSelector(SelectSelectorConfig(
                    options=modes, translation_key="takeover", mode=SelectSelectorMode.LIST))}))
        mode = user_input["mode"]
        if mode in ("take_over", "disable") and not entry.disabled_by:
            await self.hass.config_entries.async_set_disabled_by(entry.entry_id, ConfigEntryDisabler.USER)
        if mode == "take_over" and mapping:
            dev["id_swap"] = [*(dev.get("id_swap") or []), *migrate.take_over_ids(self.hass, mapping)]
        dev["shelly_done"] = True
        hub._save()  # noqa: SLF001 – Gerätedaten wie in devices.py
        migrate.async_sync(self.hass)
        return await self.async_step_selfcheck()

    async def async_step_selfcheck(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Selbstprüfung (HP-128); „Erneut prüfen“ wiederholt sie, sonst fertig."""
        from . import selfcheck

        if not self.dev_id:
            return await self.async_step_not_online()
        if self._checks is not None and user_input is not None and not user_input.get("again"):
            return self.async_abort(reason="display_ready", description_placeholders=self._ph())
        self._checks = await selfcheck.async_run(self.hass, self.dev_id)
        return self.async_show_form(step_id="selfcheck", description_placeholders={
            **self._ph(), "result": selfcheck.markdown(self._checks, self._lang())},
            data_schema=vol.Schema({vol.Optional("again", default=False): bool}))

    def _finish(self) -> ConfigFlowResult:  # pragma: no cover – Assistent endet über die Selbstprüfung
        return self.async_abort(reason="display_ready", description_placeholders=self._ph())

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return HaPanelOptionsFlow()


def _uid(key: str) -> str:
    from .discovery import uid

    return uid(key)


def _login_title(info: dict[str, Any], dev_id: str) -> str:
    from .const import device_label

    return device_label((info.get("name") or dev_id).split(" · ")[0]) or dev_id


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
