# Vzhled: tři směry vylepšení

Zadání (29. 12.): „najdi nejlepší příklady pro theme na webech a vylepši současné theme, ať jsou úplně ty nejlepší“.

## Stav
- **Směr C je živě** na https://lukaswana.kolodej.date/ (push schválen 29. 12. „ok“, Action success, 7 souborů
  na webu shodných md5 s HEAD `1d5f652`).
- Obsah: materiály motivů (`skiny.css` konec, masky `img/{tus,hladina,listi}.svg` z `tools/materialy.py`), textura
  leží **pod obsahem** (v náhledu ležela přes něj; změněno kvůli kontrastu), kruhové prolnutí (`skin.js` `prolni`),
  Tasky 4, 5, 7, 8 ze `2026-10-11-skiny-zuzeni.md`. Testy 114 Python + 20 JS zelených.
- Ověřeno v Chromu: Veselé, Voda, Příroda světlé; Příroda a Inkoust tmavé; Inkoust světlý; šířka 400 px bez
  vodorovného posuvníku (Voda tmavá); prolnutí se spustí, konzole bez chyb.
- Klik během prolnutí se ztratí (stránka ho nepřijímá), panel už nezavře (opraveno po commitu `2c13e27`).
- Neověřeno: střed kruhu při CSS zoomu (okna ≥ 1540 px), prolnutí okem, telefon, měřený kontrast, Veselé a Voda tmavé na plné šířce, velké monitory (CSS zoom).
- Náhled tří směrů je jen v historii (`b2ab5f4`, `docs/plans/nahled-vzhledu/`).

## Proč uživatel po nasazení nový vzhled neviděl (29. 12.)
- Příčina (odvozeno, prohlížeč uživatele nečten): CSS/JS/SVG jdou s `Cache-Control: max-age=14400` (Cloudflare přepisuje
  `no-cache` z nginx), takže dřív stažená kopie platí až 4 h. Edge je v pořádku (plain URL = HEAD md5, subagent).
- Ověření `?v=náhodné` v této session bylo pro tohle **neplatné**: cache obchází. Snímek živého webu po nasazení ukazoval
  staré karty a byl mylně vzat jako v pořádku.
- Hned: Ctrl+F5. Trvale (neprovedeno, čeká na uživatele): v `.github/workflows/deploy.yml` doplnit `?v=<sha>` k CSS/JS
  v `index.html` a k `url(img/…)` v CSS; nebo v Cloudflare „Respect Existing Headers“. Změna `deploy/nginx.conf` nepomůže.

## Rozhodnutí
- Směr C mění dřívější rozhodnutí „karty bez rámečku s oblými rohy“: Inkoust má rámeček 1,5 px, rohy 2 px a plný
  stín, Voda jemný rámeček (souhlas uživatele s C, náhled to ukazoval).
- GitHub Pages repa `web` jsou **vypnuté záměrně** (uživatel 29. 12.): web je jen na https://lukaswana.kolodej.date/
  (Cloudflare). 404 na lukaswana.github.io/web/ je v pořádku; repo `web` dál krmí kontejner `lukaswana-web`.

## Zdroje příkladů (každý ✓1, čteno přes subagenta)
- mxb.dev/blog/color-theme-switcher/ — motivy jako sady tokenů, ve výběru vzorky barev.
- blog.tomaszgil.me/rebuilding-my-personal-website-2025-edition — šest motivů podle fází dne.
- alistairshepherd.uk — přepínač podle denní doby.
- akashhamirwasia.com (článek o View Transitions) — kruhové odhalení od přepínače.

## Předávka

```
Skills: superpowers:systematic-debugging (jen když se ve vzhledu něco rozbije).

Projekt LukasWana, c:/work/projects/LukasWana (větev main). Plán: docs/plans/2026-12-29-vzhled-smery.md (Stav, Rozhodnutí).

1. Vzhled C je živě (Stav). Commit s touto předávkou je jen lokální (docs, na web se nenasazují).
0. Zeptat se, jestli po Ctrl+F5 vzhled vidí, a nabídnout trvalou opravu cache (viz sekce Proč…).
2. Nechat uživatele projít motivy a doladit sílu textur (opacity u body::before na konci skiny.css).
3. Z předávky 2026-12-29-vyber-design.md: zeptat se, jestli hlášky editoru viděl(a) správně; běží-li editor
   na portu 30020, neukončovat (po změně tools/vyber.py restart).
4. Server náhledu je zastavený, port 30021 volný.
5. Token pro hodinový sync platí do 8. 1. 2027 (paměť web-nasazeni.md) — připomenout.

Push = živý web, jen po schválení uživatele.
```
