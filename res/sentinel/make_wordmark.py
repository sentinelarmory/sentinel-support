"""Render the Sentinel Support wordmark used at the top of the home page.

flutter/assets/logo_dark.png and logo_light.png (shown max 300x60, rendered at 2x = 600x120).
Needs JetBrains Mono (OFL, github.com/JetBrains/JetBrainsMono):
  python3 res/sentinel/make_wordmark.py <dir with JetBrainsMono-ExtraBold.ttf and -Medium.ttf>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from make_icons import tile  # noqa: E402  (same shield + cursor tile as the app icon)

ROOT = Path(__file__).resolve().parents[2]
W, H = 600, 120
CYAN = (0, 212, 255)
MINT = (127, 255, 176)


def render(fonts: Path, dark: bool) -> Image.Image:
    bold = ImageFont.truetype(str(fonts / "JetBrainsMono-ExtraBold.ttf"), 54)
    medium = ImageFont.truetype(str(fonts / "JetBrainsMono-Medium.ttf"), 22)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    icon = tile("rounded").resize((104, 104), Image.LANCZOS)
    img.paste(icon, (8, 8), icon)
    x = 132
    title = (214, 228, 245) if dark else (2, 6, 23)
    accent = CYAN if dark else (0, 120, 170)
    # soft cyan glow behind the title in the dark variant (house style)
    if dark:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).text((x, 8), "SENTINEL", font=bold, fill=CYAN + (150,))
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(img)
    d.text((x, 8), "SENTINEL", font=bold, fill=title + (255,))
    d.text((x + 3, 76), "S U P P O R T", font=medium, fill=accent + (255,))
    tw = int(d.textlength("SENTINEL", font=bold))
    d.rectangle([x + 3, 70, x + tw, 71], fill=(MINT if dark else accent) + (200,))
    return img


def main():
    fonts = Path(sys.argv[1])
    render(fonts, True).save(ROOT / "flutter/assets/logo_dark.png")
    render(fonts, False).save(ROOT / "flutter/assets/logo_light.png")


if __name__ == "__main__":
    main()
