#!/usr/bin/env python3
"""The World Today - Friday 4 December 2026.

Draws a newspaper front page summing up the world's news of Friday
4 December 2026, using only the Python standard library. The program
paints a 1024x1024 canvas pixel by pixel (its own tiny 5x7 bitmap font,
rectangles, circles and lines) and writes it out as a deterministic PNG.

Stories drawn from the day's reporting (4 Dec 2026):
  * India: Parliament passes the delimitation and women's reservation
    bills - a third of seats reserved for women; both Houses adjourn.
  * Ukraine: Russia strikes for a third straight day; Kyiv's opera
    house is among the buildings hit.
  * Climate: the UN/WMO warn the El Nino peaking Dec-Jan could be the
    strongest ever recorded.
  * United States: Nvidia chief Jensen Huang grilled at the US Senate.
  * Turkey: magnitude 5.5 earthquake strikes Corum province.
  * Chess: defending champion Gukesh draws Game 7 in Geneva, but
    challenger Sindarov still leads 4-2.
  * Also: UAE quits the Sudan Quad; UN seeks $2.8bn for the Horn of
    Africa; Gaza camps flooded; Kim ends China visit; Nepal flood
    toll 5,366; Norway axes its Nobel Peace Prize chief; Haaland
    hits a milestone.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)   # newsprint cream
INK = (20, 20, 20)        # near-black ink
RED = (163, 22, 33)       # masthead red
BLUE = (27, 58, 92)       # deep blue for boxes
GREY = (110, 110, 105)    # grey ink
LIGHT = (232, 226, 208)   # pale panel
GOLD = (201, 141, 32)     # sun gold

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font, one row per string, '#' = ink. Uppercase only; all
# copy in the page is set in capitals, so only these glyphs are needed.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    # bullet, drawn as a solid dot
    '\u2022': ("00000", "00100", "01110", "01110", "01110", "00100", "00000"),
}

# ------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def box(self, x, y, w, h, color, t=2):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # scanline fill of a triangle
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) // (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            lo, hi = min(xa, xb), max(xa, xb)
            self.rect(lo, y, hi - lo + 1, 1, color)

    # -- text -----------------------------------------------------------
    def text(self, x, y, s, scale, color=INK):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centre(self, cx, y, s, scale, color=INK):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, max_w, color=INK, leading=None):
        """Word-wrap a paragraph; returns the y just below the last line."""
        if leading is None:
            leading = 9 * scale
        words = s.split(' ')
        lines, cur = [], ''
        for word in words:
            trial = (cur + ' ' + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        for ln in lines:
            self.text(x, y, ln, scale, color)
            y += leading
        return y

# ------------------------------------------------------------ pictures ----
def draw_parliament(cv, x, y, w, h):
    """New Delhi parliament: dome, colonnade and flag, in ink on cream."""
    base = y + h - 14
    # steps and plinth
    cv.rect(x + 8, base, w - 16, 10, INK)
    cv.rect(x + 20, base - 8, w - 40, 8, INK)
    # colonnade
    top = y + 58
    cv.rect(x + 20, top, w - 40, base - 8 - top, LIGHT)
    cv.box(x + 20, top, w - 40, base - 8 - top, INK, 2)
    n = 7
    gap = (w - 40) // n
    for i in range(n):
        cx = x + 20 + gap * i + gap // 2
        cv.rect(cx - 4, top + 6, 8, base - 14 - top, INK)
    # drum and dome
    cx = x + w // 2
    cv.rect(cx - 52, y + 34, 104, 26, INK)
    for r in range(46, 0, -1):
        yy = y + 34 - int((46 ** 2 - r ** 2) ** 0.5 * 0.62)
        cv.hline(cx - r, yy, 2 * r, INK)
    # flagpole and flag
    cv.vline(cx, y - 26, 30, INK, 3)
    cv.triangle(cx + 2, y - 26, cx + 44, y - 18, cx + 2, y - 10, RED)
    # crowd dots at the foot
    for i in range(14):
        px = x + 30 + i * ((w - 60) // 13)
        cv.disc(px, base + 22, 4, INK)


def draw_kyiv(cv, x, y, w, h):
    """Kyiv skyline under smoke: dark towers, grey smoke, one red flame."""
    base = y + h - 4
    heights = [30, 44, 36, 48, 40, 46, 28, 42]
    bw = w // len(heights)
    for i, ht in enumerate(heights):
        bx = x + i * bw + 3
        cv.rect(bx, base - ht, bw - 6, ht, INK)
        # lit windows
        for wy in range(base - ht + 8, base - 10, 16):
            cv.rect(bx + 4, wy, 5, 6, GOLD)
    # smoke over the tallest tower
    sx = x + 3 * bw + bw // 2
    cv.disc(sx - 16, y + 14, 10, GREY)
    cv.disc(sx + 2, y + 6, 13, GREY)
    cv.disc(sx + 18, y + 15, 9, GREY)
    # flame on the fourth tower
    fx = x + 3 * bw + bw // 2
    cv.triangle(fx - 7, base - 48, fx, base - 64, fx + 7, base - 48, RED)
    cv.hline(x, base, w, INK, 3)


def draw_elnino(cv, x, y, w, h):
    """Blazing sun over a rising sea, sized to fit a short strip."""
    import math
    cx = x + 34
    cy = y + h // 2 - 4
    for k in range(12):
        ang = math.radians(k * 30)
        cv.line(cx + int(20 * math.cos(ang)), cy + int(20 * math.sin(ang)),
                cx + int(30 * math.cos(ang)), cy + int(30 * math.sin(ang)),
                RED, 2)
    cv.disc(cx, cy, 17, GOLD)
    cv.ring(cx, cy, 17, RED, 2)
    # waves: three stacked sine bands across the rest of the strip
    for band, col in enumerate((BLUE, INK, BLUE)):
        wy = y + 8 + band * 13
        for xx in range(x + 78, x + w - 4):
            yy = wy + int(4 * math.sin((xx - x) / 13.0 + band))
            cv.rect(xx, yy, 1, 4, col)


def draw_chip(cv, x, y, w, h):
    """A microchip: square die, inner square, pins all round."""
    cx, cy = x + w // 2, y + h // 2
    s = min(w, h) - 26
    cv.rect(cx - s // 2, cy - s // 2, s, s, INK)
    cv.rect(cx - s // 2 + 6, cy - s // 2 + 6, s - 12, s - 12, PAPER)
    cv.rect(cx - 10, cy - 10, 20, 20, RED)
    for i in range(4):
        px = cx - s // 2 + 8 + i * 11
        cv.rect(px, cy - s // 2 - 9, 4, 9, INK)
        cv.rect(px, cy + s // 2, 4, 9, INK)
        py = cy - s // 2 + 8 + i * 11
        cv.rect(cx - s // 2 - 9, py, 9, 4, INK)
        cv.rect(cx + s // 2, py, 9, 4, INK)


def draw_quake(cv, x, y, w, h):
    """Cracked ground: a jagged fissure splitting the earth, red core."""
    cy = y + h // 2
    cv.hline(x, cy + 26, w, INK, 4)
    pts = [(x + 10, cy + 26), (x + w // 4, cy + 2), (x + w // 2 - 8, cy + 18),
           (x + w // 2 + 14, cy - 6), (x + 3 * w // 4, cy + 14),
           (x + w - 10, cy + 26)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(ax, ay, bx, by, INK, 4)
        cv.line(ax, ay + 2, bx, by + 2, RED, 2)
    # falling bricks
    cv.rect(x + 22, cy - 18, 16, 12, INK)
    cv.rect(x + w - 44, cy - 12, 14, 10, INK)
    cv.line(x + 30, cy - 6, x + 40, cy + 6, INK, 2)
    cv.disc(x + w // 2, cy - 22, 5, RED)


def draw_chess(cv, x, y, w, h):
    """An 8x8 board with two kings facing off."""
    s = min(w, h) - 6
    ox, oy = x + (w - s) // 2, y + (h - s) // 2
    cell = s // 8
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.rect(ox + c * cell, oy + r * cell, cell, cell, INK)
    cv.box(ox, oy, cell * 8, cell * 8, INK, 3)
    # white king (paper disc on ink square) and black king (ink disc)
    kx, ky = ox + 2 * cell + cell // 2, oy + 5 * cell + cell // 2
    cv.disc(kx, ky, cell // 2 - 2, PAPER)
    cv.ring(kx, ky, cell // 2 - 2, INK, 2)
    cv.rect(kx - 1, ky - cell // 2 + 1, 3, 7, INK)
    kx2, ky2 = ox + 5 * cell + cell // 2, oy + 2 * cell + cell // 2
    cv.disc(kx2, ky2, cell // 2 - 2, INK)
    cv.rect(kx2 - 1, ky2 - cell // 2 + 1, 3, 7, PAPER)

# -------------------------------------------------------------- page ------
def build():
    cv = Canvas(W, H, PAPER)
    M = 30                      # margin
    R = W - M                   # right edge

    # --- top line -------------------------------------------------------
    cv.text(M, 18, "EST. 2026 - A DAILY RECORD", 2, GREY)
    cv.text(R - cv.text_w("PRICE: ONE DAY", 2), 18, "PRICE: ONE DAY", 2, GREY)
    cv.hline(M, 40, R - M, INK, 2)

    # --- masthead -------------------------------------------------------
    cv.text_centre(W // 2, 52, "THE WORLD TODAY", 10, INK)
    cv.hline(M, 132, R - M, RED, 5)
    cv.hline(M, 141, R - M, INK, 2)
    cv.text_centre(W // 2, 152, "THE DAY'S WORLD NEWS, IN ONE PAGE", 2, INK)
    cv.text_centre(W // 2, 176, "FRIDAY, 4 DECEMBER 2026", 3, RED)
    cv.hline(M, 204, R - M, INK, 2)

    # --- lead story: India ----------------------------------------------
    ly, lh = 216, 236
    cv.box(M, ly, R - M, lh, INK, 2)
    cv.text(M + 18, ly + 14, "LEAD STORY - NEW DELHI", 2, RED)
    cv.text(M + 18, ly + 44, "WOMEN WIN A THIRD", 5, INK)
    cv.text(M + 18, ly + 82, "OF INDIA'S SEATS", 5, INK)
    cv.para(M + 18, ly + 132,
            "Parliament passes the delimitation and women's reservation "
            "bills - a landmark day for the world's largest democracy.",
            2, 560, INK)
    cv.para(M + 18, ly + 192,
            "One seat in three will now be reserved for women.",
            2, 560, GREY)
    draw_parliament(cv, 640, ly + 18, 330, lh - 40)

    # --- second row: Kyiv | El Nino --------------------------------------
    ry, rh = 468, 200
    half = (R - M - 16) // 2
    # Kyiv box
    cv.box(M, ry, half, rh, INK, 2)
    cv.text(M + 14, ry + 12, "UKRAINE - DAY 3 OF STRIKES", 2, RED)
    cv.text(M + 14, ry + 38, "KYIV HIT AGAIN", 4, INK)
    cv.para(M + 14, ry + 74,
            "Russian missiles strike the capital for a third straight "
            "day; the opera house is among the buildings damaged.",
            2, half - 28, INK)
    draw_kyiv(cv, M + 14, ry + 132, half - 28, 58)
    # El Nino box
    ex = M + half + 16
    cv.box(ex, ry, half, rh, INK, 2)
    cv.text(ex + 14, ry + 12, "CLIMATE - UN WARNING", 2, RED)
    cv.text(ex + 14, ry + 38, "STRONGEST EL NINO", 4, INK)
    cv.text(ex + 14, ry + 66, "ON RECORD", 4, INK)
    cv.para(ex + 14, ry + 98,
            "El Nino peaking in December-January may be the "
            "strongest ever.",
            2, half - 28, INK)
    draw_elnino(cv, ex + 14, ry + 144, half - 28, 46)

    # --- third row: three small stories ----------------------------------
    ty, th = 684, 200
    tw = (R - M - 32) // 3
    cols = [
        ("UNITED STATES", "HUANG GRILLED", "IN THE SENATE",
         "Huang faces a Senate grilling over chip power.",
         draw_chip),
        ("TURKEY", "QUAKE IN TURKEY", "MAGNITUDE 5.5",
         "Magnitude 5.5 tremor strikes Corum province.",
         draw_quake),
        ("GENEVA - WORLD CHESS", "GUKESH DRAWS", "GAME 7",
         "Gukesh holds Sindarov, who still leads 4-2.",
         draw_chess),
    ]
    for i, (kick, h1, h2, deck, art) in enumerate(cols):
        bx = M + i * (tw + 16)
        cv.box(bx, ty, tw, th, INK, 2)
        cv.text(bx + 12, ty + 10, kick, 2, RED)
        cv.text(bx + 12, ty + 34, h1, 3, INK)
        cv.text(bx + 12, ty + 58, h2, 3, GREY)
        cv.para(bx + 12, ty + 86, deck, 2, tw - 24, INK)
        art(cv, bx + 12, ty + 126, tw - 24, 66)

    # --- also today -------------------------------------------------------
    ay = 900
    cv.hline(M, ay, R - M, INK, 2)
    cv.text(M, ay + 12, "ALSO TODAY:", 2, RED)
    cv.para(M, ay + 34,
            "UAE quits the Sudan Quad - UN seeks $2.8bn for the Horn of "
            "Africa - Gaza camps flooded - Kim ends China visit - Nepal "
            "flood toll 5,366 - Norway axes Nobel chief - Haaland "
            "milestone.", 2, R - M, INK)

    # --- footer -----------------------------------------------------------
    cv.hline(M, 994, R - M, INK, 2)
    cv.text_centre(W // 2, 1004, "THE WORLD TODAY - FRIDAY 4 DECEMBER 2026",
                   2, GREY)
    return cv

# -------------------------------------------------------------- png ------
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')
    size = write_png(build(), path)
    print(f'wrote {path} ({size} bytes)')

if __name__ == '__main__':
    main()
