#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Deterministic PIL illustration: a cheerful corgi in a tiny spacesuit floats
beside a round window over Earth, slurping instant ramen whose noodles have
escaped into zero gravity. Drawn at 2x and downscaled to 1024x1024.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2
W = H = 1024

INK = (43, 36, 64)
ORANGE = (238, 146, 58)
ORANGE_D = (201, 104, 36)
ORANGE_L = (255, 184, 96)
CREAM = (255, 243, 222)
PINK = (255, 158, 168)
SUIT = (248, 250, 252)
SUIT_SH = (203, 216, 232)
TEAL = (36, 150, 160)
RED = (224, 62, 62)
NOODLE = (255, 205, 92)
NOODLE_D = (232, 164, 52)


def s(v):
    return v * SS


def bx(b):
    return [s(x) for x in b]


def pts(p):
    return [(s(x), s(y)) for x, y in p]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), (16, 24, 54))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(bx(b), fill=fill, outline=outline, width=int(s(width)))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, b, r, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(bx(b), radius=s(r), fill=fill,
                                 outline=outline, width=int(s(width)))

    def poly(self, p, fill=None, outline=None, width=1):
        self.d.polygon(pts(p), fill=fill, outline=outline, width=int(s(width)))

    def line(self, p, fill, width=4, joint="curve"):
        self.d.line(pts(p), fill=fill, width=int(s(width)), joint=joint)

    def arc(self, b, a0, a1, fill, width=4):
        self.d.arc(bx(b), a0, a1, fill=fill, width=int(s(width)))

    def pie(self, b, a0, a1, fill):
        self.d.pieslice(bx(b), a0, a1, fill=fill)


def wavy(x0, y0, x1, y1, amp, waves, n=60, phase=0.0):
    """Points along a sine-wavy line from (x0,y0) to (x1,y1)."""
    dx, dy = x1 - x0, y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    out = []
    for i in range(n + 1):
        t = i / n
        off = amp * math.sin(phase + t * waves * 2 * math.pi) * math.sin(t * math.pi)
        out.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    return out


def spiral(cx, cy, r0, r1, turns, a0=0.0, n=70):
    out = []
    for i in range(n + 1):
        t = i / n
        a = a0 + t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        out.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.82))
    return out


def star4(c, cx, cy, r, fill):
    c.poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
            (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
            (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
            (cx - r * 0.28, cy - r * 0.28)], fill=fill)


def background(c):
    # vertical gradient cabin wall, deep navy to warm teal
    top, bot = (22, 30, 72), (24, 92, 104)
    strip = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        strip.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    c.img.paste(strip.resize((W * SS, H * SS)), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # soft warm glow behind the corgi
    glow = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(bx([40, 120, 760, 900]), fill=(255, 190, 110, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(s(60)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # wall panels + rivets
    for x in (64, 952):
        c.line([(x, 0), (x, H)], (255, 255, 255, 26), 3)
    c.line([(0, 936), (W, 936)], (255, 255, 255, 26), 3)
    for x in range(96, 1000, 128):
        c.circle(x, 968, 6, (160, 200, 215, 120))
        c.circle(x, 40, 6, (160, 200, 215, 90))
    # little cabin lights
    for cx, cy in ((110, 120), (914, 110), (120, 860)):
        c.circle(cx, cy, 26, (255, 214, 130, 60))
        c.circle(cx, cy, 12, (255, 226, 160), INK, 3)
    # floating dust / tiny stars in cabin
    rng = random.Random(26)
    for _ in range(46):
        x, y = rng.uniform(20, 1004), rng.uniform(20, 1004)
        r = rng.uniform(1.5, 3.6)
        c.circle(x, y, r, (255, 255, 255, rng.randint(50, 140)))


def window_earth(c):
    cx, cy, r_out, r_in = 694, 356, 308, 262
    # rim shadow, metal rim, inner space
    c.circle(cx + 10, cy + 16, r_out, (8, 14, 38, 120))
    c.circle(cx, cy, r_out, (148, 170, 196), INK, 7)
    c.circle(cx, cy, r_out - 22, (196, 214, 234))
    c.circle(cx, cy, r_in + 8, (90, 112, 142), INK, 5)
    # space + Earth clipped to inner circle
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    lc = Canvas.__new__(Canvas)
    lc.img = layer
    lc.d = ImageDraw.Draw(layer, "RGBA")
    lc.circle(cx, cy, r_in, (10, 18, 52))
    rng = random.Random(7)
    for _ in range(90):
        a, rr = rng.uniform(0, 6.283), r_in * math.sqrt(rng.uniform(0, 1))
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        lc.circle(x, y, rng.uniform(1.4, 3.4), (255, 255, 255, rng.randint(120, 255)))
    star4(lc, 548, 208, 16, (255, 244, 190, 235))
    star4(lc, 862, 250, 12, (255, 255, 255, 220))
    # Earth: a clear blue marble in the window
    ex, ey, er = 768, 330, 158
    lc.circle(ex, ey, er + 16, (110, 200, 255, 90))           # atmosphere glow
    lc.circle(ex, ey, er, (52, 132, 224), (150, 220, 255), 5)
    lc.circle(ex - 42, ey - 52, er - 46, (96, 178, 246, 110))  # lit side
    # rounded continent blobs
    for cx0, cy0, rr in ((700, 292, 52), (742, 268, 40), (676, 330, 36),
                         (838, 368, 48), (872, 338, 32), (812, 404, 34),
                         (736, 428, 42), (776, 406, 30)):
        lc.circle(cx0, cy0, rr, (82, 202, 128))
    for cx0, cy0, rr in ((692, 282, 30), (830, 356, 28), (728, 418, 24)):
        lc.circle(cx0, cy0, rr, (120, 224, 152))
    # small polar cap hugging the limb
    cap = [(ex + er * 0.92 * math.cos(a), ey + er * 0.92 * math.sin(a))
           for a in [math.radians(t) for t in range(232, 309, 6)]]
    lc.poly(cap + [(ex + 58, ey - er + 52), (ex - 58, ey - er + 52)], fill=(245, 252, 255, 235))
    # puffy clouds: clusters of circles, not saucers
    for cx0, cy0, sc_ in ((716, 318, 1.0), (822, 300, 0.8), (756, 448, 0.9), (668, 400, 0.7)):
        for dx, dy, rr in ((-34, 4, 20), (-12, -8, 26), (14, -6, 24), (36, 5, 18), (2, 8, 22)):
            lc.circle(cx0 + dx * sc_, cy0 + dy * sc_, rr * sc_, (255, 255, 255, 215))
    # crescent shading on the night limb
    lc.arc([ex - er + 10, ey - er + 10, ex + er - 10, ey + er - 10], -58, 62,
           (18, 46, 120, 130), 34)
    mask = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(mask).ellipse(bx([cx - r_in, cy - r_in, cx + r_in, cy + r_in]), fill=255)
    c.img.paste(Image.composite(layer, Image.new("RGBA", layer.size, (0, 0, 0, 0)), mask),
                (0, 0), Image.composite(layer, Image.new("RGBA", layer.size, (0, 0, 0, 0)), mask))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # glass sheen + rim bolts
    c.arc([cx - r_in + 26, cy - r_in + 26, cx + r_in - 26, cy + r_in - 26],
          118, 196, (255, 255, 255, 120), 16)
    for i in range(12):
        a = i * math.pi / 6 + 0.26
        x, y = cx + (r_out - 11) * math.cos(a), cy + (r_out - 11) * math.sin(a)
        c.circle(x, y, 9, (226, 238, 250), INK, 3)
        c.circle(x - 3, y - 3, 3, (255, 255, 255))


def corgi(c):
    # --- backpack + hose (behind body) ---
    c.rrect([168, 520, 300, 790], 42, (196, 214, 234), INK, 7)
    c.rrect([192, 556, 276, 660], 20, TEAL, INK, 5)
    c.circle(234, 700, 26, (255, 214, 92), INK, 5)
    c.circle(234, 700, 11, RED)
    c.line(wavy(268, 545, 330, 470, 26, 1.2), (120, 150, 180), 26)
    c.line(wavy(268, 545, 330, 470, 26, 1.2), (196, 220, 240), 13)

    # --- tail nub + splayed legs / boots ---
    c.ellipse([216, 726, 292, 796], ORANGE, INK, 7)
    c.ellipse([232, 742, 276, 786], CREAM)
    for (x0, y0, x1, y1, bx0) in ((330, 760, 268, 884, 196), (500, 766, 566, 888, 500)):
        c.line([(x0, y0), (x1, y1)], SUIT, 86)
        c.line([(x0, y0), (x1, y1)], INK, 94) if False else None
        c.ellipse([bx0, 848, bx0 + 150, 938], (255, 138, 66), INK, 7)   # boot
        c.ellipse([bx0 + 18, 862, bx0 + 132, 908], (255, 172, 96))
        c.rrect([bx0 + 6, 912, bx0 + 144, 940], 13, (90, 104, 132), INK, 5)  # sole
    # leg outlines redrawn as cuffs
    c.arc([222, 792, 356, 900], 20, 200, INK, 6)
    c.arc([492, 796, 626, 904], -20, 160, INK, 6)

    # --- suit body ---
    c.ellipse([258, 506, 584, 842], SUIT, INK, 8)
    c.ellipse([300, 540, 560, 820], (255, 255, 255))
    c.ellipse([330, 640, 540, 828], SUIT_SH + (70,))                    # belly shade
    c.arc([282, 528, 560, 800], 300, 60, (255, 138, 66), 20)            # orange stripe
    # collar ring
    c.ellipse([300, 492, 548, 586], (255, 138, 66), INK, 7)
    c.ellipse([326, 508, 522, 568], (255, 172, 96))
    # chest control panel
    c.rrect([368, 636, 496, 748], 22, (52, 72, 110), INK, 6)
    c.rrect([386, 654, 478, 692], 10, (140, 235, 220))
    c.line([(394, 680), (420, 664), (444, 676), (468, 660)], (20, 120, 110), 5)
    for i, col in enumerate((RED, (255, 205, 72), (96, 220, 140))):
        c.circle(402 + i * 34, 720, 12, col, INK, 4)
    # mission patch: paw planet
    c.circle(516, 618, 34, (66, 92, 190), (255, 214, 92), 6)
    c.ellipse([500, 612, 532, 638], CREAM)
    for dx, dy in ((-16, -12), (0, -18), (16, -12)):
        c.circle(516 + dx, 618 + dy, 7, CREAM)
    c.arc([478, 596, 554, 644], 200, 340, (255, 214, 92), 6)

    # --- left arm waving up (zero-G drift) ---
    c.line([(300, 600), (196, 512)], INK, 96)
    c.line([(300, 600), (196, 512)], SUIT, 82)
    c.line([(252, 556), (226, 534)], (255, 138, 66), 84)
    c.circle(182, 492, 52, ORANGE, INK, 7)                              # paw
    for dx, dy in ((-30, -34), (2, -46), (32, -30)):
        c.circle(182 + dx, 492 + dy, 20, ORANGE, INK, 6)
    c.ellipse([156, 478, 208, 524], CREAM)                              # pad
    for dx, dy in ((-26, -22), (0, -30), (26, -22)):
        c.circle(182 + dx, 492 + dy, 9, PINK)

    # --- ears ---
    c.poly([(268, 330), (282, 142), (392, 252)], ORANGE, INK, 8)
    c.poly([(548, 330), (532, 142), (424, 252)], ORANGE, INK, 8)
    c.poly([(300, 296), (308, 196), (362, 256)], PINK)
    c.poly([(516, 296), (506, 196), (454, 256)], PINK)
    c.poly([(312, 268), (316, 222), (344, 254)], (255, 196, 200))

    # --- head ---
    c.ellipse([228, 228, 588, 560], ORANGE, INK, 8)
    c.ellipse([252, 248, 470, 430], ORANGE_L + (110,))                  # forehead light
    # white blaze + muzzle
    c.poly([(372, 246), (444, 246), (452, 420), (364, 420)], CREAM)
    c.ellipse([300, 392, 516, 552], CREAM)
    c.ellipse([330, 420, 486, 540], (255, 250, 238))
    # cheek fluff
    for cx, cy in ((248, 452), (568, 452)):
        c.circle(cx, cy, 44, ORANGE, INK, 6)
        c.circle(cx, cy + 8, 30, ORANGE_L)
    # blush
    c.ellipse([272, 428, 338, 466], PINK + (170,))
    c.ellipse([478, 428, 544, 466], PINK + (170,))
    # happy raised brows
    c.arc([300, 316, 378, 372], 200, 330, ORANGE_D, 9)
    c.arc([438, 316, 516, 372], 210, 340, ORANGE_D, 9)
    # big shiny eyes, glancing down-right at the noodles
    for cx in (342, 474):
        c.ellipse([cx - 34, 352, cx + 34, 428], (40, 30, 44))
        c.circle(cx + 8, 382, 15, (255, 255, 255))
        c.circle(cx - 12, 406, 7, (255, 255, 255, 220))
        c.arc([cx - 38, 346, cx + 38, 420], 190, 345, INK, 8)
    # nose
    c.ellipse([374, 428, 442, 480], (52, 38, 52))
    c.ellipse([388, 436, 420, 456], (255, 255, 255, 150))
    # open slurping mouth + tongue
    c.ellipse([362, 478, 462, 552], (122, 42, 52), INK, 6)
    c.ellipse([382, 512, 448, 556], (255, 120, 140))
    c.line([(415, 522), (415, 546)], (224, 84, 106), 5)
    c.ellipse([378, 482, 404, 506], (255, 255, 255))                    # tooth

    # --- helmet bubble over head ---
    glass = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    gd.ellipse(bx([196, 104, 620, 576]), fill=(170, 224, 255, 42),
               outline=(235, 250, 255, 235), width=int(s(9)))
    gd.arc(bx([232, 138, 520, 430]), 130, 215, fill=(255, 255, 255, 200), width=int(s(20)))
    gd.arc(bx([470, 420, 596, 548]), -40, 45, fill=(255, 255, 255, 110), width=int(s(12)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), glass).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # helmet side lamp + mic
    c.circle(612, 330, 20, (255, 214, 92), INK, 5)
    c.circle(612, 330, 9, (255, 246, 200))
    c.line(wavy(596, 430, 500, 500, 14, 0.8), INK, 9)
    c.circle(496, 502, 13, INK)


def ramen(c):
    # --- right arm reaching to chopsticks (drawn before cup) ---
    c.line([(540, 622), (648, 566)], INK, 92)
    c.line([(540, 622), (648, 566)], SUIT, 78)
    c.line([(596, 594), (620, 582)], (255, 138, 66), 80)

    # lifted noodle bundle: from cup up, strand travelling to the mouth
    for i, (off, col, wd) in enumerate(((-16, NOODLE_D, 13), (0, NOODLE, 15),
                                        (16, NOODLE_D, 12), (30, NOODLE, 11))):
        c.line(wavy(716 + off, 618, 700 + off, 452, 20, 2.2, phase=i), col, wd)
    # the heroic slurp strand into the mouth
    for off, col, wd in ((-7, NOODLE_D, 11), (5, NOODLE, 13)):
        c.line(wavy(694, 458 + off, 438, 506 + off, 30, 2.6), col, wd)
    # escaping zero-G noodle spirals
    c.line(spiral(842, 452, 8, 52, 1.7, 0.4), NOODLE, 12)
    c.line(spiral(842, 452, 8, 52, 1.7, 0.4), NOODLE_D, 5)
    c.line(spiral(884, 636, 6, 34, 1.5, 2.2), NOODLE, 11)
    c.line(wavy(806, 560, 896, 640, 26, 1.8), NOODLE, 12)

    for i, x0 in enumerate((736, 752, 722)):
        c.line(wavy(x0, 452 + i * 16, x0 - 26, 622, 24, 2.0, phase=i * 1.7),
               NOODLE if i % 2 else NOODLE_D, 12)
    # --- instant ramen cup ---
    c.poly([(596, 648), (848, 648), (812, 856), (632, 856)], RED, INK, 8)
    c.poly([(596, 648), (676, 648), (664, 856), (632, 856)], (244, 96, 84))
    c.poly([(596, 730), (842, 730), (830, 800), (610, 800)], CREAM)
    # paw logo on cup band
    c.ellipse([700, 752, 744, 788], RED)
    for dx, dy in ((-22, -14), (0, -20), (22, -14)):
        c.circle(722 + dx, 766 + dy, 10, RED)
    c.rrect([636, 826, 808, 862], 14, (176, 40, 48), INK, 5)
    # broth surface + noodle mound
    c.ellipse([588, 600, 856, 692], (255, 176, 84), INK, 8)
    c.ellipse([612, 612, 832, 680], (255, 198, 112))
    for cx, cy, r in ((668, 642, 44), (730, 630, 50), (786, 646, 40)):
        c.line(spiral(cx, cy, 5, r * 0.62, 1.6, cx), NOODLE, 13)
        c.line(spiral(cx, cy, 5, r * 0.62, 1.6, cx), NOODLE_D, 5)
    # halved egg
    c.ellipse([626, 606, 700, 662], (255, 252, 244), INK, 5)
    c.circle(663, 634, 19, (255, 166, 40), (232, 128, 24), 4)
    c.circle(656, 627, 6, (255, 214, 130))
    # narutomaki swirl
    c.circle(792, 626, 27, (255, 252, 248), INK, 5)
    c.line(spiral(792, 626, 3, 17, 1.4), PINK, 8)
    # green onions
    rng = random.Random(3)
    for _ in range(14):
        x, y = rng.uniform(630, 820), rng.uniform(618, 668)
        c.circle(x, y, 7, (84, 196, 110), (44, 140, 74), 3)
    # peeled lid flapping in zero-G
    c.poly([(600, 622), (516, 574), (548, 540), (584, 562), (618, 530),
            (646, 576), (668, 606)], (206, 218, 232), INK, 6)
    c.poly([(600, 622), (560, 580), (618, 560), (646, 590)], (240, 246, 252))
    c.line([(548, 540), (600, 622)], (150, 168, 190), 5)
    c.line([(618, 530), (612, 600)], (150, 168, 190), 5)

    # --- chopsticks in paw, pinching the bundle ---
    c.line([(652, 560), (742, 448)], (146, 92, 48), 17)
    c.line([(652, 560), (742, 448)], (196, 132, 72), 9)
    c.line([(664, 586), (756, 486)], (146, 92, 48), 17)
    c.line([(664, 586), (756, 486)], (196, 132, 72), 9)
    c.circle(656, 572, 48, ORANGE, INK, 7)                              # paw gripping
    for dx, dy in ((-28, -26), (4, -38), (32, -20)):
        c.circle(656 + dx, 572 + dy, 19, ORANGE, INK, 6)
    c.ellipse([632, 560, 682, 600], CREAM)

    # floating broth droplets, pea, shrimp, chili
    for x, y, r in ((884, 724, 17), (548, 742, 13), (902, 560, 11),
                    (520, 300, 12), (880, 838, 14), (452, 884, 11)):
        c.circle(x, y, r, (255, 186, 92, 225), (232, 150, 60), 4)
        c.circle(x - r * 0.35, y - r * 0.35, r * 0.32, (255, 255, 255, 235))
    c.circle(566, 772, 16, (96, 210, 110), (44, 140, 74), 4)            # pea
    c.circle(560, 766, 5, (210, 255, 210))
    c.arc([820, 760, 896, 836], 300, 130, (255, 140, 120), 26)          # shrimp curl
    c.arc([820, 760, 896, 836], 300, 130, (255, 196, 170), 12)
    c.line(wavy(150, 640, 210, 700, 16, 1.4), RED, 15)                  # chili
    c.line([(150, 640), (138, 622)], (64, 160, 84), 9)


def foreground(c):
    # tether cord looping away
    c.line(wavy(300, 800, 96, 934, 44, 1.6), (255, 214, 92), 10)
    c.line(wavy(300, 800, 96, 934, 44, 1.6), (255, 240, 190), 4)
    # sparkles + motion arcs
    for x, y, r in ((128, 330, 20), (930, 884, 22), (872, 150, 16), (96, 520, 14)):
        star4(c, x, y, r, (255, 240, 180, 235))
    c.arc([150, 250, 330, 430], 120, 210, (255, 255, 255, 90), 8)
    c.arc([600, 820, 800, 960], 200, 300, (255, 255, 255, 80), 8)
    # vignette
    vig = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(bx([-260, -260, W + 260, H + 260]), outline=(6, 8, 30, 150), width=int(s(180)))
    vig = vig.filter(ImageFilter.GaussianBlur(s(70)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), vig).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def main():
    c = Canvas()
    background(c)
    window_earth(c)
    corgi(c)
    ramen(c)
    foreground(c)
    out_img = c.img.resize((W, H), Image.LANCZOS)
    if os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    out_img.save(path, "PNG", optimize=True)
    print(path, out_img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
