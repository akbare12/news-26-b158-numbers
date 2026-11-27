#!/usr/bin/env python3
"""news-image-20261126 b158 (V154) — render entry.png with PIL (build-time only).
Layout V154 (new): masthead; DATE CHECK gold strip; 3 heroes as full-width
horizontal bands (art left / text right, stat pill on kicker row); cards 5x2;
map left + ALSO right; timeline strip; footer. No text is ever drawn on art.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_fonts = {}

def F(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _fonts[key]

def tw(text, font):
    return font.getlength(text)

def wrap(text, font, maxw, maxlines):
    """Greedy wrap; raises if it cannot fit in maxlines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(trial, font) <= maxw:
            cur = trial
        else:
            if not cur:
                raise AssertionError("single word too wide: %r" % w)
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    assert len(lines) <= maxlines, "wrap overflow %r -> %d lines (max %d)" % (text, len(lines), maxlines)
    return lines

# ---- banned stories: may ONLY appear inside DATE CHECK, never elsewhere ----
BANNED = ["Shenzhou", "Cartagena", "Australia", "energy cap", "Huawei", "COP31",
          "Cairo tanker"]
DATE_CHECK = [
    "DATE CHECK \u2014 NOT 26 NOV: COP31 failed 22 Nov \u00b7 Shenzhou-24 launched 25 Nov \u00b7 Cairo tanker blast, 31 dead, 25 Nov",
    "Cartagena hostages freed 25 Nov \u00b7 Australia\u2013Solomon pact 25 Nov \u00b7 UK energy cap +26% 25 Nov \u00b7 Huawei convicted 24 Nov",
]
DATE_CHECK_MUST_NOT = ["tariffs announced", "Ras Tanura", "Riyadh"]

def check_datecheck(lines):
    joined = " ".join(lines)
    for phrase in BANNED:
        assert phrase in joined, "DATE CHECK missing banned phrase: %s" % phrase
    for phrase in DATE_CHECK_MUST_NOT:
        assert phrase not in joined, "DATE CHECK must not contain: %s" % phrase

def check_banned_items(items):
    """items: list of strings (cards/heroes/ALSO). None may hold a banned phrase."""
    for it in items:
        for phrase in BANNED:
            assert phrase not in it, "banned phrase %r in item: %r" % (phrase, it)
        assert "Bangchak" not in it, "Bangchak in item: %r" % it
        assert "third senior Hamas official" not in it.lower(), "bad Hamas phrase: %r" % it
        assert "Brazil wins" not in it, "false Brazil claim: %r" % it
        assert "holds rate" not in it, "false BoK claim: %r" % it

def check_tags(items):
    for it in items:
        assert ("[C]" in it) or ("[R]" in it) or ("[CL]" in it), "missing tag: %r" % it

def check_also(also):
    assert len(also) == 37, "ALSO must be 37 items, got %d" % len(also)
    assert len(set(also)) == len(also), "duplicate ALSO item"
    joined = " | ".join(also)
    for hero_stat in ["$93.8", "60 mph", "14 partners", "100TH", "2M barrels",
                      "STOXX", "$149.30", "113 drones", "77,000", "13 dead"]:
        assert hero_stat not in joined, "hero stat repeated in ALSO: %s" % hero_stat
    for item in also:
        if "25 Nov" in item:
            assert "[CL]" in item, "25 Nov ALSO item must be [CL]: %r" % item
    assert joined.count("Belarus") == 1, "Belarus story twice in ALSO"
    assert "AWACS" not in joined, "AWACS deployment is a 23 Nov story, not 26 Nov"
    assert "Polish airspace" not in joined, "AWACS story is 23 Nov, not 26 Nov"
    assert joined.count("Zelensky") == 1, "Zelensky twice in ALSO"
    assert joined.count("Ras Tanura") == 1, "Ras Tanura must appear exactly 1x"
    assert joined.count("Philadelphia") == 1, "Philadelphia must appear exactly 1x"
    assert joined.count("Kryvyi Rih") == 1, "Kryvyi Rih must appear exactly 1x"
    assert "grandmaster of politics" in joined, "Kushner quote missing"

def check_timeline(labels):
    assert len(set(labels)) == len(labels), "timeline labels not unique: %r" % (labels,)

# ---- content ----
HEROES = [
    dict(kicker="NEW YORK \u00b7 [C]",
         headline="MACY'S 100TH PARADE POSTPONED",
         deck="First weather delay ever as a huge storm grounds the balloons.",
         why="America's most iconic Thanksgiving parade moves to Saturday, and balloon safety rules face a national rethink.",
         stat="100TH \u00b7 GUSTS 60 MPH \u00b7 SAT 28 NOV 08:30 ET",
         color=(29, 78, 216), art="macys"),
    dict(kicker="STRAIT OF HORMUZ \u00b7 [CL]",
         headline="IRGC CLAIMS TWO TANKERS HIT BY MINES",
         deck="Tehran says a supertanker carrying 2M barrels was struck near Khasab.",
         why="The claim widens the Iran war to the world's busiest oil chokepoint; Brent rose to $93.8 a barrel.",
         stat="2M BARRELS \u00b7 BRENT $93.8 (+0.9%)",
         color=(185, 28, 28), art="hormuz"),
    dict(kicker="GLOBAL MARKETS \u00b7 [C]",
         headline="MARKETS REBOUND AFTER TARIFF SALVO",
         deck="STOXX 600 climbs 1.6% and MSCI gains 0.4% as duties look milder than feared.",
         why="Investors judged the 14-partner tariff plan less harsh than feared, easing a feared global trade shock.",
         stat="14 PARTNERS \u00b7 20% CHINA \u00b7 15% EU",
         color=(4, 120, 87), art="tariff"),
]

CARDS = [
    ("01 \u00b7 GAZA [C]", "ISRAEL KILLS HAMAS EDUCATION OFFICIAL",
     "Airstrike on Deir al-Balah flat kills Abu Nada and wife.", "9 KILLED \u00b7 3RD NIGHT"),
    ("02 \u00b7 KYIV [C]", "BALLISTIC MISSILE HITS KYIV MALL",
     "Desnianskyi mall hit as 113 drones swarm the capital.", "7 HURT \u00b7 113 DRONES"),
    ("03 \u00b7 BOGOR [C]", "BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
     "Illegal gold mine floods 100 metres down after heavy rain.", "13 DEAD \u00b7 13 MISSING"),
    ("04 \u00b7 JERUSALEM [R]", "NETANYAHU BRIBE CASE MAY BE DROPPED",
     "Court suggests prosecutors drop Case 4000 bribery charge.", "CASE 4000"),
    ("05 \u00b7 PYONGYANG [C]", "KIM PUSHES TACTICAL NUKES AT PLANT TOUR",
     "Kim presses wider use of tactical nuclear arms.", "NUCLEAR PLANT TOUR"),
    ("06 \u00b7 WASHINGTON [C]", "FCC CLEARS 1M SPACEX ORBITAL SATELLITES",
     "Starmind okayed 25 Nov; first orbital data centres.", "1M SATELLITES"),
    ("07 \u00b7 LONDON [C]", "UK NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show.", "77,000 \u00b7 LOWEST SINCE 1997"),
    ("08 \u00b7 MOSCOW [C]", "RUSSIA OKAYS RECORD MILITARY BUDGET",
     "Biggest post-Soviet defence budget signed off in Moscow.", "RECORD POST-SOVIET"),
    ("09 \u00b7 BANGKOK [C]", "BANGKOK OIL DEPOT BLAST HURTS 7",
     "Depot fire controlled in about 30 minutes; output halted.", "7 HURT \u00b7 OUT IN ~30 MIN"),
    ("10 \u00b7 COLOGNE [C]", "2 HELD OVER GERMAN SYNAGOGUE PLOT",
     "Two Iraqis held in Cologne and Heidelberg over March plot.", "2 SUSPECTS HELD"),
]

ALSO = [
    "Bank of Korea raises rate 0.25pp to 3.25% [C]",
    "ECB picks De Cos as its next chief [C]",
    "Guinea-Bissau delays election to 2028 [C]",
    "WTI crude +0.2% to $83.32 on Thursday [C]",
    "Diesel tanker sinks off Ibiza; 1 killed [C]",
    "Spain heads to the polls on 29 Nov [C]",
    "Bears edge Lions 39-35 on Thanksgiving [C]",
    "Eagles beat Cowboys 39-38 in thriller [C]",
    "Bills beat Chiefs 13-10 [C]",
    "Andy Taylor dies aged 65 [C]",
    "Steelers release Aaron Rodgers [C]",
    "Musk pledges 2 SpaceX shares per child [CL]",
    "Congo Ebola toll: 12,021 cases, 5,904 dead [C]",
    "S&P warns Nvidia board over governance [C]",
    "Eisenkot seals first Israel coalition deal [C]",
    "Merz warns Russia's aims go beyond Ukraine [C]",
    "UK on alert over drone threat to airbases [C]",
    "Norse Atlantic halts all flights [C]",
    "Poundland in administration; 11,000 jobs [C]",
    "Malaysia sues Google for $146m [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky to Moscow [R]",
    "Kushner calls Putin 'grandmaster of politics' [C]",
    "Estonia decides to shut its border [C]",
    "Copernicus confirms longest stretch above 2C [C]",
    "Nvidia halts AI server shipments to 4 nations [R]",
    "US Bitcoin funds hit record $4.94bn [C]",
    "Philadelphia's oldest US parade also cancelled [C]",
    "Houthi claim of Ras Tanura strike, 25 Nov [CL]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Savasleyka jets hit: 3 MiG-31, 2 Su-34 [R]",
    "Saudi defences down 2 missiles, 25 Nov [CL]",
    "NBC to air 2025 parade rerun on Thursday [C]",
    "Balloon rule: no flight over 23 mph wind [C]",
    "Mamdani to miss Saturday parade for surgery [C]",
    "Gold at $3,572 an ounce, down 0.2% [C]",
    "OPEC+ to meet 29 Nov on 2027 output [C]",
]

TIMELINE = [
    ("10:00", "NYC wind warning on"),
    ("12:00", "STOXX +1.6%"),
    ("15:00", "Brent $93.8"),
    ("18:00", "Kyiv mall: 7 hurt"),
    ("21:00", "UK migration: 77,000"),
]

REGIONS = ["USA", "Middle East", "Ukraine", "Indonesia", "Israel", "North Korea",
           "Space", "UK", "Russia", "Thailand", "Germany", "Korea", "EU",
           "Africa", "Spain", "Congo", "Estonia", "Malaysia", "Kenya"]

# ---- art scenes: each drawn on its OWN layer, exactly the art-box size ----
def scene_macys(w, h):
    img = Image.new("RGB", (w, h), (191, 227, 242))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 14], fill=(223, 240, 250))
    for bx, by, bw, bh in [(0, 55, 26, 59), (274, 48, 26, 66), (30, 70, 18, 44)]:
        d.rectangle([bx, by, bx + bw, h], fill=(70, 85, 110))
        for wy in range(by + 8, h - 6, 14):
            d.rectangle([bx + 4, wy, bx + bw - 4, wy + 7], fill=(250, 204, 21))
    d.rectangle([0, 88, w, h], fill=(107, 114, 128))
    d.rectangle([0, 100, w, 104], fill=(250, 204, 21))
    for cx, cy, rx, ry, col in [(72, 48, 26, 30, (220, 38, 38)),
                                 (152, 40, 24, 28, (37, 99, 235)),
                                 (228, 50, 22, 26, (250, 204, 21))]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col, outline=(15, 23, 42))
        d.line([cx, cy + ry, cx - 6, 88], fill=(15, 23, 42), width=1)
        d.line([cx, cy + ry, cx + 6, 88], fill=(15, 23, 42), width=1)
        d.rectangle([cx - 6, 84, cx + 6, 90], fill=(120, 53, 15))
    return img

def scene_hormuz(w, h):
    img = Image.new("RGB", (w, h), (253, 230, 138))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 52], fill=(245, 158, 11))
    d.ellipse([238, 6, 282, 50], fill=(254, 243, 199))
    d.rectangle([0, 52, w, h], fill=(11, 61, 102))
    for wx in range(0, w, 36):
        d.arc([wx, 96, wx + 30, 110], 0, 180, fill=(147, 197, 253))
    d.rectangle([34, 72, 256, 92], fill=(10, 10, 10))
    d.rectangle([196, 48, 236, 72], fill=(10, 10, 10))
    d.rectangle([206, 38, 226, 48], fill=(220, 38, 38))
    for fx, fy, s in [(90, 72, 16), (120, 72, 22), (150, 72, 18)]:
        d.polygon([(fx - s, 72), (fx, 72 - s - 10), (fx + s, 72)], fill=(249, 115, 22))
        d.polygon([(fx - s // 2, 72), (fx, 72 - s), (fx + s // 2, 72)], fill=(250, 204, 21))
    for sx, sy, r in [(110, 34, 12), (132, 26, 15), (156, 34, 11)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(100, 116, 139))
    mx, my = 268, 100
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(10, 10, 10))
    for ang in range(0, 360, 45):
        import math
        x2 = mx + int(12 * math.cos(math.radians(ang)))
        y2 = my + int(12 * math.sin(math.radians(ang)))
        d.line([mx, my, x2, y2], fill=(10, 10, 10), width=2)
    return img

def scene_tariff(w, h):
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for gx in range(20, w, 40):
        d.line([gx, 8, gx, h - 18], fill=(226, 232, 240))
    for gy in range(12, h - 10, 22):
        d.line([12, gy, w - 8, gy], fill=(226, 232, 240))
    d.line([12, h - 18, w - 8, h - 18], fill=(100, 116, 139), width=2)
    d.line([12, 8, 12, h - 18], fill=(100, 116, 139), width=2)
    pts = [(20, 88), (70, 78), (110, 82), (150, 62), (190, 58), (230, 38), (275, 22)]
    d.line(pts, fill=(4, 120, 87), width=4)
    for x, y in pts:
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(4, 120, 87))
    d.polygon([(275, 22), (258, 20), (272, 38)], fill=(4, 120, 87))
    for bx, bh, col in [(40, 18, (148, 163, 184)), (100, 26, (148, 163, 184)),
                        (160, 34, (148, 163, 184)), (220, 52, (4, 120, 87))]:
        d.rectangle([bx, h - 18 - bh, bx + 34, h - 18], fill=col)
    return img

SCENES = {"macys": scene_macys, "hormuz": scene_hormuz, "tariff": scene_tariff}

# ---- world map: continents as lon/lat polygons, equirectangular ----
MAP = dict(x0=8, y0=740, w=490, h=158)
LAND = (183, 201, 168)
OCEAN = (215, 232, 245)

def _proj(lon, lat):
    x = MAP["x0"] + (lon + 170) / 360.0 * MAP["w"]
    y = MAP["y0"] + (85 - lat) / 145.0 * MAP["h"]
    return (x, y)

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-75, 62), (-70, 45), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-95, 19), (-97, 16), (-105, 20), (-115, 28), (-125, 40),
     (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 70), (-30, 76), (-20, 70), (-35, 64)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-55, -35), (-65, -45), (-70, -55), (-75, -40), (-75, -20),
     (-80, -5)],
    # Europe (extended east to lon 50 so Kyiv/Moscow sit on land)
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70),
     (40, 68), (45, 68), (50, 60), (48, 52), (45, 47), (40, 45), (35, 44),
     (30, 46), (28, 44), (23, 40), (20, 40), (18, 42), (12, 44), (8, 44),
     (3, 42), (-2, 37)],
    # Africa
    [(-17, 15), (-15, 27), (-10, 31), (-5, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (35, 20), (40, 12), (43, 10), (48, 11), (51, 12), (45, 0),
     (40, -10), (35, -20), (32, -28), (28, -35), (20, -35), (15, -27),
     (12, -18), (9, -5), (9, 4), (-8, 5), (-15, 10)],
    # Asia
    [(30, 36), (35, 36), (40, 38), (45, 40), (50, 42), (55, 45), (60, 48),
     (65, 50), (70, 55), (75, 60), (80, 65), (90, 70), (100, 72), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 65), (170, 66),
     (178, 65), (170, 60), (162, 58), (158, 52), (150, 59), (142, 55),
     (140, 45), (135, 43), (130, 35), (127, 33), (122, 30), (120, 25),
     (115, 22), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12), (95, 16),
     (92, 21), (88, 22), (85, 20), (80, 15), (78, 8), (75, 10), (72, 20),
     (68, 23), (62, 25), (57, 26), (52, 26), (48, 30), (44, 29), (40, 32),
     (36, 36)],
    # Middle East — closes the gap between Africa and Asia (Levant + Arabia)
    [(30, 31), (36, 36), (40, 32), (44, 29), (48, 30), (52, 26), (57, 26),
     (55, 20), (50, 16), (45, 13), (42, 15), (39, 21), (36, 27), (34, 29),
     (32, 31), (30, 32)],
    # Java — drawn deliberately thick so Bogor sits on land
    [(105, -6), (110, -6.5), (114, -7), (114, -8.5), (108, -8), (105, -7.5)],
    # UK
    [(-5, 50), (-3, 53), (-5, 58), (-2, 58), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (141, 45)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (136, -12), (132, -12), (126, -14),
     (122, -17), (118, -20)],
]

# pins: (number, name, lon, lat, nudge_dx, nudge_dy) — nudges keep crowded
# pins (NYC/Washington, London/Cologne, Gaza/Jerusalem, Kyiv/Moscow) apart
PINS = [
    (1, "NYC", -74, 40.7, 0, 0),
    (2, "LONDON", -0.1, 51.5, 0, 0),
    (3, "GAZA", 34.4, 31.5, 0, 0),
    (4, "KYIV", 30.5, 50.5, 0, 0),
    (5, "MOSCOW", 37.6, 55.8, 5, -3),
    (6, "HORMUZ", 56.5, 26.6, 0, -2),
    (7, "BANGKOK", 100.5, 13.8, 0, 0),
    (8, "BOGOR", 106.8, -6.6, 0, 0),
    (9, "PYONGYANG", 125.8, 39.0, 0, 0),
    (10, "JERUSALEM", 35.2, 31.8, 12, -4),
    (11, "COLOGNE", 7.0, 50.9, 7, -5),
    (12, "WASHINGTON", -77.0, 38.9, -8, 6),
]

def build_land_layer():
    layer = Image.new("RGB", (MAP["w"], MAP["h"]), OCEAN)
    d = ImageDraw.Draw(layer)
    for poly in CONTINENTS:
        pts = [(_proj(lon, lat)[0] - MAP["x0"], _proj(lon, lat)[1] - MAP["y0"])
               for lon, lat in poly]
        d.polygon(pts, fill=LAND)
    return layer

# ---- render ----
NAVY = (14, 27, 46)
GOLD = (242, 194, 48)
INK = (15, 23, 42)
MUTED = (71, 85, 105)

def render():
    # content asserts first (fail before any drawing)
    check_datecheck(DATE_CHECK)
    hero_texts = [h["kicker"] + " " + h["headline"] + " " + h["deck"] + " " + h["why"] + " " + h["stat"] for h in HEROES]
    card_texts = [k + " " + h + " " + d + " " + s for k, h, d, s in CARDS]
    check_banned_items(hero_texts + card_texts + ALSO)
    check_tags([h["kicker"] for h in HEROES] + [c[0] for c in CARDS] + ALSO)
    check_also(ALSO)
    check_timeline([t for t, _ in TIMELINE])
    for h in HEROES:
        assert h["deck"].strip() != h["why"].strip(), "hero deck == WHY"
    assert len(set(REGIONS)) >= 10, "need >=10 regions"
    for lab, txt in TIMELINE:
        assert len(lab + " " + txt) <= 28, "timeline item too long: %r" % (lab + " " + txt)

    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    art_boxes, text_boxes = [], []

    def text(xy, s, font, fill, box, label=""):
        """Draw text, asserting its bbox stays inside box with >=2px margin."""
        x, y = xy
        bbox = d.textbbox((x, y), s, font=font)
        assert bbox[0] >= box[0] + 2 and bbox[1] >= box[1] + 2, \
            "text %r escapes box left/top: %s vs %s" % (label or s[:20], bbox, box)
        assert bbox[2] <= box[2] - 2 and bbox[3] <= box[3] - 2, \
            "text %r escapes box right/bottom: %s vs %s" % (label or s[:20], bbox, box)
        d.text((x, y), s, font=font, fill=fill)
        text_boxes.append(bbox)
        return bbox

    # masthead
    d.rectangle([0, 0, W, 62], fill=NAVY)
    text((16, 12), "THE WORLD IN ONE DAY", F(34, True), (255, 255, 255), (0, 0, 620, 62), "masthead")
    twr = tw("THURSDAY 26 NOVEMBER 2026", F(19, True))
    text((W - 16 - twr, 10), "THURSDAY 26 NOVEMBER 2026", F(19, True), GOLD, (620, 0, W, 62), "date")
    twr2 = tw("50 STORIES \u00b7 10 REGIONS \u00b7 $100 TOP-50", F(12, True))
    text((W - 16 - twr2, 38), "50 STORIES \u00b7 10 REGIONS \u00b7 $100 TOP-50", F(12, True), (255, 255, 255), (620, 0, W, 62), "mast-sub")

    # DATE CHECK strip (gold), 2 lines
    d.rectangle([0, 62, W, 102], fill=GOLD)
    for i, line in enumerate(DATE_CHECK):
        assert tw(line, F(13, True)) <= W - 32, "DATE CHECK line too wide: %r" % line
        text((16, 65 + i * 18), line, F(13, True), INK, (0, 62, W, 102), "datecheck%d" % i)

    # heroes: full-width bands, art left (own layer), text right
    for i, h in enumerate(HEROES):
        y0 = 104 + i * 120
        y1 = y0 + 120
        box = (0, y0, W, y1)
        d.rectangle([0, y0, W, y1], fill=(255, 255, 255))
        d.line([0, y1 - 1, W, y1 - 1], fill=(226, 232, 240))
        art = SCENES[h["art"]](300, 114)
        assert art.size == (300, 114), "art layer size wrong"
        img.paste(art, (8, y0 + 3))
        art_boxes.append((8, y0 + 3, 308, y0 + 117))
        tx0, tx1 = 318, 1016
        # stat pill on kicker row, right-aligned
        stat = h["stat"]
        sw = tw(stat, F(12, True)) + 16
        pill = (tx1 - sw, y0 + 4, tx1, y0 + 22)
        d.rounded_rectangle(pill, radius=8, fill=NAVY)
        text((tx1 - sw + 8, y0 + 6), stat, F(12, True), (255, 255, 255),
             (pill[0], pill[1], pill[2], pill[3]), "hero%d-stat" % i)
        assert tw(h["kicker"], F(13, True)) + 12 < (tx1 - sw) - tx0, "kicker collides with stat pill"
        text((tx0, y0 + 5), h["kicker"], F(13, True), h["color"], box, "hero%d-kicker" % i)
        hl = wrap(h["headline"], F(20, True), tx1 - tx0, 1)
        text((tx0, y0 + 24), hl[0], F(20, True), INK, box, "hero%d-head" % i)
        deck_lines = wrap(h["deck"], F(13), tx1 - tx0, 2)
        for j, ln in enumerate(deck_lines):
            text((tx0, y0 + 50 + j * 16), ln, F(13), (30, 41, 59), box, "hero%d-deck%d" % (i, j))
        why_lines = wrap("WHY IT MATTERS: " + h["why"], F(12), tx1 - tx0, 2)
        for j, ln in enumerate(why_lines):
            text((tx0, y0 + 84 + j * 15), ln, F(12), MUTED, box, "hero%d-why%d" % (i, j))

    # cards 5 x 2
    cw, ch, gap = 195, 116, 8
    for idx, (kick, head, deck, stat) in enumerate(CARDS):
        r, c = divmod(idx, 5)
        x0 = 8 + c * (cw + gap)
        y0 = 470 + r * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch
        box = (x0, y0, x1, y1)
        d.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=(255, 255, 255), outline=(203, 213, 225))
        d.rectangle([x0 + 4, y0, x1 - 4, y0 + 4], fill=(14, 27, 46))
        assert tw(kick, F(11, True)) <= cw - 12, "card kicker too wide: %r" % kick
        text((x0 + 6, y0 + 8), kick, F(11, True), (29, 78, 216), box, "card%d-kick" % idx)
        head_lines = wrap(head, F(13, True), cw - 12, 2)
        for j, ln in enumerate(head_lines):
            text((x0 + 6, y0 + 26 + j * 16), ln, F(13, True), INK, box, "card%d-head%d" % (idx, j))
        deck_lines = wrap(deck, F(11), cw - 12, 2)
        for j, ln in enumerate(deck_lines):
            text((x0 + 6, y0 + 60 + j * 14), ln, F(11), (30, 41, 59), box, "card%d-deck%d" % (idx, j))
        assert tw(stat, F(11, True)) <= cw - 12, "card stat too wide: %r" % stat
        text((x0 + 6, y0 + 94), stat, F(11, True), (185, 28, 28), box, "card%d-stat" % idx)

    # map panel (left) + ALSO panel (right)
    d.rounded_rectangle([8, 718, 498, 934], radius=4, fill=(255, 255, 255), outline=(203, 213, 225))
    text((16, 722), "WORLD MAP \u2014 12 PINS", F(12, True), NAVY, (8, 718, 498, 934), "map-head")
    land = build_land_layer()
    img.paste(land, (MAP["x0"], MAP["y0"]))
    pin_r = 6
    pin_centers = []
    for num, name, lon, lat, dx, dy in PINS:
        cx, cy = _proj(lon, lat)
        cx, cy = int(round(cx)) + dx, int(round(cy)) + dy
        # PIXEL check: pin centre must sit on drawn land
        lx, ly = cx - MAP["x0"], cy - MAP["y0"]
        assert 0 <= lx < MAP["w"] and 0 <= ly < MAP["h"], "pin off map: %s" % name
        assert land.getpixel((lx, ly)) == LAND, "pin %s centre not on land (pixel %s)" % (name, land.getpixel((lx, ly)))
        assert cx - pin_r >= MAP["x0"] + 2 and cx + pin_r <= MAP["x0"] + MAP["w"] - 2, "pin %s escapes map x" % name
        assert cy - pin_r >= MAP["y0"] + 2 and cy + pin_r <= MAP["y0"] + MAP["h"] - 2, "pin %s escapes map y" % name
        pin_centers.append((cx, cy))
        d.ellipse([cx - pin_r, cy - pin_r, cx + pin_r, cy + pin_r], fill=(220, 38, 38), outline=(255, 255, 255))
        num_s = str(num)
        nw = tw(num_s, F(7, True))
        assert nw <= 14, "pin number too wide: %s" % num_s
        d.text((cx - nw / 2, cy - 5), num_s, font=F(7, True), fill=(255, 255, 255))
    for a in range(len(pin_centers)):
        for b in range(a + 1, len(pin_centers)):
            ax, ay = pin_centers[a]
            bx, by = pin_centers[b]
            dist = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
            assert dist >= 2 * pin_r + 1, "pins %d and %d overlap (%.1fpx)" % (a + 1, b + 1, dist)
    leg1 = "1 NYC \u00b7 2 LONDON \u00b7 3 GAZA \u00b7 4 KYIV \u00b7 5 MOSCOW \u00b7 6 HORMUZ"
    leg2 = "7 BANGKOK \u00b7 8 BOGOR \u00b7 9 PYONGYANG \u00b7 10 JERUSALEM \u00b7 11 COLOGNE \u00b7 12 WASHINGTON"
    for j, leg in enumerate([leg1, leg2]):
        assert tw(leg, F(9)) <= 490 - 16, "map legend too wide"
        text((16, 904 + j * 13), leg, F(9), INK, (8, 718, 498, 934), "map-leg%d" % j)

    # ALSO panel: 2 columns, 19 + 18 items, 9px font
    d.rounded_rectangle([506, 718, 1016, 934], radius=4, fill=(255, 255, 255), outline=(203, 213, 225))
    text((514, 722), "ALSO TODAY \u2014 37 MORE STORIES", F(12, True), NAVY, (506, 718, 1016, 934), "also-head")
    col_w = 246
    for idx, item in enumerate(ALSO):
        col = 0 if idx < 19 else 1
        row = idx if idx < 19 else idx - 19
        x = 514 + col * 252
        y = 740 + row * 10
        assert tw(item, F(9)) <= col_w, "ALSO item too wide (%dpx): %r" % (tw(item, F(9)), item)
        text((x, y), item, F(9), INK, (506, 718, 1016, 934), "also%d" % idx)

    # timeline strip: unique time labels, each item <=28 chars
    d.rectangle([0, 942, W, 982], fill=(241, 245, 249))
    text((8, 954), "TIMELINE", F(11, True), NAVY, (0, 942, W, 982), "tl-head")
    for i, (lab, txt) in enumerate(TIMELINE):
        s = lab + " \u00b7 " + txt
        x = 120 + i * 180
        assert tw(s, F(11)) <= 172, "timeline item too wide: %r" % s
        text((x, 954), s, F(11), INK, (0, 942, W, 982), "tl%d" % i)

    # footer
    text((8, 988), "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 Xinhua \u00b7 NPR \u00b7 UKMTO \u00b7 ONS \u00b7 FCC",
         F(11), MUTED, (0, 982, W, 1024), "foot1")
    text((8, 1004), "All stories 26 Nov 2026 unless noted \u00b7 news-image-20261126 \u00b7 b158 \u00b7 50 stories \u00b7 10+ regions",
         F(11), MUTED, (0, 982, W, 1024), "foot2")

    # cross-box asserts: art never overlaps text; map panel never overlaps cards
    map_panel = (8, 718, 498, 934)
    for ab in art_boxes:
        for tb in text_boxes:
            assert not (ab[0] < tb[2] and tb[0] < ab[2] and ab[1] < tb[3] and tb[1] < ab[3]), \
                "art box %s overlaps text box %s" % (ab, tb)
    for (x0, y0, x1, y1) in [(8 + c * (195 + 8), 470 + r * (116 + 8),
                              8 + c * (195 + 8) + 195, 470 + r * (116 + 8) + 116)
                             for r in range(2) for c in range(5)]:
        assert not (map_panel[0] < x1 and x0 < map_panel[2] and
                    map_panel[1] < y1 and y0 < map_panel[3]), "map panel overlaps a card"
    assert img.size == (1024, 1024)
    return img

if __name__ == "__main__":
    out = os.environ.get("OUT", "entry.png")
    im = render()
    im.save(out, optimize=True)
    size = os.path.getsize(out)
    assert size <= 1048576, "entry.png too big: %d bytes" % size
    print("rendered %s %s bytes %s" % (out, size, im.size))
    print("stories=%d regions=%d also=%d pins=%d" % (3 + 10 + len(ALSO), len(set(REGIONS)), len(ALSO), len(PINS)))
