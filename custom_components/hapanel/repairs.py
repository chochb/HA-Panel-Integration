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
from .checker import async_load_dashboard, dashboard_key, dashboard_title, get_checker, lovelace_dashboards
from .issues import WHOLE_KINDS, dashboard_link, finding_key, findings_markdown, position, problem_entries


def _position(config: dict[str, Any], path: list, lang: str | None) -> str:
    return position(config, path, lang)


async def async_create_fix_flow(hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None) -> RepairsFlow:
    if issue_id.startswith("pending_"):
        return ApprovalFixFlow(issue_id, (data or {}).get("device_id", ""))
    if issue_id.startswith("migrate_"):
        from .migrate import MigrateFixFlow

        return MigrateFixFlow(issue_id, (data or {}).get("device_id", ""))
    if issue_id.startswith("setup_shelly_"):
        from .setup_flow import StandaloneFixFlow

        return StandaloneFixFlow(issue_id, (data or {}).get("shelly_entry_id", ""))
    return DashboardFixFlow(issue_id, (data or {}).get("url_path", ""), (data or {}).get("device_id"))


class DashboardFixFlow(RepairsFlow):
    """Auswahl je Karte; gespeichert wird ohne eigene Sicherung (ab 0.25.0), danach wird neu geprüft.

    Ab 0.25.0: Prüfung wie checker.py mit Theme (sonst fehlt der Theme-Befund und die Anzahl im Titel weicht ab);
    einzelne Befunde per Mehrfachauswahl ignorierbar; Meldungen ohne automatische Lösung zeigen Schritt „manual“.
    """

    def __init__(self, issue_id: str, url_path: str, device_id: str | None = None) -> None:
        # eigenes Attribut: HA setzt issue_id selbst, direktes Setzen ist ab 2026.12 veraltet (HP-142)
        self._issue = issue_id
        self.device_id = device_id
        self.url_path = url_path
        self.config: dict[str, Any] | None = None
        self.replace: dict[str, tuple[list, dict]] = {}
        self.remove: dict[str, list] = {}
        # Auswahlschlüssel → Befund-Kennungen (finding_key); Ersetzen/Entfernen entfällt, wenn alle davon ignoriert werden
        self.option_keys: dict[str, set[str]] = {}
        # Ignorieren je Element (Schlüssel = where): Anzeige und zugehörige Befund-Kennungen
        self.ignore_opts: dict[str, str] = {}
        self.ignore_keys: dict[str, set[str]] = {}

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """HA startet den Dialog mit den Meldungsdaten – direkt zur Auswahl."""
        return await self.async_step_select()

    async def async_step_manual(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Nur Ignorieren (keine automatische Lösung); Auswertung wie „select“."""
        return await self.async_step_select(user_input)

    async def async_step_select(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from .devices import get_hub

        hass = self.hass
        checker = get_checker(hass)
        if user_input is None:
            self.config = await async_load_dashboard(hass, self.url_path)
            if self.config is None:
                return self.async_abort(reason="missing")
            caps = checker.caps_for(self.device_id)
            if caps is None:
                return self.async_abort(reason="missing")
            lang = hass.config.language
            theme = checker.theme_info((get_hub(hass).devices.get(self.device_id or "") or {}).get("theme"))
            analysis = analyzer.analyze(self.config, self.url_path, caps, set(checker.icons), lang, theme)
            entries = problem_entries(analysis, checker.ignored.get(self.url_path))
            opt_replace: dict[str, str] = {}
            opt_remove: dict[str, str] = {}
            names = [e["node"]["label"] for e in entries]
            for e in entries:
                node = e["node"]
                # Kurzbezeichnung: bei gleich benannten Elementen nur die Lage („Badezimmer, Nr. 1“), sie steht in der Liste vorn
                label = node["label"]
                if names.count(label) > 1 and node.get("path"):
                    label = _position(self.config, node["path"], lang)
                node_keys = {finding_key(f) for f in e["findings"]}
                self.ignore_opts[node["where"]] = label
                self.ignore_keys[node["where"]] = node_keys
                if node["kind"] in WHOLE_KINDS and node["path"]:
                    key = f"{node['where']}|ganz"
                    self.remove[key] = node["path"]
                    self.option_keys[key] = node_keys
                    opt_remove[key] = label
                for f in e["findings"]:
                    if not f.get("target"):
                        continue
                    if f.get("replacement"):
                        self.replace[f["where"]] = (f["target"], f["replacement"])
                        self.option_keys[f["where"]] = {finding_key(f)}
                        opt_replace[f["where"]] = label
                    else:
                        key = f"{f['where']}|{len(self.remove)}"
                        self.remove[key] = f["target"]
                        self.option_keys[key] = {finding_key(f)}
                        opt_remove[key] = f"{label}: {f['message']}"
            if not entries:
                return self.async_abort(reason="resolved")
            schema: dict[Any, Any] = {}
            if opt_replace:
                schema[vol.Optional("replace", default=list(opt_replace))] = cv.multi_select(opt_replace)
            if opt_remove:
                schema[vol.Optional("remove", default=[])] = cv.multi_select(opt_remove)
            schema[vol.Optional("ignore_items", default=[])] = cv.multi_select(self.ignore_opts)
            issue = ir.async_get(hass).async_get_issue(DOMAIN, self._issue)
            ph = dict(issue.translation_placeholders or {}) if issue else {}
            return self.async_show_form(
                step_id="select" if (opt_replace or opt_remove) else "manual",
                data_schema=vol.Schema(schema),
                description_placeholders={
                    "dashboard": dashboard_title(hass, self.url_path),
                    "findings": findings_markdown(entries, lang, self.config),
                    "link": dashboard_link(self.url_path),
                    "displays": ph.get("displays", ""),
                    "app_version": ph.get("app_version", ""),
                },
            )

        skip: set[str] = set()
        for k in user_input.get("ignore_items", []):
            skip |= self.ignore_keys.get(k, set())
        ign = sorted(skip)

        def wanted(k: str) -> bool:
            return not (self.option_keys.get(k) and self.option_keys[k] <= skip)

        targets = [self.remove[k] for k in user_input.get("remove", []) if k in self.remove and wanted(k)]
        repl = [{"path": self.replace[k][0], "card": self.replace[k][1]} for k in user_input.get("replace", []) if k in self.replace and wanted(k)]
        if not targets and not repl and not ign:
            return self.async_abort(reason="nothing_selected")
        if targets or repl:
            # ab 0.25.0 ohne eigene Sicherung (Entscheidung Maintainer): rückgängig über HA-Backup oder den Dashboard-Editor
            cleaned = analyzer.apply_removals(self.config, targets, repl)
            await lovelace_dashboards(hass)[dashboard_key(self.url_path)].async_save(cleaned)
        if ign:
            await checker.async_set_ignored(self.url_path, ign, True)
        return self.async_create_entry(data={})


class ApprovalFixFlow(RepairsFlow):
    """Vorgemerkte Anmeldung eines Displays freigeben oder ablehnen (approval.py)."""

    def __init__(self, issue_id: str, device_id: str) -> None:
        # eigenes Attribut: HA setzt issue_id selbst, direktes Setzen ist ab 2026.12 veraltet (HP-142)
        self._issue = issue_id
        self.device_id = device_id

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from .devices import get_hub

        if self.device_id not in get_hub(self.hass).pending:
            return self.async_abort(reason="missing")
        issue = ir.async_get(self.hass).async_get_issue(DOMAIN, self._issue)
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

