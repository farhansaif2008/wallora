#!/usr/bin/env python3
"""Generate 105+ original HD wallpapers per category (525 total).

Creates procedural, copyright-free wallpapers with Pillow:
  wallpapers/cars/cars-001.jpg ... cars-105.jpg
  wallpapers/nature/nature-001.jpg ...
  wallpapers/gaming/gaming-001.jpg ...
  wallpapers/space/space-001.jpg ...
  wallpapers/other/other-001.jpg ...
plus wallpapers/manifest.json (title, category, file) used for seeding.

Re-run anytime:  python3 scripts/generate_wallpapers.py [--count 105] [--size 1600x900]
"""
import argparse
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "wallpapers"
CATEGORIES = ["Cars", "Nature", "Gaming", "Space", "Other"]

TITLES = {
    "Cars": [
        "Neon Highway", "Midnight Racer", "Sunset Cruise", "Turbo Dreams",
        "City Lights Drive", "Velocity", "Chrome Sunset", "Night Rider",
        "Apex Predator", "Golden Hour GT", "Street Legend", "Overdrive",
        "Midnight Muscle", "Solar Flare Racer", "Crimson Speed", "Arctic GT",
        "Neon Nights", "Thunder Road", "Phantom Coupe", "Solar GT",
    ],
    "Nature": [
        "Alpine Dawn", "Emerald Valley", "Ocean Horizon", "Forest Mist",
        "Desert Dusk", "Mountain Lake", "Golden Meadow", "River Bend",
        "Northern Lights", "Sunset Ridge", "Misty Pines", "Coral Shore",
        "Highland Air", "Autumn Trail", "Crystal Falls", "Prairie Sky",
        "Lagoon Glow", "Summit Silence", "Willow Creek", "Ember Valley",
    ],
    "Gaming": [
        "Cyber Grid", "Neon Arena", "Pixel Frontier", "Retro Wave",
        "Digital Horizon", "Glitch City", "Neon Circuit", "Synthwave Run",
        "Virtual Realm", "Neon Strike", "Cyber Pulse", "Pixel Storm",
        "Neon Overdrive", "Digital Drift", "Synth City", "Neon Nexus",
        "Cyber Wave", "Pixel Runner", "Neon Phantom", "Digital Empire",
    ],
    "Space": [
        "Nebula Drift", "Starfield Voyage", "Cosmic Bloom", "Lunar Orbit",
        "Galaxy Spiral", "Solar Wind", "Deep Field", "Aurora Borealis",
        "Comet Trail", "Stellar Nursery", "Dark Matter", "Planetary Ring",
        "Cosmic Dust", "Interstellar", "Moonlit Void", "Supernova Glow",
        "Orbital Decay", "Starlight Express", "Void Walker", "Cosmos",
    ],
    "Other": [
        "Abstract Flow", "Geometric Harmony", "Color Waves", "Minimal Lines",
        "Prism Shift", "Soft Geometry", "Gradient Dreams", "Pattern Play",
        "Fluid Motion", "Urban Geometry", "Mono Waves", "Chromatic Drift",
        "Shape Shifter", "Pastel Geometry", "Waveform", "Tessellation",
        "Aura Gradient", "Linear Art", "Mosaic Flow", "Halo Rings",
    ],
}

# ---------------------------------------------------------------- helpers

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def v_gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(h - 1, 1)))
    return img


def glow_layer(base, draw_fn, blur=40):
    """Draw glowing shapes on an overlay, blur, and composite over base."""
    overlay = Image.new("RGB", base.size, (0, 0, 0))
    d = ImageDraw.Draw(overlay)
    draw_fn(d)
    overlay = overlay.filter(ImageFilter.GaussianBlur(blur))
    return Image.blend(base, Image.composite(overlay, base, overlay.convert("L")), 0.85) \
        if False else _add(base, overlay)


def _add(base, overlay):
    import PIL.ImageChops as C
    return C.add(base, overlay)


def vignette(img, strength=90):
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([-w * 0.25, -h * 0.25, w * 1.25, h * 1.25], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(120))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(img, black, mask)


def stars(d, rng, w, h, n, y_max=None, bright=(255, 255, 255)):
    y_max = y_max or h
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, y_max)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        b = rng.randint(90, 255)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(int(bright[0] * b / 255), int(bright[1] * b / 255),
                        int(bright[2] * b / 255)))


def ridge(rng, w, base_y, amp, step=40):
    pts, y = [], base_y
    x = 0
    while x <= w:
        pts.append((x, y))
        x += step
        y += rng.uniform(-amp, amp)
        y = max(base_y - amp * 2.2, min(base_y + amp, y))
    return pts


# ---------------------------------------------------------------- Cars

def gen_cars(rng, w, h):
    palettes = [
        ((8, 10, 26), (32, 8, 48), (255, 60, 90)),
        ((5, 12, 30), (10, 40, 70), (0, 220, 255)),
        ((20, 8, 4), (70, 30, 10), (255, 170, 40)),
        ((10, 4, 24), (40, 10, 70), (170, 90, 255)),
        ((4, 16, 14), (8, 50, 44), (60, 255, 190)),
    ]
    top, mid, neon = rng.choice(palettes)
    img = v_gradient(w, h, top, mid)
    d = ImageDraw.Draw(img, "RGBA")
    horizon = int(h * rng.uniform(0.52, 0.62))

    # sky glow (sun / moon)
    sx, sy = rng.uniform(w * 0.2, w * 0.8), rng.uniform(h * 0.15, horizon * 0.7)
    img = glow_layer(img, lambda g: g.ellipse(
        [sx - 90, sy - 90, sx + 90, sy + 90], fill=neon), blur=60)
    d = ImageDraw.Draw(img, "RGBA")  # glow_layer returns a new image — rebind draw ctx

    # stars + skyline silhouette
    stars(d, rng, w, h, 90, y_max=horizon)
    x = 0
    while x < w:
        bw = rng.randint(40, 130)
        bh = rng.randint(int(h * 0.08), int(h * 0.30))
        d.rectangle([x, horizon - bh, x + bw, horizon], fill=(16, 16, 28, 255))
        for _ in range(rng.randint(2, 8)):
            wx, wy = x + rng.randint(6, max(7, bw - 10)), horizon - rng.randint(8, bh)
            d.rectangle([wx, wy, wx + 4, wy + 6], fill=(255, 220, 130, 220))
        x += bw + rng.randint(4, 24)

    # road (perspective trapezoid)
    cx = w / 2 + rng.uniform(-w * 0.08, w * 0.08)
    road = [(cx - w * 0.03, horizon), (cx + w * 0.03, horizon),
            (w * 0.92, h), (w * 0.08, h)]
    d.polygon(road, fill=(10, 11, 16, 255))
    # lane dashes
    for i in range(1, 9):
        t = i / 9
        y = horizon + (h - horizon) * t * t
        half = w * 0.03 + (w * 0.42 - w * 0.03) * t * t
        d.line([(cx - 3, y), (cx + 3, y)], fill=(255, 220, 120, 220), width=max(2, int(10 * t)))

    # light streaks
    for _ in range(rng.randint(5, 10)):
        y = rng.uniform(horizon + 10, h - 20)
        x0 = rng.uniform(-100, w)
        ln = rng.uniform(120, 420)
        col = rng.choice([neon, (255, 255, 255), (255, 80, 80)])
        d.line([(x0, y), (x0 + ln, y)], fill=col + (200,), width=rng.randint(2, 5))

    # car silhouette (stylised side profile)
    car_w = rng.uniform(w * 0.34, w * 0.46)
    car_h = car_w * 0.30
    car_x = rng.uniform(w * 0.08, w - car_w - w * 0.08)
    car_y = h - car_h - rng.uniform(h * 0.04, h * 0.12)
    body = [(car_x, car_y + car_h * 0.55),
            (car_x + car_w * 0.06, car_y + car_h * 0.30),
            (car_x + car_w * 0.22, car_y + car_h * 0.10),
            (car_x + car_w * 0.42, car_y + car_h * 0.02),
            (car_x + car_w * 0.62, car_y + car_h * 0.02),
            (car_x + car_w * 0.80, car_y + car_h * 0.22),
            (car_x + car_w * 0.97, car_y + car_h * 0.45),
            (car_x + car_w, car_y + car_h * 0.70),
            (car_x + car_w, car_y + car_h * 0.92),
            (car_x, car_y + car_h * 0.92)]
    car_col = rng.choice([(52, 56, 72), (64, 48, 64), (40, 60, 66), (70, 58, 44)])
    d.polygon(body, fill=car_col + (255,))
    d.polygon(body, outline=neon + (255,), width=4)
    # headlight + taillight glows
    hx, hy = car_x + car_w * 0.97, car_y + car_h * 0.55
    d.ellipse([hx - 10, hy - 6, hx + 10, hy + 6], fill=(255, 255, 220, 255))
    tx, ty = car_x + car_w * 0.02, car_y + car_h * 0.55
    d.rectangle([tx - 8, ty - 5, tx + 8, ty + 5], fill=(255, 50, 60, 255))
    # windows
    d.polygon([(car_x + car_w * 0.26, car_y + car_h * 0.14),
               (car_x + car_w * 0.44, car_y + car_h * 0.07),
               (car_x + car_w * 0.60, car_y + car_h * 0.07),
               (car_x + car_w * 0.74, car_y + car_h * 0.24),
               (car_x + car_w * 0.26, car_y + car_h * 0.24)],
              fill=(140, 200, 255, 90))
    # wheels + underglow
    for fx in (0.20, 0.78):
        wx, wy = car_x + car_w * fx, car_y + car_h * 0.92
        r = car_h * 0.20
        d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=(5, 5, 8, 255),
                  outline=(60, 60, 70, 255), width=3)
    img = glow_layer(img, lambda g: g.line(
        [(car_x + 10, car_y + car_h * 0.98), (car_x + car_w - 10, car_y + car_h * 0.98)],
        fill=neon, width=8), blur=18)
    return vignette(img)


# ---------------------------------------------------------------- Nature

def gen_nature(rng, w, h):
    palettes = [
        ((255, 170, 90), (255, 110, 80), (60, 40, 90)),    # dawn
        ((90, 170, 255), (200, 235, 255), (40, 90, 160)),  # day
        ((20, 30, 80), (90, 60, 140), (255, 200, 120)),    # dusk
        ((10, 40, 30), (30, 110, 80), (180, 255, 200)),    # forest day
        ((255, 140, 60), (200, 70, 60), (80, 30, 60)),     # sunset
    ]
    top, mid, low = rng.choice(palettes)
    img = v_gradient(w, h, top, mid)
    d = ImageDraw.Draw(img, "RGBA")
    night = top[0] < 60

    # sun / moon
    sx, sy = rng.uniform(w * 0.25, w * 0.75), rng.uniform(h * 0.15, h * 0.4)
    sun_col = (255, 240, 200) if night else (255, 220, 150)
    img = glow_layer(img, lambda g: g.ellipse(
        [sx - 70, sy - 70, sx + 70, sy + 70], fill=sun_col), blur=50)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([sx - 42, sy - 42, sx + 42, sy + 42], fill=sun_col + (255,))
    if night:
        stars(d, rng, w, h, 160, y_max=int(h * 0.55))

    # clouds (soft clusters)
    for _ in range(rng.randint(3, 6)):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.05, h * 0.32)
        cw = rng.uniform(90, 200)
        col = (255, 255, 255, 46) if not night else (170, 180, 220, 40)
        for dx, dy, s in [(0, 0, 1.0), (-cw * 0.5, 6, 0.7), (cw * 0.5, 8, 0.75),
                          (0, -12, 0.65), (-cw * 0.25, -8, 0.55)]:
            d.ellipse([cx + dx - cw * s, cy + dy - 14 * s,
                       cx + dx + cw * s, cy + dy + 14 * s], fill=col)

    # mountain layers (far -> near)
    layers = [
        (lerp(mid, (30, 30, 50), 0.3), int(h * 0.52), 60),
        (lerp(mid, (20, 30, 40), 0.55), int(h * 0.62), 80),
        (lerp(low, (15, 25, 30), 0.6), int(h * 0.74), 100),
    ]
    for col, base_y, amp in layers:
        pts = ridge(rng, w, base_y, amp)
        d.polygon(pts + [(w, h), (0, h)], fill=col + (255,))

    # lake reflection band
    if rng.random() < 0.6:
        ly = int(h * 0.80)
        d.rectangle([0, ly, w, h], fill=lerp(mid, (10, 20, 30), 0.5) + (255,))
        for _ in range(40):
            x = rng.uniform(0, w)
            d.line([(x, ly + rng.uniform(4, h - ly - 4)),
                    (x + rng.uniform(20, 90), ly + rng.uniform(4, h - ly - 4))],
                   fill=(255, 255, 255, 40), width=2)

    # pine trees silhouette
    ground = int(h * 0.86)
    for _ in range(rng.randint(8, 20)):
        tx = rng.uniform(0, w)
        th = rng.uniform(h * 0.08, h * 0.22)
        tw = th * 0.35
        d.polygon([(tx, ground - th), (tx - tw, ground), (tx + tw, ground)],
                  fill=(8, 20, 14, 255))
        d.rectangle([tx - 3, ground, tx + 3, ground + 10], fill=(8, 20, 14, 255))
    return vignette(img)


# ---------------------------------------------------------------- Gaming

def gen_gaming(rng, w, h):
    palettes = [
        ((10, 0, 30), (60, 0, 90), (0, 255, 255), (255, 0, 200)),
        ((0, 10, 30), (0, 50, 90), (0, 255, 170), (120, 0, 255)),
        ((20, 0, 20), (80, 0, 60), (255, 120, 0), (0, 200, 255)),
        ((0, 0, 20), (30, 0, 80), (255, 0, 120), (0, 255, 255)),
    ]
    top, mid, c1, c2 = rng.choice(palettes)
    img = v_gradient(w, h, top, mid)
    d = ImageDraw.Draw(img, "RGBA")
    horizon = int(h * rng.uniform(0.55, 0.65))

    # neon sun (striped circle)
    sx, sy, sr = w / 2, horizon - h * 0.12, rng.uniform(h * 0.16, h * 0.24)
    img = glow_layer(img, lambda g: g.ellipse(
        [sx - sr, sy - sr, sx + sr, sy + sr], fill=c1), blur=70)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=c1 + (255,))
    for i in range(1, 6):
        yy = sy + sr * (i / 6) ** 1.6
        d.rectangle([sx - sr, yy, sx + sr, yy + 3 + i * 2], fill=mid + (255,))

    # skyline with neon windows
    x = 0
    while x < w:
        bw = rng.randint(30, 110)
        bh = rng.randint(int(h * 0.10), int(h * 0.34))
        d.rectangle([x, horizon - bh, x + bw, horizon], fill=(5, 2, 14, 255))
        for _ in range(rng.randint(4, 14)):
            wx = x + rng.randint(4, max(5, bw - 8))
            wy = horizon - rng.randint(6, bh)
            d.rectangle([wx, wy, wx + 4, wy + 5],
                        fill=rng.choice([c1, c2, (255, 255, 255)]) + (220,))
        x += bw + rng.randint(2, 14)

    # neon grid floor (perspective)
    for i in range(-10, 11):
        x0 = w / 2 + i * w * 0.02
        d.line([(w / 2 + i * w * 0.012, horizon), (x0 * 1.6 - w * 0.3, h)],
               fill=c2 + (140,), width=2)
    for i in range(1, 12):
        t = i / 12
        y = horizon + (h - horizon) * t * t
        d.line([(0, y), (w, y)], fill=c1 + (160,), width=max(1, int(4 * t)))

    # particles / orbs
    for _ in range(rng.randint(30, 70)):
        px, py = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(1, 4)
        d.ellipse([px - r, py - r, px + r, py + r],
                  fill=rng.choice([c1, c2, (255, 255, 255)]) + (200,))
    return vignette(img)


# ---------------------------------------------------------------- Space

def gen_space(rng, w, h):
    palettes = [
        ((2, 0, 20), (40, 0, 80), (255, 80, 180)),
        ((0, 5, 30), (0, 40, 90), (80, 200, 255)),
        ((10, 0, 10), (60, 10, 60), (255, 170, 80)),
        ((0, 10, 20), (10, 60, 80), (120, 255, 200)),
    ]
    top, mid, accent = rng.choice(palettes)
    img = v_gradient(w, h, top, mid)

    # nebula blobs
    for _ in range(rng.randint(4, 7)):
        nx, ny = rng.uniform(0, w), rng.uniform(0, h)
        nr = rng.uniform(h * 0.18, h * 0.42)
        col = rng.choice([accent, (120, 80, 255), (255, 120, 200), (80, 160, 255)])
        img = glow_layer(img, lambda g, nx=nx, ny=ny, nr=nr, col=col: g.ellipse(
            [nx - nr, ny - nr, nx + nr, ny + nr], fill=col), blur=90)

    d = ImageDraw.Draw(img, "RGBA")
    stars(d, rng, w, h, 380)

    # planet with ring
    px, py = rng.uniform(w * 0.25, w * 0.75), rng.uniform(h * 0.3, h * 0.65)
    pr = rng.uniform(h * 0.10, h * 0.20)
    pcol = rng.choice([(200, 170, 255), (160, 200, 255), (255, 200, 170), (170, 255, 220)])
    img = glow_layer(img, lambda g: g.ellipse(
        [px - pr, py - pr, px + pr, py + pr], fill=pcol), blur=30)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=pcol + (255,))
    d.ellipse([px - pr * 0.55, py - pr * 0.7, px + pr * 0.4, py + pr * 0.3],
              fill=(255, 255, 255, 60))
    # ring
    rw, rh = pr * 2.1, pr * 0.55
    d.ellipse([px - rw, py - rh, px + rw, py + rh], outline=(255, 255, 255, 160), width=5)
    d.ellipse([px - rw * 1.18, py - rh * 1.18, px + rw * 1.18, py + rh * 1.18],
              outline=accent + (120,), width=3)

    # shooting star
    sx, sy = rng.uniform(w * 0.1, w * 0.6), rng.uniform(h * 0.08, h * 0.35)
    ln = rng.uniform(120, 260)
    d.line([(sx, sy), (sx + ln, sy + ln * 0.45)], fill=(255, 255, 255, 230), width=3)
    d.line([(sx, sy), (sx + ln * 0.6, sy + ln * 0.27)], fill=accent + (160,), width=6)
    return vignette(img)


# ---------------------------------------------------------------- Other

def gen_other(rng, w, h):
    palettes = [
        ((240, 240, 245), (200, 210, 230), (128, 92, 255)),
        ((15, 15, 25), (40, 40, 70), (255, 180, 60)),
        ((255, 240, 230), (255, 200, 180), (255, 110, 110)),
        ((10, 25, 35), (20, 70, 90), (80, 220, 255)),
        ((30, 20, 40), (90, 40, 90), (255, 200, 80)),
    ]
    top, mid, accent = rng.choice(palettes)
    img = v_gradient(w, h, top, mid)
    d = ImageDraw.Draw(img, "RGBA")
    style = rng.choice(["circles", "waves", "triangles", "dots", "arcs"])

    if style == "circles":
        for _ in range(rng.randint(8, 16)):
            cx, cy = rng.uniform(0, w), rng.uniform(0, h)
            r = rng.uniform(30, 220)
            col = rng.choice([accent, (255, 255, 255), mid])
            d.ellipse([cx - r, cy - r, cx + r, cy + r],
                      outline=col + (150,), width=rng.randint(2, 8))
    elif style == "waves":
        for k in range(rng.randint(6, 12)):
            base = h * (k / 10) + rng.uniform(-20, 20)
            amp = rng.uniform(20, 90)
            pts = [(x, base + math.sin(x / w * math.pi * rng.uniform(2, 5) + k) * amp)
                   for x in range(0, w + 1, 12)]
            d.line(pts, fill=accent + (140,), width=rng.randint(2, 6))
    elif style == "triangles":
        for _ in range(rng.randint(10, 22)):
            cx, cy = rng.uniform(0, w), rng.uniform(0, h)
            s = rng.uniform(30, 160)
            rot = rng.uniform(0, math.pi)
            pts = [(cx + s * math.cos(rot + i * 2 * math.pi / 3),
                    cy + s * math.sin(rot + i * 2 * math.pi / 3)) for i in range(3)]
            d.polygon(pts, outline=accent + (160,), width=3)
    elif style == "dots":
        step = rng.randint(36, 64)
        for yy in range(step, h, step):
            for xx in range(step, w, step):
                r = 2 + 6 * abs(math.sin(xx / 140 + yy / 170))
                d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=accent + (170,))
    else:  # arcs
        for _ in range(rng.randint(8, 14)):
            cx, cy = rng.uniform(0, w), rng.uniform(0, h)
            r = rng.uniform(60, 300)
            a0 = rng.uniform(0, 360)
            d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + rng.uniform(60, 300),
                  fill=accent + (170,), width=rng.randint(3, 10))
    return vignette(img)


GENERATORS = {"Cars": gen_cars, "Nature": gen_nature, "Gaming": gen_gaming,
              "Space": gen_space, "Other": gen_other}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=105, help="wallpapers per category (>100)")
    ap.add_argument("--size", default="1600x900")
    ap.add_argument("--quality", type=int, default=72)
    args = ap.parse_args()
    w, h = map(int, args.size.lower().split("x"))

    manifest = []
    for cat in CATEGORIES:
        folder = OUT / cat.lower()
        folder.mkdir(parents=True, exist_ok=True)
        titles = TITLES[cat]
        for i in range(1, args.count + 1):
            rng = random.Random(hash((cat, i)) & 0xFFFFFFFF)
            img = GENERATORS[cat](rng, w, h)
            name = f"{cat.lower()}-{i:03d}.jpg"
            img.save(folder / name, "JPEG", quality=args.quality, optimize=True)
            title = f"{titles[(i - 1) % len(titles)]} {i:03d}"
            manifest.append({"title": title, "category": cat,
                             "file": f"wallpapers/{cat.lower()}/{name}"})
            if i % 25 == 0:
                print(f"  {cat}: {i}/{args.count}")
        print(f"{cat}: done ({args.count})")

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2))
    total = sum(p.stat().st_size for p in OUT.rglob("*.jpg"))
    print(f"Total: {len(manifest)} wallpapers, {total / 1e6:.1f} MB in {OUT}")


if __name__ == "__main__":
    main()
