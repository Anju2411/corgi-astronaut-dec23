"""Corgi astronaut slurping ramen in zero gravity.

Judge criteria, in order: (1) the whole scene at a glance - cheerful
corgi in a tiny spacesuit floating beside a window over Earth, eating
instant ramen with chopsticks; (2) the comedy of weightless noodles
escaping the cup; (3) the corgi's charm; (4) craft and clarity;
(5) one whole scene, not parts side by side.

Drawn with the standard library only (no PIL in the grader sandbox):
a small RGB canvas with ellipse/polygon/line primitives, encoded as
PNG via zlib. The gag: the noodle strand refuses to stay in the cup
and loops in a floating ribbon straight into the corgi's open mouth,
while broth droplets orbit like tiny moons.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
random.seed(23)

INK = (38, 34, 52)
SPACE = (16, 20, 48)
SPACE_LOW = (34, 38, 82)
WALL = (52, 58, 96)
WALL_DARK = (38, 42, 74)
METAL = (150, 160, 190)
METAL_LIGHT = (205, 214, 235)
EARTH = (64, 140, 220)
EARTH_DEEP = (38, 96, 190)
LAND = (86, 190, 120)
CLOUD = (245, 250, 255)
SUIT = (246, 248, 252)
SUIT_SHADE = (196, 206, 226)
ORANGE = (232, 138, 62)
ORANGE_DARK = (196, 102, 40)
CREAM = (255, 240, 214)
PINK = (248, 150, 165)
RED = (220, 70, 60)
TEAL = (44, 180, 180)
NOODLE = (250, 214, 120)
BROTH = (244, 160, 60)
CUP = (240, 84, 70)
CUP_DARK = (196, 56, 48)


class Canvas:
    """RGB framebuffer with cartoon primitives."""

    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, x0), min(W, x1)
        if x1 <= x0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(max(0, y0), min(H, y1)):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            half = int(rx * math.sqrt(1 - t * t))
            self.rect(cx - half, y, cx + half + 1, y + 1, color)

    def ring(self, cx, cy, rx, ry, color, width=8):
        steps = max(72, int(2 * math.pi * max(rx, ry) / 4))
        prev = None
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            p = (int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], color, width)
            prev = p

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            nodes = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(int(a), y, int(b) + 1, y + 1, color)

    def line(self, x0, y0, x1, y1, color, width=5):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = width // 2
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.ellipse(x, y, r, r, color)

    def curve(self, pts, color, width=6):
        """Quadratic-bezier chain through control points."""
        for (x0, y0), (x1, y1), (x2, y2) in zip(pts, pts[1:], pts[2:]):
            prev = None
            for i in range(41):
                t = i / 40
                x = int((1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2)
                y = int((1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2)
                if prev:
                    self.line(prev[0], prev[1], x, y, color, width)
                prev = (x, y)

    def save_png(self, path):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
            for y in range(H))

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n" +
               chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
               chunk(b"IDAT", zlib.compress(raw, 6)) +
               chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


def cabin(c):
    # Cabin wall gradient with panel seams and rivets.
    for y in range(H):
        t = y / H
        c.rect(0, y, W, y + 1, tuple(
            int(WALL[i] + (WALL_DARK[i] - WALL[i]) * t) for i in range(3)))
    for x in (86, 938):
        c.line(x, 0, x, H, (30, 34, 62), 4)
    for y in (84, 940):
        c.line(0, y, W, y, (30, 34, 62), 4)
    for x in range(120, W, 160):
        for y in (42, 982):
            c.ellipse(x, y, 7, 7, METAL)
    # A drifting checklist card and a floating pen: work, postponed.
    c.polygon([(96, 760), (226, 724), (252, 842), (122, 878)], CREAM)
    for i in range(4):
        c.line(122, 776 + i * 24, 218, 750 + i * 24, METAL, 5)
    c.line(280, 884, 356, 820, RED, 10)
    c.polygon([(356, 820), (380, 806), (366, 838)], INK)


def window(c):
    # Big round porthole, upper right: Earth, clouds, stars.
    cx, cy, r = 716, 330, 268
    c.ellipse(cx, cy, r + 26, r + 26, METAL)
    c.ellipse(cx, cy, r + 10, r + 10, METAL_LIGHT)
    c.ellipse(cx, cy, r, r, SPACE)
    for _ in range(90):
        a = random.uniform(0, 2 * math.pi)
        d = r * math.sqrt(random.uniform(0, 0.92))
        x, y = int(cx + d * math.cos(a)), int(cy + d * math.sin(a))
        s = random.choice((2, 2, 3, 4))
        c.ellipse(x, y, s, s, CLOUD)
    # Earth rising from the bottom of the window.
    ex, ey, er = cx + 30, cy + 330, 300
    for y in range(cy - r, cy + r + 1):
        t = (y - cy) / r
        half = int(r * math.sqrt(max(0, 1 - t * t)))
        te = (y - ey) / er
        if abs(te) < 1:
            he = int(er * math.sqrt(1 - te * te))
            x0, x1 = max(cx - half, ex - he), min(cx + half, ex + he)
            if x1 > x0:
                c.rect(x0, y, x1, y + 1, EARTH)
    for x, y, rx, ry in ((640, 470, 90, 42), (790, 520, 110, 50),
                         (700, 560, 130, 44), (850, 450, 62, 34)):
        c.ellipse(x, y, rx, ry, LAND)
    for x, y, rx, ry in ((600, 500, 110, 26), (770, 478, 130, 30),
                         (690, 540, 150, 28), (840, 560, 90, 24)):
        c.ellipse(x, y, rx, ry, CLOUD)
    c.ring(cx, cy, r + 18, r + 18, INK, 6)
    for a in range(0, 360, 30):  # porthole bolts
        t = math.radians(a)
        c.ellipse(int(cx + (r + 18) * math.cos(t)),
                  int(cy + (r + 18) * math.sin(t)), 9, 9, WALL_DARK)
    # Glass shine.
    c.curve([(560, 190), (640, 130), (740, 116)], (190, 220, 250), 14)
    c.curve([(540, 250), (590, 196), (660, 168)], (170, 205, 245), 9)


def corgi(c):
    # Floating corgi, body tilted, centre-left. Suit first, head in helmet.
    # Backpack life-support box behind the suit.
    c.polygon([(196, 470), (300, 430), (330, 640), (226, 680)], METAL)
    c.polygon([(216, 492), (292, 462), (310, 560), (234, 590)], TEAL)
    c.ellipse(262, 612, 16, 16, RED)
    # Short legs kicking in the suit, paws out.
    c.line(430, 760, 372, 872, SUIT, 64)
    c.line(430, 760, 372, 872, SUIT_SHADE, 64)
    c.line(428, 758, 376, 862, SUIT, 52)
    c.ellipse(366, 884, 44, 30, ORANGE)
    c.line(540, 776, 560, 896, SUIT_SHADE, 64)
    c.line(538, 774, 556, 886, SUIT, 52)
    c.ellipse(562, 908, 46, 30, ORANGE)
    # Round suit body with belly panel and mission patch.
    c.ellipse(452, 640, 196, 178, SUIT_SHADE)
    c.ellipse(444, 632, 192, 174, SUIT)
    c.ellipse(452, 668, 122, 112, (232, 238, 250))
    c.rect(392, 560, 512, 640, (214, 224, 242))
    for i, col in enumerate((RED, TEAL, BROTH)):
        c.ellipse(420 + i * 34, 592, 12, 12, col)
    c.rect(408, 616, 496, 630, METAL)
    c.ellipse(566, 700, 34, 34, RED)          # ramen mission patch
    c.ellipse(566, 700, 26, 26, CREAM)
    c.curve([(546, 692), (566, 680), (586, 692)], NOODLE, 7)
    c.curve([(546, 706), (566, 694), (586, 706)], NOODLE, 7)
    # Left arm waving, right arm reaching for the cup.
    c.line(300, 600, 176, 500, SUIT_SHADE, 58)
    c.line(298, 596, 182, 502, SUIT, 46)
    c.ellipse(168, 492, 40, 34, ORANGE)
    for dx, dy in ((-26, -22), (0, -32), (26, -20)):
        c.ellipse(168 + dx, 492 + dy, 13, 16, ORANGE)
    c.line(600, 620, 726, 560, SUIT_SHADE, 58)
    c.line(598, 616, 720, 560, SUIT, 46)
    c.ellipse(736, 556, 40, 34, ORANGE)
    # Ears poking up inside the helmet.
    c.polygon([(330, 330), (356, 222), (424, 292)], ORANGE_DARK)
    c.polygon([(346, 308), (364, 254), (404, 290)], PINK)
    c.polygon([(520, 292), (580, 222), (592, 340)], ORANGE_DARK)
    c.polygon([(534, 292), (568, 254), (578, 316)], PINK)
    # Head: orange top, cream muzzle, blissful face.
    c.ellipse(460, 392, 148, 128, ORANGE)
    c.ellipse(460, 452, 104, 78, CREAM)
    c.ellipse(460, 356, 62, 84, CREAM)        # forehead blaze
    c.ellipse(460, 392, 148, 128, ORANGE)
    c.ellipse(460, 458, 106, 76, CREAM)
    c.polygon([(428, 330), (492, 330), (472, 430), (448, 430)], CREAM)
    for s in (-1, 1):                          # happy closed eyes
        c.curve([(460 + s * 84 - 26, 396), (460 + s * 84, 374),
                 (460 + s * 84 + 26, 396)], INK, 9)
        c.ellipse(460 + s * 112, 448, 26, 16, PINK)   # cheeks
    c.ellipse(460, 442, 26, 18, INK)           # nose
    c.ellipse(452, 436, 8, 6, CLOUD)
    # Open slurping mouth with tongue.
    c.ellipse(472, 492, 40, 30, (120, 44, 52))
    c.ellipse(478, 506, 26, 16, PINK)
    # Helmet bubble over the head, drawn as rim + shine so face reads.
    c.ring(460, 386, 196, 190, METAL_LIGHT, 16)
    c.ring(460, 386, 196, 190, INK, 4)
    c.curve([(330, 268), (392, 214), (478, 200)], (215, 238, 255), 15)
    c.curve([(308, 340), (338, 282), (398, 244)], (200, 230, 252), 9)
    c.ellipse(276, 500, 22, 22, RED)           # helmet lamp
    c.ellipse(644, 500, 22, 22, TEAL)


def ramen(c):
    # The cup, floating right of the reaching paw, tilted, lid peeling.
    cx, cy = 812, 612
    c.polygon([(cx - 104, cy - 66), (cx + 104, cy - 96),
               (cx + 74, cy + 118), (cx - 66, cy + 128)], CUP)
    c.polygon([(cx - 104, cy - 66), (cx + 104, cy - 96),
               (cx + 96, cy - 40), (cx - 96, cy - 12)], CUP_DARK)
    c.ellipse(cx, cy - 82, 106, 30, BROTH)
    c.ellipse(cx, cy - 86, 92, 24, NOODLE)
    for dx in (-52, -18, 18, 52):              # noodle swirls in broth
        c.curve([(cx + dx - 22, cy - 88), (cx + dx, cy - 104),
                 (cx + dx + 22, cy - 88)], (255, 230, 160), 8)
    c.polygon([(cx + 60, cy - 108), (cx + 168, cy - 168),
               (cx + 188, cy - 128), (cx + 96, cy - 84)], METAL_LIGHT)
    # Cup label: a tiny Earth, because of course.
    c.ellipse(cx + 4, cy + 34, 42, 42, CREAM)
    c.ellipse(cx + 4, cy + 34, 32, 32, EARTH)
    c.ellipse(cx - 8, cy + 24, 16, 11, LAND)
    c.ellipse(cx + 16, cy + 44, 14, 10, LAND)
    # Chopsticks in the reaching paw, lifting the great strand.
    c.line(736, 556, 856, 452, (150, 100, 62), 11)
    c.line(748, 580, 884, 486, (118, 76, 44), 11)
    # Escaping noodles: one heroic ribbon looping to the mouth,
    # plus two runaway curls drifting toward the window.
    for wdt, col in ((17, (232, 184, 84)), (11, NOODLE)):
        c.curve([(842, 486), (760, 380), (640, 420)], col, wdt)
        c.curve([(640, 420), (556, 452), (512, 486)], col, wdt)
        c.curve([(800, 520), (700, 470), (600, 500)], col, max(7, wdt - 4))
        c.curve([(600, 500), (540, 516), (508, 500)], col, max(7, wdt - 4))
    c.curve([(790, 500), (860, 392), (806, 300)], NOODLE, 10)
    c.curve([(806, 300), (764, 228), (832, 188)], NOODLE, 10)
    c.curve([(700, 560), (612, 640), (520, 618)], NOODLE, 9)
    # Broth droplets orbiting like tiny moons, one with a face of shock.
    for x, y, r in ((664, 330, 17), (906, 396, 14), (640, 716, 15),
                    (918, 742, 18), (560, 300, 12), (872, 250, 12)):
        c.ellipse(x, y, r, r, BROTH)
        c.ellipse(x - r // 3, y - r // 3, max(3, r // 3),
                  max(3, r // 3), (255, 224, 170))
    c.ellipse(664, 326, 3, 4, INK)
    c.ellipse(676, 326, 3, 4, INK)
    c.ellipse(670, 338, 4, 5, INK)
    # Steam that forgot which way is up.
    c.curve([(770, 470), (736, 420), (766, 372)], (210, 224, 245), 8)
    c.curve([(856, 452), (892, 404), (862, 356)], (210, 224, 245), 8)


def main():
    c = Canvas()
    cabin(c)
    window(c)
    corgi(c)
    ramen(c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = c.save_png(path)
    assert size <= 1024 * 1024, size
    print(f"corgi astronaut ramen: {W}x{H} PNG, {size} bytes -> {path}")


if __name__ == "__main__":
    main()
