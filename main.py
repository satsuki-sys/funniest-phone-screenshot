#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone (make.fun).

Draws one funny phone screenshot entirely in code: a messaging thread
in which Mum does not recognise her own son, and the punchline lands
twice. Pure stdlib; the PNG is written with a zlib-based encoder.
Deterministic: byte-identical output on every run. No network at run time.

Writes /output/entry.png (override with the OUTPUT env var).
"""

import binascii
import os
import struct
import zlib

W, H = 540, 960

# ---------------------------------------------------------------- canvas
WHITE = (255, 255, 255)
INK = (0, 0, 0)
GREY_BUBBLE = (233, 233, 235)
GREY_TEXT = (142, 142, 147)
GREEN_BUBBLE = (52, 199, 89)
LIGHT_LINE = (210, 210, 215)
BLUE = (0, 122, 255)
AVATAR_BG = (88, 86, 214)

_canvas = bytearray(bytes([255, 255, 255]) * (W * H))


def _px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        _canvas[i], _canvas[i + 1], _canvas[i + 2] = color


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        _canvas[i:i + len(row)] = row


def round_rect(x, y, w, h, r, color):
    """Filled rounded rectangle, per-row slice fills."""
    for yy in range(y, y + h):
        dy = min(yy - y, y + h - 1 - yy)
        if dy < r:
            dx = int((r * r - (r - dy) * (r - dy)) ** 0.5)
            xa, xb = x + r - dx, x + w - r + dx
        else:
            xa, xb = x, x + w
        fill_rect(xa, yy, xb, yy + 1, color)


def circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dy = yy - cy
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, yy, cx + dx + 1, yy + 1, color)


def hline(x0, x1, y, color, t=1):
    fill_rect(x0, y, x1, y + t, color)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
_FONT = {}
def _g(ch, rows):
    _FONT[ch] = rows

_g('A', [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"])
_g('B', ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "])
_g('C', [" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "])
_g('D', ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "])
_g('E', ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"])
_g('F', ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "])
_g('G', [" ### ", "#   #", "#    ", "# ###", "#   #", "#   #", " ### "])
_g('H', ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"])
_g('I', [" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "])
_g('J', ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "])
_g('K', ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"])
_g('L', ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"])
_g('M', ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"])
_g('N', ["#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"])
_g('O', [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "])
_g('P', ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "])
_g('Q', [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"])
_g('R', ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"])
_g('S', [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "])
_g('T', ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "])
_g('U', ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "])
_g('V', ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "])
_g('W', ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"])
_g('X', ["#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"])
_g('Y', ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "])
_g('Z', ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"])
_g('a', ["     ", "     ", " ####", "    #", " ####", "#   #", " ### "])
_g('b', ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "])
_g('c', ["     ", "     ", " ### ", "#   #", "#    ", "#   #", " ### "])
_g('d', ["    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"])
_g('e', ["     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "])
_g('f', ["  ## ", " #  #", " #   ", "#### ", " #   ", " #   ", " #   "])
_g('g', ["     ", "     ", " ####", "#   #", "#   #", " ####", "    #"])
_g('h', ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"])
_g('i', ["     ", "  #  ", "     ", " ##  ", "  #  ", "  #  ", " ### "])
_g('j', ["     ", "   # ", "     ", "  ## ", "   # ", "   # ", "   # "])
_g('k', ["#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "])
_g('l', [" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "])
_g('m', ["     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"])
_g('n', ["     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"])
_g('o', ["     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "])
_g('p', ["     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "])
_g('q', ["     ", "     ", " ####", "#   #", "#   #", " ####", "    #"])
_g('r', ["     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "])
_g('s', ["     ", "     ", " ####", "#    ", " ### ", "    #", "#### "])
_g('t', [" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "])
_g('u', ["     ", "     ", "#   #", "#   #", "#   #", "#   #", " ### "])
_g('v', ["     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "])
_g('w', ["     ", "     ", "#   #", "# # #", "# # #", "# # #", " # # "])
_g('x', ["     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"])
_g('y', ["     ", "     ", "#   #", "#   #", "#   #", " ####", "    #"])
_g('z', ["     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"])
_g('0', [" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "])
_g('1', ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "])
_g('2', [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"])
_g('3', ["#### ", "    #", "    #", " ### ", "    #", "    #", "#### "])
_g('4', ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "])
_g('5', ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "])
_g('6', [" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "])
_g('7', ["#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "])
_g('8', [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "])
_g('9', [" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "])
_g(' ', ["     "] * 7)
_g('!', ["  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "])
_g('"', [" # # ", " # # ", "     ", "     ", "     ", "     ", "     "])
_g("'", ["  #  ", "  #  ", "     ", "     ", "     ", "     ", "     "])
_g('(', ["   # ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "   # "])
_g(')', [" #   ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " #   "])
_g(',', ["     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "])
_g('-', ["     ", "     ", "     ", " ### ", "     ", "     ", "     "])
_g('.', ["     ", "     ", "     ", "     ", "     ", "     ", " ##  "])
_g(':', ["     ", "     ", " ##  ", "     ", " ##  ", "     ", "     "])
_g(';', ["     ", "     ", " ##  ", "     ", " ##  ", " ##  ", " #   "])
_g('?', [" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "])
_g('/', ["    #", "    #", "   # ", "   # ", "  #  ", " #   ", "#    "])
_g('@', [" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "])
_g('#', [" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "])
_g('&', [" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"])
_g('+', ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "])
_g('=', ["     ", "     ", "#####", "     ", "#####", "     ", "     "])
_g('*', ["     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "])
_g('%', ["##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"])
_g('_', ["     ", "     ", "     ", "     ", "     ", "     ", "#####"])
# descender tails drawn one row below the 7-row cell
_DESC = {'g': [" ### "], 'j': [" ##  "], 'y': [" ### "]}


def text_width(s, scale):
    return sum(6 * scale for _ in s) - scale if s else 0


def draw_text(x, y, s, scale, color):
    """Draw string s with top-left at (x, y). Returns width drawn."""
    cx = x
    for ch in s:
        rows = _FONT.get(ch, _FONT['?'])
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '#':
                    fill_rect(cx + rx * scale, y + ry * scale,
                              cx + (rx + 1) * scale, y + (ry + 1) * scale, color)
        if ch in _DESC:
            for ry, row in enumerate(_DESC[ch]):
                for rx, bit in enumerate(row):
                    if bit == '#':
                        fill_rect(cx + rx * scale, y + 7 * scale + ry * scale,
                                  cx + (rx + 1) * scale, y + 8 * scale + ry * scale, color)
        cx += 6 * scale
    return cx - x - scale if s else 0


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split(' ')
    lines, cur = [], ''
    for w_ in words:
        trial = (cur + ' ' + w_).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- drawing
def status_bar():
    draw_text(28, 14, "9:41", 3, INK)
    # signal bars
    bx = 428
    for i, h in enumerate((6, 10, 14, 18)):
        fill_rect(bx + i * 7, 32 - h, bx + i * 7 + 4, 32, INK)
    # wifi: three arcs approximated with short horizontal bars
    wx = 462
    for i, w_ in enumerate((6, 12, 18)):
        fill_rect(wx + (18 - w_) // 2, 16 + i * 6, wx + (18 - w_) // 2 + w_, 19 + i * 6, INK)
    fill_rect(wx + 8, 32, wx + 10, 34, INK)
    # battery outline + fill + nub
    fill_rect(490, 14, 522, 34, INK)
    fill_rect(492, 16, 520, 32, WHITE)
    fill_rect(494, 18, 514, 30, INK)
    fill_rect(523, 19, 526, 29, INK)


def header():
    # back chevron: two diagonal strokes
    for i in range(10):
        _px(30 - i, 64 + i, BLUE)
        _px(30 - i, 84 - i, BLUE)
    # avatar circle with M
    circle(74, 74, 24, AVATAR_BG)
    draw_text(66, 63, "M", 3, WHITE)
    draw_text(112, 56, "Mum", 4, INK)
    draw_text(112, 84, "iMessage", 2, GREY_TEXT)
    hline(0, W, 108, LIGHT_LINE)


def bubble(text, incoming, y, scale=4, fg=None, max_w=440):
    """Draw one chat bubble; returns its bottom y."""
    lines = wrap(text, scale, max_w)
    line_h = 9 * scale
    pad_x, pad_y = 16, 12
    bw = max(text_width(ln, scale) for ln in lines) + 2 * pad_x
    bh = len(lines) * line_h + 2 * pad_y - 4
    if incoming:
        x = 16
        color = GREY_BUBBLE
        fg = fg or INK
    else:
        x = W - 16 - bw
        color = GREEN_BUBBLE
        fg = fg or WHITE
    round_rect(x, y, bw, bh, 20, color)
    ty = y + pad_y
    for ln in lines:
        draw_text(x + pad_x, ty, ln, scale, fg)
        ty += line_h
    return y + bh


def draw():
    fill_rect(0, 0, W, H, WHITE)
    status_bar()
    header()
    # centred timestamp
    ts = "Today  9:41 PM"
    draw_text((W - text_width(ts, 2)) // 2, 128, ts, 2, GREY_TEXT)

    y = 180
    gap = 16
    y = bubble("who is this", True, y) + gap
    y = bubble("it's your son", False, y) + gap
    y = bubble("i don't have a son", True, y) + gap
    y = bubble("MUM", False, y) + gap
    # Delivered under the last outgoing message before the punchline
    y = bubble("new phone who dis", True, y) + gap
    y = bubble("mum i am literally in the kitchen", False, y) + gap
    y = bubble("then who is texting me", True, y) + gap

    # input bar
    y0 = 800
    hline(0, W, y0, LIGHT_LINE)
    round_rect(16, y0 + 14, W - 32 - 52, 46, 23, GREY_BUBBLE)
    draw_text(32, y0 + 28, "iMessage", 3, GREY_TEXT)
    # send button: blue circle with an up arrow
    cx, cy = W - 42, y0 + 37
    circle(cx, cy, 20, BLUE)
    fill_rect(cx - 2, cy - 10, cx + 2, cy + 10, WHITE)
    for i in range(9):
        _px(cx - 9 + i, cy - 1 - i, WHITE)
        _px(cx + 9 - i, cy - 1 - i, WHITE)
        _px(cx - 8 + i, cy - 2 - i, WHITE)
        _px(cx + 8 - i, cy - 2 - i, WHITE)
    # home indicator
    round_rect(W // 2 - 67, H - 14, 134, 5, 2, INK)


# ---------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += _canvas[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out = os.environ.get("OUTPUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    n = write_png(out)
    print(f"wrote {out} ({W}x{H}, {n} bytes)")


if __name__ == "__main__":
    main()
