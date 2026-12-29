"""Textury motivů jako masky (img/tus.svg, hladina.svg, listi.svg); barvu dává CSS ve skiny.css.

Spuštění: python tools/materialy.py. Soubory v img/ needitovat ručně, test hlídá shodu s generátorem.
"""
from pathlib import Path

IMG = Path(__file__).resolve().parent.parent / "img"
HLAVA = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 1000" preserveAspectRatio="none">'


def _sum(turbulence, alfa):
    """Šum, ze kterého maska bere jen průhlednost."""
    return (f'{HLAVA}<filter id="f" x="0" y="0" width="100%" height="100%"><feTurbulence {turbulence}/>'
            f'<feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 {alfa}"/></filter>'
            '<rect width="1400" height="1000" filter="url(#f)"/></svg>\n')


def _listi():
    stav = 11

    def nahoda():
        nonlocal stav
        stav = (stav * 16807) % 2147483647
        return stav / 2147483647

    listy = []
    for i in range(170):
        x, y = 1400 - nahoda() ** 1.7 * 980, nahoda() ** 1.7 * 800
        if i % 2:
            x, y = nahoda() * 460, 1000 - nahoda() * 380
        rx, ry = 20 + nahoda() * 38, 8 + nahoda() * 12
        uhel, sila = nahoda() * 180, .3 + nahoda() * .6
        listy.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
                     f'transform="rotate({uhel:.0f} {x:.0f} {y:.0f})" opacity="{sila:.2f}"/>')
    return HLAVA + "".join(listy) + "</svg>\n"


def soubory():
    return {
        "tus.svg": _sum('type="fractalNoise" baseFrequency=".003 .35" numOctaves="2" seed="7"', "-3 0 0 0 2"),
        "hladina.svg": _sum('type="turbulence" baseFrequency=".006 .014" numOctaves="2" seed="4"', "-4 0 0 0 1"),
        "listi.svg": _listi(),
    }


if __name__ == "__main__":
    for nazev, obsah in soubory().items():
        (IMG / nazev).write_text(obsah, encoding="utf-8", newline="\n")
        print(nazev, len(obsah))
