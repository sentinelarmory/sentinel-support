"""Render the Sentinel Support logo (same geometry as logo.svg) to PNG/ICO with Pillow.

Run from the repo root:  python3 res/sentinel/make_icons.py
"""
from pathlib import Path
from PIL import Image, ImageDraw

S = 1024  # render size; geometry is defined on a 256 grid
k = S / 256


def bezier(p0, p1, p2, p3, n=40):
    out = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def sc(pts):
    return [(x * k, y * k) for x, y in pts]


def render():
    # gradient background, bottom-left #0B1F3A -> top-right #1E6FD9
    a, b = (0x0B, 0x1F, 0x3A), (0x1E, 0x6F, 0xD9)
    grad = Image.new("RGBA", (S, S))
    px = grad.load()
    for y in range(S):
        for x in range(S):
            t = (x + (S - 1 - y)) / (2 * (S - 1))
            px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=56 * k, fill=255)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    shield = [(128, 36), (204, 62), (204, 122)]
    shield += bezier((204, 122), (204, 172), (172, 206), (128, 222))
    shield += bezier((128, 222), (84, 206), (52, 172), (52, 122))
    shield += [(52, 62)]
    d.polygon(sc(shield), fill=(255, 255, 255, 255))
    cursor = [(106, 84), (106, 170), (127, 150), (142, 184), (158, 177), (143, 144), (172, 144)]
    d.polygon(sc(cursor), fill=(0x1E, 0x6F, 0xD9, 255))
    return img


def main():
    root = Path(__file__).resolve().parents[2]
    img = render()
    for size, rel in [(32, "res/32x32.png"), (64, "res/64x64.png"), (128, "res/128x128.png"),
                      (256, "res/128x128@2x.png"), (512, "res/sentinel/logo-512.png"), (1024, "res/icon.png")]:
        img.resize((size, size), Image.LANCZOS).save(root / rel)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    for rel in ["res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"]:
        img.resize((256, 256), Image.LANCZOS).save(root / rel, sizes=sizes)


if __name__ == "__main__":
    main()
