"""docs/wiki nach custom_components/hapanel/frontend/wiki kopieren (HP-131: Wiki in HA lesbar). Nach jeder Wiki-Änderung ausführen."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "wiki"
DST = ROOT / "custom_components" / "hapanel" / "frontend" / "wiki"

DST.mkdir(parents=True, exist_ok=True)
for old in DST.glob("*.md"):
    if not (SRC / old.name).exists():
        old.unlink()
for f in SRC.glob("*.md"):
    shutil.copyfile(f, DST / f.name)
print(f"{len(list(DST.glob('*.md')))} pages")
