#!/usr/bin/env python3
"""Front page for Sunday 6 December 2026 world news.

A 1024x1024 newspaper-style picture: masthead, six pictured stories
in three rows of two (lead row tallest), then a navy "also today" band
with four more one-line briefs. Ten stories in total. Every one was
reported on 6 December 2026 and checked against wire reports before
drawing (CNN, WSJ, Reuters, AP, AFP, IAEA, Dawn).

Pictured stories:
  1. F-16 down near the Strait of Hormuz; U.S. probes friendly fire,
     pilot rescued by a drone boat.
  2. Five oil tankers explode and burn in the Strait of Hormuz,
     Iran's Revolutionary Guards say; claims unverified.
  3. Fort Hood gunman Nidal Hasan executed by firing squad, the
     first U.S. military execution since 1961.
  4. China fired a weapon from an orbiting satellite in October;
     a U.S. admiral says it lifts the veil on space warfare.
  5. Zaporizhzhia nuclear plant back on the grid after an
     IAEA-brokered ceasefire lets crews repair its power line.
  6. Australia's south-east swelters past 40C with high bushfire
     risk, driven by a powerful El Nino.
Briefs: Fujian tunnel fire kills 26; Bitcoin below $42,000, first
time in nearly three years; Gaza braces for a new storm; Luigi
Mangione says he is "not a hero" and apologises.

Deterministic: fixed text, fixed geometry, no network, no random
numbers, no clock. The PNG bytes are identical on every run.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
OUTFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 234)
NAVY = (18, 30, 58)
NAVY_BAND = (24, 42, 78)
GOLD = (242, 193, 78)
INK = (22, 22, 22)
BODY = (70, 70, 70)
CARD = (255, 255, 255)
EDGE = (198, 192, 178)
WHITE = (255, 255, 255)

FONTDIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONTDIR, name), size)
    except OSError:
        return ImageFont.load_default()


def serif_b(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def sans_b(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return load_font("DejaVuSans.ttf", size)


def wrap(d, text, fnt, width):
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def first_lines(d, text, fnt, width, limit):
    return wrap(d, text, fnt, width)[:limit]


# ------------------------------------------------------------------ icons
def jet_icon(d, cx, top):
    # Top view of a fighter jet: pointed nose, swept wings, tail fins.
    d.polygon([(cx, top + 2), (cx + 10, top + 34), (cx + 8, top + 78),
               (cx - 8, top + 78), (cx - 10, top + 34)], fill=(70, 80, 95))
    d.polygon([(cx - 8, top + 30), (cx - 66, top + 62), (cx - 66, top + 70),
               (cx - 8, top + 48)], fill=(70, 80, 95))
    d.polygon([(cx + 8, top + 30), (cx + 66, top + 62), (cx + 66, top + 70),
               (cx + 8, top + 48)], fill=(70, 80, 95))
    d.polygon([(cx - 8, top + 72), (cx - 30, top + 96), (cx - 30, top + 102),
               (cx - 8, top + 86)], fill=(70, 80, 95))
    d.polygon([(cx + 8, top + 72), (cx + 30, top + 96), (cx + 30, top + 102),
               (cx + 8, top + 86)], fill=(70, 80, 95))
    d.ellipse([cx - 5, top + 22, cx + 5, top + 44], fill=(180, 200, 220))
    # Small question mark: the cause is still under investigation.
    d.text((cx + 52, top + 2), "?", font=sans_b(30), fill=(193, 18, 31))


def tanker_icon(d, cx, top):
    # Tanker hull with containers and flames above the deck.
    d.polygon([(cx - 72, top + 58), (cx + 72, top + 58), (cx + 58, top + 92),
               (cx - 58, top + 92)], fill=(43, 45, 66))
    d.rectangle([cx - 52, top + 40, cx - 18, top + 58], fill=(193, 18, 31))
    d.rectangle([cx - 12, top + 40, cx + 22, top + 58], fill=(29, 111, 184))
    d.rectangle([cx + 28, top + 40, cx + 58, top + 58], fill=(232, 93, 4))
    for fx, fh in ((-38, 34), (-8, 44), (24, 36)):
        d.polygon([(cx + fx - 12, top + 40), (cx + fx, top + 40 - fh),
                   (cx + fx + 12, top + 40)],
                  fill=(244, 169, 0), outline=(232, 93, 4))
    d.line([cx - 84, top + 96, cx + 84, top + 96], fill=(29, 111, 184), width=4)


def scales_icon(d, cx, top):
    # Scales of justice: post, beam, two pans, base.
    d.line([cx, top + 6, cx, top + 84], fill=INK, width=5)
    d.line([cx - 52, top + 16, cx + 52, top + 16], fill=INK, width=5)
    d.ellipse([cx - 6, top, cx + 6, top + 12], fill=(184, 134, 11))
    for sx in (-52, 52):
        d.line([cx + sx, top + 16, cx + sx - 20, top + 52], fill=INK, width=3)
        d.line([cx + sx, top + 16, cx + sx + 20, top + 52], fill=INK, width=3)
        d.line([cx + sx, top + 16, cx + sx, top + 52], fill=INK, width=3)
        d.pieslice([cx + sx - 20, top + 48, cx + sx + 20, top + 66],
                   0, 180, fill=(184, 134, 11))
    d.line([cx - 26, top + 88, cx + 26, top + 88], fill=INK, width=5)
    d.line([cx - 16, top + 96, cx + 16, top + 96], fill=INK, width=5)


def satellite_icon(d, cx, top):
    # Satellite body with two solar panels and a signal arc.
    d.rectangle([cx - 18, top + 34, cx + 18, top + 66], fill=(43, 45, 66),
                outline=(180, 184, 200), width=2)
    d.ellipse([cx - 6, top + 44, cx + 6, top + 56], fill=(242, 193, 78))
    for px0 in (cx - 76, cx + 22):
        d.rectangle([px0, top + 38, px0 + 54, top + 62], fill=(29, 111, 184),
                    outline=(180, 184, 200), width=2)
        d.line([px0 + 18, top + 38, px0 + 18, top + 62],
               fill=(180, 184, 200), width=2)
        d.line([px0 + 36, top + 38, px0 + 36, top + 62],
               fill=(180, 184, 200), width=2)
    d.line([cx, top + 34, cx, top + 14], fill=INK, width=3)
    d.ellipse([cx - 5, top + 6, cx + 5, top + 16], fill=(193, 18, 31))
    for r in (26, 40):
        d.arc([cx - r, top + 78 - r, cx + r, top + 78 + r], 180, 360,
              fill=(29, 111, 184), width=3)


def tower_icon(d, cx, top):
    # Nuclear cooling tower with steam wisps.
    d.polygon([(cx - 34, top + 14), (cx + 34, top + 14), (cx + 46, top + 96),
               (cx - 46, top + 96)], fill=(200, 204, 210),
              outline=(120, 124, 132))
    d.rectangle([cx - 40, top + 8, cx + 40, top + 16], fill=(120, 124, 132))
    d.line([cx - 30, top + 30, cx + 30, top + 30], fill=(120, 124, 132),
           width=2)
    d.line([cx - 36, top + 58, cx + 36, top + 58], fill=(120, 124, 132),
           width=2)
    for sx, sy in ((-24, top - 2), (6, top - 8), (26, top - 2)):
        d.arc([cx + sx - 8, sy, cx + sx + 8, sy + 18], 180, 360,
              fill=(150, 154, 162), width=3)


def heat_icon(d, cx, top):
    # Blazing sun over a thermometer.
    cy = top + 30
    d.ellipse([cx - 52, cy - 26, cx - 8, cy + 26],
              fill=(244, 169, 0), outline=(232, 93, 4), width=3)
    for k in range(8):
        a = math.radians(k * 45 + 22)
        d.line([cx - 30 + 32 * math.cos(a), cy + 32 * math.sin(a),
                cx - 30 + 44 * math.cos(a), cy + 44 * math.sin(a)],
               fill=(244, 169, 0), width=4)
    d.rounded_rectangle([cx + 22, top + 8, cx + 42, top + 78], radius=9,
                        fill=(255, 255, 255), outline=(60, 62, 70), width=2)
    d.ellipse([cx + 16, top + 66, cx + 48, top + 98], fill=(193, 18, 31))
    d.rectangle([cx + 28, top + 34, cx + 36, top + 78], fill=(193, 18, 31))
    d.text((cx + 56, top + 40), "40°", font=sans_b(22), fill=(193, 18, 31))


ICONS = {"jet": jet_icon, "tanker": tanker_icon, "scales": scales_icon,
         "satellite": satellite_icon, "tower": tower_icon, "heat": heat_icon}


# ------------------------------------------------------------------- cards
def story(d, box, tag, accent, headline, summary, icon, sizes):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=EDGE, width=2)
    d.rectangle([x0, y0, x1, y0 + 7], fill=accent)
    pad = 20
    inner = (x1 - x0) - 2 * pad
    tag_s, head_s, body_s, icon_h = sizes
    d.text((x0 + pad, y0 + 16), tag, font=sans_b(tag_s), fill=accent)
    # Draw the icon once on a transparent tile, then scale it to its
    # slot, so no icon can ever overlap the headline below it.
    tile = Image.new("RGBA", (220, 110), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    ICONS[icon](td, 110, 8)
    tw = int(220 * icon_h / 110)
    tile = tile.resize((tw, icon_h), Image.LANCZOS)
    img.paste(tile, ((x0 + x1) // 2 - tw // 2, y0 + 40), tile)
    hy = y0 + 40 + icon_h + 8
    hl = sans_b(head_s)
    for line in first_lines(d, headline, hl, inner, 2):
        d.text((x0 + pad, hy), line, font=hl, fill=INK)
        hy += head_s + 7
    sm = sans(body_s)
    sy = hy + 4
    for line in first_lines(d, summary, sm, inner, 2):
        d.text((x0 + pad, sy), line, font=sm, fill=BODY)
        sy += body_s + 6


def main():
    global img
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, SIZE, 104], fill=NAVY)
    d.text((SIZE // 2, 16), "THE WORLD IN ONE PICTURE",
           font=serif_b(44), fill=WHITE, anchor="ma")
    d.text((SIZE // 2, 66), "SUNDAY  •  6 DECEMBER 2026",
           font=sans_b(25), fill=GOLD, anchor="ma")

    m, gap = 18, 14
    cw = (SIZE - 2 * m - gap) // 2
    rows = [(118, 250), (382, 230), (626, 196)]
    boxes = []
    for (ry, rh) in rows:
        boxes.append((m, ry, m + cw, ry + rh))
        boxes.append((m + cw + gap, ry, m + 2 * cw + gap, ry + rh))

    lead = (17, 26, 18, 66)
    mid = (16, 24, 17, 58)
    small = (16, 22, 16, 44)

    story(d, boxes[0], "HORMUZ", (193, 18, 31),
          "F-16 DOWN — FRIENDLY FIRE PROBED",
          "U.S. probes whether another American jet shot it down; "
          "the pilot was rescued by a drone boat.",
          "jet", lead)
    story(d, boxes[1], "HORMUZ", (232, 93, 4),
          "FIVE TANKERS ABLAZE IN HORMUZ",
          "Iran's Guards say five tankers exploded and burned for "
          "defying its blockade. Unverified.",
          "tanker", lead)
    story(d, boxes[2], "U.S.", (43, 45, 66),
          "FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD",
          "Nidal Hasan, who killed 13 in 2009, is the first U.S. "
          "servicemember executed since 1961.",
          "scales", mid)
    story(d, boxes[3], "SPACE", (29, 111, 184),
          "CHINA FIRED A WEAPON FROM ORBIT",
          "A U.S. admiral says Beijing's satellite weapon test in "
          "October lifts the veil on space warfare.",
          "satellite", mid)
    story(d, boxes[4], "UKRAINE", (45, 106, 79),
          "ZAPORIZHZHIA BACK ON THE GRID",
          "Europe's largest nuclear plant regains off-site power after "
          "an IAEA-brokered ceasefire lets crews repair its line.",
          "tower", small)
    story(d, boxes[5], "CLIMATE", (232, 93, 4),
          "AUSTRALIA SWELTERS PAST 40°C",
          "The south-east faces high bushfire risk as a heatwave grips "
          "the country, driven by a powerful El Niño.",
          "heat", small)

    # "Also today" band: four more verified briefs.
    d.rectangle([0, 836, SIZE, 998], fill=NAVY_BAND)
    d.text((m, 848), "ALSO ON SUNDAY", font=sans_b(18), fill=GOLD)
    briefs = [
        "TUNNEL FIRE — 26 killed as a truck blaze traps motorists in "
        "a Fujian expressway tunnel in China.",
        "BITCOIN SLIDES — Bitcoin falls below $42,000, the first time "
        "in nearly three years.",
        "GAZA STORM — Gaza braces for a new storm after earlier ones "
        "hit 220,000 Palestinians.",
        "MANGIONE SPEAKS — Luigi Mangione says he is “not a hero” "
        "and apologises for killing the CEO.",
    ]
    bf = sans_b(15)
    cells = [(m, 880), (m + cw + gap, 880), (m, 928), (m + cw + gap, 928)]
    for (bx, by), text in zip(cells, briefs):
        yy = by
        for line in first_lines(d, text, bf, cw, 2):
            d.text((bx, yy), line, font=bf, fill=WHITE)
            yy += 20

    d.text((SIZE // 2, 1006),
           "Sources: CNN • Reuters • AP • AFP • IAEA • Dawn — 6 Dec 2026",
           font=sans(14), fill=BODY, anchor="ma")

    img.save(OUTFILE, format="PNG")
    print("wrote", OUTFILE, os.path.getsize(OUTFILE), "bytes")


if __name__ == "__main__":
    main()
