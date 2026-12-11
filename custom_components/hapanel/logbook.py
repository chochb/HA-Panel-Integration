"""Logbuch-Zeilen für das Ablaufprotokoll (ab 2.4.7b8, HP-127): „Bildschirm eingeschaltet durch Annäherung“."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.logbook import LOGBOOK_ENTRY_ENTITY_ID, LOGBOOK_ENTRY_MESSAGE, LOGBOOK_ENTRY_NAME
from homeassistant.core import Event, HomeAssistant, callback

from .const import DOMAIN
from .i18n import M, lang_of, render
from .trace import EVENT


def message(data: dict[str, Any], lang: str) -> str:
    """Text der Zeile, z. B. „eingeschaltet durch Annäherung“ (Thermostat mit Detail: „geändert (21 °C) durch …“)."""
    what = render(M(f"trace_{data.get('kind')}_{data.get('state')}"), lang)
    if data.get("kind") == "action":
        # „Bedienung am Display“; im Logbuch der Entität: „eingeschaltet ausgelöst durch <Display> Bedienung am Display“
        return what
    detail = data.get("detail")
    if detail and data.get("kind") == "setting":
        # „off → on“ in der Sprache von HA: an/aus
        detail = " → ".join(render(M(f"trace_val_{v}"), lang) if v in ("on", "off") else v for v in str(detail).split(" → "))
    if detail:
        what = f"{what} ({detail})"
    return render(M("trace_by", what=what, cause=render(M(f"trace_cause_{data.get('cause') or 'app'}"), lang)), lang)


@callback
def _display(hass: HomeAssistant, dev_id: Any) -> str:
    """Name des Displays, wenn es keine Entität gibt (z. B. Schoner ohne Schalter)."""
    if not dev_id:
        return "HA Panel"
    from .devices import display_name, get_hub  # noqa: PLC0415

    return display_name(hass, dev_id, get_hub(hass).devices.get(dev_id))


def async_describe_events(hass: HomeAssistant, async_describe_event: Callable[[str, str, Callable[[Event], dict[str, str]]], None]) -> None:
    @callback
    def describe(event: Event) -> dict[str, str]:
        data = event.data
        lang = lang_of(hass.config.language)
        if "entity_id" in data:
            # Ereignisse vor 3.0.0rc6 (in der Datenbank): Zeile an der Entität wie bisher
            entity_id = data["entity_id"]
            st = hass.states.get(entity_id) if entity_id and data.get("kind") != "action" else None
            out = {LOGBOOK_ENTRY_NAME: st.name if st else _display(hass, data.get("device_id")), LOGBOOK_ENTRY_MESSAGE: message(dict(data), lang)}
            if st:
                out[LOGBOOK_ENTRY_ENTITY_ID] = entity_id
            return out
        # ab 3.0.0rc6: Name = Display und Auslöser, damit „Was ist passiert“ bei der Zustandsänderung beides nennt
        name = _display(hass, data.get("device_id"))
        if data.get("kind") != "action":
            name = f"{name} · {render(M(f'trace_cause_{data.get('cause') or 'app'}'), lang)}"
        return {LOGBOOK_ENTRY_NAME: name, LOGBOOK_ENTRY_MESSAGE: message(dict(data), lang)}

    async_describe_event(DOMAIN, EVENT, describe)
