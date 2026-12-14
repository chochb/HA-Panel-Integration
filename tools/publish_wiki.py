"""docs/wiki für das GitHub-Wiki (HA-Panel-Integration.wiki.git) aufbereiten.

Aufruf: python tools/publish_wiki.py <Klon des .wiki-Repos>

docs/wiki bleibt die Quelle (Links mit .md, damit sie im Repo und im Wiki-Fenster in HA
funktionieren). Das GitHub-Wiki zeigt Links auf "Seite.md" aber als Rohtext, deshalb hier:
- relative Seitenlinks: (Seite.md) / (Seite.md#anker) -> (Seite) / (Seite#anker)
- Bilder ../images/... -> raw.githubusercontent.com (das Wiki-Repo hat keine Bilder)
Danach im Wiki-Klon committen und pushen.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "wiki"
RAW = "https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/"

# Markdown-Link (...) bzw. HTML href="..." auf eine lokale Seite mit .md
MD_LINK = re.compile(r"\]\((?!https?://|/)([^)\s#]+)\.md((?:#[^)\s]*)?)\)")
HTML_LINK = re.compile(r'href="(?!https?://|/)([^"#]+)\.md((?:#[^"]*)?)"')
IMG = re.compile(r"(\]\(|src=\")\.\./images/")


def convert(text: str) -> str:
    text = MD_LINK.sub(r"](\1\2)", text)
    text = HTML_LINK.sub(r'href="\1\2"', text)
    return IMG.sub(lambda m: m.group(1) + RAW, text)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    dst = Path(sys.argv[1])
    if not (dst / ".git").exists():
        sys.exit(f"{dst} ist kein Git-Klon des Wiki-Repos")
    names = {f.name for f in SRC.glob("*.md")}
    for old in dst.glob("*.md"):
        if old.name not in names:
            old.unlink()
    for f in sorted(SRC.glob("*.md")):
        (dst / f.name).write_text(convert(f.read_text(encoding="utf-8")), encoding="utf-8")
    left = [p.name for p in dst.glob("*.md") if MD_LINK.search(p.read_text(encoding="utf-8"))]
    if left:
        sys.exit(f".md-Links übrig in: {', '.join(left)}")
    print(f"{len(names)} pages written to {dst}")


if __name__ == "__main__":
    main()
