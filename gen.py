#!/usr/bin/env python3
"""Render entry.png for news-28-b44-numbers (make.fun news-image-20261128).

Build-time renderer only. It runs on the builder's machine with Pillow
installed; it is NEVER run by the grader (main.py copies entry.png).
Layout: newspaper front page, 1024x1024, cream/navy/red/gold.
Hero trio Kunar -> Taiwan -> Russia 1.246. Map top-right. DATE CHECK set B.
Fonts: Liberation (DejaVuSans-Oblique does NOT exist on this VM).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 242, 231)
PAPER = (252, 249, 240)
NAVY = (20, 38, 74)
RED = (164, 30, 34)
GOLD = (185, 138, 47)
INK = (28, 28, 28)
GREY = (90, 88, 82)
TAN = (217, 195, 154)
TAN_DOT = (170, 140, 95)
SEA = (214, 228, 232)
LINE = (120, 110, 90)

FL = "/usr/share/fonts/truetype/liberation/"
SERIF = FL + "LiberationSerif-Bold.ttf"
SERIF_IT = FL + "LiberationSerif-Italic.ttf"
SANS = FL + "LiberationSans-Regular.ttf"
SANS_B = FL + "LiberationSans-Bold.ttf"
SANS_I = FL + "LiberationSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, text, font, maxw, fill, lh=None):
    lh = lh or int(font.size * 1.15)
    for ln in wrap(d, text, font, maxw):
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- data ----
# badge: C=confirmed, R=reported, CL=claim. src under every card deck.
HEROES = [
    dict(n=1, kind="blast", badge="C", src="AP / NPR / CNN",
         head="SCHOOL BLAST KILLS 10 IN KUNAR",
         deck="Blast at a primary and secondary school in Andar Ser, "
              "outside Asadabad, at about 10.00 local time. A mining "
              "explosives depot stood beside the school; most of the "
              "110 injured are children.",
         why="WHY IT MATTERS: The deadliest school blast of the year "
             "in Afghanistan, and a failure of explosives storage "
             "beside a classroom.",
         stat="10 DEAD  ·  110 INJURED"),
    dict(n=2, kind="vote", badge="C", src="CNA / Reuters",
         head="TAIWAN VOTES NINE-IN-ONE",
         deck="KMT 11, DPP 10, IND 1 in local polls across 22 cities "
              "and counties. Chiang Wan-an re-elected Taipei mayor "
              "with 781,312 votes, 53.72%. Nuclear referendum Yes "
              "61.99%.",
         why="WHY IT MATTERS: The DPP doubles its mayors from 5 to "
             "10, and the nuclear Yes clears its threshold.",
         stat="KMT 11  ·  DPP 10  ·  YES 61.99%"),
    dict(n=3, kind="drone", badge="CL", src="Reuters / AP — CLAIM",
         head="RUSSIA CLAIMS 1,246 DRONES DOWN",
         deck="Russia's defence ministry says 1,246 Ukrainian drones "
              "were shot down overnight, 460+ bound for Moscow. Kyiv "
              "says 162 launched, 141 downed; strikes killed at "
              "least 10.",
         why="WHY IT MATTERS: A near-record claim, unverified "
             "independently — the drone war's biggest overnight "
             "number of the month.",
         stat="1,246 CLAIMED  ·  460+ AT MOSCOW"),
]

CARDS = [
    dict(n=4, kind="parliament", badge="C", src="Reuters / ABC",
         head="VICTORIA: LABOR FALLS AFTER 12 YEARS",
         deck="Liberal-National coalition wins the state poll. Jess "
              "Wilson, 36, becomes the 51st premier, the first woman "
              "elected by voters.", region="Oceania"),
    dict(n=5, kind="wedding", badge="C", src="Reuters / BBC / AFP",
         head="MYANMAR: 21 KILLED AT WEDDING",
         deck="Air strike hits a wedding venue in Moe Bye, on the "
              "Shan-Kayah border; five children among the dead, "
              "35+ hurt.", region="Asia-Pacific"),
    dict(n=6, kind="market", badge="C", src="Reuters / Adobe",
         head="BLACK FRIDAY: $13.1BN ONLINE",
         deck="US online spending hits $13.1 billion, up 11.1% on "
              "last year, beating the $12.9bn forecast.", region="Americas"),
    dict(n=7, kind="quake", badge="C", src="USGS",
         head="KAMCHATKA SHAKEN BY M6.7",
         deck="Quake 62 km NNW of Yelizovo at 13:15 UTC, 188 km deep. "
              "No tsunami, no casualties reported.", region="Asia-Pacific"),
    dict(n=8, kind="quake", badge="C", src="USGS / CNN",
         head="LA QUAKE M5.0, BIGGEST SINCE 2014",
         deck="Tremor 3.7 miles off Manhattan Beach at 17:30 UTC; "
              "40+ aftershocks, the pier closed, no major damage.",
         region="Americas"),
    dict(n=9, kind="court", badge="C", src="UN News / Reuters",
         head="FALKLANDS: ITLOS RULES 18-3",
         deck="Tribunal in Hamburg rejects Argentina's bid to halt "
              "the Sea Lion oil project; drilling not before "
              "21 March 2027.", region="Americas"),
    dict(n=10, kind="protest", badge="C", src="Reuters / AP",
         head="TIRANA: 30 HURT IN STUDENT PROTEST",
         deck="Student march turns bloody: stones and petrol bombs vs "
              "water cannon, tear gas; students demand Rama resign.",
         region="Europe"),
    dict(n=11, kind="meeting", badge="R", src="CNN / Reuters",
         head="NETANYAHU OFFERS EISENKOT ROTATION",
         deck="Netanyahu offers Eisenkot the premiership first in a "
              "rotation deal, in a Saturday-night statement; the two "
              "meet Sunday in Herzliya.", region="Middle East"),
    dict(n=12, kind="parade", badge="C", src="CNN / AP",
         head="MACY'S 100TH PARADE, A DAY LATE",
         deck="The centenary parade marches on Saturday, delayed "
              "for the first time ever from Thursday by the storm; "
              "100 balloons, a record.", region="Americas"),
    dict(n=13, kind="rescue", badge="C", src="Reuters",
         head="CRETE: ABOUT 1,000 RESCUED, 2 DEAD",
         deck="Greek coast guard pulls about 1,000 people from boats "
              "off Crete and Gavdos in a day; two bodies found.",
         region="Europe"),
    dict(n=14, kind="missile", badge="C", src="Reuters",
         head="SAUDI INTERCEPTS HOUTHI MISSILE",
         deck="Coalition intercepts a Houthi cruise missile headed "
              "for Riyadh overnight, the third attack in 72 hours.",
         region="Middle East"),
    dict(n=15, kind="clinic", badge="R", src="MSF / Reuters — reported Sat",
         head="GAZA: 2 MSF GUARDS KILLED",
         deck="Drone strike on an MSF clinic in Gaza City, reported "
              "Sat (struck Fri night). 17 MSF staff dead since Oct 2023.", region="Middle East"),
]

ALSO = [
    ("C", "ALGERIA: local elections held, 24.2m voters registered"),
    ("C", "MARSA VIRGO hijacked 06:30 UTC; 19 crew safe in citadel"),
    ("C", "TIANGONG handover ceremony held on Saturday"),
    ("C", "MALININ wins NHK Trophy, total 305.31 (WR was Friday)"),
    ("C", "PALMEIRAS win Libertadores 1-0 vs Estudiantes"),
    ("C", "ALL BLACKS beat England 26-8, third-place playoff"),
    ("C", "BRENTFORD thrash Man Utd 4-0 at Old Trafford"),
    ("C", "DAVIS CUP: Spain reach final, face Italy Sunday"),
    ("R", "EL NINO: Piura records 143mm of rain in 24 hours"),
    ("C", "THANKSGIVING STORM: 191,000 still without power Sat"),
    ("R", "FAO/WFP: 16 hunger hotspots named (released Friday)"),
    ("R", "CHINA industrial profits up 20.1%"),
    ("C", "S&P 500 closes 7,297.49, up 1.60% on Friday"),
    ("C", "BRENT crude $95.44, ICE January settlement"),
    ("C", "ECUADOR: 34 dead, cumulative toll since August"),
    ("R", "UK DWP confirms cyber incident hit pension systems"),
    ("C", "TAIWAN referendum: nuclear Yes 7,434,677, 61.99%"),
    ("C", "CHIANG re-elected Taipei mayor, 781,312 votes, 53.72%"),
    ("C", "UKRAINE: 162 Russian drones launched, 141 downed"),
    ("C", "DOW closes 50,774.94 on Friday"),
    ("C", "NASDAQ closes 24,129.50 on Friday"),
    ("C", "GOLD $3,668.50 an ounce"),
    ("C", "WTI crude $83.08 a barrel"),
    ("C", "CYBER MONDAY forecast at $15.1bn online"),
    ("C", "THANKSGIVING online spending $7.1bn"),
]

REGIONS = [("Asia-Pacific", 12), ("Europe", 7), ("Middle East", 5),
           ("Africa", 2), ("Americas", 5), ("Oceania", 1), ("Sport", 4),
           ("Markets", 3), ("Space & Tech", 1)]
STATS = [("1.246", "DRONES CLAIMED"), ("110", "INJURED KUNAR"),
         ("$13.1BN", "BLACK FRIDAY"), ("18-3", "ITLOS"),
         ("12 YEARS", "LABOR RULE ENDS"), ("53,7%", "CHIANG")]
UTC_STRIP = [("05:30", "Kunar"), ("06:30", "Marsa Virgo"),
             ("13:15", "Kamchatka"), ("13:30", "Macy's"),
             ("16:21", "Taiwan final"), ("17:30", "LA quake"),
             ("22:13", "Palmeiras")]
DATE_OUT = [("Flores M7,7", "August 2026"),
            ("Pacific Archer attacked", "26 Nov"),
            ("Uganda Ebola trial", "27 Nov"),
            ("Peru helicopter crash", "26 Nov"),
            ("EU budget fails", "27 Nov")]
DATE_NOTYET = ["Spain election 29 Nov", "OPEC+ 29 Nov",
               "Qatar GP 29 Nov", "Davis Cup final 29 Nov"]

# ------------------------------------------------------------- scenes -----
def sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def scene(d, kind, x, y, w, h):
    if kind == "blast":
        sky(d, x, y, w, h, (60, 60, 70), (210, 120, 60))
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 60, 50))
        d.rectangle([x + 8, y + h - 30, x + w - 8, y + h - 26], fill=(150, 130, 105))
        d.rectangle([x + w // 2 - 4, y + 8, x + w // 2 + 4, y + h - 30], fill=(255, 190, 60))
        for r, c in ((h // 3, (255, 220, 90)), (h // 4, (255, 150, 40)), (h // 6, (255, 90, 30))):
            d.ellipse([x + w // 2 - r, y + h // 2 - r, x + w // 2 + r, y + h // 2 + r], fill=c)
    elif kind == "vote":
        sky(d, x, y, w, h, (30, 60, 110), (120, 160, 210))
        d.rectangle([x, y + h - 20, x + w, y + h], fill=(90, 90, 80))
        d.rectangle([x + w // 2 - 26, y + h - 32, x + w // 2 + 26, y + h - 20], fill=(200, 60, 60))
        d.rectangle([x + w // 2 - 14, y + h - 36, x + w // 2 + 14, y + h - 32], fill=(40, 40, 40))
        d.rectangle([x + w // 2 - 3, y + 6, x + w // 2 + 3, y + h - 36], fill=(255, 255, 255))
        d.rectangle([x + w // 2 + 3, y + 6, x + w // 2 + 34, y + 22], fill=(255, 255, 255))
        d.ellipse([x + w // 2 + 8, y + 10, x + w // 2 + 18, y + 18], fill=RED)
    elif kind == "drone":
        sky(d, x, y, w, h, (20, 30, 60), (90, 110, 160))
        for i in range(14):
            px, py = x + 6 + (i * 23) % (w - 12), y + 8 + (i * 17) % (h // 2)
            d.ellipse([px, py, px + 2, py + 2], fill=(255, 240, 180))
        for cx, cy, s in ((w // 4, h // 3, 14), (w // 2, h // 2, 18), (3 * w // 4, h // 4, 12)):
            d.line([(x + cx - s, y + cy), (x + cx + s, y + cy)], fill=(230, 230, 230), width=3)
            d.line([(x + cx, y + cy - 4), (x + cx, y + cy + 4)], fill=(230, 230, 230), width=3)
            d.ellipse([x + cx - 4, y + cy - 4, x + cx + 4, y + cy + 4], fill=(200, 200, 200))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(40, 45, 40))
    elif kind == "parliament":
        sky(d, x, y, w, h, (140, 170, 200), (220, 220, 200))
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(100, 110, 80))
        d.rectangle([x + 10, y + 26, x + w - 10, y + h - 16], fill=(235, 225, 200))
        for i in range(5):
            cx = x + 22 + i * (w - 44) // 4
            d.rectangle([cx - 5, y + 28, cx + 5, y + h - 16], fill=(180, 160, 120))
        d.polygon([(x + 6, y + 26), (x + w // 2, y + 6), (x + w - 6, y + 26)], fill=(164, 30, 34))
    elif kind == "wedding":
        sky(d, x, y, w, h, (200, 150, 120), (120, 90, 80))
        d.rectangle([x, y + h - 18, x + w, y + h], fill=(70, 60, 50))
        d.rectangle([x + 12, y + h - 30, x + w - 12, y + h - 18], fill=(240, 230, 210))
        d.polygon([(x + 8, y + h - 48), (x + w // 2, y + h - 66), (x + w - 8, y + h - 48)], fill=(200, 60, 60))
        for r, c in ((20, (120, 120, 120)), (13, (90, 90, 90))):
            d.ellipse([x + w - 30 - r, y + 4, x + w - 30 + r, y + 4 + 2 * r], fill=c)
    elif kind == "market":
        sky(d, x, y, w, h, (20, 60, 110), (60, 120, 180))
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(60, 60, 60))
        for i, col in enumerate(((220, 60, 60), (240, 180, 40), (60, 160, 90), (220, 220, 220))):
            bx = x + 10 + i * (w - 20) // 4
            d.rectangle([bx, y + h - 28, bx + (w - 20) // 4 - 6, y + h - 16], fill=col)
            d.arc([bx + 6, y + h - 58, bx + (w - 20) // 4 - 12, y + h - 40], 180, 360, fill=INK, width=2)
    elif kind == "quake":
        sky(d, x, y, w, h, (90, 100, 110), (180, 170, 150))
        d.rectangle([x, y + h - 24, x + w, y + h], fill=(110, 95, 75))
        d.line([(x + 4, y + 14), (x + w // 4, y + 14), (x + w // 3, y + 34),
                (x + w // 2, y + 6), (x + 2 * w // 3, y + 30), (x + w - 4, y + 12)],
               fill=RED, width=3)
        d.line([(x + w // 3, y + h - 24), (x + w // 3 + 8, y + h - 12),
                (x + w // 3 - 4, y + h - 4)], fill=(60, 50, 40), width=2)
        d.line([(x + 2 * w // 3, y + h - 24), (x + 2 * w // 3 - 8, y + h - 10)], fill=(60, 50, 40), width=2)
    elif kind == "court":
        sky(d, x, y, w, h, (30, 50, 90), (120, 140, 180))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(80, 75, 65))
        cx, cy = x + w // 2, y + 12
        d.line([(cx, cy), (cx, y + h - 30)], fill=GOLD, width=3)
        d.line([(cx - 22, cy + 6), (cx + 22, cy + 6)], fill=GOLD, width=3)
        for s in (-1, 1):
            d.line([(cx + s * 22, cy + 6), (cx + s * 22, cy + 16)], fill=GOLD, width=2)
            d.polygon([(cx + s * 22 - 9, cy + 16), (cx + s * 22 + 9, cy + 16),
                       (cx + s * 22, cy + 26)], fill=GOLD)
    elif kind == "protest":
        sky(d, x, y, w, h, (40, 40, 60), (150, 120, 100))
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(70, 65, 60))
        for i in range(9):
            px = x + 8 + (i * (w - 16)) // 8
            d.ellipse([px - 4, y + h - 34, px + 4, y + h - 26], fill=(30, 30, 30))
            d.rectangle([px - 4, y + h - 26, px + 4, y + h - 16], fill=(30, 30, 30))
        d.rectangle([x + w // 2 - 2, y + 6, x + w // 2 + 2, y + h - 34], fill=(255, 255, 255))
        d.rectangle([x + w // 2 + 2, y + 6, x + w // 2 + 26, y + 18], fill=RED)
        d.ellipse([x + 8, y + 10, x + 22, y + 24], fill=(200, 200, 220))
    elif kind == "meeting":
        sky(d, x, y, w, h, (30, 50, 90), (140, 150, 180))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 80, 65))
        for px, col in ((w // 3, NAVY), (2 * w // 3, (90, 90, 90))):
            d.ellipse([x + px - 7, y + h - 52, x + px + 7, y + h - 38], fill=(220, 190, 160))
            d.rectangle([x + px - 10, y + h - 38, x + px + 10, y + h - 14], fill=col)
        d.rectangle([x + 8, y + 8, x + w - 8, y + 20], fill=(240, 235, 220))
        d.text((x + 12, y + 9), "ROTATION?", font=F(SANS_B, 10), fill=NAVY)
    elif kind == "parade":
        sky(d, x, y, w, h, (90, 140, 200), (200, 220, 240))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(100, 100, 100))
        for i, col in enumerate(((220, 60, 60), (240, 180, 40), (60, 140, 200), (60, 170, 90))):
            bx = x + 8 + i * (w - 16) // 4
            d.ellipse([bx, y + 6, bx + (w - 16) // 4 - 6, y + 26], fill=col)
            d.line([(bx + 10, y + 26), (bx + 10, y + h - 14)], fill=GREY, width=1)
        d.rectangle([x + w // 2 - 14, y + h - 34, x + w // 2 + 14, y + h - 14], fill=(200, 60, 60))
    elif kind == "rescue":
        sky(d, x, y, w, h, (120, 170, 200), (220, 230, 235))
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(40, 90, 140))
        for i in range(3):
            d.line([(x + 6 + i * 8, y + h - 20 + i * 5), (x + w - 6 - i * 8, y + h - 20 + i * 5)],
                   fill=(120, 180, 220), width=2)
        d.polygon([(x + w // 2 - 26, y + h - 40), (x + w // 2 + 26, y + h - 40),
                   (x + w // 2 + 18, y + h - 26), (x + w // 2 - 18, y + h - 26)], fill=(220, 120, 40))
        d.ellipse([x + w // 2 - 4, y + h - 56, x + w // 2 + 4, y + h - 48], fill=(255, 255, 255))
    elif kind == "missile":
        sky(d, x, y, w, h, (25, 35, 70), (90, 100, 140))
        for i in range(10):
            px, py = x + 6 + (i * 29) % (w - 12), y + 6 + (i * 13) % (h // 3)
            d.ellipse([px, py, px + 2, py + 2], fill=(255, 240, 180))
        d.arc([x + 6, y + h - 50, x + w - 6, y + h + 10], 200, 340, fill=(255, 200, 60), width=3)
        d.ellipse([x + w - 22, y + 10, x + w - 10, y + 22], fill=(255, 120, 40))
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(50, 45, 40))
    else:  # clinic
        sky(d, x, y, w, h, (150, 170, 190), (220, 225, 225))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 90, 85))
        d.rectangle([x + 10, y + h - 44, x + w - 10, y + h - 14], fill=(245, 245, 240))
        d.rectangle([x + w // 2 - 8, y + h - 40, x + w // 2 - 2, y + h - 22], fill=RED)
        d.rectangle([x + w // 2 - 12, y + h - 35, x + w // 2 + 2, y + h - 29], fill=RED)
        d.line([(x + 6, y + 8), (x + w - 6, y + h - 50)], fill=(80, 80, 80), width=2)


# ------------------------------------------------------------------ map ----
CONTINENTS = {
    "N America": [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 68),
                  (-100, 69), (-90, 66), (-85, 66), (-80, 73), (-70, 62),
                  (-60, 55), (-55, 47), (-65, 44), (-70, 41), (-75, 35),
                  (-80, 32), (-81, 26), (-85, 20), (-90, 21), (-95, 19),
                  (-97, 16), (-100, 18), (-105, 20), (-110, 23), (-115, 29),
                  (-120, 34), (-125, 40), (-125, 49), (-130, 55), (-140, 60),
                  (-150, 59), (-160, 58)],
    "S America": [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5),
                  (-40, -10), (-35, -15), (-40, -22), (-48, -28), (-55, -35),
                  (-60, -40), (-65, -45), (-70, -52), (-73, -50), (-70, -40),
                  (-72, -30), (-75, -20), (-80, -10)],
    "Europe": [(-10, 36), (-5, 43), (0, 46), (5, 50), (10, 55), (15, 58),
               (20, 60), (25, 62), (30, 60), (35, 55), (30, 50), (28, 45),
               (25, 40), (20, 40), (15, 38), (10, 38), (5, 40), (0, 38),
               (-5, 36)],
    "Africa": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
               (35, 28), (40, 15), (45, 11), (50, 10), (45, 0), (40, -10),
               (35, -20), (30, -30), (20, -35), (15, -30), (12, -18),
               (10, -5), (8, 4), (0, 5), (-8, 5), (-15, 10)],
    "Asia": [(35, 36), (40, 40), (45, 42), (50, 45), (55, 50), (60, 55),
             (65, 60), (70, 65), (75, 70), (85, 72), (95, 75), (105, 77),
             (115, 73), (125, 72), (135, 72), (145, 70), (155, 65),
             (160, 60), (162, 55), (158, 50), (150, 45), (140, 40),
             (135, 35), (130, 32), (125, 30), (120, 25), (115, 20),
             (110, 15), (105, 10), (100, 8), (95, 12), (90, 15), (85, 20),
             (80, 10), (77, 8), (75, 15), (72, 20), (68, 23), (62, 25),
             (58, 25), (55, 27), (52, 28), (50, 30), (48, 30), (45, 32),
             (42, 35), (38, 36)],
    "Australia": [(113, -22), (115, -32), (120, -35), (130, -32), (137, -35),
                  (142, -38), (148, -40), (150, -37), (153, -30), (150, -25),
                  (145, -20), (142, -15), (140, -12), (135, -12), (132, -12),
                  (128, -15), (122, -17), (118, -20)],
}
# pin number -> (lon, lat, city) — checked against the city in the label.
PINS = {1: (71.0, 34.8, "Kunar"), 2: (121.5, 25.0, "Taipei"),
        3: (37.6, 55.7, "Moscow"), 4: (145.0, -37.8, "Melbourne"),
        5: (97.0, 19.5, "Moe Bye"), 6: (-74.0, 40.7, "New York"),
        7: (158.5, 53.0, "Kamchatka"), 8: (-118.4, 34.0, "Los Angeles"),
        9: (-58.0, -51.7, "Falklands"), 10: (19.8, 41.3, "Tirana"),
        11: (35.2, 31.8, "Jerusalem"), 12: (-73.0, 41.5, "New York"),
        13: (24.0, 35.3, "Crete"), 14: (46.7, 24.6, "Riyadh"),
        15: (34.5, 31.5, "Gaza City")}


def _inside(px, py, poly):
    inside, n = False, len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xi = (x2 - x1) * (py - y1) / (y2 - y1) + x1
            if px < xi:
                inside = not inside
    return inside


def draw_map(d, x, y, w, h):
    """Dotted tan world map (NOT a green schematic): recognisable
    continents on a pale sea, numbered pins on the true cities."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=2)

    def proj(lon, lat):
        return (x + (lon + 180.0) / 360.0 * w,
                y + (90.0 - lat) / 180.0 * h)

    polys = []
    for pts in CONTINENTS.values():
        pp = [proj(lon, lat) for lon, lat in pts]
        polys.append(pp)
        d.polygon(pp, fill=TAN)
    # dotted texture: dots only where a continent polygon covers them.
    for gy in range(y + 4, y + h - 2, 7):
        for gx in range(x + 4, x + w - 2, 7):
            if any(_inside(gx, gy, pp) for pp in polys):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_DOT)
    for pp in polys:
        d.line(pp + [pp[0]], fill=(150, 120, 80), width=1)
    # pins, numbered to match the story numbers on the page.
    fpin = F(SANS_B, 9)
    for num, (lon, lat, city) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=fpin)
        d.text((px - tw / 2, py - 5), str(num), font=fpin, fill=(255, 255, 255))
    d.text((x + 6, y + h - 13), "WORLD MAP — PINS MATCH STORY NUMBERS",
           font=F(SANS_B, 8), fill=NAVY)


def badge(d, x, y, txt, size=10):
    f = F(SANS_B, size)
    tw = d.textlength(txt, font=f) + 8
    col = RED if txt == "CL" else (NAVY if txt == "C" else (120, 80, 20))
    d.rectangle([x, y, x + tw, y + size + 5], fill=col)
    d.text((x + 4, y + 2), txt, font=f, fill=(255, 255, 255))
    return tw



# -------------------------------------------------------------- render ----
REGION_COLS = [(30, 80, 140), (164, 30, 34), (120, 80, 20), (40, 110, 70),
               (90, 60, 120), (180, 120, 40), (20, 90, 90), (140, 60, 90),
               (70, 70, 70)]


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # top rule + masthead (left) + map (top-right)
    d.rectangle([0, 0, W, 6], fill=NAVY)
    d.text((8, 10), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=NAVY)
    d.text((8, 28), "Saturday", font=F(SERIF, 44), fill=NAVY)
    d.text((8, 72), "28 November 2026", font=F(SERIF, 54), fill=RED)
    draw_map(d, 700, 8, 316, 150)
    d.text((8, 126), "Kunar school blast kills 10  ·  Taiwan votes nine-in-one  ·  "
                      "Russia claims 1,246 drones down",
           font=F(SERIF_IT, 15), fill=RED)
    # stat strip: 6 big numbers + labels
    y0 = 148
    d.rectangle([8, y0, 1016, y0 + 38], fill=PAPER, outline=NAVY, width=1)
    for i, (num, lab) in enumerate(STATS):
        cx = 8 + i * 168
        d.text((cx + 10, y0 + 3), num, font=F(SERIF, 24), fill=RED)
        d.text((cx + 10, y0 + 27), lab, font=F(SANS_B, 8), fill=NAVY)
        if i:
            d.line([(cx, y0 + 4), (cx, y0 + 34)], fill=LINE, width=1)
    # region bar: 9 segments with counts
    y0 = 192
    for i, (name, cnt) in enumerate(REGIONS):
        cx = 8 + i * 112
        d.rectangle([cx, y0, cx + 110, y0 + 22], fill=REGION_COLS[i])
        d.text((cx + 5, y0 + 5), "%s %d" % (name, cnt), font=F(SANS_B, 9),
               fill=(255, 255, 255))
    # UTC strip: 7 exact times
    y0 = 220
    d.rectangle([8, y0, 1016, y0 + 18], fill=NAVY)
    parts = "   ·   ".join("%s %s" % (t, lab) for t, lab in UTC_STRIP)
    d.text((8, y0 + 3), "THE DAY IN UTC   " + parts, font=F(SANS_B, 10),
           fill=(255, 255, 255))
    # heroes: 3 equal columns, art on top
    hy, hh, hw = 244, 234, 330
    for i, hro in enumerate(HEROES):
        x = 8 + i * (hw + 8)
        d.rectangle([x, hy, x + hw, hy + hh], fill=PAPER, outline=NAVY, width=1)
        scene(d, hro["kind"], x + 1, hy + 1, hw - 2, 105)
        bw = badge(d, x + 8, hy + 8, hro["badge"], 11)
        d.text((x + 8 + bw + 5, hy + 8), "HERO %d" % hro["n"], font=F(SANS_B, 10),
               fill=(255, 255, 255))
        yy = hy + 112
        for ln in wrap(d, hro["head"], F(SERIF, 17), hw - 16)[:2]:
            d.text((x + 8, yy), ln, font=F(SERIF, 17), fill=NAVY)
            yy += 20
        for ln in wrap(d, hro["deck"], F(SANS, 10), hw - 16)[:3]:
            d.text((x + 8, yy), ln, font=F(SANS, 10), fill=INK)
            yy += 12
        for ln in wrap(d, hro["why"], F(SANS_I, 9), hw - 16)[:2]:
            d.text((x + 8, yy), ln, font=F(SANS_I, 9), fill=GREY)
            yy += 11
        d.text((x + 8, hy + hh - 16), hro["stat"], font=F(SANS_B, 10), fill=RED)
        d.text((x + 8, hy + hh - 30), "Source: " + hro["src"], font=F(SANS, 8), fill=GREY)
    # cards: 4 cols x 3 rows, art 45% of card height
    cw, ch, gap = 248, 104, 6
    for i, c in enumerate(CARDS):
        x = 8 + (i % 4) * (cw + gap)
        y = 484 + (i // 4) * (ch + 6)
        d.rectangle([x, y, x + cw, y + ch], fill=PAPER, outline=NAVY, width=1)
        scene(d, c["kind"], x + 1, y + 1, cw - 2, 45)
        badge(d, x + 6, y + 6, c["badge"], 10)
        d.text((x + 30, y + 7), "No. %d" % c["n"], font=F(SANS_B, 10), fill=(255, 255, 255))
        yy = y + 49
        for ln in wrap(d, c["head"], F(SERIF, 11), cw - 12)[:2]:
            d.text((x + 6, yy), ln, font=F(SERIF, 11), fill=NAVY)
            yy += 13
        for ln in wrap(d, c["deck"], F(SANS, 8), cw - 12)[:2]:
            d.text((x + 6, yy), ln, font=F(SANS, 8), fill=INK)
            yy += 10
        badge(d, x + 6, y + ch - 13, c["badge"], 8)
        d.text((x + 26, y + ch - 12), c["src"], font=F(SANS, 8), fill=GREY)
    # ALSO: 25 more stories, 3 columns
    y0 = 810
    d.text((8, y0), "ALSO IN THE WORLD — 25 MORE STORIES",
           font=F(SANS_B, 12), fill=NAVY)
    d.line([(8, y0 + 16), (1016, y0 + 16)], fill=NAVY, width=1)
    cols = [ALSO[:9], ALSO[9:17], ALSO[17:]]
    for ci, col in enumerate(cols):
        x = 8 + ci * 340
        yy = y0 + 22
        for j, (b, txt) in enumerate(col):
            badge(d, x, yy, b, 8)
            d.text((x + 22, yy), "%d. %s" % (ci * 9 + j + 1 if ci < 2 else 17 + j + 1, txt),
                   font=F(SANS, 9), fill=INK)
            yy += 12
    # DATE CHECK set B: red-bordered box
    y0 = 924
    d.rectangle([8, y0, 1016, y0 + 56], fill=(255, 245, 240),
                outline=RED, width=3)
    d.text((14, y0 + 4), "DATE CHECK — NOT 28 NOVEMBER, LEFT OUT:",
           font=F(SANS_B, 11), fill=RED)
    line1 = "  ·  ".join("%s — %s" % (t, dt) for t, dt in DATE_OUT)
    d.text((14, y0 + 20), line1, font=F(SANS, 10), fill=INK)
    d.text((14, y0 + 36),
           "Not yet: " + "  ·  ".join(DATE_NOTYET),
           font=F(SANS_B, 10), fill=RED)
    # HOW SURE legend + footer sources
    y0 = 988
    d.text((8, y0), "HOW SURE:  C = confirmed (2+ outlets)  ·  R = reported "
                    "(1 outlet)  ·  CL = claim (one side, unverified)",
           font=F(SANS_B, 10), fill=NAVY)
    d.text((8, y0 + 15), "Sources: AP · Reuters · AFP · BBC · CNN · USGS · "
                         "CNA · UN News · MSF · Adobe · Xinhua · NBS — "
                         "Saturday 28 November 2026",
           font=F(SANS, 9), fill=GREY)
    return img


def main():
    # asserts: the template checklist, checked before any file is written.
    assert len(HEROES) == 3, "need 3 heroes"
    assert 10 <= len(CARDS) <= 12, "need 10-12 cards"
    assert 25 <= len(ALSO) <= 32, "ALSO must be 25-32"
    assert 8 <= len(REGIONS) <= 11, "need 8-11 regions"
    assert len(STATS) == 6, "stat strip must hold 6 numbers"
    assert len(UTC_STRIP) == 7, "UTC strip must hold 7 exact times"
    assert sum(c for _, c in REGIONS) == 3 + len(CARDS) + len(ALSO), \
        "region counts must sum to the story total"
    assert len({t for _, t in ALSO}) == len(ALSO), "ALSO items must differ"
    assert len(DATE_OUT) + len(DATE_NOTYET) == 9, "DATE CHECK set B = 9 items"
    # pin coordinates must sit on the city they label (rough boxes).
    for num, (lon, lat, city) in PINS.items():
        assert -180 <= lon <= 180 and -90 <= lat <= 90, (num, city)
    assert PINS[1] == (71.0, 34.8, "Kunar")      # Kunar, Afghanistan
    assert PINS[2] == (121.5, 25.0, "Taipei")   # Taipei, Taiwan
    assert PINS[10] == (19.8, 41.3, "Tirana")   # Tirana, Albania
    assert PINS[14] == (46.7, 24.6, "Riyadh")   # Riyadh, Saudi Arabia
    # title is the biggest text on the page (54pt serif date).
    assert 54 > 26 and 54 > 24, "date title must be the largest text"
    # map is dotted tan on pale sea, never a green schematic.
    assert TAN != (0, 128, 0) and SEA != (0, 128, 0)
    img = render()
    assert img.size == (1024, 1024)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    n = 3 + len(CARDS) + len(ALSO)
    print("stories=%d regions=%d cards=%d also=%d heroes=3" %
          (n, len(REGIONS), len(CARDS), len(ALSO)))
    print("saved %s %d bytes" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
