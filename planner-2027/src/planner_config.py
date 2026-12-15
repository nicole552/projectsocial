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
# PALETTES
# The build code only uses ROLE names (primary, deep, cool ...). Each palette
# below fills those roles with hex values, so switching the whole planner's
# look is one line: ACTIVE_PALETTE.
#
# Roles:
#   primary    week header, main buttons, Waiting on border  (white text on it)
#   deep       month header, Top 3, strong labels            (white text on it)
#   cool       day headers, Work header                      (ink text on it)
#   highlight  Waiting on panel, "Week" tab, light buttons   (ink text on it)
#   blush      weekend headers, soft accents                 (ink text on it)
#   mint, lavender, accent, accent2   extra colour for day headers and decoration
#   ink        all small text and lines
#   paper      page background
# ---------------------------------------------------------------------------
PALETTES = {
    # Project Social brand (brand guidelines V3). Core: terracotta, cream,
    # charcoal. Supporting: warm blush, sage. Light tints (marked "tint") are
    # mixed from those brand colours for writing panels; no new hues added.
    "project_social": {
        "status": "Project Social brand colours (terracotta, charcoal, cream, blush, sage)",
        "primary":   "#C4622D",  # Terracotta
        "deep":      "#2D2926",  # Charcoal
        "cool":      "#C3D4C5",  # Sage, light tint
        "highlight": "#E8A87C",  # Warm Blush
        "blush":     "#F2D6C2",  # Warm Blush, light tint
        "mint":      "#D6E2D7",  # Sage, lighter tint
        "lavender":  "#EFE3D8",  # Cream / blush tint
        "accent":    "#C4622D",  # Terracotta
        "accent2":   "#E8A87C",  # Warm Blush
        "teal":      "#7A9E7E",  # Sage
        "corn":      "#F4E9DC",  # Cream, deeper tint
        "ink":       "#2D2926",  # Charcoal
        "paper":     "#FAF6F0",  # Cream
        "white":     "#FFFFFF",
        "day_headers": ["cool", "cool", "cool", "cool", "cool", "blush", "blush"],
    },
    # Second supplied swatch (15 Dec 2026):
    # colourpallete/Color Palette for Graphic Designers, Brand Identity, Logo Design, Art & Other Creative Pursuits.png
    "retro_sorbet": {
        "status": "Provisional: supplied 12-colour swatch (retro sorbet)",
        "primary":   "#EF6545",  # Canned Tomato
        "deep":      "#037F71",  # Bali Pool
        "cool":      "#AECFD0",  # Dip at Twilight
        "highlight": "#FFD094",  # Beach Umbrella
        "blush":     "#FCC4C0",  # Shortcake
        "mint":      "#DDF2B8",  # Mint No Chip
        "lavender":  "#F9D4F8",  # Baby Lavender
        "accent":    "#EA5E86",  # Baby Shower
        "accent2":   "#F49625",  # Iced Tang
        "teal":      "#57B1A8",  # Bahamas Beach
        "corn":      "#F7E9B2",  # Buttered Corn
        "ink":       "#422F0E",  # Valentine Chocolate
        "paper":     "#FCF7F1",  # swatch background
        "white":     "#FFFFFF",
        "day_headers": ["cool", "cool", "cool", "cool", "cool", "blush", "blush"],
    },
    # First supplied swatch: colourpallete/download (1).png
    # Ink/paper are Project Social charcoal and cream.
    "fruit": {
        "status": "Provisional: supplied fruit swatch + Project Social charcoal/cream",
        "primary":   "#DB1374",  # cherry
        "deep":      "#991E5A",  # raspberry
        "cool":      "#B9C9E7",  # blueberry
        "highlight": "#DBE586",  # limeade
        "blush":     "#EFC0DA",  # strawberry
        "mint":      "#DBE586",  # limeade
        "lavender":  "#EFC0DA",  # strawberry
        "accent":    "#DB1374",  # cherry
        "accent2":   "#DBE586",  # limeade
        "teal":      "#B9C9E7",  # blueberry
        "corn":      "#DBE586",  # limeade
        "ink":       "#2D2926",  # Project Social charcoal
        "paper":     "#FAF6F0",  # Project Social cream
        "white":     "#FFFFFF",
        "day_headers": ["cool", "cool", "cool", "cool", "cool", "blush", "blush"],
    },
}

ACTIVE_PALETTE = "project_social"   # or "retro_sorbet" / "fruit"

_pal = PALETTES[ACTIVE_PALETTE]
PALETTE_STATUS = _pal["status"]
DAY_HEADER_ROLES = _pal["day_headers"]
COLOURS = {k: v for k, v in _pal.items() if isinstance(v, str) and v.startswith("#")}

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
# LAYOUT
#   "columns": seven tall day columns, wide Waiting on strip, editorial headers
#   "boxes":   2 x 4 day boxes with Waiting on in a right-hand panel
# Set PLANNER_LAYOUT=boxes in the terminal to build the other one without
# editing this file.
# ---------------------------------------------------------------------------
import os
WEEK_LAYOUT = os.environ.get("PLANNER_LAYOUT", "columns")
OUTPUT_NAME = f"planner-2027-prototype-{WEEK_LAYOUT}.pdf"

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
