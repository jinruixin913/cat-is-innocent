#!/usr/bin/env python3
"""The Cat Is Innocent.

Draws one single-frame picture with nothing but the Python standard
library: a small black cat sitting primly and looking anywhere but at
the tipped-over fishbowl beside it, while a trail of wet pawprints
leads straight from the spilled water to its own paws.

Writes a deterministic 1024x1024 PNG to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor for anti-aliasing
SW, SH = W * SS, H * SS

# Palette
WALL = (250, 238, 214)
WALL_SHADE = (243, 226, 193)
FLOOR = (94, 158, 150)
FLOOR_DARK = (78, 138, 131)
RUG = (232, 116, 97)
RUG_RING = (246, 183, 140)
CAT = (38, 36, 48)
CAT_SOFT = (58, 55, 72)
PINK = (244, 143, 160)
RED = (214, 48, 49)
GOLD = (250, 196, 64)
WATER = (86, 178, 224)
WATER_LIGHT = (168, 220, 245)
GLASS = (196, 231, 240)
FISH = (250, 140, 40)
FISH_DARK = (232, 106, 28)
WHITE = (255, 253, 247)
BROWN = (146, 96, 62)

buf = bytearray(SW * SH * 3)


def put(x, y, color):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(color)


def blend(x, y, color, alpha):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1 - alpha) + color[k] * alpha)


def rect(x0, y0, x1, y1, color):
    row = bytes(color) * (int(x1 * SS) - int(x0 * SS))
    for y in range(int(y0 * SS), int(y1 * SS)):
        i = (y * SW + int(x0 * SS)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    x0, x1 = int((cx - rx) * SS), int((cx + rx) * SS)
    y0, y1 = int((cy - ry) * SS), int((cy + ry) * SS)
    for y in range(y0, y1 + 1):
        fy = (y / SS - cy) / ry
        if abs(fy) > 1:
            continue
        span = rx * math.sqrt(1 - fy * fy)
        xa, xb = int((cx - span) * SS), int((cx + span) * SS)
        if alpha >= 1.0:
            i = (y * SW + max(xa, 0)) * 3
            buf[i:i + (xb - max(xa, 0) + 1) * 3] = bytes(color) * (xb - max(xa, 0) + 1)
        else:
            for x in range(xa, xb + 1):
                blend(x, y, color, alpha)


def ring(cx, cy, rx, ry, width, color, a0=0.0, a1=2 * math.pi, alpha=1.0):
    steps = max(64, int(max(rx, ry) * SS * 2))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                width / 2, width / 2, color, alpha)


def polygon(points, color):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        fy = y / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                nodes.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                put(x, y, color)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist * SS * 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, color, alpha)


def pawprint(cx, cy, size, angle, color):
    """One wet pawprint: a pad and four toes, rotated by angle."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        ellipse(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, rx, ry, color)

    place(0, size * 0.18, size * 0.42, size * 0.34)
    for dx, dy in ((-0.48, -0.28), (-0.17, -0.48), (0.17, -0.48), (0.48, -0.28)):
        place(dx * size, dy * size, size * 0.17, size * 0.22)


def draw():
    # Room: warm wall, teal floor, skirting board.
    rect(0, 0, W, 700, WALL)
    rect(0, 700, W, H, FLOOR)
    for i in range(6):
        rect(0, 742 + i * 48, W, 746 + i * 48, FLOOR_DARK)
    rect(0, 688, W, 704, WALL_SHADE)

    # A picture frame on the wall, knocked crooked.
    polygon([(120, 130), (330, 96), (356, 286), (146, 322)], BROWN)
    polygon([(142, 150), (314, 122), (336, 268), (164, 298)], WHITE)
    ellipse(238, 196, 34, 34, GOLD)                      # little sun
    polygon([(164, 298), (238, 224), (336, 268), (336, 268)], FLOOR)
    polygon([(180, 298), (262, 238), (336, 270)], (120, 186, 140))

    # Rug under the scene of the crime.
    ellipse(512, 856, 452, 128, RUG)
    ring(512, 856, 404, 104, 10, RUG_RING)
    ring(512, 856, 320, 76, 8, RUG_RING)

    # --- The evidence: a tipped fishbowl and its spill (right side) ---
    ellipse(742, 852, 236, 56, WATER)                    # puddle
    ellipse(690, 838, 150, 38, WATER_LIGHT)
    ellipse(842, 866, 120, 34, WATER_LIGHT)
    # Bowl lying on its side, mouth facing the puddle.
    ellipse(858, 700, 128, 128, GLASS, alpha=0.55)
    ring(858, 700, 128, 128, 12, (140, 200, 220))
    ellipse(776, 700, 34, 92, GLASS, alpha=0.8)          # open mouth
    ring(776, 700, 34, 92, 10, (140, 200, 220))
    ellipse(902, 636, 40, 20, WHITE, alpha=0.75)        # glass shine
    # Water still sloshing inside the bowl.
    ellipse(858, 766, 104, 58, WATER)
    # Gravel and a plant spilled from the bowl.
    for gx, gy in ((700, 880), (736, 894), (668, 866), (788, 884), (640, 884)):
        ellipse(gx, gy, 13, 9, (240, 200, 120))
    line(726, 852, 700, 806, 9, (70, 160, 110))
    line(726, 852, 752, 812, 9, (70, 160, 110))
    ellipse(696, 800, 18, 10, (96, 190, 130))
    ellipse(758, 806, 18, 10, (96, 190, 130))

    # The goldfish, flopping in the puddle, very much alive.
    ellipse(676, 820, 62, 36, FISH)
    polygon([(726, 820), (776, 782), (776, 858)], FISH_DARK)   # tail
    ellipse(640, 806, 11, 11, WHITE)
    ellipse(637, 807, 6, 6, CAT)
    ring(612, 826, 12, 10, 5, FISH_DARK)                        # mouth
    polygon([(668, 792), (692, 762), (706, 796)], FISH_DARK)   # fin
    for bx, by, br in ((596, 782, 10), (572, 752, 7), (752, 772, 8)):
        ring(bx, by, br, br, 4, WATER_LIGHT)

    # --- The clue: wet pawprints from the puddle to the cat ---
    trail = [(604, 884, 46, -0.5), (526, 916, 48, -0.2),
             (452, 884, 50, 0.2)]
    for px, py, ps, pa in trail:
        pawprint(px, py, ps, pa, (64, 140, 190))

    # --- The suspect: sitting primly, looking away (left side) ---
    ellipse(316, 884, 168, 34, (0, 0, 0), alpha=0.14)    # soft shadow
    # Tail wrapped neatly around the front, tip twitching.
    ring(316, 806, 158, 92, 42, CAT, a0=math.radians(18), a1=math.radians(196))
    ellipse(462, 852, 30, 24, CAT_SOFT)
    # Haunches and upright body.
    ellipse(316, 742, 148, 152, CAT)
    ellipse(316, 640, 118, 148, CAT)
    ellipse(316, 700, 74, 104, CAT_SOFT)                 # chest
    # Front legs together, paws side by side like a statue.
    ellipse(272, 800, 34, 92, CAT)
    ellipse(360, 800, 34, 92, CAT)
    ellipse(272, 884, 44, 26, CAT)
    ellipse(360, 884, 44, 26, CAT)
    for tx in (258, 286, 346, 374):                      # toe lines
        line(tx, 868, tx, 892, 5, CAT_SOFT)
    # One front paw is still wet. It denies everything.
    ellipse(360, 884, 44, 26, WATER, alpha=0.35)
    ellipse(388, 902, 16, 7, WATER_LIGHT)
    # Head, turned pointedly away from the bowl.
    ellipse(300, 442, 128, 112, CAT)
    polygon([(196, 392), (212, 272), (300, 356)], CAT)   # left ear
    polygon([(404, 392), (388, 272), (300, 356)], CAT)   # right ear
    polygon([(216, 372), (226, 306), (276, 354)], PINK)
    polygon([(384, 372), (374, 306), (324, 354)], PINK)
    # Eyes gazing up and to the left: who, me?
    ellipse(248, 436, 30, 36, WHITE)
    ellipse(348, 436, 30, 36, WHITE)
    ellipse(236, 420, 15, 20, (70, 170, 110))
    ellipse(336, 420, 15, 20, (70, 170, 110))
    ellipse(234, 418, 7, 13, CAT)
    ellipse(334, 418, 7, 13, CAT)
    ellipse(230, 410, 4, 5, WHITE)
    ellipse(330, 410, 4, 5, WHITE)
    # Raised innocent brows.
    line(216, 382, 276, 372, 9, CAT_SOFT)
    line(322, 372, 382, 382, 9, CAT_SOFT)
    # Muzzle: tiny nose, prim little mouth, long whiskers.
    ellipse(298, 496, 46, 34, CAT_SOFT)
    polygon([(284, 484), (312, 484), (298, 500)], PINK)
    ring(284, 502, 15, 11, 5, CAT, a0=math.radians(15), a1=math.radians(165))
    ring(312, 502, 15, 11, 5, CAT, a0=math.radians(15), a1=math.radians(165))
    for wy, tilt in ((486, -14), (500, 0), (514, 14)):
        line(258, wy, 158, wy + tilt, 5, WHITE)
        line(338, wy, 438, wy + tilt, 5, WHITE)
    ellipse(222, 498, 22, 13, PINK, alpha=0.55)          # blush
    ellipse(376, 498, 22, 13, PINK, alpha=0.55)
    # Red collar with a gold bell.
    ring(308, 540, 96, 40, 22, RED, a0=math.radians(8), a1=math.radians(172))
    ellipse(308, 584, 24, 24, GOLD)
    line(292, 588, 324, 588, 5, (196, 140, 30))
    ellipse(308, 598, 6, 6, (196, 140, 30))
    # A halo. Perhaps protesting too much.
    ring(300, 252, 92, 26, 13, GOLD)


def downsample():
    out = bytearray(W * H * 3)
    n = SS * SS
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            j = (y * W + x) * 3
            out[j], out[j + 1], out[j + 2] = r // n, g // n, b // n
    return bytes(out)


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample())


if __name__ == "__main__":
    main()
