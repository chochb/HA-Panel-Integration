"""Prüfergebnisse als HA-Reparaturen: eine Meldung je Dashboard.

Die Kennung enthält einen Fingerabdruck der Befunde. Ignoriert man eine Meldung, bleibt sie
ausgeblendet, bis sich die Befunde ändern (dann entsteht eine neue Meldung).
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .analyzer import legacy_key
from .const import DOMAIN, PANEL_URL_PATH
from .devices import display_name
from .i18n import text

PROBLEM_LEVELS = ("unsupported", "partial")
MAX_LINES = 40
# Elemente, die der Fix-Dialog auch als Ganzes entfernen kann (Abschnitte/Ansichten bewusst nicht)
WHOLE_KINDS = ("card", "badge")


def finding_key(f: dict[str, Any]) -> str:
    """Stabile, sprachunabhängige Kennung eines Befunds (für „Ignorieren“)."""
    return f.get("key") or f"{f['where']}|{f['message']}"


def problem_entries(analysis: dict[str, Any], ignored: set[str] | None = None, levels: tuple[str, ...] = PROBLEM_LEVELS) -> list[dict[str, Any]]:
    """Knoten mit eigenen, nicht ignorierten Befunden der gewünschten Stufen, in Dashboard-Reihenfolge."""
    out: list[dict[str, Any]] = []
    ign = ignored or set()

    def walk(node: dict[str, Any]) -> None:
        own = [
            f for f in node["findings"]
            if f["level"] in levels and finding_key(f) not in ign and not ("msg" in f and legacy_key(f) in ign)
        ]
        if own:
            out.append({"node": node, "findings": own})
        for child in node["children"]:
            walk(child)

    walk(analysis["tree"])
    return out


def position(config: dict[str, Any] | None, path: list, lang: str | None) -> str:
    """Lesbare Lage eines Elements (Ansicht, Nr.), um gleich benannte Einträge zu unterscheiden."""
    parts: list[str] = []
    try:
        view = config["views"][path[1]]  # type: ignore[index]
        parts.append(str(view.get("title") or view.get("path") or text(lang, "label_view", idx=path[1] + 1)))
    except (IndexError, KeyError, TypeError):
        pass
    idx = [p for p in path if isinstance(p, int)]
    if len(idx) > 1:
        parts.append(text(lang, "position_no", n=idx[-1] + 1))
    return ", ".join(parts) or ".".join(map(str, path))


def findings_markdown(entries: list[dict[str, Any]], lang: str | None = None, config: dict[str, Any] | None = None) -> str:
    """Befundliste der Meldung; gleich benannte Elemente bekommen ihre Lage dazu (z. B. „Arbeitszimmer, Nr. 2“)."""
    lines = []
    counts: dict[str, int] = {}
    for e in entries:
        counts[e["node"]["label"]] = counts.get(e["node"]["label"], 0) + 1
    for e in entries[:MAX_LINES]:
        n = e["node"]
        label = n["label"]
        if counts[label] > 1 and n.get("path"):
            label = f"{label} ({position(config, n['path'], lang)})"
        msgs = "; ".join(f["message"] for f in e["findings"])
        lines.append(f"- **{label}** ({text(lang, 'level_' + n['level'])}): {msgs}")
    if len(entries) > MAX_LINES:
        lines.append("- " + text(lang, "more_findings", n=len(entries) - MAX_LINES))
    return "\n".join(lines)


def _fingerprint(entries: list[dict[str, Any]]) -> str:
    raw = json.dumps([[e["node"]["where"], [finding_key(f) for f in e["findings"]]] for e in entries], ensure_ascii=False)
    return hashlib.sha1(raw.encode()).hexdigest()[:10]


def panel_link(dev_id: str | None) -> str:
    """Pfad zur Seite „Wanddisplays“, mit vorausgewähltem Display."""
    return f"/{PANEL_URL_PATH}" + (f"?device={dev_id}" if dev_id else "")


@callback
def async_sync(
    hass: HomeAssistant,
    results: dict[str, dict[str, Any]],
    devices: dict[str, dict[str, Any]],
    titles: dict[str, str],
    ignored: dict[str, set[str]],
) -> None:
    """Reparaturen an die aktuellen Prüfergebnisse angleichen."""
    wanted: dict[str, dict[str, Any]] = {}
    for dev_id, res in results.items():
        analysis = res.get("analysis")
        url = res.get("dashboard")
        if not analysis or not url:
            continue
        entries = problem_entries(analysis, ignored.get(url))
        name = display_name(hass, dev_id, devices.get(dev_id))
        if not entries:
            continue
        issue_id = f"dashboard_{url}_{_fingerprint(entries)}"
        if issue_id in wanted:
            wanted[issue_id]["displays"].append(name)
            wanted[issue_id]["dev_ids"].append(dev_id)
            continue
        fixable = any(
            (e["node"]["kind"] in WHOLE_KINDS and e["node"]["path"]) or any(f.get("target") for f in e["findings"])
            for e in entries
        )
        wanted[issue_id] = {"url": url, "entries": entries, "displays": [name], "dev_ids": [dev_id], "app_version": analysis.get("app_version"),
                            "fixable": fixable, "config": res.get("config")}

    reg = ir.async_get(hass)
    for (domain, issue_id) in list(reg.issues):
        if domain == DOMAIN and issue_id.startswith("dashboard_") and issue_id not in wanted:
            ir.async_delete_issue(hass, DOMAIN, issue_id)

    for issue_id, w in wanted.items():
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            is_fixable=w["fixable"],
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="dashboard_problems" if w["fixable"] else "dashboard_problems_manual",
            translation_placeholders={
                "dashboard": titles.get(w["url"], w["url"]),
                "count": str(len(w["entries"])),
                "displays": ", ".join(sorted(w["displays"])),
                "app_version": str(w["app_version"]),
                "findings": findings_markdown(w["entries"], hass.config.language, w["config"]),
                "link": panel_link(sorted(w["dev_ids"])[0]),
            },
            data={"url_path": w["url"], "device_id": sorted(w["dev_ids"])[0]},
        )
