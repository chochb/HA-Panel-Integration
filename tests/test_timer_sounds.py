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
