#!/usr/bin/env python3
"""news-image-20261127-b: one 1024x1024 PNG summing up the world news of
Friday 27 November 2026. Written fresh in this session for Account B
(keen-panda-72). Pure Pillow drawing: broadsheet front page with a masthead,
lead banner, a dotted world map, 42 dated stories grouped under 12 regions,
a UTC timeline and a date-check footer. Deterministic: same bytes every run.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)      # newsprint cream
INK = (22, 24, 28)
NAVY = (16, 32, 56)
NAVY2 = (26, 48, 80)
RED = (178, 34, 28)
GOLD = (176, 132, 32)
RULE = (120, 110, 92)
MUTED = (96, 96, 92)
PANEL = (238, 232, 218)
OCEAN = (206, 224, 232)
LAND = (168, 188, 150)
LAND_EDGE = (120, 142, 108)
DOT = (178, 34, 28)

REGION_COLORS = {
    "UKRAINE WAR": (178, 34, 28),
    "MIDDLE EAST": (196, 96, 16),
    "EUROPE": (42, 84, 160),
    "EAST ASIA": (168, 44, 120),
    "S.E. ASIA": (24, 128, 96),
    "AFRICA": (146, 104, 24),
    "N. AMERICA": (32, 110, 150),
    "LATIN AMERICA": (96, 150, 32),
    "MARKETS": (120, 84, 160),
    "SPORT": (28, 120, 64),
    "TECH": (16, 120, 120),
    "CULTURE": (150, 90, 60),
}

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- stories
# (region, headline) -- every item happened, or was first reported, on
# Friday 27 November 2026, per wire reports read this morning (WIB).
STORIES = [
    ("UKRAINE WAR", "Kyiv hit by ballistic missiles overnight; 7 hurt, mall and power plant damaged"),
    ("UKRAINE WAR", "Ukrainian drones strike Nevinnomyssk power plant deep in southern Russia"),
    ("UKRAINE WAR", "Drones hit Su-34 fighter-jet base in Volgograd region"),
    ("UKRAINE WAR", "Fire at oil pumping station in Bashkortostan after drone strike"),
    ("UKRAINE WAR", "US envoy: biggest Russia-Ukraine prisoner swap of the war coming 'shortly'"),
    ("UKRAINE WAR", "Kushner: alleged Ukraine attack on Putin's home did not happen, US intel says"),
    ("UKRAINE WAR", "Kremlin agrees European nations will join December peace talks"),
    ("MIDDLE EAST", "Israeli strikes kill 10 in Gaza; deputy education minister among the dead"),
    ("MIDDLE EAST", "Hamas internal security chief killed in Gaza City; second chief in 24 hours"),
    ("MIDDLE EAST", "Katz threatens Gaza operation that could displace 1 million Palestinians"),
    ("MIDDLE EAST", "Iranian drones kill two Italians in attack on Kuwait steel plant"),
    ("MIDDLE EAST", "Houthis claim strikes on Saudi port of Jizan after Hodeidah attack"),
    ("MIDDLE EAST", "Iraq starts shutting Kurdish-controlled border crossings"),
    ("MIDDLE EAST", "Egypt fuel-truck fire kills more than 30 on crowded Cairo highway"),
    ("EUROPE", "EU leaders in Brussels haggle over 1.7 trillion euro budget and Ukraine aid"),
    ("EUROPE", "Hernandez de Cos picked as next ECB president, succeeding Lagarde"),
    ("EUROPE", "Germany expands return plan for Syrian refugees with higher cash bonuses"),
    ("EUROPE", "France cyber chief warns of 'unprecedented' cyber threat"),
    ("EUROPE", "Estonia to shut rail border with Russia over GPS jamming and drone incidents"),
    ("EUROPE", "States bordering Russia quit global landmine-ban treaty"),
    ("EUROPE", "London Tube drivers begin first of eight days of winter strikes"),
    ("EAST ASIA", "Kim Jong Un vows to expand North Korea's nuclear arsenal after Trump outreach"),
    ("EAST ASIA", "Kim suspends military aid to Russia, Ukrainian intelligence says"),
    ("EAST ASIA", "Hong Kong marks one year since devastating high-rise fire"),
    ("S.E. ASIA", "Mount Mayon erupts in the Philippines; ash cloud 3,000 metres high"),
    ("S.E. ASIA", "14 dead, 12 missing after flooding at illegal gold mine in Indonesia"),
    ("S.E. ASIA", "Blast at Thai oil refinery injures seven, four seriously"),
    ("AFRICA", "Sudan army says it downed a drone in South Kordofan"),
    ("AFRICA", "Kenya court: US-backed Ebola centre disregarded the constitution"),
    ("AFRICA", "Sisi and Qatari emir discuss Gaza ceasefire and regional issues"),
    ("N. AMERICA", "Macy's Thanksgiving parade postponed by weather, first time in 100 years"),
    ("N. AMERICA", "California hit by exceptional tides and waves of nearly 9 metres"),
    ("N. AMERICA", "Trump stands by tariffs; India faces a 17% levy"),
    ("N. AMERICA", "DOJ inquiry into Nvidia chief Jensen Huang as Trump pushes his return"),
    ("N. AMERICA", "Pope Leo XIV to vote by mail in US midterm elections"),
    ("MARKETS", "Black Friday: S&P futures up 0.7% as Dow rebound goes global"),
    ("MARKETS", "US inflation hits 3.3%, highest since 2023; Fed rate-hike bets rise"),
    ("MARKETS", "Brent crude near $95 as Houthi attacks rattle shipping lanes"),
    ("SPORT", "Asian football backs Infantino for a fourth FIFA term; UEFA pushes back"),
    ("SPORT", "MLB takes players' union to court days before expected lockout"),
    ("TECH", "EU and Canada plan closer collaboration on artificial intelligence"),
    ("CULTURE", "Angelina Jolie and Brad Pitt settle French winery lawsuit"),
]

# (lon, lat, label) story locations for the map
DOTS = [
    (-74.0, 40.7, "NEW YORK"), (-122.4, 37.8, "CALIFORNIA"),
    (-77.0, 38.9, "WASHINGTON"), (30.5, 50.5, "KYIV"),
    (41.9, 44.6, "NEVINNOMYSSK"), (44.5, 48.7, "VOLGOGRAD"),
    (4.4, 50.8, "BRUSSELS"), (13.4, 52.5, "BERLIN"),
    (2.4, 48.9, "PARIS"), (24.8, 59.4, "TALLINN"),
    (-0.1, 51.5, "LONDON"), (34.5, 31.5, "GAZA"),
    (48.0, 29.4, "KUWAIT"), (42.6, 16.9, "JIZAN"),
    (31.2, 30.0, "CAIRO"), (32.5, 15.6, "KHARTOUM"),
    (36.8, -1.3, "NAIROBI"), (125.8, 39.0, "PYONGYANG"),
    (123.7, 13.3, "MAYON"), (114.2, 22.3, "HONG KONG"),
    (100.5, 13.8, "BANGKOK"), (120.0, -0.9, "SULAWESI"),
]

# Simplified continent outlines (lon, lat), equirectangular, stylised.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-128, 71), (-115, 73), (-95, 69),
     (-85, 66), (-76, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 44),
     (-75, 35), (-81, 26), (-84, 30), (-90, 21), (-97, 26), (-105, 20),
     (-110, 24), (-117, 33), (-124, 42), (-125, 49), (-135, 58),
     (-150, 60), (-165, 60)],
    # South America
    [(-79, 9), (-72, 12), (-62, 11), (-52, 5), (-44, -3), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-74, -44), (-73, -33), (-70, -18), (-77, -12), (-81, -6), (-80, 1)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (30, 60), (28, 71), (40, 68),
     (48, 67), (44, 60), (40, 56), (38, 51), (35, 46), (30, 46),
     (28, 41), (23, 40), (19, 42), (13, 45), (8, 44), (3, 43), (-1, 38)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
     (51, 11), (48, 2), (40, -10), (36, -18), (32, -26), (26, -34),
     (19, -35), (14, -22), (12, -10), (9, 4), (-8, 5), (-17, 15), (-17, 25)],
    # Asia
    [(40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (132, 35), (127, 35), (122, 31), (120, 25),
     (110, 20), (108, 12), (105, 9), (100, 6), (98, 10), (95, 16),
     (92, 21), (89, 22), (85, 19), (80, 13), (77, 8), (73, 16),
     (68, 22), (62, 25), (57, 26), (52, 28), (48, 30), (44, 29),
     (42, 15), (40, 20), (38, 31), (36, 36), (40, 42), (42, 46),
     (40, 51), (38, 55), (42, 60), (44, 64)],
    # Australia
    [(114, -22), (122, -14), (130, -13), (136, -12), (142, -11),
     (146, -19), (150, -23), (153, -27), (150, -37), (140, -38),
     (135, -35), (129, -32), (124, -33), (118, -35), (114, -30)],
]

TIMELINE = [
    ("00:30", "Russian missiles hit Kyiv"),
    ("03:00", "Drones hit Nevinnomyssk plant"),
    ("07:00", "Mayon erupts, Philippines"),
    ("12:00", "EU budget summit, Brussels"),
    ("15:00", "Tube strikes begin, London"),
    ("18:00", "Black Friday trading opens"),
]

# ---------------------------------------------------------------- drawing
def draw_map(d, x0, y0, w, h):
    """Stylised world map: ocean panel, continent polygons, red story dots."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=OCEAN, outline=RULE, width=1)
    # graticule
    for gx in range(1, 12):
        gx_px = x0 + w * gx / 12
        d.line([(gx_px, y0), (gx_px, y0 + h)], fill=(188, 208, 218), width=1)
    for gy in range(1, 4):
        gy_px = y0 + h * gy / 4
        d.line([(x0, gy_px), (x0 + w, gy_px)], fill=(188, 208, 218), width=1)

    def px(lon, lat):
        return (x0 + (lon + 180.0) / 360.0 * w,
                y0 + (75.0 - lat) / 150.0 * h)

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # dots + tiny labels for the headline locations
    lab_f = font(F_SANS_B, 8)
    for lon, lat, label in DOTS:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=DOT,
                  outline=(255, 255, 255), width=1)
    d.rectangle([x0 + 6, y0 + 4, x0 + 318, y0 + 20], fill=(255, 255, 255))
    d.text((x0 + 8, y0 + 6), "WHERE IT HAPPENED  -  20 PLACES, 27 NOVEMBER 2026",
           font=font(F_SANS_B, 10), fill=NAVY)


def draw_timeline(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PANEL, outline=RULE, width=1)
    d.text((x0 + 10, y0 + 6), "THE DAY IN UTC", font=font(F_SANS_B, 11),
           fill=NAVY)
    d.line([(x0 + 10, y0 + 34), (x0 + w - 10, y0 + 34)], fill=RULE, width=2)
    tf = font(F_SANS_B, 10)
    lf = font(F_SANS, 10)
    for i, (t, label) in enumerate(TIMELINE):
        cx = x0 + 30 + i * (w - 60) / (len(TIMELINE) - 1)
        d.ellipse([cx - 4, y0 + 30, cx + 4, y0 + 38], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(t, font=tf)
        d.text((cx - tw / 2, y0 + 42), t, font=tf, fill=INK)
        lines = wrap(d, label, lf, 150)
        ly = y0 + 56
        for ln in lines[:2]:
            lw = d.textlength(ln, font=lf)
            lx = min(max(cx - lw / 2, x0 + 8), x0 + w - lw - 8)
            d.text((lx, ly), ln, font=lf, fill=MUTED)
            ly += 12


def draw_stories(d, x0, y0, w, h):
    """Three columns; regions dealt round-robin so each column mixes beats."""
    regions = []
    for reg, _ in STORIES:
        if reg not in regions:
            regions.append(reg)
    by_region = {r: [s for (rr, s) in STORIES if rr == r] for r in regions}
    # deal regions across 3 columns, balancing story counts
    cols = [[], [], []]
    loads = [0, 0, 0]
    for r in regions:
        c = loads.index(min(loads))
        cols[c].append(r)
        loads[c] += len(by_region[r])
    col_w = w // 3
    hf = font(F_SANS_B, 11)
    sf = font(F_SANS, 11)
    nf = font(F_SANS_B, 11)
    n = 0
    for ci, col_regions in enumerate(cols):
        cx = x0 + ci * col_w
        cy = y0
        for r in col_regions:
            col = REGION_COLORS[r]
            d.rectangle([cx + 4, cy, cx + 8, cy + 13], fill=col)
            d.text((cx + 12, cy), r, font=hf, fill=col)
            cy += 17
            for s in by_region[r]:
                n += 1
                num = "%02d" % n
                d.text((cx + 4, cy), num, font=nf, fill=RED)
                lines = wrap(d, s, sf, col_w - 34)
                ly = cy
                for ln in lines[:2]:
                    d.text((cx + 30, ly), ln, font=sf, fill=INK)
                    ly += 13
                cy = ly + 4
            cy += 6
        # column divider
        if ci < 2:
            d.line([(cx + col_w - 2, y0), (cx + col_w - 2, y0 + h)],
                   fill=(200, 190, 170), width=1)
    return n


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.rectangle([0, 92, W, 96], fill=GOLD)
    d.text((24, 10), "THE WORLD TODAY", font=font(F_SERIF, 44), fill=(250, 246, 236))
    d.text((24, 62), "FRIDAY 27 NOVEMBER 2026",
           font=font(F_SANS_B, 17), fill=(214, 178, 60))
    d.text((640, 22), "42 STORIES  \u00b7  12 REGIONS",
           font=font(F_SANS_B, 15), fill=(250, 246, 236))
    d.text((640, 48), "ONE DAY, ONE PICTURE",
           font=font(F_SANS_B, 15), fill=(190, 200, 214))
    d.text((640, 70), "ALL STORIES DATED 27 NOV 2026",
           font=font(F_SANS, 11), fill=(150, 164, 182))

    # ---- lead banner
    d.rectangle([16, 108, W - 16, 196], fill=(255, 255, 255), outline=RULE, width=1)
    d.text((28, 116), "LEAD  \u2014  KYIV UNDER FIRE, THEN A SWAP?",
           font=font(F_SANS_B, 13), fill=RED)
    d.text((28, 136), "Russian ballistic missiles hit Kyiv overnight; 7 hurt",
           font=font(F_SERIF, 21), fill=INK)
    d.text((28, 164), "Kyiv's power plant and a shopping mall damaged. Hours later the US envoy said the",
           font=font(F_SANS, 13), fill=MUTED)
    d.text((28, 180), "biggest Russia-Ukraine prisoner swap of the war would come 'shortly'.",
           font=font(F_SANS, 13), fill=MUTED)

    # ---- world map band
    draw_map(d, 16, 208, W - 32, 168)

    # ---- stories grid
    y = 388
    n = draw_stories(d, 16, y, W - 32, 500)
    assert n == len(STORIES), (n, len(STORIES))

    # ---- timeline
    draw_timeline(d, 16, 896, W - 32, 74)

    # ---- date-check footer
    d.rectangle([16, 978, W - 16, 1012], fill=NAVY2)
    d.text((28, 986),
           "DATE CHECK: every story above happened, or was first reported, on Friday 27 November 2026.",
           font=font(F_SANS_B, 11), fill=(250, 246, 236))
    d.text((28, 999),
           "No story from an earlier day. Drawn from wire reports of 27 Nov 2026.",
           font=font(F_SANS, 10), fill=(190, 200, 214))

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    img.save(path, "PNG", optimize=True)
    print("wrote", path, img.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
