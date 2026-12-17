"""Regelmäßige Prüfung: Dashboard je Display gegen die Fähigkeiten der App.

Geprüft wird beim Start, nach jeder Änderung an einem zugewiesenen Dashboard
(``lovelace_updated``), wenn sich ein Display anmeldet (z. B. neue App-Version) und täglich.
"""

from __future__ import annotations

import hashlib
import json

from datetime import timedelta
import logging
import os
import re
from collections.abc import Mapping
from typing import Any

from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import analyzer, issues
from .i18n import text
from .const import DATA_CHECKER, SIGNAL_DEVICE_UPDATE
from .devices import get_hub

_LOGGER = logging.getLogger(__name__)

CHECK_INTERVAL = timedelta(hours=24)
_ENTITY_RE = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")


def _has_strategy(cfg: Any) -> bool:
    """Strategie auf Dashboard-, Ansichts- oder Abschnittsebene (automatische Ansichten/Abschnitte)."""
    # the stored config may come as a read-only mapping (not a dict)
    if not isinstance(cfg, Mapping):
        return False
    if cfg.get("strategy") and not cfg.get("views"):
        return True
    for v in cfg.get("views") or []:
        if isinstance(v, Mapping) and (v.get("strategy") or any(isinstance(s, Mapping) and s.get("strategy") for s in v.get("sections") or [])):
            return True
    return False


def lovelace_dashboards(hass: HomeAssistant) -> dict[str | None, Any]:
    """Dashboards der Lovelace-Integration (Objekt ab 2024.x, früher dict)."""
    data = hass.data.get("lovelace")
    if data is None:
        return {}
    return getattr(data, "dashboards", None) or (data.get("dashboards", {}) if isinstance(data, dict) else {})


DEFAULT_DASHBOARD = "lovelace"
# HA's built-in panels the display renders from their strategy (like the Overview "home"), from 2.4.3b3 selectable (HA-Panel#15)
BUILTIN_PANELS = ("energy", "light", "climate", "security", "maintenance")
AUTO_URLS = ("home", *BUILTIN_PANELS)


def builtin_panels(hass: HomeAssistant) -> list[str]:
    """Built-in panels registered in this HA (energy only with the energy integration, light/climate/… from HA 2026.12)."""
    panels = hass.data.get("frontend_panels") or {}
    return [u for u in BUILTIN_PANELS if u in panels]


def dashboard_key(url_path: str | None) -> str | None:
    """Our key for a dashboard -> key in HA's dashboard table (the default dashboard is None there)."""
    return None if url_path in (None, "", DEFAULT_DASHBOARD) else url_path


def dashboard_urls(hass: HomeAssistant) -> list[str]:
    """All storage/YAML dashboards incl. the default one (as "lovelace"), from 2.4.1b6 (HA-Panel#15)."""
    return [u or DEFAULT_DASHBOARD for u in lovelace_dashboards(hass)]


def dashboard_title(hass: HomeAssistant, url_path: str) -> str:
    if url_path in AUTO_URLS:
        return text(hass.config.language, "dash_overview" if url_path == "home" else f"dash_{url_path}")
    dash = lovelace_dashboards(hass).get(dashboard_key(url_path))
    cfg = getattr(dash, "config", None) or {}
    if not cfg.get("title") and dashboard_key(url_path) is None:
        return text(hass.config.language, "dash_default")
    return cfg.get("title") or url_path


async def async_load_dashboard(hass: HomeAssistant, url_path: str) -> dict[str, Any] | None:
    """Konfiguration eines Dashboards laden; None, wenn es das Dashboard nicht gibt."""
    key = dashboard_key(url_path)
    dash = lovelace_dashboards(hass).get(key)
    if dash is None:
        return None
    try:
        return await dash.async_load(False)
    except Exception as err:  # noqa: BLE001 - ConfigNotFound u. a.: leeres Dashboard
        if type(err).__name__ == "ConfigNotFound":
            # default dashboard never taken over: the frontend shows the Overview strategy (as strategy/_raw does)
            return {"strategy": {"type": "home"}} if key is None else {"views": []}
        raise


class Checker:
    """Hält das letzte Prüfergebnis je Display."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.results: dict[str, dict[str, Any]] = {}
        self._unsubs: list[CALLBACK_TYPE] = []
        # ignorierte Befunde je Dashboard (Kennung siehe issues.finding_key)
        self.ignored: dict[str, set[str]] = {}
        self._store: Store = Store(hass, 1, "hapanel.ignored")
        # Fremdsymbole: Name -> {"viewBox": "...", "path": "..."}; aufgelöst im Browser (hapanel-icons.js)
        self.icons: dict[str, dict[str, str]] = {}
        self._icon_store: Store = Store(hass, 1, "hapanel.icons")
        self._missing_fired: frozenset[str] = frozenset()
        # Konfigurationen aller Dashboards (für Fremdsymbole auch nicht zugewiesener Dashboards, ab 0.8.5)
        self._dash_configs: dict[str, Any] = {}
        # CSS-Variablen, die HA-Frontend und installierte Karten auswerten (für die Theme-Prüfung, ab 0.8.6)
        self.known_vars: set[str] = set()
        self._loaded = False

    def theme_info(self, theme: Any) -> Any:
        """Theme-Stand eines Displays um die von HA ausgewerteten Variablen ergänzen."""
        if isinstance(theme, dict) and self.known_vars:
            return {**theme, "known_vars": self.known_vars}
        return theme

    def _scan_known_vars(self) -> set[str]:
        """var(--name) aus dem HA-Frontend (hass_frontend) und aus www (installierte Karten) sammeln."""
        found: set[str] = set()
        rx = re.compile(r"var\(\s*--([A-Za-z0-9_-]+)")
        roots: list[str] = []
        try:
            import hass_frontend  # noqa: PLC0415 - nur hier gebraucht

            roots.append(hass_frontend.where())
        except Exception:  # noqa: BLE001
            pass
        roots.append(self.hass.config.path("www"))
        for root in roots:
            for dirpath, _dirs, files in os.walk(root):
                for f in files:
                    if not f.endswith(".js"):
                        continue
                    try:
                        with open(os.path.join(dirpath, f), encoding="utf-8", errors="ignore") as fh:
                            found.update(rx.findall(fh.read()))
                    except OSError:
                        continue
        return found

    async def async_load(self) -> None:
        if self._loaded:
            return
        data = await self._store.async_load() or {}
        self.ignored = {url: set(keys) for url, keys in data.get("ignored", {}).items()}
        self.icons = (await self._icon_store.async_load() or {}).get("icons", {})
        try:
            self.known_vars = await self.hass.async_add_executor_job(self._scan_known_vars)
            _LOGGER.debug("Theme-Prüfung: %d CSS-Variablen aus HA-Frontend und www", len(self.known_vars))
        except Exception as err:  # noqa: BLE001 - Prüfung bleibt ohne Filter
            _LOGGER.warning("CSS-Variablen von HA nicht lesbar: %s", err)
        self._loaded = True

    def missing_icons(self) -> list[str]:
        """Fremdsymbole aller Dashboards (zugewiesene und auswählbare), deren Pfad noch fehlt.
        Alle, damit ein Display nach dem Umschalten auf ein anderes Dashboard sofort die echten Symbole zeigt."""
        used: set[str] = set()
        from_templates: set[str] = set()
        configs = [res.get("config") for res in self.results.values()] + list(self._dash_configs.values())
        for cfg in configs:
            used |= analyzer.custom_icons(cfg)
            used |= self._entity_icons(cfg)
            from_templates |= analyzer.template_icons(cfg)
        # Vorlagen: nur Namen aus Symbolsätzen, die sonst schon vorkommen (feste Symbole, Entitäten, gespeicherte) –
        # so landen keine Zufallstreffer wie „states:x“ in der Liste
        sets = {i.split(":", 1)[0] for i in used | set(self.icons)}
        used |= {i for i in from_templates if i.split(":", 1)[0] in sets}
        return sorted(used - set(self.icons))

    async def _resolved(self, url: str) -> dict[str, Any] | None:
        """Ansichten eines automatischen Dashboards, wie die Integration sie dem Display schickt."""
        from .strategy import get_engine  # noqa: PLC0415

        owner = await self.hass.auth.async_get_owner()
        if owner is None:
            return None
        res = await get_engine(self.hass).async_resolve(owner, None, url, self.hass.config.language)
        return res.get("config")

    async def async_refresh_dashboards(self, url: str | None = None) -> None:
        """Konfiguration aller (bzw. eines) Dashboards für die Symbolsuche laden; Fehler einzelner Dashboards übergehen."""
        urls = [url] if url else dashboard_urls(self.hass)
        for u in urls:
            try:
                cfg = await async_load_dashboard(self.hass, u)
            except Exception as err:  # noqa: BLE001 - z. B. YAML-Dashboard mit Fehler
                _LOGGER.debug("Dashboard %s für Symbolsuche nicht ladbar: %s", u, err)
                continue
            if cfg is None:
                self._dash_configs.pop(u, None)
            else:
                self._dash_configs[u] = cfg

    def _entity_icons(self, config: Any) -> set[str]:
        """Fremdsymbole, die Entitäten des Dashboards selbst tragen (Attribut icon, z. B. aus dem Entitätsregister)."""
        found: set[str] = set()

        def walk(o: Any) -> None:
            if isinstance(o, dict):
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
            elif isinstance(o, str) and _ENTITY_RE.match(o):
                st = self.hass.states.get(o)
                icon = st.attributes.get("icon") if st else None
                if isinstance(icon, str) and ":" in icon and not icon.startswith("mdi:"):
                    found.add(icon.strip())

        walk(config)
        return found

    async def async_store_icons(self, icons: dict[str, dict[str, str]]) -> int:
        """Aufgelöste Symbole speichern, neu prüfen und den Displays Bescheid geben."""
        await self.async_load()
        new = {k: v for k, v in icons.items() if v.get("path") and self.icons.get(k) != v}
        if not new:
            return 0
        self.icons.update(new)
        await self._icon_store.async_save({"icons": self.icons})
        hub = get_hub(self.hass)
        for send in list(hub.online.values()):
            try:
                send({"type": "icons_updated", "names": sorted(new)})
            except Exception:  # noqa: BLE001 - Verbindung kann gerade zugehen
                pass
        await self.async_check_all()
        return len(new)

    @callback
    def _fire_missing(self) -> None:
        """Offene Browser mit Admin-Konto (hapanel-icons.js) auffordern, fehlende Symbole aufzulösen."""
        missing = frozenset(self.missing_icons())
        if missing and missing != self._missing_fired:
            self.hass.bus.async_fire("hapanel_icons_missing", {"icons": sorted(missing)})
        self._missing_fired = missing

    async def _migrate_ignored(self, url: str, analysis: dict[str, Any]) -> None:
        """Ignorierte Befunde mit alter Kennung (Ort + deutscher Text) auf die sprachunabhängige umstellen."""
        ign = self.ignored.get(url)
        if not ign:
            return
        changed = False
        stack = [analysis["tree"]]
        while stack:
            node = stack.pop()
            stack.extend(node["children"])
            for f in node["findings"]:
                old = analyzer.legacy_key(f)
                if old in ign and f["key"] not in ign:
                    ign.discard(old)
                    ign.add(f["key"])
                    changed = True
        if changed:
            await self._store.async_save({"ignored": {u: sorted(k) for u, k in self.ignored.items() if k}})

    async def async_set_ignored(self, url: str, keys: list[str], ignored: bool) -> None:
        """Befunde ignorieren bzw. wieder anzeigen; danach neu prüfen (Sensor, Reparaturen)."""
        await self.async_load()
        cur = self.ignored.setdefault(url, set())
        if ignored:
            cur.update(keys)
        else:
            cur.difference_update(keys)
        await self._store.async_save({"ignored": {u: sorted(k) for u, k in self.ignored.items() if k}})
        for dev_id, dev in get_hub(self.hass).devices.items():
            if dev.get("target") == url:
                await self.async_check(dev_id)

    def caps_for(self, dev_id: str | None) -> dict[str, Any] | None:
        """Fähigkeiten, die das Display selbst meldet (ab App 0.16); ohne sie keine Prüfung."""
        dev = get_hub(self.hass).devices.get(dev_id or "", {})
        caps = dev.get("capabilities")
        if isinstance(caps, dict) and isinstance(caps.get("cards"), dict):
            return caps
        return None

    @callback
    def async_start(self) -> None:
        self._unsubs.append(self.hass.bus.async_listen("lovelace_updated", self._on_lovelace_updated))
        self._unsubs.append(async_track_time_interval(self.hass, self._on_interval, CHECK_INTERVAL))
        self._unsubs.append(async_dispatcher_connect(self.hass, SIGNAL_DEVICE_UPDATE, self._on_device_update))

    @callback
    def async_stop(self) -> None:
        while self._unsubs:
            self._unsubs.pop()()

    @callback
    def _on_lovelace_updated(self, event: Event) -> None:
        url = event.data.get("url_path") or DEFAULT_DASHBOARD
        checked = False
        for dev_id, dev in get_hub(self.hass).devices.items():
            if dev.get("target") == url:
                self.hass.async_create_task(self.async_check(dev_id))
                checked = True
        if not checked and url:
            self.hass.async_create_task(self._refresh_one(url))

    async def _refresh_one(self, url: str) -> None:
        """Nicht zugewiesenes Dashboard geändert: nur die Symbolsuche nachziehen."""
        await self.async_refresh_dashboards(url)
        self._fire_missing()

    async def _on_interval(self, _now: Any) -> None:
        await self.async_check_all()

    @callback
    def _on_device_update(self, dev_id: str) -> None:
        # nur prüfen, wenn sich Soll-Dashboard oder App-Version gegenüber der letzten Prüfung geändert haben
        dev = get_hub(self.hass).devices.get(dev_id, {})
        last = self.results.get(dev_id)
        if (
            last is None
            or last.get("dashboard") != dev.get("target")
            or last.get("device_app_version") != dev.get("app_version")
            or last.get("caps_hash") != _caps_hash(dev.get("capabilities"))
            or last.get("theme_hash") != _caps_hash(dev.get("theme"))
        ):
            self.hass.async_create_task(self.async_check(dev_id))
        else:
            # Verbinden/Trennen ändert, welche Displays Reparaturen erzeugen (ab 2.2.1b2)
            self._sync_issues()

    async def async_check_all(self) -> None:
        await self.async_load()
        await self.async_refresh_dashboards()
        hub = get_hub(self.hass)
        await hub.async_load()
        for dev_id in list(hub.devices):
            await self.async_check(dev_id)

    async def async_check(self, dev_id: str) -> dict[str, Any] | None:
        await self.async_load()
        hub = get_hub(self.hass)
        dev = hub.devices.get(dev_id)
        if dev is None:
            return None
        url = dev.get("target") or ""
        result: dict[str, Any] = {
            "dashboard": url,
            "device_app_version": dev.get("app_version"),
            "caps_hash": _caps_hash(dev.get("capabilities")),
            "theme_hash": _caps_hash(dev.get("theme")),
            "theme": dev.get("theme"),
            "checked": dt_util.utcnow().isoformat(),
        }
        try:
            caps = self.caps_for(dev_id)
            config = await async_load_dashboard(self.hass, url) if url and caps and url not in AUTO_URLS else None
            # ab 1.4.0: automatische Dashboards (Übersicht, Strategien) wie das Display prüfen: die berechneten Ansichten
            if caps and url and (url in AUTO_URLS or _has_strategy(config)):
                config = await self._resolved(url)
                result["auto"] = True   # ab 1.4.0b9: nicht editierbar → keine Reparatur, Befunde nur in der Seitenleiste
                if config is not None and _has_strategy(config) and not config.get("views"):
                    raise RuntimeError("automatic dashboard not resolved")   # never report "strategies unsupported" for it
            if caps is None:
                result["error_msg"] = ["error_no_caps", {}]
                result["error"] = text(self.hass.config.language, "error_no_caps")
            elif config is None:
                lang = self.hass.config.language
                # Code + Parameter gespeichert, damit die Meldung den Text in der Benutzersprache zeigen kann
                result["error_msg"] = ["error_no_dashboard", {}] if not url else ["error_dashboard_missing", {"url": url}]
                result["error"] = text(lang, result["error_msg"][0], **result["error_msg"][1])
            else:
                analysis = analyzer.analyze(config, url, caps, set(self.icons), self.hass.config.language, self.theme_info(dev.get("theme")),
                                            auto=bool(result.get("auto")))
                # ab 3.1.4b3: kann eine neuere App (anderes Display, z. B. im Beta-Kanal) den Befund schon, steht es dabei
                newer = analyzer.newer_caps(hub.devices, caps.get("app_version") or dev.get("app_version"))
                if newer is not None:
                    try:
                        later = analyzer.analyze(config, url, newer[1], set(self.icons), self.hass.config.language,
                                                 self.theme_info(dev.get("theme")), auto=bool(result.get("auto")))
                        analyzer.mark_newer(analysis, later, newer[0], self.hass.config.language)
                    except Exception as err:  # noqa: BLE001 - nur Zusatzhinweis
                        _LOGGER.debug("Vergleich mit App %s fehlgeschlagen: %s", newer[0], err)
                await self._migrate_ignored(url, analysis)
                result["analysis"] = analysis
                result["config"] = config
        except Exception as err:  # noqa: BLE001 - Prüfung darf nie die Integration stören
            _LOGGER.warning("Prüfung für %s fehlgeschlagen: %s", dev_id, err)
            result["error"] = str(err)
        self.results[dev_id] = result
        async_dispatcher_send(self.hass, f"{SIGNAL_DEVICE_UPDATE}_result", dev_id)
        self._sync_issues()
        self._fire_missing()
        return result

    @callback
    def _sync_issues(self) -> None:
        hub = get_hub(self.hass)
        titles = {r["dashboard"]: dashboard_title(self.hass, r["dashboard"]) for r in self.results.values() if r.get("dashboard")}
        issues.async_sync(self.hass, self.results, hub.devices, titles, self.ignored, _active_devices(hub))


def get_checker(hass: HomeAssistant) -> Checker:
    if DATA_CHECKER not in hass.data:
        hass.data[DATA_CHECKER] = Checker(hass)
    return hass.data[DATA_CHECKER]


ACTIVE_GRACE = timedelta(hours=1)


def _active_devices(hub: Any) -> set[str]:
    """Displays, deren Prüfergebnis als Reparatur zählt: verbunden oder in der letzten Stunde gesehen."""
    now = dt_util.utcnow()
    out: set[str] = set()
    for dev_id, dev in hub.devices.items():
        if dev_id in hub.online:
            out.add(dev_id)
            continue
        seen = dt_util.parse_datetime(dev.get("last_seen") or "") if isinstance(dev.get("last_seen"), str) else None
        if seen is not None and now - seen < ACTIVE_GRACE:
            out.add(dev_id)
    return out


def _caps_hash(caps: Any) -> str | None:
    """Kurzer Fingerabdruck der gemeldeten Fähigkeiten (Neuprüfung, wenn sie sich ändern)."""
    if not isinstance(caps, dict):
        return None
    return hashlib.sha1(json.dumps(caps, sort_keys=True).encode()).hexdigest()[:12]
