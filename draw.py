#!/usr/bin/env python3
"""Fresh renderer for news-image-20261126 v2 — 'THE WORLD IN ONE DAY',
Friday 27 November 2026. Draws the whole broadsheet with PIL from scratch:
masthead, numbers strip, region bar, UTC timeline, 3 large illustrated
features, 12 illustrated cards, dotted world map + 20 briefs, date-check box.
No network, no copied art: every scene is drawn from simple shapes here."""

import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 24)
NAVY = (27, 42, 74)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
TEAL = (0, 122, 110)
GOLD = (184, 134, 11)
GREY = (90, 90, 90)
LINE = (60, 60, 60)
CARD_BG = (255, 255, 255)
MAP_TAN = (216, 196, 154)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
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


def text_block(draw, x, y, lines, fnt, fill, leading=None):
    """Draw lines of text; returns y just below the last line."""
    if leading is None:
        leading = fnt.size + 2
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def vgrad(draw, box, top, bottom, steps=24):
    """Vertical gradient band inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        yy0 = y0 + (y1 - y0) * i // steps
        yy1 = y0 + (y1 - y0) * (i + 1) // steps
        draw.rectangle([x0, yy0, x1, yy1], fill=col)


def skyline(draw, x0, y_base, x1, heights, win_col=(255, 214, 90)):
    """Row of dark buildings with lit windows between x0 and x1."""
    n = len(heights)
    bw = (x1 - x0) / n
    for i, hgt in enumerate(heights):
        bx = x0 + i * bw + 1
        draw.rectangle([bx, y_base - hgt, bx + bw - 2, y_base], fill=(32, 32, 40))
        for wy in range(y_base - hgt + 5, y_base - 4, 9):
            for wx in (bx + 3, bx + bw / 2 - 1):
                if (i * 7 + int(wy)) % 3:
                    draw.rectangle([wx, wy, wx + 3, wy + 4], fill=win_col)


def rain(draw, box, slant=6, gap=11):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, gap):
        draw.line([x, y0, x - slant, y1], fill=(200, 210, 225), width=1)


def burst(draw, cx, cy, r, col=(255, 150, 30), inner=(255, 220, 120)):
    """Explosion starburst: spiky polygon + bright core."""
    pts = []
    for i in range(24):
        ang = math.pi * 2 * i / 24
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=col)
    draw.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
                 fill=inner)


def drone(draw, cx, cy, s=7):
    """Small quadcopter silhouette with two blinking lights."""
    draw.ellipse([cx - s, cy - s * 0.6, cx + s, cy + s * 0.6], fill=(20, 20, 26))
    draw.line([cx - s * 1.9, cy - s * 0.7, cx + s * 1.9, cy - s * 0.7],
              fill=(20, 20, 26), width=2)
    draw.ellipse([cx - s * 2.2, cy - s - 1, cx - s * 1.4, cy - s + 2], fill=(255, 60, 60))
    draw.ellipse([cx + s * 1.4, cy - s - 1, cx + s * 2.2, cy - s + 2], fill=(255, 60, 60))


def mini_scene(draw, box, kind):
    """A tiny illustrated banner for a 12-story card. kind picks the motif."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "flame":      # refinery / fire
        vgrad(draw, box, (70, 40, 30), (150, 70, 30))
        draw.rectangle([x0, y1 - 6, x1, y1], fill=(40, 30, 25))
        burst(draw, cx, cy + 2, 9, col=(255, 120, 20), inner=(255, 210, 90))
    elif kind == "handshake":  # diplomacy
        vgrad(draw, box, (40, 70, 110), (90, 130, 180))
        draw.ellipse([cx - 26, cy - 7, cx - 8, cy + 7], fill=(240, 220, 190))
        draw.ellipse([cx + 8, cy - 7, cx + 26, cy + 7], fill=(210, 180, 140))
        draw.polygon([(cx - 8, cy - 4), (cx + 8, cy - 4), (cx, cy + 8)],
                     fill=(240, 220, 190))
    elif kind == "parliament":  # EU / votes
        vgrad(draw, box, (30, 50, 90), (70, 100, 150))
        for i, bx in enumerate(range(x0 + 8, x1 - 8, 14)):
            draw.rectangle([bx, y1 - 12 - (i % 2) * 4, bx + 8, y1 - 2],
                           fill=(220, 225, 235))
        draw.polygon([(cx - 30, y1 - 14), (cx, y0 + 3), (cx + 30, y1 - 14)],
                     fill=(200, 40, 40))
    elif kind == "tanker":     # Cairo fire
        vgrad(draw, box, (120, 60, 30), (200, 120, 40))
        draw.rectangle([x0, y1 - 8, x1, y1], fill=(50, 40, 35))
        draw.ellipse([cx - 22, cy - 6, cx + 22, cy + 8], fill=(230, 230, 230))
        burst(draw, cx + 14, cy - 4, 7, col=(255, 140, 30), inner=(255, 220, 120))
    elif kind == "virus":      # Ebola
        vgrad(draw, box, (60, 30, 90), (110, 60, 140))
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(150, 60, 60))
        for a in range(8):
            ang = math.pi * 2 * a / 8
            draw.line([cx + 8 * math.cos(ang), cy + 8 * math.sin(ang),
                       cx + 13 * math.cos(ang), cy + 13 * math.sin(ang)],
                      fill=(150, 60, 60), width=2)
    elif kind == "bank":       # ECB
        vgrad(draw, box, (25, 45, 80), (60, 90, 130))
        draw.rectangle([cx - 26, cy - 6, cx + 26, y1 - 3], fill=(225, 225, 225))
        for bx in range(cx - 22, cx + 22, 9):
            draw.rectangle([bx, cy - 2, bx + 4, y1 - 3], fill=(25, 45, 80))
        draw.polygon([(cx - 30, cy - 6), (cx, cy - 13), (cx + 30, cy - 6)],
                     fill=(200, 40, 40))
    elif kind == "dome":       # Mecca pact
        vgrad(draw, box, (20, 90, 90), (60, 150, 150))
        draw.ellipse([cx - 14, cy - 10, cx + 14, cy + 6], fill=(240, 200, 90))
        draw.rectangle([cx - 24, cy + 2, cx + 24, y1 - 2], fill=(240, 235, 220))
        draw.line([cx, cy - 14, cx, cy - 10], fill=(240, 200, 90), width=2)
    elif kind == "smoke":      # Gaza strikes
        vgrad(draw, box, (50, 50, 60), (110, 100, 90))
        draw.ellipse([cx - 16, cy - 12, cx + 2, cy + 6], fill=(160, 160, 160))
        draw.ellipse([cx - 4, cy - 16, cx + 16, cy + 2], fill=(140, 140, 140))
        draw.rectangle([x0, y1 - 5, x1, y1], fill=(40, 40, 45))
    elif kind == "seats":      # NZ parliament
        vgrad(draw, box, (40, 80, 50), (80, 140, 90))
        for i, bx in enumerate(range(x0 + 6, x1 - 6, 12)):
            draw.ellipse([bx, cy - 4, bx + 7, cy + 4],
                         fill=(240, 220, 90) if i % 2 else (230, 230, 230))
    elif kind == "chart":      # markets
        vgrad(draw, box, (20, 60, 60), (40, 110, 110))
        pts = [(x0 + 4, y1 - 5), (x0 + w * 0.3, y1 - 12), (x0 + w * 0.5, y1 - 7),
               (x0 + w * 0.7, y1 - 16), (x1 - 4, y1 - 20)]
        draw.line(pts, fill=(90, 220, 130), width=2)
        draw.polygon(pts + [(x1 - 4, y1 - 2), (x0 + 4, y1 - 2)],
                     fill=(90, 220, 130))
    elif kind == "factory":    # Bangladesh
        vgrad(draw, box, (90, 70, 40), (150, 120, 60))
        draw.rectangle([x0 + 6, cy - 4, x1 - 6, y1 - 2], fill=(80, 70, 60))
        draw.rectangle([cx - 4, y0 + 2, cx + 4, cy + 2], fill=(60, 50, 40))
        draw.ellipse([cx + 12, cy - 10, cx + 20, cy - 2], fill=(255, 220, 90))
    else:                      # tennis
        vgrad(draw, box, (30, 80, 140), (70, 140, 200))
        draw.rectangle([x0 + 8, cy - 6, x1 - 8, cy + 8], fill=(90, 160, 90))
        draw.line([cx, cy - 6, cx, cy + 8], fill=(255, 255, 255), width=1)
        draw.ellipse([cx - 14, cy - 2, cx - 8, cy + 4], fill=(255, 235, 80))


def feature_scene(draw, box, kind):
    """A larger drawn scene for one of the 3 big features."""
    x0, y0, x1, y1 = box
    w = x1 - x0
    cx = (x0 + x1) // 2
    if kind == "storm":
        vgrad(draw, box, (38, 48, 70), (90, 105, 130))
        draw.ellipse([x1 - 52, y0 + 10, x1 - 22, y0 + 40], fill=(210, 210, 200))
        rain(draw, (x0, y0 + 8, x1, y1 - 34))
        # sagging power lines and a leaning pole
        draw.line([x0, y0 + 26, cx, y0 + 44, x1, y0 + 24], fill=(15, 15, 20),
                  width=2)
        draw.line([cx - 4, y0 + 40, cx + 6, y1 - 30], fill=(25, 20, 16), width=5)
        draw.line([cx - 4, y0 + 40, cx + 6, y1 - 30], fill=(25, 20, 16), width=5)
        burst(draw, cx + 16, y0 + 52, 8, col=(255, 200, 60), inner=(255, 240, 160))
        # dark houses below, windows lit against the storm
        draw.rectangle([x0, y1 - 34, x1, y1], fill=(24, 26, 34))
        for bx in range(x0 + 8, x1 - 8, 34):
            draw.rectangle([bx, y1 - 26, bx + 22, y1 - 2], fill=(38, 40, 52))
            draw.rectangle([bx + 5, y1 - 20, bx + 10, y1 - 12], fill=(255, 214, 90))
            draw.rectangle([bx + 14, y1 - 20, bx + 19, y1 - 12], fill=(255, 214, 90))
        # a grounded balloon, deflated, on the street — bright red so it
        # reads against the dark houses
        draw.ellipse([x0 + 12, y1 - 18, x0 + 52, y1 - 6], fill=(220, 48, 48))
        draw.ellipse([x0 + 20, y1 - 16, x0 + 30, y1 - 10], fill=(255, 120, 120))
    elif kind == "kuwait":
        vgrad(draw, box, (70, 55, 40), (190, 130, 60))
        draw.ellipse([x0 + 18, y0 + 8, x0 + 48, y0 + 38], fill=(255, 220, 130))
        # facility: low blocks, a tower, a fence line
        draw.rectangle([x0, y1 - 40, x1, y1 - 18], fill=(60, 50, 42))
        for bx in range(x0 + 10, x1 - 10, 30):
            draw.rectangle([bx, y1 - 52, bx + 20, y1 - 40], fill=(80, 68, 55))
        draw.rectangle([cx + 34, y0 + 30, cx + 44, y1 - 40], fill=(70, 60, 50))
        draw.ellipse([cx + 32, y0 + 22, cx + 46, y0 + 36], fill=(200, 200, 200))
        burst(draw, cx - 12, y0 + 46, 26, col=(255, 120, 20), inner=(255, 220, 120))
        burst(draw, cx + 52, y0 + 66, 14, col=(255, 140, 40), inner=(255, 220, 120))
        # smoke plumes
        draw.ellipse([cx - 30, y0 + 8, cx + 2, y0 + 30], fill=(90, 85, 80))
        draw.ellipse([cx - 18, y0 - 2, cx + 12, y0 + 16], fill=(110, 105, 100))
        drone(draw, x1 - 34, y0 + 26, 8)
    else:  # drones over Kyiv
        vgrad(draw, box, (16, 20, 44), (50, 60, 100))
        draw.ellipse([x1 - 46, y0 + 10, x1 - 16, y0 + 40], fill=(225, 225, 210))
        drone(draw, x0 + 40, y0 + 30, 8)
        drone(draw, x0 + 95, y0 + 52, 7)
        drone(draw, x0 + 160, y0 + 24, 8)
        drone(draw, x0 + 220, y0 + 58, 6)
        burst(draw, x0 + 130, y0 + 44, 10, col=(255, 190, 60), inner=(255, 240, 170))
        skyline(draw, x0, y1, x1, [34, 52, 28, 62, 40, 48, 30, 56])
        draw.rectangle([x0, y1 - 4, x1, y1], fill=(20, 20, 28))


# --- dotted world map -------------------------------------------------------
# Rough continent outlines in (lon, lat); sampled on a grid inside the map box.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 72), (-60, 60), (-55, 47), (-65, 45), (-70, 42), (-75, 35),
     (-80, 25), (-85, 20), (-90, 15), (-95, 16), (-100, 20), (-110, 25),
     (-120, 35), (-125, 45), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-30, 68), (-25, 75), (-40, 80), (-58, 75)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -40), (-70, -50), (-75, -40), (-70, -20), (-80, -10)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -25), (12, -15), (10, 0), (0, 5), (-8, 5)],
    [(0, 37), (10, 40), (20, 45), (30, 40), (40, 45), (50, 50), (60, 55),
     (70, 60), (80, 70), (100, 75), (120, 75), (140, 72), (160, 70),
     (175, 65), (160, 60), (140, 50), (130, 40), (120, 30), (110, 20),
     (105, 10), (100, 5), (95, 15), (90, 20), (80, 10), (75, 20), (70, 25),
     (60, 25), (50, 30), (45, 30), (40, 35), (35, 36), (30, 36), (20, 38),
     (10, 37)],
    [(113, -22), (125, -15), (135, -12), (145, -15), (150, -25), (150, -35),
     (140, -38), (130, -32), (120, -35), (114, -30)],
    [(-5, 50), (-2, 58), (-5, 58)],
    [(130, 31), (135, 34), (140, 38), (142, 44), (140, 40), (135, 35)],
    [(95, 5), (105, 0), (115, -5), (125, -5), (130, -2), (120, 0), (110, 5)],
]


def inside_poly(lon, lat, poly):
    """Ray-casting point-in-polygon test."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xint = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xint:
                inside = not inside
        j = i
    return inside


def draw_map(draw, box, markers):
    """Dotted continents + numbered red markers (n, lon, lat)."""
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    step = 5
    for gx in range(x0, x1, step):
        lon = (gx - x0) / mw * 360 - 180
        for gy in range(y0, y1, step):
            lat = 90 - (gy - y0) / mh * 180
            if any(inside_poly(lon, lat, p) for p in CONTINENTS):
                draw.ellipse([gx, gy, gx + 2, gy + 2], fill=MAP_TAN)
    for num, lon, lat in markers:
        mx = x0 + (lon + 180) / 360 * mw
        my = y0 + (90 - lat) / 180 * mh
        r = 7
        draw.ellipse([mx - r, my - r, mx + r, my + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        t = str(num)
        tw = draw.textlength(t, font=SANS_B(9))
        draw.text((mx - tw / 2, my - 5), t, font=SANS_B(9), fill=(255, 255, 255))


# --- the day's stories --------------------------------------------------------
# All verified from wire reports published Friday 27 November 2026.
NUMBERS = [
    ("900,000", "US customers without power at the nor'easter's peak", RED),
    ("155", "Russian drones fired at Ukraine overnight; 110 downed", NAVY),
    ("12,021", "confirmed Ebola cases in DR Congo; 5,904 dead", DARKRED),
    ("31", "killed in the Cairo tanker fire; driver detained", NAVY),
    ("2", "Italian technicians killed in the Kuwait drone strike", RED),
    ("65–65", "New Zealand parliament deadlocked; kingmaker decides", NAVY),
]

TIMELINE = [
    ("01:37", "Kuwait drone strike kills 2 Italians"),
    ("01:37", "ECB elects Hernández de Cos chief"),
    ("01:37", "Saudis hit 50 Houthi targets"),
    ("06:33", "Gunmen kill 30 in Nigeria"),
    ("11:04", "Markets rebound; Shanghai +3.7%"),
    ("14:17", "Bangladesh clash leaves 1 dead"),
]

FEATURES = [
    ("storm", "1", "NORTH AMERICA", "REPORTED",
     "Nor'easter blacks out 900,000",
     "The Thanksgiving storm knocks out power on both US coasts and "
     "grounds Macy's 100th parade for the first time in its century — "
     "it marches Saturday instead.",
     "WSJ · REUTERS · AP"),
    ("kuwait", "2", "MIDDLE EAST", "REPORTED",
     "Kuwait strike kills 2 Italians",
     "Two Rheinmetall technicians die in a drone strike on a Kuwaiti "
     "military site. Iran is blamed and denies it; four more are hurt "
     "by falling debris.",
     "REUTERS · AP · AFP"),
    ("drones", "3", "EUROPE", "CONFIRMED",
     "Russia fires 155 drones at Ukraine",
     "Jet-powered Shaheds among the overnight wave; defences down 110. "
     "Estonia warns of an air threat and NATO jets scramble.",
     "KYIV POST · REUTERS"),
]

CARDS = [
    ("flame", "4", "MIDDLE EAST", "CLAIM",
     "Houthis hit Jazan refinery, 1 dead",
     "Aramco halts work; Riyadh hits 50 targets in Yemen."),
    ("handshake", "5", "NORTH AMERICA", "REPORTED",
     "Trump asks Putin to pull back",
     "Zelensky: 'friend' jibe strange; NATO wording softened."),
    ("parliament", "6", "EUROPE", "CONFIRMED",
     "EU budget talks fail; Ukraine loan stalls",
     "24 states back a €45bn loan; no deal until December."),
    ("tanker", "7", "AFRICA", "CONFIRMED",
     "Cairo driver held after fire kills 31",
     "Driver, 21, detained; Sisi orders compensation."),
    ("virus", "8", "AFRICA", "REPORTED",
     "Ebola passes 12,000 cases",
     "5,904 dead in DR Congo as fighting drives responders out."),
    ("bank", "9", "EUROPE", "CONFIRMED",
     "Hernández de Cos elected ECB chief",
     "Spain's pick succeeds Lagarde after her resignation."),
    ("dome", "10", "MIDDLE EAST", "CONFIRMED",
     "Erdogan ratifies Mecca defence pact",
     "Ankara completes approval with Pakistan, Saudi Arabia."),
    ("smoke", "11", "MIDDLE EAST", "REPORTED",
     "Gaza strikes kill 10, incl. Hamas official",
     "Abu Nada dies in Deir al-Balah; third since Tuesday."),
    ("seats", "12", "OCEANIA", "CONFIRMED",
     "NZ parliament deadlocked 65–65",
     "Coalition a seat short; Opportunity Party decides."),
    ("chart", "13", "ASIA-PACIFIC", "REPORTED",
     "China stocks post biggest gain in 2 years",
     "Shanghai jumps 3.7% as Beijing pledges market support."),
    ("factory", "14", "ASIA-PACIFIC", "REPORTED",
     "Bangladesh workers reject wage; factories shut",
     "Some 400 plants shut; staff spurn 17,000-taka minimum."),
    ("tennis", "15", "EUROPE", "CONFIRMED",
     "Alcaraz beats Zverev to win ATP Finals",
     "6–2, 7–6 in Turin for his first Finals singles title."),
]

BRIEFS = [
    ("Karachi collapse toll reaches 7", "14 still missing."),
    ("Bangkok oil blast injures nine", "Evacuations brief."),
    ("Nvidia reinstates Jensen Huang", "Back as chief."),
    ("London Tube strike begins", "24-hour stoppage."),
    ("Myanmar defies ICJ ruling", "Won't fully comply."),
    ("Netanyahu case: drop charges urged", "Judges' call."),
    ("Ukraine hits Russian ships", "Off Libya; concern."),
    ("Venezuela to lift opposition bar", "Law to be repealed."),
    ("Hackers breach USAF cloud", "Cyber Command called in."),
    ("Serbia sets vote for 27 Dec", "After Vučić quit."),
    ("Gunmen kill 30 in Niger State", "Homes burned."),
    ("Finland extends border law", "To 2028; migration cited."),
    ("Poland to sign Palantir deal", "Signs on Friday."),
    ("Hunger to worsen in 16 regions", "El Niño, wars blamed."),
    ("Taiwan heads to local polls", "Nuclear referendum looms."),
    ("N. Korea expels Swiss diplomat", "Office shut in a row."),
    ("US clears $622m F-16 sale", "To Kyiv, as Russia hit it."),
    ("Lukoil to sell foreign assets", "Not to Kushner aides."),
    ("Norway voids disputed oil licences", "Top court ruled."),
    ("First Pakistani in space with China", "At Tiangong."),
]

MARKERS = [
    (1, -74, 40.7), (2, 48, 29.4), (3, 30.5, 50.5), (4, 42.5, 17),
    (5, -77, 39), (6, 4.4, 50.8), (7, 31.2, 30), (8, 29.5, 0.5),
    (9, 8.7, 50.1), (10, 39.8, 21.4), (11, 34.5, 31.5), (12, 174.8, -41.3),
    (13, 121.5, 31.2), (14, 90.4, 23.8), (15, 7.7, 45.1),
]

REGIONS = [("EU", 12, (90, 60, 140)), ("AP", 8, (0, 122, 110)),
           ("ME", 5, (178, 34, 34)), ("AF", 4, (200, 120, 30)),
           ("NA", 3, (27, 42, 74)), ("OC", 1, (0, 140, 160)),
           ("LA", 1, (120, 160, 60)), ("WORLD", 1, (120, 120, 120))]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 16  # side margin

    # top black strip
    d.rectangle([0, 0, W, 16], fill=(0, 0, 0))
    t = "35 STORIES  ·  8 REGIONS  ·  ALL FROM FRIDAY 27 NOVEMBER 2026"
    tw = d.textlength(t, font=SANS_B(10))
    d.text(((W - tw) / 2, 3), t, font=SANS_B(10), fill=(255, 255, 255))

    # masthead (kept compact so the bottom has room: title 40pt, date 17pt)
    d.rectangle([0, 16, W, 92], fill=NAVY)
    d.text((mx, 26), "THE WORLD IN ONE DAY", font=SERIF_B(40), fill=(255, 255, 255))
    dt = "FRIDAY 27 NOVEMBER 2026"
    dw = d.textlength(dt, font=SANS_B(17))
    d.text((W - mx - dw, 28), dt, font=SANS_B(17), fill=(255, 210, 90))
    st = "35 STORIES  ·  ONE PAGE"
    sw = d.textlength(st, font=SANS_B(11))
    d.text((W - mx - sw, 50), st, font=SANS_B(11), fill=(200, 210, 230))
    d.rectangle([0, 92, W, 95], fill=RED)

    # ticker
    tick = ("NOR'EASTER BLACKS OUT 900,000  —  KUWAIT STRIKE KILLS 2  —  "
            "155 DRONES OVER UKRAINE")
    d.text((mx, 99), tick, font=SANS_B(11), fill=RED)

    # THE DAY IN NUMBERS
    y = 116
    d.text((mx, y), "THE DAY IN NUMBERS", font=SANS_B(11), fill=NAVY)
    y += 16
    bw = int((W - 2 * mx - 5 * 6) / 6)
    for i, (num, cap, col) in enumerate(NUMBERS):
        x = mx + i * (bw + 6)
        d.rectangle([x, y, x + bw, y + 64], fill=CARD_BG, outline=LINE, width=1)
        d.rectangle([x, y, x + bw, y + 3], fill=col)
        nf = SERIF_B(24)
        nw = d.textlength(num, font=nf)
        d.text((x + (bw - nw) / 2, y + 7), num, font=nf, fill=col)
        lines = wrap(d, cap, SANS(9), bw - 10)
        yy = y + 36
        for ln in lines[:2]:
            lw = d.textlength(ln, font=SANS(9))
            d.text((x + (bw - lw) / 2, yy), ln, font=SANS(9), fill=INK)
            yy += 11
    y += 64

    # region bar — thin (8px) with a clear 10px white gap below the
    # numbers captions, so the bar never touches the text above it.
    # The total advance stays 26px, so nothing below moves.
    bar_y = y + 10
    total = sum(c for _, c, _ in REGIONS)
    rx = mx
    bar_w = W - 2 * mx
    for name, count, col in REGIONS:
        seg = bar_w * count / total
        d.rectangle([rx, bar_y, rx + seg - 1, bar_y + 8], fill=col)
        rx += seg
    labels = "  ·  ".join(f"{n} {c}" for n, c, _ in REGIONS)
    lw = d.textlength(labels, font=SANS_B(10))
    d.text(((W - lw) / 2, bar_y + 10), labels, font=SANS_B(10), fill=INK)
    y += 26

    # THE DAY IN UTC
    d.text((mx, y), "THE DAY IN UTC", font=SANS_B(11), fill=NAVY)
    y += 15
    slot = int((W - 2 * mx) / 6)
    for i, (tm, txt) in enumerate(TIMELINE):
        x = mx + i * slot
        d.text((x, y), tm, font=SANS_B(11), fill=RED)
        lines = wrap(d, txt, SANS(10), slot - 8)
        text_block(d, x, y + 13, lines[:2], SANS(10), INK, leading=12)
        if i:
            d.line([x - 4, y, x - 4, y + 30], fill=(180, 180, 180), width=1)
    y += 38

    # 3 large features
    fw = int((W - 2 * mx - 2 * 8) / 3)
    fy = y
    for i, (kind, num, region, tag, head, dek, src) in enumerate(FEATURES):
        x = mx + i * (fw + 8)
        d.rectangle([x, fy, x + fw, fy + 224], fill=CARD_BG, outline=LINE, width=1)
        feature_scene(d, (x + 1, fy + 1, x + fw - 1, fy + 100), kind)
        yy = fy + 105
        d.text((x + 8, yy), f"{num}  ·  {region}", font=SANS_B(10), fill=NAVY)
        tw2 = d.textlength(tag, font=SANS_B(9))
        d.rectangle([x + fw - tw2 - 14, yy - 1, x + fw - 8, yy + 11],
                    fill=(0, 122, 60) if tag == "CONFIRMED" else
                    (178, 34, 34) if tag == "CLAIM" else (90, 90, 90))
        d.text((x + fw - tw2 - 11, yy), tag, font=SANS_B(9), fill=(255, 255, 255))
        yy += 15
        lines = wrap(d, head, SERIF_B(20), fw - 16)
        yy = text_block(d, x + 8, yy, lines[:3], SERIF_B(20), INK, leading=20)
        yy += 2
        dlines = wrap(d, dek, SANS(11), fw - 16)
        yy = text_block(d, x + 8, yy, dlines[:3], SANS(11), INK, leading=12)
        d.text((x + 8, fy + 208), src, font=SANS(9), fill=(70, 70, 70))
    y = fy + 227

    # 12 cards header
    d.text((mx, y), "AROUND THE WORLD", font=SERIF_B(16), fill=NAVY)
    rt = "12 STORIES"
    rw = d.textlength(rt, font=SANS_B(11))
    d.text((W - mx - rw, y + 3), rt, font=SANS_B(11), fill=RED)
    y += 18
    d.line([mx, y, W - mx, y], fill=NAVY, width=2)
    y += 5

    # 12 cards, 3 cols x 4 rows
    cw = int((W - 2 * mx - 2 * 8) / 3)
    ch = 62
    for i, (kind, num, region, tag, head, dek) in enumerate(CARDS):
        row, col = divmod(i, 3)
        x = mx + col * (cw + 8)
        cy = y + row * (ch + 5)
        d.rectangle([x, cy, x + cw, cy + ch], fill=CARD_BG, outline=LINE, width=1)
        mini_scene(d, (x + 1, cy + 1, x + cw - 1, cy + 18), kind)
        yy = cy + 19
        hlines = wrap(d, head, SANS_B(12), cw - 12)
        yy = text_block(d, x + 6, yy, hlines[:1], SANS_B(12), INK, leading=15)
        dlines = wrap(d, dek, SANS(10), cw - 12)
        text_block(d, x + 6, yy, dlines[:1], SANS(10), (70, 70, 70), leading=11)
        tg = f"{num} · {region} — {tag}"
        d.text((x + 6, cy + ch - 15), tg, font=SANS_B(9), fill=NAVY)
    y += 4 * ch + 3 * 5 + 8

    # bottom: map left, briefs right
    d.text((mx, y), "WHERE IT HAPPENED", font=SERIF_B(13), fill=NAVY)
    bx = 372
    d.text((bx, y), "ALSO — IN BRIEF", font=SERIF_B(13), fill=NAVY)
    rt2 = "20 BRIEFS"
    rw2 = d.textlength(rt2, font=SANS_B(10))
    d.text((W - mx - rw2, y + 2), rt2, font=SANS_B(10), fill=RED)
    y += 18
    map_h = 94
    d.rectangle([mx, y, 360, y + map_h], outline=LINE, width=1)
    draw_map(d, (mx + 1, y + 1, 359, y + map_h - 1), MARKERS)
    # briefs in 2 columns of 10
    bw2 = int((W - mx - bx - 8) / 2)
    for i, (head, tail) in enumerate(BRIEFS):
        col = i // 10
        row = i % 10
        x = bx + col * (bw2 + 8)
        yy = y + row * 13
        d.text((x, yy), f"{i + 1}.", font=SANS_B(10), fill=RED)
        d.text((x + 18, yy), head, font=SANS_B(10), fill=INK)
        hw = d.textlength(head, font=SANS_B(10))
        d.text((x + 18 + hw + 4, yy), tail, font=SANS(10), fill=(70, 70, 70))
    y += 133  # briefs (10 rows x 13px) are the long pole here, not the map

    # DATE CHECK box (38 tall; text 11pt so it reads, 2 lines max)
    d.rectangle([mx, y, W - mx, y + 38], outline=RED, width=2)
    d.text((mx + 8, y + 3), "DATE CHECK", font=SANS_B(11), fill=RED)
    chk = ("Every story on this page was reported on Friday 27 November 2026. "
           "Wires read to 22:00 UTC. Figures as reported Friday: 900,000 without "
           "power, 155 drones, 12,021 Ebola cases. No story predates 13 November 2026.")
    clines = wrap(d, chk, SANS(11), W - 2 * mx - 120)
    text_block(d, mx + 108, y + 3, clines[:2], SANS(11), INK, leading=13)
    y += 44

    # footer (10pt, darker grey so it reads; must end well inside the canvas)
    foot = ("CONFIRMED = NAMED SOURCE REPORTS IT  ·  REPORTED = WIRE-REPORTED, NOT YET "
            "CONFIRMED  ·  CLAIM = ONE SIDE'S ACCOUNT, CONTESTED")
    fw3 = d.textlength(foot, font=SANS(10))
    d.text(((W - fw3) / 2, y), foot, font=SANS(10), fill=(70, 70, 70))
    srcs = "SOURCES: REUTERS · BBC · AP · AL JAZEERA · CNN · WSJ · NYT — SCENES ARE DRAWN ILLUSTRATIONS OF REPORTED EVENTS, NOT PHOTOGRAPHS"
    sw3 = d.textlength(srcs, font=SANS(10))
    d.text(((W - sw3) / 2, y + 13), srcs, font=SANS(10), fill=(70, 70, 70))

    out = "/home/hatch/workspace/makefun/news-image-20261126-v2-entry/entry.png"
    img.save(out, optimize=True)
    print("saved", out)


if __name__ == "__main__":
    build()
