"""Build the 2027 Goodnotes planner prototype (cover, January, week of 4 Jan, Work).

    python3 src/build_planner.py            # writes output/planner-2027-prototype.pdf

Settings (colours, fonts, Shortcut name, Life HQ link) are in planner_config.py.
Drawing happens with ReportLab. Links are added afterwards with pypdf as
explicit page destinations, which Goodnotes handles more reliably than
named destinations. A JSON link map is written next to the PDF so
verify_planner.py can check every tap target.
"""
import calendar
import datetime as dt
import io
import json
import math
import pathlib
import sys

from reportlab.lib.colors import HexColor, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (ArrayObject, DictionaryObject, FloatObject, NameObject, NumberObject,
                           TextStringObject)

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import planner_config as cfg  # noqa: E402
from fetch_fonts import ensure_fonts  # noqa: E402

W, H = cfg.PAGE_W, cfg.PAGE_H
C = {k: HexColor(v) for k, v in cfg.COLOURS.items()}
F = cfg.FONTS

PAGES = ["cover", "january", "week", "work"]
PAGE_INDEX = {name: i for i, name in enumerate(PAGES)}
PAGE_TITLES = {
    "cover": "2027 cover",
    "january": "January 2027",
    "week": "Week of 4 to 10 January 2027",
    "work": "Work",
}

LINKS = []  # filled while drawing: page, rect (PDF coords), kind, target, label


# ---------------------------------------------------------------------------
# small helpers (all positions are measured from the TOP-LEFT of the page)
# ---------------------------------------------------------------------------
def tint(name, t):
    base = C[name]
    return Color(1 - (1 - base.red) * t, 1 - (1 - base.green) * t, 1 - (1 - base.blue) * t)


def shade(name, t):
    base = C[name]
    return Color(base.red * t, base.green * t, base.blue * t)


def fy(y, h=0):
    """Convert a top-left y (and height) to a ReportLab bottom-left y."""
    return H - y - h


class Page:
    def __init__(self, c, name):
        self.c = c
        self.name = name
        self.index = PAGE_INDEX[name]

    # shapes -------------------------------------------------------------
    def rect(self, x, y, w, h, fill=None, stroke=None, lw=1, r=0, alpha=1):
        c = self.c
        c.saveState()
        if fill is not None:
            c.setFillColor(fill)
            c.setFillAlpha(alpha)
        if stroke is not None:
            c.setStrokeColor(stroke)
            c.setLineWidth(lw)
        if r:
            c.roundRect(x, fy(y, h), w, h, r, stroke=int(stroke is not None), fill=int(fill is not None))
        else:
            c.rect(x, fy(y, h), w, h, stroke=int(stroke is not None), fill=int(fill is not None))
        c.restoreState()

    def circle(self, cx, cy, r, fill, alpha=1):
        c = self.c
        c.saveState()
        c.setFillColor(fill)
        c.setFillAlpha(alpha)
        c.circle(cx, fy(cy), r, stroke=0, fill=1)
        c.restoreState()

    def line(self, x1, y1, x2, y2, colour, lw=0.8, dash=None):
        c = self.c
        c.saveState()
        c.setStrokeColor(colour)
        c.setLineWidth(lw)
        if dash:
            c.setDash(*dash)
        c.line(x1, fy(y1), x2, fy(y2))
        c.restoreState()

    def text(self, x, y, s, font, size, colour, align="left", tracking=0):
        """y is the baseline, measured from the top."""
        c = self.c
        c.saveState()
        c.setFillColor(colour)
        if tracking:
            t = c.beginText()
            t.setFont(F[font], size)
            t.setCharSpace(tracking)
            width = pdfmetrics.stringWidth(s, F[font], size) + tracking * (len(s) - 1)
            x0 = {"left": x, "centre": x - width / 2, "right": x - width}[align]
            t.setTextOrigin(x0, fy(y))
            t.textOut(s)
            c.drawText(t)
        else:
            c.setFont(F[font], size)
            {"left": c.drawString, "centre": c.drawCentredString, "right": c.drawRightString}[align](x, fy(y), s)
        c.restoreState()

    @staticmethod
    def width(s, font, size, tracking=0):
        return pdfmetrics.stringWidth(s, F[font], size) + tracking * max(len(s) - 1, 0)

    # decoration ---------------------------------------------------------
    def star(self, cx, cy, r, fill, points=5, inner=0.45, rot=-90, alpha=1):
        c = self.c
        c.saveState()
        c.setFillColor(fill)
        c.setFillAlpha(alpha)
        p = c.beginPath()
        for i in range(points * 2):
            rad = r if i % 2 == 0 else r * inner
            a = math.radians(rot + i * 180 / points)
            px, py = cx + rad * math.cos(a), fy(cy) - rad * math.sin(a)
            (p.moveTo if i == 0 else p.lineTo)(px, py)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        c.restoreState()

    def sparkle(self, cx, cy, r, fill, alpha=1):
        self.star(cx, cy, r, fill, points=4, inner=0.28, rot=-90, alpha=alpha)

    def washi(self, cx, cy, w, h, angle, base, stripe="white", pattern="stripes"):
        """An original washi-tape strip with torn zigzag ends."""
        c = self.c
        c.saveState()
        c.translate(cx, fy(cy))
        c.rotate(angle)
        p = c.beginPath()
        teeth = 5
        hw, hh = w / 2, h / 2
        p.moveTo(-hw, -hh)
        p.lineTo(hw, -hh)
        for i in range(1, teeth * 2 + 1):
            p.lineTo(hw + (3 if i % 2 else 0), -hh + h * i / (teeth * 2))
        p.lineTo(-hw, hh)
        for i in range(1, teeth * 2 + 1):
            p.lineTo(-hw - (3 if i % 2 else 0), hh - h * i / (teeth * 2))
        p.close()
        c.setFillColor(C[base] if isinstance(base, str) else base)
        c.setFillAlpha(0.92)
        c.drawPath(p, stroke=0, fill=1)
        c.clipPath(p, stroke=0, fill=0)
        c.setFillColor(C[stripe] if isinstance(stripe, str) else stripe)
        c.setStrokeColor(C[stripe] if isinstance(stripe, str) else stripe)
        if pattern == "stripes":
            c.setLineWidth(h * 0.16)
            c.setStrokeAlpha(0.55)
            x = -hw - h
            while x < hw + h:
                c.line(x, -hh - 2, x + h, hh + 2)
                x += h * 0.55
        elif pattern == "dots":
            c.setFillAlpha(0.75)
            for row in range(-1, 2):
                xx = -hw + (6 if row % 2 else 0)
                while xx < hw:
                    c.circle(xx, row * h * 0.3, h * 0.09, stroke=0, fill=1)
                    xx += 12
        elif pattern == "check":
            c.setFillAlpha(0.35)
            s = h / 3
            yy = -hh
            row = 0
            while yy < hh:
                xx = -hw + (s if row % 2 else 0)
                while xx < hw:
                    c.rect(xx, yy, s, s, stroke=0, fill=1)
                    xx += 2 * s
                yy += s
                row += 1
        c.restoreState()

    def sticker(self, x, y, label, fill, ink, size=15, font="display_italic", pad=12, angle=0):
        """Flat label tab: small caps on a solid colour with a thin paper edge."""
        c = self.c
        label = label.upper()
        size, font, track = 10.5, "label_bold", 2.2
        w = self.width(label, font, size, track) + pad * 2
        h = 26
        self.rect(x - 2, y - 2, w + 4, h + 4, fill=C["paper"], r=7)
        self.rect(x, y, w, h, fill=fill, r=6)
        self.text(x + pad, y + h / 2 + 3.8, label, font, size, ink, tracking=track)
        return w, h

    def ruled(self, x, y, w, h, gap, colour, first=None, lw=0.6):
        yy = y + (first if first is not None else gap)
        while yy < y + h - 4:
            self.line(x, yy, x + w, yy, colour, lw)
            yy += gap

    def dots(self, x, y, w, h, gap, colour, r=0.9):
        c = self.c
        c.saveState()
        c.setFillColor(colour)
        yy = y + gap
        while yy < y + h - 4:
            xx = x + gap
            while xx < x + w - 4:
                c.circle(xx, fy(yy), r, stroke=0, fill=1)
                xx += gap
            yy += gap
        c.restoreState()

    # interactive --------------------------------------------------------
    def add_link(self, x, y, w, h, kind, target, label):
        LINKS.append({
            "page": self.index,
            "page_name": self.name,
            "rect": [round(x, 2), round(fy(y, h), 2), round(x + w, 2), round(fy(y), 2)],
            "kind": kind,
            "target": target,
            "label": label,
        })

    def button(self, x, y, w, h, label, fill, ink, kind, target, size=13, font="label", icon=None):
        """Visible pill button. The tap area is exactly the visible pill."""
        r = min(8, min(w, h) / 2)
        self.rect(x, y, w, h, fill=fill, r=r)
        self.text(x + w / 2, y + h / 2 + size * 0.36, label, font, size, ink, align="centre", tracking=0.4)
        self.add_link(x, y, w, h, kind, target, label)

    def tabs(self):
        """Right-edge tabs. Only pages that exist get a tab, and every tab works."""
        items = [("cover", "2027", "primary", "white"),
                 ("january", "JAN", "deep", "white"),
                 ("week", "WEEK", "highlight", "ink"),
                 ("work", "WORK", "cool", "ink")]
        y = 130
        for name, label, col, ink in items:
            active = name == self.name
            x = 1116 if active else 1126
            h = 96
            self.rect(x, y, W - x + 20, h, fill=C["white"], r=6)  # die-cut edge
            self.rect(x + 3, y + 3, W - x + 20, h - 6, fill=C[col], r=10)
            c = self.c
            c.saveState()
            c.translate(x + (W - x) / 2 + 1.5, fy(y + h / 2))
            c.rotate(90)
            c.setFillColor(C[ink])
            c.setFont(F["label_bold"], 13)
            c.drawCentredString(0, -4.5, label)
            c.restoreState()
            self.add_link(x, y, W - x, h, "goto", name, f"Tab: {label}")
            y += h + 14


# ---------------------------------------------------------------------------
# page builders
# ---------------------------------------------------------------------------
def background(p, colour=None):
    p.rect(0, 0, W, H, fill=colour or C["paper"])


LAYOUT = cfg.WEEK_LAYOUT


def header_band(p, colour, eyebrow, title, ink, sub=None):
    if LAYOUT == "columns":
        # editorial header: no band, big serif title, terracotta eyebrow, fine rule
        p.text(32, 46, eyebrow, "label_bold", 11, C["primary"], tracking=3)
        p.text(30, 92, title, "display", 44, C["ink"])
        if sub:
            tw = p.width(title, "display", 44)
            p.text(30 + tw + 14, 91, sub, "display_italic", 22, C["primary"])
        p.line(30, 108, 1100, 108, C["ink"], 1.2)
        p.line(30, 112, 1100, 112, C["primary"], 0.6)
        return
    p.rect(30, 22, 1070, 82, fill=colour, r=10)
    p.text(56, 50, eyebrow, "label", 11, ink, tracking=2.6)
    p.text(54, 88, title, "display", 36, ink)
    if sub:
        tw = p.width(title, "display", 36)
        p.text(54 + tw + 16, 87, sub, "display_italic", 19, ink)


def build_cover(c):
    p = Page(c, "cover")
    background(p)
    # left colour panel with a retro stacked-arch motif
    pw = 430
    p.rect(0, 0, pw, H, fill=C["deep"])
    c.saveState()
    path = c.beginPath()
    path.rect(0, 0, pw, H)
    c.clipPath(path, stroke=0, fill=0)
    acx, acy = pw / 2, H - 40
    for rad, col in [(250, "primary"), (205, "highlight"), (160, "blush"), (115, "cool"), (70, "paper")]:
        c.setFillColor(C[col])
        c.circle(acx, H - acy, rad, stroke=0, fill=1)
    c.restoreState()
    p.rect(0, H - 40, pw, 40, fill=C["deep"])
    p.text(48, 92, "MY PLANNER", "label", 12, C["highlight"], tracking=5)
    p.text(46, 190, str(cfg.YEAR), "display", 120, C["paper"])
    p.line(48, 230, 160, 230, C["highlight"], 2)
    p.text(48, 266, f"{cfg.OWNER_NAME}'s year,", "display_italic", 24, C["paper"])
    p.text(48, 294, "one week at a time", "display_italic", 24, C["paper"])
    p.sparkle(380, 70, 11, C["highlight"])

    # right side: contents-style entry points
    rx = pw + 70
    p.text(rx, 150, "START HERE", "label_bold", 11, C["primary"], tracking=3)
    p.text(rx, 205, "Plan the week.", "display", 40, C["ink"])
    p.text(rx, 250, "Chase the follow-ups.", "display", 40, C["ink"])
    p.text(rx, 295, "Enjoy the rest.", "display_italic", 40, C["deep"])
    p.line(rx, 336, 1060, 336, tint("ink", 0.2), 0.8)
    items = [("January 2027", "Month overview and key dates", "january", "primary", "white"),
             ("Week of 4 to 10 January", "Days, Top 3, Waiting on, brain dump", "week", "highlight", "ink"),
             ("Work", "Projects, next actions and who to chase", "work", "cool", "ink")]
    y = 362
    for title, sub, target, col, ink in items:
        p.rect(rx, y, 560, 84, fill=tint(col, 0.18), r=10)
        p.rect(rx, y, 8, 84, fill=C[col], r=3)
        p.text(rx + 28, y + 38, title, "display", 26, C["ink"])
        p.text(rx + 28, y + 62, sub, "body", 11.5, C["ink"])
        p.button(rx + 560 - 128, y + 22, 108, 40, "Open  \u203a", C[col], C[ink], "goto", target, size=13)
        y += 100
    p.washi(rx + 540, 352, 84, 20, 8, "blush", "primary", "stripes")
    p.text(rx, 806, "Prototype  |  " + cfg.PALETTE_STATUS, "body", 9, tint("ink", 0.55), tracking=0.3)
    p.tabs()


def build_january(c):
    p = Page(c, "january")
    background(p)
    header_band(p, C["deep"], "MONTH 01  |  2027", "January", C["white"], sub="a fresh start")
    p.washi(980, 22, 96, 20, 4, "highlight", "primary", "stripes")
    p.button(930, 40, 150, 46, "Week 1  ›", C["highlight"], C["ink"], "goto", "week", size=14)

    # grid
    gx, gy = 30, 122
    wk_w = 72
    col_w = (800 - gx - wk_w) / 7
    head_h = 30
    cal = calendar.Calendar(firstweekday=0)
    weeks = cal.monthdatescalendar(cfg.YEAR, cfg.SAMPLE_MONTH)
    row_h = (800 - gy - head_h - 8) / len(weeks)
    names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    for i, n in enumerate(names):
        x = gx + wk_w + i * col_w
        colr = "blush" if i >= 5 else "cool"
        p.rect(x + 2, gy, col_w - 4, head_h, fill=C[colr], r=8)
        p.text(x + col_w / 2, gy + 20, n, "label_bold", 11, C["ink"], align="centre", tracking=1.6)
    for r_i, week in enumerate(weeks):
        y = gy + head_h + 8 + r_i * row_h
        iso_week = week[0].isocalendar()[1]
        is_sample = week[0] == cfg.SAMPLE_WEEK_START
        if is_sample:
            p.button(gx + 4, y + 8, wk_w - 14, row_h - 16, "", C["primary"], C["white"], "goto", "week")
            c.saveState()
            c.translate(gx + 4 + (wk_w - 14) / 2, fy(y + row_h / 2))
            c.rotate(90)
            c.setFillColor(C["white"])
            c.setFont(F["label_bold"], 12)
            c.drawCentredString(0, -4, f"WEEK {iso_week}  ›")
            c.restoreState()
        else:
            p.text(gx + 4 + (wk_w - 14) / 2, y + row_h / 2 + 5, f"W{iso_week}", "label", 11,
                   tint("deep", 0.6), align="centre", tracking=1)
        for d_i, day in enumerate(week):
            x = gx + wk_w + d_i * col_w
            in_month = day.month == cfg.SAMPLE_MONTH
            weekend = d_i >= 5
            if in_month:
                fill = tint("blush" if weekend else "cool", 0.2)
                if is_sample:
                    fill = tint("highlight", 0.3)
            else:
                fill = Color(0.94, 0.93, 0.92)
            p.rect(x + 2, y + 2, col_w - 4, row_h - 4, fill=fill, r=8)
            num_col = C["ink"] if in_month else Color(0.62, 0.6, 0.58)
            if is_sample and in_month:
                # dates in a built week are tappable badges that open that week
                bw = 42 if day.day >= 10 else 36
                p.button(x + 6, y + 6, bw, 32, str(day.day), C["primary"], C["white"], "goto", "week",
                         size=15, font="label_bold")
            else:
                p.text(x + 10, y + 24, str(day.day), "display", 20, num_col)
            if day in cfg.KEY_DATES and in_month:
                lbl = cfg.KEY_DATES[day]
                lw = p.width(lbl, "label", 8.5) + 12
                p.rect(x + 8, y + 34, lw, 17, fill=C["primary"], r=8.5)
                p.text(x + 8 + lw / 2, y + 46, lbl, "label", 8.5, C["white"], align="centre")
    # this month panels
    px, pw = 818, 282
    p.rect(px, gy, pw, 338, fill=tint("highlight", 0.32), r=10)
    p.sticker(px + 14, gy - 10, "Key dates", C["highlight"], C["ink"], size=17, angle=-3)
    p.ruled(px + 18, gy + 44, pw - 36, 338 - 50, 32, tint("deep", 0.25))
    p.rect(px, gy + 356, pw, 800 - gy - 356, fill=tint("blush", 0.32), r=10)
    p.sticker(px + 14, gy + 346, "This month I want to...", C["blush"], C["ink"], size=16, angle=2)
    p.ruled(px + 18, gy + 400, pw - 36, 800 - gy - 400, 32, tint("deep", 0.25))
    p.tabs()


def day_cell(p, x, y, w, h, day, colour, ink):
    p.rect(x, y, w, h, fill=tint(colour, cfg.TINT_PANEL + 0.06), r=8)
    p.rect(x, y, w, 44, fill=C[colour], r=8)
    p.rect(x, y + 30, w, 14, fill=C[colour])  # square off the bottom of the header
    p.text(x + 14, y + 31, day.strftime("%a").upper(), "label_bold", 12, ink, tracking=2)
    num = f"{day.day} {day.strftime('%b')}"
    p.text(x + 62, y + 32, num, "display", 24, ink)
    bw, bh = 98, 32
    p.button(x + w - bw - 8, y + 6, bw, bh, "+ Calendar", C["white"], C["deep"], "uri",
             cfg.calendar_url(day), size=11.5, font="label_bold")
    p.ruled(x + 14, y + 44, w - 28, h - 44, 29, tint("ink", 0.16), first=31)


def build_week(c):
    p = Page(c, "week")
    background(p)
    start = cfg.SAMPLE_WEEK_START
    days = [start + dt.timedelta(days=i) for i in range(7)]
    end = days[-1]
    iso_week = start.isocalendar()[1]
    header_band(p, C["deep"], f"WEEK {iso_week}  |  JANUARY 2027",
                f"{start.day} to {end.day} January", C["white"], sub=str(cfg.YEAR))
    p.button(796, 40, 136, 46, "‹  January", C["white"], C["deep"], "goto", "january", size=14)
    p.button(944, 40, 136, 46, "Work  ›", C["highlight"], C["ink"], "goto", "work", size=14)

    top = 122
    bottom = 800
    gap = 14
    col_w = 342
    row_h = (bottom - top - 3 * gap) / 4
    xs = [30, 30 + col_w + gap]
    colours = cfg.DAY_HEADER_ROLES
    slots = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3)]  # Mon-Thu left, Fri-Sun right
    for day, (col, row), colr in zip(days, slots, colours):
        day_cell(p, xs[col], top + row * (row_h + gap), col_w, row_h, day, colr, C["ink"])

    # priorities block (top right of the days)
    x, y = xs[1], top
    p.rect(x, y, col_w, row_h, fill=tint("deep", 0.12), r=8)
    p.rect(x, y, col_w, 44, fill=C["deep"], r=8)
    p.rect(x, y + 30, col_w, 14, fill=C["deep"])
    p.text(x + 14, y + 29, "TOP 3 THIS WEEK", "label_bold", 12, C["white"], tracking=2)
    for i in range(3):
        ly = y + 44 + 14 + i * 34
        p.circle(x + 26, ly + 10, 11, C["primary"])
        p.text(x + 26, ly + 15, str(i + 1), "label_bold", 12, C["white"], align="centre")
        p.line(x + 46, ly + 22, x + col_w - 16, ly + 22, tint("deep", 0.45), 0.8)

    # WAITING ON (made to stand out)
    wx, wy, ww, wh = 742, top, 358, 418
    p.rect(wx, wy, ww, wh, fill=C["primary"], r=10)
    p.rect(wx + 3, wy + 3, ww - 6, wh - 6, fill=tint("highlight", 0.5), r=8)
    p.washi(wx + ww - 46, wy + 2, 84, 20, 6, "blush", "primary", "stripes")
    p.sticker(wx + 16, wy + 16, "Waiting on", C["primary"], C["white"], size=22, angle=-2)
    p.text(wx + 22, wy + 78, "Approvals, replies and deadlines I'm chasing", "body", 10.5, C["ink"])
    hy = wy + 92
    dcol = 104
    p.rect(wx + 14, hy, ww - 28, 26, fill=C["deep"], r=7)
    p.text(wx + 26, hy + 17.5, "WHAT I'M CHASING", "label_bold", 10, C["white"], tracking=1.4)
    p.text(wx + ww - 14 - dcol / 2, hy + 17.5, "FOLLOW-UP DATE", "label_bold", 9, C["white"], align="centre", tracking=0.8)
    split = wx + ww - 14 - dcol
    rows_top = hy + 26
    row_gap = 36
    yy = rows_top + row_gap
    while yy <= wy + wh - 16:
        p.line(wx + 18, yy, wx + ww - 18, yy, tint("deep", 0.5), 0.8)
        p.rect(wx + 20, yy - 15, 10, 10, stroke=tint("deep", 0.7), lw=1.1, r=2)  # tick box
        yy += row_gap
    p.line(split, rows_top + 4, split, wy + wh - 20, tint("deep", 0.5), 0.8, dash=(3, 3))

    # brain dump
    bx, by, bw, bh = 742, top + wh + 16, 358, bottom - (top + wh + 16)
    p.rect(bx, by, bw, bh, fill=tint("cool", 0.3), r=10)
    p.sticker(bx + 14, by - 12, "Brain dump", C["cool"], C["ink"], size=18, angle=2)
    p.text(bx + bw - 16, by + 24, "Get it out of your head. Sort it later.", "display_italic", 13, C["ink"], align="right")
    p.dots(bx + 6, by + 30, bw - 12, bh - 34, 18, tint("cool", 0.95), r=1.0)
    p.tabs()



def build_week_columns(c):
    """Layout B: seven tall day columns across the top, a wide Waiting on strip below."""
    p = Page(c, "week")
    background(p)
    start = cfg.SAMPLE_WEEK_START
    days = [start + dt.timedelta(days=i) for i in range(7)]
    iso_week = start.isocalendar()[1]
    header_band(p, C["deep"], f"WEEK {iso_week}  |  {cfg.YEAR}", "January",
                C["ink"], sub=f"{days[0].day} to {days[-1].day}")
    p.button(812, 44, 130, 42, "\u2039  January", tint("cool", 0.7), C["ink"], "goto", "january", size=13)
    p.button(952, 44, 148, 42, "Work  \u203a", C["primary"], C["white"], "goto", "work", size=13)

    # --- day columns
    top, gap = 128, 8
    col_w = (1070 - 6 * gap) / 7
    col_h = 372
    for i, day in enumerate(days):
        x = 30 + i * (col_w + gap)
        weekend = i >= 5
        acc = "teal" if weekend else "primary"
        p.rect(x, top, col_w, col_h, fill=C["white"], r=6)
        p.rect(x, top, col_w, 5, fill=C[acc], r=2)
        p.text(x + 12, top + 28, day.strftime("%a").upper(), "label_bold", 10.5, C[acc], tracking=2.4)
        p.text(x + col_w - 12, top + 50, str(day.day), "display", 42, C["ink"], align="right")
        p.text(x + 12, top + 50, day.strftime("%b"), "display_italic", 16, C["ink"])
        p.button(x + 8, top + 62, col_w - 16, 30, "+ Calendar", tint("blush" if weekend else "cool", 0.75), C["ink"],
                 "uri", cfg.calendar_url(day), size=11, font="label_bold")
        p.ruled(x + 10, top + 98, col_w - 20, col_h - 98, 27, tint("ink", 0.14), first=27)

    # --- bottom strip
    by = top + col_h + 22
    bh = 800 - by

    # Top 3
    tx, tw = 30, 250
    p.rect(tx, by, tw, bh, fill=tint("cool", 0.45), r=6)
    p.text(tx + 16, by + 30, "TOP 3 THIS WEEK", "label_bold", 10.5, C["ink"], tracking=2.2)
    p.line(tx + 16, by + 40, tx + 60, by + 40, C["primary"], 1.5)
    for i in range(3):
        ly = by + 62 + i * 70
        p.text(tx + 16, ly + 18, str(i + 1), "display", 30, C["primary"])
        p.line(tx + 44, ly + 20, tx + tw - 16, ly + 20, tint("ink", 0.3), 0.8)
        p.line(tx + 44, ly + 46, tx + tw - 16, ly + 46, tint("ink", 0.15), 0.6)

    # Waiting on: the widest, warmest block on the page
    wx, ww = tx + tw + 14, 520
    p.rect(wx, by, ww, bh, fill=C["primary"], r=6)
    p.rect(wx + 3, by + 42, ww - 6, bh - 45, fill=tint("highlight", 0.4), r=4)
    p.text(wx + 18, by + 28, "WAITING ON", "label_bold", 14, C["white"], tracking=3.5)
    p.text(wx + ww - 18, by + 27, "approvals, replies, deadlines", "display_italic", 15, C["white"], align="right")
    dcol = 130
    split = wx + ww - 16 - dcol
    p.text(wx + 40, by + 64, "WHAT I'M CHASING", "label_bold", 9.5, C["ink"], tracking=1.5)
    p.text(split + dcol / 2, by + 64, "FOLLOW-UP DATE", "label_bold", 9.5, C["ink"], align="centre", tracking=1)
    yy = by + 104
    while yy <= by + bh - 10:
        p.rect(wx + 18, yy - 15, 10, 10, stroke=C["primary"], lw=1.1, r=2)
        p.line(wx + 16, yy, wx + ww - 16, yy, tint("primary", 0.45), 0.8)
        yy += 34
    p.line(split, by + 50, split, by + bh - 10, tint("primary", 0.5), 0.8, dash=(3, 3))

    # Brain dump
    dx = wx + ww + 14
    dw = 1100 - dx
    p.rect(dx, by, dw, bh, fill=tint("blush", 0.55), r=6)
    p.text(dx + 16, by + 30, "BRAIN DUMP", "label_bold", 10.5, C["ink"], tracking=2.2)
    p.line(dx + 16, by + 40, dx + 60, by + 40, C["primary"], 1.5)
    p.dots(dx + 4, by + 44, dw - 8, bh - 48, 18, tint("primary", 0.35), r=0.9)
    p.tabs()


def build_work(c):
    p = Page(c, "work")
    background(p)
    header_band(p, C["cool"], "WORK  |  PROJECTS AND FOLLOW-UPS", "Work", C["ink"], sub="what's moving, what's stuck")
    bx = 1080 - 170
    if cfg.LIFE_HQ_URL:
        p.button(bx - 160, 40, 150, 46, cfg.LIFE_HQ_LABEL + "  ↗", C["deep"], C["white"], "uri",
                 cfg.LIFE_HQ_URL, size=13)
    p.button(bx, 40, 170, 46, "‹  Back to week", C["primary"], C["white"], "goto", "week", size=14)

    # project table
    tx, ty, tw = 30, 124, 1070
    cols = [("PROJECT / CAMPAIGN", 238, "cool"), ("NEXT ACTION", 320, "blush"),
            ("DUE", 96, "cool"), ("WAITING ON (WHO / WHAT)", 300, "highlight"), ("CHASE ON", 116, "highlight")]
    rows = 8
    row_h = 42
    head_h = 32
    table_h = head_h + rows * row_h + 8
    p.rect(tx, ty, tw, table_h, fill=C["white"], r=10)
    x = tx
    for label, w, colr in cols:
        body_fill = tint(colr, 0.3 if colr == "highlight" else 0.16)
        p.rect(x + 3, ty + 3, w - 6, table_h - 6, fill=body_fill, r=6)
        p.rect(x + 3, ty + 3, w - 6, head_h, fill=C[colr], r=6)
        p.text(x + 14, ty + 24, label, "label_bold", 10, C["ink"], tracking=1.2)
        x += w
    for i in range(1, rows + 1):
        yy = ty + head_h + i * row_h
        p.line(tx + 10, yy, tx + tw - 10, yy, tint("deep", 0.3), 0.8)

    # notes and ideas
    ny = ty + table_h + 22
    nh = 800 - ny
    p.rect(30, ny, 700, nh, fill=tint("blush", 0.25), r=10)
    p.sticker(44, ny - 12, "Meeting notes", C["blush"], C["ink"], size=18, angle=-2)
    p.text(716, ny + 24, "Who, what was decided, what I owe", "display_italic", 13, C["ink"], align="right")
    p.dots(36, ny + 30, 688, nh - 34, 18, tint("deep", 0.35), r=1.0)
    p.rect(748, ny, 352, nh, fill=tint("mint", 0.5), r=10)
    p.sticker(762, ny - 12, "Ideas", C["mint"], C["ink"], size=18, angle=3)
    p.washi(1050, ny + nh - 4, 80, 20, -6, "cool", "white", "stripes")
    p.ruled(764, ny + 30, 320, nh - 40, 30, tint("deep", 0.3), first=34)
    p.tabs()


# ---------------------------------------------------------------------------
def register_fonts():
    ensure_fonts()
    for name in set(F.values()):
        pdfmetrics.registerFont(TTFont(name, str(ROOT / "fonts" / f"{name}.ttf")))


def _link_annotation(writer, ln):
    """A plain /Link annotation with no border.

    Page links use an explicit destination [page-object /Fit] (an indirect
    reference to the page, as the PDF spec requires for links inside the
    same file). Web and Shortcut links use a /URI action.
    """
    annot = DictionaryObject({
        NameObject("/Type"): NameObject("/Annot"),
        NameObject("/Subtype"): NameObject("/Link"),
        NameObject("/Rect"): ArrayObject([FloatObject(v) for v in ln["rect"]]),
        NameObject("/Border"): ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0)]),
    })
    if ln["kind"] == "goto":
        page_ref = writer.pages[PAGE_INDEX[ln["target"]]].indirect_reference
        annot[NameObject("/Dest")] = ArrayObject([page_ref, NameObject("/Fit")])
    else:
        annot[NameObject("/A")] = DictionaryObject({
            NameObject("/Type"): NameObject("/Action"),
            NameObject("/S"): NameObject("/URI"),
            NameObject("/URI"): TextStringObject(ln["target"]),
        })
    return annot


def build(out_path):
    register_fonts()
    LINKS.clear()
    buf = io.BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=(W, H))
    c.setTitle(f"{cfg.YEAR} Planner prototype")
    c.setAuthor(cfg.OWNER_NAME)
    c.setSubject("Goodnotes planner prototype: cover, January, week of 4 Jan 2027, Work")
    week_builder = build_week_columns if LAYOUT == "columns" else build_week
    for builder in (build_cover, build_january, week_builder, build_work):
        builder(c)
        c.showPage()
    c.save()

    reader = PdfReader(io.BytesIO(buf.getvalue()))
    writer = PdfWriter()
    writer.append(reader)
    for ln in LINKS:
        page = writer.pages[ln["page"]]
        if "/Annots" not in page:
            page[NameObject("/Annots")] = ArrayObject()
        page["/Annots"].append(writer._add_object(_link_annotation(writer, ln)))
    for name in PAGES:
        writer.add_outline_item(PAGE_TITLES[name], PAGE_INDEX[name])
    writer.add_metadata({"/Title": f"{cfg.YEAR} Planner prototype", "/Author": cfg.OWNER_NAME})
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        writer.write(f)
    with open(out_path.with_suffix(".links.json"), "w") as f:
        json.dump({"pages": PAGES, "links": LINKS}, f, indent=1)
    return out_path


if __name__ == "__main__":
    out = build(ROOT / "output" / cfg.OUTPUT_NAME)
    print(f"Built {out}  ({len(LINKS)} links)")
