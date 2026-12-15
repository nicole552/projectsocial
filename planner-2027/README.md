# 2027 Goodnotes planner: prototype

Four landscape pages (1180 x 820 pt, the iPad Air's landscape size):

1. **Cover**: buttons to January and to the sample week
2. **January 2027**: Monday-start grid, key dates, "Week 1" button on the 4 to 10 Jan row. Dates 4 to 10 are coloured badges that open the week. In the full year every date will open its own week.
3. **Week of 4 to 10 January 2027**: seven dated days, Top 3, **Waiting on** (What I'm chasing / Follow-up date), brain dump, seven **+ Calendar** buttons
4. **Work**: project / next action / due / waiting on / chase on table, meeting notes, ideas

Every page has four working side tabs (2027, JAN, WEEK, WORK). There are no tabs for pages that don't exist yet.

## Build it

From this folder (`planner-2027/`):

```bash
python3 -m pip install reportlab pypdf fonttools pymupdf   # once
python3 src/build_planner.py && python3 src/verify_planner.py                                              # layout B, columns
PLANNER_LAYOUT=boxes python3 src/build_planner.py && PLANNER_LAYOUT=boxes python3 src/verify_planner.py    # layout A, boxes
```

Output: `output/planner-2027-prototype-columns.pdf` / `-boxes.pdf`, each with a `.links.json` map of every tap target.

- **Layout B, columns** (default): seven tall day columns across the top, a wide Waiting on strip between Top 3 and Brain dump, editorial headers (big serif title over a fine double rule).
- **Layout A, boxes**: 2 x 4 day boxes, Waiting on as a tall right-hand panel, solid header bands. The first build downloads the fonts into `fonts/` (needs internet once).

## Where to change things

Everything is in `src/planner_config.py`:

| Setting | What it does |
| --- | --- |
| `ACTIVE_PALETTE` / `PALETTES` | Colours, by role. Active: `project_social` (Terracotta `#C4622D`, Charcoal `#2D2926`, Cream `#FAF6F0`, Warm Blush `#E8A87C`, Sage `#7A9E7E`, plus light tints of blush and sage for writing panels). Also saved: `retro_sorbet` (12-colour swatch) and `fruit` (first swatch). Change one line to switch. |
| `FONTS` | Cormorant Garamond (headings, dates, sticker labels) and Poppins (labels, buttons). Both are Project Social's web fonts and free under the SIL Open Font Licence. Cormorant Garamond only ships as a variable font, so static weights are cut from it at build time. |
| `SHORTCUT_NAME` | Must match the iPad Shortcut name exactly: `Planner Add Event`. |
| `LIFE_HQ_URL` | Currently `None`, so no Life HQ button is drawn. Paste the exact `https://` address of a Life HQ view and rebuild to add a button to the Work page header. No passwords or tokens in the link. |
| `KEY_DATES` | Holiday labels on the month grid (New Year's Day, Australia Day). |

Substitutions: Project Social's terracotta isn't used (the supplied swatches replace it). Moon Creme and Perfect Lemonade (logo-only fonts) aren't used.

## Goodnotes import

1. AirDrop or save `planner-2027-prototype.pdf` to Files on the iPad.
2. In Goodnotes: **+ New > Import**, pick the PDF. Import as a new notebook.
3. Links: tap with your **finger**. If a tap draws instead of jumping, switch to **Read only** (pen icon, top right) and tap again.

## iPad Shortcut: Planner Add Event (one-time setup)

Each **+ Calendar** button opens a link like this (example for Thursday 7 Jan):

```
shortcuts://run-shortcut?name=Planner%20Add%20Event&input=text&text=2027-01-07
```

Build the Shortcut in the Shortcuts app:

1. Tap **+**, name it exactly **Planner Add Event**.
2. Tap the **(i)** details and turn on **Show in Share Sheet** so the shortcut can receive text. In the first block that appears ("Receive **Text** input from..."), set **If there's no input** to **Ask For Text**. This is also the manual fallback.
3. Add **Get Dates from Input** (input: Shortcut Input).
4. Add **Ask for Input**: type **Text**, prompt "What's the event?"
5. Add **Ask for Input**: type **Date and Time**, prompt "What time?", default answer = **Dates** from step 3. The picker opens on the day you tapped, so you only choose the time.
6. Add **Adjust Date**: Add **1 hour** to the answer from step 5.
7. Add **Add New Event**: Title = answer from step 4, Start = answer from step 5, End = Adjusted Date. Set **Calendar** to your choice (or tap the field and pick **Ask Each Time**), expand the action and turn **Show Compose Sheet** on. The event editor then opens for you to check the title, time and calendar before you tap **Add**. Nothing saves silently.

Test it first with a throwaway calendar (Calendar app > Calendars > Add Calendar, e.g. "Planner test"), not the family calendar. Delete the test calendar after.

**If Goodnotes blocks the link**: open Shortcuts (or a Home Screen widget), run **Planner Add Event**, and type the date as `2027-01-07` when it asks.

## iPad test checklist

- [ ] PDF imports as one landscape notebook with 4 pages
- [ ] Cover buttons go to January and to the week
- [ ] January's **WEEK 1** button and the 4 to 10 date badges go to the week page
- [ ] Week: "January" and "Work" buttons; Work: "Back to week" button
- [ ] All four side tabs work on every page
- [ ] Each **+ Calendar** opens Shortcuts (Goodnotes may ask "Open in Shortcuts?") and the date picker shows the right day
- [ ] Event editor shows before saving; save one test event to the throwaway calendar, then delete it
- [ ] Handwriting: day boxes, Waiting on rows and brain dump feel roomy at normal zoom
- [ ] Small labels are readable; colours look right on the paper-like protector
