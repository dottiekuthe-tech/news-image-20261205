#!/usr/bin/env python3
"""news-image-20261205: draw one front page summing up Saturday 5 December 2026.

Stdlib only, no network, fully deterministic. Writes /output/entry.png
(1024x1024). 20 stories, each verified to have happened or been first
reported on 5 December 2026, each printed with its own date, time and
primary source. See STORIES.md for the verification notes.
"""

import os
import struct
import zlib

W = 1024
H = 1024

WHITE = (255, 255, 255)
INK = (20, 20, 20)
BLUE = (26, 58, 107)
GRAY = (90, 90, 90)
RULE = (200, 200, 200)
LIGHT = (228, 228, 228)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 characters ('#' = ink, '.' = empty).
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '"': ["01010", "01010", "01010", "00000", "00000", "00000", "00000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '+': ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
}

# ------------------------------------------------------------ framebuffer
buf = bytearray(W * H * 3)
for i in range(0, len(buf), 3):
    buf[i] = 255
    buf[i + 1] = 255
    buf[i + 2] = 255


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o] = color[0]
        buf[o + 1] = color[1]
        buf[o + 2] = color[2]


def fill_rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, color)


def hline(x, y, length, color, thick=1):
    for t in range(thick):
        for xx in range(x, x + length):
            set_px(xx, y + t, color)


def vline(x, y, length, color, thick=1):
    for t in range(thick):
        for yy in range(y, y + length):
            set_px(x + t, yy, color)


def line(x0, y0, x1, y1, color, thick=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for t in range(thick):
            set_px(x + t, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def circle_fill(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        hline(cx - dx, cy + dy, 2 * dx + 1, color)


def fill_poly(points, color):
    # Scanline fill for a simple polygon given as [(x, y), ...].
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                if y1 != y0:
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0 = int(xs[i] + 0.5)
            x1 = int(xs[i + 1] + 0.5)
            hline(x0, y, max(0, x1 - x0 + 1), color)


# ------------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale


def draw_text_centered(s, y, scale, color):
    draw_text(s, (W - text_width(s, scale)) // 2, y, scale, color)


# ------------------------------------------------------------------ icons
# Each icon is a 34x34 coloured square with a white pictogram inside.
# ox, oy = top-left of the square; pictogram coordinates are relative.
def icon_square(ox, oy, color):
    fill_rect(ox, oy, 34, 34, color)


def icon(kind, ox, oy, color):
    icon_square(ox, oy, color)
    wht = WHITE
    # local helpers bound to this square
    def P(x, y):
        return (ox + x, oy + y)

    if kind == 'fire':  # flame
        fill_poly([P(17, 5), P(22, 15), P(25, 21), P(20, 28),
                   P(14, 28), P(9, 21), P(12, 15)], wht)
        circle_fill(ox + 17, oy + 23, 3, color)
    elif kind == 'camp':  # mine camp building
        fill_poly([P(8, 15), P(26, 15), P(17, 6)], wht)
        fill_rect(ox + 10, oy + 15, 14, 12, wht)
        fill_rect(ox + 15, oy + 21, 4, 6, color)
    elif kind == 'missile':  # rocket
        fill_rect(ox + 15, oy + 10, 4, 12, wht)
        fill_poly([P(14, 10), P(20, 10), P(17, 4)], wht)
        fill_poly([P(15, 20), P(11, 27), P(15, 24)], wht)
        fill_poly([P(19, 20), P(23, 27), P(19, 24)], wht)
        fill_poly([P(15, 24), P(19, 24), P(17, 29)], wht)
    elif kind == 'crowd':  # three people, bodies kept apart
        for cx in (11, 17, 23):
            circle_fill(ox + cx, oy + 11, 3, wht)
            fill_rect(ox + cx - 2, oy + 15, 5, 9, wht)
    elif kind == 'shield':  # defence shield
        fill_poly([P(10, 7), P(24, 7), P(24, 16), P(17, 28), P(10, 16)],
                  wht)
        line(ox + 13, oy + 15, ox + 16, oy + 19, color, 2)
        line(ox + 16, oy + 19, ox + 22, oy + 11, color, 2)
    elif kind == 'ballot':  # ballot box
        fill_rect(ox + 9, oy + 14, 16, 12, wht)
        fill_rect(ox + 13, oy + 17, 8, 2, color)
        line(ox + 12, oy + 9, ox + 15, oy + 12, wht, 2)
        line(ox + 15, oy + 12, ox + 23, oy + 4, wht, 2)
    elif kind == 'coin':  # bitcoin coin
        circle_fill(ox + 17, oy + 17, 11, wht)
        draw_text('B', ox + 12, oy + 10, 2, color)
    elif kind == 'quake':  # seismograph zigzag
        line(ox + 5, oy + 18, ox + 11, oy + 18, wht, 2)
        line(ox + 11, oy + 18, ox + 14, oy + 8, wht, 2)
        line(ox + 14, oy + 8, ox + 17, oy + 26, wht, 2)
        line(ox + 17, oy + 26, ox + 20, oy + 12, wht, 2)
        line(ox + 20, oy + 12, ox + 23, oy + 18, wht, 2)
        line(ox + 23, oy + 18, ox + 29, oy + 18, wht, 2)
    elif kind == 'globe':  # trade globe
        circle_fill(ox + 17, oy + 17, 11, wht)
        vline(ox + 17, oy + 6, 22, color, 2)
        hline(ox + 6, oy + 17, 22, color, 2)
    elif kind == 'drone':  # quadcopter
        fill_rect(ox + 14, oy + 14, 6, 6, wht)
        line(ox + 14, oy + 14, ox + 8, oy + 8, wht, 2)
        line(ox + 20, oy + 14, ox + 26, oy + 8, wht, 2)
        line(ox + 14, oy + 20, ox + 8, oy + 26, wht, 2)
        line(ox + 20, oy + 20, ox + 26, oy + 26, wht, 2)
        for cx, cy in ((8, 8), (26, 8), (8, 26), (26, 26)):
            circle_fill(ox + cx, oy + cy, 3, wht)
    elif kind == 'ship':  # tanker
        fill_poly([P(7, 19), P(27, 19), P(24, 27), P(10, 27)], wht)
        vline(ox + 17, oy + 7, 12, wht, 2)
        fill_poly([P(18, 8), P(18, 16), P(26, 16)], wht)
        fill_rect(ox + 9, oy + 22, 16, 2, color)
    elif kind == 'mega':  # megaphone
        fill_poly([P(8, 13), P(8, 21), P(22, 26), P(22, 8)], wht)
        fill_rect(ox + 12, oy + 22, 4, 6, wht)
        line(ox + 25, oy + 11, ox + 28, oy + 8, wht, 2)
        line(ox + 25, oy + 17, ox + 28, oy + 20, wht, 2)
        line(ox + 25, oy + 14, ox + 29, oy + 14, wht, 2)
    elif kind == 'bottle':  # liquor bottle
        fill_rect(ox + 15, oy + 5, 4, 7, wht)
        fill_rect(ox + 12, oy + 12, 10, 16, wht)
        vline(ox + 15, oy + 15, 10, color, 2)
    elif kind == 'speech':  # speech bubble
        fill_rect(ox + 8, oy + 8, 18, 12, wht)
        fill_poly([P(12, 20), P(18, 20), P(12, 27)], wht)
        for cx in (13, 17, 21):
            circle_fill(ox + cx, oy + 14, 1, color)
    elif kind == 'sun':  # heatwave sun
        circle_fill(ox + 17, oy + 17, 6, wht)
        for dx, dy in ((0, -11), (0, 11), (-11, 0), (11, 0),
                       (-8, -8), (8, -8), (-8, 8), (8, 8)):
            line(ox + 17, oy + 17, ox + 17 + dx, oy + 17 + dy, wht, 2)
    elif kind == 'exit':  # quitting: door + arrow out
        vline(ox + 10, oy + 7, 20, wht, 2)
        hline(ox + 10, oy + 7, 12, wht, 2)
        hline(ox + 10, oy + 27, 12, wht, 2)
        line(ox + 12, oy + 17, ox + 24, oy + 17, wht, 2)
        line(ox + 24, oy + 17, ox + 20, oy + 13, wht, 2)
        line(ox + 24, oy + 17, ox + 20, oy + 21, wht, 2)
    elif kind == 'bird':  # bird
        circle_fill(ox + 15, oy + 19, 6, wht)
        circle_fill(ox + 22, oy + 12, 3, wht)
        fill_poly([P(25, 11), P(29, 13), P(25, 14)], wht)
        line(ox + 11, oy + 18, ox + 19, oy + 18, color, 2)
    elif kind == 'rain':  # storm cloud + rain
        circle_fill(ox + 12, oy + 13, 4, wht)
        circle_fill(ox + 18, oy + 11, 5, wht)
        circle_fill(ox + 24, oy + 14, 4, wht)
        fill_rect(ox + 9, oy + 14, 18, 4, wht)
        for cx in (12, 18, 24):
            line(ox + cx, oy + 22, ox + cx - 1, oy + 27, wht, 2)
    elif kind == 'flag':  # flag (post)
        vline(ox + 11, oy + 6, 22, wht, 2)
        fill_poly([P(13, 7), P(27, 11), P(13, 15)], wht)
    elif kind == 'cloud':  # haze cloud
        circle_fill(ox + 12, oy + 15, 4, wht)
        circle_fill(ox + 18, oy + 12, 5, wht)
        circle_fill(ox + 24, oy + 15, 4, wht)
        fill_rect(ox + 9, oy + 16, 18, 4, wht)
        for yy in (24, 27):
            hline(ox + 8, oy + yy, 18, wht, 2)


# -------------------------------------------------------------- the stories
# (headline, meta, icon kind, icon colour) — all verified Dec 5, 2026.
STORIES = [
    ("FUJIAN TUNNEL FIRE KILLS 26 AS TRUCK BLAZES",
     "05 DEC - 05:07 UTC - XINHUA", 'fire', (185, 28, 28)),
    ("MILITANTS SEIZE HOSTAGES AT PAKISTAN MINE CAMP",
     "05 DEC - 02:00 PKT - REUTERS", 'camp', (51, 65, 85)),
    ("KYIV HIT BY BALLISTIC MISSILES; 2 KILLED, 17 HURT",
     "05 DEC - 03:40 EET - REUTERS", 'missile', (30, 64, 175)),
    ("PAPUA UNREST DEATH TOLL RISES TO 64",
     "05 DEC - 04:30 UTC - INDONESIAN POLICE", 'crowd', (55, 65, 81)),
    ("SAUDI ARABIA DOWNS HOUTHI MISSILE OVER RIYADH",
     "05 DEC - 04:39 UTC - REUTERS", 'shield', (13, 116, 128)),
    ("GAMBIA VOTES AS BARROW SEEKS THIRD TERM",
     "05 DEC - 08:00 GMT - THE POINT", 'ballot', (67, 56, 202)),
    ("BITCOIN CRASHES BELOW $42,000 IN OVERNIGHT ROUT",
     "05 DEC - 07:05 CST - COINBASE", 'coin', (180, 83, 9)),
    ("MAGNITUDE 6.1 QUAKE SHAKES EAST PACIFIC RISE",
     "05 DEC - 05:49 UTC - USGS", 'quake', (109, 40, 217)),
    ("SOUTH KOREA, MERCOSUR TO RESUME TRADE TALKS",
     "05 DEC - 09:58 KST - YONHAP", 'globe', (21, 101, 52)),
    ("US DESTROYS IRANIAN MINE-LAYING SEA DRONE",
     "05 DEC - 02:28 UTC - CENTCOM", 'drone', (30, 58, 138)),
    ("IRGC SAYS THREE TANKERS STRUCK NAVAL MINES",
     "05 DEC - IRGC NAVY", 'ship', (15, 23, 42)),
    ("LEBANON UNREST SPREADS TO BEKAA VALLEY",
     "05 DEC - 08:35 UTC - NNA", 'mega', (194, 65, 12)),
    ("ODISHA HOOCH TOLL REACHES 37",
     "05 DEC - 09:11 IST - ANI", 'bottle', (136, 19, 55)),
    ("LUTNICK CALLS NVIDIA PROBE REPORTS FABRICATED",
     "05 DEC - 07:56 IST - ANI", 'speech', (190, 24, 93)),
    ("AUSTRALIA SWEATS IN HEATWAVE; FIRE RISK HIGH",
     "05 DEC - REUTERS", 'sun', (234, 88, 12)),
    ("HULL MAYOR CAMPBELL QUITS REFORM UK PARTY",
     "05 DEC - BBC", 'exit', (71, 85, 105)),
    ("BIRD FLU OUTBREAK HITS JAPAN POULTRY FARM",
     "05 DEC - MALAY MAIL", 'bird', (4, 120, 87)),
    ("STORMS FLOOD 12 MORE CAMPS IN GAZA OVERNIGHT",
     "05 DEC - AL JAZEERA", 'rain', (2, 132, 199)),
    ("TRUMP CHEERS BOLTON'S SIX-MONTH SENTENCE",
     "05 DEC - TRUTH SOCIAL", 'flag', (153, 27, 27)),
    ("DELHI AIR STAYS VERY UNHEALTHY AT AQI 205",
     "05 DEC - WEATHER.COM", 'cloud', (100, 116, 139)),
]

# ------------------------------------------------------------------- layout
# Outer frame
fill_rect(0, 0, W, 4, INK)
fill_rect(0, H - 4, W, 4, INK)
fill_rect(0, 0, 4, H, INK)
fill_rect(W - 4, 0, 4, H, INK)

# Masthead
draw_text_centered("THE WORLD IN ONE DAY", 16, 4, BLUE)
draw_text_centered("SATURDAY 5 DECEMBER 2026", 52, 2, INK)
draw_text_centered("20 STORIES - EACH WITH ITS OWN DATE, TIME AND SOURCE",
                    72, 1, GRAY)
hline(14, 90, W - 28, RULE, 2)

# Story rows: 20 rows x 44 px, starting at y=98
row_y = 98
for headline, meta, kind, color in STORIES:
    icon(kind, 16, row_y + 5, color)
    draw_text(headline, 62, row_y + 6, 2, INK)
    draw_text(meta, 62, row_y + 27, 1, GRAY)
    hline(16, row_y + 43, W - 32, LIGHT, 1)
    row_y += 44

# Footer
draw_text_centered("ALL EVENTS HAPPENED OR WERE FIRST REPORTED ON 5 DECEMBER 2026",
                    986, 1, GRAY)
draw_text_centered("DRAWN FROM THE DAY'S REPORTING - NO OLD NEWS, NO FUTURE NEWS",
                    1000, 1, GRAY)


# ---------------------------------------------------------------------- PNG
def chunk(ctype, data):
    out = struct.pack('>I', len(data)) + ctype + data
    out += struct.pack('>I', zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


if __name__ == '__main__':
    os.makedirs('/output', exist_ok=True)
    write_png('/output/entry.png')
    print('wrote /output/entry.png')
