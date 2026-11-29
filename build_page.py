#!/usr/bin/env python3
"""News-28 v3: Saturday 28 November 2026 — one-day newspaper front page.

Drawn from scratch with PIL only. Deterministic: no network, no randomness.
Produces entry.png (1024x1024) in this directory.

Layout (News-19 winning style): masthead, huge serif date, one-line deck,
six-stat strip, 3 large lead panels, 2 rows of 5 small panels, a bottom band
with a world map (left) and a numbered ALSO ON list (right), a red DATE CHECK
box and a sources footer. All 40 stories are from Saturday 28 Nov 2026.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

PAPER = (248, 244, 233)
INK = (26, 26, 26)
RED = (176, 30, 30)
RULE = (26, 26, 26)
GREY = (96, 92, 80)
SEA = (220, 233, 228)
LAND = (239, 227, 194)
LANDLINE = (138, 125, 92)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def wrap(draw, text, f, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(draw, text, path, start, max_w):
    """Largest font size <= start whose text fits max_w."""
    size = start
    while size > 8 and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 1
    return size


def draw_lines(draw, lines, x, y, f, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
# Each panel: (number, region, label, headline, deck, scene key)
LEADS = [
    (1, "EAST ASIA", "REPORTED",
     "Taiwan votes, China watches",
     "33 jets, 8 warships near the island as voters go to the polls.", "taiwan"),
    (2, "EUROPE", "REPORTED",
     "Spain heads to snap polls",
     "PP 31%, PSOE 30%, Vox 18% in the last surveys before the vote.", "spain"),
    (3, "MIDDLE EAST", "REPORTED",
     "US disables ship in Iran blockade",
     "158 ships diverted as the blockade tightens around the Gulf.", "blockade"),
]

SMALL = [
    (4, "SOUTH ASIA", "REPORTED",
     "Kunar blast kills at least 7",
     "Explosion hits the eastern province.", "kunar"),
    (5, "SOUTHEAST ASIA", "REPORTED",
     "Myanmar strikes kill ~20",
     "Air raids hit the border region.", "myanmar"),
    (6, "EAST ASIA", "REPORTED",
     "Kamchatka hit by 6.7 quake",
     "Strong tremor shakes the peninsula.", "kamchatka"),
    (7, "EUROPE", "CONFIRMED",
     "Germany's record budget",
     "Berlin passes its biggest budget yet.", "germany"),
    (8, "RUSSIA & UKRAINE", "CLAIM",
     "Russia: 1,246 drones downed",
     "Moscow says its defences downed 1,246 drones.", "drones"),
    (9, "SPACE", "REPORTED",
     "BepiColombo at Mercury",
     "Probe reaches the innermost planet.", "mercury"),
    (10, "NORTH AMERICA", "REPORTED",
     "Wall Street's best week",
     "Stocks up 1.6% in a strong week.", "wallstreet"),
    (11, "AFRICA", "CONFIRMED",
     "Kenya cult leader guilty",
     "123 victims in the Shakahola case.", "kenya"),
    (12, "NORTH AMERICA", "CONFIRMED",
     "Mike Love dies aged 85",
     "Beach Boys co-founder, in Malibu.", "beach"),
    (13, "NORTH AMERICA", "CONFIRMED",
     "Black Friday: $13.1bn online",
     "Record sales, up 11% on last year.", "blackfriday"),
]

ALSO_ON = [
    "Paraguay — Ueno Bank charges.",
    "Iran rial nears 3m per dollar.",
    "Zapatistas begin Tour for Life.",
    "UK benefits hit by cyberattack.",
    "South Sudan extends voter sign-up.",
    "DR Congo signs Dangote fuel deal.",
    "Thailand to ban Myanmar chemicals.",
    "Albanese reaches Mexico.",
    "India mulls Lok Sabha freeze.",
    "Israel strike kills MSF staff.",
    "Famine spreads in Yemen.",
    "Erdogan ratifies defence pact.",
    "Saudis down Houthi missile.",
    "S&P cuts France outlook.",
    "EU budget talks collapse.",
    "EU delays Ukraine aid.",
    "Tirana protest turns violent.",
    "Rail IT outage hits Belgium.",
    "Argentina bans cash printing.",
    "Peru helicopter crash kills 8.",
    "Puerto Rico day of protest.",
    "13 Niger soldiers killed.",
    "Ukraine downs 141 drones.",
    "Zelensky orders Kerch hit.",
    "Ukraine strikes ship in Libya.",
    "Malinin wins NHK Trophy.",
    "Brent $90.84, gold $3,668.",
]

STATS = [
    ("33", "jets near Taiwan"),
    ("$13.1bn", "Black Friday sales"),
    ("158", "ships diverted"),
    ("130,000", "missing in Mexico"),
    ("6.7", "Kamchatka quake"),
    ("123", "cult victims"),
]

DECK = ("Taiwan votes as jets circle, Spain heads to the polls, and a blockade "
        "diverts 158 ships \u2014 one day, every continent.")

FOOTER = ("Claims are attributed, not stated as fact. Pictures and map original, "
          "drawn in code. Sources: Reuters, AP, AFP, BBC, Al Jazeera, UN News, "
          "Euronews, ABC, RNZ, Xinhua, Nature \u2014 2026-11-28")

DATE_CHECK = ("DATE CHECK \u2014 Every story here happened, or was first reported, "
              "on Saturday 28 November 2026.")

# ---------------------------------------------------------------- scenes
# Flat drawn illustrations, one per panel. Each draws inside (x, y, w, h).

def _jet(d, cx, cy, s, fill):
    """Simple jet silhouette pointing right."""
    d.polygon([(cx - s, cy), (cx + s, cy - s * 0.28), (cx + s * 0.6, cy),
               (cx + s, cy + s * 0.28)], fill=fill)
    d.polygon([(cx - s * 0.2, cy), (cx - s * 0.5, cy - s * 0.55),
               (cx - s * 0.1, cy)], fill=fill)
    d.polygon([(cx - s * 0.2, cy), (cx - s * 0.5, cy + s * 0.55),
               (cx - s * 0.1, cy)], fill=fill)


def _ship(d, cx, cy, s, hull, deck_c):
    d.polygon([(cx - s, cy), (cx + s, cy), (cx + s * 0.7, cy + s * 0.35),
               (cx - s * 0.7, cy + s * 0.35)], fill=hull)
    d.rectangle([cx - s * 0.5, cy - s * 0.45, cx + s * 0.3, cy], fill=deck_c)
    d.rectangle([cx - s * 0.15, cy - s * 0.75, cx - s * 0.05, cy - s * 0.45],
                fill=deck_c)


def scene_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(39, 76, 119))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(62, 124, 166))
    d.ellipse([x + w * 0.78, y + h * 0.10, x + w * 0.92, y + h * 0.32],
              fill=(232, 197, 71))
    d.polygon([(x + w * 0.05, y + h * 0.68), (x + w * 0.22, y + h * 0.42),
               (x + w * 0.38, y + h * 0.68)], fill=(107, 142, 107))
    _jet(d, x + w * 0.45, y + h * 0.30, w * 0.09, (20, 20, 20))
    _jet(d, x + w * 0.68, y + h * 0.48, w * 0.07, (20, 20, 20))
    _ship(d, x + w * 0.55, y + h * 0.76, w * 0.10, (30, 30, 30), (90, 90, 90))
    _ship(d, x + w * 0.82, y + h * 0.84, w * 0.07, (30, 30, 30), (90, 90, 90))


def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 227, 198))
    d.rectangle([x, y, x + w, y + h * 0.22], fill=(176, 30, 30))
    d.rectangle([x, y + h * 0.22, x + w, y + h * 0.40], fill=(232, 197, 71))
    d.rectangle([x, y + h * 0.40, x + w, y + h * 0.58], fill=(176, 30, 30))
    bx, by, bw, bh = x + w * 0.30, y + h * 0.60, w * 0.40, h * 0.30
    d.rectangle([bx, by, bx + bw, by + bh], fill=(122, 106, 83))
    d.rectangle([bx - w * 0.03, by - h * 0.06, bx + bw + w * 0.03, by],
                fill=(90, 76, 58))
    d.rectangle([bx + bw * 0.42, by - h * 0.16, bx + bw * 0.58, by - h * 0.06],
                fill=(248, 244, 233))
    d.line([bx + bw * 0.25, by + bh * 0.55, bx + bw * 0.45, by + bh * 0.80,
            bx + bw * 0.78, by + bh * 0.28], fill=(46, 125, 50), width=3)


def scene_blockade(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(217, 226, 232))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(31, 78, 95))
    d.ellipse([x + w * 0.10, y + h * 0.10, x + w * 0.22, y + h * 0.30],
              fill=(232, 197, 71))
    _ship(d, x + w * 0.50, y + h * 0.62, w * 0.22, (58, 58, 58), (120, 120, 120))
    _ship(d, x + w * 0.82, y + h * 0.78, w * 0.09, (30, 30, 30), (90, 90, 90))
    d.line([x + w * 0.05, y + h * 0.72, x + w * 0.95, y + h * 0.72],
           fill=(120, 170, 190), width=2)
    d.line([x + w * 0.05, y + h * 0.86, x + w * 0.95, y + h * 0.86],
           fill=(120, 170, 190), width=2)


def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 200))
    d.polygon([(x, y + h), (x + w * 0.28, y + h * 0.25),
               (x + w * 0.55, y + h)], fill=(138, 123, 107))
    d.polygon([(x + w * 0.35, y + h), (x + w * 0.65, y + h * 0.15),
               (x + w * 0.95, y + h)], fill=(110, 96, 82))
    d.polygon([(x + w * 0.58, y + h * 0.28), (x + w * 0.65, y + h * 0.15),
               (x + w * 0.72, y + h * 0.28)], fill=(248, 244, 233))
    d.ellipse([x + w * 0.62, y + h * 0.05, x + w * 0.78, y + h * 0.28],
              fill=(150, 150, 150))
    d.ellipse([x + w * 0.70, y + h * 0.18, x + w * 0.92, y + h * 0.48],
              fill=(120, 120, 120))


def scene_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 227, 216))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.45),
               (x + w * 0.60, y + h)], fill=(74, 122, 74))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + h * 0.35),
               (x + w, y + h)], fill=(58, 100, 58))
    d.rectangle([x + w * 0.08, y + h * 0.55, x + w * 0.20, y + h * 0.85],
                fill=(138, 109, 59))
    d.polygon([(x + w * 0.05, y + h * 0.55), (x + w * 0.14, y + h * 0.35),
               (x + w * 0.23, y + h * 0.55)], fill=(176, 30, 30))
    d.ellipse([x + w * 0.70, y + h * 0.08, x + w * 0.86, y + h * 0.30],
              fill=(150, 150, 150))
    d.ellipse([x + w * 0.78, y + h * 0.22, x + w * 0.96, y + h * 0.46],
              fill=(120, 120, 120))


def scene_kamchatka(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 210, 200))
    d.polygon([(x + w * 0.10, y + h), (x + w * 0.50, y + h * 0.18),
               (x + w * 0.90, y + h)], fill=(91, 74, 63))
    d.polygon([(x + w * 0.42, y + h * 0.32), (x + w * 0.50, y + h * 0.18),
               (x + w * 0.58, y + h * 0.32)], fill=(217, 93, 43))
    d.line([x + w * 0.50, y + h * 0.32, x + w * 0.50, y + h * 0.62,
            x + w * 0.38, y + h * 0.78, x + w * 0.46, y + h],
           fill=(217, 93, 43), width=3)
    d.line([x + w * 0.05, y + h * 0.55, x + w * 0.25, y + h * 0.45,
            x + w * 0.45, y + h * 0.60, x + w * 0.65, y + h * 0.42,
            x + w * 0.85, y + h * 0.55, x + w * 0.98, y + h * 0.48],
           fill=(26, 26, 26), width=2)


def scene_germany(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 224, 208))
    d.rectangle([x + w * 0.15, y + h * 0.45, x + w * 0.85, y + h * 0.85],
                fill=(107, 107, 107))
    d.ellipse([x + w * 0.38, y + h * 0.18, x + w * 0.62, y + h * 0.52],
              fill=(58, 90, 122))
    d.rectangle([x + w * 0.48, y + h * 0.10, x + w * 0.52, y + h * 0.22],
                fill=(58, 90, 122))
    for i in range(5):
        cx = x + w * (0.22 + i * 0.14)
        d.rectangle([cx, y + h * 0.58, cx + w * 0.06, y + h * 0.85],
                    fill=(232, 224, 208))
    d.text((x + w * 0.70, y + h * 0.55), "\u20ac", font=font(SANS_B, 26),
           fill=(201, 162, 39))


def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 35, 64))
    for sx, sy in [(0.15, 0.15), (0.45, 0.10), (0.70, 0.20), (0.88, 0.12),
                   (0.30, 0.28), (0.60, 0.30)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                  fill=(248, 244, 233))
    d.polygon([(x + w * 0.75, y + h), (x + w * 0.88, y + h * 0.25),
               (x + w * 0.94, y + h * 0.25), (x + w * 0.85, y + h)],
              fill=(242, 227, 161))
    d.polygon([(x + w * 0.20, y + h), (x + w * 0.30, y + h * 0.35),
               (x + w * 0.36, y + h * 0.35), (x + w * 0.32, y + h)],
              fill=(242, 227, 161))
    for cx, cy, s in [(0.35, 0.30, 0.06), (0.60, 0.22, 0.05), (0.82, 0.38, 0.06)]:
        px, py = x + w * cx, y + h * cy
        d.line([px - w * s, py, px + w * s, py], fill=(232, 232, 232), width=2)
        d.line([px, py - h * s, px, py + h * s], fill=(232, 232, 232), width=2)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(176, 30, 30))


def scene_mercury(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(15, 15, 26))
    for sx, sy in [(0.10, 0.15), (0.25, 0.08), (0.80, 0.12), (0.92, 0.25),
                   (0.55, 0.08), (0.15, 0.45), (0.88, 0.55)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                  fill=(248, 244, 233))
    d.ellipse([x + w * 0.55, y + h * 0.30, x + w * 0.95, y + h * 0.92],
              fill=(201, 123, 61))
    for cx, cy, r in [(0.68, 0.50, 0.05), (0.78, 0.65, 0.07), (0.86, 0.45, 0.04),
                      (0.70, 0.75, 0.05)]:
        d.ellipse([x + w * (cx - r), y + h * (cy - r),
                   x + w * (cx + r), y + h * (cy + r)], fill=(170, 95, 40))
    d.rectangle([x + w * 0.10, y + h * 0.42, x + w * 0.30, y + h * 0.50],
                fill=(46, 110, 142))
    d.rectangle([x + w * 0.32, y + h * 0.40, x + w * 0.44, y + h * 0.52],
                fill=(192, 192, 192))
    d.rectangle([x + w * 0.46, y + h * 0.42, x + w * 0.66, y + h * 0.50],
                fill=(46, 110, 142))


def scene_wallstreet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 240, 232))
    d.rectangle([x + w * 0.08, y + h * 0.55, x + w * 0.92, y + h * 0.90],
                fill=(74, 74, 74))
    for i in range(4):
        cx = x + w * (0.14 + i * 0.20)
        d.rectangle([cx, y + h * 0.62, cx + w * 0.08, y + h * 0.90],
                    fill=(242, 240, 232))
    d.line([x + w * 0.08, y + h * 0.45, x + w * 0.30, y + h * 0.38,
            x + w * 0.50, y + h * 0.42, x + w * 0.72, y + h * 0.22,
            x + w * 0.92, y + h * 0.12], fill=(46, 125, 50), width=3)
    d.polygon([(x + w * 0.92, y + h * 0.12), (x + w * 0.84, y + h * 0.10),
               (x + w * 0.84, y + h * 0.20)], fill=(46, 125, 50))


def scene_kenya(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 227, 198))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(217, 164, 65))
    d.ellipse([x + w * 0.72, y + h * 0.10, x + w * 0.88, y + h * 0.34],
              fill=(242, 193, 78))
    d.rectangle([x + w * 0.42, y + h * 0.30, x + w * 0.46, y + h * 0.62],
                fill=(74, 58, 38))
    d.polygon([(x + w * 0.28, y + h * 0.30), (x + w * 0.60, y + h * 0.30),
               (x + w * 0.44, y + h * 0.42)], fill=(74, 122, 74))
    d.rectangle([x + w * 0.15, y + h * 0.55, x + w * 0.45, y + h * 0.66],
                fill=(107, 74, 47))
    d.rectangle([x + w * 0.28, y + h * 0.40, x + w * 0.32, y + h * 0.58],
                fill=(107, 74, 47))
    d.rectangle([x + w * 0.55, y + h * 0.55, x + w * 0.85, y + h * 0.66],
                fill=(107, 74, 47))
    d.rectangle([x + w * 0.68, y + h * 0.40, x + w * 0.72, y + h * 0.58],
                fill=(107, 74, 47))


def scene_beach(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 211, 161))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(62, 124, 166))
    d.ellipse([x + w * 0.75, y + h * 0.08, x + w * 0.92, y + h * 0.32],
              fill=(242, 193, 78))
    d.polygon([(x + w * 0.30, y + h * 0.15), (x + w * 0.42, y + h * 0.85),
               (x + w * 0.55, y + h * 0.85), (x + w * 0.48, y + h * 0.15)],
              fill=(232, 93, 61))
    d.line([x + w * 0.38, y + h * 0.45, x + w * 0.50, y + h * 0.45],
           fill=(248, 244, 233), width=3)
    d.line([x + w * 0.05, y + h * 0.68, x + w * 0.95, y + h * 0.68],
           fill=(200, 230, 240), width=2)
    d.line([x + w * 0.05, y + h * 0.84, x + w * 0.95, y + h * 0.84],
           fill=(200, 230, 240), width=2)


def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 26, 26))
    for cx, cy, col in [(0.25, 0.45, (176, 30, 30)), (0.50, 0.55, (232, 197, 71)),
                        (0.75, 0.45, (62, 124, 166))]:
        bx, by = x + w * cx, y + h * cy
        d.rectangle([bx - w * 0.11, by, bx + w * 0.11, by + h * 0.38], fill=col)
        d.arc([bx - w * 0.06, by - h * 0.14, bx + w * 0.06, by + h * 0.06],
              180, 360, fill=col, width=3)
    d.rectangle([x + w * 0.30, y + h * 0.08, x + w * 0.70, y + h * 0.30],
                fill=(248, 244, 233))
    d.text((x + w * 0.38, y + h * 0.11), "$13.1bn", font=font(SANS_B, 13),
           fill=(176, 30, 30))
    for sx, sy, col in [(0.08, 0.12, (232, 197, 71)), (0.90, 0.15, (176, 30, 30)),
                        (0.12, 0.80, (62, 124, 166)), (0.88, 0.82, (232, 197, 71))]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 4, y + h * sy + 4],
                  fill=col)


SCENES = {
    "taiwan": scene_taiwan,
    "spain": scene_spain,
    "blockade": scene_blockade,
    "kunar": scene_kunar,
    "myanmar": scene_myanmar,
    "kamchatka": scene_kamchatka,
    "germany": scene_germany,
    "drones": scene_drones,
    "mercury": scene_mercury,
    "wallstreet": scene_wallstreet,
    "kenya": scene_kenya,
    "beach": scene_beach,
    "blackfriday": scene_blackfriday,
}

# ---------------------------------------------------------------- world map
# Rough continent outlines in (lon, lat). Schematic, drawn in code.
CONTINENTS = [
    # North America
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
     (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
     (-80, 8), (-77, 7), (-80, 10), (-84, 16), (-87, 21), (-90, 21),
     (-91, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25),
     (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44),
     (-60, 47), (-65, 50), (-60, 52), (-55, 52), (-60, 55), (-65, 58),
     (-72, 58), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68),
     (-125, 70), (-140, 70), (-155, 71), (-165, 68), (-168, 66)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
     (-20, 74), (-25, 76), (-35, 78), (-50, 78), (-58, 76), (-62, 72),
     (-58, 64)],
    # South America
    [(-77, 7), (-72, 11), (-64, 10), (-60, 8), (-55, 6), (-51, 4), (-50, 0),
     (-44, -3), (-38, -5), (-35, -8), (-40, -20), (-48, -27), (-52, -32),
     (-57, -38), (-62, -41), (-65, -45), (-68, -50), (-70, -54), (-74, -50),
     (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 0), (-77, 4), (-77, 7)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 28), (-5, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (30, 31), (33, 27), (35, 28), (37, 22), (40, 18), (43, 12),
     (48, 11), (51, 10), (46, 5), (42, 0), (40, -5), (36, -12), (35, -18),
     (32, -25), (28, -32), (20, -35), (16, -30), (12, -18), (12, -8),
     (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-2, 48), (-4, 49), (0, 50),
     (3, 52), (5, 54), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64),
     (12, 66), (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (50, 69),
     (60, 69), (70, 72), (80, 73), (90, 75), (100, 76), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 67),
     (178, 65), (170, 60), (162, 60), (158, 53), (150, 59), (142, 55),
     (140, 50), (135, 44), (130, 42), (127, 40), (122, 38), (120, 32),
     (115, 28), (110, 21), (108, 18), (105, 10), (100, 8), (98, 12),
     (95, 16), (92, 21), (89, 22), (86, 20), (82, 17), (80, 13), (77, 8),
     (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 26), (56, 27),
     (52, 28), (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (33, 36),
     (30, 36), (27, 37), (23, 36), (20, 40), (18, 42), (14, 45), (12, 44),
     (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-3, 50), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
     (141, 41), (142, 44), (144, 44), (143, 42), (141, 39), (140, 36),
     (138, 34), (136, 33), (133, 32), (130, 31)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20), (113, -22)],
    # Indonesia / SE Asia islands
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -4), (135, -4), (138, -6), (141, -8), (136, -3),
     (131, 0), (126, 1), (121, 0), (116, 1), (111, 2), (106, 3), (101, 4),
     (95, 5)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (175, -40),
     (173, -42), (170, -44), (167, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (43, -22), (44, -16)],
]

# Map pin for each illustrated panel: (lon, lat)
PINS = {
    1: (121, 24), 2: (-3, 40), 3: (56, 26), 4: (71, 35), 5: (96, 21),
    6: (158, 53), 7: (10, 51), 8: (35, 50), 9: (-52, 5), 10: (-74, 41),
    11: (38, -1), 12: (-119, 34), 13: (-98, 39),
}


def draw_map(d, x, y, w, h):
    """Schematic world map with numbered pins for panels 1-13."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    lon0, lon1, lat0, lat1 = -180.0, 180.0, 80.0, -60.0

    def proj(lon, lat):
        px = x + (lon - lon0) / (lon1 - lon0) * w
        py = y + (lat0 - lat) / (lat0 - lat1) * h
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    for num, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(248, 244, 233), width=1)
        f = font(SANS_B, 9)
        tw = d.textlength(str(num), font=f)
        d.text((px - tw / 2, py - 6), str(num), font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- panels

def _tag(d, x, y, num, region, label, size):
    r = 8 if size >= 10 else 7
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    f = font(SANS_B, 10 if size >= 10 else 9)
    s = str(num)
    tw = d.textlength(s, font=f)
    d.text((x + r - tw / 2, y + r - 6), s, font=f, fill=(255, 255, 255))
    d.text((x + 2 * r + 5, y + 1), region + " \u00b7 " + label,
           font=font(SANS_B, size), fill=RED)


def draw_lead(d, x, y, w, h, panel):
    num, region, label, headline, deck, key = panel
    SCENES[key](d, x, y, w, 88)
    _tag(d, x, y + 93, num, region, label, 10)
    hf = font(SERIF_B, 21)
    lines = wrap(d, headline, hf, w - 4)[:2]
    yy = draw_lines(d, lines, x, y + 112, hf, INK, 23)
    df = font(SERIF, 13)
    dlines = wrap(d, deck, df, w - 4)[:2]
    draw_lines(d, dlines, x, yy + 3, df, INK, 16)


def draw_small(d, x, y, w, h, panel):
    num, region, label, headline, deck, key = panel
    SCENES[key](d, x, y, w, 62)
    _tag(d, x, y + 66, num, region, label, 9)
    hf = font(SERIF_B, 15)
    lines = wrap(d, headline, hf, w - 4)[:3]
    yy = draw_lines(d, lines, x, y + 84, hf, INK, 17)
    df = font(SERIF, 11)
    dlines = wrap(d, deck, df, w - 4)[:2]
    draw_lines(d, dlines, x, yy + 2, df, INK, 13)


def rule(d, y, x0=14, x1=1010, width=2):
    d.line([x0, y, x1, y], fill=RULE, width=width)


# ---------------------------------------------------------------- build

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.text((14, 14), "THE WORLD IN ONE DAY", font=font(SANS_B, 13), fill=RED)
    right = "40 STORIES \u2022 EVERY CONTINENT \u2022 ALL FROM THIS ONE DAY"
    f = font(SANS, 11)
    d.text((1010 - d.textlength(right, font=f), 15), right, font=f, fill=INK)
    rule(d, 32)

    # Date headline
    date = "Saturday 28 November 2026"
    size = fit_size(d, date, SERIF_B, 72, 996)
    d.text((14, 34), date, font=font(SERIF_B, size), fill=INK)

    # Deck
    f = font(SERIF_I, 15)
    dw = d.textlength(DECK, font=f)
    d.text(((W - dw) / 2, 116), DECK, font=f, fill=INK)
    rule(d, 132)

    # Stat strip
    col_w = 996 / 6
    for i, (num, label) in enumerate(STATS):
        cx = 14 + col_w * i + col_w / 2
        nf = font(SANS_B, 24)
        nw = d.textlength(num, font=nf)
        d.text((cx - nw / 2, 136), num, font=nf, fill=RED)
        lf = font(SANS, 10)
        lw = d.textlength(label, font=lf)
        d.text((cx - lw / 2, 164), label, font=lf, fill=INK)
        if i:
            x = 14 + col_w * i
            d.line([x, 136, x, 174], fill=(200, 192, 170), width=1)
    rule(d, 176)

    # Lead row: 3 panels
    lw, gap = 326, 9
    for i, panel in enumerate(LEADS):
        x = 14 + i * (lw + gap)
        draw_lead(d, x, 180, lw, 186, panel)
        if i:
            d.line([x - 5, 180, x - 5, 366], fill=(200, 192, 170), width=1)
    rule(d, 370)

    # Small rows: 5 panels each
    sw, sgap = 192, 9
    for row, panels in enumerate([SMALL[:5], SMALL[5:]]):
        y = 374 + row * 162
        for i, panel in enumerate(panels):
            x = 14 + i * (sw + sgap)
            draw_small(d, x, y, sw, 158, panel)
            if i:
                d.line([x - 5, y, x - 5, y + 158], fill=(200, 192, 170),
                       width=1)
        rule(d, y + 162)

    # Bottom band: map (left) + ALSO ON (right)
    d.text((14, 706), "WHERE IT HAPPENED",
           font=font(SANS_B, 12), fill=RED)
    d.text((360, 706), "ALSO ON SATURDAY 28 NOVEMBER 2026",
           font=font(SANS_B, 13), fill=INK)
    d.line([352, 704, 352, 954], fill=RULE, width=1)
    draw_map(d, 14, 732, 330, 175)
    d.text((14, 914), "Pins: stories 1\u201313 worldwide.",
           font=font(SANS, 9), fill=GREY)

    col1 = ALSO_ON[:14]
    col2 = ALSO_ON[14:]
    for col_x, items in [(360, col1), (690, col2)]:
        yy = 726
        for j, item in enumerate(items):
            num = 14 + j if col_x == 360 else 28 + j
            nf = font(SANS_B, 13)
            ns = str(num)
            d.text((col_x, yy), ns, font=nf, fill=RED)
            nw = d.textlength(ns, font=nf)
            d.text((col_x + nw + 5, yy), item, font=font(SERIF_B, 14),
                   fill=INK)
            yy += 16

    # DATE CHECK box
    d.rectangle([14, 960, 1010, 984], outline=RED, width=2)
    d.text((22, 966), DATE_CHECK, font=font(SANS_B, 12), fill=RED)

    # Footer
    f = font(SERIF, 10)
    d.text((14, 990), FOOTER, font=f, fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out)


if __name__ == "__main__":
    build()
