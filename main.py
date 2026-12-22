#!/usr/bin/env python3
"""Corgi astronaut slurping ramen in zero gravity.

Procedural Pillow illustration, no network, no embedded assets.
Writes /output/entry.png (1024x1024).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024
OUT = "/output/entry.png"

NAVY = (18, 32, 58, 255)
INK = (24, 36, 64, 255)
WHITE = (255, 253, 248, 255)
CREAM = (255, 244, 224, 255)
ORANGE = (238, 145, 62, 255)
ORANGE_D = (205, 105, 38, 255)
ORANGE_L = (255, 190, 110, 255)
PINK = (255, 155, 165, 255)
SUIT = (248, 249, 252, 255)
SUIT_SH = (205, 218, 235, 255)
TEAL = (38, 190, 190, 255)
RED = (232, 76, 76, 255)
YELLOW = (255, 205, 74, 255)
NOODLE = (255, 214, 110, 255)
BROTH = (245, 150, 62, 255)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for name in names:
        if os.path.exists(name):
            return ImageFont.truetype(name, sc(size))
    return ImageFont.load_default()


def ellipse(d, xy, fill, outline=None, width=1):
    d.ellipse(box(*xy), fill=fill, outline=outline, width=sc(width) if outline else 1)


def rrect(d, xy, radius, fill, outline=None, width=1):
    d.rounded_rectangle(box(*xy), radius=sc(radius), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def line(d, coords, fill, width=4, joint="curve"):
    d.line(pts(coords), fill=fill, width=sc(width), joint=joint)
    # round caps
    for x, y in (coords[0], coords[-1]):
        r = width / 2
        ellipse(d, (x - r, y - r, x + r, y + r), fill)


def wavy(d, x0, y0, x1, y1, amp, waves, fill, width=5):
    coords = []
    steps = 48
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length, dx / length
    for i in range(steps + 1):
        t = i / steps
        off = math.sin(t * waves * 2 * math.pi) * amp * math.sin(t * math.pi)
        coords.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    line(d, coords, fill, width)


def star(d, cx, cy, r, fill):
    coords = []
    for i in range(8):
        ang = i * math.pi / 4 - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        coords.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts(coords), fill=fill)


def droplet(d, cx, cy, r, fill=(150, 220, 255, 235)):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill, outline=(220, 245, 255, 255), width=2)
    ellipse(d, (cx - r * 0.45, cy - r * 0.55, cx - r * 0.05, cy - r * 0.15),
            (255, 255, 255, 230))


def draw_background(img, d):
    # vertical gradient cabin wall
    top, bot = (10, 24, 52), (28, 62, 102)
    for y in range(H * S):
        t = y / (H * S)
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,)
        d.line([(0, y), (W * S, y)], fill=col)
    # wall panels
    for x in (128, 896):
        line(d, [(x, 0), (x, 1024)], (38, 74, 118, 255), 3)
    line(d, [(0, 880), (1024, 880)], (38, 74, 118, 255), 3)
    rrect(d, (36, 36, 300, 118), 22, (16, 42, 78, 255), outline=(110, 170, 220, 255), width=3)
    for i, c in enumerate([RED, YELLOW, TEAL]):
        ellipse(d, (62 + i * 52, 62, 94 + i * 52, 94), c, outline=INK, width=3)
    line(d, [(222, 78), (278, 78)], (150, 210, 245, 255), 7)
    # stars / dust
    rng = random.Random(42)
    for _ in range(110):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
        r = rng.uniform(1.2, 3.2)
        ellipse(d, (x - r, y - r, x + r, y + r), (255, 255, 255, rng.randint(70, 190)))
    # floor glow ellipse (floating, no ground)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ellipse(gd, (150, 860, 760, 970), (70, 170, 255, 55))
    img.alpha_composite(glow)


def draw_window(img, d):
    cx, cy = 700, 352
    # outer porthole ring
    ellipse(d, (cx - 292, cy - 292, cx + 292, cy + 292), (92, 120, 155, 255), outline=INK, width=7)
    ellipse(d, (cx - 268, cy - 268, cx + 268, cy + 268), (196, 214, 232, 255), outline=INK, width=5)
    # space inside, clipped
    inner = Image.new("RGBA", img.size, (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner)
    ellipse(idr, (cx - 242, cy - 242, cx + 242, cy + 242), (6, 18, 48, 255))
    rng = random.Random(7)
    for _ in range(90):
        x, y = rng.uniform(cx - 235, cx + 235), rng.uniform(cy - 235, cy + 235)
        r = rng.uniform(1.5, 4)
        ellipse(idr, (x - r, y - r, x + r, y + r), (255, 255, 255, 230))
    # Earth
    ex, ey, er = 742, 408, 196
    ellipse(idr, (ex - er - 14, ey - er - 14, ex + er + 14, ey + er + 14), (90, 200, 255, 90))
    ellipse(idr, (ex - er, ey - er, ex + er, ey + er), (52, 140, 235, 255), outline=(170, 230, 255, 255), width=5)
    # continents (blobs)
    land = (74, 205, 130, 255)
    land2 = (52, 180, 105, 255)
    for (x, y, rx, ry, c) in [
        (660, 320, 78, 48, land), (716, 292, 52, 34, land2), (640, 392, 46, 66, land2),
        (800, 360, 84, 52, land), (838, 448, 58, 42, land2), (730, 500, 66, 38, land),
        (884, 300, 40, 28, land2),
    ]:
        ellipse(idr, (x - rx, y - ry, x + rx, y + ry), c)
    # clouds
    for (x, y, rx, ry) in [(668, 288, 46, 13), (812, 338, 58, 14), (716, 458, 52, 13),
                           (852, 502, 42, 11), (640, 508, 34, 10), (768, 268, 36, 10)]:
        ellipse(idr, (x - rx, y - ry, x + rx, y + ry), (255, 255, 255, 205))
        ellipse(idr, (x - rx//2, y - ry - 8, x + rx//2, y + ry - 4), (255, 255, 255, 190))
    # clip to inner circle
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(cx - 242, cy - 242, cx + 242, cy + 242), fill=255)
    img.paste(inner, (0, 0), mask)
    d = ImageDraw.Draw(img)
    ellipse(d, (cx - 242, cy - 242, cx + 242, cy + 242), None, outline=INK, width=6)
    # bolts
    for i in range(10):
        ang = i * 2 * math.pi / 10 + 0.31
        x, y = cx + math.cos(ang) * 280, cy + math.sin(ang) * 280
        ellipse(d, (x - 13, y - 13, x + 13, y + 13), (230, 238, 248, 255), outline=INK, width=4)
        ellipse(d, (x - 4, y - 4, x + 4, y + 4), (110, 135, 165, 255))
    # glass shine on window
    shine = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.polygon(pts([(540, 560), (640, 140), (720, 140), (620, 560)]), fill=(255, 255, 255, 36))
    shine.putalpha(Image.composite(shine.split()[3], Image.new("L", img.size, 0), mask))
    img.alpha_composite(shine)
    return ImageDraw.Draw(img)


def draw_corgi(img, d):
    # backpack behind body (left)
    rrect(d, (168, 548, 300, 800), 42, (255, 122, 64, 255), outline=INK, width=7)
    rrect(d, (192, 586, 276, 660), 18, (255, 190, 110, 255), outline=INK, width=4)
    ellipse(d, (216, 692, 252, 728), TEAL, outline=INK, width=4)

    # legs kicking: suit stubs connected to boots
    line(d, [(356, 796), (326, 872)], INK, 78)
    line(d, [(356, 796), (326, 872)], SUIT, 62)
    ellipse(d, (256, 856, 384, 932), RED, outline=INK, width=7)
    ellipse(d, (282, 868, 330, 892), (255, 150, 140, 255))
    line(d, [(500, 800), (566, 840)], INK, 78)
    line(d, [(500, 800), (566, 840)], SUIT, 62)
    ellipse(d, (522, 810, 650, 888), RED, outline=INK, width=7)
    ellipse(d, (548, 822, 596, 846), (255, 150, 140, 255))

    # body suit (chubby)
    ellipse(d, (252, 540, 596, 862), SUIT, outline=INK, width=8)
    ellipse(d, (318, 620, 540, 830), CREAM, outline=(220, 200, 170, 255), width=3)
    # suit stripes + chest panel
    d.arc(box(252, 540, 596, 862), start=18, end=72, fill=ORANGE, width=sc(22))
    rrect(d, (356, 646, 500, 742), 24, (225, 238, 252, 255), outline=INK, width=5)
    for i, c in enumerate([RED, TEAL, YELLOW]):
        ellipse(d, (380 + i * 44, 668, 408 + i * 44, 696), c, outline=INK, width=3)
    line(d, [(380, 718), (476, 718)], (120, 160, 200, 255), 8)
    # mission patch
    ellipse(d, (296, 742, 352, 798), (38, 90, 180, 255), outline=WHITE, width=5)
    star(d, 324, 770, 17, YELLOW)

    # left arm waving / floating
    line(d, [(292, 628), (196, 560)], INK, 66)
    line(d, [(292, 628), (196, 560)], SUIT, 52)
    ellipse(d, (158, 516, 232, 590), WHITE, outline=INK, width=6)
    for dx in (-18, 0, 18):
        line(d, [(195 + dx, 532), (195 + dx, 556)], (210, 180, 160, 255), 4)

    # ears (behind head top, inside helmet)
    for (coords, inner) in [
        ([(300, 360), (272, 208), (392, 286)], [(308, 330), (296, 252), (362, 300)]),
        ([(528, 360), (556, 208), (436, 286)], [(520, 330), (532, 252), (466, 300)]),
    ]:
        d.polygon(pts(coords), fill=ORANGE, outline=INK, width=sc(7))
        d.polygon(pts(inner), fill=PINK)

    # head
    ellipse(d, (282, 286, 546, 566), ORANGE, outline=INK, width=8)
    for coords in [[(296, 430), (252, 478), (302, 492)], [(532, 430), (576, 478), (526, 492)]]:
        d.polygon(pts(coords), fill=ORANGE_L, outline=INK, width=sc(5))
    # white muzzle blaze
    ellipse(d, (356, 380, 472, 566), WHITE)
    ellipse(d, (322, 448, 506, 566), WHITE)
    # cheeks
    ellipse(d, (306, 452, 372, 498), (255, 170, 150, 200))
    ellipse(d, (456, 452, 522, 498), (255, 170, 150, 200))
    # eyes happy open
    for cx in (362, 466):
        ellipse(d, (cx - 24, 396, cx + 24, 452), INK)
        ellipse(d, (cx - 9, 404, cx + 7, 420), WHITE)
        ellipse(d, (cx + 4, 428, cx + 14, 438), WHITE)
    # brows raised
    d.arc(box(330, 368, 394, 410), start=200, end=330, fill=INK, width=sc(7))
    d.arc(box(434, 368, 498, 410), start=210, end=340, fill=INK, width=sc(7))
    # nose
    ellipse(d, (388, 462, 440, 500), INK)
    ellipse(d, (398, 468, 418, 480), (255, 255, 255, 220))
    # open slurping mouth + tongue
    ellipse(d, (376, 492, 452, 556), (120, 42, 52, 255), outline=INK, width=5)
    ellipse(d, (392, 522, 436, 558), PINK, outline=(210, 110, 125, 255), width=3)

    # helmet glass bubble over head
    glass = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    ellipse(gd, (218, 176, 610, 568), (170, 225, 255, 52))
    img.alpha_composite(glass)
    d = ImageDraw.Draw(img)
    ellipse(d, (218, 176, 610, 568), None, outline=(215, 242, 255, 255), width=10)
    ellipse(d, (218, 176, 610, 568), None, outline=INK, width=3)
    # helmet shine arcs
    d.arc(box(252, 206, 576, 530), start=130, end=215, fill=(255, 255, 255, 235), width=sc(16))
    d.arc(box(268, 222, 560, 514), start=140, end=185, fill=(255, 255, 255, 160), width=sc(8))
    # helmet base ring
    rrect(d, (304, 548, 524, 598), 24, (255, 122, 64, 255), outline=INK, width=6)
    for x in (348, 414, 480):
        ellipse(d, (x - 10, 563, x + 10, 583), WHITE, outline=INK, width=3)
    return d


def draw_ramen(img, d):
    cup_x, cup_y = 700, 700
    # steam-like floating droplets above cup handled later
    # cup body (instant ramen)
    d.polygon(pts([(cup_x - 118, cup_y - 62), (cup_x + 118, cup_y - 62),
                   (cup_x + 88, cup_y + 118), (cup_x - 88, cup_y + 118)]),
              fill=(255, 92, 72, 255), outline=INK, width=sc(7))
    d.polygon(pts([(cup_x - 104, cup_y + 6), (cup_x + 104, cup_y + 6),
                   (cup_x + 92, cup_y + 74), (cup_x - 92, cup_y + 74)]),
              fill=WHITE)
    # cup label: noodle swirl + text
    d.arc(box(cup_x - 42, cup_y + 14, cup_x + 42, cup_y + 68), start=0, end=320,
          fill=ORANGE_D, width=sc(7))
    d.arc(box(cup_x - 24, cup_y + 24, cup_x + 24, cup_y + 58), start=40, end=360,
          fill=ORANGE, width=sc(6))
    f = font(30)
    txt = "RAMEN"
    tw = d.textlength(txt, font=f)
    d.text((sc(cup_x) - tw / 2, sc(cup_y + 78)), txt, font=f, fill=WHITE,
           stroke_width=sc(2), stroke_fill=INK)
    # broth surface
    ellipse(d, (cup_x - 124, cup_y - 92, cup_x + 124, cup_y - 34), BROTH, outline=INK, width=7)
    ellipse(d, (cup_x - 104, cup_y - 84, cup_x + 104, cup_y - 42), (255, 190, 92, 255))
    # noodles in broth
    for i in range(5):
        y = cup_y - 76 + i * 9
        wavy(d, cup_x - 92, y, cup_x + 92, y, 6, 4, NOODLE, 6)
    # green onions
    rng = random.Random(3)
    for _ in range(14):
        x, y = rng.uniform(cup_x - 90, cup_x + 90), rng.uniform(cup_y - 82, cup_y - 48)
        ellipse(d, (x - 7, y - 5, x + 7, y + 5), (70, 200, 110, 255), outline=(30, 130, 70, 255), width=2)

    # cup floats free in zero gravity: little motion arcs underneath
    d.arc(box(cup_x - 150, cup_y + 70, cup_x + 150, cup_y + 190), start=25, end=155,
          fill=(160, 220, 255, 255), width=sc(7))

    # bent arm holding chopsticks: shoulder -> elbow -> paw (shorter, cuter)
    bx, by = 502, 498
    line(d, [(545, 628), (648, 562), (726, 452)], INK, 60)
    line(d, [(545, 628), (648, 562), (726, 452)], SUIT, 46)
    # chopsticks from paw down to the noodle bundle by the mouth
    line(d, [(762, 414), (bx + 16, by - 8)], (120, 72, 36, 255), 12)
    line(d, [(776, 462), (bx + 28, by + 14)], (150, 92, 44, 255), 12)
    # paw gripping the sticks
    ellipse(d, (688, 408, 766, 482), WHITE, outline=INK, width=6)
    for dx in (-16, 2, 20):
        line(d, [(727 + dx, 424), (727 + dx, 448)], (210, 180, 160, 255), 4)
    # stick handles poking past the paw
    line(d, [(740, 432), (788, 402)], (120, 72, 36, 255), 11)
    line(d, [(748, 460), (800, 448)], (150, 92, 44, 255), 11)

    # lifted noodles: bundle at sticks -> down to cup, and strand to mouth
    for i, off in enumerate([-26, -13, 0, 13, 26]):
        wavy(d, bx + off, by, cup_x - 30 + off * 1.4, cup_y - 70, 16, 3, NOODLE, 7)
        wavy(d, bx + off, by, cup_x - 30 + off * 1.4, cup_y - 70, 16, 3,
             (255, 232, 160, 255), 3)
    # strand into mouth (slurp)
    for off in (-10, 0, 10):
        wavy(d, bx - 6 + off, by + 6, 420 + off // 2, 520, 10, 2, NOODLE, 9)
    # noodle blob at bundle
    ellipse(d, (bx - 42, by - 30, bx + 48, by + 30), NOODLE, outline=ORANGE_D, width=4)
    for i in range(4):
        wavy(d, bx - 34, by - 16 + i * 11, bx + 40, by - 16 + i * 11, 6, 3,
             (255, 238, 180, 255), 5)
    return d


def draw_floating(img, d):
    # floating egg half
    ex, ey = 868, 660
    ellipse(d, (ex - 52, ey - 64, ex + 52, ey + 64), WHITE, outline=INK, width=6)
    ellipse(d, (ex - 30, ey - 34, ex + 30, ey + 30), YELLOW, outline=ORANGE_D, width=4)
    ellipse(d, (ex - 14, ey - 20, ex + 2, ey - 6), (255, 240, 180, 255))
    # narutomaki
    nx, ny = 116, 772
    ellipse(d, (nx - 44, ny - 44, nx + 44, ny + 44), WHITE, outline=INK, width=6)
    d.arc(box(nx - 26, ny - 26, nx + 26, ny + 26), start=0, end=300, fill=PINK, width=sc(9))
    d.arc(box(nx - 12, ny - 12, nx + 12, ny + 12), start=60, end=360, fill=(240, 110, 140, 255), width=sc(7))
    # loose noodle strand floating top-left
    wavy(d, 84, 248, 196, 318, 14, 2, NOODLE, 9)
    wavy(d, 96, 282, 208, 352, 14, 2, (255, 232, 160, 255), 7)
    wavy(d, 84, 316, 178, 378, 12, 2, NOODLE, 7)
    # droplets
    for (x, y, r) in [(612, 300, 16), (880, 560, 13), (520, 150, 12), (128, 470, 14),
                      (760, 860, 15), (420, 920, 11), (920, 800, 10), (640, 560, 10)]:
        droplet(d, x, y, r)
    # sparkles
    for (x, y, r, c) in [(120, 160, 22, YELLOW), (930, 170, 20, YELLOW),
                          (880, 920, 24, (160, 230, 255, 255)), (90, 880, 18, YELLOW),
                          (620, 120, 16, (160, 230, 255, 255))]:
        star(d, x, y, r, c)
    # motion arcs around corgi (floating)
    for (xy, a0, a1) in [((120, 420, 300, 600), 110, 190), ((560, 780, 760, 960), 20, 95)]:
        d.arc(box(*xy), start=a0, end=a1, fill=(160, 220, 255, 200), width=sc(7))
    return d


def main():
    img = Image.new("RGBA", (W * S, H * S), NAVY)
    d = ImageDraw.Draw(img)
    draw_background(img, d)
    d = draw_window(img, ImageDraw.Draw(img))
    d = draw_corgi(img, d)
    d = draw_ramen(img, d)
    d = draw_floating(img, d)
    # vignette border
    d.rounded_rectangle(box(10, 10, 1014, 1014), radius=sc(36), outline=(255, 255, 255, 90), width=sc(4))
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {out.size} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
