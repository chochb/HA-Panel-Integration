"""HP-131: das Wiki in der Integration (frontend/wiki) entspricht docs/wiki – sonst tools/sync_wiki.py ausführen."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_wiki_copy_in_sync() -> None:
    src = {p.name: p.read_bytes() for p in (ROOT / "docs" / "wiki").glob("*.md")}
    dst = {p.name: p.read_bytes() for p in (ROOT / "custom_components" / "hapanel" / "frontend" / "wiki").glob("*.md")}
    assert src == dst, "python tools/sync_wiki.py"


def test_wiki_images_in_sync() -> None:
    src = {p.name: p.read_bytes() for p in (ROOT / "docs" / "images" / "wiki").glob("*")}
    dst = {p.name: p.read_bytes() for p in (ROOT / "custom_components" / "hapanel" / "frontend" / "wiki" / "images").glob("*")}
    assert src == dst, "python tools/sync_wiki.py"
