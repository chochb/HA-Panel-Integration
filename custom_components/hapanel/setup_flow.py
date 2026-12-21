"""HA Panel auf einem Display einrichten (ab 0.35.0, HP-038).

Gemeinsame Schritte für die Reparatur „HA Panel einrichten“ (Kandidat aus der Integration „shelly“,
onboard.py) und die Optionen der Integration („Display einrichten“ per IP):
1. adb: Port 5555 erreichbar? Sonst Anleitung (adb über die Shelly-Firmware einschalten) und erneut prüfen. Ab 3.1.8b3
   ist der Port im Formular wählbar (z. B. 5556 neben Glassworks); das Display übernimmt ihn als Einstellung „adb-Port“.
2. Freigabe: Verbindung mit dem eigenen Schlüssel, bis zu 60 s auf „Immer zulassen“ am Display warten.
3. Dashboard wählen (Vorschlag: Name des Bereichs bzw. Displays).
4. Installieren (installer.async_install mit host): APK, Startbildschirm und Rechte, Port 5555 dauerhaft, Zugang und
   Schlüssel. Danach schaltet die App adb im Betrieb aus (HP-047, Rückfall der App nach 30 min ohne HA).
5. Ab 0.53.0 (HP-088): Shelly-Eintrag des Displays deaktivieren (Abfrage); Entitäts-IDs und Nutzer danach über die
   Reparatur „Wechsel von Shelly abschließen“ (migrate.py), sobald sich die App angemeldet hat.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.repairs import RepairsFlow
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import issue_registry as ir

from .checker import builtin_panels, dashboard_title, dashboard_urls
from .const import DOMAIN
from .i18n import text

PAIR_TIMEOUT = 60.0


class StandaloneSteps:
    """Schritte adb → pair → dashboard → install; braucht host, title, area und _finish()."""

    host: str
    title: str
    area: str | None = None
    dashboard: str | None = None
    _task: Any = None
    _pair_task: Any = None
    _error: str | None = None
    _adb_error: str | None = None
    _pair_failed_shown = False
    _fw_note: str | None = None  # ab 3.1.1b8: Hinweis zur Shelly-Firmware (fw_guard.py), einmal je Ablauf gelesen

    def _ph(self) -> dict[str, str]:
        return {"display": self.title or self.host, "ip": self.host, "fw_note": self._fw_note or ""}

    def _finish(self) -> FlowResult:  # pragma: no cover – je Flow
        raise NotImplementedError

    def _adb_schema(self) -> vol.Schema:
        from homeassistant.helpers.selector import NumberSelector, NumberSelectorConfig, NumberSelectorMode  # noqa: PLC0415

        from . import adb  # noqa: PLC0415

        return vol.Schema({vol.Optional("port", default=adb.port_for(self.host)): NumberSelector(
            NumberSelectorConfig(min=adb.PORT_MIN, max=adb.PORT_MAX, step=1, mode=NumberSelectorMode.BOX))})

    async def async_step_adb(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Port prüfen; nicht erreichbar → Anleitung zeigen, Absenden prüft erneut."""
        from . import adb

        if user_input is not None and "port" in user_input:
            try:
                adb.set_setup_port(self.host, adb.valid_port(user_input.get("port")))
            except (TypeError, ValueError):
                return self.async_show_form(step_id="adb", data_schema=self._adb_schema(), errors={"port": "invalid_port"},
                                            description_placeholders=self._ph())
        if not await adb.async_port_open(self.host):
            if self._fw_note is None:
                from . import fw_guard

                self._fw_note = fw_guard.setup_note(self.hass.config.language, await fw_guard.async_firmware(self.hass, self.host))
            errors = {"base": "unreachable"} if user_input is not None else {}
            return self.async_show_form(step_id="adb", data_schema=self._adb_schema(), errors=errors, description_placeholders=self._ph())
        self._pair_task = None
        return await self.async_step_pair()

    async def async_step_pair(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Eigenen Schlüssel freigeben lassen (Abfrage „USB-Debugging zulassen?“ am Display)."""
        from . import adb

        if self._pair_task is None:
            async def _run() -> None:
                state = await adb.async_check(self.hass, self.host, auth_timeout=PAIR_TIMEOUT)
                self._adb_error = None if state == "ok" else state

            self._pair_task = self.hass.async_create_task(_run())
        if not self._pair_task.done():
            return self.async_show_progress(step_id="pair", progress_action="pair", progress_task=self._pair_task,
                                            description_placeholders=self._ph())
        return self.async_show_progress_done(next_step_id="pair_failed" if self._adb_error else "dashboard")

    async def async_step_pair_failed(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Nicht freigegeben: erneut versuchen (zurück zu adb)."""
        # Nach „progress_done“ reicht HA die Eingabe des vorigen Formulars weiter: nur nach eigenem Formular auswerten
        if user_input is None or not self._pair_failed_shown:
            self._pair_failed_shown = True
            return self.async_show_form(step_id="pair_failed", data_schema=vol.Schema({}),
                                        description_placeholders={**self._ph(), "state": self._adb_error or "?"})
        self._pair_task = None
        self._pair_failed_shown = False
        return await self.async_step_adb()

    async def async_step_dashboard(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        choices: dict[str, str] = {}
        names: dict[str, str] = {}
        # ab 1.4.0: Übersicht (automatisches Dashboard, von der Integration berechnet)
        names["home"] = text(self.hass.config.language, "dash_overview")
        choices["home"] = f"{names['home']} (home)"
        for url in [*builtin_panels(self.hass), *dashboard_urls(self.hass)]:
            names[url] = dashboard_title(self.hass, url)
            choices[url] = f"{names[url]} ({url})"
        if not choices:
            return self.async_abort(reason="no_dashboard")
        if not user_input or "dashboard" not in user_input:  # auch weitergereichte Eingabe nach „progress_done“
            hints = [h.lower() for h in (self.area, self.title) if h]
            # Bereich bzw. Name im Dashboard-Titel oder Dashboard-Titel im Namen („Wall Display Küche“ → „Küche“)
            default = next((u for h in hints for u, t in choices.items() if h in t.lower() or names[u].lower() in h), next(iter(choices)))
            return self.async_show_form(
                step_id="dashboard",
                data_schema=vol.Schema({vol.Required("dashboard", default=default): vol.In(dict(sorted(choices.items(), key=lambda kv: kv[1])))}),
                description_placeholders=self._ph(),
            )
        self.dashboard = user_input["dashboard"]
        return await self.async_step_install()

    async def async_step_install(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import installer

        if self._task is None:
            async def _run() -> None:
                try:
                    await installer.async_install(self.hass, self.host, self.dashboard, title=self.title)
                except Exception as err:  # noqa: BLE001 – Fehler im Dialog zeigen
                    self._error = str(err) or type(err).__name__

            self._task = self.hass.async_create_task(_run())
        if not self._task.done():
            return self.async_show_progress(step_id="install", progress_action="install", progress_task=self._task,
                                            description_placeholders=self._ph())
        return self.async_show_progress_done(next_step_id="failed" if self._error else "done")

    async def async_step_done(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Ab 0.53.0 (HP-088): Gibt es das Display in der Shelly-Integration, deren Eintrag deaktivieren (Abfrage)."""
        from . import onboard

        cand = next((c for c in onboard.candidates(self.hass) if c["host"] == self.host), None)
        if cand is None:
            return self._finish()
        if user_input is None or "disable_shelly" not in user_input:  # auch weitergereichte Eingabe nach „progress_done“
            return self.async_show_form(step_id="done", data_schema=vol.Schema({vol.Optional("disable_shelly", default=True): bool}),
                                        description_placeholders={**self._ph(), "shelly": cand["title"]})
        if user_input["disable_shelly"]:
            from homeassistant.config_entries import ConfigEntryDisabler

            await self.hass.config_entries.async_set_disabled_by(cand["entry_id"], ConfigEntryDisabler.USER)
        return self._finish()

    async def async_step_failed(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        return self.async_abort(reason="install_failed", description_placeholders={**self._ph(), "error": self._error or "?"})


class StandaloneFixFlow(StandaloneSteps, RepairsFlow):
    """Reparatur „HA Panel einrichten“ zu einem Wall Display der Integration „shelly“."""

    def __init__(self, issue_id: str, shelly_entry_id: str) -> None:
        # eigenes Attribut: HA setzt issue_id selbst, direktes Setzen ist ab 2026.12 veraltet (HP-142)
        self._issue = issue_id
        self.shelly_entry_id = shelly_entry_id
        self.host = ""
        self.title = ""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        from . import onboard

        cand = next((c for c in onboard.candidates(self.hass) if c["entry_id"] == self.shelly_entry_id), None)
        if cand is None:
            return self.async_abort(reason="missing")
        self.host, self.title, self.area = cand["host"], cand["title"], cand["area"]
        return await self.async_step_adb()

    def _finish(self) -> FlowResult:
        ir.async_delete_issue(self.hass, DOMAIN, self._issue)
        return self.async_create_entry(data={})
