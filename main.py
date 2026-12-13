#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Pure-stdlib rasterizer + PNG encoder. Deterministic, no network.
Writes /output/entry.png (falls back to ./output/entry.png locally).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else int(v)


def hspan(y, x0, x1, col, alpha=255):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    base = (y * W + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        buf[base:base + n * 3] = bytes(col) * n
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        r, g, b = col
        for i in range(base, base + n * 3, 3):
            buf[i] = int(buf[i] * ia + r * a)
            buf[i + 1] = int(buf[i + 1] * ia + g * a)
            buf[i + 2] = int(buf[i + 2] * ia + b * a)


def ellipse(cx, cy, rx, ry, col, alpha=255):
    y0 = max(0, int(cy - ry))
    y1 = min(H - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        hspan(y, cx - dx, cx + dx, col, alpha)


def soft_ellipse(cx, cy, rx, ry, col, alpha, steps=7):
    for i in range(steps, 0, -1):
        f = i / steps
        ellipse(cx, cy, rx * f, ry * f, col, int(alpha / steps) + 2)


def polygon(pts, col, alpha=255):
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hspan(y, xs[i], xs[i + 1], col, alpha)


def capsule(x0, y0, x1, y1, r, col, alpha=255):
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    px, py = -dy / ln * r, dx / ln * r
    polygon([(x0 + px, y0 + py), (x1 + px, y1 + py),
             (x1 - px, y1 - py), (x0 - px, y0 - py)], col, alpha)
    ellipse(x0, y0, r, r, col, alpha)
    ellipse(x1, y1, r, r, col, alpha)


def polyline(pts, r, col, alpha=255):
    for a, b in zip(pts, pts[1:]):
        capsule(a[0], a[1], b[0], b[1], r, col, alpha)


def arc(cx, cy, rx, ry, a0, a1, r, col, alpha=255, steps=28):
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, r, col, alpha)


def rounded_rect(cx, cy, hw, hh, rad, col, alpha=255):
    for y in range(int(cy - hh), int(cy + hh) + 1):
        dy = abs(y - cy) - (hh - rad)
        if dy <= 0:
            dx = hw
        elif dy < rad:
            dx = (hw - rad) + math.sqrt(rad * rad - dy * dy)
        else:
            continue
        hspan(y, cx - dx, cx + dx, col, alpha)


def bez(p0, p1, p2, p3, steps=24):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def blob(cx, cy, rx, ry, col, alpha, seed, wobble=0.22):
    rng = random.Random(seed)
    pts = []
    phases = [rng.uniform(0, 6.28) for _ in range(3)]
    for i in range(40):
        a = i / 40 * 2 * math.pi
        f = 1 + wobble * 0.5 * math.sin(3 * a + phases[0]) \
            + wobble * 0.35 * math.sin(5 * a + phases[1]) \
            + wobble * 0.2 * math.sin(8 * a + phases[2])
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    polygon(pts, col, alpha)


def speckles(cx, cy, rx, ry, count, col, alpha, seed, rmax=5):
    rng = random.Random(seed)
    for _ in range(count):
        a = rng.uniform(0, 6.283)
        d = math.sqrt(rng.uniform(0, 1))
        x = cx + rx * d * math.cos(a)
        y = cy + ry * d * math.sin(a)
        r = rng.uniform(1.2, rmax)
        ellipse(x, y, r, r * 0.8, col, rng.randint(alpha // 2, alpha))


# ---------------------------------------------------------------- palette
CREAM = (246, 231, 205)
CREAM_SH = (222, 196, 162)
TEAL = (46, 128, 132)
TEAL_DK = (30, 92, 99)
TEAL_LT = (96, 176, 174)
COPPER = (196, 116, 64)
COPPER_DK = (156, 84, 44)
FACE = (35, 48, 54)
AMBER = (255, 190, 74)
AMBER_LT = (255, 226, 150)
APRON = (196, 74, 58)
APRON_DK = (158, 52, 42)
FLOUR = (252, 248, 238)
WOOD = (172, 112, 62)
WOOD_DK = (128, 78, 40)
CRUST = (196, 120, 52)
CRUST_DK = (150, 82, 34)
CRUST_LT = (232, 168, 92)
SCORE = (250, 226, 182)

# ---------------------------------------------------------------- backdrop
for y in range(H):
    t = y / H
    if t < 0.72:  # warm plaster wall
        c = tuple(clamp(248 - 52 * (t / 0.72) + d)
                  for d in (0, -38, -88))
    else:  # floor boards
        c = tuple(clamp(150 - 46 * ((t - 0.72) / 0.28) + d)
                  for d in (0, -34, -72))
    hspan(y, 0, W - 1, c)
# floor board seams
for i, yy in enumerate(range(760, 1024, 52)):
    hspan(yy, 0, W - 1, (104, 62, 36), 90)
for xx in range(60, 1024, 170):
    capsule(xx, 742, xx - 70, 1023, 2, (104, 62, 36), 60)

# window (left) with morning glow
soft_ellipse(168, 300, 210, 270, (255, 214, 140), 90)
rounded_rect(168, 292, 118, 196, 90, (120, 76, 46))
rounded_rect(168, 292, 104, 182, 78, (255, 232, 178))
rounded_rect(168, 292, 104, 182, 78, (255, 244, 205), 120)
capsule(168, 112, 168, 472, 7, (120, 76, 46))
capsule(66, 292, 270, 292, 7, (120, 76, 46))
ellipse(120, 200, 34, 34, (255, 250, 220), 200)  # sun blob
# light shaft
polygon([(250, 180), (700, 560), (760, 760), (280, 470)],
        (255, 226, 160), 34)
polygon([(90, 470), (520, 820), (420, 900), (60, 620)],
        (255, 226, 160), 22)

# shelf + jars (right, quiet)
hspan(238, 742, 982, (122, 78, 46))
hspan(246, 742, 982, (96, 58, 34))
for jx, jh, jc in [(782, 74, (178, 96, 70)), (848, 96, (96, 140, 138)),
                   (918, 64, (214, 164, 96))]:
    rounded_rect(jx, 238 - jh // 2, 27, jh // 2, 12, jc)
    hspan(238 - jh, jx - 20, jx + 20, (90, 56, 36))
    ellipse(jx - 9, 238 - jh // 2, 7, jh // 3, (255, 240, 210), 70)
# hanging pans
for px, pr in [(806, 40), (900, 50)]:
    capsule(px, 330, px, 368, 5, (90, 58, 38))
    ellipse(px, 368 + pr, pr, pr, (104, 96, 92))
    ellipse(px, 368 + pr, pr - 10, pr - 10, (132, 124, 118))
    ellipse(px - pr // 3, 368 + pr - pr // 3, pr // 4, pr // 4,
            (210, 204, 196), 120)

# rug / ground shadow
ellipse(512, 946, 330, 56, (146, 78, 52), 160)
ellipse(512, 946, 280, 44, (168, 96, 62), 160)
soft_ellipse(512, 940, 270, 46, (70, 38, 24), 130)

# tipped flour sack (left, the defeated enemy)
blob(150, 884, 118, 52, FLOUR, 235, seed=11)          # spill
blob(196, 868, 80, 36, FLOUR, 200, seed=12)
polygon([(104, 902), (98, 786), (128, 748), (214, 740), (246, 786), (242, 902)],
        (206, 176, 132))
polygon([(98, 786), (128, 748), (214, 740), (246, 786), (220, 806), (122, 808)],
        (228, 200, 156))
blob(182, 770, 56, 24, FLOUR, 245, seed=13)           # flour mouth
capsule(118, 852, 230, 844, 5, (168, 132, 92), 160)
rounded_rect(172, 840, 42, 30, 8, (240, 226, 196))    # sack label
capsule(146, 830, 198, 830, 4, (168, 116, 64), 220)
capsule(152, 844, 192, 844, 4, (168, 116, 64), 180)
capsule(160, 856, 184, 856, 4, (168, 116, 64), 150)
speckles(170, 850, 90, 46, 60, FLOUR, 220, seed=14)
# rolling pin resting right
capsule(812, 900, 940, 882, 21, (214, 168, 112))
capsule(776, 905, 814, 900, 9, WOOD_DK)
capsule(938, 882, 976, 878, 9, WOOD_DK)
blob(876, 878, 56, 12, FLOUR, 130, seed=15)

# ---------------------------------------------------------------- robot legs
for sx in (-1, 1):  # proud wide stance, feet turned out
    capsule(512 + sx * 78, 852, 512 + sx * 128, 922, 34, TEAL_DK)
    ellipse(512 + sx * 146, 934, 64, 36, COPPER_DK)   # shoe
    ellipse(512 + sx * 146, 926, 64, 34, COPPER)
    ellipse(512 + sx * 124, 912, 36, 15, (226, 156, 96), 170)
    blob(512 + sx * 146, 916, 40, 12, FLOUR, 170, seed=20 + sx)

# torso (enamel belly)
ellipse(512, 742, 208, 182, TEAL_DK)
ellipse(512, 734, 204, 178, TEAL)
ellipse(452, 668, 130, 118, TEAL_LT, 90)              # key-light sheen
ellipse(512, 896, 150, 34, TEAL_DK, 110)              # belly shade
arc(512, 742, 204, 178, math.radians(195), math.radians(320), 7,
    (170, 230, 222), 130)                             # rim light

# arms raised in triumph (behind head/board, over torso sides)
for sx, hand in [(-1, (308, 286)), (1, (700, 352))]:
    sh = (512 + sx * 168, 648)
    el = (512 + sx * 268, 528 if sx < 0 else 552)
    capsule(sh[0], sh[1], el[0], el[1], 40, TEAL_DK)
    capsule(sh[0], sh[1] - 6, el[0], el[1] - 6, 34, TEAL)
    capsule(el[0], el[1], hand[0], hand[1], 34, TEAL_DK)
    capsule(el[0], el[1] - 5, hand[0], hand[1] - 5, 28, TEAL)
    ellipse(el[0], el[1], 31, 31, COPPER)             # elbow disc
    ellipse(el[0], el[1], 18, 18, COPPER_DK)
    ellipse(el[0] - 8, el[1] - 8, 10, 10, (240, 180, 110), 180)
    ellipse(sh[0], sh[1], 36, 36, COPPER)             # shoulder disc
    ellipse(sh[0], sh[1], 21, 21, COPPER_DK)
    blob((el[0] + hand[0]) // 2, (el[1] + hand[1]) // 2, 30, 20,
         FLOUR, 150, seed=30 + sx)                    # floury forearm

# apron
apron = (bez((408, 612), (396, 720), (398, 830), (424, 902)) +
         bez((424, 902), (500, 924), (560, 924), (612, 902))[1:] +
         bez((612, 902), (634, 820), (632, 716), (618, 612))[1:] +
         bez((618, 612), (560, 590), (464, 590), (408, 612))[1:])
polygon(apron, APRON_DK)
apron_in = [(x + (512 - x) * 0.045, y - 6) for x, y in apron]
polygon(apron_in, APRON)
capsule(438, 606, 478, 548, 13, APRON)                # neck straps
capsule(588, 606, 548, 548, 13, APRON)
# apron pocket + spoon
rounded_rect(512, 822, 74, 52, 16, APRON_DK)
rounded_rect(512, 818, 68, 48, 14, (214, 96, 76))
capsule(470, 806, 448, 744, 9, WOOD)                  # spoon handle
ellipse(445, 732, 17, 24, WOOD)
ellipse(445, 732, 11, 17, (196, 140, 84))
# waist strap + side knot
capsule(410, 736, 616, 736, 10, APRON_DK)
ellipse(622, 740, 17, 15, APRON_DK)
polyline([(622, 752), (640, 792), (632, 826)], 9, APRON)
polyline([(622, 752), (604, 790), (612, 820)], 9, APRON_DK)
# chest heart-light above apron
soft_ellipse(512, 580, 34, 34, AMBER, 110)
blob(512, 580, 17, 16, AMBER, 255, seed=41, wobble=0.05)
ellipse(506, 574, 6, 6, AMBER_LT)
# flour all over the apron (lost the battle)
blob(458, 688, 52, 34, FLOUR, 232, seed=42)
blob(578, 764, 42, 30, FLOUR, 228, seed=43)
blob(496, 870, 64, 22, FLOUR, 230, seed=44)
blob(592, 660, 34, 26, FLOUR, 220, seed=45)
speckles(512, 760, 110, 140, 130, FLOUR, 230, seed=46, rmax=6)
# handprint in flour on apron
ellipse(452, 742, 22, 26, FLOUR, 235)
for fx, fy in [(428, 706), (446, 698), (464, 700), (480, 710)]:
    capsule(452, 736, fx, fy, 7, FLOUR, 235)

# ---------------------------------------------------------------- head
capsule(512, 560, 512, 612, 34, COPPER_DK)            # neck
ellipse(512, 588, 58, 20, COPPER)
for sx in (-1, 1):                                    # ear discs
    ellipse(512 + sx * 188, 486, 34, 48, COPPER_DK)
    ellipse(512 + sx * 192, 486, 28, 42, COPPER)
    ellipse(512 + sx * 196, 486, 15, 26, TEAL_DK)
ellipse(512, 478, 192, 168, CREAM_SH)
ellipse(512, 468, 190, 166, CREAM)
ellipse(438, 396, 118, 84, (255, 248, 228), 130)      # sheen
arc(512, 468, 190, 166, math.radians(180), math.radians(300), 8,
    (255, 252, 238), 150)                             # rim light
# bent antenna with floury ball
polyline([(428, 326), (384, 276), (336, 264)], 9, COPPER_DK)
ellipse(328, 264, 20, 20, AMBER)
ellipse(322, 258, 8, 8, AMBER_LT)
blob(328, 254, 20, 12, FLOUR, 200, seed=51)
# flour cap + splat on head
blob(452, 336, 104, 42, FLOUR, 235, seed=52)
blob(588, 352, 62, 30, FLOUR, 210, seed=53)
speckles(512, 380, 160, 70, 70, FLOUR, 230, seed=54, rmax=6)

# face panel
rounded_rect(512, 488, 146, 112, 62, (22, 32, 38))
rounded_rect(512, 484, 142, 108, 60, FACE)
ellipse(452, 424, 84, 40, (120, 160, 168), 46)        # glass sheen
# hopeful wide eye (left) with glow
soft_ellipse(456, 472, 52, 62, AMBER, 120)
ellipse(456, 472, 27, 36, AMBER)
ellipse(456, 478, 19, 27, (255, 206, 96))
ellipse(447, 458, 9, 12, (255, 252, 238))
arc(456, 428, 40, 26, math.radians(200), math.radians(335), 8,
    AMBER_LT)                                         # raised hopeful brow
# proud squint (right): flattened glowing crescent + smug lid
soft_ellipse(570, 484, 56, 34, AMBER, 110)
ellipse(570, 486, 34, 13, AMBER)
ellipse(570, 489, 26, 8, (255, 214, 110))
polyline([(532, 466), (570, 456), (610, 470)], 10, AMBER_LT)  # lid line
arc(570, 440, 42, 24, math.radians(205), math.radians(330), 8,
    AMBER_LT)                                         # brow, cocked
# proud grin + cheek lights
arc(512, 522, 44, 34, math.radians(25), math.radians(155), 9, AMBER_LT)
ellipse(512, 540, 16, 9, (255, 150, 110), 200)        # tongue hint
ellipse(408, 524, 22, 14, (255, 140, 104), 130)       # blush
ellipse(616, 524, 22, 14, (255, 140, 104), 130)
# flour splat across the face (the battle scar)
blob(612, 428, 52, 34, FLOUR, 225, seed=61)
blob(424, 560, 44, 22, FLOUR, 205, seed=62)
blob(564, 568, 32, 17, FLOUR, 185, seed=63)
speckles(512, 488, 138, 104, 90, FLOUR, 235, seed=64, rmax=5)
# re-draw squint over flour so the joke eye stays readable
ellipse(570, 486, 34, 13, AMBER)
polyline([(532, 466), (570, 456), (610, 470)], 10, AMBER_LT)
ellipse(456, 472, 27, 36, AMBER)
ellipse(447, 458, 9, 12, (255, 252, 238))

# ---------------------------------------------------------------- board+loaf
# board tilts down to the right; loaf is escaping that way
board = [(214, 242), (842, 344), (830, 382), (206, 282)]
polygon([(x, y + 14) for x, y in board], WOOD_DK)
polygon(board, WOOD)
polygon([(214, 242), (842, 344), (836, 362), (210, 262)], (196, 140, 84))
for i in range(5):  # wood grain
    gy = 256 + i * 13
    capsule(246, gy, 804, gy + 88, 2, WOOD_DK, 110)
ellipse(254, 268, 13, 13, WOOD_DK)                    # handle hole end
ellipse(254, 268, 8, 8, (84, 50, 26))
blob(372, 272, 76, 12, FLOUR, 190, seed=71)           # flour on board
blob(694, 330, 72, 12, FLOUR, 180, seed=72)

# lopsided loaf: high left dome, sagging droop over the right edge
loaf = (bez((336, 264), (330, 152), (416, 72), (532, 76)) +
        bez((532, 76), (648, 80), (740, 142), (772, 224))[1:] +
        bez((772, 224), (802, 302), (796, 402), (746, 420))[1:] +   # droop
        bez((746, 420), (710, 428), (698, 362), (662, 336))[1:] +
        bez((662, 336), (540, 308), (424, 296), (336, 264))[1:])
polygon([(x + 6, y + 12) for x, y in loaf], CRUST_DK)  # baked shadow side
polygon(loaf, CRUST)
# golden top light
top = (bez((362, 240), (362, 152), (438, 98), (532, 100)) +
       bez((532, 100), (624, 102), (704, 152), (732, 214))[1:] +
       bez((732, 214), (620, 258), (452, 264), (362, 240))[1:])
polygon(top, CRUST_LT, 200)
ellipse(466, 146, 112, 50, (246, 196, 116), 130)
# sagging belly shade + droop highlight
blob(742, 362, 48, 52, CRUST_DK, 130, seed=73)
arc(758, 332, 40, 60, math.radians(-70), math.radians(60), 9,
    CRUST_LT, 170)
# score slashes (pale, opened)
for sx, sy, ln in [(432, 168, 86), (538, 150, 92), (640, 174, 80)]:
    polyline([(sx - ln // 2, sy + 26), (sx - 8, sy), (sx + ln // 2, sy - 24)],
             9, SCORE)
    polyline([(sx - ln // 2, sy + 26), (sx - 8, sy), (sx + ln // 2, sy - 24)],
             5, (255, 242, 210))
# flour dusting on crust
blob(496, 114, 118, 28, FLOUR, 140, seed=74)
speckles(540, 186, 210, 92, 110, FLOUR, 200, seed=75, rmax=5)
# a drip of dough about to fall from the droop
ellipse(752, 462, 15, 24, CRUST_LT)
ellipse(752, 438, 8, 13, CRUST)

# soft shadow the board casts on the head (depth)
polygon([(300, 330), (730, 404), (700, 446), (330, 376)], (90, 52, 30), 42)
# slide streaks trailing the escaping loaf
for sy, ln in [(196, 64), (236, 84), (276, 56)]:
    capsule(318 - ln, sy + 18, 318, sy, 6, (255, 244, 214), 150)

# hands gripping board front edge (fingers over the top)
for hx, hy in [(308, 286), (700, 352)]:
    ellipse(hx, hy + 16, 42, 34, CREAM_SH)
    ellipse(hx, hy + 12, 40, 32, CREAM)
    for fi in range(4):
        fx = hx - 30 + fi * 20
        capsule(fx, hy + 14, fx + 4, hy - 22, 10, CREAM)
        ellipse(fx + 4, hy - 24, 10, 10, CREAM)
    blob(hx, hy + 6, 34, 20, FLOUR, 190, seed=80 + hx)

# ---------------------------------------------------------------- flour cloud
for cx, cy, rx, ry, al, sd in [
        (252, 212, 62, 38, 140, 91), (812, 292, 58, 36, 130, 92),
        (684, 96, 58, 27, 75, 93), (378, 92, 54, 25, 72, 94),
        (238, 420, 58, 72, 90, 95), (800, 470, 54, 66, 85, 96),
        (512, 48, 88, 24, 50, 97)]:
    blob(cx, cy, rx, ry, FLOUR, al, seed=sd)
    blob(cx, cy, rx * 0.6, ry * 0.6, FLOUR, al, seed=sd + 100)
speckles(512, 300, 380, 260, 160, FLOUR, 190, seed=98, rmax=4)
speckles(512, 700, 360, 300, 90, FLOUR, 130, seed=99, rmax=4)
# falling flour motes in the light shaft
speckles(430, 480, 300, 320, 70, (255, 240, 200), 150, seed=100, rmax=3)

# vignette
for i in range(90):
    a = int(70 * (1 - i / 90) ** 2)
    if a <= 0:
        continue
    hspan(i, 0, W - 1, (60, 30, 18), a)
    hspan(H - 1 - i, 0, W - 1, (60, 30, 18), a)
    for y in range(H):
        hspan(y, i, i, (60, 30, 18), a)
        hspan(y, W - 1 - i, W - 1 - i, (60, 30, 18), a)


# ---------------------------------------------------------------- PNG out
def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(out)
    except OSError:
        os.makedirs("output", exist_ok=True)
        out = os.path.join("output", "entry.png")
        size = write_png(out)
    print(f"wrote {out} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
