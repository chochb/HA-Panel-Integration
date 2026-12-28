"""Klingeltöne und Klingeldauer (ab 3.2.8rc2)."""

from custom_components.hapanel import timer_sounds as ts


def test_files_exist_and_are_joinable():
    for tone in (*ts.FILE_TONES, ts.GONG, "silence"):
        data = (ts.SOUNDS_DIR / f"{tone}.mp3").read_bytes()
        # ohne ID3-Kopf, beginnt mit einem MPEG-Frame (Sync 0xFFE)
        assert data[:3] != b"ID3" and data[0] == 0xFF and data[1] & 0xE0 == 0xE0, tone
    body = ts._build("oxygen", 3)
    part = (ts.SOUNDS_DIR / "oxygen.mp3").read_bytes() + (ts.SOUNDS_DIR / "silence.mp3").read_bytes()
    assert body == part * 3


def test_repeats_and_urls():
    assert ts.repeats("oxygen", "short") == 3
    assert ts.repeats("oxygen", "1m") == 19
    assert ts.repeats("helium", "30s") == 3
    assert ts.ring_url("blip", "short") == "/api/hapanel/ring/gong/3.mp3"
    assert ts.ring_url("argon", "until_confirmed") == "/api/hapanel/ring/argon/74.mp3"
    assert ts.ring_seconds("bogus") is None
    assert 55 < ts.ring_length("oxygen", "1m") < 65


def test_custom_url_only_safe_prefixes():
    assert ts.custom_url({"timer_sound_url": " /local/a.mp3 "}) == "/local/a.mp3"
    assert ts.custom_url({"timer_sound_url": "javascript:x"}) == ""
    assert ts.custom_url({}) == ""


async def test_ring_view(hass, hass_client_no_auth):
    from homeassistant.setup import async_setup_component

    await async_setup_component(hass, "http", {})
    hass.http.register_view(ts.RingView())
    client = await hass_client_no_auth()
    r = await client.get("/api/hapanel/ring/oxygen/2.mp3")
    assert r.status == 200 and r.headers["Content-Type"] == "audio/mpeg"
    assert await r.read() == ts._build("oxygen", 2)
    assert (await client.get("/api/hapanel/ring/../2.mp3")).status == 404
    assert (await client.get("/api/hapanel/ring/oxygen/999.mp3")).status == 404
    assert (await client.get("/api/hapanel/ring/secrets/2.mp3")).status == 404


def test_ring_at_from_old_settings_all_combinations():
    """ab 3.2.8rc2: „Klingelt auf“ aus Ton (off = Display still) × Timer-Ende auf × Lautsprecher gewählt."""
    from custom_components.hapanel.timer_sounds import ring_at

    expect = {
        ("off", "display", True): "none", ("off", "speaker", True): "speaker", ("off", "both", True): "speaker",
        ("oxygen", "display", True): "display", ("oxygen", "speaker", True): "speaker", ("oxygen", "both", True): "both",
        ("default", "both", True): "both",
        # ohne Lautsprecher zählt nur das Display
        ("off", "speaker", False): "none", ("off", "both", False): "none", ("chime", "speaker", False): "display",
    }
    for (sound, target, spk), want in expect.items():
        cfg = {"timer_sound": sound, "speaker_timer": target, "speaker": "media_player.hp" if spk else ""}
        assert ring_at(cfg) == want, (sound, target, spk)


def test_ring_at_changes_round_trip_and_mode_override():
    import pytest

    from custom_components.hapanel.timer_sounds import ring_at, ring_at_changes

    for tone in ("off", "default", "oxygen"):
        for choice in ("none", "display", "speaker", "both"):
            cfg = {"timer_sound": tone, "speaker_timer": "display", "speaker": "media_player.hp"}
            cfg.update(ring_at_changes(choice, cfg))
            assert ring_at(cfg) == choice, (tone, choice)
            if choice != "none":
                assert cfg["timer_sound"] == (tone if tone != "off" else "default")  # Klingelton bleibt
    # Modus „Ton bei Timer-Ende: Aus“ überschreibt nur timer_sound → Display still, Lautsprecher klingelt weiter
    base = {"timer_sound": "oxygen", "speaker_timer": "both", "speaker": "media_player.hp"}
    assert ring_at({**base, "timer_sound": "off"}) == "speaker"
    assert ring_at({**base, "speaker_timer": "display", "timer_sound": "off"}) == "none"
    with pytest.raises(ValueError):
        ring_at_changes("x", base)
    # ab 3.2.8rc5: Nirgends merkt sich den Klingelton
    cfg = dict(base)
    cfg.update(ring_at_changes("none", cfg))
    assert cfg["timer_sound"] == "off" and cfg["timer_sound_keep"] == "oxygen"
    cfg.update(ring_at_changes("display", cfg))
    assert cfg["timer_sound"] == "oxygen"


async def test_ring_at_saved_via_voice_config(hass):
    from custom_components.hapanel import assist_satellite

    from custom_components.hapanel.timer_sounds import ring_at

    cfg = assist_satellite.config({"voice": {"timer_sound": "off", "speaker_timer": "speaker", "speaker": "media_player.hp"}})
    assert ring_at(cfg) == "speaker" and "timer_ring_at" not in cfg  # abgeleitet, nicht gespeichert


async def test_ring_mix_ducks_ring_under_speech(tmp_path):
    """ab 3.2.8rc2: Klingeln läuft weiter, die Ansage kommt dazu, das Klingeln ist darunter deutlich leiser."""
    import asyncio
    import shutil

    import pytest

    from custom_components.hapanel import timer_sounds as t

    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg fehlt")
    sp = tmp_path / "s.mp3"
    p = await asyncio.create_subprocess_exec("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=300:d=2.5",
                                             "-c:a", "libmp3lame", str(sp))
    await p.wait()
    ring = t.ring_bytes("oxygen", "short")
    out = await t.async_mix("ffmpeg", ring, sp.read_bytes())
    assert abs(t.mix_seconds(out) - t.ring_length("oxygen", "short")) < 0.3  # Klingeln nicht abgeschnitten

    async def level(data: bytes, start: float, dur: float) -> float:
        f = tmp_path / "x.mp3"
        f.write_bytes(data)
        q = await asyncio.create_subprocess_exec("ffmpeg", "-hide_banner", "-ss", str(start), "-t", str(dur), "-i", str(f),
                                                 "-af", "highpass=f=1000,volumedetect", "-f", "null", "-",
                                                 stderr=asyncio.subprocess.PIPE)
        _, err = await q.communicate()
        return float(err.decode().split("mean_volume:")[1].split("dB")[0])

    assert abs(await level(out, 0, 1.4) - await level(ring, 0, 1.4)) < 1  # vor der Ansage voll
    assert await level(out, 1.8, 2) < await level(ring, 1.8, 2) - 10  # während der Ansage leiser
    url = t.store_mix(out)
    assert url.startswith(t.MIX_URL) and t._MIXES[url.rsplit("/", 1)[1][:-4]] == out
