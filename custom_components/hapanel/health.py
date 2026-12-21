"""Absturz, sicherer Modus und fehlerhafte Karten eines Displays als Reparaturen (ab 3.1.3b6, Int#56).

Die App (ab 3.3.4b7) meldet per device/state „health“:
- ``crash``: letzter Absturz seit der letzten Meldung ({at, error, where, version}),
- ``safe_mode`` / ``safe_reason``: App startete nach mehreren Abstürzen ohne Dashboard,
- ``card_errors``: Karten, die beim Aufbau/Messen/Zeichnen scheiterten und als Fehlerkarte erscheinen.

Bisher blieb ein Absturz unsichtbar: die App war weg, der Stacktrace lag nur auf dem Display.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

WIKI_URL = "https://github.com/chochb/HA-Panel-Integration/wiki/Reporting-Issues"
CRASH = "app_crash_"
SAFE = "app_safe_mode_"
CARDS = "card_error_"


def _when(at: Any) -> str:
    try:
        return datetime.fromtimestamp(float(at), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except (TypeError, ValueError, OverflowError, OSError):
        return "?"


def cards_markdown(errors: list[Any]) -> str:
    """Kartenfehler als Liste für die Reparatur (höchstens 10)."""
    lines = []
    for e in errors[:10]:
        if not isinstance(e, dict):
            continue
        lines.append(f"- `{e.get('type') or '?'}` ({e.get('phase') or '?'}): {str(e.get('error') or '')[:200]}")
    if len(errors) > 10:
        lines.append(f"- … +{len(errors) - 10}")
    return "\n".join(lines)


@callback
def async_apply(hass: HomeAssistant, dev_id: str, name: str, health: dict[str, Any]) -> None:
    """Reparaturen eines Displays an die gemeldete Lage anpassen."""
    crash = health.get("crash")
    if isinstance(crash, dict):
        # bleibt stehen, bis sie ignoriert wird oder HA neu startet (der Absturz ist ja geschehen)
        ir.async_create_issue(hass, DOMAIN, CRASH + dev_id, is_fixable=False, is_persistent=False,
                              severity=ir.IssueSeverity.WARNING, translation_key="app_crash", learn_more_url=WIKI_URL,
                              translation_placeholders={"display": name, "when": _when(crash.get("at")),
                                                        "error": str(crash.get("error") or "?")[:300],
                                                        "where": str(crash.get("where") or "-")[:300],
                                                        "version": str(crash.get("version") or "?")})
    if health.get("safe_mode"):
        ir.async_create_issue(hass, DOMAIN, SAFE + dev_id, is_fixable=False, is_persistent=False,
                              severity=ir.IssueSeverity.ERROR, translation_key="app_safe_mode", learn_more_url=WIKI_URL,
                              translation_placeholders={"display": name,
                                                        "error": str(health.get("safe_reason") or "?")[:300]})
    else:
        ir.async_delete_issue(hass, DOMAIN, SAFE + dev_id)
    errors = health.get("card_errors")
    if isinstance(errors, list) and errors:
        ir.async_create_issue(hass, DOMAIN, CARDS + dev_id, is_fixable=False, is_persistent=False,
                              severity=ir.IssueSeverity.WARNING, translation_key="card_error", learn_more_url=WIKI_URL,
                              translation_placeholders={"display": name, "count": str(len(errors)),
                                                        "cards": cards_markdown(errors)})
    else:
        ir.async_delete_issue(hass, DOMAIN, CARDS + dev_id)


@callback
def async_clear(hass: HomeAssistant, dev_id: str) -> None:
    """Display entfernt: alle seine Reparaturen weg."""
    # ab 3.1.8b1: auch die Reparatur „eigenes Aktivwort“ (assist_satellite.REPAIR)
    for prefix in (CRASH, SAFE, CARDS, "custom_wake_word_"):
        ir.async_delete_issue(hass, DOMAIN, prefix + dev_id)
