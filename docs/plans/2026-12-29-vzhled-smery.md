# Vzhled: tři směry vylepšení

Zadání (29. 12.): „najdi nejlepší příklady pro theme na webech a vylepši současné theme, ať jsou úplně ty nejlepší“.

## Stav
- **Směr C zapracován** (uživatel 29. 12.: „souhlasim“ s doporučením „C, jemně“). Commit lokálně, **nepushnuto,
  na webu ještě není** — čeká se na souhlas s pushem.
- Obsah: materiály motivů (`skiny.css` konec, masky `img/{tus,hladina,listi}.svg` z `tools/materialy.py`), textura
  leží **pod obsahem** (v náhledu ležela přes něj; změněno kvůli kontrastu), kruhové prolnutí (`skin.js` `prolni`),
  Tasky 4, 5, 7, 8 ze `2026-10-11-skiny-zuzeni.md`. Testy 114 Python + 20 JS zelených.
- Ověřeno v Chromu: Veselé, Voda, Příroda světlé; Příroda a Inkoust tmavé; Inkoust světlý; šířka 400 px bez
  vodorovného posuvníku (Voda tmavá); prolnutí se spustí, konzole bez chyb.
- Klik během prolnutí se ztratí (stránka ho nepřijímá), panel už nezavře (opraveno po commitu `2c13e27`).
- Neověřeno: střed kruhu při CSS zoomu (okna ≥ 1540 px), prolnutí okem, telefon, měřený kontrast, Veselé a Voda tmavé na plné šířce, velké monitory (CSS zoom).
- Náhled tří směrů je jen v historii (`b2ab5f4`, `docs/plans/nahled-vzhledu/`).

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
Skills: superpowers:verification-before-completion (po pushi ověřit živý web).

Projekt LukasWana, c:/work/projects/LukasWana (větev main). Plán: docs/plans/2026-12-29-vzhled-smery.md (Stav, Rozhodnutí).

1. Vzhled C je commitnutý, nepushnutý. Push jen po schválení; pak počkat na Action a na sync na serveru (:17) a ověřit
   https://lukaswana.kolodej.date/ (style.css, skiny.css, img/listi.svg).
2. Nechat uživatele projít motivy a doladit sílu textur (opacity u body::before na konci skiny.css).
3. Z předávky 2026-12-29-vyber-design.md: zeptat se, jestli hlášky editoru viděl(a) správně; běží-li editor
   na portu 30020, neukončovat (po změně tools/vyber.py restart).
4. Uložení z editoru webu pushne i tyto lokální commity (= vzhled se dostane na web).
5. Token pro hodinový sync platí do 8. 1. 2027 (paměť web-nasazeni.md) — připomenout.

Push = živý web, jen po schválení uživatele.
```
