import datetime as dt
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock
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


class PrvniUlozeni(unittest.TestCase):
    def test_ulozeni_beze_zmeny_nezmeni_web(self):
        def repo(nazev, datum, soukrome):
            commit = {"sha": nazev, "datum": datum + "T10:00:00Z", "autor": "q", "zprava": nazev}
            return {"nazev": nazev, "soukrome": soukrome, "jazyk": "Python", "url": "https://g/" + nazev,
                    "commity_okno": [commit], "commity_hlavni": []}

        repa = [repo("Gramps", "2026-10-09", True), repo("verejny", "2026-10-08", False),
                repo("a", "2025-01-01", False), repo("asus-server-x", "2026-10-07", True)]
        dnes = dt.date(2026, 10, 10)
        stare = v.projekty.sestav(repa, NAST, set(), dnes)
        stranka = v.data_editoru(NAST, stare, [{"nazev": r["nazev"], "iso": "2026-10-09"} for r in repa])
        nove = v.projekty.sestav(repa, v.uloz_do_nastaveni(NAST, stranka), set(), dnes)
        for klic in ("aktivni", "starsi", "samostatne"):
            self.assertEqual(nove[klic], stare[klic], klic)


class Odeslani(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        koren = Path(self.tmp.name)
        self.vzdaleny, self.klon = koren / "vzdaleny.git", koren / "klon"
        self.git(koren, "init", "-q", "--bare", "-b", "main", str(self.vzdaleny))
        self.git(koren, "clone", "-q", str(self.vzdaleny), str(self.klon))
        for klic, hodnota in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false")):
            self.git(self.klon, "config", klic, hodnota)
        self.git(self.klon, "checkout", "-q", "-b", "main")
        (self.klon / "projekty.json").write_text("{}", encoding="utf-8")
        (self.klon / "jiny.txt").write_text("a", encoding="utf-8")
        self.git(self.klon, "add", ".")
        self.git(self.klon, "commit", "-q", "-m", "start")
        self.git(self.klon, "push", "-q", "-u", "origin", "main")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, kde, *args):
        return subprocess.run(["git", "-C", str(kde), *args], check=True, capture_output=True, encoding="utf-8").stdout

    def test_odesle_jen_vyber(self):
        (self.klon / "projekty.json").write_text('{"a": 1}', encoding="utf-8")
        (self.klon / "jiny.txt").write_text("rozdelane", encoding="utf-8")
        v.odeslat(self.klon)
        self.assertEqual(self.git(self.vzdaleny, "show", "main:projekty.json"), '{"a": 1}')
        self.assertEqual(self.git(self.vzdaleny, "show", "main:jiny.txt"), "a")

    def test_pozna_neodeslany_vyber(self):
        self.assertFalse(v.neodeslane(self.klon))
        (self.klon / "jiny.txt").write_text("rozdelane", encoding="utf-8")
        self.assertFalse(v.neodeslane(self.klon))
        (self.klon / "projekty.json").write_text('{"a": 1}', encoding="utf-8")
        self.assertTrue(v.neodeslane(self.klon))
        self.git(self.klon, "commit", "-q", "-m", "vyber", "--", "projekty.json")
        self.assertTrue(v.neodeslane(self.klon))
        v.odeslat(self.klon)
        self.assertFalse(v.neodeslane(self.klon))

    def test_beze_zmeny_nespadne(self):
        v.odeslat(self.klon)

    def test_rozdelany_index_se_neodesle(self):
        stranka = '<html lang="cs">' + chr(10) + "x"
        (self.klon / "index.html").write_text(stranka, encoding="utf-8", newline="")
        self.git(self.klon, "add", "index.html")
        self.git(self.klon, "commit", "-q", "-m", "stranka")
        (self.klon / "index.html").write_text(v.zmen_skin(stranka, "teple"), encoding="utf-8", newline="")
        v.odeslat(self.klon)
        self.assertIn('data-vychozi-skin="teple"', self.git(self.vzdaleny, "show", "main:index.html"))
        (self.klon / "index.html").write_text(stranka + "rozdelane", encoding="utf-8", newline="")
        with self.assertRaises(RuntimeError):
            v.odeslat(self.klon)

    def test_jina_vetev_se_neodesila(self):
        self.git(self.klon, "checkout", "-q", "-b", "pokus")
        with self.assertRaises(RuntimeError):
            v.odeslat(self.klon)


class Pregenerovani(unittest.TestCase):
    def test_spusti_sync_na_serveru(self):
        with mock.patch.object(v.subprocess, "run", return_value=mock.Mock(returncode=0)) as beh:
            v.pregenerovat()
        prikaz = beh.call_args[0][0]
        self.assertEqual((prikaz[0], prikaz[-2]), ("ssh", "asus-server"))
        self.assertIn("tools/sync.sh", prikaz[-1])
        # nohup: zavření editoru nesmí přepočet na serveru zabít; bez „&“, aby bylo vidět, kdy skončil
        self.assertTrue(prikaz[-1].startswith("nohup flock /tmp/lukaswana-web.lock "))
        self.assertTrue(prikaz[-1].endswith(">/dev/null 2>&1 </dev/null"))

    def test_chyba_serveru_se_ohlasi(self):
        with mock.patch.object(v.subprocess, "run", return_value=mock.Mock(returncode=1, stderr="")):
            with self.assertRaises(RuntimeError):
                v.pregenerovat()


class VychoziSkin(unittest.TestCase):
    HTML = '<!DOCTYPE html>\n<html lang="cs">\n<body></body>'

    def test_zapise_a_precte(self):
        nove = v.zmen_skin(self.HTML, "priroda")
        self.assertIn('<html lang="cs" data-vychozi-skin="priroda">', nove)
        self.assertEqual(v.precti_skin(nove), "priroda")
        self.assertEqual(v.precti_skin(v.zmen_skin(nove, "teple")), "teple")
        self.assertEqual(v.precti_skin(self.HTML), "inkoust")

    def test_neznamy_skin_neprojde(self):
        with self.assertRaises(ValueError):
            v.zmen_skin(self.HTML, '"><script>')


if __name__ == "__main__":
    unittest.main()


class Prubeh(unittest.TestCase):
    """Stav přepočtu, na který se ptá stránka editoru."""
    def dobehni(self, vysledek):
        pust = threading.Event()

        def pregenerovat():
            pust.wait(5)
            if vysledek:
                raise vysledek

        p = v.Prepocet()
        with mock.patch.object(v, "pregenerovat", pregenerovat):
            vlakno = p.spust()
            behem = p.stav()
            pust.set()
            vlakno.join(5)
        return behem, p.stav()

    def test_bezi_a_skonci(self):
        behem, po = self.dobehni(None)
        self.assertTrue(behem["prepocet"])
        self.assertEqual((po["prepocet"], po["chyba"]), (False, ""))

    def test_chyba_se_uchova(self):
        po = self.dobehni(RuntimeError("server nedostupný"))[1]
        self.assertEqual((po["prepocet"], po["chyba"]), (False, "server nedostupný"))
