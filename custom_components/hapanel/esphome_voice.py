"""Sprache über das ESPHome-Gerät des Displays (ab 3.2.2b1, App ab 3.4.2b2).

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
    for device in dr.async_get(hass).devices.values():
        if conn not in device.connections or device.disabled:
            continue
        for entry_id in device.config_entries:
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is not None and entry.domain == ESPHOME:
                return device
    return None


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


@callback
def async_check(hass: HomeAssistant, hub: Any, dev_id: str) -> bool:
    """Nach jeder Meldung des Displays: in den ESPHome-Modus wechseln bzw. Umzug fortsetzen. True = Modus geändert."""
    dev = hub.devices.get(dev_id)
    if dev is None:
        return False
    st: dict[str, Any] = dev.setdefault("esp_voice", {})
    mode = esp_mode(hass, dev)
    changed = bool(st.get("mode")) != mode
    if not mode:
        if changed:
            st["mode"] = False
            hub._save()
        return changed
    device = esphome_device(hass, dev)
    assert device is not None
    reg = er.async_get(hass)
    if not st.get("mode"):
        # alte Entitäts-IDs und Assistenten merken, bevor die eigenen Entitäten verschwinden
        st["mode"] = True
        st["old"] = _own_ids(reg, dev_id)
        st["pipelines"] = {k: _state(hass, eid) for k, eid in st["old"].items() if k.startswith("pipeline")}
        hub._save()
    ents = _esp_entities(hass, device)
    if not st.get("renamed") and "satellite" in ents and _rename(reg, st.get("old") or {}, ents):
        st["renamed"] = True
        hub._save()
    if not st.get("selected") and "wake_word" in ents and not st.get("selecting"):
        st["selecting"] = True
        hass.async_create_task(_select(hass, hub, dev_id, ents))
    if not st.get("area"):
        _area(hass, dev_id, device)
        st["area"] = True
    if not st.get("copied"):
        st["copied"] = True
        hass.async_create_task(_copy_custom(hass, hub, dev_id))
    return changed


def _own_ids(reg: er.EntityRegistry, dev_id: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for key, domain, uid in (("satellite", "assist_satellite", f"{dev_id}_voice"), ("pipeline", "select", f"{dev_id}-pipeline"),
                             ("pipeline_2", "select", f"{dev_id}_2-pipeline")):
        if eid := reg.async_get_entity_id(domain, DOMAIN, uid):
            out[key] = eid
    return out


def _state(hass: HomeAssistant, entity_id: str) -> str | None:
    s = hass.states.get(entity_id)
    return s.state if s is not None and s.state not in ("unknown", "unavailable") else None


def _rename(reg: er.EntityRegistry, old: dict[str, str], ents: dict[str, er.RegistryEntry]) -> bool:
    """Entitäts-IDs der alten HA-Panel-Entitäten an die ESPHome-Entitäten. False = eine alte belegt die ID noch."""
    done = True
    for key, eid in old.items():
        new = ents.get(key)
        if new is None or new.entity_id == eid:
            continue
        if (other := reg.async_get(eid)) is not None:
            if other.platform == DOMAIN:
                done = False  # eigene Entität noch da (wird gleich entfernt)
            continue
        try:
            reg.async_update_entity(new.entity_id, new_entity_id=eid)
            _LOGGER.info("ESPHome-Sprache: %s heißt jetzt %s", new.entity_id, eid)
        except ValueError as err:
            _LOGGER.warning("ESPHome-Sprache: %s nicht umbenannt: %s", new.entity_id, err)
    return done


async def _select(hass: HomeAssistant, hub: Any, dev_id: str, ents: dict[str, er.RegistryEntry]) -> None:
    """Assistenten und Aktivwörter wie bisher an den ESPHome-Auswahlen setzen."""
    from . import assist_satellite

    dev = hub.devices.get(dev_id) or {}
    st = dev.get("esp_voice") or {}
    cfg = assist_satellite.config(dev)
    names = assist_satellite.wake_words(dev)
    custom = (dev.get("voice_custom") or {}).get("name") if isinstance(dev.get("voice_custom"), dict) else None
    wanted = {"pipeline": (st.get("pipelines") or {}).get("pipeline"), "pipeline_2": (st.get("pipelines") or {}).get("pipeline_2"),
              "wake_word": names.get(cfg["wake_word"]) if cfg["wake_word"] != assist_satellite.CUSTOM else custom,
              "wake_word_2": None if cfg["wake_word_2"] == "off" else (
                  names.get(cfg["wake_word_2"]) if cfg["wake_word_2"] != assist_satellite.CUSTOM else custom)}
    complete = True
    for key in ("pipeline", "pipeline_2", "wake_word", "wake_word_2"):
        ent, option = ents.get(key), wanted.get(key)
        if ent is None or not option:
            continue
        state = hass.states.get(ent.entity_id)
        if state is None or option not in (state.attributes.get("options") or []):
            complete = False  # z. B. eigenes Wort erst nach dem HA-Neustart im Angebot: beim nächsten Verbinden
            continue
        if state.state == option:
            continue
        try:
            await hass.services.async_call("select", "select_option", {"entity_id": ent.entity_id, "option": option},
                                           blocking=True)
        except Exception as err:  # noqa: BLE001 – Auswahl ist Komfort, Umzug geht weiter
            _LOGGER.debug("ESPHome-Sprache: %s nicht gesetzt: %s", ent.entity_id, err)
    st.pop("selecting", None)
    if complete:
        st["selected"] = True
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
    try:
        stem = await hass.async_add_executor_job(copy_custom, Path(hass.config.config_dir), url)
    except (OSError, ValueError) as err:
        _LOGGER.warning("ESPHome-Sprache: eigenes Aktivwort %s nicht kopiert: %s", url, err)
        return
    if stem is None:
        return
    ir.async_create_issue(hass, DOMAIN, REPAIR_RESTART + dev_id, is_fixable=False, is_persistent=False,
                          severity=ir.IssueSeverity.WARNING, translation_key="esp_wake_words_restart",
                          learn_more_url="https://github.com/chochb/HA-Panel-Integration/wiki/Features",
                          translation_placeholders={"display": display_name(hass, dev_id, dev),
                                                    "file": f"{WAKE_WORDS_DIR}/{stem}.json"})
