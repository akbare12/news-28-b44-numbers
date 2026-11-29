import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
NAVY = (17, 34, 58)
GOLD = (230, 195, 107)
INK = (15, 23, 42)
CRIMSON = (153, 27, 27)
RED = (220, 38, 38)
CARD_BG = (255, 255, 255)
BORDER = (198, 188, 168)
MUTED = (110, 110, 105)
MAP_BG = (213, 227, 234)
MAP_LAND = (168, 188, 168)
GREEN = (34, 120, 60)
AMBER = (176, 118, 18)
SKY = (186, 214, 230)
HILL = (140, 165, 130)
SAND = (222, 205, 170)

def font(name, size):
    p = "/usr/share/fonts/truetype/dejavu/%s.ttf" % name
    try:
        return ImageFont.truetype(p, size)
    except Exception:
        return ImageFont.load_default()

def SERIF_B(s): return font("DejaVuSerif-Bold", s)
def SERIF(s): return font("DejaVuSerif", s)
def SERIF_I(s): return font("DejaVuSerif-Italic", s)
def SANS(s): return font("DejaVuSans", s)
def SANS_B(s): return font("DejaVuSans-Bold", s)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(d, text, f, maxw, maxlines):
    lines = wrap(d, text, f, maxw)
    assert len(lines) <= maxlines, "overflow: %r -> %d lines" % (text, len(lines))
    return lines

PILL = {"CONFIRMED": GREEN, "CLAIM": RED, "REPORTED": AMBER, "OFFICIAL": NAVY}

# --- data: 35 stories = 3 lead + 8 cards + 24 briefs ---
LEAD = [
    dict(num=1, tag="SCHOOL BLAST", pill="CONFIRMED",
         kicker="SOUTH ASIA · Asadabad, Kunar",
         head="Blast beside an Afghan school kills 10",
         sub="10 dead, 110 hurt — Interior Ministry count",
         body="Explosives depot of a mining company blew up, officials say",
         meta="≈05:30 UTC · Al Jazeera · UPI · AFP", scene="blast"),
    dict(num=2, tag="DRONE CLAIM", pill="CLAIM",
         kicker="EUROPE · Moscow",
         head="Russia says it downed 1,246 Ukrainian drones",
         body="1,246 overnight, defence ministry says",
         body2="Unverified: 400+ aimed at Moscow",
         meta="≈05:00 UTC · Reuters · Globe and Mail", scene="drones"),
    dict(num=3, tag="LOCAL VOTE", pill="CONFIRMED",
         kicker="TAIPEI · EAST ASIA · ELECTION",
         head="KMT keeps Taipei and 11 posts; DPP doubles to 10",
         body="Chiang, KMT: 53.7% vs Shen 45.7%",
         body2="22 cities and counties · unofficial count",
         meta="08:00 UTC polls close · Focus Taiwan · AP", scene="vote"),
]

CARDS = [
    dict(num=4, tag="LABOR OUT", pill="CONFIRMED",
         kicker="OCEANIA · Melbourne",
         head="Victoria's Coalition ends 12 years of Labor rule",
         body="12 years of Labor government end",
         body2="Labor concedes; Wilson to be premier",
         meta="09:30 UTC · ABC · Guardian", scene="labor"),
    dict(num=5, tag="SEA RESCUES", pill="CONFIRMED",
         kicker="EUROPE · Crete, Greece",
         head="About 1,000 migrants reach Crete in one day",
         body="About 1,000 landed in a day, coast guard",
         body2="2 dead, 41 rescued off Gavdos islet",
         meta="Sat · Reuters · AP", scene="sea"),
    dict(num=6, tag="WEDDING HIT", pill="REPORTED",
         kicker="SE ASIA · Moe Bye",
         head="Myanmar wedding air strike: 21 dead, group says",
         body="21 dead incl. 5 children, rights group",
         body2="Army bombs, witnesses told AFP",
         meta="≈12:00 UTC · AFP · Al Jazeera", scene="village"),
    dict(num=7, tag="UNITY OFFER", pill="CONFIRMED",
         kicker="MIDDLE EAST · Jerusalem",
         head="Netanyahu offers rival Eisenkot first turn as PM",
         body="Rotation deal offered; no answer yet",
         body2="Eisenkot holds the mandate to 6 Dec",
         meta="≈18:00 UTC · Times of Israel · Haaretz", scene="flags"),
    dict(num=8, tag="M5.0 QUAKE", pill="CONFIRMED",
         kicker="NORTH AMERICA · Los Angeles",
         head="M5.0 quake shakes Los Angeles; no injuries",
         body="M5.0 strongest there in 12 years, USGS",
         body2="Off Manhattan Beach; 40+ aftershocks",
         meta="17:30 UTC · USGS · NBC · CBS LA", scene="quake"),
    dict(num=9, tag="100th PARADE", pill="CONFIRMED",
         kicker="NORTH AMERICA · New York",
         head="Macy's 100th parade marches, 2 days late",
         body="First weather postponement, Macy's says",
         body2="A storm put it off 2 days, from Thursday",
         meta="13:30 UTC · CBS New York · ABC News · CNN", scene="parade"),
    dict(num=10, tag="SEA COURT", pill="OFFICIAL",
         kicker="S. ATLANTIC · Falklands",
         head="Sea court rejects Argentina bid to halt Falklands oil",
         body="18-3 vote of judges, ITLOS, Hamburg",
         body2="Sea Lion oil drilling can go ahead",
         meta="Sat · CNN · BBC", scene="court"),
    dict(num=11, tag="FINAL", pill="OFFICIAL",
         kicker="LATIN AMERICA · Montevideo",
         head="Palmeiras beat Estudiantes 1-0 to win the Libertadores",
         body="4th title · Ramón Sosa header, minute 52",
         body2="Final in Montevideo ends 1-0",
         meta="20:00 UTC kick-off · FIFA.com", scene="final"),
]

BRIEFS = [
    (12, "Kamchatka Deep M6.7 quake, no damage", "USGS"),
    (13, "Albania Student protest turns violent, 30+ hurt", "AP"),
    (14, "Kyiv Holodomor famine day marked", "Presidency"),
    (15, "Kyiv Russian drones kill 1, hurt 5", "Ukrinform, UNN"),
    (16, "Bryansk Russia says drone hit bus: 9 hurt", "Reuters"),
    (17, "Saudi Arabia says Houthi missile downed", "Reuters"),
    (18, "West Bank settler attacks wound 6", "Anadolu"),
    (19, "Paris 8 nations urge a Palestinian vote", "France 24"),
    (20, "New Delhi WHO urges measles action", "WHO"),
    (21, "Virginia 51 measles cases since October", "Free Press"),
    (22, "Wyoming Up to 18 inches of snow forecast", "NWS"),
    (23, "Kazakhstan Cyclone brings snow", "Kazhydromet"),
    (24, "Peru, Ecuador El Niño rains bring floods", "AP"),
    (25, "Honduras Bus crash kills at least 8", "La Prensa"),
    (26, "DR Congo Families flee army–M23 clashes", "SABC"),
    (27, "Algiers Algeria holds local elections", "APS"),
    (28, "Sarawak State poll nominations close", "Bernama"),
    (29, "US Small Business Saturday shopping day", "SBA"),
    (30, "Atlanta Braves sign pitcher Mahle for $40m", "Braves"),
    (31, "Qatar George Russell takes F1 pole", "F1"),
    (32, "Tokyo Malinin wins NHK Trophy skating", "AP"),
    (33, "London All Blacks beat England 26–8", "NZ Herald"),
    (34, "Bologna Davis Cup semi: Spain beat GB 2–0", "LTA"),
    (35, "Christchurch India 116/6 after NZ 356", "Cricinfo"),
]

KPI = [("110", "hurt in Kunar"), ("M6.7", "Kamchatka quake"),
       ("21", "dead in Myanmar"), ("9", "hurt in Bryansk"),
       ("5", "hurt in Kyiv"), ("30+", "hurt in Albania")]

UTC = [("≈05:30", "Kunar blast"), ("08:00", "Taiwan polls close"),
       ("09:30", "Victoria concession"), ("13:30", "Macy's parade"),
       ("17:30", "LA quake"), ("20:00", "Libertadores kick-off")]

REGIONS = {"East Asia": 2, "South Asia": 2, "Europe": 9, "Oceania": 2,
           "SE Asia": 2, "Middle East": 4, "North America": 6,
           "S. Atlantic": 1, "Latin America": 3, "Africa": 2, "Asia-Pacific": 2}

DATECHECK = ("Other days' news, left out: Uganda Ebola trial (Fri 27) · "
             "Black Friday (Fri 27) · US bank failure (Fri 27) · Nizhyn strike (Fri 27) · "
             "Kenya cult verdict (Fri 27) · German budget (Fri 27) · MSF Gaza strike (Fri 27) · "
             "Pacific Archer (Thu 26) · COP31 collapse (Sun 22) · Spain votes (Sun 29).")

# sanity gates: 35 = 3 lead + 8 cards + 24 briefs; regions sum to 35
assert len(LEAD) == 3 and len(CARDS) == 8 and len(BRIEFS) == 24
assert sum(REGIONS.values()) == 35
assert 3 + 8 + 24 == 35

# --- flat-vector scenes (drawn, not photos) ---
def scene(d, x, y, w, h, kind):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=HILL)
    if kind == "blast":
        d.polygon([(x + 8, y + h - 12), (x + w * 0.30, y + 8), (x + w * 0.55, y + h - 12)], fill=(120, 140, 120))
        d.polygon([(x + w * 0.45, y + h - 12), (x + w * 0.75, y + 4), (x + w, y + h - 12)], fill=(105, 128, 105))
        bx, by, bw, bh = x + w * 0.10, y + h - 34, w * 0.30, 22
        d.rectangle([bx, by, bx + bw, by + bh], fill=(235, 225, 200), outline=INK, width=1)
        d.polygon([(bx - 4, by), (bx + bw / 2, by - 10), (bx + bw + 4, by)], fill=CRIMSON)
        for wx in range(3):
            d.rectangle([bx + 6 + wx * (bw / 3), by + 6, bx + 14 + wx * (bw / 3), by + 14], fill=NAVY)
        cx, cy = x + w * 0.72, y + 16
        for ox, oy, r in [(0, 0, 13), (-11, 4, 9), (11, 4, 9), (0, -8, 10)]:
            d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=(240, 150, 40))
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(120, 60, 20))
    elif kind == "drones":
        d.rectangle([x, y, x + w, y + h], fill=NAVY)
        for r in (10, 20, 30):
            d.arc([x + w - 40 - r, y + h - 14 - r, x + w - 40 + r, y + h - 14 + r], 180, 360, fill=GOLD, width=2)
        for dx, dy in [(0.25, 0.35), (0.5, 0.25), (0.7, 0.45)]:
            px, py = x + w * dx, y + h * dy
            d.ellipse([px - 3, py - 2, px + 3, py + 2], fill=(255, 255, 255))
            d.line([px - 7, py, px + 7, py], fill=(255, 255, 255), width=1)
    elif kind == "vote":
        d.rectangle([x, y, x + w, y + h], fill=(235, 240, 235))
        base = y + h - 8
        bars = [(0.12, 0.75, (40, 90, 160)), (0.42, 0.20, (150, 150, 150)), (0.66, 0.68, (34, 120, 60))]
        for fx, fh, col in bars:
            bw = w * 0.20
            d.rectangle([x + w * fx, base - h * fh, x + w * fx + bw, base], fill=col)
        d.rectangle([x + w * 0.12, base - h * 0.75 - 12, x + w * 0.32, base - h * 0.75], fill=NAVY)
        d.text((x + w * 0.14, base - h * 0.75 + 4), "11", font=SANS_B(9), fill=(255, 255, 255))
    elif kind == "labor":
        d.rectangle([x, y, x + w, y + h], fill=(228, 232, 228))
        d.rectangle([x + w * 0.15, y + h * 0.35, x + w * 0.85, y + h - 10], fill=(250, 248, 240), outline=INK, width=1)
        for i in range(4):
            cx = x + w * (0.25 + i * 0.17)
            d.rectangle([cx, y + h * 0.45, cx + 5, y + h - 10], fill=NAVY)
        d.polygon([(x + w * 0.10, y + h * 0.35), (x + w * 0.5, y + 6), (x + w * 0.90, y + h * 0.35)], fill=CRIMSON)
    elif kind == "sea":
        d.rectangle([x, y, x + w, y + h], fill=(150, 190, 215))
        for i in range(3):
            wy = y + h * (0.55 + i * 0.15)
            d.arc([x + 6 + i * 8, wy - 5, x + w - 6 - i * 8, wy + 5], 180, 360, fill=(255, 255, 255), width=2)
        bx, by = x + w * 0.35, y + h * 0.30
        d.polygon([(bx, by), (bx + w * 0.30, by), (bx + w * 0.15, by + 14)], fill=(255, 255, 255))
        d.rectangle([bx - 4, by + 14, bx + w * 0.34, by + 20], fill=(120, 70, 40))
    elif kind == "village":
        d.polygon([(x + 4, y + h - 10), (x + w * 0.35, y + 6), (x + w * 0.65, y + h - 10)], fill=(120, 140, 120))
        hx, hy = x + w * 0.55, y + h * 0.55
        d.rectangle([hx, hy, hx + w * 0.25, y + h - 10], fill=(235, 225, 200), outline=INK, width=1)
        d.polygon([(hx - 3, hy), (hx + w * 0.125, hy - 10), (hx + w * 0.25 + 3, hy)], fill=(150, 80, 40))
    elif kind == "flags":
        d.rectangle([x, y, x + w, y + h], fill=(235, 238, 235))
        for i, col in enumerate([(40, 90, 160), (255, 255, 255)]):
            fx = x + w * (0.20 + i * 0.40)
            d.line([fx, y + 4, fx, y + h - 8], fill=INK, width=2)
            d.polygon([(fx, y + 4), (fx + w * 0.28, y + 10), (fx, y + 16)], fill=col, outline=INK)
    elif kind == "quake":
        d.rectangle([x, y, x + w, y + h], fill=(232, 228, 218))
        for i in range(3):
            bx = x + w * (0.10 + i * 0.30)
            d.rectangle([bx, y + h * 0.30, bx + w * 0.20, y + h - 10], fill=(200, 190, 170), outline=INK, width=1)
        d.line([x + 4, y + h - 10, x + w * 0.45, y + h * 0.55, x + w * 0.55, y + h - 6, x + w - 4, y + h * 0.7], fill=CRIMSON, width=2)
    elif kind == "parade":
        d.rectangle([x, y, x + w, y + h], fill=(200, 220, 240))
        for i, col in enumerate([(220, 60, 60), (40, 90, 160), (240, 180, 40)]):
            cx = x + w * (0.22 + i * 0.28)
            cy = y + h * 0.30
            d.ellipse([cx - 9, cy - 11, cx + 9, cy + 11], fill=col, outline=INK, width=1)
            d.line([cx, cy + 11, cx, y + h - 8], fill=INK, width=1)
    elif kind == "court":
        d.rectangle([x, y, x + w, y + h], fill=(228, 232, 235))
        d.rectangle([x + w * 0.15, y + h * 0.30, x + w * 0.85, y + h - 8], fill=(250, 248, 240), outline=INK, width=1)
        for i in range(3):
            cx = x + w * (0.25 + i * 0.25)
            d.rectangle([cx, y + h * 0.40, cx + 6, y + h - 8], fill=NAVY)
        d.polygon([(x + w * 0.10, y + h * 0.30), (x + w * 0.5, y + 4), (x + w * 0.90, y + h * 0.30)], fill=NAVY)
    elif kind == "final":
        d.rectangle([x, y, x + w, y + h], fill=(120, 170, 110))
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(90, 140, 85))
        d.ellipse([x + w * 0.42, y + h * 0.25, x + w * 0.58, y + h * 0.25 + w * 0.16], fill=(255, 255, 255), outline=INK, width=1)
        d.line([x + 6, y + h - 12, x + w - 6, y + h - 12], fill=(255, 255, 255), width=1)
    else:
        d.ellipse([x + w - 22, y + 4, x + w - 8, y + 18], fill=GOLD, outline=(200, 160, 60), width=1)

def trunc(d, text, f, maxw):
    if d.textlength(text, font=f) <= maxw:
        return text
    while text and d.textlength(text + "…", font=f) > maxw:
        text = text[:-1]
    return text + "…"

def pill(d, x, y, text):
    f = SANS_B(9)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 12, y + 15], radius=7, fill=PILL[text])
    d.text((x + 6, y + 3), text, font=f, fill=(255, 255, 255))
    return tw + 12

def badge(d, x, y, n):
    d.ellipse([x, y, x + 20, y + 20], fill=NAVY)
    t = str(n)
    f = SANS_B(11)
    tw = d.textlength(t, font=f)
    d.text((x + 10 - tw / 2, y + 4), t, font=f, fill=(255, 255, 255))

def draw_top(d):
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((10, 6), "THE WORLD IN ONE DAY", font=SANS_B(11), fill=(255, 255, 255))
    r = "35 STORIES · 11 REGIONS · 11 DRAWN SCENES · ALL HAPPENED OR FIRST REPORTED ON SAT 28 NOV 2026"
    f = SANS(10)
    d.text((W - 10 - d.textlength(r, font=f), 7), r, font=f, fill=GOLD)

def draw_masthead(d):
    t = "Saturday 28 November 2026"
    f = SERIF_B(54)
    d.text(((W - d.textlength(t, font=f)) / 2, 28), t, font=f, fill=INK)

def draw_deck(d):
    t = "A blast beside an Afghan school kills 10, Russia claims 1,246 drones downed, Taiwan and Victoria vote"
    f = SERIF_I(18)
    d.text(((W - d.textlength(t, font=f)) / 2, 88), t, font=f, fill=CRIMSON)

def draw_utc(d):
    y = 112
    d.line([10, y + 18, W - 10, y + 18], fill=BORDER, width=1)
    d.text((10, y + 2), "SATURDAY IN UTC", font=SANS_B(10), fill=INK)
    x = 130
    for tm, label in UTC:
        d.text((x, y + 2), tm, font=SANS_B(10), fill=RED)
        x += d.textlength(tm, font=SANS_B(10)) + 4
        d.text((x, y + 2), label, font=SANS(10), fill=INK)
        x += d.textlength(label, font=SANS(10)) + 14
        if (tm, label) != UTC[-1]:
            d.text((x, y + 2), "·", font=SANS(10), fill=MUTED)
            x += 14

def draw_kpi(d):
    y = 138
    cw = (W - 20) / 6
    d.rectangle([10, y, W - 10, y + 32], fill=CARD_BG, outline=BORDER, width=1)
    for i, (big, label) in enumerate(KPI):
        x = 10 + i * cw
        if i:
            d.line([x, y + 5, x, y + 27], fill=BORDER, width=1)
        bf, lf = SERIF_B(17), SANS(9)
        bw = d.textlength(big, font=bf)
        lw = d.textlength(label, font=lf)
        d.text((x + (cw - bw - lw - 6) / 2, y + 7), big, font=bf, fill=NAVY)
        d.text((x + (cw - bw - lw - 6) / 2 + bw + 6, y + 11), label, font=lf, fill=MUTED)

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=BORDER, width=1)
    d.text((x + 8, y + 6), "WHERE IT HAPPENED", font=SANS_B(11), fill=INK)
    d.text((x + w - 8 - d.textlength("pins = picture numbers", font=SANS(9)), y + 7),
           "pins = picture numbers", font=SANS(9), fill=MUTED)
    mx, my, mw, mh = x + 8, y + 26, w - 16, 126
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG)
    polys = [[(18, 28), (78, 12), (118, 22), (108, 58), (68, 78), (28, 68)],
             [(108, 82), (138, 78), (148, 108), (123, 116), (103, 106)],
             [(178, 12), (218, 8), (233, 28), (208, 42), (178, 38)],
             [(178, 48), (218, 42), (233, 68), (213, 98), (183, 82)],
             [(223, 12), (298, 8), (316, 38), (288, 68), (238, 58), (223, 38)],
             [(268, 102), (303, 98), (308, 116), (278, 118)]]
    # scale polygons to map width (316 -> 300)
    sx, sy = mw / 324.0, mh / 126.0
    for poly in polys:
        d.polygon([(mx + px * sx, my + py * sy) for px, py in poly], fill=MAP_LAND)
    pins = [(269, 51, 1), (185, 14, 2), (235, 45, 3), (291, 112, 4),
            (172, 42, 5), (252, 62, 6), (198, 58, 7), (55, 41, 8),
            (95, 34, 9), (100, 108, 10), (122, 88, 11)]
    for px, py, n in pins:
        cx, cy = mx + px * sx, my + py * sy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=NAVY)
        t = str(n)
        f = SANS_B(9)
        tw = d.textlength(t, font=f)
        d.text((cx - tw / 2, cy - 6), t, font=f, fill=(255, 255, 255))
    leg = ["1 Kunar · 2 Moscow · 3 Taipei · 4 Melbourne",
           "5 Crete · 6 Moe Bye · 7 Jerusalem · 8 Los Angeles",
           "9 New York · 10 Falklands · 11 Montevideo"]
    yy = y + h - 42
    for ln in leg:
        d.text((x + 8, yy), ln, font=SANS(9), fill=INK)
        yy += 13

def draw_hero(d, x, y, w, h):
    c = LEAD[0]
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=BORDER, width=1)
    badge(d, x + 8, y + 6, 1)
    f = SANS_B(9)
    tw = d.textlength(c["pill"], font=f)
    pill(d, x + w - 8 - (tw + 12), y + 6, c["pill"])
    d.text((x + 34, y + 9), c["tag"], font=SANS_B(10), fill=RED)
    d.text((x + 34 + d.textlength(c["tag"], font=SANS_B(10)) + 10, y + 9),
           c["kicker"], font=SANS_B(10), fill=INK)
    lines = fit(d, c["head"], SERIF_B(24), w - 20, 2)
    yy = y + 30
    for ln in lines:
        d.text((x + 10, yy), ln, font=SERIF_B(24), fill=INK)
        yy += 27
    d.text((x + 10, y + 84), c["sub"], font=SANS_B(13), fill=NAVY)
    scene(d, x + 10, y + 102, w - 20, 46, c["scene"])
    bl = fit(d, c["body"], SANS(12), w - 20, 2)
    yy = y + 152
    for ln in bl:
        d.text((x + 10, yy), ln, font=SANS(12), fill=INK)
        yy += 14
    d.text((x + 10, y + h - 14), c["meta"], font=SANS(10), fill=MUTED)

def draw_card(d, x, y, w, h, c):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=BORDER, width=1)
    scene(d, x + 1, y + 1, w - 2, 36, c["scene"])
    badge(d, x + 6, y + 6, c["num"])
    f = SANS_B(9)
    tw = d.textlength(c["pill"], font=f)
    pill(d, x + w - 8 - (tw + 12), y + 6, c["pill"])
    d.text((x + 8, y + 42), c["tag"], font=SANS_B(9), fill=RED)
    d.text((x + 8 + d.textlength(c["tag"], font=SANS_B(9)) + 6, y + 42),
           c["kicker"], font=SANS_B(9), fill=INK)
    lines = fit(d, c["head"], SERIF_B(15), w - 16, 3)
    yy = y + 56
    for ln in lines:
        d.text((x + 8, yy), ln, font=SERIF_B(15), fill=INK)
        yy += 17
    bl = fit(d, c["body"], SANS(10), w - 16, 1)
    bl2 = fit(d, c["body2"], SANS(10), w - 16, 1)
    yy = y + 56 + len(lines) * 17 + 2
    for ln in bl + bl2:
        d.text((x + 8, yy), ln, font=SANS(10), fill=INK)
        yy += 12
    d.text((x + 8, y + h - 14), trunc(d, c["meta"], SANS(9), w - 16), font=SANS(9), fill=MUTED)

def draw_card_wide(d, x, y, w, h, c):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=BORDER, width=1)
    scene(d, x + 1, y + 1, 140, h - 2, c["scene"])
    badge(d, x + 8, y + 6, c["num"])
    tx = x + 150
    tw_ = w - 160
    f = SANS_B(9)
    tw = d.textlength(c["pill"], font=f)
    pill(d, x + w - 8 - (tw + 12), y + 6, c["pill"])
    d.text((tx, y + 8), c["tag"], font=SANS_B(9), fill=RED)
    d.text((tx + d.textlength(c["tag"], font=SANS_B(9)) + 6, y + 8),
           c["kicker"], font=SANS_B(9), fill=INK)
    lines = fit(d, c["head"], SERIF_B(14), tw_, 2)
    yy = y + 22
    for ln in lines:
        d.text((tx, yy), ln, font=SERIF_B(14), fill=INK)
        yy += 16
    bl = fit(d, c["body"], SANS(10), tw_, 1)
    bl2 = fit(d, c["body2"], SANS(10), tw_, 1)
    yy += 2
    for ln in bl + bl2:
        d.text((tx, yy), ln, font=SANS(10), fill=INK)
        yy += 12
    d.text((tx, yy + 2), trunc(d, c["meta"], SANS(9), tw_), font=SANS(9), fill=MUTED)

def draw_briefs(d, y):
    d.text((10, y), "ALSO ON SATURDAY 28 NOVEMBER", font=SANS_B(12), fill=CRIMSON)
    d.text((330, y), "24 more stories, each its source", font=SANS(11), fill=MUTED)
    yy = y + 18
    col_w = (W - 20) / 2
    for col in range(2):
        for i in range(12):
            n, head, src = BRIEFS[col * 12 + i]
            x = 10 + col * col_w
            t = "%d %s (%s)" % (n, head, src)
            f = SANS(11)
            assert d.textlength(t, font=f) <= col_w - 8, "brief too long: %r" % t
            d.text((x, yy + i * 11), str(n), font=SANS_B(11), fill=NAVY)
            d.text((x + 22, yy + i * 11), head, font=f, fill=INK)
            sw = d.textlength("(%s)" % src, font=f)
            d.text((x + col_w - 8 - sw, yy + i * 11), "(%s)" % src, font=f, fill=MUTED)

def draw_datecheck(d, y):
    h = 40
    d.rectangle([10, y, W - 10, y + h], outline=RED, width=2)
    d.text((16, y + 5), "DATE CHECK", font=SANS_B(11), fill=RED)
    lines = fit(d, DATECHECK, SANS(11), W - 130, 2)
    yy = y + 5
    for ln in lines:
        d.text((120, yy), ln, font=SANS(11), fill=INK)
        yy += 13
    return h

def draw_footer(d, y):
    d.text((10, y), "OFFICIAL an authority's word · CONFIRMED 2+ outlets · REPORTED witnesses or one outlet · CLAIM one side, unverified · ≈ approx. time · no market moves on a Saturday · all art drawn",
           font=SANS(9), fill=MUTED)
    d.text((10, y + 13), "All 35 stories: Saturday 28 November 2026, UTC. Drawn scenes, not photos.",
           font=SANS(9), fill=MUTED)

def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_top(d)
    draw_masthead(d)
    draw_deck(d)
    draw_utc(d)
    draw_kpi(d)
    # hero row: map LEFT, hero Kunar RIGHT
    draw_map(d, 10, 174, 316, 196)
    draw_hero(d, 334, 174, 680, 196)
    cw = (W - 20 - 3 * 4) / 4
    row2 = [LEAD[1], LEAD[2], CARDS[0], CARDS[1]]
    row3 = [CARDS[2], CARDS[3], CARDS[4], CARDS[5]]
    for i, c in enumerate(row2):
        draw_card(d, 10 + i * (cw + 4), 376, cw, 150, c)
    for i, c in enumerate(row3):
        draw_card(d, 10 + i * (cw + 4), 532, cw, 150, c)
    ww = (W - 20 - 4) / 2
    draw_card_wide(d, 10, 688, ww, 94, CARDS[6])
    draw_card_wide(d, 10 + ww + 4, 688, ww, 94, CARDS[7])
    draw_briefs(d, 788)
    hdc = draw_datecheck(d, 946)
    draw_footer(d, 946 + hdc + 6)
    img.save(out_path, "PNG", optimize=True)
    print("saved", out_path, os.path.getsize(out_path), "bytes")

if __name__ == "__main__":
    render("entry.png")
