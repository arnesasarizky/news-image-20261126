#!/usr/bin/env python3
"""Draw the 26 November 2026 world-news poster: 36 stories, 13 pictured
cards + 23 briefs, 7 regions, world map with numbered pins, DATE CHECK.
Deterministic: seeded RNG, no network, no clock. Run: python3 gen.py
Writes entry.png (1024x1024) in this directory.

Scenes are drawn on a temp image of the card-art size, so no scene can
ever paint outside its own box."""
import math
import random
from PIL import Image, ImageDraw, ImageFont

SEED = 20261126
W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANSB = FONT_DIR + "DejaVuSans-Bold.ttf"

rng = random.Random(SEED)

# ---------------------------------------------------------------- data
# (number, place, category, region, headline, body, source, chip, art)
CARDS = [
    (1, "NEW YORK", "CULTURE", "North America",
     "The parade that never marched",
     "The 100th Macy's Thanksgiving Day Parade moves to Saturday — "
     "the first weather delay in its history.",
     "AP", "CONFIRMED", "parade"),
    (2, "WASHINGTON", "ECONOMY", "North America",
     "US tariffs hit 14 economies",
     "Washington proposes new tariffs on 14 partners, incl. China, the EU, "
     "Japan and India; total US tariffs on China near 45%.",
     "Reuters", "", "tariffs"),
    (3, "RIYADH", "CONFLICT", "Middle East",
     "Missiles over Riyadh",
     "Saudi defences down two Houthi ballistic missiles over the capital; "
     "the Houthis also claim strikes on the Ras Tanura refinery.",
     "AFP", "CLAIM", "missiles"),
    (4, "CAIRO", "DISASTER", "Africa",
     "31 dead in Cairo tanker fire",
     "A fuel tanker overturns and explodes on Cairo's ring road; at least "
     "31 killed and about 21 hurt, the health ministry says.",
     "Reuters", "CONFIRMED", "fire"),
    (5, "KYIV", "CONFLICT", "Europe",
     "Kyiv hit as Ukraine strikes airbase",
     "Russia hits Kyiv with ballistic missiles; Ukraine says it struck five "
     "jets at the Savasleyka airbase in Russia.",
     "Reuters", "CLAIM", "kyiv"),
    (6, "TEHRAN", "CONFLICT", "Middle East",
     "US tells citizens: leave Iran",
     "Washington urges Americans to leave Iran, warning hostilities could "
     "escalate fast as war fears grow across the Gulf.",
     "AP", "", "iran"),
    (7, "TIANGONG", "SPACE", "Asia",
     "First foreigner aboard Tiangong",
     "Pakistan's Muhammad Zeeshan Ali boards China's Tiangong station on "
     "Shenzhou-24 — the first foreign astronaut there.",
     "AP", "CONFIRMED", "space"),
    (8, "MUMBAI", "REMEMBRANCE", "Asia",
     "Mumbai remembers 26/11, 18 years on",
     "India marks 18 years since the 2008 attacks that killed 166; tributes "
     "at the Taj, CST station and across the city.",
     "IANS", "CONFIRMED", "mumbai"),
    (9, "GENEVA", "SPORT", "Europe",
     "Game 3 tonight in Geneva",
     "Gukesh and Sindarov, level at 1-1 after two draws, play Game 3 of the "
     "world title match this evening.",
     "FIDE", "", "chess"),
    (10, "HONIARA", "POLITICS", "Oceania",
     "Solomons treaty under fire",
     "Ex-PM Sogavare attacks the new Australia treaty a day after signing, "
     "calling it a sell-out of sovereignty.",
     "AAP", "", "pacific"),
    (11, "BRUGES", "SPORT", "Europe",
     "Liverpool cruise 3-0 in Bruges",
     "Liverpool win 3-0 at Club Brugge in the Champions League on a night "
     "of European football.",
     "AP", "CONFIRMED", "football"),
    (12, "GAZA CITY", "CONFLICT", "Middle East",
     "Hamas security chief killed",
     "An Israeli strike kills Mohammed Abu al-Ouf, head of Hamas internal "
     "security in northern Gaza.",
     "Reuters", "", "gaza"),
    (13, "NEW YORK", "ECONOMY", "North America",
     "AI sell-off rattles Wall Street",
     "An AI-linked sell-off pushes the Nasdaq near bear market as the new "
     "tariff proposals shake markets.",
     "Reuters", "", "markets"),
]

# (number, headline, source, region, chip)
BRIEFS = [
    (14, "FCC clears SpaceX plan for a million satellites", "Reuters", "North America", ""),
    (15, "Huawei found guilty of stealing US trade secrets", "AP", "North America", ""),
    (16, "Jensen Huang returns as Nvidia chief amid scrutiny", "Reuters", "North America", ""),
    (17, "Nearly 2,000 migrants reach Canary Islands in a day", "AP", "Europe", ""),
    (18, "Leaked data put Russia's troop losses near 500,000", "Reuters", "Europe", "REPORTED"),
    (19, "Kim Jong Un vows more nuclear weapons", "AP", "Asia", ""),
    (20, "Colombia police free dozens of supermarket hostages", "AP", "South America", ""),
    (21, "Spain votes Sunday, with the right favoured", "Reuters", "Europe", ""),
    (22, "Judges suggest dropping Netanyahu corruption charges", "AP", "Middle East", ""),
    (23, "Iran rejects claim it is building chemical weapons", "Reuters", "Middle East", "CLAIM"),
    (24, "Blast near tanker off Dubai; crew safe", "AP", "Middle East", ""),
    (25, "Cyberattack exposes unclassified CIA system data", "AP", "North America", "REPORTED"),
    (26, "Two Libyan soldiers killed in strike on Russian ships", "Reuters", "Africa", ""),
    (27, "Diesel tanker sinks off Ibiza; one sailor dead", "AP", "Europe", ""),
    (28, "Australia passes 20% gas reservation scheme", "Guardian", "Oceania", ""),
    (29, "NZ study maps Alpine Fault's next big quake", "RNZ", "Oceania", ""),
    (30, "Senator Blyth defects to One Nation in shock switch", "Guardian", "Oceania", ""),
    (31, "Dubai Islamic Bank to buy Emirates Islamic in Dh585bn deal", "Reuters", "Middle East", ""),
    (32, "Israel recognises Buenos Aires bombing victims", "AP", "South America", ""),
    (33, "Canada rewrites immigration points system", "CBC", "North America", ""),
    (34, "Georgia marks two years of pro-EU protests", "AP", "Europe", ""),
    (35, "Brent oil jumps 3.5% as Gulf attacks spread", "Reuters", "Middle East", ""),
    (36, "Taliban faces armed challengers on two fronts", "AP", "Asia", ""),
]

REGIONS = [("North America", 8), ("South America", 2), ("Europe", 8),
           ("Africa", 2), ("Middle East", 8), ("Asia", 4), ("Oceania", 4)]

NUMBERS = [("31", "DEAD IN CAIRO FIRE"),
           ("14", "TARIFF ECONOMIES"),
           ("100", "MACY'S PARADE YEARS"),
           ("1,000,000", "SPACEX SATELLITES"),
           ("500,000", "RUSSIAN TROOPS LOST"),
           ("2,000", "CANARY MIGRANTS")]

DATE_CHECK = [
    ("Miss Universe crowned", "Tue 24 Nov"),
    ("Australia–Solomons treaty signed", "Wed 25 Nov"),
    ("Chess Games 1–2 drawn", "24–25 Nov"),
    ("Spain's snap election", "Sun 30 Nov"),
    ("Macy's parade marches", "Sat 28 Nov"),
    ("Earlier tariff rounds", "29 Oct–25 Nov"),
]

# pin (lon, lat) + label nudge for each pictured story
PINS = {1: (-74.0, 40.7, -10, -15), 2: (-77.0, 38.9, -18, 9),
        3: (46.7, 24.7, 5, -15), 4: (31.2, 30.0, -8, 11),
        5: (30.5, 50.4, -5, -15), 6: (51.4, 35.7, 11, -6),
        7: (116.4, 39.9, 3, -15), 8: (72.8, 19.0, 0, 11),
        9: (6.1, 46.2, -17, 2), 10: (160.0, -9.6, 0, -15),
        11: (3.2, 51.2, 9, 10), 12: (34.5, 31.5, 9, 2),
        13: (-74.0, 40.7, 13, 10)}

assert len(CARDS) + len(BRIEFS) == 36
assert [c[0] for c in CARDS] + [b[0] for b in BRIEFS] == list(range(1, 37))
assert sum(v for _, v in REGIONS) == 36
assert len(NUMBERS) == 6

# ---------------------------------------------------------------- helpers
def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def vgrad(d, w, h, top, bottom):
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)

def speckle(d, w, h, n, colours, rmax=2):
    for _ in range(n):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        r = rng.randint(1, rmax)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rng.choice(colours))

def buildings(d, w, h, ybase, heights, col, win=True):
    n = len(heights)
    bw = w / n
    for i, th in enumerate(heights):
        bx0 = i * bw + 1
        bx1 = (i + 1) * bw - 1
        by0 = ybase - th * h
        d.rectangle([bx0, by0, bx1, ybase], fill=col)
        if win:
            wy = by0 + 4
            while wy < ybase - 3:
                wx = bx0 + 3
                while wx < bx1 - 3:
                    if rng.random() < 0.5:
                        d.rectangle([wx, wy, wx + 2, wy + 3],
                                    fill=(255, 220, 120) if rng.random() < 0.7
                                    else (180, 220, 255))
                    wx += 6
                wy += 6

# ---------------------------------------------------------------- scenes
# Every scene draws in local coords (0,0,w,h) on its own temp image.
def scene(d, w, h, kind):
    if kind == "parade":
        vgrad(d, w, h, (58, 72, 110), (150, 170, 205))
        d.ellipse([w * 0.82, h * 0.08, w * 0.94, h * 0.38], fill=(235, 220, 160))
        d.ellipse([w * 0.06, h * 0.10, w * 0.26, h * 0.62], fill=(214, 48, 49))
        d.ellipse([w * 0.10, h * 0.18, w * 0.22, h * 0.54], fill=(240, 120, 110))
        d.rectangle([w * 0.13, h * 0.62, w * 0.19, h * 0.72], fill=(120, 60, 30))
        buildings(d, w, h, h * 0.98, [0.22, 0.34, 0.26, 0.40, 0.28, 0.36],
                  (52, 58, 78))
        d.rectangle([0, h * 0.90, w, h], fill=(70, 66, 60))
        for i in range(14):
            cx = 4 + i * (w - 8) / 14
            d.ellipse([cx, h * 0.92, cx + 5, h * 0.98], fill=(220, 200, 160))
    elif kind == "tariffs":
        vgrad(d, w, h, (24, 48, 84), (60, 96, 140))
        # capitol dome, left third
        d.polygon([(w * 0.04, h), (w * 0.04, h * 0.62), (w * 0.16, h * 0.34),
                   (w * 0.28, h * 0.62), (w * 0.28, h)], fill=(200, 205, 215))
        d.ellipse([w * 0.11, h * 0.22, w * 0.21, h * 0.48], fill=(220, 225, 235))
        d.rectangle([w * 0.155, h * 0.14, w * 0.165, h * 0.24], fill=(220, 225, 235))
        # rising tariff bars, right two thirds
        bars = [8, 14, 20, 26, 34]
        bx = w * 0.40
        bw = w * 0.105
        for i, pct in enumerate(bars):
            bh = pct / 40 * h * 0.62
            x0 = bx + i * (bw + w * 0.012)
            d.rectangle([x0, h * 0.92 - bh, x0 + bw, h * 0.92],
                        fill=(214, 48, 49) if i == 4 else (230, 120, 60))
            lab = str(pct) + "%"
            lw = font(SANSB, 9).getlength(lab)
            d.text((x0 + (bw - lw) / 2, h * 0.92 - bh - 12), lab,
                   font=font(SANSB, 9), fill=(255, 255, 255))
        d.line([(w * 0.34, h * 0.92), (w * 0.98, h * 0.92)], fill=(255, 255, 255), width=2)
        speckle(d, w, h, 30, [(255, 255, 255), (255, 220, 120)])
    elif kind == "missiles":
        vgrad(d, w, h, (12, 16, 34), (90, 40, 30))
        d.ellipse([w * 0.04, h * 0.10, w * 0.14, h * 0.42], fill=(240, 200, 120))
        buildings(d, w, h, h * 0.98, [0.24, 0.42, 0.20, 0.48, 0.28, 0.36],
                  (38, 40, 58))
        d.rectangle([w * 0.62, h * 0.30, w * 0.66, h * 0.98], fill=(60, 62, 80))
        d.polygon([(w * 0.60, h * 0.30), (w * 0.64, h * 0.16), (w * 0.68, h * 0.30)],
                  fill=(60, 62, 80))
        for sx, ex, ey in [(0.10, 0.52, 0.48), (0.88, 0.62, 0.36)]:
            pts = []
            for t in range(0, 21):
                tt = t / 20
                pts.append(((sx + (ex - sx) * tt) * w,
                            h * 0.04 + (ey - 0.04) * tt * h
                            - h * 0.30 * math.sin(math.pi * tt)))
            d.line(pts, fill=(255, 190, 90), width=2)
            cx, cy = ex * w, ey * h
            d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 220, 120))
            for a in range(8):
                ang = a * math.pi / 4
                d.line([(cx, cy), (cx + 11 * math.cos(ang), cy + 11 * math.sin(ang))],
                       fill=(255, 160, 60), width=1)
        speckle(d, w, h, 50, [(255, 255, 255)])
    elif kind == "fire":
        vgrad(d, w, h, (40, 26, 18), (120, 52, 18))
        # smoke, top
        for sx, sy, r in [(0.34, 0.16, 0.10), (0.46, 0.10, 0.12), (0.54, 0.18, 0.09)]:
            d.ellipse([(sx - r) * w, (sy - r / 2) * h, (sx + r) * w, (sy + r / 2) * h],
                      fill=(70, 64, 60))
        # flames, mid-upper (stay inside the box)
        for cx, fh, col in [(0.32, 0.30, (255, 140, 20)), (0.42, 0.38, (255, 190, 40)),
                            (0.52, 0.28, (255, 110, 10)), (0.38, 0.20, (255, 220, 90))]:
            d.polygon([((cx - 0.045) * w, h * 0.62), ((cx - 0.015) * w, h * (0.62 - fh)),
                       ((cx + 0.005) * w, h * (0.62 - fh + 0.10)),
                       ((cx + 0.03) * w, h * (0.62 - fh + 0.16)),
                       ((cx + 0.045) * w, h * 0.62)], fill=col)
        # tanker + road, lower third
        d.rectangle([w * 0.18, h * 0.62, w * 0.52, h * 0.76], fill=(200, 60, 30))
        d.ellipse([w * 0.52, h * 0.62, w * 0.62, h * 0.76], fill=(210, 70, 35))
        d.ellipse([w * 0.22, h * 0.64, w * 0.28, h * 0.74], fill=(230, 230, 230))
        d.rectangle([0, h * 0.78, w, h * 0.92], fill=(52, 50, 48))
        for i in range(9):
            d.rectangle([w * 0.03 + i * w * 0.11, h * 0.84,
                         w * 0.03 + i * w * 0.11 + w * 0.05, h * 0.86],
                        fill=(230, 210, 140))
        speckle(d, w, h, 40, [(255, 200, 90), (255, 120, 40)])
    elif kind == "kyiv":
        vgrad(d, w, h, (30, 38, 66), (120, 110, 130))
        buildings(d, w, h, h * 0.98, [0.28, 0.40, 0.22, 0.46, 0.32, 0.24],
                  (48, 52, 70))
        d.rectangle([w * 0.66, h * 0.52, w * 0.82, h * 0.98], fill=(220, 215, 200))
        d.ellipse([w * 0.69, h * 0.34, w * 0.79, h * 0.56], fill=(240, 190, 60))
        for jx, jy in [(0.08, 0.16), (0.28, 0.26), (0.48, 0.12)]:
            d.polygon([(jx * w, jy * h), ((jx + 0.06) * w, (jy + 0.05) * h),
                       (jx * w, (jy + 0.09) * h)], fill=(30, 30, 36))
            d.line([(jx * w, (jy + 0.04) * h), ((jx - 0.12) * w, (jy + 0.10) * h)],
                   fill=(255, 255, 255), width=2)
        d.ellipse([w * 0.86, h * 0.44, w * 0.94, h * 0.62], fill=(255, 120, 60))
        speckle(d, w, h, 30, [(255, 255, 255)])
    elif kind == "iran":
        vgrad(d, w, h, (70, 40, 26), (170, 110, 60))
        d.ellipse([w * 0.06, h * 0.12, w * 0.20, h * 0.50], fill=(245, 200, 110))
        buildings(d, w, h, h * 0.98, [0.24, 0.36, 0.20, 0.42, 0.28, 0.34],
                  (58, 44, 34))
        d.polygon([(w * 0.62, h * 0.20), (w * 0.82, h * 0.28), (w * 0.62, h * 0.36)],
                  fill=(250, 250, 250))
        d.line([(w * 0.62, h * 0.28), (w * 0.22, h * 0.44)], fill=(255, 255, 255), width=2)
        d.rectangle([w * 0.04, h * 0.80, w * 0.46, h * 0.94], fill=(30, 24, 18))
        d.text((w * 0.06, h * 0.82), "DEPARTURES  →", font=font(SANSB, 10),
               fill=(255, 190, 90))
    elif kind == "space":
        vgrad(d, w, h, (8, 10, 30), (30, 50, 100))
        speckle(d, w, h, 70, [(255, 255, 255), (200, 220, 255)])
        # earth curve along the bottom (clipped by the temp image edge)
        d.ellipse([-w * 0.20, h * 0.82, w * 1.20, h * 1.60], fill=(40, 110, 190))
        d.ellipse([w * 0.02, h * 0.86, w * 0.34, h * 1.05], fill=(70, 160, 90))
        d.ellipse([w * 0.62, h * 0.88, w * 0.96, h * 1.08], fill=(70, 160, 90))
        # station
        cx, cy = w * 0.50, h * 0.34
        d.rectangle([cx - w * 0.13, cy - 5, cx + w * 0.13, cy + 5], fill=(210, 215, 225))
        d.rectangle([cx - w * 0.30, cy - 2, cx - w * 0.14, cy + 2], fill=(40, 90, 180))
        d.rectangle([cx + w * 0.14, cy - 2, cx + w * 0.30, cy + 2], fill=(40, 90, 180))
        d.ellipse([cx - 6, cy - 9, cx + 6, cy + 9], fill=(230, 230, 235))
        d.line([(w * 0.10, h * 0.92), (w * 0.22, h * 0.52)], fill=(255, 180, 80), width=2)
        d.polygon([(w * 0.20, h * 0.46), (w * 0.24, h * 0.54), (w * 0.21, h * 0.57)],
                  fill=(240, 240, 240))
    elif kind == "mumbai":
        vgrad(d, w, h, (90, 60, 90), (200, 140, 110))
        d.ellipse([w * 0.84, h * 0.08, w * 0.96, h * 0.40], fill=(245, 210, 140))
        d.rectangle([w * 0.08, h * 0.48, w * 0.46, h * 0.98], fill=(150, 80, 70))
        d.ellipse([w * 0.22, h * 0.28, w * 0.32, h * 0.52], fill=(170, 100, 85))
        d.rectangle([w * 0.26, h * 0.20, w * 0.28, h * 0.30], fill=(170, 100, 85))
        wx = w * 0.11
        while wx < w * 0.44:
            wy = h * 0.54
            while wy < h * 0.94:
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 220, 140))
                wy += h * 0.13
            wx += w * 0.045
        for i in range(6):
            cx = w * 0.56 + i * w * 0.065
            d.rectangle([cx, h * 0.76, cx + 3, h * 0.90], fill=(240, 230, 210))
            d.ellipse([cx, h * 0.71, cx + 3, h * 0.76], fill=(255, 200, 60))
        d.rectangle([0, h * 0.92, w, h], fill=(60, 40, 40))
        speckle(d, w, h, 30, [(255, 220, 160)])
    elif kind == "chess":
        vgrad(d, w, h, (36, 44, 60), (90, 100, 130))
        cs = h * 0.20
        for r in range(4):
            for c in range(8):
                col = (235, 225, 200) if (r + c) % 2 == 0 else (60, 50, 40)
                d.rectangle([w * 0.05 + c * cs, h * 0.08 + r * cs,
                             w * 0.05 + (c + 1) * cs, h * 0.08 + (r + 1) * cs], fill=col)
        d.rectangle([w * 0.05, h * 0.08, w * 0.05 + 8 * cs, h * 0.08 + 4 * cs],
                    outline=(20, 20, 26), width=2)
        for px, col in [(0.62, (245, 240, 225)), (0.80, (25, 22, 28))]:
            d.ellipse([px * w, h * 0.16, px * w + 13, h * 0.16 + 13], fill=col)
            d.rectangle([px * w + 1, h * 0.16 + 11, px * w + 12, h * 0.16 + 26], fill=col)
            d.rectangle([px * w - 2, h * 0.16 + 24, px * w + 15, h * 0.16 + 29], fill=col)
        d.text((w * 0.56, h * 0.56), "1 – 1", font=font(SANSB, 15), fill=(255, 255, 255))
        speckle(d, w, h, 20, [(255, 255, 255)])
    elif kind == "pacific":
        vgrad(d, w, h, (20, 90, 120), (120, 190, 200))
        for row in range(3):
            yy = h * (0.10 + row * 0.16)
            for xx in range(0, int(w), 22):
                d.arc([xx, yy, xx + 22, yy + 14], 180, 360, fill=(255, 255, 255), width=2)
        d.ellipse([w * 0.16, h * 0.66, w * 0.84, h * 1.02], fill=(220, 190, 130))
        d.ellipse([w * 0.42, h * 0.56, w * 0.62, h * 0.78], fill=(60, 140, 80))
        d.line([(w * 0.52, h * 0.56), (w * 0.52, h * 0.34)], fill=(110, 70, 30), width=3)
        for a, ln in [(-50, 0.14), (-20, 0.17), (10, 0.17), (40, 0.14)]:
            ang = math.radians(a - 90)
            d.line([(w * 0.52, h * 0.34),
                    (w * 0.52 + ln * w * math.cos(ang), h * 0.34 + ln * h * math.sin(ang))],
                   fill=(40, 120, 60), width=2)
        d.rectangle([w * 0.70, h * 0.08, w * 0.94, h * 0.46], fill=(250, 246, 230))
        d.rectangle([w * 0.70, h * 0.08, w * 0.94, h * 0.46], outline=(120, 100, 60), width=1)
        for i in range(3):
            d.line([(w * 0.73, h * (0.16 + i * 0.09)), (w * 0.91, h * (0.16 + i * 0.09))],
                   fill=(90, 90, 90), width=1)
        speckle(d, w, h, 30, [(255, 255, 255)])
    elif kind == "football":
        vgrad(d, w, h, (16, 90, 40), (60, 160, 70))
        for i in range(6):
            if i % 2 == 0:
                d.rectangle([i * w / 6, 0, (i + 1) * w / 6, h], fill=(70, 170, 80))
        d.ellipse([w * 0.18, h * 0.12, w * 0.82, h * 0.88], outline=(255, 255, 255), width=2)
        d.line([(w * 0.50, 0), (w * 0.50, h)], fill=(255, 255, 255), width=2)
        d.rectangle([w * 0.56, h * 0.06, w * 0.96, h * 0.30], fill=(20, 20, 26))
        d.text((w * 0.59, h * 0.10), "LIV 3–0 BRU", font=font(SANSB, 11),
               fill=(255, 220, 90))
        bx, by = w * 0.68, h * 0.52
        d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(250, 250, 250))
        d.polygon([(bx, by - 6), (bx + 6, by - 1), (bx + 4, by + 5), (bx - 4, by + 5),
                   (bx - 6, by - 1)], fill=(30, 30, 30))
        for px, col in [(0.16, (200, 30, 30)), (0.84, (30, 60, 200))]:
            d.ellipse([px * w, h * 0.62, px * w + 9, h * 0.62 + 9], fill=(220, 180, 140))
            d.rectangle([px * w + 1, h * 0.62 + 8, px * w + 8, h * 0.62 + 22], fill=col)
            d.rectangle([px * w + 1, h * 0.62 + 22, px * w + 4, h * 0.62 + 32], fill=(20, 20, 20))
            d.rectangle([px * w + 6, h * 0.62 + 22, px * w + 9, h * 0.62 + 32], fill=(20, 20, 20))
    elif kind == "gaza":
        vgrad(d, w, h, (60, 52, 44), (150, 120, 90))
        buildings(d, w, h, h * 0.98, [0.22, 0.34, 0.18, 0.28, 0.24, 0.20],
                  (66, 58, 48))
        d.polygon([(w * 0.58, h), (w * 0.58, h * 0.56), (w * 0.68, h * 0.42),
                   (w * 0.80, h * 0.58), (w * 0.80, h)], fill=(52, 46, 40))
        for i in range(10):
            dx = w * 0.56 + rng.randint(0, int(w * 0.24))
            dy = h * 0.30 + rng.randint(0, int(h * 0.30))
            d.ellipse([dx, dy, dx + 10, dy + 10], fill=(180, 160, 130))
        d.ellipse([w * 0.05, h * 0.10, w * 0.16, h * 0.42], fill=(240, 200, 120))
        speckle(d, w, h, 50, [(200, 180, 150), (255, 220, 160)])
    elif kind == "markets":
        vgrad(d, w, h, (18, 30, 60), (50, 80, 120))
        pts = []
        for i in range(11):
            pts.append((w * 0.04 + i * w * 0.09, h * 0.16 + i * h * 0.045
                        + rng.randint(-3, 8)))
        d.line(pts, fill=(255, 80, 60), width=3)
        for i in range(8):
            bh = h * (0.14 + i * 0.06)
            x0 = w * 0.05 + i * w * 0.115
            d.rectangle([x0, h * 0.86 - bh, x0 + w * 0.09, h * 0.86],
                        fill=(255, 90, 70))
        d.line([(w * 0.04, h * 0.86), (w * 0.96, h * 0.86)], fill=(255, 255, 255), width=2)
        d.text((w * 0.20, h * 0.04), "▼ NASDAQ", font=font(SANSB, 12), fill=(255, 120, 90))
        d.rectangle([0, h * 0.90, w, h], fill=(10, 14, 24))
        d.text((w * 0.04, h * 0.915), "AI -8.2%   NVDA -6.1%",
               font=font(SANSB, 9), fill=(120, 220, 140))
        speckle(d, w, h, 20, [(255, 255, 255)])

def draw_scene(box_w, box_h, kind):
    """Render one scene on its own image so it can never overflow."""
    tmp = Image.new("RGB", (box_w, box_h), (200, 200, 200))
    scene(ImageDraw.Draw(tmp), box_w, box_h, kind)
    return tmp

# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-65, 60), (-55, 47),
     (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-97, 16), (-105, 20),
     (-115, 28), (-125, 40), (-150, 60), (-168, 66)],
    [(-55, 60), (-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76), (-60, 70)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-75, -20), (-80, -5), (-80, 10)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (43, 12),
     (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (20, -35), (12, -18),
     (9, 4), (-8, 5), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (18, 56), (21, 55),
     (28, 60), (30, 70), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76),
     (130, 72), (160, 70), (178, 66), (162, 60), (158, 52), (142, 50), (140, 40),
     (130, 33), (122, 30), (110, 20), (105, 8), (100, 8), (95, 15), (90, 22),
     (80, 8), (77, 8), (72, 20), (66, 25), (60, 25), (55, 26), (50, 29), (48, 30),
     (43, 12), (35, 36), (30, 36), (26, 40), (23, 36), (19, 42), (12, 44),
     (3, 43), (-2, 37), (-9, 37), (-10, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 52)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 42), (143, 44),
     (141, 45), (140, 40)],
    [(95, 5), (105, -5), (115, -8), (120, -10), (130, -3), (135, -4)],
    [(114, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -12), (126, -14), (122, -17), (114, -22)],
    [(167, -45), (170, -42), (174, -38), (177, -38), (175, -41), (172, -43), (168, -46)],
]

def draw_map(d, box):
    x0, y0, x1, y1 = box
    top, bottom = (168, 208, 232), (140, 185, 220)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(x0, y), (x1, y)], fill=c)
    for lon in range(-150, 181, 30):
        xx = x0 + (lon + 180) / 360 * (x1 - x0)
        d.line([(xx, y0), (xx, y1)], fill=(255, 255, 255), width=1)
    for lat in (-30, 0, 30, 60):
        yy = y0 + (78 - lat) / 136 * (y1 - y0)
        d.line([(x0, yy), (x1, yy)], fill=(255, 255, 255), width=1)
    for poly in CONTINENTS:
        pts = [(x0 + (lon + 180) / 360 * (x1 - x0),
                y0 + (78 - lat) / 136 * (y1 - y0)) for lon, lat in poly]
        d.polygon(pts, fill=(74, 140, 92), outline=(40, 90, 55))
    for num, (lon, lat, dx, dy) in PINS.items():
        px = x0 + (lon + 180) / 360 * (x1 - x0)
        py = y0 + (78 - lat) / 136 * (y1 - y0)
        lx, ly = px + dx, py + dy
        d.line([(px, py), (lx, ly)], fill=(120, 30, 30), width=1)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(178, 34, 34),
                  outline=(255, 255, 255))
        d.ellipse([lx - 9, ly - 9, lx + 9, ly + 9], fill=(178, 34, 34),
                  outline=(255, 255, 255), width=2)
        t = str(num)
        tw = font(SANSB, 10).getlength(t)
        d.text((lx - tw / 2, ly - 7), t, font=font(SANSB, 10), fill=(255, 255, 255))

# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), (247, 241, 227))
    d = ImageDraw.Draw(img)
    ink = (24, 24, 28)
    red = (178, 34, 34)
    navy = (24, 48, 84)

    d.rectangle([4, 4, W - 5, H - 5], outline=(24, 24, 28), width=2)
    d.rectangle([8, 8, W - 9, H - 9], outline=(150, 130, 100), width=1)

    # ---- masthead
    d.rectangle([8, 8, W - 9, 92], fill=(24, 48, 84))
    d.text((16, 12), "THE WORLD IN ONE DAY", font=font(SERIF, 40), fill=(250, 244, 224))
    d.text((16, 58), "THURSDAY 26 NOVEMBER 2026  •  36 STORIES  •  7 REGIONS  •  EVERY ONE DATED TODAY",
           font=font(SANSB, 12), fill=(255, 210, 110))
    d.text((16, 76), "Parade postponed  •  US tariffs on 14 economies  •  Missiles over Riyadh  •  31 dead in Cairo",
           font=font(SANS, 11), fill=(210, 220, 235))

    # ---- lead cards (3 large)
    lead_w, lead_h = 332, 176
    for i, c in enumerate(CARDS[:3]):
        num, place, cat, region, head, body, src, chip, art = c
        x = 8 + i * (lead_w + 6)
        y = 96
        d.rectangle([x, y, x + lead_w, y + lead_h], fill=(255, 255, 255),
                    outline=(120, 110, 90), width=1)
        img.paste(draw_scene(lead_w - 2, 84, art), (x + 1, y + 1))
        d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=red, outline=(255, 255, 255), width=2)
        tw = font(SANSB, 15).getlength(str(num))
        d.text((x + 21 - tw / 2, y + 11), str(num), font=font(SANSB, 15), fill=(255, 255, 255))
        yy = y + 90
        d.text((x + 8, yy), f"{place}  ·  {cat}", font=font(SANSB, 9), fill=red)
        yy += 13
        for ln in wrap(head, font(SANSB, 15), lead_w - 16):
            d.text((x + 8, yy), ln, font=font(SANSB, 15), fill=ink)
            yy += 18
        for ln in wrap(body, font(SANS, 10), lead_w - 16)[:3]:
            d.text((x + 8, yy), ln, font=font(SANS, 10), fill=(50, 50, 55))
            yy += 12
        tag = f"({src})"
        if chip:
            tag += f"  [{chip}]"
        d.text((x + 8, y + lead_h - 14), tag, font=font(SANSB, 9), fill=(90, 90, 95))

    # ---- feature cards (10, two rows of five)
    feat_w, feat_h = 196, 130
    for i, c in enumerate(CARDS[3:]):
        row, col = divmod(i, 5)
        x = 8 + col * (feat_w + 6)
        y = 278 + row * (feat_h + 6)
        num, place, cat, region, head, body, src, chip, art = c
        d.rectangle([x, y, x + feat_w, y + feat_h], fill=(255, 255, 255),
                    outline=(120, 110, 90), width=1)
        img.paste(draw_scene(feat_w - 2, 54, art), (x + 1, y + 1))
        d.ellipse([x + 6, y + 6, x + 26, y + 26], fill=red, outline=(255, 255, 255), width=2)
        tw = font(SANSB, 11).getlength(str(num))
        d.text((x + 16 - tw / 2, y + 8), str(num), font=font(SANSB, 11), fill=(255, 255, 255))
        yy = y + 58
        d.text((x + 6, yy), f"{place} · {cat}", font=font(SANSB, 8), fill=red)
        yy += 11
        for ln in wrap(head, font(SANSB, 11), feat_w - 12)[:2]:
            d.text((x + 6, yy), ln, font=font(SANSB, 11), fill=ink)
            yy += 13
        for ln in wrap(body, font(SANS, 9), feat_w - 12)[:2]:
            d.text((x + 6, yy), ln, font=font(SANS, 9), fill=(50, 50, 55))
            yy += 11
        tag = f"({src})"
        if chip:
            tag += f" [{chip}]"
        d.text((x + 6, y + feat_h - 12), tag, font=font(SANSB, 8), fill=(90, 90, 95))

    # ---- numbers strip
    y = 550
    d.rectangle([8, y, W - 9, y + 40], fill=(178, 34, 34))
    cell = (W - 17) // 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = 8 + i * cell
        if i:
            d.line([(cx, y + 6), (cx, y + 34)], fill=(255, 255, 255), width=1)
        vw = font(SANSB, 20).getlength(val)
        d.text((cx + (cell - vw) / 2, y + 2), val, font=font(SANSB, 20), fill=(255, 255, 255))
        lw = font(SANSB, 8).getlength(lab)
        d.text((cx + (cell - lw) / 2, y + 27), lab, font=font(SANSB, 8), fill=(255, 220, 180))

    # ---- region strip
    y = 594
    d.rectangle([8, y, W - 9, y + 26], fill=(24, 48, 84))
    txt = "REGIONS:  " + "   ·   ".join(f"{name} {n}" for name, n in REGIONS)
    tw = font(SANSB, 11).getlength(txt)
    d.text(((W - tw) / 2, y + 7), txt, font=font(SANSB, 11), fill=(255, 255, 255))

    # ---- map + date check
    y = 626
    d.rectangle([8, y, 696, y + 124], outline=(120, 110, 90), width=1)
    d.text((14, y + 4), "WHERE IT HAPPENED — THE 13 PICTURED STORIES",
           font=font(SANSB, 11), fill=navy)
    draw_map(d, (9, y + 20, 695, y + 123))
    d.rectangle([704, y, W - 9, y + 124], fill=(255, 248, 220),
                outline=(150, 120, 60), width=1)
    d.text((712, y + 4), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=font(SANSB, 10), fill=red)
    yy = y + 21
    for item, when in DATE_CHECK:
        d.text((712, yy), "✕ " + item, font=font(SANS, 9), fill=ink)
        ww = font(SANSB, 9).getlength(when)
        d.text((W - 17 - ww, yy), when, font=font(SANSB, 9), fill=red)
        yy += 15
    d.text((712, yy + 1), "These happened before today — or not yet.",
           font=font(SANS, 9), fill=(90, 80, 60))

    # ---- briefs
    y = 756
    d.rectangle([8, y, W - 9, y + 18], fill=(24, 24, 28))
    d.text((14, y + 3), "ALSO ON THURSDAY 26 NOVEMBER — 23 MORE STORIES",
           font=font(SANSB, 11), fill=(255, 255, 255))
    fnt = font(SANS, 11)
    fntb = font(SANSB, 11)
    for i, b in enumerate(BRIEFS):
        num, head, src, region, chip = b
        col = 0 if i < 12 else 1
        row = i if i < 12 else i - 12
        bx = 8 if col == 0 else 516
        by = 780 + row * 15
        d.text((bx, by), f"{num}.", font=fntb, fill=red)
        tx = bx + 24
        line = head + f"  ({src})"
        if chip:
            line += f" [{chip}]"
        while fnt.getlength(line) > 476 - 24 and len(line) > 10:
            line = line[:-2]
        d.text((tx, by), line, font=fnt, fill=ink)
    d.line([(512, 778), (512, 962)], fill=(180, 170, 150), width=1)

    # ---- footer
    y = 968
    d.line([(8, y), (W - 9, y)], fill=(120, 110, 90), width=1)
    d.text((8, y + 5),
           "Every story here happened, or was first reported, on 26 November 2026.  "
           "REPORTED = as reported  •  CONFIRMED = officially confirmed  •  CLAIM = claimed, not verified",
           font=font(SANSB, 9), fill=ink)
    d.text((8, y + 20),
           "Sources: Reuters · AP · AFP · FIDE · IANS · AAP · Guardian · RNZ · CBC — Original drawings, drawn for this poster.",
           font=font(SANS, 9), fill=(80, 80, 85))
    d.text((8, y + 35), "THE WORLD IN ONE DAY — Thursday 26 November 2026",
           font=font(SANSB, 9), fill=navy)

    # ---- texture: smooth colour wash (many unique colours, low entropy,
    # so the PNG stays in the 280–400 KB band instead of ballooning)
    small = Image.new("RGB", (16, 16))
    spix = small.load()
    for ty in range(16):
        for tx in range(16):
            spix[tx, ty] = (128 + rng.randint(-45, 45),
                            128 + rng.randint(-45, 45),
                            128 + rng.randint(-45, 45))
    wash = small.resize((W, H), Image.BICUBIC)
    img = Image.blend(img, Image.blend(img, wash, 0.5), 0.13)
    img.save("entry.png", optimize=True)
    return img

if __name__ == "__main__":
    build()
    print("entry.png written")
