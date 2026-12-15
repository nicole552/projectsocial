"""Download the open-licence (SIL OFL) fonts the planner uses into ../fonts.

Poppins static weights come straight from the Google Fonts repo.
Cormorant Garamond only ships as a variable font, so we cut static
weights from it with fontTools (allowed under the OFL).
Run once; build_planner.py calls this automatically if fonts are missing.
"""
import pathlib, urllib.request, urllib.parse

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONTS = pathlib.Path(__file__).resolve().parent.parent / "fonts"
RAW = "https://raw.githubusercontent.com/google/fonts/main/ofl/"

POPPINS = ["Poppins-Light", "Poppins-Regular", "Poppins-SemiBold", "Poppins-Bold"]
CORMORANT = {  # output name: (variable source, weight)
    "CormorantGaramond-SemiBold": ("CormorantGaramond[wght].ttf", 600),
    "CormorantGaramond-Bold": ("CormorantGaramond[wght].ttf", 700),
    "CormorantGaramond-MediumItalic": ("CormorantGaramond-Italic[wght].ttf", 500),
}


def _get(url, dest):
    with urllib.request.urlopen(url) as r, open(dest, "wb") as f:
        f.write(r.read())


def ensure_fonts():
    FONTS.mkdir(exist_ok=True)
    for name in POPPINS:
        dest = FONTS / f"{name}.ttf"
        if not dest.exists():
            _get(RAW + f"poppins/{name}.ttf", dest)
    for name, (src, wght) in CORMORANT.items():
        dest = FONTS / f"{name}.ttf"
        if dest.exists():
            continue
        var = FONTS / ("_" + src.replace("[", "_").replace("]", ""))
        if not var.exists():
            _get(RAW + "cormorantgaramond/" + urllib.parse.quote(src), var)
        inst = instancer.instantiateVariableFont(TTFont(var), {"wght": wght}, static=True)
        inst.save(dest)
    for fam in ("poppins", "cormorantgaramond"):
        lic = FONTS / f"OFL-{fam}.txt"
        if not lic.exists():
            _get(RAW + f"{fam}/OFL.txt", lic)


if __name__ == "__main__":
    ensure_fonts()
    print("Fonts ready in", FONTS)
