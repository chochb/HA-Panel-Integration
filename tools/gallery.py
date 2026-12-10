"""Build the README slideshow (animated WebP) from docs/images/screens.

python3 tools/gallery.py  ->  docs/images/gallery-en.webp, docs/images/gallery-de.webp
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCREENS = ROOT / "docs/images/screens"
W, H, BAR = 1280, 800, 72
HOLD, FADE, STEPS = 3500, 80, 1
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

SLIDES = [
    ("hero-xl.jpg", "Your dashboard, drawn natively", "Dein Dashboard, nativ gezeichnet"),
    ("themes.jpg", "Your theme, light or dark", "Dein Theme, hell oder dunkel"),
    ("live-activities.jpg", "Live activities and live badges", "Live-Aktivitäten und Live-Badges"),
    ("popups.jpg", "Pop-ups and more-info dialogs", "Pop-ups und Detaildialoge"),
    ("screensaver.jpg", "Screensaver: clock, photos, weather behind glass", "Bildschirmschoner: Uhr, Fotos, Wetter hinter Glas"),
    ("m3-overview-light.jpg", "M3 Cards and popular custom cards", "M3 Cards und beliebte Custom Cards"),
    ("sidebar-overview.jpg", "Every setting in Home Assistant", "Alle Einstellungen in Home Assistant"),
    ("settings-display.jpg", "Settings on the display, even without HA", "Einstellungen am Display, auch ohne HA"),
]


def frame(img_name: str, caption: str) -> Image.Image:
    canvas = Image.new("RGB", (W, H), (18, 20, 24))
    img = Image.open(SCREENS / img_name).convert("RGB")
    box_w, box_h = W - 48, H - BAR - 32
    scale = min(box_w / img.width, box_h / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    canvas.paste(img, ((W - img.width) // 2, 16 + (box_h - img.height) // 2))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, 34)
    tw = draw.textlength(caption, font=font)
    draw.text(((W - tw) / 2, H - BAR + 8), caption, font=font, fill=(236, 238, 242))
    return canvas


def dots(img: Image.Image, idx: int) -> Image.Image:
    draw = ImageDraw.Draw(img)
    n, gap = len(SLIDES), 18
    x0 = (W - (n - 1) * gap) / 2
    for i in range(n):
        r = 5 if i == idx else 3
        col = (236, 238, 242) if i == idx else (110, 114, 122)
        draw.ellipse((x0 + i * gap - r, H - 14 - r, x0 + i * gap + r, H - 14 + r), fill=col)
    return img


def build(lang: int, out: Path) -> None:
    base = [dots(frame(f, cap[lang]), i) for i, (f, *cap) in enumerate(SLIDES)]
    frames, durations = [], []
    for i, cur in enumerate(base):
        frames.append(cur)
        durations.append(HOLD)
        nxt = base[(i + 1) % len(base)]
        for s in range(1, STEPS):
            frames.append(Image.blend(cur, nxt, s / STEPS))
            durations.append(FADE)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, quality=70, method=6, kmin=1, kmax=1, allow_mixed=False)
    print(out.name, round(out.stat().st_size / 1024), "KB")


if __name__ == "__main__":
    build(0, ROOT / "docs/images/gallery-en.webp")
    build(1, ROOT / "docs/images/gallery-de.webp")
