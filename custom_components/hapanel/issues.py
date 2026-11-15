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

from .const import DOMAIN

PROBLEM_LEVELS = ("unsupported", "partial")
LEVEL_TEXT = {"unsupported": "geht nicht", "partial": "teilweise", "superfluous": "überflüssig", "ok": "geht"}
MAX_LINES = 40


def finding_key(f: dict[str, Any]) -> str:
    """Stabile Kennung eines Befunds (für „Ignorieren“)."""
    return f"{f['where']}|{f['message']}"


def problem_entries(analysis: dict[str, Any], ignored: set[str] | None = None, levels: tuple[str, ...] = PROBLEM_LEVELS) -> list[dict[str, Any]]:
    """Knoten mit eigenen, nicht ignorierten Befunden der gewünschten Stufen, in Dashboard-Reihenfolge."""
    out: list[dict[str, Any]] = []
    ign = ignored or set()

    def walk(node: dict[str, Any]) -> None:
        own = [f for f in node["findings"] if f["level"] in levels and finding_key(f) not in ign]
        if own:
            out.append({"node": node, "findings": own})
        for child in node["children"]:
            walk(child)

    walk(analysis["tree"])
    return out


def findings_markdown(entries: list[dict[str, Any]]) -> str:
    lines = []
    for e in entries[:MAX_LINES]:
        n = e["node"]
        msgs = "; ".join(f["message"] for f in e["findings"])
        lines.append(f"- **{n['label']}** ({LEVEL_TEXT.get(n['level'], n['level'])}): {msgs}")
    if len(entries) > MAX_LINES:
        lines.append(f"- … und {len(entries) - MAX_LINES} weitere")
    return "\n".join(lines)


def _fingerprint(entries: list[dict[str, Any]]) -> str:
    raw = json.dumps([[e["node"]["where"], [f["message"] for f in e["findings"]]] for e in entries], ensure_ascii=False)
    return hashlib.sha1(raw.encode()).hexdigest()[:10]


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
        name = (devices.get(dev_id, {}).get("name") or dev_id).split(" · ")[0]
        if not entries:
            continue
        issue_id = f"dashboard_{url}_{_fingerprint(entries)}"
        if issue_id in wanted:
            wanted[issue_id]["displays"].append(name)
            continue
        fixable = any(f.get("target") for e in entries for f in e["findings"])
        wanted[issue_id] = {"url": url, "entries": entries, "displays": [name], "app_version": analysis.get("app_version"), "fixable": fixable}

    reg = ir.async_get(hass)
    for (domain, issue_id) in list(reg.issues):
        if domain == DOMAIN and issue_id not in wanted:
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
                "findings": findings_markdown(w["entries"]),
            },
            data={"url_path": w["url"]},
        )
