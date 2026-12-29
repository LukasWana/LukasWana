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
- Hned: Ctrl+F5. Trvalá oprava **nasazená** (`edcea90`, 29. 12. 22:06, živé `/` odkazuje na `?v=`): `tools/verze.py` v Action doplní `?v=<otisk>` k CSS/JS
  a `url(img/…)` (114+3 = 117 testů Python, 20 JS zelených; zkouška na kopii 33 odkazů).
- Po nasazení se živé CSS **nebude** shodovat md5 se zdrojem; porovnávat s výstupem `verze.py` nad kopií.
- Druhé zpoždění: server bere repo `web` jen přes `sync.sh` (v :17) nebo ručně.

- Po nasazení uživatel „nevidím“: web v Chromu načítal nové CSS, ale textury jsou slabší než ve schváleném náhledu
  (`b2ab5f4` → živě: Inkoust světlý .13 → .045, tmavý .05 → .045, Voda .2/.14 → .2, Příroda .55/.3 → .24). Pak „už to vidím“;
  neověřeno, zda ne díky zkušebnímu .13 vloženému jen do záložky (tmavý Inkoust).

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

Projekt LukasWana, c:/work/projects/LukasWana (větev main). Plán: docs/plans/2026-12-29-vzhled-smery.md (Stav, Proč…).

1. Verze v odkazech (cache) jsou živě. Commit s touto předávkou je jen lokální.
2. Zeptat se, jestli chce textury silnější podle schváleného náhledu (hodnoty viz „Proč…“; skiny.css body::before).
3. Zeptat se na hlášky editoru (předávka 2026-12-29-vyber-design.md); běžící editor na 30020 neukončovat.
4. Token pro hodinový sync platí do 8. 1. 2027 (paměť web-nasazeni.md) — připomenout.

Push = živý web, jen po schválení uživatele.
```
