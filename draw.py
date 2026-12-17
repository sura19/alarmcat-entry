#!/usr/bin/env python3
"""Build-time artwork generator for the World's Worst Alarm Clock entry.

Draws a caption-free cartoon with Pillow at 4x supersampling, then
downscales to 1024x1024. This script runs only while building the
entry; the submitted main.ts simply copies the finished entry.png.
No text, letters, or numerals appear anywhere in the picture -- the
clock face uses tick marks only, and sleep is shown with bubbles
instead of letterforms.
"""
from PIL import Image, ImageDraw
import math

S = 4                      # supersampling factor
W = 1024 * S
OUT = 1024

INK = (74, 44, 26, 255)    # warm dark-brown outline
ORANGE = (244, 141, 44, 255)
ORANGE_D = (214, 104, 26, 255)
CREAM = (255, 238, 205, 255)
PINK = (244, 140, 160, 255)
RED = (216, 54, 48, 255)
RED_D = (168, 36, 34, 255)
TEAL = (38, 140, 150, 255)
TEAL_D = (26, 104, 114, 255)
YELLOW = (255, 205, 40, 255)
GRAY = (150, 158, 168, 255)
GRAY_D = (96, 104, 116, 255)
BLUE = (110, 190, 235, 255)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGBA", (W, W), (0, 0, 0, 255))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # -- primitives (coordinates in 1024-space) -------------------------
    def ellipse(self, cx, cy, w, h, fill, outline=INK, width=7):
        self.d.ellipse(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                       fill=fill, outline=outline,
                       width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=7):
        self.ellipse(cx, cy, 2 * r, 2 * r, fill, outline, width)

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, width=7):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(rad),
                                 fill=fill, outline=outline,
                                 width=sc(width) if outline else 1)

    def poly(self, seq, fill, outline=INK, width=7, joint="curve"):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=sc(width), joint=joint)
            for x, y in seq:
                self.circle(x, y, width / 2, outline, outline=None)

    def line(self, seq, fill, width=7, joint="curve"):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint=joint)
        for x, y in (seq[0], seq[-1]):
            self.circle(x, y, width / 2, fill, outline=None)

    def arc(self, cx, cy, w, h, start, end, fill, width=7):
        self.d.arc(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                   start=start, end=end, fill=fill, width=sc(width))

    def pieslice(self, cx, cy, w, h, start, end, fill, outline=INK, width=7):
        self.d.pieslice(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                        start=start, end=end, fill=fill, outline=outline,
                        width=sc(width) if outline else 1)

    def rot_ellipse(self, cx, cy, w, h, angle, fill, outline=INK, width=7):
        """Ellipse rotated by `angle` degrees (counter-clockwise)."""
        pad = int(sc(width) * 2 + 8)
        layer = Image.new("RGBA", (int(sc(w)) + 2 * pad, int(sc(h)) + 2 * pad),
                          (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([pad, pad, pad + sc(w), pad + sc(h)], fill=fill,
                   outline=outline, width=sc(width) if outline else 1)
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.alpha_composite(
            layer, (int(sc(cx) - layer.width / 2),
                    int(sc(cy) - layer.height / 2)))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def curve(self, p0, p1, p2, fill, width=7, steps=40):
        """Quadratic Bezier stroke."""
        seq = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            seq.append((x, y))
        self.line(seq, fill, width)


def star(c, cx, cy, r, fill=YELLOW):
    seq = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        seq.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    c.poly(seq, fill, outline=INK, width=4)


def sweat(c, cx, cy, size, flip=1):
    seq = [(cx, cy - size), (cx + flip * size * 0.62, cy + size * 0.35),
           (cx + flip * size * 0.3, cy + size * 0.85),
           (cx - flip * size * 0.3, cy + size * 0.85),
           (cx - flip * size * 0.62, cy + size * 0.35)]
    c.poly(seq, BLUE, outline=INK, width=4)
    c.circle(cx - flip * size * 0.18, cy + size * 0.3, size * 0.14,
             (255, 255, 255, 220), outline=None)


def draw_background(c):
    # warm morning wall, vertical gradient
    top, bot = (255, 226, 178), (255, 196, 150)
    for y in range(1024):
        t = y / 1023
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        c.d.line([(0, sc(y)), (W, sc(y) + S)], fill=col + (255,), width=S + 1)

    # window with sunrise, top-left (scene clipped to the pane)
    pane = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pane, "RGBA")
    pd.rounded_rectangle(box(66, 62, 302, 306), radius=sc(16),
                         fill=(168, 216, 245, 255))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        pd.line(pts([(184 + 58 * math.cos(a), 212 + 58 * math.sin(a)),
                     (184 + 78 * math.cos(a), 212 + 78 * math.sin(a))]),
                fill=YELLOW, width=sc(9))
    pd.ellipse(box(184 - 50, 212 - 50, 184 + 50, 212 + 50),
               fill=(255, 214, 64, 255), outline=INK, width=sc(6))
    pd.ellipse(box(104 - 130, 330 - 62, 104 + 130, 330 + 62),
               fill=(140, 205, 140, 255))
    pd.ellipse(box(282 - 140, 336 - 66, 282 + 140, 336 + 66),
               fill=(110, 190, 120, 255))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(66, 62, 302, 306),
                                           radius=sc(16), fill=255)
    c.img.paste(pane, (0, 0), mask)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # frame, cross bars, sill, curtains
    c.rrect(48, 44, 320, 324, 24, None, width=16)
    c.line([(184, 56), (184, 312)], (255, 250, 238), width=13)
    c.line([(60, 184), (308, 184)], (255, 250, 238), width=13)
    c.rrect(36, 316, 332, 346, 12, (255, 250, 238))
    for x0, flip in ((48, 1), (320, -1)):
        seq = [(x0, 44), (x0 + flip * 56, 44), (x0 + flip * 36, 180),
               (x0 + flip * 52, 300), (x0, 324)]
        c.poly(seq, (240, 110, 110), width=6)
        c.line([(x0 + flip * 23, 62), (x0 + flip * 18, 292)],
               (205, 80, 85, 255), width=6)

    # dream cloud above the cat: a fish, blissfully dreamed of
    for (bx, by, br) in [(330, 352, 13), (350, 298, 19), (376, 242, 26)]:
        c.circle(bx, by, br, (255, 255, 255, 235), width=5)
    for (ex, ey, ew, eh) in [(392, 150, 250, 130), (336, 168, 150, 104),
                             (450, 166, 156, 108), (392, 116, 170, 104)]:
        c.ellipse(ex, ey, ew, eh, (255, 255, 255, 255), outline=None)
    c.arc(392, 150, 252, 132, 180, 360, INK, width=6)
    c.arc(336, 170, 150, 102, 80, 235, INK, width=6)
    c.arc(450, 168, 156, 106, -55, 95, INK, width=6)
    c.arc(344, 176, 148, 96, 25, 150, INK, width=6)
    c.arc(444, 176, 148, 96, 30, 155, INK, width=6)
    # the dreamed fish
    c.ellipse(380, 152, 118, 62, BLUE)
    c.poly([(432, 152), (476, 120), (476, 184)], BLUE)
    c.circle(346, 144, 7, INK, outline=None)
    c.arc(380, 152, 60, 52, 110, 250, (70, 140, 190, 255), width=6)
    c.poly([(380, 128), (400, 104), (414, 130)], (70, 140, 190, 255), width=5)



def draw_bed(c):
    # headboard
    c.rrect(36, 420, 200, 800, 40, (150, 96, 58))
    c.rrect(58, 448, 178, 780, 30, (172, 114, 72), outline=None)
    c.circle(118, 420, 26, (150, 96, 58))
    # mattress + blanket, nearly edge to edge
    c.rrect(14, 700, 1010, 966, 40, TEAL)
    c.rrect(14, 700, 1010, 792, 40, (86, 178, 186), outline=None)
    c.line([(14, 792), (1010, 792)], TEAL_D, width=6)
    for x in range(70, 980, 118):           # blanket stitch dashes
        c.line([(x, 892), (x + 46, 892)], (255, 255, 255, 140), width=7)
    # pillow under the cat's head, big and squashy
    c.rot_ellipse(246, 656, 470, 232, 6, (255, 252, 244))
    c.rot_ellipse(246, 656, 402, 172, 6, (240, 244, 250), outline=None)
    for dx, dy in ((-168, -56), (168, -56), (-168, 62), (168, 62)):
        c.circle(246 + dx, 656 + dy, 9, (200, 212, 228, 255), outline=None)


def draw_cat(c):
    # tail curling up on the right, behind the body, tip flopped over
    c.curve((852, 752), (972, 676), (918, 462), INK, width=84)
    c.curve((852, 752), (972, 676), (918, 462), ORANGE, width=68)
    for (tx, ty) in [(946, 614), (940, 540), (920, 478)]:
        c.line([(tx - 28, ty - 14), (tx + 24, ty + 14)], ORANGE_D, width=15)
    c.rot_ellipse(908, 458, 100, 72, 32, ORANGE)   # flopped tip
    c.arc(908, 458, 60, 46, 190, 330, ORANGE_D, width=12)

    # giant sprawled body, belly up
    c.rot_ellipse(606, 668, 800, 486, -7, ORANGE)
    # body stripes along the flanks
    for (x, y, a) in [(300, 520, -30), (268, 610, -12), (910, 560, 28),
                      (928, 650, 12), (840, 470, 40)]:
        dx, dy = 34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a))
        c.line([(x - dx, y - dy), (x + dx, y + dy)], ORANGE_D, width=17)
    # cream belly
    c.rot_ellipse(628, 692, 540, 352, -7, CREAM)

    c.arc(602, 768, 54, 40, 20, 320, (232, 196, 150, 255), width=8)
    c.arc(602, 768, 26, 20, 200, 480, (232, 196, 150, 255), width=7)
    # hind legs sprawled wide, soles with toe beans toward viewer
    c.rot_ellipse(452, 852, 210, 128, 24, ORANGE)
    c.rot_ellipse(884, 838, 216, 132, -22, ORANGE)
    for (fx, fy, ang) in [(420, 862, 24), (916, 848, -22)]:
        c.rot_ellipse(fx, fy, 128, 92, ang, CREAM)
        c.ellipse(fx, fy + 12, 52, 40, PINK)
        for k in (-1, 0, 1):
            c.ellipse(fx + k * 40, fy - 30 + abs(k) * 8, 24, 30, PINK)

    # one front paw curled under the chin, utterly relaxed
    c.curve((392, 700), (330, 762), (252, 766), INK, width=88)
    c.curve((392, 700), (330, 762), (252, 766), ORANGE, width=72)
    c.rot_ellipse(226, 762, 118, 84, 8, ORANGE)
    for k in (-1, 0, 1):
        c.line([(196 + k * 30, 736), (196 + k * 30, 760)], INK, width=6)
    # other front paw draped over the belly's right edge, hanging limp
    c.curve((806, 592), (890, 636), (882, 726), INK, width=88)
    c.curve((806, 592), (890, 636), (882, 726), ORANGE, width=72)
    c.rot_ellipse(878, 754, 118, 98, -12, ORANGE)
    for k in (-1, 0, 1):
        c.line([(878 + k * 32, 720), (878 + k * 32, 748)], INK, width=6)

    # ---- head, sunk into the pillow ----
    # ears
    c.poly([(150, 478), (128, 356), (252, 412)], ORANGE)
    c.poly([(168, 452), (156, 386), (224, 418)], PINK, width=5)
    c.poly([(330, 420), (404, 330), (424, 462)], ORANGE)
    c.poly([(348, 424), (392, 372), (402, 448)], PINK, width=5)
    c.circle(272, 572, 172, ORANGE)
    # forehead stripes
    for dx in (-52, 0, 52):
        c.line([(272 + dx, 424), (272 + dx, 468)], ORANGE_D, width=15)
    # muzzle
    c.ellipse(272, 648, 216, 138, CREAM)
    # blissfully closed eyes: deep happy arcs
    c.arc(196, 566, 92, 70, 15, 165, INK, width=13)
    c.arc(348, 566, 92, 70, 15, 165, INK, width=13)
    # tiny lash flicks
    c.line([(152, 578), (132, 566)], INK, width=9)
    c.line([(392, 578), (412, 566)], INK, width=9)
    # nose + contented smile
    c.poly([(248, 616), (296, 616), (272, 644)], PINK, width=5)
    c.arc(238, 636, 76, 58, 20, 130, INK, width=10)
    c.arc(306, 636, 76, 58, 50, 160, INK, width=10)
    # whiskers
    for (x0, y0, x1, y1) in [(150, 622, 54, 598), (148, 650, 58, 658),
                             (394, 622, 490, 598), (396, 650, 486, 658)]:
        c.line([(x0, y0), (x1, y1)], (120, 84, 58, 255), width=6)
    # blush
    c.ellipse(156, 646, 64, 34, (250, 160, 150, 170), outline=None)
    c.ellipse(388, 646, 64, 34, (250, 160, 150, 170), outline=None)
    # one sleep bubble swelling at the nose (no letterforms anywhere)
    c.circle(316, 606, 17, (190, 225, 250, 130),
             outline=(120, 180, 225, 255), width=5)
    c.circle(310, 600, 5, (255, 255, 255, 235), outline=None)


def draw_paddle(c, px, py, tilt):
    """Defibrillator paddle pressed flat on the belly: wide metal plate,
    iron-style grip bar on two posts, medical cross on the grip.
    (px, py) is the plate centre; returns (grip centre, plate centre)."""
    # plate flat on the fur
    c.rot_ellipse(px, py, 138, 60, tilt, GRAY)
    c.rot_ellipse(px, py - 5, 108, 40, tilt, (202, 210, 220, 255),
                  outline=None)
    # two posts up to the grip bar
    gy = py - 64
    for dx in (-40, 40):
        c.line([(px + dx, py - 16), (px + dx, gy + 8)], TEAL_D, width=30)
        c.line([(px + dx, py - 16), (px + dx, gy + 8)], TEAL, width=19)
    # grip bar
    c.rrect(px - 66, gy - 19, px + 66, gy + 19, 19, TEAL)
    c.line([(px - 52, gy - 8), (px + 52, gy - 8)],
           (110, 200, 205, 255), width=7)
    # medical cross badge at the centre of the grip
    c.circle(px, gy, 21, (255, 255, 255, 255), width=5)
    c.rrect(px - 5, gy - 13, px + 5, gy + 13, 3, RED, outline=None)
    c.rrect(px - 13, gy - 5, px + 13, gy + 5, 3, RED, outline=None)
    # discharge button on the outer end
    bx = px + (52 if tilt < 0 else -52)
    c.circle(bx, gy, 10, YELLOW, width=4)
    return (px, gy), (px, py)


def draw_clock(c):
    cx, cy, r = 600, 356, 116          # clock body centre / radius

    # paddles first (arms and gloves go over the grips)
    grip_l, plate_l = draw_paddle(c, 448, 622, -10)
    grip_r, plate_r = draw_paddle(c, 752, 622, 10)

    # coiled cables from the grip ends up to the clock's sides
    for (gx, gy, sx, sy, bend) in [(grip_l[0] - 66, grip_l[1], cx - r + 8,
                                    cy + 30, -70),
                                   (grip_r[0] + 66, grip_r[1], cx + r - 8,
                                    cy + 30, 70)]:
        seq = []
        for i in range(41):
            t = i / 40
            x = (1 - t) ** 2 * gx + 2 * (1 - t) * t * (gx + bend) + t ** 2 * sx
            y = (1 - t) ** 2 * gy + 2 * (1 - t) * t * (gy - 130) + t ** 2 * sy
            # coil wiggle perpendicular-ish
            x += 8 * math.sin(t * math.pi * 7) * (1 if bend < 0 else -1)
            seq.append((x, y))
        c.line(seq, GRAY_D, width=12)
        c.line(seq, (170, 178, 190, 255), width=5)

    # legs braced wide on the belly between the paddles, straining
    c.line([(558, 446), (542, 566)], RED_D, width=32)
    c.line([(558, 446), (542, 566)], RED, width=20)
    c.line([(646, 446), (662, 566)], RED_D, width=32)
    c.line([(646, 446), (662, 566)], RED, width=20)
    c.rot_ellipse(536, 580, 78, 40, 10, INK)    # shoes digging in
    c.rot_ellipse(668, 580, 78, 40, -10, INK)
    c.line([(508, 568), (564, 568)], (255, 255, 255, 200), width=6)
    c.line([(640, 568), (696, 568)], (255, 255, 255, 200), width=6)

    # arms reaching down-out, throwing the whole body into the press
    c.curve((cx - r + 16, cy + 26), (452, 452), (grip_l[0] - 46, grip_l[1]),
            RED_D, width=34)
    c.curve((cx - r + 16, cy + 26), (452, 452), (grip_l[0] - 30, grip_l[1]),
            RED, width=21)
    c.curve((cx + r - 16, cy + 26), (748, 452), (grip_r[0] + 46, grip_r[1]),
            RED_D, width=34)
    c.curve((cx + r - 16, cy + 26), (748, 452), (grip_r[0] + 30, grip_r[1]),
            RED, width=21)
    # white gloves clamped over the grip bars
    for gx, gy in ((grip_l[0] - 48, grip_l[1]), (grip_r[0] + 48, grip_r[1])):
        c.rot_ellipse(gx, gy, 66, 52, 0, (255, 255, 255, 255))
        for k in (-1, 0, 1):
            c.line([(gx + k * 16, gy - 18), (gx + k * 16, gy + 10)],
                   INK, width=5)

    # bell struts, then drooping exhausted bells over them
    c.line([(cx - 70, cy - 84), (cx - 118, cy - 122)], GRAY_D, width=14)
    c.line([(cx + 70, cy - 84), (cx + 118, cy - 122)], GRAY_D, width=14)
    c.rot_ellipse(cx - 128, cy - 118, 118, 70, 42, YELLOW)
    c.rot_ellipse(cx + 128, cy - 118, 118, 70, -42, YELLOW)
    c.rot_ellipse(cx - 142, cy - 132, 52, 24, 42, (255, 236, 160, 200),
                  outline=None)
    c.rot_ellipse(cx + 142, cy - 132, 52, 24, -42, (255, 236, 160, 200),
                  outline=None)
    # bent hammer between the bells
    c.line([(cx, cy - r + 8), (cx + 18, cy - r - 36)], GRAY_D, width=12)
    c.circle(cx + 23, cy - r - 43, 18, GRAY)

    # body + face
    c.circle(cx, cy, r, RED)
    c.circle(cx, cy, r - 25, CREAM)
    c.arc(cx - 30, cy - 34, 130, 130, 130, 230, (255, 130, 120, 160), width=12)
    # tick marks only -- no numerals
    for i in range(12):
        a = math.radians(i * 30)
        long = i % 3 == 0
        r0, r1 = (r - 48) if long else (r - 40), r - 30
        c.line([(cx + r0 * math.sin(a), cy - r0 * math.cos(a)),
                (cx + r1 * math.sin(a), cy - r1 * math.cos(a))],
               INK, width=9 if long else 6)
    # hands drooping sideways like a shrug of despair
    c.line([(cx, cy + 4), (cx - 34, cy - 16)], INK, width=12)
    c.line([(cx, cy + 4), (cx + 40, cy - 10)], INK, width=10)
    c.circle(cx, cy + 4, 9, RED_D, width=4)

    # panicked eyes bulging above the hands
    for ex in (cx - 38, cx + 38):
        c.circle(ex, cy - 36, 22, (255, 255, 255, 255), width=6)
        c.circle(ex + (5 if ex < cx else -5), cy - 29, 9, INK, outline=None)
        c.circle(ex + 2, cy - 33, 3, (255, 255, 255, 255), outline=None)
    c.line([(cx - 62, cy - 70), (cx - 16, cy - 58)], INK, width=9)
    c.line([(cx + 62, cy - 70), (cx + 16, cy - 58)], INK, width=9)
    # screaming open mouth
    c.ellipse(cx, cy + 52, 56, 64, (120, 30, 34, 255))
    c.ellipse(cx, cy + 70, 34, 28, PINK, outline=None)
    c.rrect(cx - 22, cy + 24, cx + 22, cy + 39, 6, (255, 255, 255, 255),
            width=4)

    # sweat flying off, rattle motion lines
    sweat(c, cx - 168, cy - 44, 30, flip=-1)
    sweat(c, cx + 170, cy - 70, 34, flip=1)
    sweat(c, cx + 156, cy + 22, 24, flip=1)
    sweat(c, cx - 158, cy + 40, 22, flip=-1)
    for (x0, y0, x1, y1) in [(cx - 196, cy - 96, cx - 166, cy - 76),
                             (cx + 198, cy - 104, cx + 168, cy - 82),
                             (cx - 192, cy - 8, cx - 158, cy - 4),
                             (cx + 194, cy - 22, cx + 160, cy - 18)]:
        c.line([(x0, y0), (x1, y1)], INK, width=9)

    # ---- the shock: a heartbeat-pulse arc leaping between the plates ----
    pulse = [(plate_l[0] + 58, 616), (536, 616), (556, 572), (582, 664),
             (606, 600), (624, 632), (646, 616), (plate_r[0] - 58, 616)]
    c.line(pulse, (255, 150, 16, 255), width=20)
    c.line(pulse, YELLOW, width=12)
    c.line(pulse, (255, 255, 238, 255), width=5)
    # smaller arcs spitting off the plates into the fur
    for seq in [[(plate_l[0] - 40, 640), (392, 668), (420, 696)],
                [(plate_r[0] + 40, 640), (808, 668), (780, 696)],
                [(plate_l[0] - 6, 650), (452, 684), (486, 672)],
                [(plate_r[0] + 6, 650), (748, 684), (714, 672)]]:
        c.line(seq, YELLOW, width=9)
        c.line(seq, (255, 255, 238, 255), width=4)
    for sx, sy, sr in [(448, 688, 24), (752, 688, 24), (600, 712, 21),
                       (386, 596, 19), (814, 596, 19)]:
        star(c, sx, sy, sr)


def main():
    c = Canvas()
    draw_background(c)
    draw_bed(c)
    draw_cat(c)
    draw_clock(c)
    img = c.img.convert("RGB").resize((OUT, OUT), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
