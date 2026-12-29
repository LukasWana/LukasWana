# Vzhled: tři směry vylepšení

Zadání (29. 12.): „najdi nejlepší příklady pro theme na webech a vylepši současné theme, ať jsou úplně ty nejlepší“.

## Stav
- Náhled hotový, **čeká se na výběr uživatele**. Ostrý web se neměnil.
- Spuštění: `python docs/plans/nahled-vzhledu/server.py` → http://127.0.0.1:30021/ (dole lišta Teď / A / B / C).
- **A Dotažené:** opar a barvy karet z akcentu (Tasky 4 a 5 ze `2026-10-11-skiny-zuzeni.md`), kruhové prolnutí
  od místa kliknutí (View Transitions, vypnuté při omezeném pohybu).
- **B Denní světlo:** A + barva a směr světla podle hodin (svítání, den, západ, noc).
- **C Materiály:** A + motiv mění tvar, texturu a pohyb (Inkoust tuš, Veselé skvrny, Voda sklo a odlesky, Příroda stíny listí).
- Doporučení Claude: C, jemně; výchozí Inkoust zůstává černobílý.
- Ověřeno v Chromu: Starší projekty v C (Inkoust, Voda) čitelné, v B je výchozí Inkoust bez barvy, C na šířce 400 px,
  prolnutí se spustí (`::view-transition-new(root)`), konzole bez chyb. 108 Python + 20 JS zelených.
- Neověřeno: vzhled prolnutí okem, tmavé C u Veselého a Vody, telefon, měřený kontrast textu pod vrstvou světla.
- Po výběru: návrh → úpravy `style.css` / `skiny.css` s testy (dnes 108 Python zelených), Tasky 7 a 8 ze zúžení, port 30021 uvolnit.

## Zjištěno cestou
- 29. 12.: https://lukaswana.github.io/web/ vrací **404** (`gh api repos/LukasWana/web` → `has_pages: false`, poslední
  Pages build 19:29 selhal). https://lukaswana.kolodej.date/ vrací 200. Příčina neznámá, nic neměněno.

## Zdroje příkladů (každý ✓1, čteno přes subagenta)
- mxb.dev/blog/color-theme-switcher/ — motivy jako sady tokenů, ve výběru vzorky barev.
- blog.tomaszgil.me/rebuilding-my-personal-website-2025-edition — šest motivů podle fází dne.
- alistairshepherd.uk — přepínač podle denní doby.
- akashhamirwasia.com (článek o View Transitions) — kruhové odhalení od přepínače.

## Předávka

```
Skills: superpowers:brainstorming.

Projekt LukasWana, c:/work/projects/LukasWana (větev main). Plán: docs/plans/2026-12-29-vzhled-smery.md (Stav, Zjištěno cestou).

1. Získat od uživatele výběr směru A / B / C (náhled: python docs/plans/nahled-vzhledu/server.py, port 30021).
2. Zeptat se na github.io/web: vrací 404, Pages na repu web jsou vypnuté. Bez souhlasu nezapínat.
3. Z předávky 2026-12-29-vyber-design.md: zeptat se, jestli hlášky editoru viděl(a) správně; běží-li editor
   na portu 30020, neukončovat (po změně tools/vyber.py restart).
4. Lokální commity nejsou pushnuté; odejdou i dalším uložením z editoru (včetně souborů náhledu, docs se nenasazují).
5. Token pro hodinový sync platí do 8. 1. 2027 (paměť web-nasazeni.md) — připomenout.

Push = živý web, jen po schválení uživatele.
```
