#!/usr/bin/env python3
"""Render the front page for make.fun's news-image-20261203 bounty.

Draws one 1024x1024 newspaper front page that sums up the world's news of
Thursday 3 December 2026: a lead story, a grid of six stories and three
briefs, every item carrying its source. The copy below is the day's sourced
front page, used verbatim. Rendering is deterministic: fixed fonts, fixed
layout, no timestamps, so two runs write the same bytes to entry.png.
"""

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 44
CW = W - 2 * MARGIN  # content width

PAPER = (247, 243, 234)
INK = (20, 22, 26)
GRAY = (92, 92, 92)
ACCENT = (156, 31, 31)
RULE = (20, 22, 26)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_SEMI = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"

MASTHEAD = "THE WORLD IN A DAY"
DATELINE = "THURSDAY, DECEMBER 3, 2026"

LEAD_KICKER = "LEAD"
LEAD_HEADLINE = "Russian Strikes Kill at Least 24 Across Ukraine"
LEAD_SUB = (
    "A shopping centre was hit in Kyiv, and damage to Germany’s embassy "
    "drew a diplomatic response from Berlin."
)
LEAD_BODY = (
    "A Russian strike hit a shopping centre in the Ukrainian capital on "
    "Thursday morning. At least four people were killed at the centre in "
    "Kyiv’s Obolon district, according to the mayor’s account (Kyiv Mayor "
    "Vitali Klitschko; Reuters/SCMP). The mayor’s figure concerns the "
    "shopping centre alone. In a separate report on the strikes across "
    "Ukraine, Reuters put the death toll nationwide at no fewer than 24 "
    "people. Both the local figure and the national count are minimum "
    "tolls. The German embassy in Kyiv was also damaged in the Russian "
    "strikes, according to the national report. In response to the damage "
    "to its embassy in the Ukrainian capital, Berlin summoned Russia’s "
    "ambassador (Reuters)."
)

GRID = [
    (
        "Nepal Confirms 3,915 Flood Deaths",
        "Nepal’s disaster authority has confirmed the deaths of 3,915 people "
        "initially reported missing after the August floods. The change "
        "raises the overall death toll: the nearly 4,000 people now counted "
        "among the dead were previously on the missing list (AP).",
    ),
    (
        "Iran Reports Tanker Fire Near Hormuz",
        "Iran’s IRGC Navy said a tanker exploded and caught fire after "
        "striking a sea mine while leaving the Strait of Hormuz by a "
        "southern route it called unauthorized. It claimed U.S. military "
        "aircraft protected the tanker (Reuters via Just Security).",
    ),
    (
        "Eisenkot’s Coalition Bid Back on Track",
        "Prime Minister-elect Gadi Eisenkot’s bid to unseat Prime Minister "
        "Benjamin Netanyahu is back on track. Lawmakers allied with "
        "Eisenkot broke with their party leader, who had rejected a "
        "coalition that would depend on Israel’s main Arab factions "
        "(SCMP/Just Security).",
    ),
    (
        "Record El Niño to Persist Into 2027",
        "The UN World Meteorological Organization warned that the strongest "
        "El Niño on record will persist well into next year. Its effects on "
        "temperatures, rainfall and marine ecosystems will last long after "
        "the event itself ends, the organization said (SCMP/WMO).",
    ),
    (
        "November Sets Monthly Global Temperature Record",
        "Preliminary data from Copernicus put the average global temperature "
        "for November at about 2.05°C above pre-industrial levels. That "
        "figure, which measures the global average over the course of the "
        "month, marks a monthly record in the preliminary data "
        "(World Morning News).",
    ),
    (
        "Britain Plans Public Sector Ransomware Payment Ban",
        "The U.K. government plans to ban public bodies from paying ransoms "
        "to hackers. The proposed ban would cover schools, hospitals and "
        "councils as well as other public institutions facing payment "
        "demands after a ransomware attack (Japan Times / World Morning "
        "News).",
    ),
]

BRIEFS_LABEL = "BOTTOM BRIEFS"
BRIEFS = [
    "Senators questioned Nvidia CEO Jensen Huang about AI chip sales to "
    "China at his first public U.S. Senate Banking Committee hearing "
    "(Reuters).",
    "The Saudi-led coalition said debris from an intercepted Houthi "
    "missile hit an office tower in Riyadh, injuring four people "
    "(Al Jazeera).",
    "India’s Rajya Sabha voted 177 to 65 to pass bills expanding the "
    "legislature and redrawing the electoral map (World Morning News).",
]

SOURCES = (
    "Sources: Kyiv Mayor Vitali Klitschko; Reuters/SCMP; Reuters; AP; "
    "Reuters via Just Security; SCMP/Just Security; SCMP/WMO; "
    "World Morning News; Japan Times / World Morning News; Al Jazeera."
)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, fnt, line_height, fill=INK):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def centered(draw, text, y, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)
    return y


def tracked_centered(draw, text, y, fnt, tracking, fill=INK):
    """Draw text centered with extra space between characters."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (W - total) / 2
    for ch, wch in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += wch + tracking
    return y


def rule(draw, y, weight=2):
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=weight)
    return y


def lead_body_lines(draw, fnt, cap_lines, cap_width):
    """Wrap LEAD_BODY so the first cap_lines lines leave room for a drop cap."""
    words = LEAD_BODY[1:].split()
    lines = []
    current = ""
    for word in words:
        limit = CW - cap_width if len(lines) < cap_lines else CW
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= limit:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- Masthead -------------------------------------------------------
    y = 26
    rule(draw, y, 3)
    rule(draw, y + 6, 1)
    centered(draw, MASTHEAD, 42, font(SERIF_BLACK, 56))
    rule(draw, 112, 1)
    tracked_centered(draw, DATELINE, 120, font(SANS_SEMI, 19), 3)
    rule(draw, 146, 3)

    # --- Lead story -----------------------------------------------------
    y = 160
    draw.text((MARGIN, y), LEAD_KICKER, font=font(SANS_BOLD, 15), fill=ACCENT)
    y = 184
    lead_head_font = font(SERIF_BLACK, 43)
    lines = wrap(draw, LEAD_HEADLINE, lead_head_font, CW)
    y = draw_lines(draw, lines, MARGIN, y, lead_head_font, 49)
    y += 4
    sub_font = font(SERIF, 20)
    lines = wrap(draw, LEAD_SUB, sub_font, CW)
    y = draw_lines(draw, lines, MARGIN, y, sub_font, 27, fill=(52, 52, 52))
    y += 9
    # Body with a drop cap: the first letter stands three lines tall.
    body_font = font(SERIF, 17)
    cap_font = font(SERIF_BLACK, 62)
    cap_w = int(draw.textlength(LEAD_BODY[0], font=cap_font)) + 12
    draw.text((MARGIN, y - 6), LEAD_BODY[0], font=cap_font, fill=INK)
    lines = lead_body_lines(draw, body_font, 3, cap_w)
    for i, line in enumerate(lines):
        lx = MARGIN + cap_w if i < 3 else MARGIN
        draw.text((lx, y), line, font=body_font, fill=INK)
        y += 23
    y += 10
    rule(draw, y, 1)
    lead_bottom = y

    # --- Grid of six ----------------------------------------------------
    y += 14
    col_gap = 28
    col_w = (CW - col_gap) // 2
    row_h = 110
    head_font = font(SERIF_BOLD, 19)
    cell_body_font = font(SANS, 13)
    for i, (headline, body) in enumerate(GRID):
        cx = MARGIN + (i % 2) * (col_w + col_gap)
        cy = y + (i // 2) * row_h
        if i % 2 == 1:
            draw.line([(cx - col_gap // 2, cy + 2),
                       (cx - col_gap // 2, cy + row_h - 12)],
                      fill=(196, 190, 176), width=1)
        hlines = wrap(draw, headline, head_font, col_w)
        yy = draw_lines(draw, hlines, cx, cy, head_font, 22)
        yy += 2
        blines = wrap(draw, body, cell_body_font, col_w)[:4]
        draw_lines(draw, blines, cx, yy, cell_body_font, 16,
                   fill=(44, 44, 44))
    y += 3 * row_h
    grid_bottom = y

    # --- Briefs band ----------------------------------------------------
    band_y = grid_bottom + 8
    band_h = 104
    draw.rectangle([MARGIN, band_y, W - MARGIN, band_y + band_h], fill=INK)
    draw.text((MARGIN + 16, band_y + 9), BRIEFS_LABEL,
              font=font(SANS_BOLD, 13), fill=(247, 243, 234))
    brief_font = font(SANS, 12)
    bw = (CW - 32 - 2 * 18) // 3
    for i, brief in enumerate(BRIEFS):
        bx = MARGIN + 16 + i * (bw + 18)
        blines = wrap(draw, brief, brief_font, bw)[:5]
        draw_lines(draw, blines, bx, band_y + 31, brief_font, 16,
                   fill=(238, 235, 228))
    y = band_y + band_h + 10

    # --- Sources footer ---------------------------------------------------
    src_font = font(SERIF, 11)
    lines = wrap(draw, SOURCES, src_font, CW)
    draw_lines(draw, lines, MARGIN, y, src_font, 15, fill=GRAY)

    assert lead_bottom < H and y + 30 <= H, "layout overflow"
    return img


def main():
    img = render()
    img.save("entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
