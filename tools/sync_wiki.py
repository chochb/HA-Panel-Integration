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
# Bilder der Wiki-Seiten (docs/images/wiki) mitliefern: in HA ohne Internet und schon vor dem Merge sichtbar
IMG_SRC = ROOT / "docs" / "images" / "wiki"
IMG_DST = DST / "images"
IMG_DST.mkdir(exist_ok=True)
for old in IMG_DST.iterdir():
    if not (IMG_SRC / old.name).exists():
        old.unlink()
for f in IMG_SRC.glob("*"):
    shutil.copyfile(f, IMG_DST / f.name)
print(f"{len(list(DST.glob('*.md')))} pages, {len(list(IMG_DST.iterdir()))} images")
