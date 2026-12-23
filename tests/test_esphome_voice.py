"""Sprache über das ESPHome-Gerät des Displays (ab 3.2.2b1, App ab 3.4.2b2)."""

import json

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.helpers import device_registry as dr, entity_registry as er  # noqa: E402
from pytest_homeassistant_custom_component.common import MockConfigEntry  # noqa: E402

from custom_components.hapanel import assist_satellite, esphome_voice  # noqa: E402

MAC = "00:a9:0b:9c:f9:43"


class _Hub:
    def __init__(self, hass, dev):
        self.hass = hass
        self.devices = {"d1": dev}
        self.saved = 0

    def _save(self):
        self.saved += 1


def test_payload_without_words_in_esp_mode():
    pl = assist_satellite.payload({"voice": {"wake_word": "hey_jarvis", "custom_url": "/local/x.json"}}, esp=True)["config"]
    assert "wake_word" not in pl and "wake_word_2" not in pl and "custom_url" not in pl
    assert pl["esphome"] is True and pl["tone"] == "blip"
    assert assist_satellite.payload({"voice": {"wake_word": "hey_jarvis"}})["config"]["wake_word"] == "hey_jarvis"


def test_copy_custom_wake_word(tmp_path):
    www = tmp_path / "www" / "wakewords"
    www.mkdir(parents=True)
    (www / "hey_aether.json").write_text(json.dumps({"type": "micro", "wake_word": "Hey Aether", "model": "aether_v2.tflite",
                                                     "version": 2, "micro": {"probability_cutoff": 0.9}}))
    (www / "aether_v2.tflite").write_bytes(b"model")
    assert esphome_voice.copy_custom(tmp_path, "/local/wakewords/hey_aether.json") == "hey_aether"
    out = tmp_path / "custom_wake_words"
    assert (out / "hey_aether.tflite").read_bytes() == b"model"
    assert json.loads((out / "hey_aether.json").read_text())["model"] == "hey_aether.tflite"
    # außerhalb von www, absolute Adresse, fehlende Datei: nichts
    assert esphome_voice.copy_custom(tmp_path, "/local/../secrets.json") is None
    assert esphome_voice.copy_custom(tmp_path, "https://example.org/a.json") is None
    assert esphome_voice.copy_custom(tmp_path, "/local/wakewords/missing.json") is None


async def test_switch_to_esphome_mode_renames_entities(hass):
    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    own_entry = MockConfigEntry(domain="hapanel", data={})
    own_entry.add_to_hass(hass)
    devreg, entreg = dr.async_get(hass), er.async_get(hass)
    from homeassistant.helpers import area_registry as ar

    room = ar.async_get(hass).async_create("Wohnzimmer")
    own_dev = devreg.async_get_or_create(config_entry_id=own_entry.entry_id, identifiers={("hapanel", "d1")})
    devreg.async_update_device(own_dev.id, area_id=room.id)
    esp_dev = devreg.async_get_or_create(config_entry_id=esp_entry.entry_id,
                                         connections={(dr.CONNECTION_NETWORK_MAC, MAC)})
    old_sat = entreg.async_get_or_create("assist_satellite", "hapanel", "d1_voice", device_id=own_dev.id,
                                         config_entry=own_entry, suggested_object_id="xl_sprachassistent")
    old_pipe = entreg.async_get_or_create("select", "hapanel", "d1-pipeline", device_id=own_dev.id,
                                          config_entry=own_entry, suggested_object_id="xl_assistent")
    sat = entreg.async_get_or_create("assist_satellite", "esphome", f"{MAC}-assist_satellite", device_id=esp_dev.id,
                                     config_entry=esp_entry, suggested_object_id="hapanel_assist_satellite")
    pipe = entreg.async_get_or_create("select", "esphome", f"{MAC}-pipeline", device_id=esp_dev.id,
                                      config_entry=esp_entry, suggested_object_id="hapanel_assistant")
    dev = {"network": {"mac": MAC.upper()}, "voice": {"enabled": True}}
    hub = _Hub(hass, dev)

    assert assist_satellite.voice_feature(hub, "d1") == "voice"  # ESPHome legt Satellit/Assistenten an
    assert esphome_voice.async_check(hass, hub, "d1") is True
    st = dev["esp_voice"]
    assert st["mode"] and st["old"] == {"satellite": old_sat.entity_id, "pipeline": old_pipe.entity_id}
    assert not st.get("renamed")  # eigene Entitäten belegen die IDs noch
    # Plattform entfernt die eigenen Entitäten (SIGNAL_PROVIDERS), danach Umbenennen
    entreg.async_remove(old_sat.entity_id)
    entreg.async_remove(old_pipe.entity_id)
    assert esphome_voice.async_check(hass, hub, "d1") is False
    assert st["renamed"]
    assert entreg.async_get(sat.entity_id) is None or sat.entity_id == old_sat.entity_id
    assert entreg.async_get(old_sat.entity_id).platform == "esphome"
    assert entreg.async_get(old_pipe.entity_id).unique_id == f"{MAC}-pipeline"
    assert devreg.async_get(esp_dev.id).area_id == room.id
    assert pipe.entity_id != old_pipe.entity_id
    await hass.async_block_till_done()


async def test_no_esphome_device_no_mode(hass):
    dev = {"network": {"mac": MAC}, "voice": {"enabled": True}}
    hub = _Hub(hass, dev)
    assert esphome_voice.async_check(hass, hub, "d1") is False
    assert assist_satellite.voice_feature(hub, "d1") is None
    assert esphome_voice.esp_info(hass, dev) == {"mode": False}


async def test_back_without_esphome_restores_ids_and_link(hass):
    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    own_entry = MockConfigEntry(domain="hapanel", data={})
    own_entry.add_to_hass(hass)
    devreg, entreg = dr.async_get(hass), er.async_get(hass)
    own_dev = devreg.async_get_or_create(config_entry_id=own_entry.entry_id, identifiers={("hapanel", "d1")})
    esp_dev = devreg.async_get_or_create(config_entry_id=esp_entry.entry_id, connections={(dr.CONNECTION_NETWORK_MAC, MAC)})
    old = entreg.async_get_or_create("assist_satellite", "hapanel", "d1_voice", device_id=own_dev.id,
                                     config_entry=own_entry, suggested_object_id="xl_sprachassistent")
    sat = entreg.async_get_or_create("assist_satellite", "esphome", f"{MAC}-assist_satellite", device_id=esp_dev.id,
                                     config_entry=esp_entry, suggested_object_id="hapanel_assist_satellite")
    dev = {"network": {"mac": MAC}, "voice": {"enabled": True}}
    hub = _Hub(hass, dev)
    assert esphome_voice.async_check(hass, hub, "d1")
    # Link „Konfigurieren“ am ESPHome-Gerät
    assert devreg.async_get(esp_dev.id).configuration_url == "homeassistant://hapanel?device=d1"
    entreg.async_remove(old.entity_id)
    esphome_voice.async_check(hass, hub, "d1")
    assert entreg.async_get(old.entity_id).platform == "esphome"
    # ESPHome-Satellit deaktiviert → zurück: alte ID frei, eigene Entität bekommt sie wieder
    entreg.async_update_entity(old.entity_id, disabled_by=er.RegistryEntryDisabler.USER)
    assert esphome_voice.async_check(hass, hub, "d1") is True
    assert entreg.async_get(old.entity_id) is None
    assert entreg.async_get_entity_id("assist_satellite", "esphome", f"{MAC}-assist_satellite").endswith("_esphome")
    again = entreg.async_get_or_create("assist_satellite", "hapanel", "d1_voice", device_id=own_dev.id,
                                       config_entry=own_entry, suggested_object_id="kuche_xl_sprachassistent")
    esphome_voice.async_check(hass, hub, "d1")
    assert entreg.async_get_entity_id("assist_satellite", "hapanel", "d1_voice") == old.entity_id
    assert again.unique_id == "d1_voice" and sat.unique_id.endswith("assist_satellite")
    await hass.async_block_till_done()
