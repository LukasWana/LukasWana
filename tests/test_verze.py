"""Verzování odkazů při nasazení (tools/verze.py) nad kopií skutečného webu."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / "tools"))
import verze  # noqa: E402


class TestVerze(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.web = Path(tmp.name)
        for jmeno in ("index.html", "style.css", "skiny.css", "skin.js", "projekty.js", "nadpis.js"):
            shutil.copy(KOREN / jmeno, self.web / jmeno)
        shutil.copytree(KOREN / "img", self.web / "img")

    def text(self, jmeno):
        return (self.web / jmeno).read_text(encoding="utf-8")

    def test_vsechny_odkazy_dostanou_verzi(self):
        verze.oznac(self.web)
        for jmeno in verze.CSS:
            odkazy = re.findall(r"url\(([^)]*)\)", self.text(jmeno))
            mistni = [o for o in odkazy if "img/" in o]
            self.assertTrue(mistni)
            for odkaz in mistni:
                self.assertRegex(odkaz, r"""^(["'])img/[^"'?]+\?v=[0-9a-f]{10}\1$""")
        mistni = re.findall(r'(?:href|src)="([^":]+\.(?:css|js)[^"]*)"', self.text("index.html"))
        self.assertEqual(len(mistni), 5)
        for odkaz in mistni:
            self.assertRegex(odkaz, r"\?v=[0-9a-f]{10}$")

    def test_zmena_obrazku_zmeni_adresu_css(self):
        def adresa():
            web = Path(tempfile.mkdtemp())
            self.addCleanup(shutil.rmtree, web)
            shutil.copytree(self.web, web, dirs_exist_ok=True)
            verze.oznac(web)
            return re.search(r'skiny\.css\?v=\w+', (web / "index.html").read_text(encoding="utf-8"))[0]

        pred = adresa()
        self.assertEqual(pred, adresa())
        with (self.web / "img" / "tus.svg").open("ab") as f:
            f.write(b"<!-- zmena -->")
        self.assertNotEqual(pred, adresa())

    def test_chybejici_soubor_shodi_nasazeni(self):
        (self.web / "img" / "tus.svg").unlink()
        with self.assertRaises(FileNotFoundError):
            verze.oznac(self.web)


if __name__ == "__main__":
    unittest.main()
