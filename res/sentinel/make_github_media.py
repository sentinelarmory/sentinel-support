"""Render the GitHub page images for Sentinel Support (house style of the other Sentinel repos,
in the app's cyan/navy instead of gold).

  python3 res/sentinel/make_github_media.py <font dir>

The font dir needs Lato (Black, Bold, Regular, Light; OFL, github.com/google/fonts) and
JetBrains Mono ExtraBold (OFL). Writes media/banner.png, media/flow.png, media/promise.png and
media/social-preview.png (upload the last one by hand: repo Settings > Social preview).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from make_icons import tile  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "media"
NAVY = (2, 6, 23)
NAVY2 = (10, 26, 46)
CYAN = (0, 212, 255)
MINT = (127, 255, 176)
TEXT = (214, 228, 245)
MUTED = (148, 163, 184)
PINK = (255, 85, 136)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def spaced(d, xy, text, f, fill, spacing):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing
    return x


def spaced_width(d, text, f, spacing):
    return sum(d.textlength(ch, font=f) + spacing for ch in text) - spacing


def background(w, h, radius):
    """Deep navy with a soft cyan glow, rounded card like the BigEye banner."""
    img = Image.new("RGBA", (w, h), NAVY + (255,))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([int(w * 0.55), int(-h * 0.4), int(w * 1.15), int(h * 1.3)], fill=(0, 120, 170, 90))
    g.ellipse([int(-w * 0.2), int(h * 0.5), int(w * 0.4), int(h * 1.6)], fill=(20, 60, 110, 70))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(h // 4)))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle([1, 1, w - 2, h - 2], radius=radius,
                                          outline=CYAN + (70,), width=3)
    return out


def emblem(size):
    """App tile with cyan rings and glow (right side of the banner)."""
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([s * 0.12, s * 0.12, s * 0.88, s * 0.88], fill=CYAN + (110,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(s // 10)))
    d = ImageDraw.Draw(img)
    d.ellipse([s * 0.04, s * 0.04, s * 0.96, s * 0.96], outline=CYAN + (120,), width=max(2, s // 120))
    d.ellipse([s * 0.11, s * 0.11, s * 0.89, s * 0.89], outline=MINT + (90,), width=max(2, s // 200))
    t = int(s * 0.62)
    icon = tile("rounded").resize((t, t), Image.LANCZOS)
    img.paste(icon, ((s - t) // 2, (s - t) // 2), icon)
    return img


def banner():
    W, H = 2560, 920
    img = background(W, H, 48)
    d = ImageDraw.Draw(img)
    x = 140
    eyebrow = font("Lato-Bold.ttf", 44)
    end = spaced(d, (x, 160), "SENTINEL  ·  OPEN SOURCE  ·  AGPL-3.0", eyebrow, CYAN, 9)
    d.rectangle([x, 232, x + int((end - x) * 0.55), 235], fill=CYAN + (160,))
    d.text((x - 6, 270), "SENTINEL", font=font("Lato-Black.ttf", 190), fill=TEXT)
    spaced(d, (x, 485), "SUPPORT", font("Lato-Light.ttf", 120), CYAN, 34)
    d.text((x, 650), "Remote help for people who asked for it. Your server, their click.",
           font=font("Lato-Regular.ttf", 54), fill=TEXT)
    spaced(d, (x, 800), "CUSTOMER MUST ACCEPT  ·  OWN SERVER  ·  NO OPEN PORTS  ·  "
           "END-TO-END ENCRYPTED  ·  NO ACCOUNTS", font("Lato-Bold.ttf", 30), MUTED, 5)
    e = emblem(640)
    img.alpha_composite(e, (W - 640 - 150, (H - 640) // 2 - 20))
    img.save(OUT / "banner.png")


def social():
    W, H = 1280, 640
    img = background(W, H, 0)
    d = ImageDraw.Draw(img)
    e = emblem(300)
    img.alpha_composite(e, ((W - 300) // 2, 40))
    big = font("Lato-Black.ttf", 110)
    tw = d.textlength("SENTINEL", font=big)
    d.text(((W - tw) / 2, 340), "SENTINEL", font=big, fill=TEXT)
    sub = font("Lato-Light.ttf", 60)
    sw = spaced_width(d, "SUPPORT", sub, 22)
    spaced(d, ((W - sw) / 2, 470), "SUPPORT", sub, CYAN, 22)
    tag = font("Lato-Regular.ttf", 32)
    t = "Your server, their click."
    d.text(((W - d.textlength(t, font=tag)) / 2, 565), t, font=tag, fill=MUTED)
    img.convert("RGB").save(OUT / "social-preview.png")


def card(d, box, num, title, body, accent):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=28, fill=NAVY2 + (235,), outline=accent + (140,), width=3)
    numf = font("JetBrainsMono-ExtraBold.ttf", 64)
    d.text((x0 + 36, y0 + 28), num, font=numf, fill=accent)
    d.text((x0 + 36, y0 + 128), title, font=font("Lato-Bold.ttf", 44), fill=TEXT)
    yy = y0 + 196
    for line in body:
        d.text((x0 + 36, yy), line, font=font("Lato-Regular.ttf", 32), fill=MUTED)
        yy += 46


def flow():
    W, H = 2560, 640
    img = background(W, H, 48)
    d = ImageDraw.Draw(img)
    spaced(d, (120, 70), "HOW A SESSION WORKS", font("Lato-Bold.ttf", 40), CYAN, 9)
    steps = [
        ("01", "Customer starts it", ["Runs SentinelSupport.exe.", "No account, no install", "needed."], CYAN),
        ("02", "Reads you the ID", ["A 9-digit number on", "their screen, over the", "phone."], CYAN),
        ("03", "You connect", ["Through your own server,", "over HTTPS 443, end-to-end", "encrypted."], CYAN),
        ("04", "They click Accept", ["Nothing happens without", "it. They can end the", "session at any time."], MINT),
    ]
    cw, gap, x, y = 530, 70, 120, 170
    for i, (n, t, b, a) in enumerate(steps):
        card(d, (x, y, x + cw, y + 380), n, t, b, a)
        if i < len(steps) - 1:
            ax = x + cw + 10
            d.polygon([(ax + 12, y + 170), (ax + 48, y + 190), (ax + 12, y + 210)], fill=CYAN + (200,))
        x += cw + gap
    img.save(OUT / "flow.png")


def promise():
    W, H = 2560, 600
    img = background(W, H, 48)
    d = ImageDraw.Draw(img)
    spaced(d, (120, 70), "WHAT IT WILL NOT DO", font("Lato-Bold.ttf", 40), PINK, 9)
    items = [
        ("No silent access", ["The customer clicks Accept", "for every session."]),
        ("No third parties", ["No update checks, STUN or", "cloud accounts. Own server."]),
        ("No open ports", ["The server is reached only", "through an outbound tunnel."]),
        ("No lock-in", ["AGPL-3.0. Every line of", "client and server is here."]),
    ]
    cw, gap, x, y = 530, 70, 120, 170
    for t, b in items:
        d.rounded_rectangle((x, y, x + cw, y + 340), radius=28, fill=NAVY2 + (235,),
                            outline=PINK + (110,), width=3)
        d.line([(x + 40, y + 70), (x + 80, y + 110)], fill=PINK, width=10)
        d.line([(x + 80, y + 70), (x + 40, y + 110)], fill=PINK, width=10)
        d.text((x + 40, y + 160), t, font=font("Lato-Bold.ttf", 44), fill=TEXT)
        yy = y + 230
        for line in b:
            d.text((x + 40, yy), line, font=font("Lato-Regular.ttf", 32), fill=MUTED)
            yy += 46
        x += cw + gap
    img.save(OUT / "promise.png")


def download_button():
    """Big cyan "Download now" button for the top of the README (links to the latest release)."""
    W, H = 1600, 260
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([40, 40, W - 40, H - 40], radius=90, fill=CYAN + (150,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 40, W - 40, H - 40], radius=90, fill=CYAN + (255,),
                        outline=MINT + (255,), width=4)
    # download arrow
    cx, cy = 210, H // 2
    d.rectangle([cx - 14, cy - 58, cx + 14, cy + 6], fill=NAVY)
    d.polygon([(cx - 50, cy), (cx + 50, cy), (cx, cy + 50)], fill=NAVY)
    d.rectangle([cx - 56, cy + 62, cx + 56, cy + 74], fill=NAVY)
    d.text((300, 52), "DOWNLOAD NOW", font=font("Lato-Black.ttf", 88), fill=NAVY)
    d.text((306, 158), "SentinelSupport.exe  ·  Windows 10 / 11  ·  no install needed",
           font=font("Lato-Bold.ttf", 34), fill=(8, 40, 60))
    img.save(OUT / "download.png")


if __name__ == "__main__":
    FONTS = Path(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    banner()
    social()
    flow()
    promise()
    download_button()
