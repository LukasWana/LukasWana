import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import vyber as v  # noqa: E402

NAST = {"automaty": ["x"], "skryt": ["web"], "projekty": {"Gramps": {"nazev": "Rodokmen"}},
        "skupiny": {"asus-server-": {"nazev": "Server", "samostatne": True, "aplikace": [{"nazev": "Knihy"}]}},
        "starsi": [{"nazev": "Stare", "repa": ["a", "b"], "web": "https://x/"}]}
ZIVE = {"aktivni": [{"nazev": "Rodokmen", "popis": "r", "barva": "zlata", "tydny": [1], "posledni": "2026-12-01"}],
        "samostatne": [{"nazev": "Server", "aplikace": [{"nazev": "Knihy"}]}], "starsi": []}
REPA = [{"nazev": "Gramps", "iso": "2026-12-01"}]


class Vyber(unittest.TestCase):
    def test_bez_vyberu_se_vychazi_z_ziveho_webu(self):
        d = v.data_editoru(NAST, ZIVE, REPA)
        self.assertEqual(d["pracuju"][0]["repa"], ["Gramps"])
        self.assertEqual(d["starsi"][0]["repa"], ["a", "b"])

    def test_ulozeni_zachova_ostatni_a_zahodi_cisla(self):
        d = v.data_editoru(NAST, ZIVE, REPA)
        novy = v.uloz_do_nastaveni(NAST, d)
        self.assertEqual(novy["na_cem_pracuju"],
                         [{"nazev": "Rodokmen", "popis": "r", "repa": ["Gramps"], "barva": "zlata"}])
        self.assertEqual(novy["starsi"], NAST["starsi"])
        self.assertEqual(novy["automaty"], ["x"])
        self.assertEqual(novy["skupiny"]["asus-server-"]["aplikace"], [{"nazev": "Knihy"}])

    def test_vic_nez_osm_karet_neprojde(self):
        karta = {"nazev": "n", "repa": ["r"]}
        with self.assertRaises(ValueError):
            v.uloz_do_nastaveni(NAST, {"pracuju": [karta] * 9, "starsi": [], "box": {"aplikace": []}})

    def test_prazdny_nazev_neprojde(self):
        with self.assertRaises(ValueError):
            v.uloz_do_nastaveni(NAST, {"pracuju": [{"nazev": " ", "repa": ["r"]}], "starsi": [], "box": {"aplikace": []}})


if __name__ == "__main__":
    unittest.main()
