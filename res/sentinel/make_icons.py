"""Render the Sentinel Support logo (same geometry as logo.svg) into every app icon file.

Run from anywhere:  python3 res/sentinel/make_icons.py
Each target keeps the size of the file it replaces.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
S = 1024  # render size; geometry is defined on a 256 grid
K = S / 256
BG_A, BG_B = (0x0B, 0x1F, 0x3A), (0x1E, 0x6F, 0xD9)
BLUE = (0x1E, 0x6F, 0xD9, 255)
WHITE = (255, 255, 255, 255)


def bezier(p0, p1, p2, p3, n=40):
    out = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


SHIELD = [(128, 36), (204, 62), (204, 122)]
SHIELD += bezier((204, 122), (204, 172), (172, 206), (128, 222))
SHIELD += bezier((128, 222), (84, 206), (52, 172), (52, 122))
SHIELD += [(52, 62)]
CURSOR = [(106, 84), (106, 170), (127, 150), (142, 184), (158, 177), (143, 144), (172, 144)]


def sc(pts, scale=1.0):
    # scale around the centre (128,128), then to pixels
    return [((128 + (x - 128) * scale) * K, (128 + (y - 128) * scale) * K) for x, y in pts]


def gradient():
    img = Image.new("RGBA", (S, S))
    px = img.load()
    for y in range(S):
        for x in range(S):
            t = (x + (S - 1 - y)) / (2 * (S - 1))
            px[x, y] = tuple(round(BG_A[i] + (BG_B[i] - BG_A[i]) * t) for i in range(3)) + (255,)
    return img


GRAD = gradient()


def tile(shape):
    """Gradient background in the given shape ('rounded', 'square', 'circle') + white shield + cursor."""
    mask = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(mask)
    if shape == "rounded":
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=56 * K, fill=255)
    elif shape == "circle":
        d.ellipse([0, 0, S - 1, S - 1], fill=255)
    else:
        d.rectangle([0, 0, S - 1, S - 1], fill=255)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(GRAD, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.polygon(sc(SHIELD), fill=WHITE)
    d.polygon(sc(CURSOR), fill=BLUE)
    return img


def foreground():
    """Android adaptive-icon foreground: shield only, inside the 66% safe zone."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon(sc(SHIELD, 0.72), fill=WHITE)
    d.polygon(sc(CURSOR, 0.72), fill=BLUE)
    return img


def mono(color):
    """Single-colour silhouette (tray / notification icons): shield with the cursor cut out."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon(sc(SHIELD, 1.12), fill=color + (255,))
    d.polygon(sc(CURSOR, 1.12), fill=(0, 0, 0, 0))
    return img


def save(img, rel, mode=None):
    path = ROOT / rel
    if not path.exists():
        return
    with Image.open(path) as old:
        size, old_mode = old.size, old.mode
    out = img.resize(size, Image.LANCZOS)
    mode = mode or old_mode
    if mode == "RGB":
        out = out.convert("RGB")
    elif mode == "LA":
        out = out.convert("LA")
    elif mode == "P":
        out = out.convert("RGBA")
    out.save(path)


def main():
    rounded, square, circle = tile("rounded"), tile("square"), tile("circle")
    fg, white, black = foreground(), mono((255, 255, 255)), mono((0, 0, 0))

    # Desktop
    for rel in ["res/32x32.png", "res/64x64.png", "res/128x128.png", "res/128x128@2x.png",
                "res/icon.png", "res/mac-icon.png", "res/sentinel/logo-512.png"]:
        save(rounded, rel, "RGBA")
    save(white, "res/mac-tray-dark-x2.png", "RGBA")
    save(black, "res/mac-tray-light-x2.png", "LA")
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    for rel in ["res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"]:
        rounded.resize((256, 256), Image.LANCZOS).save(ROOT / rel, sizes=sizes)
    icns = ROOT / "flutter/macos/Runner/AppIcon.icns"
    if icns.exists():
        rounded.save(icns)

    # Android
    for d in sorted((ROOT / "flutter/android/app/src/main/res").glob("mipmap-*")):
        rel = d.relative_to(ROOT)
        save(rounded, rel / "ic_launcher.png")
        save(circle, rel / "ic_launcher_round.png")
        save(fg, rel / "ic_launcher_foreground.png")
        save(white, rel / "ic_stat_logo.png")

    # iOS (no transparency allowed)
    for p in sorted((ROOT / "flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset").glob("*.png")):
        save(square, p.relative_to(ROOT), "RGB")


if __name__ == "__main__":
    main()
