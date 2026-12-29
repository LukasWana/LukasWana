"""Lokální stránka pro výběr projektů na web. Spuštění: python tools/vyber.py
Poslouchá jen na 127.0.0.1, zapisuje projekty.json a po uložení ho commitne, pushne a nechá server přegenerovat data. Návrh: docs/plans/2026-12-29-vyber-design.md"""
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import projekty  # noqa: E402

PORT = 30020  # C:\work\ports.md
ZIVA_DATA = "https://lukaswana.kolodej.date/data/projekty.generated.json"
SOUBORY = {"/style.css": "text/css", "/skiny.css": "text/css", "/projekty.js": "text/javascript"}
POLE_KARTY = ("nazev", "popis", "repa", "web", "odkazy", "barva")
POLE_APL = ("nazev", "popis", "repa")


SKINY = (("inkoust", "Inkoust"), ("teple", "Veselé"), ("hluboka", "Voda"), ("priroda", "Příroda"))  # jako skin.js
ATRIBUT = re.compile(r'<html lang="cs"(?: data-vychozi-skin="([a-z]+)")?>')


def precti_skin(html):
    shoda = ATRIBUT.search(html)
    return (shoda and shoda.group(1)) or SKINY[0][0]


def zmen_skin(html, skin):
    """Výchozí skin webu: platí pro návštěvníka, který si sám nevybral jiný."""
    if skin not in dict(SKINY):
        raise ValueError("neznámý vzhled")
    if not ATRIBUT.search(html):
        raise ValueError("v index.html chybí značka <html lang>")
    return ATRIBUT.sub('<html lang="cs" data-vychozi-skin="%s">' % skin, html, count=1)


def zapis_skin(skin):
    cesta = projekty.KOREN / "index.html"
    with open(cesta, encoding="utf-8", newline="") as f:
        html = f.read()
    nove = zmen_skin(html, skin)
    if nove != html:
        with open(cesta, "w", encoding="utf-8", newline="") as f:
            f.write(nove)


def skupina_server(nastaveni):
    return next(s for s in nastaveni["skupiny"].values() if s.get("samostatne"))


def data_editoru(nastaveni, zive, repa):
    """Výchozí stav stránky: uložený výběr, a dokud žádný není, to, co je právě na webu."""
    cisla = {k["nazev"]: k for k in zive.get("aktivni", []) + zive.get("starsi", [])}
    data_rep = {r["nazev"]: r["iso"] for r in repa}

    def doplnit(karta):
        nova = dict(cisla.get(karta["nazev"], {}), **karta)
        if not nova.get("posledni"):
            nova["posledni"] = max((data_rep[r] for r in nova.get("repa", []) if r in data_rep), default="")
        return nova

    if "na_cem_pracuju" in nastaveni:
        pracuju = nastaveni["na_cem_pracuju"]
    else:
        jmena = {v.get("nazev"): k for k, v in nastaveni.get("projekty", {}).items()}
        pracuju = [dict({p: k[p] for p in POLE_KARTY if k.get(p)}, repa=[jmena.get(k["nazev"], k["nazev"])])
                   for k in zive.get("aktivni", [])]
    server = skupina_server(nastaveni)
    box = dict(next(iter(zive.get("samostatne", [])), {"nazev": server.get("nazev", "")}))
    box["aplikace"] = server.get("aplikace", [])
    return {"pracuju": [doplnit(k) for k in pracuju], "starsi": [doplnit(k) for k in nastaveni.get("starsi", [])],
            "box": box, "repa": repa, "skiny": SKINY}


def ocisti(zaznamy, pole, potrebuje_repo):
    vysledek = []
    for z in zaznamy:
        nazev = str(z.get("nazev", "")).strip()
        if not nazev:
            raise ValueError("některá karta nemá název")
        if potrebuje_repo and not z.get("repa"):
            raise ValueError("karta „" + nazev + "“ nemá žádný projekt")
        nova = {p: z[p] for p in pole if z.get(p)}
        nova["nazev"] = nazev
        vysledek.append(nova)
    return vysledek


def uloz_do_nastaveni(nastaveni, data):
    """Nové nastavení: mění jen tři sekce, ostatní klíče nechává."""
    novy = json.loads(json.dumps(nastaveni))
    if len(data["pracuju"]) > len(projekty.PALETA):
        raise ValueError("v „Na čem pracuju“ může být nejvýš " + str(len(projekty.PALETA)) + " karet")
    novy["na_cem_pracuju"] = ocisti(data["pracuju"], POLE_KARTY, True)
    novy["starsi"] = ocisti(data["starsi"], POLE_KARTY, True)
    skupina_server(novy)["aplikace"] = ocisti(data["box"]["aplikace"], POLE_APL, False)
    return novy


def nacti_nastaveni():
    return json.loads(projekty.NASTAVENI.read_text(encoding="utf-8"))


def zapis(nastaveni):
    docasny = projekty.NASTAVENI.with_suffix(".tmp")
    text = json.dumps(nastaveni, ensure_ascii=False, indent=1) + chr(10)
    docasny.write_text(text, encoding="utf-8", newline="")
    os.replace(docasny, projekty.NASTAVENI)


def odeslat(koren):
    """Commitne jen projekty.json a pushne main (s ním odejdou i dřívější neodeslané commity)."""
    def git(*args, smi_selhat=False):
        beh = subprocess.run(["git", "-C", str(koren), *args], capture_output=True, encoding="utf-8",
                             errors="replace", timeout=90, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        if beh.returncode and not smi_selhat:
            raise RuntimeError(beh.stderr.strip()[-300:] or "git " + args[0] + " selhal")
        return beh

    if git("branch", "--show-current").stdout.strip() != "main":
        raise RuntimeError("projekt není na větvi main")
    soubory = ["projekty.json"]
    if (koren / "index.html").exists() and git("diff", "--quiet", "HEAD", "--", "index.html",
                                              smi_selhat=True).returncode:
        # z index.html smí odejít jen výchozí skin, rozdělaná úprava stránky ne
        puvodni = git("show", "HEAD:index.html").stdout
        nyni = (koren / "index.html").read_text(encoding="utf-8")
        if zmen_skin(puvodni, precti_skin(nyni)) != nyni:
            raise RuntimeError("index.html má jiné neuložené změny, nejdřív je potřeba je commitnout")
        soubory.append("index.html")
    if git("diff", "--quiet", "HEAD", "--", *soubory, smi_selhat=True).returncode:
        git("commit", "-q", "-m", "Výběr projektů na web", "--", *soubory)
    git("push", "-q", "origin", "main")


def pockat_na_nasazeni(koren):
    """Počká, až Action zapíše odeslaný commit do repa web; jinak by server vzal starou stránku."""
    sha = subprocess.check_output(["git", "-C", str(koren), "rev-parse", "HEAD"], encoding="utf-8").strip()
    for _ in range(36):
        vypis = subprocess.check_output(["gh", "run", "list", "--commit", sha, "--json", "status,conclusion"],
                                        cwd=str(koren), encoding="utf-8", timeout=60)
        behy = json.loads(vypis)
        if behy and behy[0]["status"] == "completed":
            if behy[0]["conclusion"] != "success":
                raise RuntimeError("nasazení na GitHubu selhalo")
            return
        time.sleep(5)
    raise RuntimeError("nasazení na GitHubu do 3 minut nedoběhlo")


def pregenerovat():
    """Spustí na serveru totéž, co jinak běží cronem jednou za hodinu, a počká na konec (přes 6 minut)."""
    beh = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "asus-server",
                          "nohup flock /tmp/lukaswana-web.lock sh lukaswana-web/zdroj/tools/sync.sh"
                          " >/dev/null 2>&1 </dev/null"],
                         capture_output=True, encoding="utf-8", errors="replace", timeout=900)
    if beh.returncode:
        raise RuntimeError(beh.stderr.strip()[-300:] or "server hlásí chybu (kód %d)" % beh.returncode)


class Prepocet:
    """Přepočet na serveru ve vlastním vlákně, aby na něj ukládání nečekalo a stránka se mohla ptát na stav."""
    def __init__(self):
        self.zamek = threading.Lock()
        self.bezicich, self.od, self.chyba = 0, 0.0, ""

    def spust(self):
        with self.zamek:
            if not self.bezicich:
                self.od = time.time()
            self.bezicich, self.chyba = self.bezicich + 1, ""
        vlakno = threading.Thread(target=self._beh, daemon=True)
        vlakno.start()
        return vlakno

    def _beh(self):
        chyba = ""
        try:
            pregenerovat()
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            chyba = str(e)
        with self.zamek:
            self.bezicich, self.chyba = self.bezicich - 1, chyba

    def stav(self):
        with self.zamek:
            return {"prepocet": self.bezicich > 0, "chyba": self.chyba,
                    "sekund": int(time.time() - self.od) if self.bezicich else 0}


def neodeslane(koren):
    """Liší se uložený výběr nebo skin od toho, co je na GitHubu? Pak musí jít uložit i beze změny na stránce."""
    return subprocess.run(["git", "-C", str(koren), "diff", "--quiet", "origin/main", "--", "projekty.json",
                           "index.html"], capture_output=True, timeout=30).returncode != 0


def seznam_rep(skryt):
    token = subprocess.check_output(["gh", "auth", "token"], encoding="utf-8").strip()
    vse = projekty.api("/user/repos", token, {"affiliation": "owner", "per_page": 100})
    repa = []
    for r in vse:
        if r["fork"] or r["name"] in skryt:
            continue
        iso = (r["pushed_at"] or "")[:10]
        kdy = "{}. {}. {}".format(int(iso[8:]), int(iso[5:7]), iso[:4]) if iso else ""
        repa.append({"nazev": r["name"], "kdy": kdy, "iso": iso})
    return repa


def stranka(data):
    web = (projekty.KOREN / "index.html").read_text(encoding="utf-8")
    hlava = web[:web.index("</head>")]
    zacatek = web.index('<section class="projekty-section"')
    sekce = web[zacatek:web.index('<div class="stary-obsah"')].split("<!--")[0]
    sekce = sekce.replace(" hidden>", ">").replace('<details class="projekty-archiv"',
                                                   '<details open class="projekty-archiv"')
    text = json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")
    editor = (projekty.KOREN / "tools" / "vyber.html").read_text(encoding="utf-8").replace("__DATA__", text)
    return hlava + '</head><body><div class="container">' + sekce + "</div>" + editor + "</body></html>"


class Obsluha(BaseHTTPRequestHandler):
    repa, zive = [], {}
    zamek = threading.Lock()   # dvě uložení najednou by se v gitu srazila
    prepocet, krok = Prepocet(), ""

    def odpovez(self, kod, typ, telo):
        self.send_response(kod)
        self.send_header("Content-Type", typ + "; charset=utf-8")
        self.send_header("Content-Length", str(len(telo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(telo)

    def mistni(self):
        """Ochrana před cizí stránkou v prohlížeči: jen dotazy adresované přímo sem."""
        return self.headers.get("Host") in ("127.0.0.1:%d" % PORT, "localhost:%d" % PORT)

    def do_GET(self):
        if not self.mistni():
            return self.odpovez(403, "text/plain", b"")
        if self.path == "/":
            data = data_editoru(nacti_nastaveni(), self.zive, self.repa)
            data["skin"] = precti_skin((projekty.KOREN / "index.html").read_text(encoding="utf-8"))
            data["neodeslano"] = neodeslane(projekty.KOREN)
            html = stranka(data)
            return self.odpovez(200, "text/html", html.encode("utf-8"))
        if self.path == "/stav":
            stav = dict(self.prepocet.stav(), krok=self.krok)
            return self.odpovez(200, "application/json", json.dumps(stav, ensure_ascii=False).encode("utf-8"))
        soubor = projekty.KOREN / self.path[1:]
        if self.path in SOUBORY and soubor.is_file():
            return self.odpovez(200, SOUBORY[self.path], soubor.read_bytes())
        obrazek = (projekty.KOREN / self.path[1:]).resolve()   # náhled skinů potřebuje obrázky
        if obrazek.suffix == ".svg" and (projekty.KOREN / "img") in obrazek.parents and obrazek.is_file():
            return self.odpovez(200, "image/svg+xml", obrazek.read_bytes())
        self.odpovez(404, "text/plain", b"")

    def do_POST(self):
        puvod = self.headers.get("Origin")
        if (not self.mistni() or self.path != "/ulozit"
                or self.headers.get("Content-Type") != "application/json"
                or puvod not in (None, "http://" + self.headers.get("Host"))):
            return self.odpovez(403, "application/json", b"{}")
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with self.zamek:
                novy = uloz_do_nastaveni(nacti_nastaveni(), data)
                zapis_skin(data["skin"])
                zapis(novy)
                vysledek = {}
                try:
                    Obsluha.krok = "Odesílám na GitHub…"
                    odeslat(projekty.KOREN)
                except (RuntimeError, OSError, subprocess.SubprocessError) as chyba:
                    vysledek = {"neodeslano": str(chyba)}
                else:
                    try:
                        Obsluha.krok = "Čekám, až se web nasadí…"
                        pockat_na_nasazeni(projekty.KOREN)
                        self.prepocet.spust()
                    except (RuntimeError, OSError, subprocess.SubprocessError) as chyba:
                        vysledek = {"nevygenerovano": str(chyba)}
        except (ValueError, KeyError, TypeError, OSError) as chyba:
            Obsluha.krok = ""
            telo = json.dumps({"chyba": str(chyba)}, ensure_ascii=False).encode("utf-8")
            return self.odpovez(400, "application/json", telo)
        Obsluha.krok = ""
        self.odpovez(200, "application/json", json.dumps(vysledek, ensure_ascii=False).encode("utf-8"))

    def log_message(self, *args):
        pass


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Obsluha)
    print("Načítám projekty z GitHubu…")
    Obsluha.repa = seznam_rep(set(nacti_nastaveni().get("skryt", [])))
    with urllib.request.urlopen(urllib.request.Request(ZIVA_DATA, headers={"User-Agent": "vyber-projektu"}), timeout=20) as odpoved:
        Obsluha.zive = json.load(odpoved)
    adresa = "http://127.0.0.1:%d/" % PORT
    print("Stránka běží na " + adresa + " (ukončíš Ctrl+C)")
    if "--bez-prohlizece" not in sys.argv:
        webbrowser.open(adresa)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
