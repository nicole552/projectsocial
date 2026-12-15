"""Check the built PDF: pages, dates, every link annotation and calendar payload.

    python3 src/verify_planner.py

Reads the PDF itself (not the drawing code) with pypdf and, if installed,
cross-checks with PyMuPDF. Exits non-zero on any failure.
"""
import calendar
import datetime as dt
import json
import pathlib
import sys
from urllib.parse import urlsplit, parse_qs

from pypdf import PdfReader

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import planner_config as cfg  # noqa: E402

PDF = ROOT / "output" / "planner-2027-prototype.pdf"
MAP = PDF.with_suffix(".links.json")
PAGES = ["cover", "january", "week", "work"]

fails = []


def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fails.append(msg)


def main():
    reader = PdfReader(PDF)
    spec = json.loads(MAP.read_text())
    check(len(reader.pages) == 4, f"PDF has 4 pages (found {len(reader.pages)})")
    for i, pg in enumerate(reader.pages):
        w, h = float(pg.mediabox.width), float(pg.mediabox.height)
        check((w, h) == (cfg.PAGE_W, cfg.PAGE_H) and w > h, f"page {i + 1} is landscape {w:.0f} x {h:.0f}")

    # calendar facts
    jan1 = dt.date(2027, 1, 1)
    check(jan1.strftime("%A") == "Friday", "1 January 2027 is a Friday")
    weeks = calendar.Calendar(0).monthdatescalendar(2027, 1)
    check(len(weeks) == 5 and weeks[0][0] == dt.date(2026, 12, 28) and weeks[-1][-1] == dt.date(2027, 1, 31),
          "January grid is Monday-start, 5 rows, 28 Dec 2026 to 31 Jan 2027")
    start = cfg.SAMPLE_WEEK_START
    check(start.weekday() == 0 and start == dt.date(2027, 1, 4), "sample week starts Monday 4 January 2027")

    # read every annotation straight from the PDF
    found = []
    for i, pg in enumerate(reader.pages):
        for a in pg.get("/Annots") or []:
            a = a.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            rect = [round(float(v), 2) for v in a["/Rect"]]
            if "/Dest" in a:
                dest = a["/Dest"]
                target_ref = dest[0]
                tgt = [j for j, p in enumerate(reader.pages) if p.indirect_reference.idnum == target_ref.idnum][0]
                found.append({"page": i, "rect": rect, "kind": "goto", "target": PAGES[tgt]})
            elif "/A" in a and a["/A"].get("/S") == "/URI":
                found.append({"page": i, "rect": rect, "kind": "uri", "target": str(a["/A"]["/URI"])})
            else:
                found.append({"page": i, "rect": rect, "kind": "other", "target": None})
            border = a.get("/Border")
            if border is not None and float(border[2]) != 0:
                fails.append(f"visible border on link page {i + 1}")

    check(len(found) == len(spec["links"]), f"{len(found)} link annotations in PDF match {len(spec['links'])} drawn buttons")

    def key(l):
        return (l["page"], tuple(l["rect"]), l["kind"], l["target"])
    missing = {key(l) for l in spec["links"]} - {key(l) for l in found}
    check(not missing, "every annotation rectangle matches its visible button exactly" + (f" (missing {missing})" if missing else ""))

    for l in found:
        x1, y1, x2, y2 = l["rect"]
        inside = 0 <= x1 < x2 <= cfg.PAGE_W and 0 <= y1 < y2 <= cfg.PAGE_H
        if not inside:
            fails.append(f"link outside page: {l}")
        if min(x2 - x1, y2 - y1) < 30:
            fails.append(f"tap target under 30 pt: {l}")
    check(all(0 <= l["rect"][0] for l in found), "all tap targets sit inside the page and are at least 30 pt")

    # overlaps on the same page
    overlap = []
    for a in found:
        for b in found:
            if a is b or a["page"] != b["page"]:
                continue
            ax1, ay1, ax2, ay2 = a["rect"]
            bx1, by1, bx2, by2 = b["rect"]
            if ax1 < bx2 and bx1 < ax2 and ay1 < by2 and by1 < ay2:
                overlap.append((a["page"], a["rect"], b["rect"]))
    check(not overlap, "no two tap targets overlap")

    # internal routes
    routes = {(PAGES[l["page"]], l["target"]) for l in found if l["kind"] == "goto"}
    for frm, to in [("cover", "january"), ("cover", "week"), ("january", "week"), ("week", "work"),
                    ("work", "week"), ("week", "january")]:
        check((frm, to) in routes, f"route {frm} -> {to}")
    date_links = sorted(int(l["label"]) for l in spec["links"]
                        if l["page_name"] == "january" and l["label"].isdigit() and l["target"] == "week")
    check(date_links == list(range(4, 11)), f"January dates 4 to 10 each link to the week page ({date_links})")
    for p in PAGES:
        tabs = {l["target"] for l in spec["links"] if l["page_name"] == p and l["label"].startswith("Tab")}
        check(tabs == set(PAGES), f"{p}: all 4 side tabs go to real pages")

    # calendar payloads
    uris = [l for l in found if l["kind"] == "uri"]
    cal = [l for l in uris if l["target"].startswith("shortcuts://")]
    check(len(cal) == 7 and all(l["page"] == PAGES.index("week") for l in cal), "7 + Calendar links, all on the week page")
    got_dates = []
    for l in cal:
        u = urlsplit(l["target"])
        q = parse_qs(u.query)
        ok = (u.scheme == "shortcuts" and u.netloc == "run-shortcut" and q.get("name") == [cfg.SHORTCUT_NAME]
              and q.get("input") == ["text"] and "%20" in l["target"])
        if not ok:
            fails.append(f"bad shortcut url {l['target']}")
        got_dates.append(dt.date.fromisoformat(q["text"][0]))
    expect = [start + dt.timedelta(days=i) for i in range(7)]
    check(sorted(got_dates) == expect, "payload dates are 2027-01-04 to 2027-01-10, one per day")
    # each button sits in its own day's cell: sort by visual order (left column then right column, top to bottom)
    order = sorted(cal, key=lambda l: (l["rect"][0], -l["rect"][1]))
    seq = [dt.date.fromisoformat(parse_qs(urlsplit(l["target"]).query)["text"][0]) for l in order]
    check(seq == expect, "Mon-Thu (left column) and Fri-Sun (right column) buttons carry their own day's date")
    for l in cal:
        print("      ", l["target"])

    life = [l for l in uris if not l["target"].startswith("shortcuts://")]
    if cfg.LIFE_HQ_URL:
        check(len(life) == 1 and life[0]["target"] == cfg.LIFE_HQ_URL and cfg.LIFE_HQ_URL.startswith("https://"),
              "Life HQ link matches config")
    else:
        check(not life, "no Life HQ link (none configured), no other web links")

    # independent second reader
    try:
        import pymupdf as fitz
        doc = fitz.open(PDF)
        n_goto = n_uri = 0
        for pno, page in enumerate(doc):
            for ln in page.get_links():
                if ln["kind"] == fitz.LINK_GOTO:
                    n_goto += 1
                elif ln["kind"] == fitz.LINK_URI:
                    n_uri += 1
        exp_goto = sum(1 for l in found if l["kind"] == "goto")
        check(n_goto == exp_goto and n_uri == len(uris), f"PyMuPDF agrees: {n_goto} page links, {n_uri} external links")
        toc = doc.get_toc()
        check(len(toc) == 4, "PDF outline (bookmarks) has 4 entries")
    except ImportError:
        print("SKIP  PyMuPDF not installed, second reader skipped")

    print()
    print("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILURE(S)")
    for f in fails:
        print("  -", f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
