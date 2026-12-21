#!/usr/bin/env python3
"""Caught Red-Handed: a guilty cat, a tipped mug, and a snitching kitten.

Draws one original 1024x1024 PNG with Pillow shapes at 2x, then downscales.
The gag in one frame: a sign says WASN'T ME, while the cat's raised paw is
still dripping coffee, brown pawprints lead from the mug straight to the cat,
and a tiny kitten at the edge points at the culprit.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = H = 1024
INK = (62, 38, 28)
WALL = (168, 216, 208)
WALL_D = (140, 196, 188)
COUNTER = (196, 138, 88)
COUNTER_D = (164, 108, 64)
ORANGE = (244, 150, 62)
ORANGE_D = (205, 108, 38)
CREAM = (255, 238, 205)
COFFEE = (94, 52, 28)
COFFEE_L = (140, 86, 46)
RED = (214, 64, 64)
RED_D = (168, 42, 46)
GREY = (150, 158, 170)
GREY_D = (108, 116, 130)
PINK = (250, 160, 170)


def sc(box):
    return [v * S for v in box]


class Pen:
    def __init__(self, draw):
        self.d = draw

    def ell(self, box, fill, outline=INK, width=7):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)

    def circ(self, cx, cy, r, fill, outline=INK, width=7):
        self.ell([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def poly(self, pts, fill, outline=INK, width=7):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=width * S, joint="curve")

    def line(self, pts, fill=INK, width=7):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=width * S, joint="curve")

    def arc(self, box, a0, a1, fill=INK, width=7):
        self.d.arc(sc(box), a0, a1, fill=fill, width=width * S)

    def rrect(self, box, rad, fill, outline=INK, width=7):
        self.d.rounded_rectangle(sc(box), radius=rad * S, fill=fill,
                                 outline=outline, width=width * S)


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size * S)
    return ImageFont.load_default()


def pawprint(p, cx, cy, size, angle, colour=COFFEE):
    """One coffee pawprint: a pad plus four toes, rotated by angle degrees."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def rot(dx, dy):
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca

    px, py = rot(0, size * 0.25)
    p.ell([px - size * 0.55, py - size * 0.42, px + size * 0.55, py + size * 0.42],
          colour, outline=None, width=1)
    for dx, dy in [(-0.62, -0.42), (-0.22, -0.66), (0.22, -0.66), (0.62, -0.42)]:
        tx, ty = rot(dx * size, dy * size)
        r = size * 0.24
        p.ell([tx - r, ty - r * 1.25, tx + r, ty + r * 1.25], colour,
              outline=None, width=1)


def background(p, img):
    d = p.d
    d.rectangle([0, 0, W * S, H * S], fill=WALL)
    # wall tiles
    for x in range(0, W + 1, 128):
        p.line([(x, 0), (x, 660)], WALL_D, 3)
    for y in range(0, 661, 110):
        p.line([(0, y), (W, y)], WALL_D, 3)
    # window with morning light, top right
    p.rrect([742, 56, 968, 300], 18, (255, 246, 200), INK, 8)
    p.line([(855, 56), (855, 300)], INK, 6)
    p.line([(742, 178), (968, 178)], INK, 6)
    p.circ(922, 108, 30, (255, 205, 66), outline=None, width=1)
    # hanging pan, top left
    p.line([(96, 0), (96, 74)], INK, 8)
    p.circ(96, 140, 66, (90, 100, 112), INK, 8)
    p.circ(96, 140, 46, (120, 132, 146), outline=None, width=1)
    # shelf with jars
    p.rrect([238, 150, 560, 172], 8, COUNTER_D, INK, 6)
    for x, col, hgt in [(262, RED, 74), (336, (90, 160, 200), 92),
                        (420, (240, 190, 70), 66), (486, (120, 190, 120), 84)]:
        p.rrect([x, 150 - hgt, x + 54, 150], 10, col, INK, 6)
        p.rrect([x + 6, 150 - hgt - 14, x + 48, 150 - hgt + 4], 6, CREAM, INK, 5)
    # counter
    d.rectangle(sc([0, 660, W, H]), fill=COUNTER)
    p.line([(0, 660), (W, 660)], INK, 9)
    for y in (742, 838, 934):
        p.line([(0, y), (W, y)], COUNTER_D, 5)
    for x in range(60, W, 210):
        p.line([(x, 668), (x - 26, 1016)], COUNTER_D, 4)
    # checkered cloth under the crime scene
    for i in range(9):
        for j in range(3):
            if (i + j) % 2 == 0:
                d.rectangle(sc([300 + i * 78, 856 + j * 52,
                                300 + (i + 1) * 78, 856 + (j + 1) * 52]),
                            fill=(250, 240, 220))
    p.rrect([300, 856, 1002, 1012], 10, None, (214, 120, 100), 6)


def spill(p):
    """Coffee puddle spreading from the mug, with drips and splashes."""
    p.ell([560, 838, 1006, 986], COFFEE, outline=None, width=1)
    p.ell([612, 856, 958, 962], COFFEE_L, outline=None, width=1)
    p.ell([700, 878, 900, 940], COFFEE, outline=None, width=1)
    # a drip running toward the viewer
    p.poly([(742, 962), (786, 962), (778, 1018), (750, 1018)], COFFEE,
           outline=None)
    p.circ(764, 1014, 17, COFFEE, outline=None, width=1)
    for cx, cy, r in [(566, 876, 13), (540, 916, 9), (986, 852, 11),
                      (1002, 910, 8), (640, 986, 10)]:
        p.circ(cx, cy, r, COFFEE, outline=None, width=1)
    # glossy highlights
    p.arc([650, 866, 830, 946], 195, 320, (255, 226, 190), 8)
    p.arc([820, 896, 950, 956], 200, 310, (255, 226, 190), 6)


def mug(img):
    """Red mug knocked on its side, mouth toward the spill, drawn rotated."""
    layer = Image.new("RGBA", (560 * S, 460 * S), (0, 0, 0, 0))
    q = Pen(ImageDraw.Draw(layer))
    # handle (behind body, sticking up)
    q.arc([150, 26, 330, 196], 180, 360, RED_D, 30)
    q.arc([150, 26, 330, 196], 180, 360, INK, 4)
    # body: a lying cylinder, base at left, open mouth at right
    q.rrect([96, 120, 420, 330], 34, RED, INK, 9)
    q.ell([52, 120, 150, 330], RED_D, INK, 9)          # base disc
    q.ell([368, 112, 472, 338], (255, 244, 226), INK, 9)  # mouth rim
    q.ell([388, 132, 452, 318], COFFEE, outline=None, width=1)  # coffee inside
    q.arc([392, 150, 448, 300], 110, 250, COFFEE_L, 10)
    # white paw emblem on the side
    pawprint(q, 238, 228, 52, -12, colour=(255, 244, 226))
    # crack from the fall
    q.line([(330, 132), (306, 176), (336, 208), (312, 252)], INK, 5)
    # coffee dribbling over the lip
    q.poly([(430, 300), (462, 306), (452, 392), (428, 392)], COFFEE, outline=None)
    q.circ(442, 396, 15, COFFEE, outline=None, width=1)
    layer = layer.rotate(14, resample=Image.BICUBIC, expand=True)
    img.paste(layer, (462 * S, 570 * S), layer)


def steam(p):
    for x, phase in [(872, 0), (922, 26)]:
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((x + 26 * math.sin(t * 5.2 + phase), 712 - t * 150))
        p.line(pts, (255, 255, 255), 11)
        p.line(pts, (205, 228, 224), 5)


def snitch_kitten(p):
    """Tiny grey kitten at the left edge, pointing straight at the culprit."""
    cx, cy = 128, 806
    # tail up, alarmed
    pts = [(cx - 66, cy + 84), (cx - 104, cy + 20), (cx - 92, cy - 66),
           (cx - 58, cy - 104)]
    p.line(pts, GREY_D, 30)
    p.line(pts, GREY, 20)
    p.ell([cx - 78, cy - 6, cx + 78, cy + 132], GREY, INK, 8)      # body
    p.ell([cx - 40, cy + 44, cx + 40, cy + 126], (232, 236, 242), outline=None, width=1)
    # pointing arm toward the big cat
    p.line([(cx + 56, cy + 40), (cx + 150, cy - 6)], GREY_D, 34)
    p.line([(cx + 56, cy + 40), (cx + 150, cy - 6)], GREY, 24)
    p.circ(cx + 158, cy - 10, 21, GREY, INK, 7)
    p.line([(cx + 172, cy - 14), (cx + 204, cy - 20)], GREY, 15)    # finger
    # head
    p.poly([(cx - 62, cy - 52), (cx - 84, cy - 128), (cx - 14, cy - 92)], GREY, INK, 8)
    p.poly([(cx + 62, cy - 52), (cx + 84, cy - 128), (cx + 14, cy - 92)], GREY, INK, 8)
    p.poly([(cx - 58, cy - 68), (cx - 70, cy - 112), (cx - 26, cy - 86)], PINK, outline=None)
    p.poly([(cx + 58, cy - 68), (cx + 70, cy - 112), (cx + 26, cy - 86)], PINK, outline=None)
    p.circ(cx, cy - 34, 74, GREY, INK, 8)
    for dx in (-26, 0, 26):  # forehead stripes
        p.line([(cx + dx, cy - 104), (cx + dx, cy - 80)], GREY_D, 8)
    # shocked eyes staring at the culprit, mouth a small O
    for dx in (-30, 30):
        p.ell([cx + dx - 19, cy - 66, cx + dx + 19, cy - 22], (255, 255, 255), INK, 6)
        p.circ(cx + dx + 8, cy - 44, 8, INK, outline=None, width=1)
    p.ell([cx - 11, cy - 12, cx + 11, cy + 14], (120, 50, 50), INK, 5)
    p.poly([(cx - 8, cy - 22), (cx + 8, cy - 22), (cx, cy - 12)], PINK, outline=None)
    # feet
    p.ell([cx - 74, cy + 116, cx - 6, cy + 146], GREY, INK, 7)
    p.ell([cx + 8, cy + 116, cx + 76, cy + 146], GREY, INK, 7)


def guilty_cat(p, img):
    cx = 448
    # tail curled round the side, tip dipped in coffee
    pts = [(cx + 168, 884), (cx + 262, 900), (cx + 292, 820), (cx + 250, 758)]
    p.line(pts, ORANGE_D, 52)
    p.line(pts, ORANGE, 40)
    for t in (0.35, 0.62):
        x = pts[1][0] + (pts[2][0] - pts[1][0]) * t
        y = pts[1][1] + (pts[2][1] - pts[1][1]) * t
        p.line([(x - 18, y + 14), (x + 18, y - 14)], ORANGE_D, 12)
    p.circ(cx + 248, 752, 27, COFFEE, outline=None, width=1)  # coffee-dipped tip
    # sitting body
    p.ell([cx - 196, 560, cx + 196, 952], ORANGE, INK, 9)
    p.ell([cx - 108, 660, cx + 108, 938], CREAM, outline=None, width=1)
    for dy in (620, 676, 732):  # flank stripes
        p.line([(cx - 188, dy), (cx - 138, dy + 16)], ORANGE_D, 13)
        p.line([(cx + 188, dy), (cx + 138, dy + 16)], ORANGE_D, 13)
    # haunches and front feet
    p.ell([cx - 228, 820, cx - 84, 956], ORANGE, INK, 9)
    p.ell([cx + 84, 820, cx + 228, 956], ORANGE, INK, 9)
    for fx in (cx - 128, cx + 128):
        p.ell([fx - 62, 916, fx + 62, 972], CREAM, INK, 8)
        for dx in (-24, 0, 24):
            p.line([(fx + dx, 934), (fx + dx, 958)], INK, 5)
    # left foreleg planted stiffly, doing innocence
    p.line([(cx - 118, 700), (cx - 128, 916)], ORANGE_D, 62)
    p.line([(cx - 118, 700), (cx - 128, 916)], ORANGE, 50)
    p.ell([cx - 172, 900, cx - 84, 952], CREAM, INK, 8)
    # right foreleg frozen mid-air, paw still dripping coffee
    p.line([(cx + 128, 690), (cx + 238, 614)], ORANGE_D, 62)
    p.line([(cx + 128, 690), (cx + 238, 614)], ORANGE, 50)
    p.circ(cx + 256, 604, 46, CREAM, INK, 8)
    for dx, dy in [(-26, -22), (0, -34), (26, -22)]:
        p.circ(cx + 256 + dx, 604 + dy, 13, PINK, INK, 5)
    p.ell([cx + 232, 596, cx + 282, 636], PINK, INK, 5)
    pawprint(p, cx + 254, 602, 34, 18, colour=COFFEE)  # coffee on the paw
    for dx, dy, r in [(cx + 238, 676, 10), (cx + 264, 716, 8), (cx + 250, 762, 7)]:
        p.poly([(dx - r, dy), (dx + r, dy), (dx, dy - r * 2.2)], COFFEE, outline=None)
        p.circ(dx, dy, r, COFFEE, outline=None, width=1)
    # ears flattened sideways in guilt
    p.poly([(cx - 120, 322), (cx - 268, 300), (cx - 196, 414)], ORANGE, INK, 9)
    p.poly([(cx + 120, 322), (cx + 268, 300), (cx + 196, 414)], ORANGE, INK, 9)
    p.poly([(cx - 138, 340), (cx - 232, 326), (cx - 188, 396)], PINK, outline=None)
    p.poly([(cx + 138, 340), (cx + 232, 326), (cx + 188, 396)], PINK, outline=None)
    # big head
    p.ell([cx - 204, 262, cx + 204, 648], ORANGE, INK, 10)
    for dx in (-64, 0, 64):  # forehead stripes
        p.line([(cx + dx, 282), (cx + dx, 330)], ORANGE_D, 15)
    p.ell([cx - 128, 470, cx + 128, 640], CREAM, outline=None, width=1)  # muzzle
    # guilty brows: raised, slanted up toward the middle
    p.line([(cx - 150, 386), (cx - 52, 352)], INK, 14)
    p.line([(cx + 150, 386), (cx + 52, 352)], INK, 14)
    # huge eyes, pupils slid far away from the mug (to the left)
    for dx in (-96, 96):
        p.ell([cx + dx - 62, 388, cx + dx + 62, 522], (255, 255, 255), INK, 8)
        p.circ(cx + dx - 34, 446, 27, (70, 130, 80), INK, 6)
        p.circ(cx + dx - 38, 446, 14, INK, outline=None, width=1)
        p.circ(cx + dx - 46, 434, 7, (255, 255, 255), outline=None, width=1)
        p.arc([cx + dx - 62, 388, cx + dx + 62, 522], 180, 360, INK, 8)
    # sweat drops flying off
    for dx, dy in [(-238, 420), (238, 404), (-222, 500)]:
        p.poly([(cx + dx - 13, dy), (cx + dx + 13, dy), (cx + dx, dy - 40)],
               (120, 200, 240), INK, 5)
        p.circ(cx + dx, dy, 14, (120, 200, 240), INK, 5)
    # nose and a wobbly, whistling-innocently mouth
    p.poly([(cx - 24, 516), (cx + 24, 516), (cx, 544)], (232, 110, 130), INK, 6)
    wob = [(cx - 56 + i * 8, 578 + (10 if i % 2 else -10)) for i in range(15)]
    p.line(wob, INK, 8)
    # drooping whiskers
    for sgn in (-1, 1):
        for dy, droop in [(520, 26), (548, 44), (576, 62)]:
            p.line([(cx + sgn * 92, dy), (cx + sgn * 226, dy + droop)], INK, 5)
    # blush of shame
    for dx in (-158, 158):
        p.ell([cx + dx - 34, 528, cx + dx + 34, 562], (248, 170, 150), outline=None, width=1)


def sign(p, img):
    """Cardboard sign round the neck: WASN'T ME, with a coffee pawprint on it."""
    cx = 448
    p.line([(cx - 92, 612), (cx - 120, 700)], INK, 6)
    p.line([(cx + 92, 612), (cx + 120, 700)], INK, 6)
    p.rrect([cx - 196, 696, cx + 196, 828], 16, (246, 228, 188), INK, 8)
    d = p.d
    text = "WASN'T ME"
    f = font(56)
    box = d.textbbox((0, 0), text, font=f)
    d.text(((cx * S - (box[2] - box[0]) / 2), 716 * S), text, font=f, fill=INK)
    pawprint(p, cx + 148, 792, 30, -16, colour=COFFEE)  # the evidence, on the alibi


def main():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(ImageDraw.Draw(img))
    background(p, img)
    spill(p)
    guilty_cat(p, img)
    sign(p, img)
    mug(img)
    p = Pen(ImageDraw.Draw(img))
    # foreground puddle lapping at the mug's base, so the spill reads big
    p.ell([596, 920, 1010, 1018], COFFEE, outline=None, width=1)
    p.ell([660, 938, 960, 1002], COFFEE_L, outline=None, width=1)
    p.arc([690, 934, 880, 1004], 195, 325, (255, 226, 190), 8)
    # pawprints marching from the puddle back to the cat's feet
    for cx, cy, size, ang in [(612, 972, 27, -78), (540, 946, 27, -102),
                              (474, 978, 27, -70)]:
        pawprint(p, cx, cy, size, ang)
    snitch_kitten(p)  # drawn last so its pointing arm lands on the culprit
    steam(p)
    out = img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", out.size,
          os.path.getsize("/output/entry.png"), "bytes")


if __name__ == "__main__":
    main()
