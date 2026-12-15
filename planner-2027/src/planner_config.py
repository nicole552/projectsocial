"""All the settings you are likely to change live here.

Change a colour, font, name or link in this file, then rebuild with:
    python3 src/build_planner.py
"""
import datetime as dt

# ---------------------------------------------------------------------------
# PAGE
# iPad Air (5th gen) landscape is 1180 x 820 points, so the PDF uses the same
# size. At "fit to screen" one PDF point is roughly one screen point.
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H = 1180, 820

# ---------------------------------------------------------------------------
# PALETTE  (PROVISIONAL)
# The five fruit colours come from the supplied swatch:
#   digitalplannerdesign/colourpallete/download (1).png
# Ink and paper borrow Project Social's charcoal and cream so dark pen sits
# well on the page. Project Social's terracotta is not used on purpose: it
# clashes with the supplied pinks. Swap any hex here to rebrand the planner.
# ---------------------------------------------------------------------------
PALETTE_STATUS = "Provisional: supplied fruit swatch + Project Social charcoal/cream"

COLOURS = {
    "cherry":     "#DB1374",  # supplied. Week header, key buttons, Waiting on border
    "blueberry":  "#B9C9E7",  # supplied. Day headers, Work header, brain dump
    "limeade":    "#DBE586",  # supplied. Waiting on panel, highlights
    "strawberry": "#EFC0DA",  # supplied. Weekend headers, soft accents
    "raspberry":  "#991E5A",  # supplied. Month header, priorities, strong labels
    "ink":        "#2D2926",  # Project Social charcoal. All small text
    "paper":      "#FAF6F0",  # Project Social cream. Page background
    "white":      "#FFFFFF",
}

# How much of each colour to keep when making soft writing-panel tints
# (0 = white, 1 = full colour). Low numbers keep handwriting easy to read.
TINT_PANEL = 0.22
TINT_LINES = 0.55

# ---------------------------------------------------------------------------
# TYPE  (Project Social's web fonts, both SIL Open Font Licence)
# Files are downloaded into ../fonts by src/fetch_fonts.py
# ---------------------------------------------------------------------------
FONTS = {
    "display":        "CormorantGaramond-Bold",          # big dates, page titles
    "display_semi":   "CormorantGaramond-SemiBold",
    "display_italic": "CormorantGaramond-MediumItalic",  # prompts and sticker text
    "body":           "Poppins-Regular",
    "body_light":     "Poppins-Light",
    "label":          "Poppins-SemiBold",                # small caps labels
    "label_bold":     "Poppins-Bold",
}

# ---------------------------------------------------------------------------
# DATES  (Australia/Melbourne, Monday-start weeks, Australian display)
# ---------------------------------------------------------------------------
TIMEZONE = "Australia/Melbourne"
YEAR = 2027
SAMPLE_MONTH = 1
SAMPLE_WEEK_START = dt.date(2027, 1, 4)  # Monday

# Shown in the month grid. Victorian public holidays in January 2027.
KEY_DATES = {
    dt.date(2027, 1, 1): "New Year's Day",
    dt.date(2027, 1, 26): "Australia Day",
}

OWNER_NAME = "Nicole"

# ---------------------------------------------------------------------------
# APPLE CALENDAR HANDOFF
# Each "+ Calendar" button opens this URL with the day's ISO date as text.
# The Shortcut name must match the iPad Shortcut exactly.
# ---------------------------------------------------------------------------
SHORTCUT_NAME = "Planner Add Event"


def calendar_url(day: dt.date) -> str:
    from urllib.parse import quote
    return (
        "shortcuts://run-shortcut?name=" + quote(SHORTCUT_NAME, safe="")
        + "&input=text&text=" + quote(day.isoformat(), safe="")
    )


# ---------------------------------------------------------------------------
# LIFE HQ
# No verified Life HQ address was supplied, so no button is drawn.
# To add one, paste the exact https:// address of the Life HQ view you want
# (for example your follow-ups list) between the quotes and rebuild.
# Never put a password, token or private key in this link.
# ---------------------------------------------------------------------------
LIFE_HQ_URL = None          # e.g. "https://your-life-hq-domain/follow-ups"
LIFE_HQ_LABEL = "Open Life HQ"
