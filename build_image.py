#!/usr/bin/env python3
"""Build the 4 December 2026 world-news front page image (1024x1024 PNG).

Flat newspaper front page drawn with Pillow at 2x supersampling, then
downscaled so edges stay clean at the judge's ~300px view. Story text lives
in STORIES below so the 5 December refresh only edits words and numbers.
"""
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024 * S

PAPER = (247, 243, 234)
INK = (20, 20, 20)
RED = (200, 16, 46)
NAVY = (27, 58, 92)
GOLD = (201, 150, 39)
TEAL = (18, 110, 110)
ORANGE = (214, 96, 24)
GREY = (90, 90, 90)
LIGHT = (255, 255, 255)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size * S)


def text_w(draw, s, f):
    box = draw.textbbox((0, 0), s, font=f)
    return box[2] - box[0]


def draw_centered(draw, cx, y, s, f, fill=INK):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def wrap(draw, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w * S or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, f, max_w, fill=INK, leading=1.18):
    for line in wrap(draw, s, f, max_w):
        draw.text((x, y), line, font=f, fill=fill)
        y += int(f.size * leading)
    return y


# ---------------------------------------------------------------- illustrations
def draw_atom_capitol(d, x, y, w, h):
    """Atom symbol over a capitol dome: the Saudi nuclear Senate test."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 214))
    cx, cy = x + int(w * 0.30), y + int(h * 0.46)
    r = int(h * 0.30)
    for angle in (0, 60, 120):
        d.ellipse([cx - r, cy - int(r * 0.38), cx + r, cy + int(r * 0.38)],
                  outline=NAVY, width=5 * S)
        d.ellipse([cx - r, cy - int(r * 0.38), cx + r, cy + int(r * 0.38)],
                  outline=NAVY, width=5 * S)
    # rotate illusion: two more ellipses offset vertically
    d.ellipse([cx - int(r * 0.38), cy - r, cx + int(r * 0.38), cy + r],
              outline=NAVY, width=5 * S)
    d.ellipse([cx - 11 * S, cy - 11 * S, cx + 11 * S, cy + 11 * S], fill=RED)
    # capitol dome, right side
    bx = x + int(w * 0.58)
    bw = int(w * 0.36)
    base_y = y + int(h * 0.82)
    d.rectangle([bx, base_y - int(h * 0.10), bx + bw, base_y], fill=NAVY)
    for i in range(6):
        col_x = bx + int(bw * (0.08 + i * 0.16))
        d.rectangle([col_x, base_y - int(h * 0.30), col_x + int(bw * 0.06),
                     base_y - int(h * 0.10)], fill=NAVY)
    d.rectangle([bx - int(bw * 0.03), base_y - int(h * 0.36),
                 bx + bw + int(bw * 0.03), base_y - int(h * 0.30)], fill=NAVY)
    d.pieslice([bx + int(bw * 0.22), base_y - int(h * 0.70),
                bx + int(bw * 0.78), base_y - int(h * 0.22)],
               start=180, end=360, fill=NAVY)
    d.rectangle([bx + int(bw * 0.47), base_y - int(h * 0.72),
                 bx + int(bw * 0.53), base_y - int(h * 0.64)], fill=NAVY)
    d.ellipse([bx + int(bw * 0.44), base_y - int(h * 0.80),
               bx + int(bw * 0.56), base_y - int(h * 0.70)], fill=GOLD)
    d.rectangle([x, base_y, x + w, base_y + 4 * S], fill=INK)


def draw_seat_bar(d, x, y, w, h, have=48, need=61, total=120):
    """Knesset seat bar: Eisenkot's 48 against the 61-seat majority line."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 226))
    bar_y = y + int(h * 0.38)
    bar_h = int(h * 0.24)
    bar_x = x + int(w * 0.06)
    bar_w = int(w * 0.88)
    d.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + bar_h], fill=(210, 205, 195))
    d.rectangle([bar_x, bar_y, bar_x + int(bar_w * have / total), bar_y + bar_h],
                fill=TEAL)
    need_x = bar_x + int(bar_w * need / total)
    d.rectangle([need_x - 2 * S, bar_y - int(h * 0.10), need_x + 2 * S,
                 bar_y + bar_h + int(h * 0.10)], fill=RED)
    f = font(SANS_BOLD, 14)
    draw_centered(d, bar_x + int(bar_w * have / total) / 2,
                  bar_y + int(bar_h / 2) - 8 * S, f"{have}", f, fill=LIGHT)
    draw_centered(d, need_x, bar_y - int(h * 0.34), f"needs {need}", f, fill=RED)
    draw_centered(d, x + w // 2, bar_y + bar_h + int(h * 0.14),
                  "of 120 Knesset seats", font(SANS, 13), fill=GREY)


def draw_thermometer(d, x, y, w, h):
    """Record El Nino: thermometer bursting past the old scale, Pacific wave."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 238, 222))
    # wave band at bottom
    wy = y + int(h * 0.74)
    pts = []
    for i in range(41):
        px = x + int(w * i / 40)
        py = wy + int(h * 0.05 * (1 if (i // 5) % 2 == 0 else -1))
        pts.append((px, py))
    d.polygon(pts + [(x + w, y + h), (x, y + h)], fill=TEAL)
    # thermometer
    cx = x + int(w * 0.50)
    top = y + int(h * 0.08)
    bulb_y = y + int(h * 0.58)
    d.rounded_rectangle([cx - 13 * S, top, cx + 13 * S, bulb_y + 14 * S],
                        radius=12 * S, fill=LIGHT, outline=INK, width=3 * S)
    d.ellipse([cx - 22 * S, bulb_y - 8 * S, cx + 22 * S, bulb_y + 36 * S],
              fill=RED, outline=INK, width=3 * S)
    d.rectangle([cx - 6 * S, top + 8 * S, cx + 6 * S, bulb_y + 10 * S], fill=RED)
    f = font(SANS_BOLD, 16)
    d.text((cx + 24 * S, top + 4 * S), "+3.8C JAN", font=f, fill=RED)
    d.text((cx - 118 * S, top + 4 * S), "since 1950", font=font(SANS_BOLD, 13), fill=GREY)


def draw_mountain_wave(d, x, y, w, h):
    """Himalaya peak with a glacier wave: Nepal's flood toll declared."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 234, 242))
    base = y + int(h * 0.78)
    d.polygon([(x + int(w * 0.08), base), (x + int(w * 0.42), y + int(h * 0.14)),
               (x + int(w * 0.76), base)], fill=(110, 130, 155))
    d.polygon([(x + int(w * 0.33), y + int(h * 0.28)), (x + int(w * 0.42), y + int(h * 0.14)),
               (x + int(w * 0.51), y + int(h * 0.28)), (x + int(w * 0.46), y + int(h * 0.24)),
               (x + int(w * 0.42), y + int(h * 0.30)), (x + int(w * 0.38), y + int(h * 0.24))],
              fill=LIGHT)
    d.polygon([(x + int(w * 0.52), base), (x + int(w * 0.74), y + int(h * 0.34)),
               (x + int(w * 0.96), base)], fill=(140, 158, 180))
    # torrent
    ty = y + int(h * 0.70)
    pts = [(x + int(w * i / 20), ty + int(h * 0.04 * (1 if (i // 3) % 2 == 0 else -1)))
           for i in range(21)]
    d.polygon(pts + [(x + w, y + h), (x, y + h)], fill=(70, 110, 150))
    d.text((x + int(w * 0.06), y + int(h * 0.06)), "5,366", font=font(SANS_BOLD, 20), fill=NAVY)
    d.text((x + int(w * 0.06), y + int(h * 0.06) + 26 * S), "toll", font=font(SANS, 12), fill=GREY)


def draw_plane_calendar(d, x, y, w, h):
    """December calendar, 16 crossed out and 31 circled: Hasina's return."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 244))
    cx0 = x + int(w * 0.08)
    cy0 = y + int(h * 0.04)
    cw = int(w * 0.84)
    ch = int(h * 0.92)
    d.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=LIGHT, outline=INK, width=3 * S)
    head_h = int(ch * 0.30)
    d.rectangle([cx0, cy0, cx0 + cw, cy0 + head_h], fill=RED)
    draw_centered(d, cx0 + cw // 2, cy0 + int(head_h * 0.16), "DECEMBER",
                  font(SANS_BOLD, 14), fill=LIGHT)
    labels = ["16", "31"]
    for i, lab in enumerate(labels):
        gx = cx0 + int(cw * (0.12 if i == 0 else 0.58))
        gy = cy0 + head_h + int((ch - head_h) * 0.12)
        bw, bh = int(cw * 0.30), int((ch - head_h) * 0.76)
        d.rectangle([gx, gy, gx + bw, gy + bh], outline=(200, 195, 185), width=2 * S)
        col = GREY if i == 0 else TEAL
        draw_centered(d, gx + bw // 2, gy + int(bh * 0.24), lab,
                      font(SANS_BOLD, 20), fill=col)
        if i == 0:
            d.line([gx + 3 * S, gy + 3 * S, gx + bw - 3 * S, gy + bh - 3 * S],
                   fill=RED, width=4 * S)
            d.line([gx + bw - 3 * S, gy + 3 * S, gx + 3 * S, gy + bh - 3 * S],
                   fill=RED, width=4 * S)
            draw_centered(d, gx + bw // 2, gy + int(bh * 0.24), lab,
                          font(SANS_BOLD, 20), fill=INK)
        else:
            d.ellipse([gx - 3 * S, gy - 3 * S, gx + bw + 3 * S, gy + bh + 3 * S],
                      outline=TEAL, width=4 * S)


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "WASHINGTON - MIDDLE EAST",
    "head": "SAUDI NUCLEAR DEAL FACES SENATE TEST",
    "sub": "Trump's 30-year pact heads to a Friday vote. Critics warn weak "
           "safeguards could fuel a Middle East arms race; the deal takes "
           "effect after Dec 14 unless Congress blocks it.",
}

CELLS = [
    {
        "kicker": "ISRAEL",
        "head": "EISENKOT RACES SUNDAY DEADLINE",
        "sub": "Bennett isolated as his six MPs talk to Eisenkot. "
               "48 seats, 61 needed to oust Netanyahu.",
        "art": draw_seat_bar,
    },
    {
        "kicker": "CLIMATE",
        "head": "STRONGEST EL NINO ON RECORD",
        "sub": "UN: peaks Dec-Jan, Pacific +3.8C in January. "
               "Heat and rain impacts run into 2027.",
        "art": draw_thermometer,
    },
    {
        "kicker": "NEPAL",
        "head": "3,915 MISSING DECLARED DEAD",
        "sub": "August glacier flood toll reaches 5,366. "
               "Families can finally claim certificates.",
        "art": draw_mountain_wave,
    },
    {
        "kicker": "BANGLADESH",
        "head": "HASINA VOWS RETURN BY DEC 31",
        "sub": "Ex-PM drops Dec 16 plan, says no flight. "
               "Dhaka insists on extradition.",
        "art": draw_plane_calendar,
    },
]

TICKER = ("KYIV MALL STRIKE KILLS 4  •  NVIDIA'S HUANG ADMITS CHIP SMUGGLING "
          "TO SENATE  •  CHESS: SINDAROV LEADS GUKESH 4.5-2.5 AT HALFWAY  •  "
          "TRUMP EXPECTED TO ISSUE 60+ PARDONS")


# ---------------------------------------------------------------- layout
def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 36 * S  # margin
    inner_w = 1024 - 72

    # masthead
    y = 22 * S
    draw_centered(d, W // 2, y, "THE WORLD TODAY", font(SERIF_BLACK, 50))
    y += 60 * S
    d.rectangle([m, y, W - m, y + 5 * S], fill=INK)
    y += 10 * S
    draw_centered(d, W // 2, y, "FRIDAY  4  DECEMBER  2026",
                  font(SANS_BOLD, 28), fill=RED)
    y += 38 * S
    draw_centered(d, W // 2, y, "World news in one page", font(SANS, 16), fill=GREY)
    y += 26 * S
    d.rectangle([m, y, W - m, y + 2 * S], fill=INK)
    y += 12 * S

    # lead story
    d.text((m, y), LEAD["kicker"], font=font(SANS_BOLD, 15), fill=RED)
    y += 21 * S
    y = draw_wrapped(d, m, y, LEAD["head"], font(SERIF_BLACK, 38), inner_w,
                     leading=1.05)
    y += 5 * S
    art_h = 112 * S
    draw_atom_capitol(d, m, y, inner_w * S, art_h)
    y += art_h + 8 * S
    y = draw_wrapped(d, m, y, LEAD["sub"], font(SANS, 18), inner_w, leading=1.18)
    y += 10 * S
    d.rectangle([m, y, W - m, y + 2 * S], fill=INK)
    y += 12 * S

    # 2x2 grid
    col_w = (inner_w - 20) // 2
    row_top = y
    row_h = 226 * S
    for i, cell in enumerate(CELLS):
        col = i % 2
        row = i // 2
        cx = m + col * (col_w + 20) * S
        cy = row_top + row * row_h
        d.text((cx, cy), cell["kicker"], font=font(SANS_BOLD, 14), fill=TEAL)
        hy = draw_wrapped(d, cx, cy + 20 * S, cell["head"],
                          font(SERIF_BOLD, 21), col_w, leading=1.08)
        art_y = hy + 5 * S
        cell["art"](d, cx, art_y, col_w * S, 90 * S)
        draw_wrapped(d, cx, art_y + 97 * S, cell["sub"], font(SANS, 15),
                     col_w, leading=1.16)
        if col == 0:
            d.rectangle([cx + (col_w + 9) * S, cy, cx + (col_w + 11) * S,
                         cy + row_h - 12 * S], fill=(200, 195, 185))
    y = row_top + 2 * row_h + 2 * S
    d.rectangle([m, y, W - m, y + 2 * S], fill=INK)
    y += 10 * S

    # ticker
    d.rectangle([m, y, W - m, y + 58 * S], fill=NAVY)
    draw_wrapped(d, m + 14 * S, y + 8 * S, TICKER, font(SANS_BOLD, 14),
                 inner_w - 28, fill=LIGHT, leading=1.22)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry-v1.png"
    print(build(out))
