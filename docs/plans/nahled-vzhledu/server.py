"""Postaví kopii webu s náhledem směrů a servíruje ji bez cache."""
import http.server, pathlib, shutil, tempfile, functools

repo = pathlib.Path("C:/work/projects/LukasWana")
tool = pathlib.Path(__file__).resolve().parent
web = pathlib.Path(tempfile.gettempdir()) / "lukaswana-nahled"
shutil.copytree(repo, web, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns(".git", "tools", "tests", "docs", "deploy", ".github", "__pycache__"))
for f in ("nahled.css", "nahled.js"):
    shutil.copy(tool / f, web / f)

def nahrad(soubor, stare, nove):
    p = web / soubor
    t = p.read_text(encoding="utf-8")
    assert t.count(stare) == 1, (soubor, stare, t.count(stare))
    p.write_text(t.replace(stare, nove), encoding="utf-8", newline="")

nahrad("index.html", "</head>", '<link rel="stylesheet" href="nahled.css"></head>')
nahrad("index.html", "</body>", '<script src="nahled.js"></script></body>')
nahrad("skin.js", "    pouzij();\n  });\n\n  document.addEventListener('click'",
       "    window.prechod ? window.prechod(pouzij) : pouzij();\n  });\n\n  document.addEventListener('click'")

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def log_message(self, *a):
        pass

print("http://127.0.0.1:30021/", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", 30021), functools.partial(H, directory=str(web))).serve_forever()
