#!/usr/bin/env python3
"""Zveřejní lukaswana.kolodej.date: ingress v tunelu + DNS CNAME. BEZ Cloudflare Access (veřejné portfolio).

Spouští uživatel na asus-server jako root (token Cloudflare čte jen root):
    sudo python3 /home/asus-server/lukaswana-gate/domena.py --suchy   # jen čte
    sudo python3 /home/asus-server/lukaswana-gate/domena.py           # provede
Idempotentní. Token se nevypisuje.
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

SUCHY = "--suchy" in sys.argv
HOST = "lukaswana.kolodej.date"
SLUZBA = "http://lukaswana-web:80"
ACC = "528843b642445bfdcc26e19cb8c3036b"
TUNNEL = "f76879aa-6ded-4b7e-8f84-9e4df16144b6"
BRANA = "/opt/brana"

ENV = dict(r.strip().split("=", 1) for r in open(f"{BRANA}/tajne/.env", encoding="utf-8") if "=" in r)


def api(metoda, cesta, data=None):
    r = urllib.request.Request(
        "https://api.cloudflare.com/client/v4" + cesta, method=metoda,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Authorization": "Bearer " + ENV["CF_API_TOKEN"], "Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(r, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit(f"CHYBA {metoda} {cesta}: HTTP {e.code} {e.read().decode('utf-8', 'replace')[:400]}")
    if not d.get("success"):
        sys.exit(f"CHYBA {metoda} {cesta}: {d.get('errors')}")
    return d["result"]


kod = subprocess.run(
    ["docker", "run", "--rm", "--network", "brana_net", "curlimages/curl", "-s", "-o", "/dev/null",
     "-w", "%{http_code}", f"{SLUZBA}/"], capture_output=True, text=True).stdout.strip()
print("web v síti brana_net:", kod)
if kod != "200":
    sys.exit("STOP: kontejner lukaswana-web neodpovídá 200.")

cesta = f"/accounts/{ACC}/cfd_tunnel/{TUNNEL}/configurations"
konf = api("GET", cesta)
ingress = konf["config"]["ingress"]
if any(i.get("hostname") == HOST for i in ingress):
    print("ingress už existuje")
elif SUCHY:
    print("[suchý] přidal bych", HOST, "->", SLUZBA, "před", ingress[-1])
else:
    zaloha = f"{BRANA}/tunel-config-zaloha-pred-lukaswana-{time.strftime('%Y-%m-%d-%H%M')}.json"
    with open(zaloha, "w", encoding="utf-8") as f:
        f.write(json.dumps(konf, indent=1))
    print("záloha:", zaloha)
    assert ingress[-1].get("service", "").startswith("http_status"), "poslední pravidlo není catch-all"
    ingress.insert(len(ingress) - 1, {"hostname": HOST, "service": SLUZBA})
    api("PUT", cesta, {"config": konf["config"]})
    print("ingress přidán")

zona = api("GET", "/zones?name=kolodej.date")[0]["id"]
zaznam = api("GET", f"/zones/{zona}/dns_records?name={HOST}")
if zaznam:
    print("DNS už existuje:", zaznam[0]["type"], zaznam[0]["content"])
elif SUCHY:
    print("[suchý] vytvořil bych CNAME", HOST, "->", f"{TUNNEL}.cfargotunnel.com (proxied)")
else:
    api("POST", f"/zones/{zona}/dns_records",
        {"type": "CNAME", "name": HOST.split(".")[0], "content": f"{TUNNEL}.cfargotunnel.com", "proxied": True})
    print("CNAME vytvořen")
print("hotovo" + (" (suchý běh, nic se nezměnilo)" if SUCHY else ""))
