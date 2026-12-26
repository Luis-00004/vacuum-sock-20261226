#!/usr/bin/env python3
"""Wordless standoff: a robot vacuum and one stubborn sock play tug-of-war
with the vacuum's charging cable. Drawn entirely in code, stdlib only.
Writes a 1024x1024 PNG to /output/entry.png (override: argv[1] or ENTRY_OUT).
"""
import math, os, struct, sys, zlib

SS = 2                      # supersample factor for smooth edges
W = H = 1024
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def C(hexs):
    return bytes((int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16)))


def span(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0)); x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def poly(pts, col):
    """Filled polygon, points in 1024-space."""
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    y0, y1 = max(0, int(min(ys))), min(SH - 1, int(max(ys)))
    n = len(p)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            ax, ay = p[i]; bx, by = p[(i + 1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    if rot == 0.0:
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            t = ((yy / SS) - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            span(yy, (cx - dx) * SS, (cx + dx) * SS, col)
    else:
        pts = []
        ca, sa = math.cos(rot), math.sin(rot)
        for i in range(72):
            a = 2 * math.pi * i / 72
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        poly(pts, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def thick_line(a, b, w, col):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    poly([(ax + nx, ay + ny), (bx + nx, by + ny),
          (bx - nx, by - ny), (ax - nx, ay - ny)], col)
    circle(ax, ay, w / 2, col)
    circle(bx, by, w / 2, col)


def polyline(pts, w, col):
    for i in range(len(pts) - 1):
        thick_line(pts[i], pts[i + 1], w, col)


def arc(cx, cy, rx, ry, a0, a1, w, col, rot=0.0):
    pts = []
    steps = max(8, int(abs(a1 - a0) * 40))
    ca, sa = math.cos(rot), math.sin(rot)
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    polyline(pts, w, col)


def bez(p0, p1, p2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        pts.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return pts


def rrect(x0, y0, x1, y1, r, col, rot=0.0, cx=None, cy=None):
    pts = []
    for (ccx, ccy, a0) in [(x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0),
                           (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)]:
        for i in range(13):
            a = a0 + (math.pi / 2) * i / 12
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    if rot:
        ca, sa = math.cos(rot), math.sin(rot)
        pts = [(cx + (x - cx) * ca - (y - cy) * sa,
                cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]
    poly(pts, col)


# palette
WALL   = C("f6dfae"); WALL2 = C("eec98d"); BASE = C("fff3d6")
CLEAN  = C("2e8f86"); CLEAN2 = C("37a89c"); CLEAN3 = C("1f6f68")
DIRTY  = C("8a6f52"); DIRTY2 = C("77593f"); DIRTY3 = C("5d4630")
INK    = C("26303a"); WHITE = C("fffaf0")
VAC    = C("e8edf2"); VAC2 = C("c3cedb"); VAC3 = C("8fa3b8")
TEAL   = C("17b6a6"); CORAL = C("f2604c"); AMBER = C("ffb02e")
SOCK   = C("fff1d6"); SOCK2 = C("f3d9ae")
DUST   = C("e9dcc3"); DUST2 = C("d8c4a0")

# ---------- room ----------
poly([(0, 0), (1024, 0), (1024, 560), (0, 560)], WALL)
# warm window light slanting in from upper left
poly([(0, 0), (430, 0), (760, 560), (240, 560)], C("fbeec4"))
poly([(0, 0), (250, 0), (580, 560), (60, 560)], C("fdf3cf"))
# picture frame on wall (abstract blobs, no text)
rrect(560, 60, 752, 212, 14, C("b5793f"))
rrect(578, 78, 734, 194, 8, C("ffe9bd"))
circle(682, 122, 28, AMBER)
poly([(578, 194), (640, 128), (692, 194)], C("7fb069"))
poly([(656, 194), (706, 140), (734, 194)], C("5d9463"))
thick_line((150, 0), (150, 96), 8, INK)
poly([(92, 168), (208, 168), (176, 96), (124, 96)], CORAL)
ellipse(150, 172, 58, 14, AMBER)
circle(150, 186, 16, C("ffe29a"))
# baseboard
poly([(0, 528), (1024, 528), (1024, 566), (0, 566)], BASE)
poly([(0, 560), (1024, 560), (1024, 570), (0, 570)], C("d9b77c"))

# ---------- carpet: clean left / dirty right, split down the middle ----------
poly([(0, 566), (512, 566), (470, 1024), (0, 1024)], CLEAN)
poly([(512, 566), (1024, 566), (1024, 1024), (470, 1024)], DIRTY)
# clean-side diamond pattern
for row in range(5):
    for coln in range(4):
        cx = 70 + coln * 128 + (64 if row % 2 else 0)
        cy = 640 + row * 92
        if cx > 470:
            continue
        s = 26 + row * 5
        poly([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], CLEAN2)
        poly([(cx, cy - s // 2), (cx + s // 2, cy), (cx, cy + s // 2),
              (cx - s // 2, cy)], CLEAN3)
# dirty-side speckles / crumbs (deterministic pseudo-random)
seed = 1234567
def rnd():
    global seed
    seed = (seed * 1103515245 + 12345) & 0x7fffffff
    return seed / 0x7fffffff
for _ in range(260):
    x = 520 + rnd() * 490
    y = 590 + rnd() * 420
    r = 3 + rnd() * 9
    circle(x, y, r, DIRTY2 if rnd() < 0.6 else DIRTY3)
for _ in range(40):  # a few crumbs near the split on the clean side
    x = 380 + rnd() * 110; y = 620 + rnd() * 380
    circle(x, y, 3 + rnd() * 5, DIRTY2)
# crisp split edge
polyline([(512, 566), (470, 1024)], 7, C("f4e3bb"))

# soft shadows (deep pool under the vacuum so it sits heavy on the carpet)
ellipse(310, 848, 302, 46, C("17554f"))
ellipse(310, 838, 272, 38, CLEAN3)
ellipse(790, 800, 190, 32, DIRTY2)

# ---------- the cable (behind both fighters, taut) ----------
# wrapped loops around the vacuum body drawn later on top; taut span first
# nearly straight = under tension, running from the body wrap to the fist
cable_pts = bez((566, 542), (632, 514), (696, 508), 44)
polyline([(x, y + 8) for x, y in cable_pts], 24, C("141a20"))
polyline(cable_pts, 24, INK)
polyline([(x, y - 6) for x, y in cable_pts], 7, C("4b5a68"))

# ---------- ROBOT VACUUM (left, leaning back against the pull) ----------
# body: big disc seen three-quarter, tilted (front lifted toward sock)
TILT = -0.10
ellipse(310, 706, 288, 152, INK, rot=TILT)          # outline
ellipse(310, 694, 288, 152, C("46586c"), rot=TILT)  # thick side wall (height!)
ellipse(310, 672, 288, 150, C("5d7186"), rot=TILT)  # side-wall mid band
ellipse(310, 648, 286, 148, VAC2, rot=TILT)
ellipse(310, 626, 282, 142, VAC, rot=TILT)          # top shell
ellipse(306, 610, 226, 106, C("f2f6fa"), rot=TILT)  # top deck
arc(310, 648, 286, 148, 0.25, 2.9, 10, C("39485a"), rot=TILT)  # side seam
arc(306, 610, 196, 88, 0, 6.283, 7, VAC2, rot=TILT)   # deck ring
arc(306, 610, 150, 64, 0.3, 5.6, 6, C("d7e1ec"), rot=TILT)
polyline(bez((150, 648), (306, 596), (470, 640), 30), 6, VAC2)  # dustbin seam
circle(300, 560, 13, VAC2); circle(300, 560, 8, AMBER)
circle(348, 552, 13, VAC2); circle(348, 552, 8, CORAL)
# bumper band across the front (right side)
arc(310, 640, 284, 146, -0.95, 0.75, 46, INK, rot=TILT)
arc(310, 640, 284, 146, -0.95, 0.75, 32, C("39485a"), rot=TILT)
for a in (-0.62, -0.18, 0.26):                      # bumper sensors
    ex = 310 + 284 * math.cos(a); ey = 640 + 146 * math.sin(a)
    circle(ex, ey, 13, TEAL)
    circle(ex - 4, ey - 4, 5, WHITE)
# ONE FULL LOOP of charging cable wrapped right around the body
# (back arc passes behind the turret/face; front arc redrawn over the
# side wall below, so the wrap reads as a complete loop at thumbnail size)
arc(310, 672, 296, 152, 0, 6.283, 30, INK, rot=TILT)
arc(310, 672, 296, 152, 0, 6.283, 9, C("4b5a68"), rot=TILT)
arc(310, 642, 292, 148, 0, 6.283, 19, INK, rot=TILT)
# lidar turret on top
ellipse(188, 536, 80, 38, INK)
ellipse(188, 518, 80, 38, C("39485a"))
ellipse(188, 508, 60, 27, VAC2)
circle(188, 502, 19, CORAL)
circle(181, 495, 7, WHITE)
# control button + ring
circle(408, 566, 30, VAC2)
circle(408, 566, 22, TEAL)
circle(401, 559, 7, WHITE)
# angry glowing eye (front sensor) + brow
ellipse(452, 600, 52, 40, INK)
ellipse(452, 600, 40, 30, C("123b3a"))
circle(458, 600, 19, TEAL)
circle(458, 600, 9, INK)
circle(464, 593, 6, WHITE)
thick_line((404, 556), (500, 584), 17, INK)          # slanted brow
# gritted grille mouth
rrect(428, 664, 540, 700, 16, INK)
for i in range(5):
    x = 446 + i * 22
    thick_line((x, 670), (x, 694), 7, VAC2)
# front half of the wrap redrawn OVER the side wall / bumper hem:
# together with the back arc above this closes the full loop visibly
arc(310, 642, 292, 148, -0.15, 3.30, 19, INK, rot=TILT)
arc(310, 672, 296, 152, -0.15, 3.30, 30, INK, rot=TILT)
arc(310, 672, 296, 152, -0.15, 3.30, 9, C("4b5a68"), rot=TILT)
# taut span redrawn IN FRONT so the tug line reads instantly
polyline(cable_pts, 24, INK)
polyline([(x, y - 6) for x, y in cable_pts], 7, C("4b5a68"))
# plug dangling at the left end of the wrap
polyline(bez((66, 640), (30, 700), (58, 762), 24), 15, INK)
rrect(38, 748, 92, 806, 12, INK, rot=0.5, cx=65, cy=777)
thick_line((52, 796), (38, 830), 9, VAC3)
thick_line((76, 806), (66, 842), 9, VAC3)
# strain marks / sweat drops flying off
for (x, y, s) in [(150, 452, 15), (96, 512, 12), (486, 478, 13)]:
    poly([(x, y - s * 1.7), (x + s, y + s * 0.6), (x - s, y + s * 0.6)], C("5ec8e6"))
    circle(x, y + s * 0.45, s * 0.92, C("5ec8e6"))

# dust puffs kicked up behind the vacuum
for (x, y, r) in [(96, 838, 44), (150, 862, 56), (70, 884, 34), (210, 878, 40)]:
    circle(x, y, r, DUST)
for (x, y, r) in [(120, 846, 26), (180, 866, 30)]:
    circle(x, y, r, DUST2)

# wheel + side brush in front of the body hem, clearly spinning
circle(252, 822, 52, INK)
circle(252, 822, 38, C("3c4a58"))
for i in range(5):
    a = i * 2 * math.pi / 5 + 0.9
    thick_line((252, 822), (252 + 34 * math.cos(a), 822 + 34 * math.sin(a)), 10, VAC2)
circle(252, 822, 13, AMBER)
arc(252, 822, 68, 68, 2.7, 4.5, 8, C("ffd166"))
for ang in (-0.4, 0.25, 0.9):
    thick_line((512, 838), (512 + 80 * math.cos(ang), 838 + 28 * math.sin(ang)), 13, WHITE)
circle(512, 838, 19, CORAL)
arc(512, 838, 88, 30, 0.2, 1.5, 8, C("ffd166"))

# ---------- THE SOCK (right, leaning away, hauling the cable) ----------
# outline built as one L-shaped silhouette, leaning HARD right at the top
# (body weight thrown back against the cable pull; toe stays dug in left)
sock_pts = [
    (802, 222), (946, 194),          # cuff top edge (leaning right)
    (954, 466),                       # back of leg
    (956, 632),                       # heel back
    (912, 736), (826, 756),           # heel bottom
    (668, 750),                       # sole
    (606, 720), (598, 660),           # toe tip (left, dug in)
    (640, 614), (740, 598),           # top of foot / instep
    (764, 466),                       # front of leg
]
poly([(x + 7, y + 9) for x, y in sock_pts], INK)     # outline shadow pass
poly(sock_pts, SOCK)
# heel patch
poly([(940, 556), (956, 632), (912, 736), (830, 754), (850, 636), (890, 562)], SOCK2)
# toe cap
poly([(640, 614), (664, 630), (690, 672), (690, 712), (668, 750), (626, 744), (602, 714), (598, 676), (612, 640)], CORAL)
arc(664, 688, 30, 58, -1.25, 1.25, 8, C("c73e2c"))
# stripes across the leg (clipped by hand to leg width)
stripes = [(252, TEAL), (300, CORAL), (348, AMBER), (396, TEAL)]
for (yy, col) in stripes:
    # leg edges interpolated: front x ~716..742, back x ~872..902 by height
    t = (yy - 220) / 400
    fx = 798 - 34 * t; bx = 942 + 10 * t
    poly([(fx, yy + 16), (bx, yy - 14), (bx, yy + 22), (fx, yy + 52)], col)
# cuff band
poly([(802, 222), (946, 194), (954, 254), (810, 284)], CORAL)
for i in range(7):                   # cuff ribs
    x0 = 824 + i * 18
    thick_line((x0, 234 - i * 4), (x0 + 4, 272 - i * 4), 6, C("c73e2c"))
# determined face on the leg
circle(840, 476, 17, INK); circle(846, 470, 6, WHITE)
circle(896, 464, 17, INK); circle(902, 458, 6, WHITE)
thick_line((816, 444), (862, 460), 13, INK)          # brows angled in
thick_line((920, 432), (876, 450), 13, INK)
# gritted teeth mouth
rrect(832, 510, 912, 546, 14, WHITE)
polyline([(832, 528), (912, 528)], 6, INK)
for i in range(4):
    x = 850 + i * 18
    thick_line((x, 514), (x, 542), 5, INK)
arc(872, 528, 40, 18, 0, math.pi, 7, INK)
arc(872, 528, 40, 18, math.pi, 2 * math.pi, 7, INK)
# rosy cheek
ellipse(810, 514, 20, 13, C("f6a58e"))
# THICK HAULING ARM drawn over the leg front, bowed out to the left,
# shoulder rooted on the body so arm+fist+body are ONE connected limb
arm_pts = bez((798, 578), (718, 552), (700, 514), 24)
polyline(arm_pts, 78, INK)
polyline(arm_pts, 64, SOCK2)
polyline([(x, y - 9) for x, y in arm_pts], 36, SOCK)
circle(796, 576, 40, INK)                            # shoulder mass
circle(796, 576, 33, SOCK2)
ellipse(788, 564, 24, 18, SOCK)
# FIST wrapped around the cable at the end of the thick arm:
# fist mass first, cable segment across it, then knuckled fingers
# curled OVER the cable so the grip reads instantly
circle(696, 510, 44, INK)
circle(696, 510, 37, SOCK2)
ellipse(688, 500, 30, 24, SOCK)
thick_line((652, 516), (736, 504), 26, INK)          # cable through fist
thick_line((652, 510), (736, 498), 8, C("4b5a68"))
for (fx_, fy_) in [(668, 492), (690, 486), (712, 488), (730, 496)]:
    circle(fx_, fy_, 18, INK)                        # finger outline
    circle(fx_, fy_, 14, SOCK2)                      # knuckle
    arc(fx_, fy_ + 4, 10, 8, 0.2, 2.9, 5, C("d9b77c"))  # knuckle crease
circle(706, 536, 19, INK)                            # thumb under cable
circle(706, 536, 15, SOCK2)
arc(706, 540, 10, 8, 3.3, 6.0, 5, C("d9b77c"))
# sweat drops off the sock
for (x, y, s) in [(972, 288, 14), (984, 392, 11), (706, 296, 12)]:
    poly([(x, y - s * 1.7), (x + s, y + s * 0.6), (x - s, y + s * 0.6)], C("5ec8e6"))
    circle(x, y + s * 0.45, s * 0.92, C("5ec8e6"))
# dug-in toe scuffs + dust at the sock's foot
for (x, y, r) in [(612, 782, 32), (676, 800, 38), (918, 786, 36), (964, 812, 28)]:
    circle(x, y, r, DUST)
for i in range(3):
    arc(640, 768, 66 + i * 26, 22 + i * 8, 2.7, 3.6, 7, DIRTY3)

# taut-cable vibration ticks at the midpoint
for (x, y) in [(596, 472), (632, 464), (562, 486)]:
    thick_line((x, y), (x - 8, y - 34), 9, CORAL)

# ---------- vignette-ish warm border ----------
for i in range(10):
    a = i / 10
    col = C("e8c184") if i % 2 == 0 else C("e2b878")
    polyline([(i * 2, i * 2), (1024 - i * 2, i * 2), (1024 - i * 2, 1024 - i * 2),
              (i * 2, 1024 - i * 2), (i * 2, i * 2)], 3, col)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * SW * 3
        row1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = row0 + 6 * x; i1 = row1 + 6 * x
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) >> 2)
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
        "ENTRY_OUT", "/output/entry.png")
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
