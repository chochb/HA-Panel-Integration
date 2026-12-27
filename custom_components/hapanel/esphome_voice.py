"""Sprache über das ESPHome-Gerät des Displays (ab 3.2.2b1, App ab 3.4.2b3).

Die App ist mit eingeschaltetem Sprachassistenten (oder Bluetooth-Proxy) ein ESPHome-Gerät (gleiche MAC wie das
HA-Panel-Gerät, HA zeigt beide als verknüpfte Geräte). Hat HA es über die ESPHome-Integration eingebunden, legt ESPHome
selbst Satellit, Aktivierungswort 1/2, Assistent 1/2, Sprechpausen-Erkennung und Timer an – wie bei Voice PE. Eigene
Aktivwörter kommen dann aus /config/custom_wake_words (ESPHome-Standard).

Diese Integration zieht dann um („ESPHome-Modus“):
- eigener Satellit und Assistent-Auswahlen entfallen (feature „voice“ aus), deren Entitäts-IDs gehen an die
  ESPHome-Entitäten (Automationen laufen weiter), Assistenten werden übernommen;
- Aktivwörter werden an den Auswahlen des ESPHome-Geräts gesetzt (wie bisher eingestellt);
- Bereich des HA-Panel-Geräts geht an das ESPHome-Gerät, falls es keinen hat;
- ein eigenes Aktivwort per custom_url aus /config/www wird nach /config/custom_wake_words kopiert (HA liest den Ordner
  nur beim Start → Reparatur „Neustart nötig“).
Ton, Farbe, Empfindlichkeit, Mikrofon und Anzeige bleiben Einstellungen von HA Panel (voice_config ohne Wörter).
"""

from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

ESPHOME = "esphome"
WAKE_WORDS_DIR = "custom_wake_words"
REPAIR_RESTART = "esp_wake_words_restart_"
MAX_MODEL = 4 * 1024 * 1024


def _mac(dev: dict[str, Any] | None) -> str:
    mac = ((dev or {}).get("network") or {}).get("mac") or ""
    return dr.format_mac(mac) if mac else ""


def esphome_device(hass: HomeAssistant, dev: dict[str, Any] | None) -> dr.DeviceEntry | None:
    """ESPHome-Gerät mit der MAC des Displays (Bluetooth-Proxy/Sprache der App), sonst None."""
    mac = _mac(dev)
    if not mac:
        return None
    conn = (dr.CONNECTION_NETWORK_MAC, mac)
    reg = dr.async_get(hass)
    for entry in hass.config_entries.async_entries(ESPHOME):
        for device in dr.async_entries_for_config_entry(reg, entry.entry_id):
            if conn in device.connections and not device.disabled:
                return device
    return None


def is_owner(hub: Any, dev_id: str) -> bool:
    """Nur ein HA-Panel-Gerät je MAC steuert die ESPHome-Seite: das verbundene, sonst das zuletzt gesehene.

    Alte Einträge mit derselben MAC (Display neu eingerichtet, Emulator) würden sonst Aktivwörter und IDs
    mit ihren eigenen (Standard-)Einstellungen überschreiben."""
    mac = _mac(hub.devices.get(dev_id))
    if not mac:
        return True
    same = [d for d, v in hub.devices.items() if _mac(v) == mac]
    if len(same) < 2:
        return True
    online = getattr(hub, "online", {}) or {}
    best = max(same, key=lambda d: (d in online, str((hub.devices.get(d) or {}).get("last_seen") or "")))
    return best == dev_id


def _esp_entities(hass: HomeAssistant, device: dr.DeviceEntry) -> dict[str, er.RegistryEntry]:
    """ESPHome-Sprachentitäten nach Rolle: satellite, pipeline, pipeline_2, wake_word, wake_word_2."""
    out: dict[str, er.RegistryEntry] = {}
    for e in er.async_entries_for_device(er.async_get(hass), device.id, include_disabled_entities=True):
        if e.platform != ESPHOME:
            continue
        if e.domain == "assist_satellite":
            out["satellite"] = e
        elif e.domain == "select":
            for key in ("pipeline", "pipeline_2", "wake_word", "wake_word_2"):
                if e.unique_id.endswith(f"-{key}"):
                    out[key] = e
    return out


def esp_mode(hass: HomeAssistant, dev: dict[str, Any] | None) -> bool:
    """Sprache läuft über das ESPHome-Gerät: dort gibt es einen (nicht deaktivierten) Satelliten."""
    device = esphome_device(hass, dev)
    if device is None:
        return False
    sat = _esp_entities(hass, device).get("satellite")
    return sat is not None and sat.disabled_by is None


def esp_info(hass: HomeAssistant, dev: dict[str, Any] | None) -> dict[str, Any]:
    """Für die Konfigseite: ESPHome-Modus, Gerät (Link) und Entitäten."""
    device = esphome_device(hass, dev)
    if device is None:
        return {"mode": False}
    ents = _esp_entities(hass, device)
    sat = ents.get("satellite")
    return {"mode": sat is not None and sat.disabled_by is None, "device_id": device.id,
            "entities": {k: e.entity_id for k, e in ents.items()}}


# Displays, deren Aktivwort-Auswahl seit dem Start schon mit der App abgeglichen ist (nicht gespeichert: nach
# HA-Neustart erneut abgleichen)
_SYNCED: set[str] = set()
_TIMERS: dict[str, Any] = {}
_RETRIES: dict[str, int] = {}
RETRY_MAX = 30


@callback
def _retry(hass: HomeAssistant, hub: Any, dev_id: str) -> None:
    """Umzug kurz danach fortsetzen (alte Entität noch in der State Machine bzw. ESPHome-Satellit noch nicht bereit)."""
    if dev_id in _TIMERS or _RETRIES.get(dev_id, 0) >= RETRY_MAX:
        return
    _RETRIES[dev_id] = _RETRIES.get(dev_id, 0) + 1

    @callback
    def _run(_now: Any) -> None:
        _TIMERS.pop(dev_id, None)
        async_check(hass, hub, dev_id)

    _TIMERS[dev_id] = async_call_later(hass, 1, _run)


@callback
def cancel_retries() -> None:
    for cancel in _TIMERS.values():
        cancel()
    _TIMERS.clear()
    _RETRIES.clear()


@callback
def async_check(hass: HomeAssistant, hub: Any, dev_id: str, report: dict[str, Any] | None = None) -> bool:
    """Nach jeder Meldung des Displays bzw. Registeränderung: ESPHome-Modus an/aus, Umzug fortsetzen.

    report: Stand „esphome_voice“ der App {connected, active: [ESPHome-Kennungen], words: {Kennung: Name}}.
    True = Modus geändert (Aufrufer gleicht Entitäten ab und schickt voice_config neu)."""
    dev = hub.devices.get(dev_id)
    if dev is None:
        return False
    if not is_owner(hub, dev_id):
        return False
    st: dict[str, Any] = dev.setdefault("esp_voice", {})
    if isinstance(report, dict):
        st["app"] = {"connected": bool(report.get("connected")),
                     "active": [str(x) for x in (report.get("active") or [])][:2],
                     "words": {str(k): str(v) for k, v in (report.get("words") or {}).items()}}
    _config_url(hass, dev_id, esphome_device(hass, dev))
    mode = esp_mode(hass, dev)
    changed = bool(st.get("mode")) != mode
    reg = er.async_get(hass)
    if not mode:
        if changed:
            # zurück auf HA-Panel-Entitäten: alte IDs von den (deaktivierten) ESPHome-Entitäten lösen
            st["mode"] = False
            st.pop("renamed", None)
            st.pop("named", None)
            st.pop("selected", None)
            st.pop("copied", None)
            st.pop("app", None)  # Stand der App gilt erst wieder nach der nächsten Meldung
            st.pop("released", None)
            _RETRIES.pop(dev_id, None)
            _SYNCED.discard(dev_id)
            hub._save()
        if not st.get("released"):
            # erst wenn HA die ESPHome-Entitäten entladen hat – sonst bleibt ein Geist mit der alten ID stehen
            if _release(hass, reg, st.get("old") or {}, force=_RETRIES.get(dev_id, 0) >= RETRY_MAX):
                st["released"] = True
                _RETRIES.pop(dev_id, None)
                hub._save()
            else:
                _retry(hass, hub, dev_id)
                return changed
        if st.get("old") and not st.get("restored"):
            if _restore(hass, reg, dev_id, st["old"]):
                st["restored"] = True
                _RETRIES.pop(dev_id, None)
                hub._save()
            else:
                _retry(hass, hub, dev_id)
        return changed
    device = esphome_device(hass, dev)
    assert device is not None
    if not st.get("mode"):
        # alte Entitäts-IDs und Assistenten merken, bevor die eigenen Entitäten verschwinden
        st["mode"] = True
        st.pop("restored", None)
        st.pop("released", None)
        own = _own_ids(reg, dev_id)
        if own and not st.get("old"):
            st["old"] = own  # die ursprünglichen IDs bleiben maßgeblich (auch nach Aus/An)
        st["pipelines"] = {k: _state(hass, eid) for k, eid in own.items() if k.startswith("pipeline")}
        hub._save()
    if not st.get("old") and (gone := _own_ids(reg, dev_id, deleted=True)):
        # beim HA-Start entfernt die Plattform die eigenen Entitäten schon vor dieser Prüfung – alte IDs dann aus
        # den gelöschten Registry-Einträgen (heilt auch Umzüge von 3.2.2b1, die ohne IDs liefen)
        st["old"] = gone
        st.pop("renamed", None)
        hub._save()
    ents = _esp_entities(hass, device)
    if not st.get("renamed") and "satellite" in ents:
        # ab 3.2.2.1: übrige Entitäten im selben Entladen benennen (s. _apply)
        extra = [] if st.get("named") else _name_rest(hass, reg, dev_id, device, st.get("old") or {})
        if _rename(hass, reg, st.get("old") or {}, ents, extra):
            st["renamed"] = True
            st["named"] = True
            _RETRIES.pop(dev_id, None)
            hub._save()
        else:
            _retry(hass, hub, dev_id)
    if st.get("renamed") and not st.get("named"):
        st["named"] = True
        if pairs := _name_rest(hass, reg, dev_id, device, st.get("old") or {}):
            _apply(hass, reg, pairs)
        hub._save()
    if "wake_word" in ents and not st.get("selecting"):
        # erst wenn der ESPHome-Satellit verbunden ist – vorher kommt eine Auswahl nie beim Display an
        if not _ready(hass, ents):
            _retry(hass, hub, dev_id)
        else:
            wanted = _wanted(hass, hub, dev_id, ents)
            if wanted:
                st["selecting"] = True
                hass.async_create_task(_select(hass, hub, dev_id, ents, wanted))
            elif (st.get("app") or {}).get("active"):
                _SYNCED.add(dev_id)
    if not st.get("area"):
        _area(hass, dev_id, device)
        st["area"] = True
    if not st.get("copied"):
        st["copied"] = True
        hass.async_create_task(_copy_custom(hass, hub, dev_id))
    return changed


def config_url(dev_id: str) -> str:
    return f"homeassistant://hapanel?device={dev_id}"


@callback
def _config_url(hass: HomeAssistant, dev_id: str, device: dr.DeviceEntry | None) -> None:
    """Link „Konfigurieren“ am ESPHome-Gerät öffnet die Seitenleiste HA Panel mit diesem Display.

    ESPHome setzt configuration_url bei jedem Verbinden neu (ohne Dashboard: leer) – dann wieder eintragen, außer
    ESPHome hat eine eigene Adresse (Webserver/Dashboard)."""
    if device is None or device.configuration_url == config_url(dev_id) or device.configuration_url:
        return
    dr.async_get(hass).async_update_device(device.id, configuration_url=config_url(dev_id))


def _release(hass: HomeAssistant, reg: er.EntityRegistry, old: dict[str, str], force: bool = False) -> bool:
    """ESPHome-Entitäten mit den alten IDs auf „…_esphome“ umbenennen, damit die eigenen sie zurückbekommen.

    False = HA entlädt sie noch (Zustand noch da) – später erneut."""
    done = True
    for eid in old.values():
        e = reg.async_get(eid)
        if e is None or e.platform != ESPHOME:
            continue
        if hass.states.get(eid) is not None and not force:
            done = False
            continue
        domain, obj = eid.split(".", 1)
        new = f"{domain}.{obj}_esphome"
        n = 2
        while reg.async_get(new) is not None:
            new = f"{domain}.{obj}_esphome_{n}"
            n += 1
        try:
            reg.async_update_entity(eid, new_entity_id=new)
        except ValueError as err:
            done = False
            _LOGGER.debug("ESPHome-Sprache: %s noch nicht freigegeben: %s", eid, err)
    return done


def _restore(hass: HomeAssistant, reg: er.EntityRegistry, dev_id: str, old: dict[str, str]) -> bool:
    """Eigene (neu angelegte) Entitäten zurück auf die alten IDs. False = noch nicht so weit (später erneut)."""
    current = _own_ids(reg, dev_id)
    if not current:
        return False
    done = True
    for key, eid in old.items():
        cur = current.get(key)
        if cur is None or cur == eid:
            continue
        if (other := reg.async_get(eid)) is not None and other.platform == DOMAIN:
            continue  # eigene Entität hat die ID schon
        # ESPHome-Entität noch nicht freigegeben, Zustand noch da oder eigene Entität noch nicht fertig angelegt
        if other is not None or not hass.states.async_available(eid) or hass.states.get(cur) is None:
            done = False
            continue
        try:
            reg.async_update_entity(cur, new_entity_id=eid)
            _LOGGER.info("ESPHome-Sprache: %s heißt wieder %s", cur, eid)
        except ValueError as err:
            done = False
            _LOGGER.debug("ESPHome-Sprache: %s noch nicht zurückbenannt: %s", cur, err)
    return done


def _own_ids(reg: er.EntityRegistry, dev_id: str, deleted: bool = False) -> dict[str, str]:
    """Eigene Satellit-/Assistenten-Entitäten nach Rolle; deleted=True: aus den gelöschten Registry-Einträgen."""
    out: dict[str, str] = {}
    for key, domain, uid in (("satellite", "assist_satellite", f"{dev_id}_voice"), ("pipeline", "select", f"{dev_id}-pipeline"),
                             ("pipeline_2", "select", f"{dev_id}_2-pipeline")):
        if deleted:
            gone = reg.deleted_entities.get((domain, DOMAIN, uid))
            eid = gone.entity_id if gone is not None else None
        else:
            eid = reg.async_get_entity_id(domain, DOMAIN, uid)
        if eid:
            out[key] = eid
    return out


def _state(hass: HomeAssistant, entity_id: str) -> str | None:
    s = hass.states.get(entity_id)
    return s.state if s is not None and s.state not in ("unknown", "unavailable") else None


def _ready(hass: HomeAssistant, ents: dict[str, er.RegistryEntry]) -> bool:
    sat = ents.get("satellite")
    state = hass.states.get(sat.entity_id) if sat else None
    return state is not None and state.state not in ("unavailable", "unknown")


def _rename(hass: HomeAssistant, reg: er.EntityRegistry, old: dict[str, str], ents: dict[str, er.RegistryEntry],
            extra: list[tuple[str, str]] | None = None) -> bool:
    """Entitäts-IDs der alten HA-Panel-Entitäten an die ESPHome-Entitäten. False = eine alte belegt die ID noch.

    extra: weitere Umbenennungen (_name_rest), im selben Entladen erledigt."""
    done = True
    pairs: list[tuple[str, str]] = []
    for key, eid in old.items():
        new = ents.get(key)
        if new is None or new.entity_id == eid:
            continue
        if (other := reg.async_get(eid)) is not None:
            if other.platform == DOMAIN:
                done = False  # eigene Entität noch da (wird gleich entfernt)
            continue
        if not hass.states.async_available(eid) or hass.states.get(new.entity_id) is None:
            # alter Zustand noch da bzw. ESPHome-Entität noch nicht fertig hinzugefügt – gleich noch einmal
            done = False
            continue
        pairs.append((new.entity_id, eid))
    if done and extra:
        pairs += [p for p in extra if p[0] not in {c for c, _ in pairs}]
    if pairs and not _apply(hass, reg, pairs):
        done = False
    return done


_OFFLINE: set[str] = set()
# ESPHome lädt seine Plattformen erst nach dem Verbinden nach; vorher entladen bricht sie ab („already been setup“)
OFFLINE_DELAY_S = 10


def _loaded_entry(hass: HomeAssistant, reg: er.EntityRegistry, entity_id: str) -> str | None:
    """Geladener ESPHome-Eintrag der Entität (None = nicht geladen, Umbenennen gefahrlos)."""
    from homeassistant.config_entries import ConfigEntryState

    e = reg.async_get(entity_id)
    entry = hass.config_entries.async_get_entry(e.config_entry_id) if e is not None and e.config_entry_id else None
    return entry.entry_id if entry is not None and entry.state is ConfigEntryState.LOADED else None


def _rename_now(reg: er.EntityRegistry, pairs: list[tuple[str, str]]) -> bool:
    done = True
    for cur, new in pairs:
        if reg.async_get(cur) is None or reg.async_get(new) is not None:
            continue  # schon umbenannt bzw. Ziel belegt (nächste Prüfung entscheidet)
        try:
            reg.async_update_entity(cur, new_entity_id=new)
            _LOGGER.info("ESPHome-Sprache: %s heißt jetzt %s", cur, new)
        except ValueError as err:
            done = False
            _LOGGER.debug("ESPHome-Sprache: %s noch nicht umbenannt: %s", cur, err)
    return done


def _apply(hass: HomeAssistant, reg: er.EntityRegistry, pairs: list[tuple[str, str]]) -> bool:
    """ESPHome-Entitäten umbenennen – ab 3.2.2.1 nur bei entladenem ESPHome-Eintrag.

    Umbenennen im Betrieb lässt HA die Entität neu hinzufügen; beim nächsten Neuverbinden der App (Neustart, Update)
    legt ESPHome den Satelliten erneut an („…-assist_satellite already exists“), und der alte bleibt als toter
    Satellit stehen: Aktivwort erkannt, HA startet keinen Durchlauf, Ansagen kommen nicht an – bis HA-Neustart.
    Darum: Eintrag entladen, umbenennen, wieder laden. True = sofort erledigt, False = läuft (später erneut prüfen)."""
    entry_id = _loaded_entry(hass, reg, pairs[0][0])
    if entry_id is None:
        return _rename_now(reg, pairs)
    if entry_id not in _OFFLINE:
        _OFFLINE.add(entry_id)
        hass.async_create_task(_offline_rename(hass, reg, entry_id, pairs))
    return False


async def _offline_rename(hass: HomeAssistant, reg: er.EntityRegistry, entry_id: str, pairs: list[tuple[str, str]]) -> None:
    import asyncio

    unloaded = False
    try:
        await asyncio.sleep(OFFLINE_DELAY_S)
        if _loaded_entry(hass, reg, pairs[0][0]) != entry_id:
            return  # inzwischen entladen/umbenannt – nächste Prüfung entscheidet
        unloaded = await hass.config_entries.async_unload(entry_id)
        if unloaded:
            _rename_now(reg, pairs)
    except Exception:  # noqa: BLE001 – Umzug geht weiter, nächste Prüfung versucht es erneut
        _LOGGER.exception("ESPHome-Sprache: Umbenennen bei entladenem Eintrag fehlgeschlagen")
    finally:
        try:
            if unloaded:
                await hass.config_entries.async_setup(entry_id)
        finally:
            _OFFLINE.discard(entry_id)


def _prefix(object_ids: list[str]) -> str:
    """Gemeinsamer Anfang der Objekt-IDs bis einschließlich „_“ (leer, wenn es keinen gibt)."""
    if len(object_ids) < 2:
        return ""
    first, last = min(object_ids), max(object_ids)
    n = 0
    while n < min(len(first), len(last)) and first[n] == last[n]:
        n += 1
    return first[: first.rfind("_", 0, n) + 1] if "_" in first[:n] else ""


@callback
def _name_rest(hass: HomeAssistant, reg: er.EntityRegistry, dev_id: str, device: dr.DeviceEntry,
               old: dict[str, str]) -> list[tuple[str, str]]:
    """Übrige ESPHome-Entitäten (Aktivierungswort, Sprechpausen, Bluetooth-Proxy, Timer) wie die HA-Panel-Entitäten
    benennen: ESPHome bildet die IDs aus Gerätename und Bereich (mal ohne Raum, mal doppelt). Einmal je Umzug."""
    from .ha_compat import display_device

    own = display_device(hass, dev_id)
    if own is None:
        return []
    base = _prefix([e.entity_id.split(".", 1)[1] for e in er.async_entries_for_device(reg, own.id)
                    if e.platform == DOMAIN])
    esp = [e for e in er.async_entries_for_device(reg, device.id, include_disabled_entities=True)
           if e.platform == ESPHOME and e.entity_id not in old.values()]
    if len(esp) < 3 or not base:
        return []  # zu wenig für einen sicheren gemeinsamen Anfang
    cur = _prefix([e.entity_id.split(".", 1)[1] for e in esp])
    if not cur or cur == base:
        return []
    pairs: list[tuple[str, str]] = []
    for e in esp:
        obj = e.entity_id.split(".", 1)[1]
        new = f"{e.domain}.{base}{obj[len(cur):]}"
        if new == e.entity_id or reg.async_get(new) is not None or not hass.states.async_available(new):
            continue
        pairs.append((e.entity_id, new))
    return pairs


def _wanted(hass: HomeAssistant, hub: Any, dev_id: str, ents: dict[str, er.RegistryEntry]) -> dict[str, str]:
    """Auswahlen am ESPHome-Gerät, die nicht zum Stand passen (leer = alles stimmt).

    Aktivwörter: beim Umzug die Einstellung von HA Panel; danach was die App wirklich hört (nach HA-Neustart stehen die
    Auswahlen sonst auf „kein Aktivwort“, und eine einzelne Wahl würde das zweite Wort löschen). Assistenten: einmalig
    aus den alten Auswahlen übernehmen."""
    from . import assist_satellite

    dev = hub.devices.get(dev_id) or {}
    st = dev.get("esp_voice") or {}
    app = st.get("app") or {}
    words: dict[str, str] = app.get("words") or {}
    want: dict[str, str | None] = {}
    # einmal je Start bzw. Umzug: Anzeige = was die App wirklich hört; danach gilt die Wahl in HA
    # (auch „kein Aktivwort“), die App meldet sie zurück
    # nur aus einer Meldung über die ESPHome-Verbindung (vorher kennt die App die Auswahl von HA nicht)
    # beim Umzug gilt die Einstellung von HA Panel: ESPHome schickt beim ersten Verbinden seine Standardauswahl
    # („kein Aktivwort“ für Wort 2), die App meldet dann nur noch Wort 1 – das zweite Wort ginge verloren
    if st.get("selected") and app.get("connected") and app.get("active") and dev_id not in _SYNCED:
        want.update(_keep_slots(hass, ents, [n for n in (words.get(a) for a in app["active"]) if n]))
    elif not st.get("selected"):
        cfg = assist_satellite.config(dev)
        names = assist_satellite.wake_words(dev)
        custom = (dev.get("voice_custom") or {}).get("name") if isinstance(dev.get("voice_custom"), dict) else None
        want["wake_word"] = names.get(cfg["wake_word"]) if cfg["wake_word"] != assist_satellite.CUSTOM else custom
        want["wake_word_2"] = None if cfg["wake_word_2"] == "off" else (
            names.get(cfg["wake_word_2"]) if cfg["wake_word_2"] != assist_satellite.CUSTOM else custom)
    if not st.get("selected"):
        want["pipeline"] = (st.get("pipelines") or {}).get("pipeline")
        want["pipeline_2"] = (st.get("pipelines") or {}).get("pipeline_2")
    out: dict[str, str] = {}
    for key, option in want.items():
        ent = ents.get(key)
        if ent is None or not option:
            continue
        state = hass.states.get(ent.entity_id)
        if state is None or option not in (state.attributes.get("options") or []) or state.state == option:
            continue
        out[key] = option
    return out


def _keep_slots(hass: HomeAssistant, ents: dict[str, er.RegistryEntry], names: list[str]) -> dict[str, str | None]:
    """Wörter, die die App hört, auf die beiden Auswahlen verteilen – ohne die Reihenfolge der App zu erzwingen.

    HA schickt die Aktivwörter als Liste ohne Platz (in der Reihenfolge, in der die Auswahlen zuletzt gesetzt wurden),
    die App kennt deshalb nicht, welches Wort in welcher Auswahl steht. Eine Auswahl, die schon ein gehörtes Wort zeigt,
    bleibt; nur leere oder falsche Auswahlen bekommen die übrigen Wörter (sonst tauschten Wort 1 und 2 nach einem
    HA-Neustart die Plätze, z. B. nachdem Wort 1 kurz „kein Aktivwort“ war)."""
    keys = ("wake_word", "wake_word_2")
    shown: dict[str, str | None] = {}
    for key in keys:
        ent = ents.get(key)
        state = hass.states.get(ent.entity_id) if ent is not None else None
        shown[key] = state.state if state is not None and state.state in names else None
    rest = [n for n in names if n not in shown.values()]
    return {key: shown[key] or (rest.pop(0) if rest else None) for key in keys}


async def _select(hass: HomeAssistant, hub: Any, dev_id: str, ents: dict[str, er.RegistryEntry],
                  wanted: dict[str, str]) -> None:
    """Auswahlen nacheinander setzen (Wort 1 vor Wort 2: HA schickt danach beide Wörter ans Display)."""
    st = (hub.devices.get(dev_id) or {}).get("esp_voice") or {}
    try:
        for key in ("pipeline", "pipeline_2", "wake_word", "wake_word_2"):
            if key not in wanted:
                continue
            ent = ents[key]
            try:
                await hass.services.async_call("select", "select_option", {"entity_id": ent.entity_id, "option": wanted[key]},
                                               blocking=True)
            except Exception as err:  # noqa: BLE001 – Auswahl ist Komfort, Umzug geht weiter
                _LOGGER.debug("ESPHome-Sprache: %s nicht gesetzt: %s", ent.entity_id, err)
    finally:
        st.pop("selecting", None)
        st["selected"] = True
        if (st.get("app") or {}).get("active"):
            _SYNCED.add(dev_id)
        hub._save()


def _area(hass: HomeAssistant, dev_id: str, device: dr.DeviceEntry) -> None:
    from .ha_compat import display_device

    own = display_device(hass, dev_id)
    if own is not None and own.area_id and not device.area_id:
        dr.async_get(hass).async_update_device(device.id, area_id=own.area_id)


def copy_custom(config_dir: Path, url: str) -> str | None:
    """Eigenes Wort aus /config/www (custom_url /local/…) nach /config/custom_wake_words kopieren; liefert den Namen
    (Dateistamm) oder None. Absolute Adressen und fehlende Dateien: nichts zu tun."""
    if not url.startswith("/local/"):
        return None
    www = (config_dir / "www").resolve()
    manifest = (www / url[len("/local/"):]).resolve()
    if www not in manifest.parents or manifest.suffix != ".json" or not manifest.is_file():
        return None
    data = json.loads(manifest.read_text(encoding="utf-8"))
    model = (manifest.parent / str(data.get("model") or "")).resolve()
    if www not in model.parents or not model.is_file() or model.stat().st_size > MAX_MODEL:
        return None
    target = config_dir / WAKE_WORDS_DIR
    target.mkdir(exist_ok=True)
    stem = manifest.stem
    dest_json, dest_model = target / f"{stem}.json", target / f"{stem}.tflite"
    if dest_json.exists() and dest_model.exists():
        return stem
    shutil.copyfile(model, dest_model)
    # HA erwartet das Modell neben dem Manifest mit gleichem Namen
    dest_json.write_text(json.dumps({**data, "model": f"{stem}.tflite"}, indent=2), encoding="utf-8")
    return stem


async def _copy_custom(hass: HomeAssistant, hub: Any, dev_id: str) -> None:
    from . import assist_satellite
    from .devices import display_name

    dev = hub.devices.get(dev_id) or {}
    url = assist_satellite.config(dev)["custom_url"]
    if not url:
        return
    target = Path(hass.config.config_dir) / WAKE_WORDS_DIR
    try:
        before = await hass.async_add_executor_job(lambda: {p.name for p in target.glob("*.json")} if target.is_dir() else set())
        stem = await hass.async_add_executor_job(copy_custom, Path(hass.config.config_dir), url)
    except (OSError, ValueError) as err:
        _LOGGER.warning("ESPHome-Sprache: eigenes Aktivwort %s nicht kopiert: %s", url, err)
        return
    if stem is None or f"{stem}.json" in before:
        return  # schon da (HA kennt das Wort bereits bzw. nach dem nächsten Neustart) – kein neuer Hinweis
    ir.async_create_issue(hass, DOMAIN, REPAIR_RESTART + dev_id, is_fixable=False, is_persistent=False,
                          severity=ir.IssueSeverity.WARNING, translation_key="esp_wake_words_restart",
                          learn_more_url="https://github.com/chochb/HA-Panel-Integration/wiki/Features",
                          translation_placeholders={"display": display_name(hass, dev_id, dev),
                                                    "file": f"{WAKE_WORDS_DIR}/{stem}.json"})


@callback
def async_setup(hass: HomeAssistant, hub: Any, on_mode: Any) -> Any:
    """Registeränderungen beobachten: ESPHome-Eintrag deaktiviert/aktiviert, eigene Entitäten neu angelegt.

    on_mode(dev_id) gleicht Entitäten ab und schickt voice_config (nur bei Moduswechsel). Liefert die Abmeldung."""

    @callback
    def _changed(event: Any) -> None:
        data = event.data
        entity_id = data.get("entity_id") or ""
        if not entity_id.startswith(("assist_satellite.", "select.")):
            return
        for dev_id in list(hub.devices):
            if (hub.devices[dev_id].get("esp_voice") or {}) or esp_mode(hass, hub.devices[dev_id]):
                if async_check(hass, hub, dev_id):
                    on_mode(dev_id)

    @callback
    def _device_changed(event: Any) -> None:
        if event.data.get("action") not in ("create", "update"):
            return
        for dev_id, dev in list(hub.devices.items()):
            if not is_owner(hub, dev_id):
                continue
            device = esphome_device(hass, dev)
            if device is not None and device.id == event.data.get("device_id"):
                _config_url(hass, dev_id, device)

    unsub = [hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _changed),
             hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, _device_changed)]

    @callback
    def _unsub() -> None:
        for u in unsub:
            u()
        cancel_retries()

    return _unsub
