"""World's Worst Alarm Clock: Wake the Cat.

One caption-free, text-free funny image, drawn with the Python standard
library only and written as a 1024x1024 PNG to /output/entry.png (or to
the directory named by argv[1]).  The gag: a twin-bell alarm clock throws
everything it has at the job -- bells ringing, megaphone shouting, body
leaning and slipping -- while an orange cat sleeps blissfully through all
of it on an oversized pillow, one paw draped over its ear.

No text, no numerals, no captions anywhere in the picture: the clock face
carries plain tick marks only.  Original characters, one clear scene.
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024

# palette (r, g, b)
WALL_TOP = (38, 64, 92)
WALL_BOT = (96, 140, 160)
FLOOR = (92, 62, 44)
FLOOR_DARK = (74, 48, 34)
RUG = (150, 62, 72)
RUG_RING = (196, 116, 110)
SUN = (255, 206, 92)
WINDOW = (250, 226, 170)
FRAME = (240, 234, 220)
PILLOW = (238, 232, 244)
PILLOW_SHADE = (204, 196, 224)
BLANKET = (74, 140, 150)
BLANKET_DARK = (56, 112, 124)
CAT = (244, 140, 52)
CAT_LIGHT = (252, 190, 110)
CAT_DARK = (206, 102, 34)
CREAM = (255, 244, 222)
INK = (34, 30, 40)
CLOCK_RED = (214, 58, 62)
CLOCK_DARK = (166, 38, 48)
BRASS = (242, 184, 74)
BRASS_DARK = (204, 144, 44)
WHITE = (255, 255, 255)
SWEAT = (140, 210, 240)
SOUND = (255, 220, 110)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            if not 0 <= y < self.h:
                continue
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.fill_rect(cx - dx, y, cx + dx, y + 1, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, r, width, color, a0=0.0, a1=2 * math.pi):
        steps = max(24, int(r * 2))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.fill_rect(nodes[i], y, nodes[i + 1], y + 1, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)


def draw_room(c):
    # wall gradient
    for y in range(760):
        t = y / 760
        color = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        c.fill_rect(0, y, W, y + 1, color)
    # floor + planks
    c.fill_rect(0, 760, W, H, FLOOR)
    for x in range(0, W, 128):
        c.fill_rect(x, 760, x + 4, H, FLOOR_DARK)
    # window with sunrise, top-left
    c.rounded_rect(56, 56, 316, 356, 18, FRAME)
    c.rounded_rect(76, 76, 296, 336, 12, WINDOW)
    c.circle(186, 300, 74, SUN)
    c.fill_rect(76, 300, 296, 336, WINDOW)
    c.fill_rect(178, 76, 194, 336, FRAME)
    c.fill_rect(76, 196, 296, 212, FRAME)
    # rug
    c.ellipse(512, 920, 470, 92, RUG)
    c.ellipse(512, 920, 400, 72, RUG_RING)
    c.ellipse(512, 920, 330, 54, RUG)


def draw_cat(c):
    # oversized pillow + blanket
    c.ellipse(742, 812, 272, 108, PILLOW_SHADE)
    c.ellipse(742, 792, 272, 108, PILLOW)
    c.ellipse(742, 856, 250, 74, BLANKET)
    c.ellipse(742, 842, 250, 66, BLANKET_DARK)
    # tail curled around the pillow edge
    c.ring(952, 760, 62, 34, CAT, a0=-1.9, a1=1.4)
    c.circle(990, 700, 26, CAT_LIGHT)
    # sprawled body, belly up
    c.ellipse(748, 730, 196, 104, CAT)
    c.ellipse(748, 752, 128, 72, CAT_LIGHT)
    # stripes on the flank
    for i, x in enumerate((640, 688, 812, 856)):
        c.thick_line(x, 664 + (i % 2) * 10, x - 14, 716, 13, CAT_DARK)
    # hind paw kicked up, toe beans showing
    c.thick_line(884, 700, 946, 612, 52, CAT)
    c.ellipse(956, 596, 44, 52, CAT)
    c.ellipse(956, 606, 22, 26, (244, 150, 160))
    for dx, dy in ((-30, -34), (-10, -44), (12, -44), (30, -32)):
        c.circle(956 + dx, 596 + dy, 10, (244, 150, 160))
    # head sunk into the pillow
    c.circle(586, 700, 104, CAT)
    # ears: one up, one flopped flat
    c.polygon([(516, 632), (500, 540), (584, 596)], CAT)
    c.polygon([(526, 616), (518, 566), (566, 596)], (244, 150, 160))
    c.polygon([(640, 612), (724, 566), (688, 650)], CAT)
    c.polygon([(648, 612), (700, 584), (680, 632)], (244, 150, 160))
    # forehead stripes
    for x in (552, 586, 620):
        c.thick_line(x, 606, x, 640, 11, CAT_DARK)
    # muzzle, blissful closed eyes, tiny smile
    c.ellipse(586, 744, 58, 40, CAT_LIGHT)
    c.polygon([(572, 722), (600, 722), (586, 740)], (226, 110, 130))
    c.ring(586, 738, 26, 7, INK, a0=0.25, a1=1.35)
    c.ring(586, 738, 26, 7, INK, a0=1.8, a1=2.9)
    c.ring(528, 688, 26, 9, INK, a0=0.15, a1=2.2)
    c.ring(646, 688, 26, 9, INK, a0=0.9, a1=3.0)
    # whiskers drooping
    for dy in (-8, 8, 24):
        c.thick_line(528, 736 + dy, 446, 724 + dy * 2, 5, CREAM)
        c.thick_line(646, 736 + dy, 728, 724 + dy * 2, 5, CREAM)
    # front paw draped over one ear: not listening
    c.thick_line(640, 780, 566, 640, 54, CAT)
    c.ellipse(556, 626, 40, 34, CAT_LIGHT)
    for dx in (-18, 0, 18):
        c.thick_line(556 + dx, 606, 556 + dx, 626, 6, CAT_DARK)
    # sleep bubbles rising, unbothered
    for x, y, r in ((548, 548, 15), (596, 478, 22), (652, 392, 32)):
        c.ring(x, y, r, 7, (200, 230, 245))
        c.circle(x - r // 3, y - r // 3, max(4, r // 5), WHITE)


def draw_clock(c):
    cx, cy = 268, 552
    # shadow
    c.ellipse(cx + 10, 902, 170, 32, FLOOR_DARK)
    # legs straining: one planted, one slipping forward
    c.thick_line(cx - 74, cy + 146, cx - 112, 884, 28, CLOCK_DARK)
    c.ellipse(cx - 124, 892, 50, 19, INK)
    c.thick_line(cx + 74, cy + 146, cx + 172, 862, 28, CLOCK_DARK)
    c.ellipse(cx + 196, 856, 54, 19, INK)
    # banana peel under the slipping foot
    c.polygon([(428, 884), (486, 840), (496, 888)], (250, 214, 70))
    c.polygon([(428, 884), (392, 848), (462, 892)], (250, 214, 70))
    c.polygon([(428, 884), (532, 876), (476, 900)], (236, 192, 52))
    # bells + hammer, mid-ring
    c.thick_line(cx - 84, cy - 132, cx - 130, cy - 198, 18, BRASS_DARK)
    c.thick_line(cx + 84, cy - 132, cx + 130, cy - 198, 18, BRASS_DARK)
    c.ellipse(cx - 146, cy - 208, 68, 47, BRASS)
    c.ellipse(cx + 146, cy - 208, 68, 47, BRASS)
    c.ellipse(cx - 166, cy - 224, 30, 17, (255, 224, 140))
    c.ellipse(cx + 126, cy - 224, 30, 17, (255, 224, 140))
    c.thick_line(cx, cy - 156, cx + 38, cy - 226, 13, INK)
    c.circle(cx + 45, cy - 233, 21, CLOCK_RED)
    # motion arcs around the bells
    c.ring(cx - 146, cy - 208, 92, 10, SOUND, a0=2.6, a1=4.2)
    c.ring(cx + 146, cy - 208, 92, 10, SOUND, a0=-1.1, a1=0.5)
    # body + face
    c.circle(cx, cy, 172, CLOCK_RED)
    c.ring(cx, cy, 165, 13, CLOCK_DARK)
    c.circle(cx, cy, 144, CREAM)
    # tick marks only -- no numerals, no text
    for i in range(12):
        a = i * math.pi / 6
        r0 = 114 if i % 3 == 0 else 124
        c.thick_line(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                     cx + 135 * math.cos(a), cy + 135 * math.sin(a),
                     9 if i % 3 == 0 else 6, INK)
    # hands: nearly seven, and furious about it
    c.thick_line(cx, cy, cx - 56, cy + 66, 18, INK)
    c.thick_line(cx, cy, cx + 100, cy - 26, 13, INK)
    c.circle(cx, cy, 14, CLOCK_RED)
    # bulging eyes above the hands
    for dx in (-54, 54):
        c.ellipse(cx + dx, cy - 72, 30, 37, WHITE)
        c.circle(cx + dx + 11, cy - 66, 12, INK)
        c.circle(cx + dx + 15, cy - 72, 5, WHITE)
    # raised desperate brows
    c.thick_line(cx - 84, cy - 122, cx - 30, cy - 106, 11, INK)
    c.thick_line(cx + 84, cy - 122, cx + 30, cy - 106, 11, INK)
    # wide shouting mouth
    c.ellipse(cx + 26, cy + 84, 46, 35, (120, 34, 44))
    c.ellipse(cx + 26, cy + 101, 30, 17, (226, 110, 130))
    # sweat drops flying
    for x, y in ((cx - 188, cy - 104), (cx + 192, cy - 132),
                 (cx - 176, cy + 26), (cx + 184, cy - 34)):
        c.polygon([(x, y - 30), (x - 16, y + 14), (x + 16, y + 14)], SWEAT)
        c.circle(x, y + 12, 16, SWEAT)
    # arm with megaphone aimed over the cat's head
    c.thick_line(cx + 146, cy + 52, cx + 218, cy - 6, 28, CLOCK_DARK)
    c.polygon([(cx + 208, cy - 52), (cx + 312, cy - 108),
               (cx + 312, cy + 34), (cx + 208, cy + 18)], BRASS)
    c.ellipse(cx + 312, cy - 37, 18, 72, BRASS_DARK)
    c.ellipse(cx + 312, cy - 37, 11, 54, (150, 96, 30))
    c.thick_line(cx + 220, cy + 18, cx + 220, cy + 66, 15, INK)
    # sound waves blasting toward the cat
    for r in (56, 96, 136):
        c.ring(cx + 340, cy - 37, r, 12, SOUND, a0=-0.72, a1=0.72)
    # other arm banging a frying pan with a spoon
    c.thick_line(cx - 146, cy + 60, cx - 196, cy - 16, 28, CLOCK_DARK)
    c.circle(cx - 206, cy - 58, 54, (70, 76, 92))
    c.circle(cx - 206, cy - 58, 41, (104, 112, 132))
    c.thick_line(cx - 168, cy - 98, cx - 132, cy - 146, 13, INK)
    c.ellipse(cx - 125, cy - 158, 18, 25, BRASS)


def render():
    c = Canvas(W, H)
    draw_room(c)
    draw_cat(c)
    draw_clock(c)
    return c


def png_bytes(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main(argv):
    out_dir = argv[1] if len(argv) > 1 else "/output"
    os.makedirs(out_dir, exist_ok=True)
    # clear only the contents, never the output folder itself
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            os.remove(path)
    data = png_bytes(render())
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    os.chmod(out_path, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
