const test = require('node:test');
const assert = require('node:assert');
const p = require('../projekty.js');
const DNES = new Date(2026, 9, 10);

test('pred: dny, týdny, měsíce, roky', () => {
  assert.strictEqual(p.pred('2026-10-10', DNES), 'dnes');
  assert.strictEqual(p.pred('2026-10-09', DNES), 'včera');
  assert.strictEqual(p.pred('2026-10-07', DNES), 'před 3 dny');
  assert.strictEqual(p.pred('2026-10-03', DNES), 'před týdnem');
  assert.strictEqual(p.pred('2026-09-19', DNES), 'před 3 týdny');
  assert.strictEqual(p.pred('2026-09-01', DNES), 'před měsícem');
  assert.strictEqual(p.pred('2026-05-01', DNES), 'před 5 měsíci');
  assert.strictEqual(p.pred('2023-06-01', DNES), 'před 3 lety');
});

test('dniPrace: skloňování', () => {
  assert.strictEqual(p.dniPrace(1), '1 den práce');
  assert.strictEqual(p.dniPrace(3), '3 dny práce');
  assert.strictEqual(p.dniPrace(5), '5 dní práce');
});

test('graf: sloupek jen za týden s prací, popis pro čtečky', () => {
  const svg = p.graf([0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 4]);
  assert.strictEqual((svg.match(/<rect/g) || []).length, 2);
  assert.match(svg, /aria-label="[^"]*0, 1, 0, 4"/);
});

test('graf: dlouhá historie se vejde do karty, commity se sečtou po více týdnech', () => {
  const tydny = new Array(100).fill(1);
  const svg = p.graf(tydny);
  assert.strictEqual((svg.match(/<rect/g) || []).length, 20);   // po 5 týdnech
  assert.match(svg, /width="118"/);
  assert.match(svg, /aria-label="Commity po 5 týdnech, nejstarší první: 5, 5,/);
});

test('graf: zbytek po dělení je v nejstarším sloupci, nejnovější je celý', () => {
  assert.match(p.graf([7].concat(new Array(24).fill(1))), /nejstarší první: 7, 2, 2,/);
});

test('esc: HTML znaky z popisů', () => {
  assert.strictEqual(p.esc('<a href="x">&'), '&lt;a href=&quot;x&quot;&gt;&amp;');
});

test('datumCesky', () => {
  assert.strictEqual(p.datumCesky('2026-10-09'), '9. 10. 2026');
});

test('aktualizovano: datum a čas v pražském čase, starý formát jen datum', () => {
  assert.strictEqual(p.aktualizovano('2026-10-11T12:17Z'), '11. 10. 2026 v 14:17');  // letní čas +2
  assert.strictEqual(p.aktualizovano('2026-12-31T23:05Z'), '1. 1. 2027 v 00:05');   // zimní +1, přes půlnoc
  assert.strictEqual(p.aktualizovano('2026-10-11'), '11. 10. 2026');
});

test('boxSamostatny: aplikace, graf jen při aktivitě', () => {
  const b = { nazev: 'Domácí server', popis: 'služby', posledni: '2026-10-09', dni_prace: 3,
    tydny: [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 4],
    aplikace: [{ nazev: 'Knihy', popis: 'e-knihy' }, { nazev: 'A<b>', popis: 'x' }] };
  const html = p.boxSamostatny(b, DNES);
  assert.strictEqual((html.match(/<li/g) || []).length, 2);
  assert.match(html, /A&lt;b&gt;/);
  assert.match(html, /<svg/);
  assert.match(html, /naposledy včera/);
  const bezAktivity = p.boxSamostatny({ nazev: 'S', posledni: '2025-03-01', aplikace: [] }, DNES);
  assert.doesNotMatch(bezAktivity, /<svg|<ul/);
});

test('karta: bez aktivity (doplněná nebo starší aplikace) nemá graf, má datum', () => {
  const html = p.karta({ nazev: 'ACRS', popis: 'bannery', jazyk: 'Python', posledni: '2026-05-04' }, DNES);
  assert.doesNotMatch(html, /<svg|dní práce|dny práce|den práce/);
  assert.match(html, /naposledy před 5 měsíci/);
  const aktivni = p.karta({ nazev: 'X', posledni: '2026-10-09', dni_prace: 2, tydny: [0, 1] }, DNES);
  assert.match(aktivni, /<svg/);
});

test('karta: živý web proliní celou kartu do nového tabu, GitHub zůstane', () => {
  const html = p.karta({ nazev: 'ZvukStetce.cz', posledni: '2025-11-10', url: 'https://github.com/LukasWana/ZvukStetce.cz',
    web: 'https://zvukstetce.cz/?a=1&b=2' }, DNES);
  assert.match(html, /<article class="projekty-karta projekty-karta-web">/);
  assert.match(html, /<a class="projekty-web" href="https:\/\/zvukstetce.cz\/\?a=1&amp;b=2" target="_blank" rel="noopener"/);
  assert.match(html, /aria-label="ZvukStetce.cz na GitHubu"/);
  const bez = p.karta({ nazev: 'X', posledni: '2025-11-10' }, DNES);
  assert.doesNotMatch(bez, /projekty-web|projekty-karta-web/);
});

test('karta: další odkazy (obchody, nápověda) v patičce vedle webu', () => {
  const html = p.karta({ nazev: 'e-Jídelníček', posledni: '2025-11-10', web: 'https://e-jidelnicek.cz/', odkazy: [
    { nazev: 'App Store', url: 'https://apps.apple.com/us/app/e-j%C3%ADdeln%C3%AD%C4%8Dek/id1618220241' },
    { nazev: 'Google Play', url: 'https://play.google.com/store/apps/details?id=com.altisima.Jidelnicek.org' },
    { nazev: 'Nápověda', url: 'https://doc.e-jidelnicek.cz/' }] }, DNES);
  assert.match(html, /<a class="projekty-web" href="https:\/\/e-jidelnicek.cz\/"/);
  assert.match(html, /<a class="projekty-dalsi" href="https:\/\/apps.apple.com\/us\/app\/e-j%C3%ADdeln%C3%AD%C4%8Dek\/id1618220241" target="_blank" rel="noopener">App Store ↗<\/a>/);
  assert.match(html, /<a class="projekty-dalsi" href="https:\/\/play.google.com\/store\/apps\/details\?id=com.altisima.Jidelnicek.org" target="_blank" rel="noopener">Google Play ↗<\/a>/);
  assert.match(html, /<a class="projekty-dalsi" href="https:\/\/doc.e-jidelnicek.cz\/" target="_blank" rel="noopener">Nápověda ↗<\/a>/);
  const bez = p.karta({ nazev: 'X', posledni: '2025-11-10' }, DNES);
  assert.doesNotMatch(bez, /projekty-dalsi/);
});

test('graf: sloupce s prací v currentColor (barvu dává CSS), prázdné týdny se nekreslí', () => {
  const svg = p.graf([0, 3]);
  assert.strictEqual((svg.match(/<rect/g) || []).length, 1);
  assert.doesNotMatch(svg, /#e2e2e2/);
  assert.match(svg, /<rect x="8" [^>]*fill="currentColor"\/>/);
  assert.doesNotMatch(svg, /#000/);
});

test('karta: barva z banneru jako třída (docs/plans/2026-10-11-barvy-design.md)', () => {
  const html = p.karta({ nazev: 'EmailRator', posledni: '2026-10-09', barva: 'fialova' }, DNES);
  assert.match(html, /^<article class="projekty-karta projekty-barevna barva-fialova">/);
  const web = p.karta({ nazev: 'W', posledni: '2026-10-09', web: 'https://x.cz/', barva: 'azur' }, DNES);
  assert.match(web, /^<article class="projekty-karta projekty-karta-web projekty-barevna barva-azur">/);
  // bez barvy (starší projekty) a s nečekanou hodnotou: žádná třída barvy
  assert.doesNotMatch(p.karta({ nazev: 'X', posledni: '2025-11-10' }, DNES), /barv/);
  assert.doesNotMatch(p.karta({ nazev: 'X', posledni: '2025-11-10', barva: 'x" onclick="y' }, DNES), /barv/);
  // box Domácí server barvu nikdy nemá
  assert.doesNotMatch(p.boxSamostatny({ nazev: 'S', posledni: '2025-03-01', aplikace: [], barva: 'zlata' }, DNES), /barv/);
});

test('prechodPresKarty: výška mřížky na mřížce, odsazení karty od vršku mřížky na kartě', () => {
  const prvek = (top, height) => ({
    vlastnosti: {},
    getBoundingClientRect: () => ({ top, height }),
    style: { setProperty(k, v) { this.owner.vlastnosti[k] = v; } },
  });
  const grid = prvek(500, 640);
  const karty = [prvek(500, 200), prvek(500, 200), prvek(730, 180)];
  [grid, ...karty].forEach((x) => { x.style.owner = x; });
  grid.children = karty;
  p.prechodPresKarty(grid);
  assert.deepStrictEqual(grid.vlastnosti, { '--prechod-h': '640px' });
  assert.deepStrictEqual(karty.map((k) => k.vlastnosti['--prechod-y']), ['0px', '0px', '230px']);
});
