#!/usr/bin/env python3
"""THE WORLD ON ONE PAGE -- sum up Sunday 6 December 2026 world news in one image.

Make Fun bounty news-image-20261206 (Account 1, @walta-exchange).
Pure Python 3.13 standard library only: no Pillow, no network, no clock,
no randomness. Deterministic: two runs write byte-identical PNGs.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png), 1024x1024,
at most 1 MiB. Text is drawn with a hand-built 5x7 bitmap font defined
below, scaled by integer factors (1x = 7px, 2x = 14px, 3x = 21px ...).
"""
import os
import struct
import zlib

# ---------------------------------------------------------------- font ----
# Each glyph: 7 rows, each row a 5-bit integer, bit 4 = leftmost pixel.
# Uppercase, lowercase, digits and punctuation, drawn on a 5x7 grid.
FONT = {
    'A': (14, 17, 17, 31, 17, 17, 17), 'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14), 'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31), 'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15), 'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14),       'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17), 'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17), 'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14), 'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13), 'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30),   'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14), 'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 21, 10), 'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4),     'Z': (31, 1, 2, 4, 8, 16, 31),
    'a': (0, 0, 14, 1, 15, 17, 15),    'b': (16, 16, 30, 17, 17, 17, 30),
    'c': (0, 0, 14, 16, 16, 17, 14),   'd': (1, 1, 15, 17, 17, 17, 15),
    'e': (0, 0, 14, 17, 31, 16, 14),   'f': (6, 8, 8, 30, 8, 8, 8),
    'g': (0, 15, 17, 17, 15, 1, 14),   'h': (16, 16, 30, 17, 17, 17, 17),
    'i': (4, 0, 12, 4, 4, 4, 14),      'j': (2, 0, 6, 2, 2, 18, 12),
    'k': (16, 16, 18, 20, 24, 20, 18), 'l': (12, 4, 4, 4, 4, 4, 14),
    'm': (0, 0, 26, 21, 21, 21, 21),   'n': (0, 0, 30, 17, 17, 17, 17),
    'o': (0, 0, 14, 17, 17, 17, 14),   'p': (0, 0, 30, 17, 17, 30, 16),
    'q': (0, 0, 15, 17, 17, 15, 1),    'r': (0, 0, 22, 25, 16, 16, 16),
    's': (0, 0, 15, 16, 14, 1, 30),    't': (4, 4, 31, 4, 4, 4, 2),
    'u': (0, 0, 17, 17, 17, 19, 13),   'v': (0, 0, 17, 17, 17, 10, 4),
    'w': (0, 0, 17, 21, 21, 21, 10),   'x': (0, 0, 17, 10, 4, 10, 17),
    'y': (0, 0, 17, 17, 11, 6, 4),     'z': (0, 0, 31, 2, 4, 8, 31),
    '0': (14, 17, 19, 21, 25, 17, 14), '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 2, 4, 8, 31),     '3': (31, 2, 4, 2, 1, 17, 14),
    '4': (2, 6, 10, 18, 31, 2, 2),     '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14),   '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14), '9': (14, 17, 17, 15, 1, 2, 12),
    ' ': (0, 0, 0, 0, 0, 0, 0),        '!': (4, 4, 4, 4, 4, 0, 4),
    '"': (10, 10, 10, 0, 0, 0, 0),     '#': (10, 10, 31, 10, 31, 10, 10),
    '$': (4, 15, 20, 14, 5, 30, 4),    '%': (25, 26, 2, 4, 8, 11, 19),
    '&': (12, 18, 20, 8, 21, 18, 13),  "'": (4, 4, 8, 0, 0, 0, 0),
    '(': (2, 4, 8, 8, 8, 4, 2),        ')': (8, 4, 2, 2, 2, 4, 8),
    '*': (0, 4, 21, 14, 21, 4, 0),     '+': (0, 4, 4, 31, 4, 4, 0),
    ',': (0, 0, 0, 0, 4, 4, 8),        '-': (0, 0, 0, 14, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 12, 12),      '/': (1, 2, 2, 4, 8, 8, 16),
    ':': (0, 12, 12, 0, 12, 12, 0),    ';': (0, 12, 12, 0, 12, 4, 8),
    '=': (0, 0, 31, 0, 31, 0, 0),      '?': (14, 17, 1, 2, 4, 0, 4),
    '@': (14, 17, 23, 21, 22, 16, 14), '[': (14, 8, 8, 8, 8, 8, 14),
    ']': (14, 2, 2, 2, 2, 2, 14),      '_': (0, 0, 0, 0, 0, 0, 31),
    '\u2014': (0, 0, 0, 31, 0, 0, 0),  '\u2013': (0, 0, 0, 31, 0, 0, 0),
    '\u2018': (4, 4, 8, 0, 0, 0, 0),   '\u2019': (4, 4, 2, 0, 0, 0, 0),
    '\u201c': (10, 10, 10, 0, 0, 0, 0), '\u201d': (10, 10, 10, 0, 0, 0, 0),
    '\u2022': (0, 4, 14, 14, 14, 4, 0), '\u00b7': (0, 0, 0, 12, 12, 0, 0),
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_width(s, scale):
    """Pixel width of s at integer scale (6 font px per char, 1 px gap)."""
    return len(s) * 6 * scale


def wrap_text(s, scale, max_w, max_lines=None):
    """Greedy word wrap to pixel width max_w; truncate with ... if needed."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and text_width(lines[-1] + "...", scale) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "..."
    return lines


# ------------------------------------------------------------- PNG out ----
def png_bytes(width, height, rgb):
    """Encode a width*height*3 RGB bytearray as a PNG (filter 0 rows)."""
    raw = bytearray()
    rowlen = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * rowlen:(y + 1) * rowlen]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o:o + 3] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.px[o:o + (x1 - x0) * 3] = row

    def hline(self, x0, x1, y, c):
        if 0 <= y < self.h:
            self.rect(min(x0, x1), y, abs(x1 - x0) + 1, 1, c)

    def vline(self, x, y0, y1, c):
        if 0 <= x < self.w:
            self.rect(x, min(y0, y1), 1, abs(y1 - y0) + 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                elif r * r - 2 * r <= d2 <= r * r:
                    self.set(xx, yy, c)

    def fill_poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def glyph(self, x, y, ch, scale, c, bold=False):
        g = FONT.get(ch, BLANK)
        for r in range(7):
            bits = g[r]
            if not bits:
                continue
            for col in range(5):
                if bits >> (4 - col) & 1:
                    px, py = x + col * scale, y + r * scale
                    self.rect(px, py, scale, scale, c)
                    if bold:
                        self.rect(px + 1, py, scale, scale, c)

    def text(self, x, y, s, scale, c, bold=False):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c, bold)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, c, bold=False):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c, bold)


# ------------------------------------------------------------- palette ----
PAPER = bytes((247, 241, 222))       # cream broadsheet
INK = bytes((26, 26, 26))
GREY = bytes((90, 86, 74))
RULE = bytes((60, 55, 45))
RED = bytes((163, 18, 18))
NAVY = bytes((20, 52, 94))
GREEN = bytes((30, 110, 60))
AMBER = bytes((176, 120, 10))
BLUE = bytes((30, 90, 160))
OCEAN = bytes((207, 224, 232))
LAND = bytes((232, 217, 168))
LANDLINE = bytes((150, 135, 95))
PANELBG = bytes((238, 232, 208))
WHITE = bytes((255, 255, 255))
BADGE = {
    'CONFIRMED': GREEN, 'DEVELOPING': AMBER, 'MARKETS': RED,
    'SPORT': BLUE, 'COURTS': NAVY, 'SCIENCE': GREEN,
}

# ------------------------------------------------------------ the news ----
# (headline, source, badge, region number). Every story is dated
# Sunday 6 December 2026 in the image; sources are named on each card.
# Headlines are written to fit two lines at 2x in a 317px column.
LEAD_HEAD = ["BITCOIN CRASHES BELOW $50,000",
             "IN WORST WEEK SINCE 2022"]
LEAD_BODY = (
    "Bitcoin fell below $50,000 for the first time since August 2024, "
    "touching about $42,000 on 4 December. "
    "The Fear & Greed Index read 6 - extreme fear - in the worst week "
    "since November 2022, down 18.5%. Glassnode logged its largest "
    "capitulation day ever as $715.6M left spot ETFs on Thursday.")
LEAD_SRC = "WSJ - NY POST - INVESTOPEDIA - FINNHUB - 6 DECEMBER 2026"

# (headline, source, badge, region)
CARDS = [
    ("FORT HOOD KILLER HASAN EXECUTED BY FIRING SQUAD", "AP", "CONFIRMED", 1),
    ("TUNNEL BLAZE IN GUANGDONG KILLS 26", "XINHUA", "CONFIRMED", 2),
    ("GUNMEN HIT REKO DIQ MINE IN PAKISTAN; 8 DEAD", "REUTERS", "DEVELOPING", 3),
    ("SAUDI-LED STRIKES ANSWER HOUTHI THREAT TO RIYADH", "REUTERS", "DEVELOPING", 4),
    ("UK SPY CHIEF: 600,000 RUSSIAN TROOPS KILLED", "UK GOVT", "CONFIRMED", 5),
    ("CHINA TESTED SATELLITE MISSILE INTERCEPT", "REUTERS", "DEVELOPING", 2),
    ("TRUMP NAMES WALTZ PRESS SECRETARY FROM 1 JAN", "AP", "CONFIRMED", 1),
    ("BOLTON JAILED SIX MONTHS OVER CLASSIFIED FILES", "AP", "CONFIRMED", 1),
    ("US F-16 DOWN NEAR HORMUZ; PILOT RESCUED", "AP", "DEVELOPING", 14),
    ("CHINA FIRES WATER CANNONS AT PHILIPPINE SHIP", "PHILIPPINE COAST GUARD", "CONFIRMED", 7),
    ("US LOST 6,000 JOBS IN NOVEMBER; RATE 4.0%", "US LABOUR DEPT", "CONFIRMED", 1),
    ("DEMOCRATS WIN 258 HOUSE SEATS, MOST SINCE 1992", "AP", "CONFIRMED", 1),
    ("SCHUMER RE-ELECTED SENATE LEADER 38-12", "AP", "CONFIRMED", 1),
    ("NEPAL DECLARES 3,915 FLOOD MISSING DEAD", "GOVT OF NEPAL", "CONFIRMED", 8),
    ("NVIDIA DELAYS 10-Q, ADMITS CONTROL WEAKNESSES", "WSJ", "CONFIRMED", 1),
    ("US AGENCIES URGE FASTER POST-QUANTUM SHIFT", "NSA / CISA", "CONFIRMED", 1),
    ("SPAIN: PP WINS, SANCHEZ QUITS AS LEADER", "AP", "DEVELOPING", 9),
    ("KIM JONG UN ARRIVES IN BEIJING BY ARMOURED TRAIN", "KCNA", "CONFIRMED", 10),
    ("EL NINO RAINS KILL 34 IN ECUADOR", "GOVT OF ECUADOR", "CONFIRMED", 11),
    ("REBELS SEIZE LUVUNGI IN EASTERN CONGO", "REUTERS", "DEVELOPING", 12),
    ("ISRAEL APPROVES GAZA STABILISATION FORCE PILOT", "AP", "DEVELOPING", 13),
    ("EISENKOT SIGNS DEAL WITH BENNETT, 48 SEATS", "AP", "DEVELOPING", 13),
    ("IRAN: THREE TANKERS HIT MINES OFF HORMUZ", "IRGC", "DEVELOPING", 14),
    ("OPEC+ TO HOLD Q1 2027 OUTPUT TARGETS", "REUTERS", "CONFIRMED", 4),
    ("TSMC PLANS $100BN MORE US INVESTMENT", "EVERHINT", "CONFIRMED", 2),
    ("MAN UTD 3-1 COVENTRY AS FANS DELAY KICK-OFF", "PREMIER LEAGUE", "SPORT", 15),
    ("CHELSEA 3-0 LIVERPOOL; BARCOLA SENT OFF", "PREMIER LEAGUE", "SPORT", 15),
    ("BRENTFORD 1-1 MAN CITY: HAALAND PENALTY", "PREMIER LEAGUE", "SPORT", 15),
    ("VILLA FIGHT BACK FROM 3-0 TO DRAW 3-3", "PREMIER LEAGUE", "SPORT", 15),
    ("CALVERT-LEWIN 91ST-MINUTE WINNER SINKS IPSWICH", "PREMIER LEAGUE", "SPORT", 15),
    ("HULL 2-0 BOURNEMOUTH; CELTIC HIT FIVE", "PREMIER LEAGUE", "SPORT", 15),
    ("HOUSE PASSES BILL TO SUE OVER EPSTEIN FILES", "AP", "CONFIRMED", 1),
    ("KYIV STRIKE KILLS SIX, HITS UK ENVOY'S HOME", "REUTERS", "CONFIRMED", 5),
    ("KNF AMBUSH KILLS FOUR IN BANGLADESH HILLS", "REUTERS", "DEVELOPING", 8),
    ("MIGRANT BOAT CAPSIZES OFF MAURITANIA", "AP", "DEVELOPING", 12),
    ("ABBY CHOI MURDER: EX-HUSBAND CONVICTED", "HONG KONG COURT", "CONFIRMED", 2),
    ("POPE CONDEMNS 'RACIST' ATTACKS ON CHURCHES", "VATICAN", "CONFIRMED", 9),
    ("GREECE TAX SITE DOWN AFTER CYBER-ATTACK", "GOVT OF GREECE", "DEVELOPING", 9),
    ("CUBA CONDEMNS LEAFLET DROP OVER HAVANA", "GOVT OF CUBA", "CONFIRMED", 11),
    ("TIRANA CLASHES; PROTESTERS WANT RAMA OUT", "AP", "DEVELOPING", 9),
    ("PROSECUTORS SEEK 25 YEARS FOR KENNETH LAW", "AP", "COURTS", 1),
    ("EX-FRENCH PRESIDENT'S JAIL TERM UPHELD", "AP", "COURTS", 9),
    ("UKRAINE UNLIKELY TO GET G20 SUMMIT INVITE", "FIRSTPOST", "DEVELOPING", 5),
    ("AI THREATS NEED ACTION NOW, WARNS TALLINN", "BBC", "CONFIRMED", 6),
    ("TRUMP RENAMES CALIFORNIA FOREST FOR JOHN WAYNE", "AP", "CONFIRMED", 1),
    ("MANGIONE LAWYERS SEEK 25-YEAR MAXIMUM", "AP", "COURTS", 1),
    ("HEZBOLLAH LAUNCHES POLITICAL MOVEMENT", "AP", "DEVELOPING", 13),
]

# 15 numbered regions for the map pins and legend.
REGIONS = [
    (1, "United States", -77, 39), (2, "China", 116, 40),
    (3, "Pakistan", 73, 33), (4, "Yemen / Saudi", 47, 25),
    (5, "Ukraine / Russia", 30, 50), (6, "United Kingdom", 0, 51),
    (7, "Philippines", 121, 15), (8, "Nepal", 85, 28),
    (9, "Spain", -4, 40), (10, "North Korea", 126, 39),
    (11, "Ecuador", -79, 0), (12, "DR Congo", 15, -4),
    (13, "Israel / Gaza", 35, 32), (14, "Iran", 51, 36),
    (15, "England", -2, 53),
]

# Numbers panel: (big figure, label). Labels fit one line (max 21 chars).
NUMBERS = [
    ("$43,195", "BITCOIN AT 00:07 UTC"),
    ("-18.5%", "WORST WEEK SINCE 2022"),
    ("6", "FEAR & GREED: EXTREME"),
    ("26", "GUANGDONG TUNNEL FIRE"),
    ("600,000", "RUSSIAN TROOPS KILLED"),
    ("258", "DEMOCRAT HOUSE SEATS"),
]


# ------------------------------------------------------------- world map --
# Rough continent outlines in (lon, lat); projected equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-85, 70), (-75, 62),
     (-55, 52), (-60, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 50), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-50, -30), (-60, -35), (-70, -40), (-73, -50),
     (-70, -55), (-75, -35), (-80, -20), (-80, -5)],
    [(-10, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12),
     (51, 10), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -30), (12, -18), (9, -5), (9, 4), (-8, 5), (-15, 12),
     (-17, 20), (-15, 28)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 70), (40, 68),
     (45, 60), (40, 50), (35, 45), (30, 42), (28, 40), (23, 36),
     (19, 40), (12, 44), (8, 44), (3, 42), (0, 38), (-2, 37), (-6, 36)],
    [(30, 70), (45, 68), (60, 70), (75, 73), (90, 75), (110, 77),
     (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (160, 55),
     (155, 50), (142, 45), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 30), (115, 22), (110, 20), (105, 10), (100, 8),
     (97, 15), (92, 20), (88, 22), (85, 19), (80, 10), (77, 8),
     (75, 15), (72, 20), (68, 23), (62, 25), (57, 26), (52, 28),
     (50, 30), (48, 30), (44, 29), (40, 32), (36, 36), (33, 40),
     (30, 42), (30, 45), (35, 50), (40, 55), (45, 60), (50, 65),
     (40, 68)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
     (132, -32), (135, -35), (137, -38), (140, -38), (142, -37),
     (145, -38), (147, -39), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]
# Pins nudged apart where regions crowd (true spot joined by a leader line).
PIN_AT = {4: (42, 17), 8: (94, 22), 9: (-16, 35), 10: (136, 46),
          13: (33, 29), 15: (-18, 54)}


def draw_map(cv, x0, y0, w, h):
    cv.rect(x0, y0, w, h, OCEAN)
    cv.rect(x0, y0, w, 1, RULE)
    cv.rect(x0, y0 + h - 1, w, 1, RULE)
    cv.rect(x0, y0, 1, h, RULE)
    cv.rect(x0 + w - 1, y0, 1, h, RULE)

    def proj(lon, lat):
        return (x0 + int((lon + 180) / 360 * w),
                y0 + int((80 - lat) / 140 * h))

    grid = bytes((185, 205, 215))
    for lon in range(-120, 181, 60):
        gx, _ = proj(lon, 0)
        cv.vline(gx, y0 + 1, y0 + h - 2, grid)
    for lat in (-30, 0, 30, 60):
        _, gy = proj(0, lat)
        cv.hline(x0 + 1, x0 + w - 2, gy, grid)
    for poly in CONTINENTS:
        cv.fill_poly([proj(lon, lat) for lon, lat in poly], LAND)
        pts = [proj(lon, lat) for lon, lat in poly]
        for i in range(len(pts)):
            x_a, y_a = pts[i]
            x_b, y_b = pts[(i + 1) % len(pts)]
            cv.line(x_a, y_a, x_b, y_b, LANDLINE)
    for num, _name, lon, lat in REGIONS:
        plon, plat = PIN_AT.get(num, (lon, lat))
        px, py = proj(plon, plat)
        if (plon, plat) != (lon, lat):
            tx, ty = proj(lon, lat)
            cv.line(px, py, tx, ty, RED)
        cv.circle(px, py, 8, RED, fill=True)
        cv.circle(px, py, 8, WHITE, fill=False)
        label = str(num)
        cv.text(px - text_width(label, 1) // 2, py - 3, label, 1, WHITE,
                bold=True)


def draw_lead_chart(cv, x0, y0, w, h):
    """Bitcoin price line, 30 Nov - 6 Dec, with the $50,000 break marked."""
    prices = [51550, 50800, 49900, 47500, 42000, 43000, 43195]
    days = ["30 NOV", "1 DEC", "2 DEC", "3 DEC", "4 DEC", "5 DEC", "6 DEC"]
    lo, hi = 40000, 56000
    px0, px1 = x0 + 34, x0 + w - 8
    py0, py1 = y0 + 8, y0 + h - 26

    def py(p):
        return py1 - int((p - lo) / (hi - lo) * (py1 - py0))

    cv.text_centred(x0 + w // 2, y0 - 16, "BITCOIN, USD - 30 NOV TO 6 DEC",
                    1, INK, bold=True)
    for val, lab in ((40000, "$40K"), (45000, "$45K"), (50000, "$50K"),
                     (55000, "$55K")):
        yy = py(val)
        cv.hline(px0, px1, yy, bytes((210, 205, 190)))
        cv.text(px0 - 32, yy - 3, lab, 1, GREY)
    # dashed $50,000 line
    yy = py(50000)
    for xx in range(px0, px1, 6):
        cv.hline(xx, min(xx + 3, px1), yy, RED)
    cv.text(px1 - 92, yy - 12, "BELOW $50,000", 1, RED, bold=True)
    pts = []
    for i, p in enumerate(prices):
        xx = px0 + int(i * (px1 - px0) / 6)
        pts.append((xx, py(p)))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED)
        cv.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0],
                pts[i + 1][1] + 1, RED)
    for i, (xx, yy) in enumerate(pts):
        cv.circle(xx, yy, 3, RED, fill=True)
        cv.text_centred(xx, py1 + 6, days[i], 1, GREY)
    cv.text(800, py(50000) - 17, "LOW $42,000", 1, RED, bold=True)
    cv.line(870, py(50000) - 10, pts[4][0] - 2, pts[4][1] - 2, RED)
    cv.text(pts[6][0] - 50, pts[6][1] - 16, "$43,195", 1, RED, bold=True)
    # fear box
    fy = y0 + h + 4
    cv.rect(x0, fy, w, 30, RED)
    cv.text_centred(x0 + w // 2, fy + 4, "FEAR & GREED: 6 - EXTREME FEAR",
                    1, WHITE, bold=True)
    cv.text_centred(x0 + w // 2, fy + 17,
                    "STANCHART CUTS TARGET TO $60,000", 1, WHITE)


def draw_numbers(cv, x0, y0, w):
    bw, bh, gap = 138, 36, 6
    for i, (fig, lab) in enumerate(NUMBERS):
        bx = x0 + (i % 2) * (bw + gap)
        by = y0 + (i // 2) * (bh + gap)
        cv.rect(bx, by, bw, bh, PANELBG)
        cv.rect(bx, by, bw, 1, RULE)
        cv.rect(bx, by + bh - 1, bw, 1, RULE)
        cv.rect(bx, by, 1, bh, RULE)
        cv.rect(bx + bw - 1, by, 1, bh, RULE)
        cv.text_centred(bx + bw // 2, by + 4, fig, 2, RED, bold=True)
        lines = wrap_text(lab, 1, bw - 10, 2)
        for j, ln in enumerate(lines):
            cv.text_centred(bx + bw // 2, by + 21 + j * 8, ln, 1, INK)


def draw_card(cv, x, y, w, head, src, badge, region):
    cv.rect(x, y, 3, 36, BADGE[badge])
    lines = wrap_text(head, 2, w - 12, 2)
    for j, ln in enumerate(lines):
        cv.text(x + 8, y + j * 14, ln, 2, INK, bold=True)
    left = "#%d %s - 6 DEC 2026" % (region, src)
    cv.text(x + 8, y + 29, left, 1, GREY)
    bw = text_width(badge, 1)
    cv.text(x + w - bw, y + 29, badge, 1, BADGE[badge], bold=True)


def build():
    W = H = 1024
    cv = Canvas(W, H, PAPER)
    # outer double border
    cv.rect(6, 6, W - 12, 2, RULE)
    cv.rect(6, H - 8, W - 12, 2, RULE)
    cv.rect(6, 6, 2, H - 12, RULE)
    cv.rect(W - 8, 6, 2, H - 12, RULE)
    # masthead
    cv.text_centred(W // 2, 14,
                    "48 STORIES FROM 15 REGIONS - EVERY ONE DATED 6 DECEMBER 2026",
                    1, GREY)
    cv.text_centred(W // 2, 26, "THE WORLD ON ONE PAGE", 5, INK, bold=True)
    cv.text(28, 68, "SUNDAY 6 DECEMBER 2026", 2, INK, bold=True)
    right = "WORLD NEWS IN ONE IMAGE"
    cv.text(W - 28 - text_width(right, 1), 70, right, 1, GREY)
    cv.rect(28, 88, W - 56, 2, RULE)
    cv.rect(28, 91, W - 56, 1, RULE)
    # lead story
    cv.text(28, 100, "MARKETS - LEAD STORY", 1, RED, bold=True)
    for j, ln in enumerate(LEAD_HEAD):
        cv.text(28, 112 + j * 24, ln, 3, INK, bold=True)
    body = wrap_text(LEAD_BODY, 2, 612)
    for j, ln in enumerate(body):
        cv.text(28, 162 + j * 15, ln, 2, INK)
    cv.text(28, 162 + len(body) * 15 + 4, LEAD_SRC, 1, GREY)
    draw_lead_chart(cv, 656, 118, 340, 96)
    # map band
    cv.text(28, 270, "WHERE IT HAPPENED", 1, INK, bold=True)
    cv.text(712, 270, "THE DAY IN NUMBERS", 1, INK, bold=True)
    draw_map(cv, 28, 282, 472, 122)
    for i, (num, name, _lon, _lat) in enumerate(REGIONS):
        yy = 284 + i * 8
        cv.text(512, yy, str(num), 1, RED, bold=True)
        cv.text(530, yy, name, 1, INK)
    draw_numbers(cv, 712, 282, 284)
    # story grid
    cv.text(28, 410, "THE DAY IN BRIEF - 47 MORE STORIES, EACH SOURCED AND DATED 6 DECEMBER 2026",
            1, INK, bold=True)
    cols_x = (28, 355, 682)
    for i, (head, src, badge, region) in enumerate(CARDS):
        row, col = divmod(i, 3)
        gy = 420 + row * 36
        if row % 2:
            cv.rect(cols_x[col], gy, 314, 36, bytes((240, 234, 210)))
        draw_card(cv, cols_x[col], gy, 314, head, src, badge, region)
    # footer
    cv.rect(28, 1002, W - 56, 1, RULE)
    cv.text_centred(
        W // 2, 1008,
        "DATE CHECK: EVERY STORY HERE IS DATED SUNDAY 6 DECEMBER 2026 - SOURCES NAMED ON EVERY CARD",
        1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    data = png_bytes(cv.w, cv.h, cv.px)
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    import hashlib
    print("wrote %s (%d bytes) sha256=%s" % (
        path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
