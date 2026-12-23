#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Pure-Python rasterizer (zlib + struct only, no PIL): draws a wide-eyed
orange tabby sitting primly beside a toppled coffee mug, a coffee puddle
and a trail of wet paw prints leading straight to its paw.
Writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, rgb, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            buf[i] = int(buf[i] * (1 - a) + rgb[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + rgb[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + rgb[2] * a)


def rect(x0, y0, x1, y1, rgb, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, rgb, a)


def ellipse(cx, cy, rx, ry, rgb, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            blend(x, y, rgb, a)


def circle(cx, cy, r, rgb, a=1.0):
    ellipse(cx, cy, r, r, rgb, a)


def poly(pts, rgb, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, rgb, a)


def thick_line(x1, y1, x2, y2, w, rgb, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, rgb, a)


def arc(cx, cy, r, a0, a1, w, rgb, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(t), cy + r * math.sin(t), w / 2, rgb, alpha)


# palette
CREAM = (246, 231, 205)
CREAM_D = (232, 210, 175)
WOOD = (168, 116, 72)
WOOD_D = (138, 92, 54)
ORANGE = (238, 150, 62)
ORANGE_D = (205, 112, 38)
CREAM_FUR = (252, 240, 220)
PINK = (244, 160, 160)
COFFEE = (74, 44, 26)
COFFEE_L = (110, 70, 40)
MUG = (66, 128, 164)
MUG_D = (46, 96, 128)
DARK = (52, 38, 30)
WHITE = (255, 252, 246)

# --- background: warm wall with soft vertical gradient + window light ---
for y in range(H):
    t = y / H
    c = tuple(int(CREAM[i] * (1 - t) + CREAM_D[i] * t) for i in range(3))
    rect(0, y, W, y + 1, c)
# window top-left with daylight
rect(70, 60, 360, 420, (255, 248, 225))
rect(70, 60, 360, 420, (190, 220, 235), 0.55)
rect(202, 60, 228, 420, (150, 110, 75))
rect(70, 228, 360, 252, (150, 110, 75))
for i, (x, y, w, h) in enumerate([(70, 60, 290, 14), (70, 406, 290, 14),
                                  (70, 60, 14, 360), (346, 60, 14, 360)]):
    rect(x, y, x + w, y + h, (150, 110, 75))
circle(150, 140, 42, (255, 236, 160), 0.9)          # sun
ellipse(280, 150, 62, 26, WHITE, 0.85)              # cloud
ellipse(320, 132, 44, 22, WHITE, 0.85)
# light shaft
poly([(90, 420), (360, 420), (640, 760), (300, 760)], (255, 244, 200), 0.16)

# --- table ---
rect(0, 700, W, H, WOOD)
rect(0, 700, W, 726, WOOD_D)
for i in range(5):
    rect(0, 780 + i * 52, W, 786 + i * 52, WOOD_D, 0.35)
ellipse(660, 905, 300, 42, (90, 58, 34), 0.30)      # cat shadow
ellipse(300, 880, 230, 36, (90, 58, 34), 0.30)      # mug shadow

# --- coffee puddle (under / around mug, trail toward cat) ---
ellipse(310, 862, 215, 46, COFFEE)
ellipse(310, 856, 190, 38, COFFEE_L, 0.55)
ellipse(470, 884, 90, 24, COFFEE)
ellipse(560, 902, 58, 17, COFFEE)
for (x, y, r) in [(150, 905, 16), (205, 928, 11), (430, 838, 12),
                  (520, 862, 9), (120, 845, 9), (610, 920, 10)]:
    ellipse(x, y, r, r * 0.45, COFFEE)
ellipse(280, 848, 60, 10, (160, 110, 70), 0.5)      # sheen

# --- toppled mug on its side, mouth facing viewer-left ---
# body: horizontal rounded shape
ellipse(330, 790, 118, 82, MUG)
rect(300, 712, 430, 868, MUG)
ellipse(430, 790, 52, 82, MUG_D)                    # base end
ellipse(300, 790, 58, 82, MUG)                      # rim end
ellipse(292, 790, 44, 66, (240, 246, 248))          # inner rim
ellipse(292, 790, 34, 54, COFFEE)                   # coffee inside
ellipse(292, 806, 30, 34, COFFEE_L, 0.6)
# stripe + heart on mug
rect(348, 712, 378, 868, (250, 200, 90))
circle(408, 768, 17, (232, 96, 96))
circle(434, 768, 17, (232, 96, 96))
poly([(393, 776), (449, 776), (421, 816)], (232, 96, 96))
# handle sticking up
arc(392, 700, 46, math.pi * 1.05, math.pi * 1.95, 26, MUG_D)
arc(392, 700, 46, math.pi * 1.05, math.pi * 1.95, 15, MUG)
# drips from rim
thick_line(262, 838, 250, 884, 13, COFFEE)
circle(248, 892, 10, COFFEE)

# --- cat: sitting primly, right of mug ---
CX = 700
# tail curling around front (flattened ellipse arc hugging the table)
for s in range(81):
    t = math.radians(4 + 172 * s / 80)
    circle(CX + 24 + 218 * math.cos(t), 872 + 74 * math.sin(t), 29, ORANGE)
for ang in (32, 64, 96, 128):
    t = math.radians(ang)
    thick_line(CX + 24 + 196 * math.cos(t), 872 + 62 * math.sin(t),
               CX + 24 + 240 * math.cos(t), 872 + 86 * math.sin(t),
               15, ORANGE_D, 0.8)
# haunches + body
ellipse(CX - 150, 800, 105, 120, ORANGE)
ellipse(CX + 150, 800, 105, 120, ORANGE)
ellipse(CX, 720, 185, 215, ORANGE)
ellipse(CX, 760, 118, 165, CREAM_FUR)               # chest bib
# body stripes
for (x, y, ln) in [(CX - 168, 640, 60), (CX - 178, 700, 66),
                   (CX + 168, 640, 60), (CX + 178, 700, 66)]:
    thick_line(x - ln // 2, y, x + ln // 2, y + 14, 17, ORANGE_D, 0.75)
# front legs straight down, paws together (prim pose)
rect(CX - 78, 760, CX - 18, 905, ORANGE)
rect(CX + 18, 760, CX + 78, 905, ORANGE)
ellipse(CX - 48, 908, 44, 24, CREAM_FUR)
ellipse(CX + 48, 908, 44, 24, CREAM_FUR)
for dx in (-62, -48, -34, 34, 48, 62):
    thick_line(CX + dx, 894, CX + dx, 914, 5, ORANGE_D, 0.7)
# one paw faintly coffee-stained
ellipse(CX - 48, 912, 30, 14, COFFEE, 0.35)

# ears
poly([(CX - 150, 430), (CX - 185, 268), (CX - 38, 352)], ORANGE)
poly([(CX + 150, 430), (CX + 185, 268), (CX + 38, 352)], ORANGE)
poly([(CX - 138, 408), (CX - 158, 308), (CX - 66, 362)], PINK)
poly([(CX + 138, 408), (CX + 158, 308), (CX + 66, 362)], PINK)
# head
ellipse(CX, 470, 205, 180, ORANGE)
ellipse(CX - 120, 545, 88, 70, ORANGE)              # cheeks
ellipse(CX + 120, 545, 88, 70, ORANGE)
ellipse(CX, 565, 105, 78, CREAM_FUR)                # muzzle
# forehead stripes
for dx in (-58, 0, 58):
    thick_line(CX + dx, 318, CX + dx, 378, 18, ORANGE_D, 0.8)
thick_line(CX - 178, 470, CX - 128, 482, 15, ORANGE_D, 0.7)
thick_line(CX + 178, 470, CX + 128, 482, 15, ORANGE_D, 0.7)

# HUGE innocent eyes, staring straight at viewer
for sx in (-82, 82):
    ellipse(CX + sx, 468, 56, 66, WHITE)
    ellipse(CX + sx, 472, 40, 52, (86, 150, 92))    # green iris
    ellipse(CX + sx, 474, 21, 36, DARK)             # pupil
    circle(CX + sx - 14, 448, 13, WHITE)            # highlights
    circle(CX + sx + 12, 492, 7, WHITE, 0.9)
    arc(CX + sx, 468, 60, math.radians(195), math.radians(345), 9, DARK)
# raised brows of pure innocence
arc(CX - 82, 392, 52, math.radians(205), math.radians(335), 10, ORANGE_D)
arc(CX + 82, 392, 52, math.radians(205), math.radians(335), 10, ORANGE_D)
# nose + tiny flat mouth ("wasn't me")
poly([(CX - 20, 548), (CX + 20, 548), (CX, 572)], (226, 110, 120))
thick_line(CX, 572, CX, 588, 7, DARK)
arc(CX - 22, 588, 22, math.radians(15), math.radians(150), 7, DARK)
arc(CX + 22, 588, 22, math.radians(30), math.radians(165), 7, DARK)
# whiskers
for sgn in (-1, 1):
    for dy, tilt in [(-16, -26), (2, 0), (20, 26)]:
        thick_line(CX + sgn * 92, 556 + dy, CX + sgn * 238, 556 + dy + tilt,
                   5, (120, 96, 80), 0.8)
# blush
ellipse(CX - 152, 548, 34, 18, PINK, 0.45)
ellipse(CX + 152, 548, 34, 18, PINK, 0.45)
# tiny halo of innocence, slightly crooked
for s in range(90):
    t = 2 * math.pi * s / 90
    x = CX + 108 * math.cos(t)
    y = 238 + 26 * math.sin(t) - 10 * math.cos(t)
    circle(x, y, 9, (250, 205, 80), 0.95)

# --- wet paw prints: puddle -> cat (the evidence, drawn last) ---
for (x, y, s) in [(478, 958, 1.0), (552, 934, 0.95), (622, 960, 1.0)]:
    ellipse(x, y, 20 * s, 15 * s, COFFEE, 0.85)
    for dx in (-22, -8, 8, 22):
        ellipse(x + dx * s, y - 22 * s, 7 * s, 9 * s, COFFEE, 0.85)

# steam curls rising from the spill (freshly done)
for (x0, ph) in [(250, 0.0), (330, 1.6)]:
    for s in range(46):
        t = s / 45
        x = x0 + 26 * math.sin(ph + t * 5.2)
        y = 660 - t * 150
        circle(x, y, 7 + 9 * t, WHITE, 0.28 * (1 - t) + 0.05)

# soft vignette
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x - 512, y - 512) / 724
        if d > 0.72:
            a = min(0.20, (d - 0.72) * 0.55)
            for xx in range(x, min(W, x + 4)):
                blend(xx, y, (70, 45, 30), a)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    write_png(path)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
