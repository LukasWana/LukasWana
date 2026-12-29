"""Doplní do odkazů na CSS, JS a obrázky v url() parametr ?v=<otisk obsahu>.

Cloudflare posílá u CSS/JS/SVG max-age=14400, takže prohlížeč by po nasazení až 4 h
držel starou kopii. index.html má no-cache, proto stačí, aby odkazoval na novou adresu.
Pouští ho jen deploy Action nad svou kopií repa; zdrojové soubory se v gitu nemění.

Použití: python tools/verze.py <kořen webu>
"""
import hashlib
import re
import sys
from pathlib import Path

CSS = ("style.css", "skiny.css")
V_CSS = re.compile(r"""url\((["'])(img/[^"'?#]+)\1\)""")
V_HTML = re.compile(r"""\b(href|src)=(")([^":?#]+\.(?:css|js))\2""")


def otisk(cesta):
    # chybějící soubor = výjimka a spadlý deploy, ne tichý odkaz do prázdna
    return hashlib.sha256(cesta.read_bytes()).hexdigest()[:10]


def prepis(cesta, vzor, nahrada):
    text = cesta.read_bytes().decode("utf-8")
    novy, pocet = vzor.subn(nahrada, text)
    cesta.write_bytes(novy.encode("utf-8"))
    return pocet


def oznac(koren):
    """Vrátí počet přepsaných odkazů podle souboru. CSS jde první: jeho otisk musí zahrnout verze obrázků."""
    koren = Path(koren)
    pocty = {
        jmeno: prepis(koren / jmeno, V_CSS,
                      lambda m: f"url({m[1]}{m[2]}?v={otisk(koren / m[2])}{m[1]})")
        for jmeno in CSS
    }
    pocty["index.html"] = prepis(koren / "index.html", V_HTML,
                                 lambda m: f'{m[1]}="{m[3]}?v={otisk(koren / m[3])}"')
    return pocty


if __name__ == "__main__":
    for jmeno, pocet in oznac(sys.argv[1]).items():
        print(f"{jmeno}: {pocet} odkazů s verzí")
