#!/usr/bin/env python3
"""The World Today - Friday 4 December 2026.

A program entry for the make.fun bounty "Sum up 4 December's world
news in one image". It draws a newspaper front page summing up
Friday 4 December 2026 and writes it to /output/entry.png.

Everything is drawn from code with the Python standard library
only: a hand-built 5x7 bitmap font, rectangles, circles and lines
painted onto a 1024x1024 canvas and encoded as a PNG. No image
files are copied in, no network is used, and the output is
deterministic: run it twice and the bytes are identical.
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (250, 248, 240)
INK = (22, 22, 22)
GREY = (120, 116, 108)

# ---------------------------------------------------------------- font
# Hand-built 5x7 bitmap font. Each glyph is 7 rows of 5 characters,
# '#' is on, '.' is off. Covers A-Z, a-z, 0-9 and punctuation.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    '\\': ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    '^': ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '~': (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    '`': ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
}

# ---------------------------------------------------------------- canvas
img = bytearray(PAPER * W * H)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i], img[i + 1], img[i + 2] = color


def fill_rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, color)


def draw_hline(x, y, w, color, thick=1):
    fill_rect(x, y, w, thick, color)


def draw_vline(x, y, h, color, thick=1):
    fill_rect(x, y, thick, h, color)


def draw_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, color)


def draw_line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        set_px(x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


# ------------------------------------------------------------------ text
def text_w(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx - x


def wrap(s, scale, max_w):
    lines = []
    for para in s.split('\n'):
        words = para.split(' ')
        cur = ''
        for word in words:
            trial = (cur + ' ' + word).strip() if cur else word
            if text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(x, y, s, scale, max_w, color, leading=None):
    if leading is None:
        leading = 7 * scale + 6
    for line in wrap(s, scale, max_w):
        draw_text(x, y, line, scale, color)
        y += leading
    return y


def draw_centered(y, s, scale, color):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, color)
    return y + 7 * scale


# ------------------------------------------------------------------ png
def write_png(path):
    raw = b''.join(b'\x00' + bytes(img[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
        return out

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


# ------------------------------------------------------------------ page
MX = 28                      # page margin
CW = W - 2 * MX              # content width
y = 26

# Masthead
draw_centered(y, 'THE WORLD TODAY', 8, INK)
y += 7 * 8 + 10
draw_centered(y, 'FRIDAY 4 DECEMBER 2026', 2, INK)
y += 7 * 2 + 12
draw_hline(MX, y, CW, INK, 3)
y += 6
draw_hline(MX, y, CW, INK, 1)
y += 16

# Lead story
y = draw_wrapped(MX, y, 'INDIA VOTES FOR A BIGGER HOUSE,', 4, CW, INK, 40)
y = draw_wrapped(MX, y, 'AND A THIRD OF IT FOR WOMEN', 4, CW, INK, 40)
y += 6
y = draw_wrapped(
    MX, y,
    "Parliament has cleared three landmark Bills linking a 33 per cent "
    "quota for women in the Lok Sabha and state assemblies to a fresh "
    "delimitation, and a 50 per cent rise in seats. The Lok Sabha would "
    "grow from 550 to 850 members. The Rajya Sabha backed the package "
    "177-65 after the Lok Sabha voted 363-166. The changes still need "
    "ratification by half of the states before the President gives "
    "assent, with the quota aimed for the 2029 election.",
    2, CW, INK)
y += 8
# Bar chart: Lok Sabha seats now vs proposed
draw_text(MX, y, 'LOK SABHA SEATS', 2, INK)
y += 18
draw_text(MX, y + 2, 'NOW', 2, INK)
fill_rect(MX + 70, y, 300, 16, INK)
draw_text(MX + 380, y + 2, '550', 2, INK)
y += 22
draw_text(MX, y + 2, 'PLAN', 2, INK)
fill_rect(MX + 70, y, 462, 16, INK)
draw_text(MX + 542, y + 2, '850', 2, INK)
y += 26
draw_hline(MX, y, CW, INK, 2)
y += 10

# Row two: two columns
col_w = (CW - 24) // 2
col2_x = MX + col_w + 24
row2_top = y
y_left = draw_wrapped(MX, row2_top, 'KYIV HIT FOR A THIRD DAY', 3,
                      col_w, INK, 28)
y_left += 4
y_left = draw_wrapped(
    MX, y_left,
    "A Russian missile struck a shopping centre in Kyiv's Obolon "
    "district, killing four people, on the third straight day of "
    "daytime attacks on the capital. At least 33 civilians have died "
    "in Kyiv in three days.",
    2, col_w, INK)
y_right = draw_wrapped(col2_x, row2_top, 'HUANG GRILLED ON CHIP SMUGGLING',
                       3, col_w, INK, 28)
y_right += 4
y_right = draw_wrapped(
    col2_x, y_right,
    "Nvidia chief Jensen Huang told a US Senate committee he believes "
    "some of the company's advanced AI chips were smuggled into China, "
    "despite export controls. Senators pressed him on compliance.",
    2, col_w, INK)
y = max(y_left, y_right) + 10
draw_hline(MX, y, CW, INK, 2)
y += 10

# Row three: three columns
col3_w = (CW - 40) // 3
c2 = MX + col3_w + 20
c3 = c2 + col3_w + 20
row3_top = y
ya = draw_wrapped(MX, row3_top, 'STRONGEST EL NINO ON RECORD', 3,
                  col3_w, INK, 28)
ya += 4
ya = draw_wrapped(
    MX, ya,
    "The UN weather agency says the current El Nino is the strongest "
    "since records began in 1950. It will peak in December or January.",
    2, col3_w, INK)
yb = draw_wrapped(c2, row3_top, 'QUAKE SHAKES TURKEY', 3, col3_w, INK, 28)
yb += 4
yb = draw_wrapped(
    c2, yb,
    "A magnitude 5.5 earthquake struck Turkey's Corum province, the "
    "disaster agency said. No deaths were immediately reported.",
    2, col3_w, INK)
yc = draw_wrapped(c3, row3_top, 'GUKESH DRAWS AGAIN', 3, col3_w, INK, 28)
yc += 4
yc = draw_wrapped(
    c3, yc,
    "World champion D Gukesh drew Game 8 against Javokhir Sindarov. "
    "The challenger leads 5-3 after eight games.",
    2, col3_w, INK)
# Mini chessboard under the chess column
board_x = c3
board_y = yc + 8
sq = 11
for r in range(8):
    for c in range(8):
        if (r + c) % 2 == 0:
            fill_rect(board_x + c * sq, board_y + r * sq, sq, sq, INK)
draw_hline(board_x, board_y, 8 * sq, INK, 2)
draw_hline(board_x, board_y + 8 * sq, 8 * sq, INK, 2)
draw_vline(board_x, board_y, 8 * sq, INK, 2)
draw_vline(board_x + 8 * sq, board_y, 8 * sq, INK, 2)
y = max(ya, yb, board_y + 8 * sq) + 12
draw_hline(MX, y, CW, INK, 2)
y += 10

# Also today band (two columns of short items)
draw_text(MX, y, 'ALSO TODAY', 3, INK)
y += 7 * 3 + 8
also_left = [
    "UAE quits the Sudan Quad",
    "UN seeks $2.8bn for Horn of Africa",
    "Gaza camps flooded in winter rains",
]
also_right = [
    "Norway axes Nobel Peace Prize chief",
    "Haaland: Man City's No. 2 scorer ever",
    "Senate sends Epstein bill to Trump",
]
band_y = y
for i, item in enumerate(also_left):
    draw_text(MX, band_y + i * 18, '- ' + item, 2, INK)
for i, item in enumerate(also_right):
    draw_text(col2_x, band_y + i * 18, '- ' + item, 2, INK)
y = band_y + 3 * 18 + 6
draw_hline(MX, y, CW, INK, 2)

# ------------------------------------------------------------------ main
out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(out_dir, exist_ok=True)
write_png(os.path.join(out_dir, 'entry.png'))
print('wrote', os.path.join(out_dir, 'entry.png'))
