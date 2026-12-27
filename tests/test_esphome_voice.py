"""Sprache über das ESPHome-Gerät des Displays (ab 3.2.2b1, App ab 3.4.2b3)."""

import json

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.helpers import device_registry as dr, entity_registry as er  # noqa: E402
from pytest_homeassistant_custom_component.common import MockConfigEntry  # noqa: E402

from custom_components.hapanel import assist_satellite, esphome_voice  # noqa: E402

MAC = "00:a9:0b:9c:f9:43"


@pytest.fixture(autouse=True)
def _no_retries():
    yield
    esphome_voice.cancel_retries()
    esphome_voice._SYNCED.clear()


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
    # Registry-Eintrag weg, Zustand noch da (wie im Registry-Ereignis „remove“) → nicht umbenennen, später erneut
    hass.states.async_set(old_sat.entity_id, "idle")
    assert esphome_voice.async_check(hass, hub, "d1") is False
    assert not st.get("renamed") and "d1" in esphome_voice._TIMERS
    hass.states.async_remove(old_sat.entity_id)
    esphome_voice.cancel_retries()
    # ESPHome-Entitäten noch ohne ersten Zustand (werden noch hinzugefügt) → warten
    assert esphome_voice.async_check(hass, hub, "d1") is False
    assert not st.get("renamed")
    hass.states.async_set(sat.entity_id, "idle")
    hass.states.async_set(pipe.entity_id, "preferred")
    esphome_voice.cancel_retries()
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
    hass.states.async_set(sat.entity_id, "idle")
    esphome_voice.async_check(hass, hub, "d1")
    assert entreg.async_get(old.entity_id).platform == "esphome"
    # ESPHome-Satellit deaktiviert → zurück: alte ID frei, eigene Entität bekommt sie wieder
    entreg.async_update_entity(old.entity_id, disabled_by=er.RegistryEntryDisabler.USER)
    # HA entlädt den ESPHome-Satelliten noch (Zustand da) → noch nicht umbenennen, sonst bleibt ein Geist
    hass.states.async_set(old.entity_id, "idle")
    assert esphome_voice.async_check(hass, hub, "d1") is True
    assert entreg.async_get(old.entity_id).platform == "esphome" and not dev["esp_voice"].get("released")
    hass.states.async_remove(old.entity_id)
    esphome_voice.cancel_retries()
    assert esphome_voice.async_check(hass, hub, "d1") is False
    assert entreg.async_get(old.entity_id) is None
    assert entreg.async_get_entity_id("assist_satellite", "esphome", f"{MAC}-assist_satellite").endswith("_esphome")
    again = entreg.async_get_or_create("assist_satellite", "hapanel", "d1_voice", device_id=own_dev.id,
                                       config_entry=own_entry, suggested_object_id="kuche_xl_sprachassistent")
    # Zustand der alten ID (ESPHome) noch da bzw. eigene Entität noch ohne Zustand → später erneut
    hass.states.async_set(old.entity_id, "idle")
    esphome_voice.async_check(hass, hub, "d1")
    assert entreg.async_get_entity_id("assist_satellite", "hapanel", "d1_voice") == again.entity_id
    assert "d1" in esphome_voice._TIMERS
    hass.states.async_remove(old.entity_id)
    hass.states.async_set(again.entity_id, "idle")
    esphome_voice.cancel_retries()
    esphome_voice.async_check(hass, hub, "d1")
    assert entreg.async_get_entity_id("assist_satellite", "hapanel", "d1_voice") == old.entity_id
    assert dev["esp_voice"]["restored"]
    # wieder an: alte IDs bleiben die ursprünglichen
    entreg.async_update_entity(entreg.async_get_entity_id("assist_satellite", "esphome", f"{MAC}-assist_satellite"),
                               disabled_by=None)
    esphome_voice.async_check(hass, hub, "d1")
    assert dev["esp_voice"]["old"]["satellite"] == old.entity_id
    assert again.unique_id == "d1_voice" and sat.unique_id.endswith("assist_satellite")
    await hass.async_block_till_done()


def test_only_one_owner_per_mac():
    class H:
        devices = {"old": {"network": {"mac": MAC}, "last_seen": "2026-12-01T00:00:00"},
                   "new": {"network": {"mac": MAC.upper()}, "last_seen": "2026-12-23T00:00:00"},
                   "other": {"network": {"mac": "aa:bb:cc:dd:ee:ff"}}}
        online: dict = {}

    hub = H()
    assert esphome_voice.is_owner(hub, "new") and not esphome_voice.is_owner(hub, "old")
    assert esphome_voice.is_owner(hub, "other")
    hub.online = {"old": print}  # verbunden schlägt zuletzt gesehen
    assert esphome_voice.is_owner(hub, "old") and not esphome_voice.is_owner(hub, "new")


async def test_old_ids_from_deleted_entries_after_start(hass):
    """HA-Start: Plattform entfernt die eigenen Entitäten vor der Prüfung → alte IDs aus deleted_entities."""
    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    own_entry = MockConfigEntry(domain="hapanel", data={})
    own_entry.add_to_hass(hass)
    devreg, entreg = dr.async_get(hass), er.async_get(hass)
    own_dev = devreg.async_get_or_create(config_entry_id=own_entry.entry_id, identifiers={("hapanel", "d1")})
    esp_dev = devreg.async_get_or_create(config_entry_id=esp_entry.entry_id, connections={(dr.CONNECTION_NETWORK_MAC, MAC)})
    old = entreg.async_get_or_create("assist_satellite", "hapanel", "d1_voice", device_id=own_dev.id,
                                     config_entry=own_entry, suggested_object_id="bad_sprachassistent")
    sat = entreg.async_get_or_create("assist_satellite", "esphome", f"{MAC}-assist_satellite", device_id=esp_dev.id,
                                     config_entry=esp_entry, suggested_object_id="bad_assist_satellit")
    entreg.async_remove(old.entity_id)
    hass.states.async_set(sat.entity_id, "idle")
    # Stand von 3.2.2b1: Umzug lief ohne alte IDs
    dev = {"network": {"mac": MAC}, "voice": {"enabled": True}, "esp_voice": {"mode": True, "renamed": True}}
    hub = _Hub(hass, dev)
    esphome_voice.async_check(hass, hub, "d1")
    assert dev["esp_voice"]["old"] == {"satellite": old.entity_id}
    assert entreg.async_get(old.entity_id).platform == "esphome" and dev["esp_voice"]["renamed"]
    await hass.async_block_till_done()


def test_common_prefix():
    p = esphome_voice._prefix
    assert p(["az_az_x2_aktivierungswort", "az_az_x2_aktivierungswort_2", "az_az_x2_bluetooth_proxy"]) == "az_az_x2_"
    assert p(["wz_xl_bildschirm", "wz_xl_helligkeit"]) == "wz_xl_"
    assert p(["a_b", "c_d"]) == "" and p(["only_one"]) == ""


async def test_migration_uses_ha_panel_words_not_esphome_default(hass):
    """Erstes Verbinden: ESPHome schickt „kein Aktivwort“ für Wort 2, App meldet nur Wort 1 → HA-Panel-Wahl gilt."""
    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    esp_dev = dr.async_get(hass).async_get_or_create(config_entry_id=esp_entry.entry_id,
                                                     connections={(dr.CONNECTION_NETWORK_MAC, MAC)})
    entreg = er.async_get(hass)
    ents = {}
    for key in ("wake_word", "wake_word_2"):
        ents[key] = entreg.async_get_or_create("select", "esphome", f"{MAC}-{key}", device_id=esp_dev.id,
                                               config_entry=esp_entry, suggested_object_id=f"xl_{key}")
        hass.states.async_set(ents[key].entity_id, "Hey Jarvis" if key == "wake_word" else "No wake word",
                              {"options": ["No wake word", "Hey Jarvis", "Hey Niles", "Okay Nabu"]})
    dev = {"network": {"mac": MAC}, "voice": {"enabled": True, "wake_word": "hey_jarvis", "wake_word_2": "custom",
                                              "custom_url": "/local/wakewords/hey_niles.json"},
           "voice_custom": {"name": "Hey Niles", "ok": True},
           "esp_voice": {"mode": True, "app": {"connected": True, "active": ["hey_jarvis"],
                                               "words": {"hey_jarvis": "Hey Jarvis"}}}}
    hub = _Hub(hass, dev)
    assert esphome_voice._wanted(hass, hub, "d1", ents) == {"wake_word_2": "Hey Niles"}
    # nach dem Umzug (z. B. HA-Neustart): was die App hört
    dev["esp_voice"]["selected"] = True
    dev["esp_voice"]["app"]["active"] = ["hey_jarvis", "hey_niles"]
    dev["esp_voice"]["app"]["words"]["hey_niles"] = "Hey Niles"
    assert esphome_voice._wanted(hass, hub, "d1", ents) == {"wake_word_2": "Hey Niles"}


async def test_rest_of_esphome_entities_get_ha_panel_prefix(hass):
    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    own_entry = MockConfigEntry(domain="hapanel", data={})
    own_entry.add_to_hass(hass)
    devreg, entreg = dr.async_get(hass), er.async_get(hass)
    own_dev = devreg.async_get_or_create(config_entry_id=own_entry.entry_id, identifiers={("hapanel", "d1")})
    esp_dev = devreg.async_get_or_create(config_entry_id=esp_entry.entry_id, connections={(dr.CONNECTION_NETWORK_MAC, MAC)})
    for uid, obj in (("screen", "wz_xl_bildschirm"), ("bright", "wz_xl_helligkeit")):
        entreg.async_get_or_create("light", "hapanel", f"d1-{uid}", device_id=own_dev.id, config_entry=own_entry,
                                   suggested_object_id=obj)
    sat = entreg.async_get_or_create("assist_satellite", "esphome", f"{MAC}-assist_satellite", device_id=esp_dev.id,
                                     config_entry=esp_entry, suggested_object_id="wz_xl_sprachassistent")
    made = {}
    for dom, key, obj in (("select", "wake_word", "xl_aktivierungswort"), ("select", "wake_word_2", "xl_aktivierungswort_2"),
                          ("switch", "bluetooth_proxy", "xl_bluetooth_proxy"), ("timer_list", "timer", "xl_timer")):
        made[obj] = entreg.async_get_or_create(dom, "esphome", f"{MAC}-{key}", device_id=esp_dev.id,
                                               config_entry=esp_entry, suggested_object_id=obj)
    taken = entreg.async_get_or_create("timer_list", "other", "x", suggested_object_id="wz_xl_timer")
    pairs = esphome_voice._name_rest(hass, entreg, "d1", esp_dev, {"satellite": sat.entity_id})
    assert esphome_voice._apply(hass, entreg, pairs)  # Eintrag nicht geladen: gleich umbenannt
    assert entreg.async_get("select.wz_xl_aktivierungswort").unique_id == f"{MAC}-wake_word"
    assert entreg.async_get("select.wz_xl_aktivierungswort_2").unique_id == f"{MAC}-wake_word_2"
    assert entreg.async_get("switch.wz_xl_bluetooth_proxy").platform == "esphome"
    assert entreg.async_get(taken.entity_id).platform == "other"  # belegt → bleibt
    assert entreg.async_get("timer_list.xl_timer") is not None
    assert entreg.async_get(sat.entity_id) is not None  # alte IDs bleiben


async def test_rename_only_with_esphome_entry_unloaded(hass, monkeypatch):
    """Ab 3.2.2.1: geladener ESPHome-Eintrag → entladen, umbenennen, wieder laden (sonst toter Satellit nach
    Neuverbinden der App, „…-assist_satellite already exists“)."""
    from homeassistant.config_entries import ConfigEntryState

    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    esp_entry.mock_state(hass, ConfigEntryState.LOADED)
    entreg = er.async_get(hass)
    sat = entreg.async_get_or_create("assist_satellite", "esphome", f"{MAC}-assist_satellite", config_entry=esp_entry,
                                     suggested_object_id="xl_assist_satellite")
    import asyncio

    steps: list[str] = []
    gate = asyncio.Event()

    async def unload(entry_id):
        await gate.wait()
        steps.append(f"unload:{entreg.async_get(sat.entity_id) is not None}")
        esp_entry.mock_state(hass, ConfigEntryState.NOT_LOADED)
        return True

    async def setup(entry_id):
        steps.append(f"setup:{entreg.async_get('assist_satellite.wz_xl_sprachassistent') is not None}")
        esp_entry.mock_state(hass, ConfigEntryState.LOADED)
        return True

    monkeypatch.setattr(esphome_voice, "OFFLINE_DELAY_S", 0)
    monkeypatch.setattr(hass.config_entries, "async_unload", unload)
    monkeypatch.setattr(hass.config_entries, "async_setup", setup)
    pairs = [(sat.entity_id, "assist_satellite.wz_xl_sprachassistent")]
    assert not esphome_voice._apply(hass, entreg, pairs)  # läuft im Hintergrund
    assert not esphome_voice._apply(hass, entreg, pairs)  # kein zweites Entladen
    assert entreg.async_get(sat.entity_id) is not None  # im Betrieb nicht umbenannt
    gate.set()
    await hass.async_block_till_done()
    assert steps == ["unload:True", "setup:True"]
    assert entreg.async_get("assist_satellite.wz_xl_sprachassistent").unique_id == f"{MAC}-assist_satellite"
    assert not esphome_voice._OFFLINE


async def test_restart_keeps_wake_word_slots_when_app_order_differs(hass):
    """Nach HA-Neustart: App hört dieselben Wörter in anderer Reihenfolge → Auswahlen bleiben, nichts wird getauscht."""
    esp_entry = MockConfigEntry(domain="esphome", data={})
    esp_entry.add_to_hass(hass)
    esp_dev = dr.async_get(hass).async_get_or_create(config_entry_id=esp_entry.entry_id,
                                                     connections={(dr.CONNECTION_NETWORK_MAC, MAC)})
    entreg = er.async_get(hass)
    ents = {key: entreg.async_get_or_create("select", "esphome", f"{MAC}-{key}", device_id=esp_dev.id,
                                            config_entry=esp_entry, suggested_object_id=f"az_{key}")
            for key in ("wake_word", "wake_word_2")}
    opts = {"options": ["No wake word", "Hey Jarvis", "Hey Niles", "Okay Nabu"]}
    hass.states.async_set(ents["wake_word"].entity_id, "Hey Jarvis", opts)
    hass.states.async_set(ents["wake_word_2"].entity_id, "Okay Nabu", opts)
    dev = {"network": {"mac": MAC}, "voice": {"enabled": True},
           "esp_voice": {"mode": True, "selected": True,
                         "app": {"connected": True, "active": ["okay_nabu", "hey_jarvis"],
                                 "words": {"okay_nabu": "Okay Nabu", "hey_jarvis": "Hey Jarvis"}}}}
    hub = _Hub(hass, dev)
    assert esphome_voice._wanted(hass, hub, "d1", ents) == {}
    # Wort 2 nach dem Start leer: nur das fehlende Wort ergänzen, Wort 1 bleibt
    hass.states.async_set(ents["wake_word_2"].entity_id, "No wake word", opts)
    assert esphome_voice._wanted(hass, hub, "d1", ents) == {"wake_word_2": "Okay Nabu"}
