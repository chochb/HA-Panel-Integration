"""Selbstprüfung eines Displays (ab 3.0.0b2, Paket C / HP-128).

Läuft am Ende des Einrichtungs-Assistenten (config_flow.py) und per Knopf „Selbsttest“ unter System › Diagnose
(WS hapanel/config/selfcheck). Nur lesend: nichts wird geschaltet.
Je Prüfpunkt {key, state, detail}; state ok | warn | fail | skip (nicht prüfbar bzw. nicht eingerichtet).
Texte: messages/<sprache>.json, Schlüssel sc_<key> (Name) und sc_<key>_<state> (Hinweis, „So beheben“).
"""

from __future__ import annotations

import time
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

OK, WARN, FAIL, SKIP = "ok", "warn", "fail", "skip"
CLOCK_TOLERANCE = 120  # s Abweichung der Uhr
SLOW_MS = 1500  # Antwortzeit, ab der die Verbindung als langsam gilt
REPORT_TIMEOUT = 15.0  # s für den Hardware-Bericht der App


def _item(key: str, state: str, detail: str = "") -> dict[str, str]:
    return {"key": key, "state": state, "detail": detail}


async def async_run(hass: HomeAssistant, dev_id: str) -> list[dict[str, str]]:
    from . import presence as presence_mod
    from .checker import get_checker
    from .devices import DeviceError, get_hub
    from .entity import provided

    hub = get_hub(hass)
    dev = hub.devices.get(dev_id) or {}
    out: list[dict[str, str]] = []

    # 1. Verbindung und Antwortzeit (Hardware-Bericht der App, auch für Uhr und Startbildschirm)
    report: dict[str, Any] = {}
    if dev_id not in hub.online:
        out.append(_item("connection", FAIL))
    else:
        t0 = time.monotonic()
        try:
            res = await hub.async_request(dev_id, {"type": "hw_report"}, timeout=REPORT_TIMEOUT)
            report = res.get("report") or {} if isinstance(res, dict) else {}
            ms = int((time.monotonic() - t0) * 1000)
            out.append(_item("connection", OK if ms < SLOW_MS else WARN, f"{ms} ms"))
        except (DeviceError, LookupError, TimeoutError):
            out.append(_item("connection", WARN, "–"))

    # 2. Schlüssel und Zugang
    # Zugang der Integration (login.py) nur, wenn sie ihn angelegt hat; von Hand angemeldete Apps nutzen ihren eigenen
    login = hub.logins.get(dev_id)
    token_ok = not login or hass.auth.async_get_refresh_token(login) is not None
    out.append(_item("access", OK if dev_id in hub.keys and token_ok else FAIL))

    # 3. Dashboard und Befunde
    res = get_checker(hass).results.get(dev_id) or {}
    if res.get("error"):
        out.append(_item("dashboard", FAIL, str(res["error"])))
    elif "analysis" not in res:
        out.append(_item("dashboard", SKIP))
    else:
        from .issues import problem_entries

        n = len(problem_entries(res["analysis"], get_checker(hass).ignored.get(res.get("dashboard"))))
        out.append(_item("dashboard", OK if n == 0 else WARN, str(n)))

    # 4. Startbildschirm und adb
    out.append(_item("home", OK if (dev.get("app") or "hapanel") == "hapanel" else FAIL))
    adb_state = hub.adb.get(dev_id) or {}
    if "enabled" not in adb_state:
        out.append(_item("adb", SKIP))
    else:
        wanted = hub.adb_target(dev_id)  # ab 3.2.6 (Int#71): auch „an für die Wache“ ist gewollt
        out.append(_item("adb", OK if not adb_state["enabled"] or wanted else WARN))

    # 5. Uhrzeit und Zeitzone (App ab 3.0b4 meldet „clock“ im Hardware-Bericht)
    clock = report.get("clock") if isinstance(report.get("clock"), dict) else None
    if not clock:
        out.append(_item("clock", SKIP))
    else:
        diff = abs(int(clock.get("ms") or 0) / 1000 - time.time())
        tz_ok = not clock.get("tz") or clock.get("tz") == hass.config.time_zone
        detail = f"{int(diff)} s · {clock.get('tz') or '?'}" + ("" if tz_ok else f" ≠ {hass.config.time_zone}")
        out.append(_item("clock", OK if diff < CLOCK_TOLERANCE and tz_ok else WARN, detail))

    # 6. Bildschirm und Schoner melden ihren Zustand
    scr = hub.screen.get(dev_id) or {}
    out.append(_item("screen", OK if "on" in scr else (SKIP if dev_id not in hub.online else WARN)))

    # 7. Anwesenheit
    pcfg = presence_mod.config(dev)
    if not pcfg["enabled"]:
        out.append(_item("presence", SKIP))
    else:
        st = hub.presence.status(dev_id) if getattr(hub, "presence", None) else {}
        watched = st.get("watched") or []
        values = [hass.states.get(e) for e in watched]
        good = [s for s in values if s is not None and s.state not in ("unavailable", "unknown")]
        out.append(_item("presence", OK if watched and len(good) == len(watched) else WARN, f"{len(good)}/{len(watched)}"))

    # 8. Funktionen: Relais lesbar, Temperatur kommt (nur lesen)
    hw = hub.hw.get(dev_id) or {}
    hardware = dev.get("hardware") if isinstance(dev.get("hardware"), dict) else {}
    n_relays = max(int(hardware.get("relays") or 0), len(hw.get("relays") or []) if isinstance(hw.get("relays"), list) else 0)
    want_relays = n_relays and "relay_1" not in (dev.get("off") or [])
    if want_relays:
        out.append(_item("relays", OK if isinstance(hw.get("relays"), list) and hw["relays"] else WARN))
    if provided(hub, dev_id, "temperature") and isinstance(dev.get("providers"), dict) and "temperature" not in (dev.get("off") or []):
        out.append(_item("temperature", OK if hw.get("temperature") is not None else WARN,
                         f"{hw['temperature']} °C" if hw.get("temperature") is not None else ""))

    # 8b. Verbindungsabbrüche der letzten 24 h (ab 3.3.2, connwatch.py): Zahl + Muster, Warnung ab Reparatur-Schwelle
    from . import connwatch

    watch = connwatch.get(hass)
    if watch is None:
        out.append(_item("connection_drops", SKIP))
    else:
        cs = watch.summary(dev_id)
        pattern, _details = connwatch.describe(cs, connwatch.label_lang(hass.config.language))
        detail = f"{cs['count']} / {connwatch.WINDOW_S // 3600} h" + (f" · {pattern}" if cs["count"] else "")
        out.append(_item("connection_drops", WARN if cs["count"] >= connwatch.THRESHOLD else OK, detail))

    # 9. App-Version im Update-Kanal aktuell
    reg = er.async_get(hass)
    upd = reg.async_get_entity_id("update", DOMAIN, f"{dev_id}_app_update")
    st = hass.states.get(upd) if upd else None
    if st is None or st.state in ("unavailable", "unknown"):
        out.append(_item("app", SKIP, str(dev.get("app_version") or "")))
    else:
        out.append(_item("app", OK if st.state == "off" else WARN,
                         f"{st.attributes.get('installed_version')} → {st.attributes.get('latest_version')}" if st.state == "on"
                         else str(st.attributes.get("installed_version") or "")))
    return out


def markdown(items: list[dict[str, str]], lang: str | None) -> str:
    """Ergebnis als Liste für den Assistenten (Häkchen, Hinweis „So beheben“)."""
    from .i18n import text

    icon = {OK: "✅", WARN: "⚠️", FAIL: "❌", SKIP: "➖"}
    rows = []
    for it in items:
        line = f"{icon[it['state']]} **{text(lang, 'sc_' + it['key'])}**"
        if it.get("detail"):
            line += f" ({it['detail']})"
        if it["state"] in (WARN, FAIL):
            line += f"  \n{text(lang, 'sc_' + it['key'] + '_fix')}"
        rows.append("- " + line)
    return "\n".join(rows)


def summary(items: list[dict[str, str]]) -> str:
    states = {i["state"] for i in items}
    return FAIL if FAIL in states else WARN if WARN in states else OK
