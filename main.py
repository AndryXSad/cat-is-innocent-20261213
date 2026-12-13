#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A ginger cat sits primly, gazing up and away with a blameless expression,
while a trail of teal pawprints leads from a tipped paint can straight to
its one paint-dipped paw. Flat vector style, drawn with the standard
library only, supersampled for clean edges. Writes entry.png to
MAKEFUN_OUTPUT_DIR when set, otherwise /output.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024
CW, CH = W * S, H * S


def C(hexstr):
    return tuple(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


# palette
WALL = C("f3e5cf")
WALL_D = C("e8d3ae")
FLOOR = C("6b4a35")
FLOOR_D = C("593b29")
RUG = C("b85450")
RUG_D = C("a04340")
CREAM = C("fff6e8")
GINGER = C("e8893b")
GINGER_D = C("c96a24")
GINGER_L = C("f6b26b")
PINK = C("e58aa5")
INK = C("3a2a20")
TEAL = C("159a9c")
TEAL_D = C("0e7c7e")
TEAL_L = C("3fc1c4")
CAN = C("cfd6da")
CAN_D = C("9aa6ad")
WHITE = C("ffffff")


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def set(self, x, y, col):
        if 0 <= x < CW and 0 <= y < CH:
            i = (y * CW + x) * 3
            self.px[i:i + 3] = bytes(col)

    def blend(self, x, y, col, a):
        if 0 <= x < CW and 0 <= y < CH:
            i = (y * CW + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - a) + col[k] * a)

    def rect(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
        row = bytes(col) * max(0, x1 - x0)
        for y in range(max(0, y0), min(CH, y1)):
            i = (y * CW + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        r = max(rx, ry)
        cs, sn = math.cos(rot), math.sin(rot)
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                dx, dy = x - cx, y - cy
                u = (dx * cs + dy * sn) / rx
                v = (-dx * sn + dy * cs) / ry
                if u * u + v * v <= 1.0:
                    self.set(x, y, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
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
                    self.set(x, y, col)

    def line(self, x0, y0, x1, y1, width, col):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, col)

    def curve(self, p0, p1, p2, width, col):
        steps = 90
        prev = p0
        for i in range(1, steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self.line(prev[0], prev[1], x, y, width, col)
            prev = (x, y)

    def shadow(self, cx, cy, rx, ry, a=0.18):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                u, v = (x - cx) / rx, (y - cy) / ry
                d = u * u + v * v
                if d <= 1.0:
                    self.blend(x, y, INK, a * (1 - d * 0.6))


def pawprint(cv, cx, cy, scale, rot, col):
    """One clear pawprint: big pad + four toes, rotated by rot radians."""
    cs, sn = math.cos(rot), math.sin(rot)

    def place(dx, dy, rx, ry):
        x = cx + (dx * cs - dy * sn) * scale
        y = cy + (dx * sn + dy * cs) * scale
        cv.ellipse(x, y, rx * scale, ry * scale, col, rot)

    place(0, 14, 26, 20)                       # main pad
    for dx, dy in ((-30, -12), (-11, -24), (11, -24), (30, -12)):
        place(dx, dy, 10.5, 14)                # toes


def draw():
    cv = Canvas()

    # --- room: warm wall, skirting, plank floor ---
    cv.rect(0, 0, W, 700, WALL)
    cv.rect(0, 660, W, 700, WALL_D)
    cv.rect(0, 700, W, H, FLOOR)
    for i, y in enumerate((762, 832, 906, 972)):
        cv.rect(0, y, W, y + 5, FLOOR_D)
    for x in (180, 520, 850):
        cv.rect(x, 700, x + 5, 762, FLOOR_D)
    for x in (90, 430, 760):
        cv.rect(x, 837, x + 5, 906, FLOOR_D)
    # soft window light patch on the wall, upper left
    cv.poly([(60, 60), (430, 60), (330, 560), (60, 560)], C("f8edd8"))
    # a plain framed picture, hanging perfectly straight (unlike the cat's story)
    cv.rect(742, 128, 952, 352, C("8a6248"))
    cv.rect(762, 148, 932, 332, C("dcebe4"))
    cv.circle(848, 222, 42, C("f2c14e"))
    cv.poly([(762, 332), (838, 252), (892, 306), (932, 268), (932, 332)], C("7fae8e"))

    # --- rug under the cat ---
    cv.ellipse(382, 905, 300, 88, RUG)
    cv.ellipse(382, 905, 264, 70, RUG_D)
    cv.ellipse(382, 905, 226, 54, RUG)

    # --- the evidence: tipped paint can + teal puddle (right) ---
    cv.shadow(845, 872, 150, 30, 0.22)
    # puddle spilling left from the can mouth
    cv.ellipse(742, 862, 108, 30, TEAL)
    cv.ellipse(676, 880, 58, 18, TEAL)
    cv.ellipse(800, 884, 66, 16, TEAL_D)
    cv.ellipse(716, 850, 40, 10, TEAL_L)
    # can body lying on its side, mouth facing left-down
    cv.poly([(790, 742), (948, 700), (972, 838), (812, 884)], CAN)
    cv.poly([(790, 742), (948, 700), (956, 752), (798, 796)], CAN_D)
    cv.ellipse(800, 812, 34, 72, CAN_D, rot=0.28)      # rim
    cv.ellipse(798, 812, 26, 60, TEAL_D, rot=0.28)     # paint inside mouth
    cv.ellipse(794, 790, 10, 26, TEAL_L, rot=0.28)
    # label stripe on the can (no text)
    cv.poly([(852, 724), (910, 710), (922, 786), (862, 802)], TEAL)
    cv.circle(888, 752, 17, CREAM)
    # lid resting nearby
    cv.ellipse(938, 902, 46, 15, CAN)
    cv.ellipse(938, 897, 38, 11, CAN_D)
    cv.ellipse(930, 895, 16, 5, TEAL)

    # --- the cat: sitting primly, centre-left, huge and calm ---
    cv.shadow(398, 918, 215, 34, 0.2)
    # tail curled neatly around the left side, tip tucked in front
    cv.curve((272, 824), (158, 878), (224, 942), 48, GINGER)
    cv.curve((224, 942), (282, 962), (344, 950), 44, GINGER)
    for tx, ty in ((196, 900), (232, 934), (292, 950)):
        cv.line(tx, ty - 16, tx + 6, ty + 16, 13, GINGER_D)
    # haunches + body (upright, composed)
    cv.ellipse(398, 742, 168, 196, GINGER)
    cv.ellipse(268, 838, 74, 92, GINGER)       # left haunch
    cv.ellipse(528, 838, 74, 92, GINGER)       # right haunch
    cv.ellipse(398, 782, 104, 142, CREAM)     # chest/belly
    # body stripes
    for sx, sy in ((268, 700), (256, 756), (530, 700), (542, 756)):
        cv.line(sx - 26, sy, sx + 26, sy + 12, 15, GINGER_D)
    # front legs straight down, paws together like a statue
    cv.poly([(340, 760), (384, 760), (382, 918), (342, 918)], GINGER)
    cv.poly([(414, 760), (458, 760), (456, 918), (416, 918)], GINGER)
    cv.line(342, 776, 344, 908, 7, GINGER_D)   # leg shading
    cv.line(456, 776, 454, 908, 7, GINGER_D)
    cv.ellipse(362, 926, 40, 22, CREAM)       # left paw: spotless
    # right paw: dipped in teal paint, the giveaway
    cv.ellipse(438, 926, 40, 22, TEAL)
    cv.ellipse(424, 917, 16, 9, TEAL_L)
    for dx in (-14, 0, 14):                   # toe lines on clean paw
        cv.line(362 + dx, 912, 362 + dx, 928, 4, GINGER_D)
    # a teal drip on the rug right under the painted paw
    cv.ellipse(470, 952, 20, 8, TEAL)

    # ears
    cv.poly([(268, 392), (252, 238), (392, 318)], GINGER)
    cv.poly([(528, 392), (544, 238), (404, 318)], GINGER)
    cv.poly([(286, 362), (278, 272), (362, 322)], PINK)
    cv.poly([(510, 362), (518, 272), (434, 322)], PINK)
    # head
    cv.ellipse(398, 452, 168, 148, GINGER)
    cv.ellipse(398, 512, 108, 76, CREAM)      # muzzle
    # forehead stripes
    for dx in (-52, 0, 52):
        cv.line(398 + dx, 322, 398 + dx, 362, 14, GINGER_D)
    for sx, sy, ex in ((252, 452, 300, ), (544, 452, 496)):
        cv.line(sx, sy, ex, sy + 8, 13, GINGER_D)
    # eyes: wide, shining and blameless, gazing up and AWAY from the
    # evidence (to the left) -- the classic "who, me?" stare
    for ex in (332, 464):
        cv.ellipse(ex, 448, 34, 40, WHITE)
        cv.circle(ex - 14, 432, 16, INK)      # pupil up-left
        cv.circle(ex - 20, 424, 6, WHITE)     # sparkle
        cv.circle(ex - 7, 440, 3, WHITE)
    # nose + tiny blameless smile
    cv.poly([(382, 500), (414, 500), (398, 518)], PINK)
    cv.curve((398, 518), (398, 530), (380, 534), 6, INK)
    cv.curve((398, 518), (398, 530), (416, 534), 6, INK)
    # blush: the picture of innocence
    cv.ellipse(288, 516, 30, 16, C("f2b8a0"))
    cv.ellipse(508, 516, 30, 16, C("f2b8a0"))
    # whiskers, perfectly tidy
    for sgn, bx in ((-1, 316), (1, 480)):
        for dy, tilt in ((-16, -14), (2, 0), (20, 14)):
            cv.line(bx, 506 + dy, bx + sgn * 104, 506 + dy + tilt, 5, C("d8c9b8"))

    # --- pawprint trail in the foreground: puddle -> painted paw ---
    # Big, alternating, toes pointing back toward the cat: the whole joke.
    trail = [
        (706, 932, 0.95, -1.4),
        (628, 976, 1.05, -1.55),
        (548, 938, 1.0, -1.4),
    ]
    for cx, cy, sc, rot in trail:
        pawprint(cv, cx, cy, sc, rot, TEAL)

    return cv


def downsample(cv):
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for k in range(3):
                total = 0
                for dy in range(S):
                    base = ((y * S + dy) * CW + x * S) * 3 + k
                    for dx in range(S):
                        total += cv.px[base + dx * 3]
                out[i + k] = total // (S * S)
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample(draw()))


if __name__ == "__main__":
    main()
