#!/usr/bin/env python3
"""29 November 2026 - The World in One Image.

Draws a newspaper front page summing up Sunday 29 November 2026.
Standard library only. Fully deterministic: fixed story data, no clock,
no network, no randomness. Writes exactly one file:
    <MAKEFUN_OUTPUT_DIR>/entry.png   (default /output when unset)
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (250, 244, 230)
INK = (18, 18, 18)
RED = (176, 32, 32)
GREY = (110, 104, 92)
BLUE = (28, 68, 120)
GOLD = (188, 138, 24)
TEAL = (24, 110, 100)

# ---------------------------------------------------------------- font (5x7)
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
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(img, x, y, s, scale, color, align="left"):
    """Draw uppercase text; (x, y) is the top-left, or the centre if align."""
    s = s.upper()
    if align == "center":
        x = x - text_width(s, scale) // 2
    for i, ch in enumerate(s):
        glyph = FONT.get(ch, FONT[' '])
        gx = x + i * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(img, gx + col * scale, y + row * scale,
                              scale, scale, color)


def wrap_text(s, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    words = s.upper().split()
    lines = []
    cur = ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
def new_canvas():
    img = bytearray(W * H * 3)
    for i in range(0, len(img), 3):
        img[i] = PAPER[0]
        img[i + 1] = PAPER[1]
        img[i + 2] = PAPER[2]
    return img


def px(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i] = color[0]
        img[i + 1] = color[1]
        img[i + 2] = color[2]


def fill_rect(img, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            img[i] = color[0]
            img[i + 1] = color[1]
            img[i + 2] = color[2]


def hline(img, x, y, w, color):
    fill_rect(img, x, y, w, 1, color)


def vline(img, x, y, h, color):
    fill_rect(img, x, y, 1, h, color)


def line(img, x0, y0, x1, y1, color):
    """Bresenham line."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(img, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        hline(img, cx - dx, cy + dy, 2 * dx + 1, color)


def fill_poly(img, points, color):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            hline(img, int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), color)


# -------------------------------------------------------------------- PNG
def png_bytes(img):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += img[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ------------------------------------------------------------------- icons
def icon_ballot(img, cx, cy, accent):
    """Ballot box with a ticked slip."""
    fill_rect(img, cx - 42, cy - 6, 84, 52, accent)
    fill_rect(img, cx - 42, cy - 6, 84, 10, INK)
    fill_rect(img, cx - 14, cy - 9, 28, 4, INK)
    fill_rect(img, cx - 34, cy + 12, 68, 26, PAPER)
    line(img, cx - 26, cy + 25, cx - 14, cy + 33, RED)
    line(img, cx - 14, cy + 33, cx + 8, cy + 14, RED)
    line(img, cx - 26, cy + 26, cx - 14, cy + 34, RED)
    line(img, cx - 14, cy + 34, cx + 8, cy + 15, RED)
    fill_rect(img, cx - 52, cy + 46, 104, 6, INK)


def icon_flag(img, cx, cy, accent):
    """Spanish flag on a pole: red - yellow - red."""
    vline(img, cx - 46, cy - 44, 96, INK)
    fill_circle(img, cx - 46, cy - 46, 5, GOLD)
    fill_rect(img, cx - 44, cy - 42, 92, 14, RED)
    fill_rect(img, cx - 44, cy - 28, 92, 28, GOLD)
    fill_rect(img, cx - 44, cy, 92, 14, RED)
    fill_rect(img, cx - 44, cy - 42, 92, 2, INK)
    fill_rect(img, cx - 44, cy + 12, 92, 2, INK)


def icon_tanker(img, cx, cy, accent):
    """Oil tanker on waves, with a flame."""
    fill_rect(img, cx - 52, cy - 8, 104, 26, INK)
    fill_poly(img, [(cx - 52, cy - 8), (cx + 52, cy - 8),
                    (cx + 40, cy + 18), (cx - 40, cy + 18)], accent)
    fill_rect(img, cx + 18, cy - 34, 22, 26, INK)
    fill_rect(img, cx - 44, cy - 30, 20, 22, INK)
    fill_rect(img, cx - 20, cy - 24, 34, 16, PAPER)
    fill_rect(img, cx + 22, cy - 30, 14, 6, PAPER)
    fill_poly(img, [(cx + 10, cy - 34), (cx + 20, cy - 56), (cx + 30, cy - 34)],
              GOLD)
    fill_poly(img, [(cx + 18, cy - 34), (cx + 29, cy - 62), (cx + 40, cy - 34)],
              RED)
    fill_poly(img, [(cx + 28, cy - 34), (cx + 36, cy - 52), (cx + 44, cy - 34)],
              GOLD)
    for k, dx in enumerate((-56, -20, 16, 52)):
        line(img, cx + dx, cy + 34, cx + dx + 18, cy + 34, TEAL)
        line(img, cx + dx + 4, cy + 42, cx + dx + 22, cy + 42, TEAL)


def icon_school(img, cx, cy, accent):
    """Schoolhouse with a flag."""
    fill_rect(img, cx - 48, cy - 6, 96, 50, accent)
    fill_poly(img, [(cx - 56, cy - 6), (cx, cy - 34), (cx + 56, cy - 6)], INK)
    fill_rect(img, cx - 12, cy + 18, 24, 26, PAPER)
    fill_rect(img, cx - 38, cy + 6, 16, 14, PAPER)
    fill_rect(img, cx + 22, cy + 6, 16, 14, PAPER)
    vline(img, cx, cy - 58, 26, INK)
    fill_poly(img, [(cx, cy - 58), (cx + 22, cy - 52), (cx, cy - 46)], RED)


def icon_tennis(img, cx, cy, accent):
    """Tennis ball with curved seams."""
    fill_circle(img, cx, cy, 34, (200, 214, 60))
    # curved seams: two arcs drawn as thick polylines
    for t in range(0, 61):
        x = int(cx - 30 + t)
        y = int(cy + 22 - 44 * (1 - ((t - 30) / 30.0) ** 2) * 0.5)
        px(img, x, y, PAPER)
        px(img, x, y + 1, PAPER)
        px(img, x, y - 1, PAPER)
    for t in range(0, 61):
        x = int(cx + 30 - t)
        y = int(cy - 22 + 44 * (1 - ((t - 30) / 30.0) ** 2) * 0.5)
        px(img, x, y, PAPER)
        px(img, x, y + 1, PAPER)
        px(img, x, y - 1, PAPER)
    # outline
    for ang in range(0, 360, 3):
        px(img, int(cx + 34 * math.cos(ang * math.pi / 180)),
           int(cy + 34 * math.sin(ang * math.pi / 180)), INK)


def icon_quake(img, cx, cy, accent):
    """Cracked ground and shaking waves (thick zigzag seismograph lines)."""
    def zig(points, color):
        for i in range(len(points) - 1):
            x0, y0 = points[i]
            x1, y1 = points[i + 1]
            line(img, x0, y0, x1, y1, color)
            line(img, x0, y0 + 1, x1, y1 + 1, color)
    zig([(cx - 52, cy - 26), (cx - 36, cy - 26), (cx - 28, cy - 40),
         (cx - 12, cy - 40), (cx - 4, cy - 52), (cx + 12, cy - 52),
         (cx + 20, cy - 40), (cx + 36, cy - 40), (cx + 52, cy - 40)], accent)
    zig([(cx - 52, cy - 8), (cx - 36, cy - 8), (cx - 28, cy - 18),
         (cx - 12, cy - 18), (cx - 4, cy - 28), (cx + 12, cy - 28),
         (cx + 20, cy - 18), (cx + 36, cy - 18), (cx + 52, cy - 18)], GOLD)
    fill_rect(img, cx - 52, cy + 8, 104, 8, INK)
    line(img, cx - 10, cy + 8, cx - 4, cy + 22, INK)
    line(img, cx - 4, cy + 22, cx + 6, cy + 30, INK)
    line(img, cx + 6, cy + 30, cx + 2, cy + 44, INK)
    fill_rect(img, cx - 52, cy + 44, 104, 4, GREY)


ICONS = {
    "ballot": icon_ballot,
    "flag": icon_flag,
    "tanker": icon_tanker,
    "school": icon_school,
    "tennis": icon_tennis,
    "quake": icon_quake,
}


# ----------------------------------------------------------------- stories
# Every number below was verified against live reporting on 29 Nov 2026:
# Taiwan CEC counts (asdtw.org / CNA), Reuters Spain election, IRGC via
# Reuters/Tasnim, AP Kunar blast, ATP/ESPN Davis Cup, USGS LA quake.
STORIES = [
    ("TAIWAN", "TAIWAN VOTES NUCLEAR BACK",
     "Referendum passes with 62% yes - 7.4 million votes - as the KMT "
     "holds Taipei in local elections.",
     "ballot", RED),
    ("SPAIN", "SPAIN VOTES TODAY",
     "38.7 million voters elect 350 seats; 176 needed for a majority. "
     "Polls open 09:00 to 20:00.",
     "flag", GOLD),
    ("STRAIT OF HORMUZ", "TWO MORE TANKERS HIT MINES",
     "Iran says two tankers exploded and burned near Khasab; one carried "
     "over 2 million barrels.",
     "tanker", TEAL),
    ("AFGHANISTAN", "SCHOOL BLAST KILLS 10",
     "110 wounded, most of them children, in Kunar after a blast at a "
     "mining explosives depot.",
     "school", RED),
    ("DAVIS CUP", "SPAIN INTO DAVIS CUP FINAL",
     "Spain beat Britain 2-0 in Bologna; Alcaraz won 6-2, 6-1. Final "
     "against Italy today.",
     "tennis", BLUE),
    ("CALIFORNIA", "5.0 QUAKE SHAKES LOS ANGELES",
     "Off Manhattan Beach at 9:30 a.m.; a 4.5 aftershock followed. "
     "Refinery flaring, no major damage.",
     "quake", GOLD),
]


def draw_panel(img, x, y, w, h, story):
    kicker, headline, caption, icon, accent = story
    fill_rect(img, x, y, w, h, PAPER)
    fill_rect(img, x, y, w, 2, INK)
    fill_rect(img, x, y + h - 2, w, 2, INK)
    fill_rect(img, x, y, 2, h, INK)
    fill_rect(img, x + w - 2, y, 2, h, INK)
    inner = 16
    cy = y + 14
    draw_text(img, x + inner, cy, kicker, 2, accent)
    cy += 22
    lines = wrap_text(headline, w - 2 * inner, 3)
    for ln in lines:
        draw_text(img, x + inner, cy, ln, 3, INK)
        cy += 24
    cy += 6
    for ln in wrap_text(caption, w - 2 * inner, 2):
        draw_text(img, x + inner, cy, ln, 2, INK)
        cy += 17
    icon_y = y + h - 78
    ICONS[icon](img, x + w // 2, icon_y, accent)


def draw_page(img):
    # outer double border
    fill_rect(img, 10, 10, W - 20, 3, INK)
    fill_rect(img, 10, H - 13, W - 20, 3, INK)
    fill_rect(img, 10, 10, 3, H - 20, INK)
    fill_rect(img, W - 13, 10, 3, H - 20, INK)

    # masthead
    draw_text(img, W // 2, 34, "THE WORLD IN ONE DAY", 7, INK, align="center")
    fill_rect(img, 120, 96, W - 240, 3, RED)
    draw_text(img, W // 2, 112, "SUNDAY, 29 NOVEMBER 2026", 3, RED,
              align="center")
    fill_rect(img, 24, 152, W - 48, 2, INK)

    # lead row: Taiwan + Spain
    draw_panel(img, 24, 164, 484, 268, STORIES[0])
    draw_panel(img, 516, 164, 484, 268, STORIES[1])

    # grid rows
    draw_panel(img, 24, 444, 484, 268, STORIES[2])
    draw_panel(img, 516, 444, 484, 268, STORIES[3])
    draw_panel(img, 24, 724, 484, 268, STORIES[4])
    draw_panel(img, 516, 724, 484, 268, STORIES[5])

    # footer
    draw_text(img, W // 2, 1002, "SIX STORIES FROM SUNDAY 29 NOVEMBER 2026",
              1, GREY, align="center")


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    img = new_canvas()
    draw_page(img)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(img))


if __name__ == "__main__":
    main()

