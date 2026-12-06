"""Renderer for news-image-20261206: one front-page image of 6 Dec 2026.

Reads headlines.json in this directory and writes entry.png (1024x1024).
PIL only; main.py (the entrypoint) stays stdlib-only and just copies entry.png.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (28, 28, 28)
NAVY = (22, 35, 63)
NAVY_LIGHT = (207, 214, 228)
RED = (185, 28, 28)
RED_DARK = (138, 31, 31)
AMBER = (217, 164, 65)
GRAY = (91, 91, 91)
CARD = (255, 253, 247)
BORDER = (216, 210, 192)
GREEN = (30, 107, 58)
BLUE = (31, 78, 121)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to max_w pixels; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def truncate(draw, text, fnt, max_w):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def kicker_color(kicker):
    if kicker == "MARKETS":
        return GREEN
    if "CHESS" in kicker:
        return BLUE
    return RED_DARK


def main():
    with open(os.path.join(HERE, "headlines.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 98], fill=NAVY)
    f_title = font(FONT_BOLD, 50)
    d.text((25, 14), data["title"], font=f_title, fill=(255, 255, 255))
    f_sub = font(FONT_REG, 20)
    d.text((25, 66), data["date"], font=f_sub, fill=NAVY_LIGHT)
    f_count = font(FONT_BOLD, 24)
    cnt = f"{len(data['stories']) + 1} STORIES"
    d.text((W - 25 - d.textlength(cnt, font=f_count), 16), cnt, font=f_count, fill=AMBER)
    f_wib = font(FONT_REG, 13)
    wib = "ALL TIMES WIB"
    d.text((W - 25 - d.textlength(wib, font=f_wib), 50), wib, font=f_wib, fill=NAVY_LIGHT)
    d.rectangle([0, 98, W, 102], fill=RED)

    # ---- Lead card ------------------------------------------------------
    lead = data["lead"]
    d.rectangle([25, 106, W - 25, 296], fill=CARD, outline=BORDER, width=1)
    d.rectangle([25, 106, 33, 296], fill=RED)
    f_lead_kick = font(FONT_BOLD, 15)
    d.text((48, 118), lead["kicker"], font=f_lead_kick, fill=RED)
    # alleged tag, top right
    f_tag = font(FONT_BOLD, 13)
    tag = lead["tag"]
    tw = d.textlength(tag, font=f_tag)
    tx = W - 25 - 12 - tw - 16
    d.rectangle([tx, 116, W - 25 - 12, 116 + 22], outline=RED, width=2)
    d.text((tx + 8, 120), tag, font=f_tag, fill=RED)
    f_lead_head = font(FONT_BOLD, 44)
    d.text((48, 142), lead["headline"], font=f_lead_head, fill=INK)
    f_deck = font(FONT_REG, 22)
    for i, line in enumerate(wrap(d, lead["deck"], f_deck, W - 50 - 48 - 20)):
        d.text((48, 194 + i * 27), line, font=f_deck, fill=INK)
    f_fact = font(FONT_REG, 16)
    facts = "   ·   ".join([lead["fact1"], lead["fact2"], lead["fact3"]])
    d.text((48, 262), facts, font=f_fact, fill=GRAY)

    # ---- Grid: 4 cols x 8 rows -----------------------------------------
    stories = data["stories"]
    assert len(stories) == 32, f"expected 32 stories, got {len(stories)}"
    gx, gy = 25, 306
    cw, ch, gap = 236, 78, 10
    f_kick = font(FONT_BOLD, 11)
    f_head = font(FONT_BOLD, 16)
    f_fact_small = font(FONT_REG, 13)
    for i, s in enumerate(stories):
        col, row = i % 4, i // 4
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        d.rectangle([x, y, x + cw, y + ch], fill=CARD, outline=BORDER, width=1)
        d.text((x + 8, y + 5), s["kicker"], font=f_kick, fill=kicker_color(s["kicker"]))
        lines = wrap(d, s["headline"], f_head, cw - 16)
        lines = lines[:2]
        for j, line in enumerate(lines):
            d.text((x + 8, y + 21 + j * 19), line, font=f_head, fill=INK)
        fact = truncate(d, s["fact"], f_fact_small, cw - 16)
        d.text((x + 8, y + ch - 20), fact, font=f_fact_small, fill=GRAY)

    # ---- Footer ---------------------------------------------------------
    f_foot = font(FONT_REG, 12)
    foot = "Sources in SOURCES.md  ·  All times WIB  ·  make.fun/bounty/news-image-20261206"
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 1006), foot, font=f_foot, fill=GRAY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
