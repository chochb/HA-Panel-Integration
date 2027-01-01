"""Verbindungsanalyse (ab 3.3.3): wiederholte Verbindungsabbrüche eines Displays erkennen und als Reparatur melden.

Anlass 31.12.: Rückmeldung „X2i verliert immer wieder die Verbindung“ ohne Logdaten. Bisher kannte die Integration nur
die letzte Trennung (Attribut last_disconnect am Sensor „Verbunden“), ausgewertet wurde nichts.

Jetzt hält sie je Display die Trennungen der letzten [KEEP_S] (gespeichert, übersteht HA-Neustarts):
- HA-seitig: Verbindung zu (``disconnected``) und wieder da (``back``) → Dauer,
- App-seitig (``app_drop``, ab App 1.97 mit dem Hardware-Zustand): Zeitpunkt, Grund („Fehler: timeout“ …), Dauer.
  Bricht nur die App ab (HA merkt nichts, die neue Verbindung ersetzt die alte), zählt allein diese Meldung,
- Absturz bzw. Neustart der App (health.crash, revive) gehört zur Trennung zur selben Zeit.

Jede Trennung bekommt eine wahrscheinliche Ursache (``classify``) – eine Vermutung aus dem Muster, kein Beweis:
- ``restart``: HA startete neu (Trennung vor dem Start dieser Integration bzw. während HA stoppt) → zählt nicht,
- ``update``: App wurde installiert/aktualisiert (zurück mit neuer Version, ab 3.3.2b3) → zählt nicht,
- ``crash``: App stürzte ab / wurde neu gestartet,
- ``network``: mindestens ein weiteres Display trennte sich zur selben Zeit (Netzwerk, Router, HA ausgelastet),
- ``wake``: kurz nach „Bildschirm an“ (X2i: WLAN-Stromsparen beim Aufwachen, s. App 3.4.2b2),
- ``signal``: schwacher WLAN-Empfang (App meldet ``wifi_rssi`` in den Messwerten),
- ``other``: kein Muster erkennbar.

Ab [THRESHOLD] gezählten Trennungen in [WINDOW_S] entsteht eine Reparatur je Display (Text und Empfehlung nach der
häufigsten Ursache). Sie verschwindet, sobald es weniger als [CLEAR_BELOW] sind. Keine Benachrichtigung.
"""

from __future__ import annotations

import time
from collections import Counter
from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN

if TYPE_CHECKING:
    from .devices import DeviceHub

STORE_KEY = f"{DOMAIN}.connlog"
ISSUE = "conn_unstable_"
WIKI_URL = "https://github.com/chochb/HA-Panel-Integration/wiki/Connection-Drops"
WINDOW_S = 24 * 3600
THRESHOLD = 5
CLEAR_BELOW = 3
KEEP_S = 7 * 24 * 3600
MAX_EVENTS = 200
MATCH_S = 90.0  # App-Meldung und HA-seitige Trennung gehören zusammen, wenn sie so nah beieinander liegen
CRASH_MATCH_S = 300.0
PEER_S = 30.0  # andere Displays „zur selben Zeit“
WAKE_S = 60.0  # Trennung so kurz nach „Bildschirm an“ = Aufwachen
WEAK_RSSI = -75  # dBm
FIXED_WAKE = (3, 4, 2)  # App-Version mit dem Aufwach-Fix (3.4.2b2)
UPDATE_S = 900.0  # Abbrüche so lange vor der Rückkehr mit neuer App-Version gehören zur Installation
SETTLE_S = 180.0  # so lange nach der Rückkehr muss die App ihren Abbruch gemeldet haben, sonst gilt sie als neu gestartet
CAUSES = ("crash", "app_restart", "roaming", "network", "wake", "signal", "other")


def _ver(v: Any) -> tuple[int, ...]:
    """'3.4.2b2' → (3, 4, 2); unlesbar → ()."""
    head = str(v or "").split("b")[0].split("a")[0].split("rc")[0].split("-")[0]
    try:
        return tuple(int(p) for p in head.split(".") if p != "")
    except ValueError:
        return ()


def parse_at(at: Any) -> float | None:
    """Zeitpunkt der App (yyyy-MM-dd'T'HH:mm:ssZ, z. B. 2026-12-31T18:00:00+0100) bzw. Epoche → Epoche in s."""
    if isinstance(at, (int, float)):
        return float(at)
    if not isinstance(at, str) or not at:
        return None
    s = at.strip()
    if len(s) > 5 and s[-5] in "+-" and s[-4:].isdigit():
        s = f"{s[:-2]}:{s[-2:]}"  # +0100 → +01:00 (älteres Python)
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        parsed = dt_util.parse_datetime(at)
        if parsed is None:
            return None
        dt = parsed
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
    return dt.timestamp()


def classify(ev: dict[str, Any], now: float | None = None) -> str:
    if ev.get("restart"):
        return "restart"
    if ev.get("update"):
        return "update"
    if ev.get("crash"):
        return "crash"
    off = ev.get("off_s")
    if (ev.get("src") == "ha" and not ev.get("reason") and isinstance(off, (int, float))
            and (now or time.time()) - ev["t"] - off > SETTLE_S):
        # ab 3.3.2: HA verlor die Verbindung, die App meldete danach keinen Abbruch → sie (oder das Display) startete neu
        return "app_restart"
    if ev.get("ap") and ev.get("ap_after") and ev["ap"] != ev["ap_after"]:
        # ab 3.3.3: anderer Access Point nach dem Abbruch (App ab 3.4.11) = Roaming
        return "roaming"
    if ev.get("peers"):
        return "network"
    since = ev.get("since_on")
    if isinstance(since, (int, float)) and 0 <= since <= WAKE_S:
        return "wake"
    rssi = ev.get("rssi")
    if isinstance(rssi, (int, float)) and rssi <= WEAK_RSSI:
        return "signal"
    return "other"


class ConnWatch:
    def __init__(self, hass: HomeAssistant, hub: DeviceHub) -> None:
        self.hass = hass
        self.hub = hub
        self._store: Store = Store(hass, 1, STORE_KEY)
        self.log: dict[str, list[dict[str, Any]]] = {}
        self.started = time.time()
        self._on: dict[str, bool] = {}
        self._on_times: dict[str, list[float]] = {}
        self._rssi: dict[str, float] = {}
        self._seen_app: dict[str, float] = {}
        self._unsub: Any = None

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        log = data.get("log") if isinstance(data, dict) else None
        if isinstance(log, dict):
            self.log = {str(k): [e for e in v if isinstance(e, dict)] for k, v in log.items() if isinstance(v, list)}
        seen = data.get("seen_app") if isinstance(data, dict) else None
        if isinstance(seen, dict):
            self._seen_app = {str(k): float(v) for k, v in seen.items() if isinstance(v, (int, float))}

    @callback
    def start(self) -> None:
        from datetime import timedelta  # noqa: PLC0415

        @callback
        def _tick(_now: Any) -> None:
            # ab 3.3.2b3: als Callback im Event-Loop (ein nacktes Lambda läuft im Thread → Reparatur-Registry meldet Fehler)
            self.evaluate_all()

        self._unsub = async_track_time_interval(self.hass, _tick, timedelta(hours=1))
        self.evaluate_all()

    @callback
    def stop(self) -> None:
        if self._unsub is not None:
            self._unsub()
            self._unsub = None

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"log": self.log, "seen_app": self._seen_app}, 10)

    # --- Eingänge -------------------------------------------------------------------------------------------------

    @callback
    def screen(self, dev_id: str, on: bool, now: float | None = None) -> None:
        """Bildschirmzustand der App: Zeitpunkte von „an“ merken (für Trennungen kurz nach dem Aufwachen)."""
        if on and not self._on.get(dev_id):
            times = self._on_times.setdefault(dev_id, [])
            times.append(now or time.time())
            del times[:-30]
        self._on[dev_id] = on

    @callback
    def rssi(self, dev_id: str, value: Any) -> None:
        if isinstance(value, (int, float)) and -127 < value < 0:
            self._rssi[dev_id] = float(value)

    def _since_on(self, dev_id: str, t: float) -> float | None:
        before = [x for x in self._on_times.get(dev_id) or () if x <= t + 1]
        return round(t - before[-1], 1) if before else None

    def _add(self, dev_id: str, ev: dict[str, Any]) -> dict[str, Any]:
        events = self.log.setdefault(dev_id, [])
        events.append(ev)
        events.sort(key=lambda e: e.get("t") or 0)
        cut = time.time() - KEEP_S
        events[:] = [e for e in events if (e.get("t") or 0) >= cut][-MAX_EVENTS:]
        self._mark_peers(dev_id, ev)
        return ev

    def _mark_peers(self, dev_id: str, ev: dict[str, Any]) -> None:
        if ev.get("restart"):
            return
        t = ev["t"]
        for other, events in self.log.items():
            if other == dev_id:
                continue
            for e in events:
                if not e.get("restart") and abs((e.get("t") or 0) - t) <= PEER_S:
                    e["peers"] = int(e.get("peers") or 0) + 1
                    ev["peers"] = int(ev.get("peers") or 0) + 1
                    if other in self.hub.devices:
                        self._evaluate(other)
                    break

    def _near(self, dev_id: str, t: float, within: float) -> dict[str, Any] | None:
        best = None
        for e in self.log.get(dev_id) or ():
            d = abs((e.get("t") or 0) - t)
            if d <= within and (best is None or d < abs(best["t"] - t)):
                best = e
        return best

    def _base(self, dev_id: str, t: float) -> dict[str, Any]:
        ev: dict[str, Any] = {"t": round(t, 1)}
        since = self._since_on(dev_id, t)
        if since is not None:
            ev["since_on"] = since
        if dev_id in self._rssi:
            ev["rssi"] = self._rssi[dev_id]
        app = (self.hub.devices.get(dev_id) or {}).get("app_version")
        if app:
            ev["app"] = str(app)
        return ev

    @callback
    def dropped(self, dev_id: str, now: float | None = None) -> None:
        """HA hat die Verbindung des Displays verloren (nicht beim Stoppen von HA)."""
        if self.hass.is_stopping:
            return
        t = now or time.time()
        ev = self._base(dev_id, t)
        ev["src"] = "ha"
        ev["screen"] = bool(self._on.get(dev_id))
        self._add(dev_id, ev)
        self._on[dev_id] = False
        self._save()
        self._evaluate(dev_id)

    @callback
    def back(self, dev_id: str, now: float | None = None) -> None:
        """Display wieder verbunden: Dauer der offenen HA-seitigen Trennung eintragen."""
        t = now or time.time()
        events = self.log.get(dev_id) or []
        for e in reversed(events):
            if e.get("src") == "ha" and "off_s" not in e:
                if t - e["t"] < KEEP_S:
                    e["off_s"] = round(t - e["t"], 1)
                    self._save()
                    if self.hass.is_running:
                        # ab 3.3.2: meldet die App bis dahin keinen Abbruch, war es ein Neustart → neu bewerten
                        async_call_later(self.hass, SETTLE_S + 5, callback(lambda _now, d=dev_id: self._evaluate(d)))
                break
        # ab 3.3.2b3: mit neuer App-Version zurück = Installation/Update – Abbrüche davor zählen nicht (wie HA-Neustart)
        app = str((self.hub.devices.get(dev_id) or {}).get("app_version") or "")
        if app:
            near = [e for e in events if t - (e.get("t") or 0) <= UPDATE_S and not e.get("restart")]
            # ab 3.3.3b2: auch Neustarts direkt nach der Installation (schon mit neuer Version) gehören dazu
            if any(e.get("update") or (e.get("app") and e["app"] != app) for e in near):
                hit = False
                for e in near:
                    if not e.get("update"):
                        e["update"] = True
                        hit = True
            else:
                hit = False
            if hit:
                self._save()
                self._evaluate(dev_id)

    @callback
    def app_drop(self, dev_id: str, drop: Any) -> None:
        """Letzte Trennung laut App ({at, reason, offline_s}); jede Meldung zählt einmal."""
        if not isinstance(drop, dict):
            return
        t = parse_at(drop.get("at"))
        if t is None or t <= self._seen_app.get(dev_id, 0):
            return
        self._seen_app[dev_id] = t
        reason = str(drop.get("reason") or "")[:80]
        off = drop.get("offline_s")
        ev = self._near(dev_id, t, MATCH_S)
        if ev is None:
            ev = self._base(dev_id, t)
            ev["src"] = "app"
            if t < self.started:
                # Trennung vor dem Start dieser Integration: HA startete neu (oder lud die Integration neu)
                ev["restart"] = True
            self._add(dev_id, ev)
        # ab App 3.4.10: Sekunden seit „Bildschirm an“ und WLAN-Empfang laut App (genauer als die Meldungen an HA,
        # die bei einem Hänger nach dem Aufwachen gar nicht mehr ankommen)
        since = drop.get("since_on")
        if isinstance(since, (int, float)) and since >= 0:
            ev["since_on"] = since
        rssi = drop.get("rssi")
        if isinstance(rssi, (int, float)) and -127 < rssi < 0:
            ev["rssi"] = rssi
        # ab 3.3.3 (App 3.4.11): Band, Geschwindigkeit, Access Point (Hash) vor und nach dem Abbruch
        for key in ("band", "link_mbps"):
            if isinstance(drop.get(key), (int, float)) and drop[key] > 0:
                ev[key] = drop[key]
        for key in ("ap", "ap_after"):
            if isinstance(drop.get(key), str) and 0 < len(drop[key]) <= 16:
                ev[key] = drop[key]
        if reason:
            ev["reason"] = reason
        if isinstance(off, (int, float)):
            ev["app_off_s"] = off
        self._save()
        self._evaluate(dev_id)

    @callback
    def crash(self, dev_id: str, at: Any = None) -> None:
        """App stürzte ab bzw. wurde von der Wache neu gestartet."""
        t = parse_at(at) or time.time()
        ev = self._near(dev_id, t, CRASH_MATCH_S)
        if ev is None:
            ev = self._add(dev_id, {**self._base(dev_id, t), "src": "crash"})
        ev["crash"] = True
        ev.pop("restart", None)
        self._save()
        self._evaluate(dev_id)

    @callback
    def forget(self, dev_id: str) -> None:
        self.log.pop(dev_id, None)
        self._seen_app.pop(dev_id, None)
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE + dev_id)
        self._save()

    # --- Auswertung -----------------------------------------------------------------------------------------------

    def summary(self, dev_id: str, now: float | None = None) -> dict[str, Any]:
        t = now or time.time()
        recent = [e for e in self.log.get(dev_id) or () if (e.get("t") or 0) >= t - WINDOW_S]
        causes = Counter(classify(e, t) for e in recent)
        restarts = causes.pop("restart", 0) + causes.pop("update", 0)
        count = sum(causes.values())
        cause = None
        if count:
            # bei Gleichstand gewinnt die konkretere Ursache (Reihenfolge CAUSES)
            cause = max(CAUSES, key=lambda c: (causes.get(c, 0), -CAUSES.index(c)))
        reasons = Counter(e["reason"] for e in recent if e.get("reason") and classify(e) not in ("restart", "update"))
        offs = [e.get("off_s", e.get("app_off_s")) for e in recent if classify(e) not in ("restart", "update")]
        offs = [o for o in offs if isinstance(o, (int, float))]
        counted = [e for e in recent if classify(e, t) not in ("restart", "update")]
        last = max((e["t"] for e in counted), default=None)
        return {"count": count, "restarts": restarts, "cause": cause, "causes": dict(causes),
                "reasons": reasons.most_common(3), "max_off_s": max(offs) if offs else None, "last": last,
                "events": [{**e, "cause": classify(e, t)} for e in counted]}

    def _key(self, dev_id: str, cause: str) -> str:
        if cause == "app_restart":
            return "conn_crash"
        if cause in ("wake", "other"):
            # App vor dem Aufwach-Fix: erst aktualisieren (ältere Apps melden „Bildschirm an“ bei der Trennung nicht mit)
            v = _ver((self.hub.devices.get(dev_id) or {}).get("app_version"))
            if v and v < FIXED_WAKE:
                return "conn_update"
        return f"conn_{cause}"

    @callback
    def _evaluate(self, dev_id: str) -> None:
        s = self.summary(dev_id)
        if s["count"] >= THRESHOLD and s["cause"]:
            from .devices import display_name  # noqa: PLC0415

            name = display_name(self.hass, dev_id, self.hub.devices.get(dev_id))
            reasons = ", ".join(f"{r} ({n}×)" for r, n in s["reasons"]) or "-"
            lang = label_lang(self.hass.config.language)
            parts = ", ".join(f"{c} {n}" for c, n in sorted(s["causes"].items(), key=lambda x: -x[1]))
            pattern, details = describe(s, lang)
            last = dt_util.as_local(dt_util.utc_from_timestamp(s["last"])).strftime("%Y-%m-%d %H:%M") if s["last"] else "?"
            ir.async_create_issue(self.hass, DOMAIN, ISSUE + dev_id, is_fixable=False, is_persistent=False,
                                  severity=ir.IssueSeverity.WARNING, translation_key=self._key(dev_id, s["cause"]),
                                  learn_more_url=WIKI_URL,
                                  translation_placeholders={"display": str(name), "count": str(s["count"]),
                                                            "hours": str(WINDOW_S // 3600), "reasons": reasons,
                                                            "causes": parts, "last": last,
                                                            "pattern": pattern, "details": details,
                                                            "app": str((self.hub.devices.get(dev_id) or {}).get("app_version") or "?")})
        elif s["count"] < CLEAR_BELOW:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE + dev_id)

    @callback
    def evaluate_all(self) -> None:
        cut = time.time() - KEEP_S
        for dev_id in list(self.log):
            self.log[dev_id] = [e for e in self.log[dev_id] if (e.get("t") or 0) >= cut]
            if dev_id in self.hub.devices:
                self._evaluate(dev_id)
            else:
                self.forget(dev_id)

    def diagnostics(self, dev_id: str) -> dict[str, Any]:
        events = [{**e, "cause": classify(e)} for e in self.log.get(dev_id) or ()]
        summary = {k: v for k, v in self.summary(dev_id).items() if k != "events"}
        return {"summary": summary, "events": list(reversed(events))[:100]}


def get(hass: HomeAssistant) -> ConnWatch | None:
    w = hass.data.get(DOMAIN, {}).get("connwatch")
    return w if isinstance(w, ConnWatch) else None


# ab 3.3.2: Befund in der Reparatur konkret (Muster + Zeitpunkte); Texte der Ursachen je Sprache
LABELS: dict[str, dict[str, str]] = {
    "en": {"roaming": "access point changed (roaming)", "crash": "app crashed", "app_restart": "app or display restarted", "network": "several displays at once",
           "wake": "shortly after screen on", "signal": "weak Wi-Fi", "other": "no pattern", "more": "more"},
    "de": {"roaming": "Access Point gewechselt (Roaming)", "crash": "App abgestürzt", "app_restart": "App oder Display neu gestartet", "network": "mehrere Displays gleichzeitig",
           "wake": "kurz nach Bildschirm an", "signal": "schwaches WLAN", "other": "kein Muster", "more": "weitere"},
    "fr": {"roaming": "point d'accès changé (roaming)", "crash": "app plantée", "app_restart": "app ou écran redémarré", "network": "plusieurs écrans à la fois",
           "wake": "peu après l'allumage", "signal": "Wi-Fi faible", "other": "aucun schéma", "more": "autres"},
    "nl": {"roaming": "access point gewisseld (roaming)", "crash": "app gecrasht", "app_restart": "app of display herstart", "network": "meerdere displays tegelijk",
           "wake": "kort na scherm aan", "signal": "zwakke wifi", "other": "geen patroon", "more": "meer"},
    "es": {"roaming": "cambio de punto de acceso (roaming)", "crash": "la app se cerró", "app_restart": "app o pantalla reiniciada", "network": "varias pantallas a la vez",
           "wake": "poco después de encender", "signal": "Wi-Fi débil", "other": "sin patrón", "more": "más"},
    "it": {"roaming": "access point cambiato (roaming)", "crash": "app bloccata", "app_restart": "app o display riavviati", "network": "più display insieme",
           "wake": "poco dopo l'accensione", "signal": "Wi-Fi debole", "other": "nessuno schema", "more": "altre"},
    "pl": {"roaming": "zmiana punktu dostępowego (roaming)", "crash": "awaria aplikacji", "app_restart": "restart aplikacji lub wyświetlacza", "network": "kilka wyświetlaczy naraz",
           "wake": "krótko po włączeniu ekranu", "signal": "słabe Wi-Fi", "other": "brak wzorca", "more": "więcej"},
    "sk": {"roaming": "zmena prístupového bodu (roaming)", "crash": "pád aplikácie", "app_restart": "reštart aplikácie alebo displeja", "network": "viac displejov naraz",
           "wake": "krátko po zapnutí obrazovky", "signal": "slabá Wi-Fi", "other": "žiadny vzor", "more": "ďalšie"},
}
MAX_DETAILS = 8


def label_lang(language: str | None) -> str:
    base = str(language or "en").replace("_", "-").split("-")[0].lower()
    return base if base in LABELS else "en"


def describe(s: dict[str, Any], lang: str) -> tuple[str, str]:
    """Muster („3× kurz nach Bildschirm an · 2× kein Muster“) und Liste der letzten Abbrüche mit Uhrzeit."""
    lab = LABELS[lang]
    pattern = " · ".join(f"{n}× {lab.get(c, c)}" for c, n in sorted(s["causes"].items(), key=lambda x: -x[1])) or "-"
    lines = []
    events = sorted(s.get("events") or (), key=lambda e: -e["t"])
    for e in events[:MAX_DETAILS]:
        when = dt_util.as_local(dt_util.utc_from_timestamp(e["t"])).strftime("%d.%m. %H:%M")
        bits = [when]
        off = e.get("off_s", e.get("app_off_s"))
        if isinstance(off, (int, float)):
            bits.append(f"{round(off)} s offline")
        bits.append(lab.get(e["cause"], e["cause"]))
        if e.get("reason"):
            bits.append(str(e["reason"]))
        if isinstance(e.get("rssi"), (int, float)):
            bits.append(f"{round(e['rssi'])} dBm")
        if isinstance(e.get("band"), (int, float)):
            bits.append(f"{e['band']:g} GHz")
        lines.append("- " + " · ".join(bits))
    if len(events) > MAX_DETAILS:
        lines.append(f"- … +{len(events) - MAX_DETAILS} {lab['more']}")
    return pattern, "\n".join(lines) or "-"
