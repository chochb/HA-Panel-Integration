"""Timer-Namen aus nur einem Artikel/Possessivwort gelten als namenlos (ab 3.2.8b5)."""

from datetime import timedelta
from types import SimpleNamespace

from custom_components.hapanel import timer_names


def test_filler_names_become_empty():
    for raw in ("Den", "den", " Der ", "meinen", "Den.", "the", "My", "la", "het", "il", None, ""):
        assert timer_names.clean(raw) == "", raw


def test_real_names_stay():
    for raw in ("Pizza", "Den Pizza", "Nudeln", "Dennis", "Eier", "Lasagne", "Tee"):
        assert timer_names.clean(raw) == raw


def test_timer_json_uses_clean_name():
    from homeassistant.util import dt as dt_util

    from custom_components.hapanel.timer_list import timer_json

    now = dt_util.utcnow()
    item = SimpleNamespace(timer_id="t1", name="Den", total_duration=timedelta(minutes=3), status="active",
                           remaining_at=lambda n: timedelta(minutes=3))
    assert timer_json(item, now)["name"] == ""
