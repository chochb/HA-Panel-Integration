"""ab 3.1.3b4: Beta-Release nach Version wählen, nicht nach Veröffentlichung."""
from custom_components.hapanel.dist import _release_key


def test_release_key_orders_by_version() -> None:
    rels = [
        {"tag_name": "v3.3.4b4", "published_at": "2026-12-16T11:43:45Z"},
        {"tag_name": "v3.3.4b3", "published_at": "2026-12-16T11:43:53Z"},
        {"tag_name": "v3.3.3", "published_at": "2026-12-15T10:00:00Z"},
        {"tag_name": "v3.3.4rc1", "published_at": "2026-12-14T10:00:00Z"},
        {"tag_name": "v3.3.4", "published_at": "2026-12-13T10:00:00Z"},
    ]
    order = [r["tag_name"] for r in sorted(rels, key=_release_key, reverse=True)]
    assert order == ["v3.3.4", "v3.3.4rc1", "v3.3.4b4", "v3.3.4b3", "v3.3.3"]


def test_release_key_unreadable_tag_sorts_last() -> None:
    assert _release_key({"tag_name": "nightly"}) < _release_key({"tag_name": "v1.0b1"})
