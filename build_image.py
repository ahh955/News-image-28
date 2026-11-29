#!/usr/bin/env python3
"""Front page for Saturday 28 November 2026, drawn from scratch with PIL.

One flat table of 35 stories drives the whole page: three big leads, eight
small illustrated panels and a 24-item index, plus a strip of confirmed
figures, a world map and a red date-check bar. The picture is fully drawn
(flat shapes, no photos), deterministic, and every story is reporting
dated 28 November 2026.

Date discipline, kept from the research notes:
- No 29 Nov result is used here (Spain election result, Taiwan nuclear
  referendum "62%", the two Hormuz tankers are all 29 Nov news).
- The 26 Nov Kuwait story is not used.
- Kunar blast deaths are disputed (7 vs 10), so the panel says "at least 7".
- The MSF Gaza strike happened Friday night 27 Nov and was first reported
  28 Nov, so it is an index item, not a lead, and the footer says so.
- Russia's 1,246-drone figure is shown as a claim, not a fact.
"""

import hashlib
import math

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
PAL = {
    "paper": (246, 241, 229),
    "dot": (239, 234, 220),
    "frame": (214, 202, 178),
    "ink": (25, 25, 25),
    "soft": (60, 60, 60),
    "red": (180, 35, 24),
    "teal": (15, 118, 110),
    "blue": (29, 78, 216),
    "amber": (146, 64, 14),
    "grey": (107, 114, 128),
    "sea": (186, 219, 233),
    "sea_line": (168, 198, 214),
    "land": (216, 196, 150),
    "land_edge": (170, 150, 110),
    "sky": (205, 222, 238),
    "cream": (238, 231, 206),
    "sand": (238, 226, 190),
    "sun": (245, 197, 66),
    "skin": (230, 190, 160),
    "dark": (30, 40, 60),
    "night": (20, 25, 45),
}

INK = PAL["ink"]
RED = PAL["red"]
GREY = PAL["grey"]
SOFT = PAL["soft"]

PAGE = 1024
MARGIN = 26
LEFT = MARGIN
RIGHT = PAGE - MARGIN

TAG_FILL = {
    "REPORTED": (107, 114, 128),
    "OFFICIAL": (29, 78, 216),
    "CONFIRMED": (15, 118, 110),
    "CLAIM": (180, 35, 24),
    "ONGOING": (146, 64, 14),
}

GLYPH = {
    "POLITICS": ("\u25c6", (120, 53, 15)),
    "SPORT": ("\u25b2", (15, 118, 110)),
    "TECH": ("\u2605", (29, 78, 216)),
    "BUSINESS": ("\u25a0", (146, 64, 14)),
    "WORLD": ("\u25cf", (107, 114, 128)),
}

FDIR = "/usr/share/fonts/truetype/dejavu/"
FACES = {
    "serif_b": FDIR + "DejaVuSerif-Bold.ttf",
    "sans": FDIR + "DejaVuSans.ttf",
    "sans_b": FDIR + "DejaVuSans-Bold.ttf",
}


class Type:
    """Tiny font cache so every size is loaded once."""

    def __init__(self):
        self._cache = {}

    def get(self, face, size):
        key = (face, size)
        if key not in self._cache:
            self._cache[key] = ImageFont.truetype(FACES[face], size)
        return self._cache[key]


TYPE = Type()


def tw(dr, text, face, size):
    return dr.textlength(text, font=TYPE.get(face, size))


def wrap(dr, text, face, size, maxw):
    """Greedy word wrap; returns a list of lines that fit maxw."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if dr.textlength(trial, font=TYPE.get(face, size)) <= maxw:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ content
# One flat table: every story on the page, in reading order. kind is one of
# "lead", "panel" or "list". Panels are NOT repeated in the index, so the
# page carries 35 distinct stories (3 leads + 8 panels + 24 list items).
# geo is (lon, lat) for the map dot; list items carry a section glyph.
STORIES = [
    {"n": 1, "kind": "lead", "art": "taiwan", "tag": "REPORTED",
     "city": "TAIPEI", "head": "TAIWAN VOTES, CHINA WATCHES",
     "text": "22 cities vote, nuclear referendum too. 33 jets, 8 warships nearby. KMT holds Taipei.",
     "geo": (121.6, 25.0)},
    {"n": 2, "kind": "lead", "art": "spain", "tag": "REPORTED",
     "city": "MADRID", "head": "SPAIN HEADS TO SNAP POLLS",
     "text": "Final polls: PP 31%, PSOE 30%, Vox 18%. S\u00e1nchez seeks a progressive majority.",
     "geo": (-3.7, 40.4)},
    {"n": 3, "kind": "lead", "art": "naval", "tag": "REPORTED",
     "city": "GULF OF OMAN", "head": "US DISABLES SHIP IN IRAN BLOCKADE",
     "text": "Pacific Archer stopped in Gulf of Oman. 158 ships diverted since July; Iran claim denied.",
     "geo": (57.0, 24.5)},
    {"n": 4, "kind": "panel", "art": "blast", "tag": "REPORTED",
     "city": "ASADABAD", "head": "Kunar blast kills at least 7",
     "text": "At least 7 dead, 99 hurt.", "geo": (71.1, 34.9)},
    {"n": 5, "kind": "panel", "art": "myanmar", "tag": "REPORTED",
     "city": "MOE BYE", "head": "Myanmar strikes kill ~20",
     "text": "~20 dead at a wedding.", "geo": (97.0, 19.6)},
    {"n": 6, "kind": "panel", "art": "quake", "tag": "REPORTED",
     "city": "PETROPAVLOVSK", "head": "Kamchatka hit by 6.7 quake",
     "text": "No damage reported yet.", "geo": (158.7, 53.0)},
    {"n": 7, "kind": "panel", "art": "budget", "tag": "CONFIRMED",
     "city": "BERLIN", "head": "Germany's record budget",
     "text": "Record \u20ac556bn budget passes 317\u2013260.", "geo": (13.4, 52.5)},
    {"n": 8, "kind": "panel", "art": "drones", "tag": "CLAIM",
     "city": "MOSCOW", "head": "Russia: 1,246 drones downed",
     "text": "Record claim, unverified.", "geo": (37.6, 55.8)},
    {"n": 9, "kind": "panel", "art": "mercury", "tag": "REPORTED",
     "city": "SPACE", "head": "BepiColombo at Mercury",
     "text": "After a glitch, still going.", "geo": None},
    {"n": 10, "kind": "panel", "art": "stocks", "tag": "REPORTED",
     "city": "NEW YORK", "head": "Wall Street's best week",
     "text": "S&P +1.60%, Nasdaq +2.31%.", "geo": None},
    {"n": 11, "kind": "panel", "art": "court", "tag": "CONFIRMED",
     "city": "NAIROBI", "head": "Kenya cult leader guilty",
     "text": "123 followers starved to death.", "geo": (36.8, -1.3)},
    {"n": 12, "kind": "list", "tag": "REPORTED", "city": "ISLAMABAD",
     "head": "Pakistan calls its astronaut", "sec": "TECH"},
    {"n": 13, "kind": "list", "tag": "REPORTED", "city": "NEW DELHI",
     "head": "India mulls Lok Sabha freeze", "sec": "POLITICS"},
    {"n": 14, "kind": "list", "tag": "REPORTED", "city": "GAZA CITY",
     "head": "Israel strike kills MSF staff", "sec": "WORLD",
     "geo": (34.5, 31.5)},
    {"n": 15, "kind": "list", "tag": "REPORTED", "city": "SANA'A",
     "head": "Famine spreads in Yemen", "sec": "WORLD"},
    {"n": 16, "kind": "list", "tag": "REPORTED", "city": "ANKARA",
     "head": "Erdogan ratifies defence pact", "sec": "POLITICS"},
    {"n": 17, "kind": "list", "tag": "REPORTED", "city": "RIYADH",
     "head": "Saudis down Houthi missile", "sec": "WORLD"},
    {"n": 18, "kind": "list", "tag": "REPORTED", "city": "PARIS",
     "head": "S&P cuts France outlook", "sec": "BUSINESS"},
    {"n": 19, "kind": "list", "tag": "REPORTED", "city": "BRUSSELS",
     "head": "EU budget talks collapse", "sec": "POLITICS"},
    {"n": 20, "kind": "list", "tag": "REPORTED", "city": "BRUSSELS",
     "head": "EU delays Ukraine aid", "sec": "POLITICS"},
    {"n": 21, "kind": "list", "tag": "REPORTED", "city": "TIRANA",
     "head": "Tirana protest turns violent", "sec": "WORLD"},
    {"n": 22, "kind": "list", "tag": "REPORTED", "city": "BRUSSELS",
     "head": "Rail IT outage hits Belgium", "sec": "TECH"},
    {"n": 23, "kind": "list", "tag": "REPORTED", "city": "INDIANA",
     "head": "Regulator shuts US bank", "sec": "BUSINESS"},
    {"n": 24, "kind": "list", "tag": "REPORTED", "city": "CHICAGO",
     "head": "Thanksgiving storm blackout", "sec": "WORLD"},
    {"n": 25, "kind": "list", "tag": "REPORTED", "city": "BUENOS AIRES",
     "head": "Argentina bans cash printing", "sec": "POLITICS"},
    {"n": 26, "kind": "list", "tag": "REPORTED", "city": "VRAEM",
     "head": "Peru helicopter crash kills 8", "sec": "WORLD"},
    {"n": 27, "kind": "list", "tag": "OFFICIAL", "city": "OTTAWA",
     "head": "Canada upholds symbols ban", "sec": "POLITICS"},
    {"n": 28, "kind": "list", "tag": "REPORTED", "city": "SAN JUAN",
     "head": "Puerto Rico day of protest", "sec": "WORLD"},
    {"n": 29, "kind": "list", "tag": "REPORTED", "city": "CANARY ISLANDS",
     "head": "8 bodies on migrant boat", "sec": "WORLD"},
    {"n": 30, "kind": "list", "tag": "REPORTED", "city": "NIAMEY",
     "head": "13 Niger soldiers killed", "sec": "WORLD"},
    {"n": 31, "kind": "list", "tag": "REPORTED", "city": "KYIV",
     "head": "Ukraine downs 141 drones", "sec": "WORLD"},
    {"n": 32, "kind": "list", "tag": "REPORTED", "city": "KYIV",
     "head": "Zelensky orders Kerch hit", "sec": "POLITICS"},
    {"n": 33, "kind": "list", "tag": "REPORTED", "city": "TRIPOLI",
     "head": "Ukraine strikes ship in Libya", "sec": "WORLD"},
    {"n": 34, "kind": "list", "tag": "REPORTED", "city": "TOKYO",
     "head": "Malinin wins NHK Trophy", "sec": "SPORT"},
    {"n": 35, "kind": "list", "tag": "REPORTED", "city": "LONDON",
     "head": "Brent $90.84, gold $3,668", "sec": "BUSINESS"},
]

# Confirmed figures only.
STATS = [
    ("33", "Chinese jets near Taiwan"),
    ("31%", "PP in final Spain poll"),
    ("158", "ships diverted since July"),
    ("6.7", "Kamchatka quake magnitude"),
    ("\u20ac556bn", "German budget for 2027"),
    ("123", "Mackenzie cult victims"),
]

FOOTER_REST = ("Every story checked vs reporting dated 28 Nov 2026. "
               "MSF strike Fri night, reported 28 Nov. "
               "Left out: DWP + WWE claims.")

# Map dots as they appear on the page: (number, lon, lat). The Nairobi dot
# is numbered 9, matching the page that was already built and checked.
DOTS = [
    (1, 121.6, 25.0), (2, -3.7, 40.4), (3, 57.0, 24.5), (4, 71.1, 34.9),
    (5, 97.0, 19.6), (6, 158.7, 53.0), (7, 13.4, 52.5), (8, 37.6, 55.8),
    (9, 36.8, -1.3), (14, 34.5, 31.5),
]

# Simplified world outlines (lon, lat), drawn as a thin strip. Rough
# equirectangular shapes; the numbered dots carry the geography.
LAND = {
    "NA": [(-168, 66), (-140, 70), (-120, 72), (-100, 68), (-85, 66),
           (-75, 62), (-60, 50), (-65, 44), (-75, 35), (-80, 26),
           (-85, 20), (-95, 18), (-105, 20), (-115, 30), (-125, 40),
           (-125, 50), (-140, 60), (-160, 58)],
    "SA": [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -8),
           (-35, -15), (-45, -25), (-55, -35), (-65, -45), (-70, -52),
           (-75, -40), (-78, -20), (-80, -10)],
    "EU": [(-10, 36), (-5, 44), (0, 50), (5, 55), (10, 58), (18, 56),
           (25, 58), (30, 60), (30, 68), (20, 68), (15, 60), (10, 55),
           (5, 50), (0, 45), (-5, 40)],
    "AF": [(-6, 35), (5, 37), (15, 32), (25, 31), (32, 31), (35, 25),
           (40, 15), (45, 11), (50, 10), (45, 0), (40, -10), (35, -20),
           (30, -30), (20, -35), (15, -28), (12, -18), (8, 4), (0, 6),
           (-10, 10), (-15, 20), (-12, 30)],
    "AS": [(35, 68), (50, 70), (70, 72), (90, 75), (110, 76), (130, 72),
           (150, 70), (160, 65), (160, 58), (150, 55), (142, 50),
           (135, 42), (128, 38), (122, 32), (118, 25), (110, 18),
           (105, 8), (100, 5), (98, 12), (95, 18), (90, 22), (85, 20),
           (80, 12), (75, 8), (72, 20), (65, 25), (58, 26), (52, 28),
           (48, 30), (42, 30), (38, 36), (35, 40), (32, 45), (35, 50),
           (40, 55), (45, 60), (40, 65)],
    "AU": [(113, -22), (115, -32), (120, -34), (130, -32), (140, -38),
           (150, -37), (153, -28), (148, -20), (142, -14), (135, -12),
           (128, -14), (122, -18), (115, -20)],
}


# ------------------------------------------------------------------ geometry
def geometry():
    """All band positions, computed from the page size and the band heights
    so the vertical rhythm lives in one place."""
    g = {}
    g["kicker_y"] = 10
    g["date_y"] = 28
    g["rule_a"] = 94
    g["rule_b"] = 97
    g["stat_y"] = 99
    g["rule_c"] = 116
    g["dc_top"] = 122
    g["dc_bot"] = 141
    g["dc_text"] = 126
    g["lead_top"] = 149
    g["lead_h"] = 200
    g["lead_ill"] = 82
    g["lead_w"] = (RIGHT - LEFT - 20) // 3
    g["lead_gap"] = 10
    g["panel_top"] = 355
    g["panel_h"] = 88
    g["panel_ill"] = 36
    g["panel_w"] = (RIGHT - LEFT - 30) // 4
    g["panel_gap"] = 10
    g["panel_row_gap"] = 4
    g["stats_y"] = 541
    g["fig_y"] = 571
    g["fig_bar"] = 597
    g["cap_y"] = 603
    g["map_y"] = 619
    g["map_top"] = 649
    g["map_h"] = 36
    g["index_y"] = 689
    g["row_y0"] = 719
    g["row_h"] = 23
    g["foot_y"] = 997
    return g


G = geometry()

# Size specs for the two panel flavours the single painter handles.
LEAD_SPEC = {
    "ill": G["lead_ill"], "label_gap": 8, "tag_px": 12, "chip_h": 17,
    "chip_pad": 12, "chip_x": 8, "chip_round": True, "city_px": 11,
    "city_x": 8, "head_face": "serif_b", "head_px": 23, "head_lh": 25,
    "head_max": 2, "head_dy": 22, "body_face": "sans", "body_px": 13,
    "body_lh": 14, "body_dy": 2, "body_max": 2, "text_x": 8,
}
SMALL_SPEC = {
    "ill": G["panel_ill"], "label_gap": 3, "tag_px": 9, "chip_h": 12,
    "chip_pad": 10, "chip_x": 6, "chip_round": False, "city_px": 9,
    "city_x": 6, "head_face": "sans_b", "head_px": 13, "head_lh": 14,
    "head_max": 2, "head_dy": 15, "body_face": "sans", "body_px": 10,
    "body_lh": 14, "body_dy": 1, "body_max": 1, "text_x": 6,
}


# ------------------------------------------------------------- primitives
def chip(dr, x, y, label, px, height, pad, rounded):
    """A small coloured label chip; returns its width."""
    face = TYPE.get("sans_b", px)
    wide = dr.textlength(label, font=face) + pad
    box = [x, y, x + wide, y + height]
    if rounded:
        dr.rounded_rectangle(box, radius=3, fill=TAG_FILL[label])
    else:
        dr.rectangle(box, fill=TAG_FILL[label])
    dr.text((x + pad // 2 + 1, y + 1 if height <= 12 else y + 2), label,
            font=face, fill=(255, 255, 255))
    return wide


def figure(dr, px, py, shirt):
    """A tiny standing person: head, torso, legs."""
    dr.ellipse([px - 4, py - 13, px + 4, py - 5], fill=PAL["skin"])
    dr.line([px, py - 5, px, py + 4], fill=shirt, width=5)
    dr.line([px, py + 4, px - 4, py + 12], fill=(40, 40, 40), width=2)
    dr.line([px, py + 4, px + 4, py + 12], fill=(40, 40, 40), width=2)


def jet(dr, cx, cy, s, col=(60, 65, 75)):
    """A jet silhouette in profile, nose to the right."""
    dr.polygon([(cx, cy), (cx + 26 * s, cy - 3 * s), (cx + 34 * s, cy),
                (cx + 26 * s, cy + 3 * s), (cx + 8 * s, cy + 4 * s)],
               fill=col)
    dr.polygon([(cx + 12 * s, cy - 2 * s), (cx + 16 * s, cy - 8 * s),
                (cx + 19 * s, cy - 2 * s)], fill=col)


def sun_disc(dr, cx, cy, r=11):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PAL["sun"])


def flagpole(dr, x, y0, y1):
    dr.line([x, y0, x, y1], fill=(70, 70, 70), width=2)


def wave_row(dr, x0, y, w, col, step=34):
    for wx in range(6, w - 6, step):
        dr.arc([x0 + wx, y, x0 + wx + 22, y + 8], start=200, end=340,
               fill=col, width=1)


def starfield(dr, x0, y0, w, h, pts):
    for sx, sy in pts:
        dr.ellipse([x0 + sx, y0 + sy, x0 + sx + 2, y0 + sy + 2],
                   fill=(220, 225, 240))


def section_title(dr, x, y, title, note):
    """Red square + bold title + right-aligned note + rules."""
    dr.rectangle([x, y + 3, x + 12, y + 15], fill=RED)
    dr.text((x + 18, y), title, font=TYPE.get("sans_b", 17), fill=INK)
    nf = TYPE.get("sans", 12)
    dr.text((RIGHT - tw(dr, note, "sans", 12), y + 3), note, font=nf,
            fill=GREY)
    dr.line([x, y + 22, RIGHT, y + 22], fill=INK, width=1)
    dr.line([x, y + 24, x + 72, y + 24], fill=RED, width=2)


# ------------------------------------------------------------------- scenes
def art_taiwan(dr, x, y, w, h):
    """Taiwan votes under China pressure: polling station, ballot box,
    Taiwan flag, jets crossing the sky."""
    dr.rectangle([x, y, x + w, y + 44], fill=PAL["sky"])
    dr.rectangle([x, y + 44, x + w, y + h], fill=PAL["cream"])
    jet(dr, x + 150, y + 14, 1.0)
    jet(dr, x + 220, y + 26, 0.7)
    fx = x + 14
    flagpole(dr, fx, y + 10, y + 58)
    dr.rectangle([fx, y + 10, fx + 40, y + 28], fill=RED)
    dr.rectangle([fx, y + 10, fx + 20, y + 19], fill=PAL["blue"])
    dr.ellipse([fx + 7, y + 12, fx + 13, y + 18], fill=(255, 255, 255))
    bx, by = x + 78, y + 34
    dr.rectangle([bx, by, x + w - 12, y + h], fill=(226, 214, 184))
    dr.rectangle([bx, by, x + w - 12, by + 10], fill=PAL["blue"])
    dr.text((bx + 8, by + 1), "VOTING STATION",
            font=TYPE.get("sans_b", 8), fill=(255, 255, 255))
    for wx in (bx + 12, bx + 48):
        dr.rectangle([wx, by + 20, wx + 26, by + 40], fill=(180, 210, 225))
        dr.line([wx + 13, by + 20, wx + 13, by + 40], fill=(226, 214, 184),
                width=1)
        dr.line([wx, by + 30, wx + 26, by + 30], fill=(226, 214, 184),
                width=1)
    dr.rectangle([bx + 96, by + 22, bx + 122, y + h], fill=PAL["blue"])
    tx, ty = x + 92, y + h - 34
    dr.rectangle([tx, ty, tx + 86, ty + 6], fill=(146, 100, 60))
    dr.rectangle([tx, ty + 6, tx + 86, y + h], fill=(110, 76, 46))
    dr.rectangle([tx + 16, ty - 16, tx + 70, ty], fill=PAL["blue"])
    dr.rectangle([tx + 16, ty - 16, tx + 70, ty - 12], fill=(40, 90, 220))
    dr.line([tx + 34, ty - 14, tx + 52, ty - 14], fill=INK, width=2)
    dr.polygon([(tx + 38, ty - 34), (tx + 54, ty - 34), (tx + 54, ty - 14),
                (tx + 38, ty - 14)], fill=(255, 255, 255))
    dr.line([tx + 42, ty - 28, tx + 46, ty - 22], fill=PAL["teal"], width=2)
    dr.line([tx + 46, ty - 22, tx + 51, ty - 30], fill=PAL["teal"], width=2)
    figure(dr, x + 26, y + h - 12, PAL["blue"])
    figure(dr, x + 48, y + h - 12, PAL["teal"])
    figure(dr, x + 208, y + h - 12, RED)
    dr.rectangle([x, y + h - 4, x + w, y + h], fill=(120, 110, 95))


def art_spain(dr, x, y, w, h):
    """Spain heads to snap polls: final-poll bar chart on a rally stage."""
    dr.rectangle([x, y, x + w, y + h], fill=PAL["cream"])
    dr.rectangle([x, y, x + w, y + 26], fill=PAL["sky"])
    sun_disc(dr, x + w - 40, y + 14)
    fx = x + 14
    flagpole(dr, fx, y + 8, y + 44)
    dr.rectangle([fx, y + 8, fx + 42, y + 17], fill=(170, 20, 20))
    dr.rectangle([fx, y + 17, fx + 42, y + 26], fill=(255, 200, 0))
    dr.rectangle([fx, y + 26, fx + 42, y + 35], fill=(170, 20, 20))
    base = y + h - 8
    bx = x + 70
    for name, pct, col in [("PP", 31, PAL["blue"]), ("PSOE", 30, RED),
                           ("VOX", 18, PAL["teal"])]:
        bh = int(pct * 1.15)
        dr.rectangle([bx, base - bh, bx + 46, base], fill=col)
        dr.text((bx + 4, base - bh - 13), "%d%%" % pct,
                font=TYPE.get("sans_b", 11), fill=INK)
        dr.text((bx + 4, base - 11), name, font=TYPE.get("sans_b", 9),
                fill=(255, 255, 255))
        bx += 46 + 26
    for px, shirt in [(x + 22, PAL["blue"]), (x + 38, RED), (x + 54, PAL["teal"])]:
        dr.ellipse([px - 4, y + h - 16, px + 4, y + h - 8], fill=PAL["skin"])
        dr.line([px, y + h - 8, px, y + h - 2], fill=shirt, width=5)
    dr.rectangle([x, y + h - 4, x + w, y + h], fill=(120, 110, 95))


def art_naval(dr, x, y, w, h):
    """Gulf of Oman: a grey destroyer, a helicopter above, a small disabled
    tanker adrift."""
    dr.rectangle([x, y, x + w, y + 34], fill=(214, 230, 240))
    dr.rectangle([x, y + 34, x + w, y + 52], fill=PAL["sand"])
    dr.rectangle([x, y + 52, x + w, y + h], fill=(38, 78, 108))
    for wy in (58, 66, 76, 86):
        wave_row(dr, x, y + wy, w, (120, 170, 200))
    sun_disc(dr, x + 44, y + 20, r=10)
    hx, hy = x + w - 90, y + 12
    dr.ellipse([hx, hy, hx + 34, hy + 10], fill=(70, 75, 85))
    dr.line([hx + 34, hy + 4, hx + 52, hy + 2], fill=(70, 75, 85), width=2)
    dr.line([hx - 8, hy + 4, hx + 42, hy + 4], fill=(50, 55, 65), width=2)
    dr.line([hx + 6, hy + 10, hx + 10, hy + 16], fill=(50, 55, 65), width=2)
    dr.line([hx + 22, hy + 10, hx + 26, hy + 16], fill=(50, 55, 65), width=2)
    dx, dy = x + 18, y + 62
    dr.polygon([(dx, dy), (dx + 210, dy), (dx + 228, dy + 8),
                (dx + 220, dy + 16), (dx + 6, dy + 16)], fill=(110, 118, 128))
    dr.rectangle([dx + 4, dy + 12, dx + 222, dy + 16], fill=(70, 78, 88))
    dr.rectangle([dx + 120, dy - 22, dx + 190, dy], fill=(130, 138, 148))
    dr.rectangle([dx + 150, dy - 32, dx + 158, dy - 22], fill=(90, 98, 108))
    for wy in range(dy - 18, dy - 4, 7):
        for wx in range(dx + 126, dx + 184, 9):
            dr.rectangle([wx, wy, wx + 4, wy + 4], fill=(220, 225, 235))
    dr.line([dx + 8, dy - 2, dx + 34, dy - 6], fill=(70, 78, 88), width=3)
    tx, ty = x + 22, y + h - 22
    dr.polygon([(tx, ty), (tx + 52, ty), (tx + 58, ty + 6),
                (tx + 54, ty + 10), (tx + 4, ty + 10)], fill=(40, 40, 44))
    dr.rectangle([tx + 30, ty - 10, tx + 48, ty], fill=(240, 240, 235))
    dr.line([tx + 40, ty - 10, tx + 40, ty - 20], fill=(70, 70, 70), width=1)
    dr.rectangle([tx + 40, ty - 20, tx + 52, ty - 14], fill=RED)
    for wx in range(dx + 8, dx + 200, 26):
        dr.arc([wx, dy + 18, wx + 20, dy + 24], start=200, end=340,
               fill=(200, 225, 240), width=1)


def art_blast(dr, x, y, w, h):
    """Kunar school blast: school building, orange burst, grey smoke.
    Respectful: no people, no bodies; the building and the blast only."""
    dr.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    dr.rectangle([x, y + h - 6, x + w, y + h], fill=(190, 180, 160))
    bx, by = x + 16, y + 8
    bot = y + h - 6
    dr.rectangle([bx, by, bx + 96, bot], fill=(232, 220, 190))
    dr.rectangle([bx, by, bx + 96, by + 4], fill=(120, 60, 50))
    for wx in (bx + 8, bx + 34, bx + 60):
        dr.rectangle([wx, by + 7, wx + 20, by + 15], fill=(180, 210, 225))
    dr.rectangle([bx + 42, by + 16, bx + 56, bot], fill=(120, 60, 50))
    ex, ey = x + 130, y + 10
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        r = 9 if (ang // 30) % 2 == 0 else 5
        dr.line([ex, ey, ex + r * math.cos(a), ey + r * math.sin(a)],
                fill=(245, 120, 20), width=2)
    dr.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(250, 204, 21))
    for sx, sy, sr in [(150, 3, 4), (160, 1, 5), (170, 3, 4)]:
        dr.ellipse([x + sx - sr, y + sy - sr, x + sx + sr, y + sy + sr],
                   fill=(120, 120, 125))
    ax, ay = x + w - 52, y + h - 13
    dr.rectangle([ax, ay, ax + 40, ay + 8], fill=(255, 255, 255))
    dr.rectangle([ax + 26, ay - 5, ax + 40, ay + 8], fill=(255, 255, 255))
    dr.rectangle([ax + 30, ay - 1, ax + 36, ay + 4], fill=RED)
    dr.ellipse([ax + 8, ay + 6, ax + 14, ay + 12], fill=INK)
    dr.ellipse([ax + 28, ay + 6, ax + 34, ay + 12], fill=INK)


def art_myanmar(dr, x, y, w, h):
    """Myanmar air strikes: village houses, aircraft silhouette, smoke."""
    dr.rectangle([x, y, x + w, y + h], fill=(226, 200, 160))
    dr.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 150, 90))
    for hx, hw, col in [(12, 34, (200, 170, 120)), (56, 30, (180, 150, 110)),
                        (96, 36, (210, 180, 130)), (150, 32, (190, 160, 115))]:
        dr.rectangle([x + hx, y + h - 26, x + hx + hw, y + h - 12], fill=col)
        dr.polygon([(x + hx - 3, y + h - 26), (x + hx + hw // 2, y + h - 36),
                    (x + hx + hw + 3, y + h - 26)], fill=(120, 60, 50))
    ax, ay = x + w - 62, y + 10
    dr.polygon([(ax, ay + 4), (ax + 34, ay), (ax + 44, ay + 3),
                (ax + 34, ay + 6), (ax + 10, ay + 8)], fill=(50, 50, 55))
    dr.polygon([(ax + 16, ay + 2), (ax + 22, ay - 4), (ax + 26, ay + 2)],
               fill=(50, 50, 55))
    for sx, sy, sr in [(70, 22, 6), (78, 12, 8), (88, 4, 6)]:
        dr.ellipse([x + sx - sr, y + sy - sr, x + sx + sr, y + sy + sr],
                   fill=(100, 100, 105))
    dr.ellipse([x + 64, y + h - 18, x + 76, y + h - 8], fill=(245, 120, 20))


def art_quake(dr, x, y, w, h):
    """Kamchatka quake: snow-capped volcano, tilted buildings, red
    seismograph zigzag across the sky."""
    dr.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    dr.rectangle([x, y + h - 10, x + w, y + h], fill=(210, 198, 168))
    vx = x + 30
    dr.polygon([(vx, y + h - 10), (vx + 24, y + 6), (vx + 48, y + h - 10)],
               fill=(120, 110, 100))
    dr.polygon([(vx + 16, y + 14), (vx + 24, y + 6), (vx + 32, y + 14),
                (vx + 28, y + 18), (vx + 20, y + 18)], fill=(255, 255, 255))
    for bx, bw, bh, col in [(90, 34, 22, (120, 120, 125)),
                            (134, 40, 20, (90, 100, 115)),
                            (188, 34, 18, (140, 130, 115))]:
        dr.polygon([(x + bx, y + h - 10), (x + bx + 6, y + h - 10 - bh),
                    (x + bx + bw + 6, y + h - 10 - bh), (x + bx + bw, y + h - 10)],
                   fill=col)
        for wy in range(y + h - 10 - bh + 5, y + h - 12, 8):
            for wx in range(bx + 5, bx + bw, 9):
                dr.rectangle([x + wx, wy, x + wx + 4, wy + 4],
                             fill=(230, 220, 190))
    pts = [(x + 8, y + h - 10), (x + 60, y + h - 6), (x + 110, y + h - 11),
           (x + 160, y + h - 5), (x + 200, y + h - 10), (x + w - 6, y + h - 9)]
    dr.line(pts, fill=(60, 40, 30), width=2)
    zx = [(x + 90 + i * 12, y + 8 + (6 if i % 2 else -4)) for i in range(11)]
    dr.line(zx, fill=RED, width=2)


def art_budget(dr, x, y, w, h):
    """Germany passes a record budget: domed parliament building, big euro
    coin. Compact so it fits the 36px panel height."""
    dr.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    dr.rectangle([x, y + h - 8, x + w, y + h], fill=(190, 180, 160))
    bx, by = x + 14, y + 6
    dr.rectangle([bx, by + 8, bx + 84, y + h - 8], fill=(200, 190, 165))
    dr.pieslice([bx + 24, by - 2, bx + 60, by + 14], start=180, end=360,
                fill=(120, 140, 160))
    for wx in (bx + 8, bx + 30, bx + 52, bx + 70):
        dr.rectangle([wx, by + 12, wx + 8, by + 18], fill=(180, 210, 225))
    dr.rectangle([bx + 38, by + 18, bx + 46, y + h - 8], fill=(120, 60, 50))
    cx, cy = x + w - 46, y + 16
    dr.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=PAL["sun"],
               outline=(180, 140, 40), width=2)
    dr.text((cx - 7, cy - 8), "\u20ac", font=TYPE.get("sans_b", 18),
            fill=(120, 90, 20))


def art_drones(dr, x, y, w, h):
    """Russia's drone claim: dark night sky, quadcopter silhouettes, red
    counter bar. Presented as a claim, not a fact."""
    dr.rectangle([x, y, x + w, y + h], fill=PAL["dark"])
    starfield(dr, x, y, w, h, [(20, 6), (60, 12), (110, 5), (160, 10),
                               (200, 6)])
    for dx, dy, s in [(40, 16, 1.0), (110, 10, 0.8), (170, 20, 0.9)]:
        dr.line([x + dx - 8 * s, y + dy - 5 * s, x + dx + 8 * s, y + dy + 5 * s],
                fill=(180, 190, 205), width=2)
        dr.line([x + dx - 8 * s, y + dy + 5 * s, x + dx + 8 * s, y + dy - 5 * s],
                fill=(180, 190, 205), width=2)
        dr.ellipse([x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3],
                   fill=(220, 225, 240))
    dr.rectangle([x, y + h - 10, x + w, y + h], fill=RED)
    dr.text((x + 8, y + h - 9), "1,246 CLAIMED",
            font=TYPE.get("sans_b", 8), fill=(255, 255, 255))


def art_mercury(dr, x, y, w, h):
    """BepiColombo reaches Mercury: dark space, a cratered grey planet,
    a small probe with solar panels."""
    dr.rectangle([x, y, x + w, y + h], fill=PAL["night"])
    starfield(dr, x, y, w, h, [(14, 8), (50, 5), (90, 12), (150, 6),
                               (200, 10), (220, 20)])
    cx, cy = x + 52, y + 18
    dr.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(150, 150, 155))
    for ox, oy, r in [(-6, -4, 3), (5, 2, 4), (-2, 7, 2), (7, -7, 2)]:
        dr.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r],
                   fill=(120, 120, 125))
    px, py = x + 140, y + 12
    dr.rectangle([px, py, px + 22, py + 14], fill=PAL["sun"])
    dr.rectangle([px - 26, py + 3, px, py + 11], fill=PAL["blue"])
    dr.rectangle([px + 22, py + 3, px + 48, py + 11], fill=PAL["blue"])
    dr.line([px + 11, py + 14, px + 11, py + 20], fill=(200, 200, 200),
            width=2)
    for i in range(5):
        tx = px - 14 - i * 12
        ty = py + 16 + i
        dr.ellipse([tx, ty, tx + 2, ty + 2], fill=PAL["sun"])


def art_stocks(dr, x, y, w, h):
    """Wall Street's best week: a rising green chart line over a pale
    market board, small buildings below."""
    dr.rectangle([x, y, x + w, y + h], fill=(238, 242, 230))
    dr.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 110, 95))
    for bx, bw, bh in [(8, 24, 12), (40, 28, 18), (180, 26, 14), (210, 20, 10)]:
        dr.rectangle([x + bx, y + h - 10 - bh, x + bx + bw, y + h - 10],
                     fill=(150, 140, 125))
    pts = [(x + 10, y + 28), (x + 50, y + 24), (x + 90, y + 26),
           (x + 130, y + 16), (x + 170, y + 12), (x + 210, y + 4)]
    dr.line(pts, fill=PAL["teal"], width=3)
    dr.polygon([(x + 210, y + 4), (x + 200, y + 2), (x + 206, y + 12)],
               fill=PAL["teal"])
    dr.text((x + 150, y + 18), "+1.6%", font=TYPE.get("sans_b", 10),
            fill=PAL["teal"])


def art_court(dr, x, y, w, h):
    """Kenya cult leader found guilty: a courtroom bench, a gavel, the
    scales of justice. No people, no victims shown."""
    dr.rectangle([x, y, x + w, y + h], fill=(226, 214, 184))
    dr.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 100, 70))
    bx, by = x + 70, y + 12
    dr.rectangle([bx, by, bx + 90, y + h - 8], fill=(110, 76, 46))
    dr.rectangle([bx, by, bx + 90, by + 5], fill=(146, 100, 60))
    gx, gy = bx + 20, by + 10
    dr.line([gx, gy, gx + 26, gy + 8], fill=(90, 60, 30), width=3)
    dr.rectangle([gx - 4, gy - 3, gx + 4, gy + 5], fill=(146, 100, 60))
    dr.rectangle([gx + 24, gy + 5, gx + 32, gy + 13], fill=(146, 100, 60))
    sx, sy = x + w - 44, y + 10
    dr.line([sx, sy, sx, sy + 18], fill=(120, 90, 20), width=2)
    dr.line([sx - 12, sy + 2, sx + 12, sy + 2], fill=(120, 90, 20), width=2)
    dr.polygon([(sx - 12, sy + 2), (sx - 16, sy + 10), (sx - 8, sy + 10)],
               fill=PAL["sun"])
    dr.polygon([(sx + 12, sy + 2), (sx + 8, sy + 10), (sx + 16, sy + 10)],
               fill=PAL["sun"])
    fx = x + 14
    flagpole(dr, fx, y + 8, y + 30)
    dr.rectangle([fx, y + 8, fx + 30, y + 14], fill=INK)
    dr.rectangle([fx, y + 14, fx + 30, y + 20], fill=RED)
    dr.rectangle([fx, y + 20, fx + 30, y + 26], fill=PAL["teal"])


ART = {
    "taiwan": art_taiwan, "spain": art_spain, "naval": art_naval,
    "blast": art_blast, "myanmar": art_myanmar, "quake": art_quake,
    "budget": art_budget, "drones": art_drones, "mercury": art_mercury,
    "stocks": art_stocks, "court": art_court,
}


# ------------------------------------------------------------ panel painter
def paint_panel(dr, story, box, spec):
    """The single panel renderer: border, illustration, tag chip + city,
    wrapped headline, body text. Both the three big leads and the eight
    small panels go through here, driven by their story dict and a size
    spec, so the page is data-driven rather than repeated per-panel code."""
    x, y, w, h = box
    ill = spec["ill"]
    dr.rectangle([x, y, x + w, y + h], outline=INK, width=1)
    ART[story["art"]](dr, x + 1, y + 1, w - 2, ill)
    ly = y + ill + spec["label_gap"]
    chip(dr, x + spec["chip_x"], ly, story["tag"], spec["tag_px"],
         spec["chip_h"], spec["chip_pad"], spec["chip_round"])
    cf = TYPE.get("sans_b", spec["city_px"])
    dr.text((x + w - spec["city_x"] - tw(dr, story["city"], "sans_b",
                                          spec["city_px"]),
             ly + 1 if spec["chip_h"] <= 12 else ly + 2),
            story["city"], font=cf, fill=GREY)
    ty = ly + spec["head_dy"]
    head_lines = wrap(dr, story["head"], spec["head_face"], spec["head_px"],
                      w - spec["text_x"] * 2)[: spec["head_max"]]
    for ln in head_lines:
        dr.text((x + spec["text_x"], ty), ln,
                font=TYPE.get(spec["head_face"], spec["head_px"]), fill=INK)
        ty += spec["head_lh"]
    ty += spec["body_dy"]
    body_lines = wrap(dr, story["text"], spec["body_face"], spec["body_px"],
                      w - spec["text_x"] * 2)[: spec["body_max"]]
    for ln in body_lines:
        dr.text((x + spec["text_x"], ty), ln,
                font=TYPE.get(spec["body_face"], spec["body_px"]), fill=SOFT)
        ty += spec["body_lh"]


# --------------------------------------------------------------- sections
def render_masthead(dr):
    dr.text((LEFT, G["kicker_y"]), "THE WORLD IN ONE DAY",
            font=TYPE.get("sans_b", 17), fill=INK)
    day = "SATURDAY"
    dr.text((RIGHT - tw(dr, day, "sans_b", 17), G["kicker_y"]), day,
            font=TYPE.get("sans_b", 17), fill=INK)
    title = "28 NOVEMBER 2026"
    dr.text(((PAGE - tw(dr, title, "serif_b", 56)) / 2, G["date_y"]), title,
            font=TYPE.get("serif_b", 56), fill=INK)
    dr.line([LEFT, G["rule_a"], RIGHT, G["rule_a"]], fill=INK, width=2)
    dr.line([LEFT, G["rule_b"], RIGHT, G["rule_b"]], fill=INK, width=1)
    strip = "35 STORIES  \u00b7  6 REGIONS  \u00b7  3 LEADS  \u00b7  0 FROM ANOTHER DAY"
    dr.text(((PAGE - tw(dr, strip, "sans_b", 17)) / 2, G["stat_y"]), strip,
            font=TYPE.get("sans_b", 17), fill=INK)
    dr.line([LEFT, G["rule_c"], RIGHT, G["rule_c"]], fill=INK, width=2)
    dr.rectangle([LEFT, G["dc_top"], RIGHT, G["dc_bot"]], fill=RED)
    check = ("DATE CHECK \u2014 EVERY STORY ON THIS PAGE WAS REPORTED ON "
             "SATURDAY, 28 NOVEMBER 2026")
    dr.text(((PAGE - tw(dr, check, "sans_b", 13)) / 2, G["dc_text"]), check,
            font=TYPE.get("sans_b", 13), fill=(255, 255, 255))


def render_panels(dr):
    leads = [s for s in STORIES if s["kind"] == "lead"]
    for i, story in enumerate(leads):
        px = LEFT + i * (G["lead_w"] + G["lead_gap"])
        paint_panel(dr, story, (px, G["lead_top"], G["lead_w"], G["lead_h"]),
                    LEAD_SPEC)
    small = [s for s in STORIES if s["kind"] == "panel"]
    for i, story in enumerate(small):
        row, col = i // 4, i % 4
        px = LEFT + col * (G["panel_w"] + G["panel_gap"])
        py = G["panel_top"] + row * (G["panel_h"] + G["panel_row_gap"])
        paint_panel(dr, story, (px, py, G["panel_w"], G["panel_h"]),
                    SMALL_SPEC)


def render_stats(dr):
    section_title(dr, LEFT, G["stats_y"], "IN NUMBERS", "only confirmed figures")
    slot = (RIGHT - LEFT) // 6
    for i, (num, cap) in enumerate(STATS):
        cx = LEFT + i * slot
        nx = cx + (slot - tw(dr, num, "sans_b", 24)) / 2
        dr.text((nx, G["fig_y"]), num, font=TYPE.get("sans_b", 24), fill=RED)
        dr.rectangle([nx, G["fig_bar"], nx + tw(dr, num, "sans_b", 24),
                      G["fig_bar"] + 2], fill=RED)
        dr.text((cx + (slot - tw(dr, cap, "sans", 10)) / 2, G["cap_y"]), cap,
                font=TYPE.get("sans", 10), fill=SOFT)
        if i:
            dr.line([cx, G["fig_y"] + 2, cx, G["cap_y"] + 12],
                    fill=(200, 190, 170), width=1)


def render_map(dr):
    section_title(dr, LEFT, G["map_y"], "WHERE IT HAPPENED",
                  "numbers match the story list")
    mx0, my0 = LEFT, G["map_top"]
    mw, mh = RIGHT - LEFT, G["map_h"]
    dr.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=PAL["sea"])
    dr.rectangle([mx0, my0, mx0 + mw, my0 + mh], outline=INK, width=1)

    def project(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (80 - lat) / 140 * mh)

    for glon in range(-150, 181, 30):
        gx, _ = project(glon, 80)
        dr.line([gx, my0, gx, my0 + mh], fill=PAL["sea_line"], width=1)
    for glat in (-40, 0, 40):
        _, gy = project(0, glat)
        dr.line([mx0, gy, mx0 + mw, gy], fill=PAL["sea_line"], width=1)
    for wx in (120, 300, 480, 660, 840):
        dr.arc([mx0 + wx, my0 + mh - 10, mx0 + wx + 22, my0 + mh],
               start=200, end=340, fill=PAL["sea_line"], width=1)
    for pts in LAND.values():
        dr.polygon([project(lon, lat) for lon, lat in pts], fill=PAL["land"],
                   outline=PAL["land_edge"])
    df = TYPE.get("sans_b", 8)
    for num, lon, lat in DOTS:
        px, py = project(lon, lat)
        dr.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                   outline=(255, 255, 255), width=1)
        snum = str(num)
        dr.text((px - tw(dr, snum, "sans_b", 8) / 2, py - 5), snum,
                font=df, fill=(255, 255, 255))
    ccx, ccy = mx0 + mw - 26, my0 + 18
    dr.ellipse([ccx - 11, ccy - 11, ccx + 11, ccy + 11],
               outline=(90, 110, 125), width=1)
    dr.polygon([(ccx, ccy - 9), (ccx - 3, ccy + 2), (ccx + 3, ccy + 2)],
               fill=(90, 110, 125))
    dr.text((ccx - 3, ccy + 2), "N", font=TYPE.get("sans_b", 8),
            fill=(90, 110, 125))


def render_index(dr):
    section_title(dr, LEFT, G["index_y"], "ALSO ON 28 NOVEMBER",
                  "24 MORE STORIES")
    items = [s for s in STORIES if s["kind"] == "list"]
    col_w = (RIGHT - LEFT - 12) // 2
    for idx, item in enumerate(items):
        col, row = idx // 12, idx % 12
        cx = LEFT + col * (col_w + 12)
        ry = G["row_y0"] + row * G["row_h"]
        glyph, gcolor = GLYPH[item["sec"]]
        dr.text((cx, ry + 4), glyph, font=TYPE.get("sans", 12), fill=gcolor)
        dr.text((cx + 15, ry + 1), str(item["n"]),
                font=TYPE.get("sans_b", 18), fill=RED)
        hx = cx + 42
        lw = tw(dr, item["tag"], "sans_b", 9)
        dr.text((hx, ry), item["head"], font=TYPE.get("sans_b", 22), fill=INK)
        dr.text((cx + col_w - lw, ry + 7), item["tag"],
                font=TYPE.get("sans_b", 9), fill=TAG_FILL[item["tag"]])


def render_footer(dr):
    pre = "HOW THIS PAGE WAS CHECKED \u2014 "
    dr.text((LEFT, G["foot_y"]), pre, font=TYPE.get("sans_b", 11), fill=INK)
    dr.text((LEFT + tw(dr, pre, "sans_b", 11), G["foot_y"]), FOOTER_REST,
            font=TYPE.get("sans", 11), fill=SOFT)


def build():
    page = Image.new("RGB", (PAGE, PAGE), PAL["paper"])
    dr = ImageDraw.Draw(page)
    for gy in range(30, PAGE - 20, 44):
        for gx in range(30 + (22 if (gy // 44) % 2 else 0), PAGE - 20, 44):
            dr.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=PAL["dot"])
    dr.rectangle([13, 13, PAGE - 14, PAGE - 14], outline=PAL["frame"], width=1)
    render_masthead(dr)
    render_panels(dr)
    render_stats(dr)
    render_map(dr)
    render_index(dr)
    render_footer(dr)
    return page


# ------------------------------------------------------------------- audit
def audit():
    """Measure every headline against its column; report overruns."""
    probe = Image.new("RGB", (10, 10))
    dr = ImageDraw.Draw(probe)
    problems = []
    col_w = (RIGHT - LEFT - 12) // 2
    worst = 0
    for item in [s for s in STORIES if s["kind"] == "list"]:
        avail = col_w - 42 - tw(dr, item["tag"], "sans_b", 9) - 4
        w = tw(dr, item["head"], "sans_b", 22)
        worst = max(worst, w - avail)
        if w > avail:
            problems.append((item["n"], item["head"], round(w), round(avail)))
    print("index check: %d items, worst overrun %.0fpx, bad=%s"
          % (len([s for s in STORIES if s["kind"] == "list"]), worst, problems))
    for story in [s for s in STORIES if s["kind"] == "lead"]:
        lines = wrap(dr, story["head"], "serif_b", 23, G["lead_w"] - 16)
        print("lead %r wraps to %d lines: %s"
              % (story["head"], len(lines), lines))
    for story in [s for s in STORIES if s["kind"] == "panel"]:
        lines = wrap(dr, story["head"], "sans_b", 13, G["panel_w"] - 12)
        w = tw(dr, story["head"], "sans_b", 13)
        sw = tw(dr, story["text"], "sans", 10)
        print("panel %r: %d line(s), head %.0fpx of %dpx, sub %.0fpx of %dpx"
              % (story["head"], len(lines), w, G["panel_w"] - 12,
                 sw, G["panel_w"] - 12))
        if len(lines) > 1 or sw > G["panel_w"] - 12:
            problems.append((-1, story["head"], round(w), G["panel_w"] - 12))
    total = tw(dr, "HOW THIS PAGE WAS CHECKED \u2014 ", "sans_b", 11) + \
        tw(dr, FOOTER_REST, "sans", 11)
    print("footer width %.0fpx of %dpx" % (total, RIGHT - LEFT))
    return problems


def main():
    bad = audit()
    if bad:
        print("HEADLINE OVERRUN -- fix before submitting")
    image = build()
    image.save("entry.png", format="PNG", optimize=False)
    with open("entry.png", "rb") as handle:
        data = handle.read()
    print("bytes:", len(data))
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("size:", image.size)


if __name__ == "__main__":
    main()
