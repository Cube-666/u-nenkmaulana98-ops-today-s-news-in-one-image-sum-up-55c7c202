#!/usr/bin/env python3
"""Render THE MONDAY PAGE: Monday 7 December 2026 in one 1024x1024 image.

Local renderer (needs Pillow). The sandbox entrypoint main.py is stdlib-only
and copies the entry.png produced here, so output is byte-deterministic.
Every headline/fact below was verified against dated news reports before
the page was drawn; Sunday items are labelled as background.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 247, 238)
INK = (24, 24, 28)
MUTED = (92, 88, 80)
RED = (178, 34, 34)
NAVY = (27, 48, 84)
TEAL = (16, 105, 105)
GOLD = (196, 138, 28)
SKY = (196, 222, 240)
SEA = (42, 105, 150)
SAND = (238, 226, 196)
CARD = (255, 253, 247)
BG_STRIP = (238, 233, 220)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, leading):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, color):
    f = font(SANS_B, 17)
    draw.rectangle([x, y + 2, x + 26, y + 8], fill=color)
    draw.text((x + 34, y - 4), label, font=f, fill=color)


def source_line(draw, x, y, text):
    draw.text((x, y), text, font=font(SANS_B, 16), fill=MUTED)


# ---------------- illustrations (drawn scenes, PIL shapes) ----------------

def scene_london(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 10, fill=(214, 228, 242))
    # sun / alert glow
    d.ellipse([x1 - 92, y0 + 16, x1 - 36, y0 + 72], fill=(246, 198, 92))
    ground = y1 - 34
    # skyline silhouettes
    buildings = [(14, 92, 46), (66, 128, 40), (112, 76, 52), (170, 142, 38),
                 (214, 104, 54), (274, 84, 42)]
    for i, (dx, h, w) in enumerate(buildings):
        col = NAVY if i % 2 == 0 else (52, 74, 112)
        d.rectangle([x0 + dx, ground - h, x0 + dx + w, ground], fill=col)
        for wy in range(ground - h + 12, ground - 12, 20):
            for wx in range(x0 + dx + 8, x0 + dx + w - 8, 16):
                d.rectangle([wx, wy, wx + 7, wy + 9], fill=(250, 226, 150))
    # clock tower
    tx = x0 + 132
    d.rectangle([tx, ground - 148, tx + 30, ground], fill=(38, 58, 96))
    d.polygon([(tx - 4, ground - 148), (tx + 15, ground - 172),
               (tx + 34, ground - 148)], fill=RED)
    d.ellipse([tx + 4, ground - 140, tx + 26, ground - 118], fill=(255, 255, 255))
    d.line([tx + 15, ground - 129, tx + 15, ground - 137], fill=INK, width=3)
    d.line([tx + 15, ground - 129, tx + 21, ground - 129], fill=INK, width=3)
    # river
    d.rectangle([x0, ground, x1, y1], fill=SEA)
    for i in range(6):
        yy = ground + 7 + i * 5
        d.line([x0 + 14 + (i % 3) * 40, yy, x0 + 74 + (i % 3) * 40, yy],
               fill=(170, 210, 235), width=3)
    # shield badge
    sx, sy = x0 + 24, y0 + 18
    d.polygon([(sx, sy), (sx + 52, sy), (sx + 52, sy + 34),
               (sx + 26, sy + 58), (sx, sy + 34)], fill=RED, outline=(255, 255, 255))
    d.line([sx + 14, sy + 26, sx + 23, sy + 36], fill=(255, 255, 255), width=6)
    d.line([sx + 23, sy + 36, sx + 40, sy + 14], fill=(255, 255, 255), width=6)


def scene_clock_chart(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 8, fill=(226, 238, 248))
    cx, cy, r = x0 + 42, y0 + 48, 32
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=NAVY, width=5)
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        d.line([cx + 24 * math.cos(a), cy + 24 * math.sin(a),
                cx + 28 * math.cos(a), cy + 28 * math.sin(a)], fill=NAVY, width=3)
    d.line([cx, cy, cx, cy - 20], fill=INK, width=5)
    d.line([cx, cy, cx + 15, cy + 8], fill=RED, width=5)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
    # rising chart bars + arrow (night-to-day trading)
    base = y1 - 14
    for i, h in enumerate([26, 40, 34, 56, 72]):
        bx = x0 + 88 + i * 15
        d.rectangle([bx, base - h, bx + 11, base],
                    fill=TEAL if i < 4 else GOLD)
    d.line([x0 + 86, base - 34, x0 + 150, base - 82], fill=RED, width=5)
    d.polygon([(x0 + 150, base - 82), (x0 + 134, base - 80),
               (x0 + 144, base - 66)], fill=RED)
    d.text((x0 + 10, y1 - 30), "23h", font=font(SANS_B, 24), fill=NAVY)


def scene_search_ship(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 8, fill=(198, 226, 242))
    sea_y = y0 + 58
    d.rectangle([x0, sea_y, x1, y1], fill=SEA)
    # ship
    sx = x0 + 34
    d.polygon([(sx, sea_y), (sx + 96, sea_y), (sx + 82, sea_y + 18),
               (sx + 14, sea_y + 18)], fill=(40, 52, 72))
    d.rectangle([sx + 30, sea_y - 26, sx + 66, sea_y], fill=(240, 240, 240))
    d.rectangle([sx + 38, sea_y - 20, sx + 58, sea_y - 12], fill=NAVY)
    d.line([sx + 48, sea_y - 26, sx + 48, sea_y - 44], fill=INK, width=4)
    d.polygon([(sx + 48, sea_y - 44), (sx + 66, sea_y - 38),
               (sx + 48, sea_y - 32)], fill=RED)
    # sonar rings into the deep
    cx, cy = x0 + 82, sea_y + 26
    for r in (16, 30, 44):
        d.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 15, 165,
              fill=(190, 228, 248), width=4)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 220, 120))
    # plane silhouette it searches for, far below
    px, py = x0 + 118, y1 - 22
    d.ellipse([px, py, px + 40, py + 10], fill=(16, 44, 74))
    d.polygon([(px + 16, py + 2), (px + 26, py - 10), (px + 32, py + 2)],
              fill=(16, 44, 74))


def scene_crane(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 8, fill=(250, 238, 210))
    ground = y1 - 16
    # crane
    cx = x0 + 104
    d.line([cx, ground, cx, y0 + 18], fill=NAVY, width=8)
    d.line([cx - 62, y0 + 18, cx + 58, y0 + 18], fill=NAVY, width=8)
    d.line([cx, y0 + 18, cx - 58, y0 + 44], fill=NAVY, width=4)
    d.line([cx + 40, y0 + 18, cx + 40, y0 + 52], fill=INK, width=3)
    d.rectangle([cx + 18, y0 + 52, cx + 62, y0 + 74], fill=RED)
    d.text((cx + 27, y0 + 56), "SA", font=font(SANS_B, 16), fill=(255, 255, 255))
    # container stacks
    cols = [TEAL, GOLD, (70, 110, 170), RED]
    for i, c in enumerate(cols):
        bx = x0 + 10 + (i % 2) * 52
        by = ground - 24 - (i // 2) * 26
        d.rectangle([bx, by, bx + 48, by + 22], fill=c, outline=(255, 255, 255), width=2)
        for gx in range(bx + 8, bx + 44, 10):
            d.line([gx, by + 3, gx, by + 19], fill=(0, 0, 0), width=1)
    d.rectangle([x0 + 112, ground - 24, x0 + 158, ground - 2], fill=TEAL,
                outline=(255, 255, 255), width=2)
    d.line([x0, ground, x1, ground], fill=INK, width=4)


def scene_ski_sun(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 8, fill=(255, 240, 205))
    # big warm sun
    d.ellipse([x1 - 66, y0 + 10, x1 - 14, y0 + 62], fill=(247, 166, 40))
    for dx, dy in [(-8, 36), (58, 36), (26, 2), (26, 70), (2, 10), (50, 10)]:
        d.line([x1 - 40, y0 + 36, x1 - 40 + dx - 26, y0 + 36 + dy - 36],
               fill=(247, 166, 40), width=4)
    # melting slope
    d.polygon([(x0, y1), (x0 + 58, y0 + 44), (x0 + 118, y0 + 78),
               (x1, y1)], fill=(240, 246, 250), outline=(170, 200, 220))
    d.polygon([(x0 + 44, y0 + 58), (x0 + 58, y0 + 44), (x0 + 74, y0 + 62),
               (x0 + 60, y0 + 70)], fill=(255, 255, 255))
    # skier
    sx, sy = x0 + 66, y0 + 84
    d.ellipse([sx - 6, sy - 26, sx + 6, sy - 14], fill=INK)
    d.line([sx, sy - 14, sx - 4, sy + 4], fill=RED, width=6)
    d.line([sx - 4, sy + 4, sx - 14, sy + 16], fill=NAVY, width=5)
    d.line([sx - 4, sy + 4, sx + 8, sy + 14], fill=NAVY, width=5)
    d.line([sx - 20, sy + 20, sx + 16, sy + 14], fill=INK, width=4)
    # thermometer
    tx = x0 + 18
    d.rounded_rectangle([tx, y0 + 16, tx + 16, y0 + 78], 8,
                        fill=(255, 255, 255), outline=INK, width=3)
    d.rectangle([tx + 4, y0 + 30, tx + 12, y0 + 72], fill=RED)
    d.ellipse([tx, y0 + 68, tx + 16, y0 + 84], fill=RED, outline=INK, width=2)
    d.text((x0 + 96, y1 - 30), "24°C", font=font(SANS_B, 24), fill=RED)


def icon_tower(d, x, y):
    d.rectangle([x + 14, y + 6, x + 30, y + 46], fill=NAVY)
    d.polygon([(x + 14, y + 6), (x + 22, y - 4), (x + 30, y + 6)], fill=NAVY)
    d.ellipse([x + 34, y + 2, x + 46, y + 14], fill=RED)
    d.line([x + 34, y + 14, x + 26, y + 24], fill=RED, width=3)


def icon_target(d, x, y):
    for r, c in [(22, RED), (15, (255, 255, 255)), (8, RED)]:
        d.ellipse([x + 22 - r, y + 22 - r, x + 22 + r, y + 22 + r], fill=c)


def icon_ballot(d, x, y):
    d.rectangle([x + 4, y + 22, x + 42, y + 46], fill=NAVY)
    d.rectangle([x + 12, y, x + 34, y + 28], fill=(255, 255, 255), outline=INK, width=2)
    d.line([x + 17, y + 14, x + 22, y + 20], fill=TEAL, width=4)
    d.line([x + 22, y + 20, x + 30, y + 7], fill=TEAL, width=4)


def icon_ball(d, x, y):
    d.ellipse([x, y, x + 44, y + 44], fill=(255, 255, 255), outline=INK, width=3)
    d.polygon([(x + 22, y + 12), (x + 32, y + 20), (x + 28, y + 32),
               (x + 16, y + 32), (x + 12, y + 20)], fill=INK)
    d.line([x + 22, y + 12, x + 22, y + 2], fill=INK, width=2)
    d.line([x + 32, y + 20, x + 42, y + 16], fill=INK, width=2)
    d.line([x + 12, y + 20, x + 2, y + 16], fill=INK, width=2)


# ---------------- page ----------------

def card(d, box, kick, color, headline, body, source, scene):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 12, fill=CARD, outline=(214, 206, 188), width=2)
    scene(d, (x0 + 12, y0 + 12, x0 + 180, y1 - 12))
    tx = x0 + 192
    tw = x1 - tx - 12
    kicker(d, tx, y0 + 12, kick, color)
    y = text_block(d, tx, y0 + 34, headline, font(SERIF_B, 28), INK, tw, 31)
    y = text_block(d, tx, y + 3, body, font(SANS, 19), (52, 50, 46), tw, 23)
    source_line(d, tx, y1 - 27, source)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28

    # Masthead
    d.text((M, 16), "THE MONDAY PAGE", font=font(SERIF_B, 54), fill=INK)
    date = "Monday, 7 December 2026"
    df = font(SANS_B, 25)
    d.text((W - M - d.textlength(date, font=df), 30), date, font=df, fill=RED)
    sub = "The day in one page — five Monday stories, plus Sunday background"
    sf = font(SERIF_I, 20)
    d.text((W - M - d.textlength(sub, font=sf), 64), sub, font=sf, fill=MUTED)
    d.rectangle([M, 96, W - M, 101], fill=INK)
    d.rectangle([M, 105, W - M, 107], fill=RED)

    # Lead story
    ly0, ly1 = 116, 356
    d.rounded_rectangle([M, ly0, W - M, ly1], 14, fill=CARD,
                        outline=(214, 206, 188), width=2)
    scene_london(d, (W - M - 340, ly0 + 14, W - M - 14, ly1 - 14))
    tx, tw = M + 22, W - M - 340 - M - 44
    kicker(d, tx, ly0 + 16, "LEAD STORY · LONDON", RED)
    y = text_block(d, tx, ly0 + 40,
                   "Zelensky warns London: hybrid attacks could hit City markets",
                   font(SERIF_B, 38), INK, tw, 43)
    y = text_block(d, tx, y + 6,
                   "Zelensky warned in London that Russia will launch hybrid "
                   "attacks to destroy financial markets and the City of "
                   "London. He was due to meet Prime Minister Andy Burnham.",
                   font(SANS, 20), (52, 50, 46), tw, 26)
    source_line(d, tx, ly1 - 30, "Reuters / BBC · 7 Dec 2026")

    # Four Monday cards, 2 x 2
    gy0, gh, gap = 366, 214, 12
    cw = (W - 2 * M - gap) // 2
    cards = [
        ("MARKETS", NAVY, "Wall Street's first 23-hour trading day",
         "NYSE Arca, Nasdaq, Cboe EDGX, MEMX and 24X began 23-hour trading "
         "at 02:00 GMT, pausing for just one hour a day.",
         "Reuters / BBC · 7 Dec 2026", scene_clock_chart),
        ("MALAYSIA", TEAL, "MH370 deep-sea search resumes",
         "Malaysia confirmed a 60-day search aboard Armada 86-05 in the "
         "southern Indian Ocean; 239 vanished in 2014.",
         "AP / CNN · 7 Dec 2026", scene_search_ship),
        ("SOUTH AFRICA", GOLD, "Ports restore systems after cyberattack",
         "Transnet began restoring NAVIS after malware hit five terminals. "
         "Durban Pier 1 first; full operations resume at 10:00.",
         "SAnews / Transnet · 7 Dec 2026", scene_crane),
        ("SOUTH KOREA", RED, "Warm winter hits ski resorts",
         "Jeju reached 24°C on Monday, far above its roughly 8°C historical "
         "average. A strong El Niño was blamed.",
         "Reuters · 7 Dec 2026", scene_ski_sun),
    ]
    for i, (kick, col, head, body, src, scene) in enumerate(cards):
        cx = M + (i % 2) * (cw + gap)
        cy = gy0 + (i // 2) * (gh + gap)
        card(d, (cx, cy, cx + cw, cy + gh), kick, col, head, body, src, scene)

    # Background strip: Sunday 6 December
    by0, by1 = 816, 996
    d.rounded_rectangle([M, by0, W - M, by1], 14, fill=BG_STRIP,
                        outline=(200, 190, 166), width=2)
    d.rectangle([M, by0, W - M, by0 + 38], fill=NAVY)
    d.text((M + 18, by0 + 6), "BACKGROUND — Sunday, 6 December 2026",
           font=font(SANS_B, 23), fill=(255, 255, 255))
    bg = [
        (icon_tower, "Drone hits Riyadh tower",
         "Limited damage at Faisaliah Tower; no injuries.",
         "Reuters · 6 Dec 2026"),
        (icon_target, "Hamas chief killed",
         "Sobaih and 3 commanders killed; six dead in total.",
         "AP · 6 Dec 2026"),
        (icon_ballot, "Schumer rules out 2028",
         "Chuck Schumer will not seek reelection in 2028.",
         "AP · 6 Dec 2026"),
        (icon_ball, "Man City ruling out",
         "958-page ruling cites £830m in disguised funding.",
         "Premier League · 6 Dec"),
    ]
    col_w = (W - 2 * M) // 4
    for i, (icon, head, body, src) in enumerate(bg):
        cx = M + i * col_w
        if i:
            d.line([cx, by0 + 50, cx, by1 - 12], fill=(200, 190, 166), width=2)
        icon(d, cx + 14, by0 + 52)
        text_block(d, cx + 66, by0 + 50, head, font(SERIF_B, 23), INK,
                   col_w - 78, 27)
        text_block(d, cx + 14, by0 + 102, body, font(SANS, 17),
                   (52, 50, 46), col_w - 28, 21)
        source_line(d, cx + 14, by1 - 26, src)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
