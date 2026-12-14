"""HP-131: das Wiki in der Integration (frontend/wiki) entspricht docs/wiki – sonst tools/sync_wiki.py ausführen."""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_wiki_copy_in_sync() -> None:
    src = {p.name: p.read_bytes() for p in (ROOT / "docs" / "wiki").glob("*.md")}
    dst = {p.name: p.read_bytes() for p in (ROOT / "custom_components" / "hapanel" / "frontend" / "wiki").glob("*.md")}
    assert src == dst, "python tools/sync_wiki.py"


def test_wiki_images_in_sync() -> None:
    src_dir = ROOT / "docs" / "images" / "wiki"
    src = {str(p.relative_to(src_dir)): p.read_bytes() for p in src_dir.rglob("*") if p.is_file()}
    dst_dir = ROOT / "custom_components" / "hapanel" / "frontend" / "wiki" / "images"
    dst = {str(p.relative_to(dst_dir)): p.read_bytes() for p in dst_dir.rglob("*") if p.is_file()}
    assert src == dst, "python tools/sync_wiki.py"


def test_wiki_page_links_use_md() -> None:
    """Seitenlinks in docs/wiki immer als Seite.md (Wiki-Fenster in HA); tools/publish_wiki.py entfernt .md fürs GitHub-Wiki."""
    src = ROOT / "docs" / "wiki"
    pages = {p.stem for p in src.glob("*.md")}
    link = re.compile(r"\]\((?!https?://|#|/|\.\./)([^)\s#]+)(?:#[^)\s]*)?\)")
    bad = [f"{p.name}: {m.group(0)}" for p in src.glob("*.md") for m in link.finditer(p.read_text(encoding="utf-8")) if m.group(1) in pages]
    assert not bad, bad


def test_publish_wiki_strips_md() -> None:
    spec = importlib.util.spec_from_file_location("publish_wiki", ROOT / "tools" / "publish_wiki.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = mod.convert("[A](Installation.md) [B](Cards.de.md#card-mod) [C](https://x.org/a.md) ![i](../images/wiki/a.svg)")
    assert out == (
        "[A](Installation) [B](Cards.de#card-mod) [C](https://x.org/a.md) "
        "![i](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/wiki/a.svg)"
    )
