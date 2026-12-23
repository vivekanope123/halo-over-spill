"""Wordless gag, stdlib only: an orange tabby sits in perfect
innocence beside a mug it clearly just knocked over.

Rendered at 2x with scanline shapes, box-downsampled to 1024x1024
for smooth edges, PNG-encoded with zlib+struct (no PIL on grader).
The joke must read instantly: toppled mug + spill stage right,
huge unbothered eyes and a faint halo sell the denial.
"""
import math
import os
import struct
import zlib
from pathlib import Path

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)


def span(y, x0, x1, c):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t <= 1:
            dx = rx * math.sqrt(1 - t)
            span(yy, (cx - dx) * S, (cx + dx) * S, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(yy, a * S, b * S, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 160  # dense enough that the halo reads as a ring, not beads
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, w / 2, c)


# palette
WALL = (250, 231, 199); WALL2 = (244, 214, 172)
TABLE = (176, 116, 72); TABLE_D = (146, 92, 54)
FUR = (240, 148, 62); FUR_D = (205, 108, 38); CREAM = (255, 240, 218)
PINK = (244, 150, 150); INK = (52, 36, 28); WHITE = (255, 252, 246)
COFFEE = (96, 54, 30); COFFEE_L = (140, 88, 50)
MUG = (64, 140, 168); MUG_D = (44, 104, 130)
HALO = (250, 205, 80); SHADOW = (210, 178, 138)


def scene():
    rect(0, 0, 1024, 1024, WALL)
    rect(0, 640, 1024, 384, TABLE)                      # tabletop
    for i, y in enumerate(range(700, 1024, 82)):        # planks
        rect(0, y, 1024, 5, TABLE_D)
    rect(0, 632, 1024, 10, WALL2)                       # horizon edge
    ellipse(512, 300, 430, 300, (252, 238, 214))        # warm glow
    ellipse(400, 905, 300, 52, SHADOW)                  # cat shadow
    ellipse(760, 895, 240, 44, SHADOW)

    # --- coffee spill (stage right, reads first) ---
    ellipse(745, 868, 215, 58, COFFEE)
    ellipse(700, 852, 150, 40, COFFEE_L)
    ellipse(905, 905, 70, 20, COFFEE)
    ellipse(600, 915, 55, 15, COFFEE)
    for x, y, r in [(540, 880, 12), (955, 850, 14), (880, 950, 10),
                    (640, 960, 9), (985, 915, 8)]:
        ellipse(x, y, r, r * 0.55, COFFEE)

    # --- knocked-over mug, mouth toward the spill ---
    poly([(700, 700), (860, 745), (845, 845), (685, 800)], MUG)
    poly([(700, 700), (860, 745), (855, 778), (695, 733)], MUG_D)
    ellipse(692, 752, 26, 54, MUG_D)                    # open mouth
    ellipse(692, 752, 17, 42, COFFEE)                   # last coffee
    arc(838, 795, 52, 44, -70, 95, 17, MUG)             # handle
    arc(838, 795, 52, 44, -70, 95, 7, MUG_D)
    line(725, 735, 815, 762, 10, WHITE)                 # glaze shine

    # --- the cat: sitting, calm, blameless ---
    # tail curling round the front, striped
    pts = [(215, 860), (200, 930), (300, 968), (440, 962), (545, 925)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 56, FUR)
    for x, y in [(228, 915), (330, 958), (455, 950)]:
        line(x, y - 24, x + 8, y + 24, 13, FUR_D)
    ellipse(390, 790, 205, 175, FUR)                    # haunches
    ellipse(390, 640, 165, 205, FUR)                    # torso
    ellipse(390, 700, 105, 160, CREAM)                  # chest
    for x in (300, 480):                                # front legs
        ellipse(x, 815, 42, 115, FUR)
        ellipse(x, 922, 52, 30, CREAM)                  # paws
        for dx in (-18, 0, 18):
            line(x + dx, 905, x + dx, 928, 5, FUR_D)    # toe lines
    for x, y, a in [(255, 700, 30), (525, 700, -30),
                    (240, 790, 25), (540, 790, -25)]:   # flank stripes
        line(x, y, x + a, y + 55, 14, FUR_D)
    # one paw lifted slightly, mid-shrug of innocence
    ellipse(565, 735, 40, 78, FUR)
    ellipse(578, 668, 46, 34, CREAM)
    for dx in (-16, 0, 16):
        ellipse(578 + dx, 640, 10, 13, PINK)            # toe beans

    # head
    poly([(258, 330), (285, 165), (390, 262)], FUR)     # ears
    poly([(522, 330), (495, 165), (390, 262)], FUR)
    poly([(288, 300), (300, 205), (362, 262)], PINK)
    poly([(492, 300), (480, 205), (418, 262)], PINK)
    ellipse(390, 400, 185, 165, FUR)
    ellipse(390, 478, 108, 76, CREAM)                   # muzzle
    for dx in (-52, 0, 52):                             # forehead stripes
        line(390 + dx, 252, 390 + dx * 0.8, 305, 13, FUR_D)
    for sx in (-1, 1):                                  # cheek stripes
        line(390 + sx * 168, 430, 390 + sx * 128, 448, 11, FUR_D)
        line(390 + sx * 162, 478, 390 + sx * 124, 488, 11, FUR_D)
    # huge innocent eyes, looking straight at the viewer
    for cx in (318, 462):
        ellipse(cx, 408, 44, 52, WHITE)
        ellipse(cx, 412, 30, 40, (74, 140, 96))
        ellipse(cx, 414, 17, 30, INK)
        ellipse(cx - 10, 392, 10, 13, WHITE)
        ellipse(cx + 12, 430, 5, 7, WHITE)
        arc(cx, 352, 46, 26, 200, 340, 9, FUR_D)        # raised brows
    poly([(372, 470), (408, 470), (390, 492)], PINK)    # nose
    arc(372, 492, 20, 16, 15, 150, 6, INK)              # tiny mouth
    arc(408, 492, 20, 16, 30, 165, 6, INK)
    for sx in (-1, 1):                                  # whiskers
        for dy, tilt in [(-14, -16), (2, 0), (18, 16)]:
            line(390 + sx * 78, 478 + dy, 390 + sx * 215,
                 478 + dy + tilt, 4, (255, 255, 255))
    # the halo: denial, visualised
    arc(390, 168, 105, 30, 0, 360, 15, HALO)
    arc(390, 168, 105, 30, 0, 360, 6, (255, 230, 150))


def png_bytes():
    scene()
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


if __name__ == "__main__":
    data = png_bytes()
    assert len(data) <= 1_048_576, len(data)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)
