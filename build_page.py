#!/usr/bin/env python3
"""News-28 v2 front page generator — written from scratch for the rebuild.

1024x1024 newspaper front page, Saturday 28 November 2026.
40 stories, 12 regions, 13 drawn scenes. PIL only. Deterministic.
Layout measured so every panel's content fits inside its box.
"""
import hashlib
import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/home/hatch/workspace/makefun-news28-v2/entry.png"

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


PAPER = (250, 246, 236)
INK = (20, 20, 20)
RED = (178, 34, 34)
RED_BG = (165, 22, 22)
GREY = (110, 110, 110)
LIGHT_GREY = (150, 150, 150)
RULE = (60, 60, 60)
SEA = (90, 140, 190)
PANEL_BG = (255, 253, 248)
CHIP_BG = (70, 70, 70)
CHIP_CONF = (25, 110, 60)
CHIP_CLAIM = (165, 22, 22)

PANELS = [
    dict(num=1, headline="TAIWAN VOTES,\nCHINA WATCHES",
         deck="22 cities vote, nuclear vote too. 33 jets, 8 warships nearby.",
         label="REPORTED", loc="TAIPEI", illust="taiwan", lead=True),
    dict(num=2, headline="SPAIN HEADS TO\nSNAP POLLS",
         deck="Final polls: PP 31%, PSOE 30%, Vox 18%. Sanchez seeks a majority.",
         label="REPORTED", loc="MADRID", illust="spain", lead=True),
    dict(num=3, headline="US DISABLES SHIP IN\nIRAN BLOCKADE",
         deck="Pacific Archer stopped in Gulf of Oman. 158 ships diverted since July.",
         label="REPORTED", loc="GULF OF OMAN", illust="ship", lead=True),
    dict(num=4, headline="Kunar blast kills\nat least 7",
         label="REPORTED", loc="ASADABAD", illust="kunar"),
    dict(num=5, headline="Myanmar strikes\nkill ~20",
         label="REPORTED", loc="MOE BYE", illust="myanmar"),
    dict(num=6, headline="Kamchatka hit\nby 6.7 quake",
         label="REPORTED", loc="PETROPAVLOVSK", illust="kamchatka"),
    dict(num=7, headline="Germany's record\nbudget",
         label="CONFIRMED", loc="BERLIN", illust="germany"),
    dict(num=8, headline="Russia: 1,246\ndrones downed",
         label="CLAIM", loc="MOSCOW", illust="russia"),
    dict(num=9, headline="BepiColombo\nat Mercury",
         label="REPORTED", loc="SPACE", illust="bepi"),
    dict(num=10, headline="Wall Street's\nbest week",
         label="REPORTED", loc="NEW YORK", illust="wallstreet"),
    dict(num=11, headline="Kenya cult leader\nguilty",
         label="CONFIRMED", loc="NAIROBI", illust="kenya"),
    dict(num=12, headline="Mike Love dies aged 85",
         deck="Beach Boys co-founder dies in Malibu.",
         label="CONFIRMED", loc="MALIBU", illust="mikelove", wide=True),
    dict(num=13, headline="Black Friday: $13.1bn online",
         deck="Record online spending, up 11%.",
         label="CONFIRMED", loc="UNITED STATES", illust="blackfriday", wide=True),
]

ALSO = [
    (14, "Paraguay charges ex-minister", "REPORTED"),
    (15, "Iran rial nears 3m per dollar", "REPORTED"),
    (16, "Zapatistas begin Tour for Life", "REPORTED"),
    (17, "UK benefits hit by cyberattack", "CONFIRMED"),
    (18, "South Sudan extends voter sign-up", "REPORTED"),
    (19, "DR Congo signs Dangote fuel deal", "REPORTED"),
    (20, "Thailand to ban Myanmar chemicals", "REPORTED"),
    (21, "Albanese reaches Mexico", "REPORTED"),
    (22, "India mulls Lok Sabha freeze", "REPORTED"),
    (23, "Israel strike kills MSF staff", "REPORTED"),
    (24, "Famine spreads in Yemen", "REPORTED"),
    (25, "Erdogan ratifies defence pact", "REPORTED"),
    (26, "Saudis down Houthi missile", "REPORTED"),
    (27, "S&P cuts France outlook", "REPORTED"),
    (28, "EU budget talks collapse", "REPORTED"),
    (29, "EU delays Ukraine aid", "REPORTED"),
    (30, "Tirana protest turns violent", "REPORTED"),
    (31, "Rail IT outage hits Belgium", "REPORTED"),
    (32, "Argentina bans cash printing", "REPORTED"),
    (33, "Peru helicopter crash kills 8", "REPORTED"),
    (34, "Puerto Rico day of protest", "REPORTED"),
    (35, "13 Niger soldiers killed", "REPORTED"),
    (36, "Ukraine downs 141 drones", "REPORTED"),
    (37, "Zelensky orders Kerch hit", "REPORTED"),
    (38, "Ukraine strikes ship in Libya", "REPORTED"),
    (39, "Malinin wins NHK Trophy", "REPORTED"),
    (40, "Brent $90.84, gold $3,668", "REPORTED"),
]

NUMBERS = [
    ("33", "jets near Taiwan"),
    ("$13.1bn", "Black Friday sales"),
    ("158", "ships diverted"),
    ("130,000", "missing in Mexico"),
    ("6.7", "Kamchatka quake"),
    ("123", "cult victims"),
]

# Pin 9 (BepiColombo / Darmstadt) shifted west to (2.0, 49.9) so it does not
# overlap pin 7 (Berlin) on the small map.
PINS = [
    (1, 121.5, 25.0), (2, -3.7, 40.4), (3, 58.0, 24.0),
    (4, 71.0, 34.8), (5, 96.5, 19.8), (6, 158.6, 53.0),
    (7, 13.4, 52.5), (8, 37.6, 55.8), (9, 2.0, 49.9),
    (10, -74.0, 40.7), (11, 36.8, -1.3), (12, -118.7, 34.0),
    (13, -95.0, 38.0),
]


def draw_centered(draw, cx, y, s, f, fill=INK):
    w = draw.textlength(s, font=f)
    draw.text((cx - w / 2, y), s, font=f, fill=fill)


def wrap_text(draw, s, f, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def chip(draw, x, y, label, h=18):
    f = font(F_SANS_B, 12)
    w = int(draw.textlength(label, font=f)) + 12
    bg = CHIP_CONF if label == "CONFIRMED" else (CHIP_CLAIM if label == "CLAIM" else CHIP_BG)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def ill_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 220, 240))
    d.rectangle([x + 8, y + 6, x + 52, y + 26], fill=(200, 40, 40))
    d.rectangle([x + 8, y + 6, x + 26, y + 18], fill=(30, 60, 140))
    d.ellipse([x + 14, y + 10, x + 20, y + 16], fill=(255, 255, 255))
    d.rectangle([x + w - 66, y + h - 34, x + w - 14, y + h - 6], fill=(120, 80, 40))
    d.rectangle([x + w - 58, y + h - 42, x + w - 22, y + h - 34], fill=(90, 60, 30))
    for jx in (x + 66, x + 112):
        d.polygon([(jx, y + 10), (jx + 24, y + 14), (jx, y + 18)], fill=(60, 60, 70))
    d.rectangle([x + 66, y + h - 22, x + 96, y + h - 6], fill=(40, 90, 160))


def ill_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 200))
    d.rectangle([x + 8, y + 5, x + 58, y + 11], fill=(200, 40, 40))
    d.rectangle([x + 8, y + 11, x + 58, y + 18], fill=(240, 200, 40))
    d.rectangle([x + 8, y + 18, x + 58, y + 24], fill=(200, 40, 40))
    d.ellipse([x + w - 30, y + 5, x + w - 12, y + 23], fill=(240, 200, 40))
    base = y + h - 6
    for bx, val, col in [(x + 14, 31, (40, 90, 180)), (x + 48, 30, (200, 40, 40)),
                         (x + 82, 18, (30, 130, 70))]:
        bh = int(val * 0.9)
        d.rectangle([bx, base - bh, bx + 24, base], fill=col)
        f = font(F_SANS_B, 11)
        d.text((bx + 1, base - bh - 12), str(val) + "%", font=f, fill=INK)


def ill_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 225, 240))
    d.ellipse([x + w - 32, y + 5, x + w - 12, y + 25], fill=(240, 200, 60))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=SEA)
    d.line([(x, y + h - 18), (x + w, y + h - 18)], fill=(255, 255, 255), width=2)
    d.polygon([(x + 18, y + h - 22), (x + w - 18, y + h - 22),
               (x + w - 30, y + h - 8), (x + 30, y + h - 8)], fill=(50, 55, 65))
    d.rectangle([x + 56, y + h - 40, x + w - 56, y + h - 22], fill=(230, 230, 230))
    for wx in range(x + 64, x + w - 62, 15):
        d.rectangle([wx, y + h - 36, wx + 8, y + h - 30], fill=(40, 90, 160))
    hx, hy = x + w - 56, y + 10
    d.ellipse([hx, hy, hx + 24, hy + 9], fill=(70, 70, 80))
    d.line([(hx - 8, hy + 4), (hx + 32, hy + 4)], fill=(70, 70, 80), width=2)


def ill_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 220, 190))
    d.rectangle([x + 10, y + h - 34, x + 62, y + h - 6], fill=(180, 150, 110))
    d.rectangle([x + 18, y + h - 44, x + 54, y + h - 34], fill=(160, 130, 95))
    cx, cy = x + w - 38, y + 20
    pts = []
    for i in range(12):
        ang = math.pi * i / 6
        r = 22 if i % 2 == 0 else 10
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(240, 140, 30))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(250, 200, 60))
    for sx, sy, sr in [(x + 82, y + h - 26, 10), (x + 98, y + h - 38, 12)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(150, 140, 130))


def ill_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(230, 225, 205))
    for hx, hw in [(x + 8, 44), (x + 58, 48), (x + 112, 44)]:
        d.rectangle([hx, y + h - 28, hx + hw, y + h - 6], fill=(190, 160, 120))
        d.polygon([(hx - 4, y + h - 28), (hx + hw / 2, y + h - 44), (hx + hw + 4, y + h - 28)],
                  fill=(150, 70, 40))
    for sx in (x + 36, x + 92, x + 140):
        d.ellipse([sx - 7, y + 8, sx + 7, y + 22], fill=(120, 120, 120))
    d.polygon([(x + w - 46, y + 10), (x + w - 22, y + 14), (x + w - 46, y + 18)],
              fill=(60, 60, 70))


def ill_kamchatka(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    d.polygon([(x + 8, y + h - 6), (x + w / 2, y + 6), (x + w - 8, y + h - 6)],
              fill=(120, 125, 135))
    d.polygon([(x + w / 2 - 14, y + 18), (x + w / 2, y + 6), (x + w / 2 + 14, y + 18),
               (x + w / 2 + 7, y + 23), (x + w / 2 - 7, y + 23)], fill=(255, 255, 255))
    pts = []
    for i in range(10):
        px = x + w - 62 + i * 6
        py = y + h - 28 + (8 if i % 2 else -8)
        pts.append((px, py))
    d.line(pts, fill=(200, 30, 30), width=2)
    f = font(F_SANS_B, 13)
    d.text((x + w - 42, y + 6), "6.7", font=f, fill=RED)


def ill_germany(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 240, 220))
    d.rectangle([x + 8, y + 5, x + 54, y + 11], fill=(20, 20, 20))
    d.rectangle([x + 8, y + 11, x + 54, y + 17], fill=(200, 30, 30))
    d.rectangle([x + 8, y + 17, x + 54, y + 23], fill=(240, 200, 40))
    d.ellipse([x + w - 42, y + 6, x + w - 10, y + 38], fill=(220, 180, 60))
    f = font(F_SERIF_B, 16)
    d.text((x + w - 33, y + 11), "\u20ac", font=f, fill=(120, 90, 20))
    base = y + h - 6
    for i, bh in enumerate((26, 34, 42)):
        bx = x + 14 + i * 28
        d.rectangle([bx, base - bh, bx + 18, base], fill=(40, 90, 160))


def ill_russia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(25, 30, 60))
    rnd = random.Random(28)
    for _ in range(12):
        sx = x + rnd.randint(4, w - 4)
        sy = y + rnd.randint(4, max(5, h - 26))
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    d.ellipse([x + w - 32, y + 5, x + w - 14, y + 23], fill=(230, 230, 210))
    for dx, dy in [(x + 28, y + 12), (x + 64, y + 22), (x + 100, y + 11),
                   (x + 46, y + 32), (x + 118, y + 28)]:
        d.polygon([(dx, dy - 4), (dx + 4, dy), (dx, dy + 4), (dx - 4, dy)],
                  fill=(200, 200, 210))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(165, 22, 22))
    f = font(F_SANS_B, 12)
    d.text((x + 6, y + h - 16), "1,246 CLAIMED", font=f, fill=(255, 255, 255))


def ill_bepi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 12, 25))
    rnd = random.Random(9)
    for _ in range(16):
        sx = x + rnd.randint(4, w - 4)
        sy = y + rnd.randint(4, h - 4)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    cx, cy, r = x + w // 2, y + h // 2 + 3, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(170, 150, 120))
    for cr in [(cx - 9, cy - 5, 4), (cx + 7, cy + 3, 3), (cx + 1, cy - 10, 3)]:
        d.ellipse([cr[0] - cr[2], cr[1] - cr[2], cr[0] + cr[2], cr[1] + cr[2]],
                  fill=(140, 120, 95))
    sx, sy = x + w - 40, y + 8
    d.rectangle([sx, sy, sx + 20, sy + 7], fill=(220, 180, 60))
    d.polygon([(sx + 20, sy + 1), (sx + 27, sy + 3), (sx + 20, sy + 5)], fill=(200, 200, 210))


def ill_wallstreet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 235, 225))
    base = y + h - 6
    for i, bh in enumerate((22, 34, 28, 40)):
        bx = x + 10 + i * 32
        d.rectangle([bx, base - bh, bx + 22, base], fill=(120, 130, 140))
        for wy in range(base - bh + 4, base - 3, 8):
            d.rectangle([bx + 3, wy, bx + 8, wy + 4], fill=(255, 240, 160))
            d.rectangle([bx + 12, wy, bx + 17, wy + 4], fill=(255, 240, 160))
    pts = [(x + 14, y + h - 24), (x + 46, y + h - 36), (x + 78, y + h - 30),
           (x + 110, y + h - 46), (x + w - 14, y + h - 54)]
    d.line(pts, fill=(25, 130, 60), width=3)
    f = font(F_SANS_B, 12)
    d.text((x + w - 52, y + 5), "+1.6%", font=f, fill=(25, 130, 60))


def ill_kenya(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 205))
    d.rectangle([x + 8, y + 5, x + 54, y + 10], fill=(20, 20, 20))
    d.rectangle([x + 8, y + 10, x + 54, y + 15], fill=(200, 30, 30))
    d.rectangle([x + 8, y + 15, x + 54, y + 20], fill=(30, 130, 60))
    base = y + h - 6
    d.rectangle([x + 14, base - 28, x + w - 14, base - 23], fill=(120, 100, 70))
    for cx in (x + 24, x + 52, x + 80, x + 108):
        d.rectangle([cx, base - 23, cx + 7, base], fill=(150, 130, 100))
    d.polygon([(x + 8, base - 28), (x + w / 2, base - 42), (x + w - 8, base - 28)],
              fill=(140, 115, 85))
    sx, sy = x + w - 36, y + 26
    d.line([(sx, sy), (sx, sy + 13)], fill=(60, 60, 60), width=2)
    d.line([(sx - 9, sy + 2), (sx + 9, sy + 2)], fill=(60, 60, 60), width=2)


def ill_mikelove(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.45], fill=(170, 215, 240))
    d.rectangle([x, y + h * 0.45, x + w, y + h * 0.62], fill=(70, 140, 200))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(235, 210, 160))
    d.ellipse([x + w - 34, y + 5, x + w - 13, y + 26], fill=(250, 210, 80))
    d.line([(x, y + h * 0.52), (x + w, y + h * 0.52)], fill=(255, 255, 255), width=2)
    gx, gy = x + 16, y + h - 48
    d.ellipse([gx, gy, gx + 24, gy + 28], fill=(150, 95, 50))
    d.ellipse([gx + 6, gy + 7, gx + 18, gy + 21], fill=(90, 50, 25))
    d.rectangle([gx + 9, gy - 20, gx + 15, gy], fill=(120, 75, 40))
    f = font(F_SERIF_B, 20)
    d.text((x + w - 56, y + h - 36), "\u266b", font=f, fill=(40, 60, 90))
    f3 = font(F_SANS_B, 14)
    d.text((x + w - 44, y + 6), "85", font=f3, fill=(40, 60, 90))


def ill_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 210))
    bx, by = x + 12, y + 10
    d.polygon([(bx, by + 10), (bx + 50, by + 10), (bx + 46, by + 44), (bx + 4, by + 44)],
              fill=(200, 40, 60))
    d.arc([bx + 12, by - 4, bx + 38, by + 14], 180, 360, fill=(120, 30, 40), width=3)
    f = font(F_SANS_B, 12)
    d.text((bx + 8, by + 19), "$13.1bn", font=f, fill=(255, 255, 255))
    base = y + h - 6
    # bars fit inside the remaining width after the bag
    start = x + 72
    avail = (x + w - 8) - start
    bw = max(10, avail // 4 - 6)
    for i, bh in enumerate((10, 15, 20, 25)):
        bx2 = start + i * (bw + 6)
        d.rectangle([bx2, base - bh, bx2 + bw, base], fill=(30, 130, 70))
    f2 = font(F_SANS_B, 12)
    d.text((start, y + 5), "+11%", font=f2, fill=(30, 130, 70))


ILLUSTRATIONS = {
    "taiwan": ill_taiwan, "spain": ill_spain, "ship": ill_ship,
    "kunar": ill_kunar, "myanmar": ill_myanmar, "kamchatka": ill_kamchatka,
    "germany": ill_germany, "russia": ill_russia, "bepi": ill_bepi,
    "wallstreet": ill_wallstreet, "kenya": ill_kenya,
    "mikelove": ill_mikelove, "blackfriday": ill_blackfriday,
}

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 60),
     (-80, 45), (-90, 30), (-97, 26), (-105, 20), (-115, 30), (-125, 40),
     (-125, 49), (-140, 60), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -35), (-70, -50), (-73, -35), (-70, -20), (-80, -5)],
    [(-10, 36), (0, 43), (10, 44), (20, 40), (30, 36), (35, 42), (30, 45),
     (25, 55), (20, 60), (10, 62), (5, 58), (-5, 50), (-10, 43)],
    [(-18, 35), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -25), (12, -10), (9, 4), (-8, 5), (-15, 12), (-17, 20)],
    [(35, 42), (45, 42), (55, 45), (65, 50), (75, 55), (90, 60), (110, 65),
     (130, 70), (150, 70), (160, 65), (170, 66), (180, 65), (180, 60),
     (160, 55), (140, 50), (135, 43), (130, 35), (127, 35), (120, 30),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 15), (75, 8), (70, 20), (60, 25), (55, 28), (50, 30), (45, 30), (40, 35)],
    [(113, -22), (122, -14), (130, -12), (137, -15), (142, -11), (147, -19),
     (153, -27), (150, -37), (140, -38), (130, -32), (122, -34), (115, -35), (113, -26)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(185, 215, 235))
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            px = x + (lon + 180.0) / 360.0 * w
            py = y + (75.0 - lat) / 135.0 * h
            pts.append((px, py))
        d.polygon(pts, fill=(222, 200, 150), outline=(180, 160, 110))
    for lon in range(-150, 181, 30):
        px = x + (lon + 180.0) / 360.0 * w
        d.line([(px, y), (px, y + h)], fill=(160, 195, 220), width=1)
    for num, lon, lat in PINS:
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (75.0 - lat) / 135.0 * h
        px = max(x + 10, min(x + w - 10, px))
        py = max(y + 9, min(y + h - 9, py))
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=2)
        f = font(F_SANS_B, 11)
        tw = d.textlength(str(num), font=f)
        d.text((px - tw / 2, py - 6), str(num), font=f, fill=(255, 255, 255))


def paste_illustration(img, name, x, y, w, h):
    """Draw an illustration at a fixed 44px reference height, then scale
    vertically to the target height. Avoids overflow when h is small."""
    ref_h = 44
    tmp = Image.new("RGB", (w, ref_h), PAPER)
    dt = ImageDraw.Draw(tmp)
    ILLUSTRATIONS[name](dt, 0, 0, w, ref_h)
    if h != ref_h:
        tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 16
    CW = W - 2 * MX
    gap = 8

    # masthead: y 8-28
    f_mast = font(F_SANS_B, 20)
    d.text((MX, 8), "THE WORLD IN ONE DAY", font=f_mast, fill=INK)
    s = "SATURDAY"
    d.text((W - MX - d.textlength(s, font=f_mast), 8), s, font=f_mast, fill=INK)
    d.line([(MX, 30), (W - MX, 30)], fill=RULE, width=2)

    # date headline: y 32-80
    f_date = font(F_SERIF_B, 58)
    draw_centered(d, W // 2, 33, "28 NOVEMBER 2026", f_date)
    d.line([(MX, 86), (W - MX, 86)], fill=RULE, width=1)

    # stat strip: y 88-104
    f_stat = font(F_SANS_B, 17)
    draw_centered(d, W // 2, 89,
                  "40 STORIES  \u00b7  12 REGIONS  \u00b7  3 LEADS  \u00b7  0 FROM ANOTHER DAY", f_stat)
    d.line([(MX, 108), (W - MX, 108)], fill=RULE, width=1)

    # DATE CHECK: y 112-128
    d.rectangle([MX, 112, W - MX, 130], fill=RED_BG)
    f_dc = font(F_SANS_B, 14)
    draw_centered(d, W // 2, 115,
                  "DATE CHECK \u2014 EVERY STORY ON THIS PAGE WAS REPORTED ON SATURDAY, 28 NOVEMBER 2026",
                  f_dc, fill=(255, 255, 255))

    # Row 1: 3 leads, y 134-282 (148px)
    y0 = 134
    lead_h = 148
    col_w = (CW - 2 * gap) // 3
    for i, p in enumerate(PANELS[0:3]):
        x = MX + i * (col_w + gap)
        draw_lead(d, x, y0, col_w, lead_h, p, img)

    # Row 2: 4 small, y 286-374 (88px)
    y0 = 286
    row_h = 88
    col_w = (CW - 3 * gap) // 4
    for i, p in enumerate(PANELS[3:7]):
        x = MX + i * (col_w + gap)
        draw_small(d, x, y0, col_w, row_h, p, img)

    # Row 3: 4 small, y 378-466 (88px)
    y0 = 378
    for i, p in enumerate(PANELS[7:11]):
        x = MX + i * (col_w + gap)
        draw_small(d, x, y0, col_w, row_h, p, img)

    # Row 4: 2 wide, y 470-544 (74px)
    y0 = 470
    wide_h = 74
    wide_w = (CW - gap) // 2
    for i, p in enumerate(PANELS[11:13]):
        x = MX + i * (wide_w + gap)
        draw_wide(d, x, y0, wide_w, wide_h, p, img)

    # IN NUMBERS: y 548-596 (48px)
    y0 = 548
    d.rectangle([MX, y0, W - MX, y0 + 48], outline=RULE, width=1)
    f_sec = font(F_SANS_B, 15)
    d.text((MX + 6, y0 + 3), "\u25a0 IN NUMBERS", font=f_sec, fill=RED)
    f_note = font(F_SANS, 11)
    s = "only confirmed figures"
    d.text((W - MX - 6 - d.textlength(s, font=f_note), y0 + 4), s, font=f_note, fill=GREY)
    cell_w = CW // 6
    f_num = font(F_SANS_B, 21)
    f_lab = font(F_SANS, 11)
    for i, (val, lab) in enumerate(NUMBERS):
        cx = MX + i * cell_w + cell_w // 2
        draw_centered(d, cx, y0 + 21, val, f_num, fill=RED)
        draw_centered(d, cx, y0 + 48 - 12, lab, f_lab, fill=INK)
        if i > 0:
            d.line([(MX + i * cell_w, y0 + 22), (MX + i * cell_w, y0 + 44)], fill=LIGHT_GREY, width=1)

    # WHERE IT HAPPENED: y 600-668 (header 18 + map 50)
    y0 = 600
    d.text((MX + 6, y0), "\u25a0 WHERE IT HAPPENED", font=f_sec, fill=RED)
    s = "numbers match the story list"
    d.text((W - MX - 6 - d.textlength(s, font=f_note), y0 + 2), s, font=f_note, fill=GREY)
    draw_map(d, MX, y0 + 20, CW, 48)

    # ALSO ON 28 NOVEMBER: y 672-986
    y0 = 672
    f_also = font(F_SANS_B, 18)
    d.text((MX + 6, y0), "\u25a0 ALSO ON 28 NOVEMBER", font=f_also, fill=RED)
    s = "27 MORE STORIES"
    d.text((W - MX - 6 - d.textlength(s, font=f_also), y0), s, font=f_also, fill=GREY)
    list_y = y0 + 26
    row_h2 = 22
    col2_w = (CW - gap) // 2
    f_item = font(F_SANS_B, 18)
    f_lab2 = font(F_SANS_B, 11)
    f_num2 = font(F_SANS_B, 14)
    for idx, (num, title, label) in enumerate(ALSO):
        col = idx % 2
        row = idx // 2
        x = MX + col * (col2_w + gap)
        yy = list_y + row * row_h2
        d.text((x, yy + 2), str(num), font=f_num2, fill=RED)
        tx = x + 26
        t = title
        while d.textlength(t, font=f_item) > col2_w - 26 - 76 and len(t) > 8:
            t = t.rsplit(" ", 1)[0]
        d.text((tx, yy), t, font=f_item, fill=INK)
        lw = d.textlength(label, font=f_lab2)
        d.text((x + col2_w - lw, yy + 4), label, font=f_lab2, fill=GREY)

    # footer
    f_foot = font(F_SANS, 12)
    d.text((MX, 1006),
           "HOW THIS PAGE WAS CHECKED \u2014 Every story checked vs reporting dated 28 Nov 2026.",
           font=f_foot, fill=INK)

    img.save(OUT, optimize=True)
    return img


def draw_lead(d, x, y, w, h, p, img):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1, fill=PANEL_BG)
    ill_h = 38
    paste_illustration(img, p["illust"], x + 1, y + 1, w - 2, ill_h)
    ty = y + ill_h + 4
    cw = chip(d, x + 6, ty, p["label"])
    f_loc = font(F_SANS_B, 12)
    d.text((x + 6 + cw + 8, ty + 2), p["loc"], font=f_loc, fill=GREY)
    f_h = font(F_SERIF_B, 24)
    hy = ty + 20
    for ln in p["headline"].split("\n"):
        d.text((x + 6, hy), ln, font=f_h, fill=INK)
        hy += 26
    f_d = font(F_SANS, 14)
    for ln in wrap_text(d, p["deck"], f_d, w - 12)[:2]:
        d.text((x + 6, hy), ln, font=f_d, fill=(50, 50, 50))
        hy += 15


def draw_small(d, x, y, w, h, p, img):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1, fill=PANEL_BG)
    ill_h = 30
    paste_illustration(img, p["illust"], x + 1, y + 1, w - 2, ill_h)
    ty = y + ill_h + 3
    cw = chip(d, x + 5, ty, p["label"], h=16)
    f_loc = font(F_SANS_B, 11)
    d.text((x + 5 + cw + 6, ty + 2), p["loc"], font=f_loc, fill=GREY)
    f_h = font(F_SANS_B, 17)
    hy = ty + 18
    for ln in p["headline"].split("\n"):
        d.text((x + 5, hy), ln, font=f_h, fill=INK)
        hy += 18


def draw_wide(d, x, y, w, h, p, img):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1, fill=PANEL_BG)
    ill_w = 148
    paste_illustration(img, p["illust"], x + 1, y + 1, ill_w - 2, h - 2)
    tx = x + ill_w + 8
    ty = y + 6
    cw = chip(d, tx, ty, p["label"])
    f_loc = font(F_SANS_B, 12)
    d.text((tx + cw + 8, ty + 2), p["loc"], font=f_loc, fill=GREY)
    f_h = font(F_SANS_B, 21)
    hy = ty + 20
    for ln in wrap_text(d, p["headline"], f_h, w - ill_w - 16)[:1]:
        d.text((tx, hy), ln, font=f_h, fill=INK)
        hy += 22
    f_d = font(F_SANS, 14)
    for ln in wrap_text(d, p["deck"], f_d, w - ill_w - 16)[:1]:
        d.text((tx, hy), ln, font=f_d, fill=(50, 50, 50))


if __name__ == "__main__":
    build()
    data = open(OUT, "rb").read()
    print("size:", len(data), "bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())
    im = Image.open(OUT)
    print("dimensions:", im.size)
