"""Beheben-Dialog der Reparatur „Dashboard-Probleme“: Karten als Kachel ersetzen oder entfernen."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv, issue_registry as ir

from . import analyzer
from .const import DOMAIN
from .checker import async_load_dashboard, dashboard_title, get_checker, lovelace_dashboards
from .i18n import text
from .issues import WHOLE_KINDS, dashboard_link, findings_markdown, position, problem_entries


def _position(config: dict[str, Any], path: list, lang: str | None) -> str:
    return position(config, path, lang)


async def async_create_fix_flow(hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None) -> RepairsFlow:
    if issue_id.startswith("pending_"):
        return ApprovalFixFlow(issue_id, (data or {}).get("device_id", ""))
    if issue_id.startswith("elevate_"):
        return ElevateFixFlow(issue_id, (data or {}).get("device_id", ""))
    if issue_id.startswith("setup_"):
        return SetupFixFlow(issue_id, (data or {}).get("entry_id", ""))
    return DashboardFixFlow(issue_id, (data or {}).get("url_path", ""), (data or {}).get("device_id"))


class DashboardFixFlow(RepairsFlow):
    """Auswahl je Karte; gespeichert wird mit Sicherung, danach wird neu geprüft."""

    def __init__(self, issue_id: str, url_path: str, device_id: str | None = None) -> None:
        self.issue_id = issue_id
        self.device_id = device_id
        self.url_path = url_path
        self.config: dict[str, Any] | None = None
        self.replace: dict[str, tuple[list, dict]] = {}
        self.remove: dict[str, list] = {}

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """HA startet den Dialog mit den Meldungsdaten – direkt zur Auswahl."""
        return await self.async_step_select()

    async def async_step_select(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        hass = self.hass
        if user_input is None:
            self.config = await async_load_dashboard(hass, self.url_path)
            if self.config is None:
                return self.async_abort(reason="missing")
            caps = get_checker(hass).caps_for(self.device_id)
            if caps is None:
                return self.async_abort(reason="missing")
            lang = hass.config.language
            analysis = analyzer.analyze(self.config, self.url_path, caps, set(get_checker(hass).icons), lang)
            entries = problem_entries(analysis, get_checker(hass).ignored.get(self.url_path))
            opt_replace: dict[str, str] = {}
            opt_remove: dict[str, str] = {}
            names = [e["node"]["label"] for e in entries]
            for e in entries:
                node = e["node"]
                label = node["label"]
                if names.count(label) > 1:
                    label = f"{label} ({_position(self.config, node['path'], lang)})"
                if node["kind"] in WHOLE_KINDS and node["path"]:
                    key = f"{node['where']}|ganz"
                    self.remove[key] = node["path"]
                    opt_remove[key] = text(lang, "remove_whole", label=label)
                for f in e["findings"]:
                    if not f.get("target"):
                        continue
                    if f.get("replacement"):
                        self.replace[f["where"]] = (f["target"], f["replacement"])
                        opt_replace[f["where"]] = label
                    else:
                        key = f"{f['where']}|{len(self.remove)}"
                        self.remove[key] = f["target"]
                        opt_remove[key] = f"{label}: {f['message']}"
            if not opt_replace and not opt_remove:
                return self.async_abort(
                    reason="nothing_fixable",
                    description_placeholders={"findings": findings_markdown(entries, lang, self.config), "link": dashboard_link(self.url_path)},
                )
            schema: dict[Any, Any] = {}
            if opt_replace:
                schema[vol.Optional("replace", default=list(opt_replace))] = cv.multi_select(opt_replace)
            if opt_remove:
                schema[vol.Optional("remove", default=[])] = cv.multi_select(opt_remove)
            schema[vol.Optional("ignore", default=False)] = bool
            return self.async_show_form(
                step_id="select",
                data_schema=vol.Schema(schema),
                description_placeholders={
                    "dashboard": dashboard_title(hass, self.url_path),
                    "findings": findings_markdown(entries, lang, self.config),
                    "link": dashboard_link(self.url_path),
                },
            )

        if user_input.get("ignore"):
            ir.async_ignore_issue(hass, DOMAIN, self.issue_id, True)
            return self.async_abort(reason="ignored")
        targets = [self.remove[k] for k in user_input.get("remove", []) if k in self.remove]
        repl = [{"path": self.replace[k][0], "card": self.replace[k][1]} for k in user_input.get("replace", []) if k in self.replace]
        if not targets and not repl:
            return self.async_abort(reason="nothing_selected")
        from .backups import async_save_backup

        await async_save_backup(hass, self.url_path, self.config, dashboard_title(hass, self.url_path), "vor Reparatur")
        cleaned = analyzer.apply_removals(self.config, targets, repl)
        await lovelace_dashboards(hass)[self.url_path].async_save(cleaned)
        return self.async_create_entry(data={})


class ElevateFixFlow(RepairsFlow):
    """ShellyElevate-Einstellungen anpassen, die HA Panel behindern (Bestätigen → set_settings)."""

    def __init__(self, issue_id: str, device_id: str) -> None:
        self.issue_id = issue_id
        self.device_id = device_id

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import elevate
        from .const import SIGNAL_DEVICE_UPDATE
        from .devices import get_hub
        from homeassistant.helpers.dispatcher import async_dispatcher_send

        hub = get_hub(self.hass)
        dev = hub.devices.get(self.device_id)
        if dev is None:
            return self.async_abort(reason="missing")
        if user_input is None:
            issue = ir.async_get(self.hass).async_get_issue(DOMAIN, self.issue_id)
            ph = dict(issue.translation_placeholders or {}) if issue else {}
            return self.async_show_form(step_id="confirm", data_schema=vol.Schema({}), description_placeholders=ph)
        res = await elevate.async_fix(self.hass, dev)
        if "error" in res:
            return self.async_abort(reason="elevate_failed", description_placeholders={"error": res["error"]})
        # neu prüfen: Meldung verschwindet, sobald die ShellyElevate-Integration den neuen Stand hat
        hub.elevate.pop(self.device_id, None)
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, self.device_id)
        return self.async_create_entry(data={})


class ApprovalFixFlow(RepairsFlow):
    """Vorgemerkte Anmeldung eines Displays freigeben oder ablehnen (approval.py)."""

    def __init__(self, issue_id: str, device_id: str) -> None:
        self.issue_id = issue_id
        self.device_id = device_id

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from .devices import get_hub

        if self.device_id not in get_hub(self.hass).pending:
            return self.async_abort(reason="missing")
        issue = ir.async_get(self.hass).async_get_issue(DOMAIN, self.issue_id)
        ph = dict(issue.translation_placeholders or {}) if issue else {}
        return self.async_show_menu(step_id="init", menu_options=["approve", "reject"], description_placeholders=ph)

    async def async_step_approve(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from .devices import get_hub

        if not await get_hub(self.hass).async_approve(self.device_id):
            return self.async_abort(reason="missing")
        return self.async_create_entry(data={})

    async def async_step_reject(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from .devices import get_hub

        if not get_hub(self.hass).reject(self.device_id):
            return self.async_abort(reason="missing")
        return self.async_create_entry(data={})


class SetupFixFlow(RepairsFlow):
    """HA Panel auf einem ShellyElevate-Display einrichten (onboard.py): ggf. adb einschalten, Dashboard, installieren."""

    def __init__(self, issue_id: str, entry_id: str) -> None:
        self.issue_id = issue_id
        self.entry_id = entry_id
        self.dashboard: str | None = None
        self._task: Any = None
        self._error: str | None = None

    def _entry(self) -> Any:
        from .elevate import ELEVATE_DOMAIN

        e = self.hass.config_entries.async_get_entry(self.entry_id)
        return e if e is not None and e.domain == ELEVATE_DOMAIN else None

    def _ph(self) -> dict[str, str]:
        from . import onboard

        e = self._entry()
        return {"display": onboard.display_title(self.hass, e) if e else "?", "ip": (e.data.get("host") if e else None) or "?"}

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import onboard

        e = self._entry()
        if e is None:
            return self.async_abort(reason="missing")
        if onboard.adb_of(e) is None:
            return await self.async_step_adb()
        return await self.async_step_dashboard()

    async def async_step_adb(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import onboard

        e = self._entry()
        if e is None:
            return self.async_abort(reason="missing")
        if user_input is None:
            return self.async_show_form(step_id="adb", data_schema=vol.Schema({}), description_placeholders=self._ph())
        if not await onboard.async_enable_adb(self.hass, e):
            return self.async_abort(reason="adb_failed", description_placeholders=self._ph())
        return await self.async_step_dashboard()

    async def async_step_dashboard(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import onboard

        e = self._entry()
        if e is None:
            return self.async_abort(reason="missing")
        choices: dict[str, str] = {}
        for url, dash in lovelace_dashboards(self.hass).items():
            if url:
                choices[url] = f"{(getattr(dash, 'config', None) or {}).get('title') or url} ({url})"
        if not choices:
            return self.async_abort(reason="no_dashboard")
        if user_input is None:
            area = (onboard.area_name(self.hass, e) or "").lower()
            default = next((u for u, t in choices.items() if area and (area in t.lower() or area in u.lower())), next(iter(choices)))
            return self.async_show_form(
                step_id="dashboard", data_schema=vol.Schema({vol.Required("dashboard", default=default): vol.In(dict(sorted(choices.items(), key=lambda kv: kv[1])))}),
                description_placeholders=self._ph(),
            )
        self.dashboard = user_input["dashboard"]
        return await self.async_step_install()

    async def async_step_install(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import installer, onboard

        if self._task is None:
            e = self._entry()
            dev = onboard.se_device(self.hass, e) if e else None
            if dev is None:
                return self.async_abort(reason="missing")

            async def _run() -> None:
                try:
                    await installer.async_install(self.hass, dev.id, self.dashboard)
                except Exception as err:  # noqa: BLE001 – Fehler im Dialog zeigen
                    self._error = str(err) or type(err).__name__

            self._task = self.hass.async_create_task(_run())
        if not self._task.done():
            return self.async_show_progress(step_id="install", progress_action="install", progress_task=self._task,
                                            description_placeholders=self._ph())
        return self.async_show_progress_done(next_step_id="failed" if self._error else "done")

    async def async_step_done(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
        return self.async_create_entry(data={})

    async def async_step_failed(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        return self.async_abort(reason="install_failed", description_placeholders={**self._ph(), "error": self._error or "?"})
