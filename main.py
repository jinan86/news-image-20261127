#!/usr/bin/env python3
"""news-image-20261127: one-page newspaper front page summing up the world
news of Friday 27 November 2026.

Written from scratch in this session. Python 3.13 standard library only,
no network, fully deterministic: two runs write byte-identical PNGs.
Writes entry.png (1024x1024, RGB) to $MAKEFUN_OUTPUT_DIR or /output.

The page is drawn with code: a 5x7 bitmap font stored as 7 integers per
glyph, filled rectangles and discs, and a hand-rolled PNG encoder.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 244, 236)
INK = (24, 24, 24)
RED = (178, 34, 46)
NAVY = (31, 44, 84)
GREY = (104, 98, 88)
FAINT = (216, 210, 198)
ORANGE = (238, 118, 34)
GOLD = (247, 190, 72)
SKY = (146, 190, 222)
WHITE = (255, 255, 255)
GREEN = (46, 125, 72)

# ------------------------------------------------------- 5x7 bitmap font
# One glyph = 7 ints; each int holds 5 bits, bit 4 is the leftmost pixel.
# I drew these shapes myself for this entry.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)
for _i in range(W * H):
    buf[_i * 3:_i * 3 + 3] = bytes(PAPER)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o], buf[o + 1], buf[o + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        if yy < 0 or yy >= H:
            continue
        base = (yy * W + max(x, 0)) * 3
        xx0 = max(x, 0)
        xx1 = min(x + w, W)
        for xx in range(xx0, xx1):
            o = base + (xx - xx0) * 3
            buf[o], buf[o + 1], buf[o + 2] = c


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        rect(cx - half, cy + dy, half * 2 + 1, 1, c)


def text(x, y, s, scale, c):
    """Draw uppercase text; returns width in px. Unknown chars -> space."""
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx - x


def text_w(s, scale):
    return len(s) * 6 * scale


def centre(y, s, scale, c, x0=0, x1=W):
    w = text_w(s, scale)
    text(x0 + (x1 - x0 - w) // 2, y, s, scale, c)


def wrap(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, c, max_chars, leading):
    cy = y
    for line in wrap(s, max_chars):
        text(x, cy, line, scale, c)
        cy += leading
    return cy

# ---------------------------------------------------------------- helpers
def kicker(x, y, s, scale=2):
    text(x, y, s, scale, RED)


def headline(x, y, lines, scale=3):
    cy = y
    for ln in lines:
        text(x, cy, ln, scale, INK)
        cy += 7 * scale + 8
    return cy


def seat_bar(x, y, w, h):
    """Stacked bar for the 131-seat NZ House: right 67, left 57, opp 7."""
    segs = [(67, NAVY), (57, RED), (7, GREY)]
    cx = x
    for n, col in segs:
        sw = w * n // 131
        rect(cx, y, sw, h, col)
        cx += sw
    rect(x, y, w, 2, INK)
    rect(x, y + h - 2, w, 2, INK)


def flame(x, y, s):
    """A small flame drawn from stacked discs, orange over red over gold."""
    disc(x + 3 * s, y + 5 * s, 3 * s, RED)
    disc(x + 3 * s, y + 4 * s, 2 * s, ORANGE)
    disc(x + 3 * s, y + 2 * s, 1 * s, GOLD)
    rect(x + 2 * s, y + 6 * s, 2 * s, s, RED)


def balloon(x, y, r):
    """A parade balloon: big disc, stripes, basket and strings."""
    disc(x, y, r, RED)
    disc(x, y, r - 6, GOLD)
    disc(x, y, r - 12, RED)
    disc(x - r // 3, y - r // 3, r // 4, WHITE)
    rect(x - 1, y + r, 2, 14, INK)
    rect(x - 8, y + r + 14, 16, 10, NAVY)


def ballot_box(x, y, w, h):
    rect(x, y, w, h, NAVY)
    rect(x + 6, y + 6, w - 12, 8, WHITE)
    rect(x, y + h, w, 4, INK)
    # ballot slip sticking out of the slot, outlined so it reads on paper
    sx, sy, sw, sh = x + w // 2 - 28, y - 30, 56, 30
    rect(sx, sy, sw, sh, WHITE)
    rect(sx, sy, sw, 2, INK)
    rect(sx, sy, 2, sh, INK)
    rect(sx + sw - 2, sy, 2, sh, INK)
    rect(sx, sy + sh - 2, sw, 2, INK)
    text(sx + 4, sy + 8, "VOTE", 2, RED)

# ---------------------------------------------------------------- page
def draw():
    # double border
    rect(14, 14, W - 28, 2, INK)
    rect(14, H - 16, W - 28, 2, INK)
    rect(14, 14, 2, H - 28, INK)
    rect(W - 16, 14, 2, H - 28, INK)
    rect(22, 22, W - 44, 1, INK)
    rect(22, H - 23, W - 44, 1, INK)

    # ---- masthead
    centre(36, "THE WORLD TODAY", 7, INK)
    hline(28, 116, 968, INK, 3)
    hline(28, 121, 968, INK, 1)
    text(28, 130, "WORLD EDITION", 1, GREY)
    centre(128, "FRIDAY, 27 NOVEMBER 2026", 3, RED)
    text(996 - text_w("ONE DAY IN THE WORLD", 1), 130, "ONE DAY IN THE WORLD", 1, GREY)
    hline(28, 152, 968, INK, 1)

    # ---- lead story: New Zealand final count
    kicker(28, 166, "NEW ZEALAND - THE FINAL COUNT")
    headline(28, 190, ["FINAL COUNT TO", "DECIDE PARLIAMENT"], 4)
    para(28, 292,
         "Wellington counts about 400,000 special votes today. "
         "The ruling coalition holds a two-seat edge, 67 of 131, "
         "and the final tally will say if it survives.",
         2, INK, 46, 22)
    para(28, 380,
         "National leads the three-party government after the "
         "7 November vote; Labour waits on the same count.",
         2, GREY, 46, 22)
    # right panel: the House in numbers
    text(580, 166, "THE 131-SEAT HOUSE", 2, INK)
    seat_bar(580, 196, 416, 30)
    text(580, 236, "RIGHT BLOC  67", 2, NAVY)
    text(760, 236, "LEFT BLOC  57", 2, RED)
    text(580, 260, "OPPORTUNITY  7", 2, GREY)
    text(760, 260, "66 TO GOVERN", 2, INK)
    ballot_box(700, 330, 150, 84)
    text(580, 424, "SPECIAL VOTES: ABOUT 400,000", 1, GREY)

    hline(28, 446, 968, INK, 2)

    # ---- row 2: Bangkok + Thanksgiving storm
    # left column
    kicker(28, 462, "THAILAND")
    headline(28, 486, ["BLAST AT BANGKOK", "REFINERY"], 3)
    flame(56, 556, 8)
    para(150, 552,
         "Nine hurt, three critical, as a blast rips through the "
         "Bangchak refinery. All units shut.",
         2, INK, 28, 22)
    # divider
    rect(508, 462, 1, 196, FAINT)
    # right column
    kicker(528, 462, "UNITED STATES")
    headline(528, 486, ["STORM STOPS", "THE PARADE"], 3)
    balloon(600, 586, 34)
    para(660, 552,
         "The 100th Macy's parade moves to Saturday, a first, as a "
         "nor'easter lashes New York. 500,000 homes lose power.",
         2, INK, 28, 22)

    hline(28, 672, 968, INK, 2)

    # ---- row 3: UK migration + markets
    kicker(28, 688, "BRITAIN")
    headline(28, 712, ["MIGRATION AT", "29-YEAR LOW"], 3)
    text(28, 786, "77,000", 5, RED)
    para(28, 836,
         "Net migration falls to 77,000 in the year to June, the "
         "lowest since 1997.",
         2, INK, 40, 20)
    rect(508, 688, 1, 184, FAINT)
    kicker(528, 688, "MARKETS")
    headline(528, 712, ["TARIFFS RATTLE", "MARKETS"], 3)
    # falling bars, kept clear of the body text below them
    bars = [40, 34, 28, 22, 16]
    for i, bh in enumerate(bars):
        rect(560 + i * 52, 818 - bh, 34, bh, RED if i > 1 else NAVY)
    text(560, 826, "SEOUL -6%  NASDAQ NEAR BEAR MARKET", 1, GREY)
    para(528, 848,
         "Trump's tariff salvo sinks Asian shares. Oil climbs "
         "on Hormuz mine claims.",
         2, INK, 40, 20)

    # ---- Also Today band
    rect(28, 888, 968, 88, NAVY)
    text(44, 898, "ALSO TODAY", 2, GOLD)
    items = [
        ("GERMANY: 2 HELD IN PLOT", "SPAIN: OIL SPILL OFF IBIZA", "EGYPT: TANKER DRIVER HELD"),
        ("CRICKET: 204 OFF 53 BALLS", "TENNIS: SINNER OUT, KNEE", "EU: UKRAINE AID TALKS"),
    ]
    for r, row in enumerate(items):
        for c, item in enumerate(row):
            text(44 + c * 322, 926 + r * 24, item, 2, WHITE)

    # ---- footer
    centre(986, "FROM REUTERS, AP, CNN AND OFFICIAL RELEASES", 1, GREY)


# ---------------------------------------------------------------- PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def png_bytes():
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    draw()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    print("wrote", path)


if __name__ == "__main__":
    main()
