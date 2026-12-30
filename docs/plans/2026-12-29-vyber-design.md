# Výběr projektů do tří sekcí webu — návrh

## Zadání (29. 12.)
Stránka v projektu se seznamem repozitářů, ze kterého se vybírá obsah tří sekcí; vybrané se ukazují na webu.

## Rozhodnutí uživatele (29. 12.)
- Sekce: „Na čem pracuju“, box „Domácí server“, „Starší projekty“.
- Stránka běží jen lokálně na PC (žádné přihlášení ani služba na serveru).
- „Na čem pracuju“ = jen ruční výběr; nový projekt se sám neobjeví.
- V boxu „Domácí server“ se vybírá z repozitářů `asus-server-*`, ke každému název a popis.

## Návrh (schválený a implementovaný)
- `python tools/vyber.py`: server ze standardní knihovny na 127.0.0.1, port z `C:\work\ports.md` (zapsat před spuštěním).
  Repa načte za běhu přes `gh auth token` a `projekty.api` (vlastní, bez forků). Token i seznam jen v paměti.
  Uloží jen `projekty.json` (LF, `newline=''`); commit a push zvlášť.
- Repo patří nejvýš do jedné sekce. Box nabízí jen `asus-server-*`, ostatní dvě sekce ostatní repa.
- `projekty.json`: nové `na_cem_pracuju` (seznam karet), nejvýš 8 (barev v `PALETA` je 8). `starsi` beze změny tvaru.
  Aplikace boxu dostanou volitelné `repa`. Editor zachová, co needituje (`repa`, `web`, `odkazy`, `barva`, `automaty`).
- `sestav`: je-li `na_cem_pracuju`, karty jsou přesně z něj (i bez práce za 12 týdnů); `max_aktivnich` a `doplnit`
  se pro ně nepoužijí. Bez klíče staré chování. `projekty.js` beze změny.
- Počáteční výběr = co je právě na **živém** webu (`https://lukaswana.github.io/web/data/projekty.generated.json`,
  29. 12. večer: 8 karet), aby první push nic nezměnil. Na to test. `data/` v tomto repu je zastaralá, nepoužívat.
- **Vzhled editoru (požadavek uživatele 29. 12., tabulka i jiné rozložení odmítnuty):** stejné rozložení jako web
  (`style.css`, `skiny.css`, `karta` a `boxSamostatny` z `projekty.js`), navíc na kartě ✎ ← ✕, dlaždice
  „+ Přidat projekt“ s hledáním a dole lišta s „Uložit“. Žádné tabulky ani technické pojmy.
  Uživatel rozložení schválil („tohle je lepší“): ✎ zelené (#1e7d32), ✕ červené (#c62828). Schválená podoba
  editoru: `tools/vyber.html` (`__DATA__` = data doplní server).
- Šest dnešních aplikací boxu nemá vazbu na repo: zůstanou jako nenavázané položky, navázat jde v editoru (neodhadovat).
- Zaškrtnuté repo bez commitu nebo uvedené v `skryt.txt` na serveru se neukáže; editor na to zatím neupozorňuje.
- `deploy.yml` už vyřazuje `tools` i `projekty.json`, stránka se na web nedostane.

## Spojování projektů do jedné karty (požadavek uživatele 29. 12., např. EmailRator + GEmailRator)
- V ✎: „Spojené do této karty“ + výběr dalšího projektu; spojený ztratí vlastní kartu. Platí pro „Na čem pracuju“
  i „Starší projekty“.
- Místo `na_cem_pracuju: [repo]` je to seznam karet `{nazev, popis, repa: [...], web, odkazy, barva}` (stejný tvar
  jako `starsi`). `sestav` sečte commity všech rep karty (graf, dny práce, poslední práce); v náhledu je součet
  jen přibližný. Jména všech spojených rep budou ve veřejném `projekty.json`.

- „Uložit“ musí dát výraznou zpětnou vazbu (požadavek uživatele 29. 12.): hláška nad lištou „Uloženo“, nebo chyba
  s důvodem; během ukládání neaktivní tlačítko.

## Stav (29. 12.)
- Uživatel schválil („dodelej to takhle je to ok“), i veřejná jména vybraných a spojených rep v `projekty.json`.
- Hotovo: `python tools/vyber.py` (http://127.0.0.1:30020/, port v `C:/work/ports.md`), stránka `tools/vyber.html`,
  `sestav` čte `na_cem_pracuju`. Klíč vznikne prvním uložením; do té doby web funguje automaticky jako dřív.
- Ověřeno: `pytest -q tests` 97 passed, `node --test tests/*.js` 19 pass; v headless Chrome spojení 8→7, Zrušit
  zpět na 8, Uložit zapsalo spojenou kartu; uložení beze změny dalo z generátoru stejné názvy, barvy a aplikace
  jako živý web. Testovací zápisy do `projekty.json` vráceny.
- Doplněno: nabídky ukazují jen volné projekty (spojit dvě karty = jednu nejdřív ✕); „Uložit na web“ commitne
  `projekty.json` a pushne `main` (pokyn uživatele 29. 12.), tedy i dřívější neodeslané commity. `pytest` 100 passed.
- Uživatel už výběr jednou uložil (commitnutý lokálně).

## Doplněno později 29. 12.
- „Uložit na web“: commit + push, počká na Action, pak přes ssh spustí `tools/sync.sh`. **Celý řetěz se skutečným
  serverem z tlačítka zatím nevyzkoušen.** (Uzavřeno 29. 12. večer: uložení adf61dd prošlo, viz níž.)
- github.io/web **zrušeno** (pokyn uživatele): Pages repa `LukasWana/web` vypnuté (404). Repo `web` zůstává, čte ho
  `lukaswana.kolodej.date`. Nemazat.
- Výchozí skin: volba v editoru → `data-vychozi-skin` na `<html>` v index.html; kdo si skin vybral sám, má svůj.
- `pytest -q tests` 105 passed, `node --test tests/*.js` 20 pass.

- „NEULOŽENO: Failed to fetch“ (29. 12. večer): editor neběžel, session ho při úklidu ukončila, zatímco měl uživatel
  stránku otevřenou. Editor pro uživatele spouštět odpojeně (`Start-Process`) a neukončovat ho bez jeho pokynu.

- První skutečné uložení z tlačítka (29. 12., commit adf61dd) prošlo: Action i přepočet na serveru (20:37:41 až 20:44:18).
  Přepočet trvá přes 6 minut, editor ho proto spouští ve vlastním vlákně (`nohup flock`, zámek jako cron).
- Editor má nadpis „Editor Lukáš Wana“.

- Požadavek uživatele: stránka ukazuje, že se něco děje (kolečko, krok, čas; `GET /stav`), a „Uložit na web“ je vidět
  jen při změně nebo když se uložený výběr liší od `origin/main`. Ověřeno testy a headless Chrome se zaslepeným
  serverem. ~~Skutečné uložení s novým ukazatelem zatím neproběhlo.~~ Proběhlo 29. 12. (commit 71cc88e): Action
  success, přepočet 20:51:17 až 20:57:40, `GET /stav` potom bez chyby. Vzhled hlášek u uživatele neověřen.

- 30. 12.: repo uvedené v `skryt.txt` na serveru se nezapočítá, ani když je spojené do karty. `Prelude` a `preludecrm`
  ze souboru odebrány (pokyn uživatele, záloha `skryt.txt.bak`); po přepočtu má EmailRator na webu 72 dní místo 69.

## Dny práce a graf za celou dobu projektu (pokyn uživatele 30. 12.)
- Karta i box „Domácí server“: dny práce a graf od prvního commitu po dnešek (všechna repa karty, stejné filtry).
  12 týdnů zůstává jen pro zařazení aktivní/archiv. Pole `od` = první den, `tydny` má proměnnou délku.
- Graf: nejvýš 24 sloupců, sloupec = stejný počet týdnů (`projekty.js`, `graf`).
- Historie se ukládá na serveru v `~/.local/state/lukaswana-web/historie.json` (obsahuje zprávy commitů, nikdy do repa).
  Bez pushe se API nevolá, po pushi se dotáhnou změněné větve, jednou za 7 dní se repo stáhne celé znovu.

## Předávka

```
Projekt LukasWana, c:/work/projects/LukasWana (větev main). Plán: docs/plans/2026-12-29-vyber-design.md,
sekce „Dny práce a graf za celou dobu projektu“.

1. Dny práce a graf od začátku projektu: hotovo a commitnuto, NEPUSHNUTO (čeká na souhlas uživatele).
   Po pushi: počkat na Action, spustit tools/sync.sh na serveru (první běh stahuje vše, lokálně 275 s,
   503 dotazů) a ověřit na lukaswana.kolodej.date EmailRator 93 dní.
2. Editor: zástupce „Editor webu“ na ploše ROG (tools/editor.cmd), port 30020. Běží-li, neukončovat.
3. Token pro hodinový sync platí do 8. 1. 2027 (paměť web-nasazeni.md) - připomenout.
```
