/* Sekce „Na čem pracuju“: vykreslí data/projekty.generated.json (tools/projekty.py). */
(function () {
  'use strict';

  var DEN = 86400000;

  function dnyOd(datum, dnes) {
    var dnesUtc = Date.UTC(dnes.getFullYear(), dnes.getMonth(), dnes.getDate());
    return Math.round((dnesUtc - Date.parse(datum + 'T00:00:00Z')) / DEN);
  }

  function pred(datum, dnes) {
    var d = dnyOd(datum, dnes);
    if (d <= 0) return 'dnes';
    if (d === 1) return 'včera';
    if (d < 7) return 'před ' + d + ' dny';
    var t = Math.floor(d / 7);
    if (d < 30) return t === 1 ? 'před týdnem' : 'před ' + t + ' týdny';
    var m = Math.floor(d / 30);
    if (m < 12) return m === 1 ? 'před měsícem' : 'před ' + m + ' měsíci';
    var r = Math.floor(d / 365);
    return r <= 1 ? 'před rokem' : 'před ' + r + ' lety';
  }

  function dniPrace(n) {
    if (n === 1) return '1 den práce';
    if (n >= 2 && n <= 4) return n + ' dny práce';
    return n + ' dní práce';
  }

  function esc(s) {
    var mapa = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
    return String(s).replace(/[&<>"']/g, function (z) { return mapa[z]; });
  }

  function datumCesky(iso) {
    var c = iso.split('-');
    return Number(c[2]) + '. ' + Number(c[1]) + '. ' + c[0];
  }

  // „aktualizovano“ z tools/projekty.py: UTC s minutami (2026-10-11T12:17Z) → pražský čas; starší data jen datum
  function aktualizovano(s) {
    if (s.indexOf('T') < 0) return datumCesky(s);
    var casti = {};
    new Intl.DateTimeFormat('cs-CZ', { timeZone: 'Europe/Prague', year: 'numeric', month: 'numeric', day: 'numeric',
      hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date(s)).forEach(function (c) {
      casti[c.type] = c.value;
    });
    return casti.day + '. ' + casti.month + '. ' + casti.year + ' v ' + casti.hour + ':' + casti.minute;
  }

  // Historie projektu může mít stovky týdnů: nejvýš 24 sloupců, každý za stejný počet týdnů (nejstarší může být kratší).
  function graf(vsechny) {
    var po = Math.max(1, Math.ceil(vsechny.length / 24));
    var tydny = [];
    for (var konec = vsechny.length; konec > 0; konec -= po) {
      tydny.unshift(vsechny.slice(Math.max(0, konec - po), konec).reduce(function (a, b) { return a + b; }, 0));
    }
    var krok = tydny.length > 12 ? 6 : 8;
    var max = Math.max.apply(null, tydny.concat([1]));
    var sirka = tydny.length * krok - 2;
    var sloupky = tydny.map(function (n, i) {
      if (!n) return '';   // prázdný týden nekreslit: v tmavém režimu by vyšel jako čárkovaná linka
      var v = Math.max(3, Math.round(n / max * 24));
      return '<rect x="' + i * krok + '" y="' + (24 - v) + '" width="' + (krok - 2) + '" height="' + v + '" fill="currentColor"/>';
    }).join('');
    return '<svg class="projekty-graf" viewBox="0 0 ' + sirka + ' 24" width="' + sirka + '" height="24" role="img"' +
      ' aria-label="Commity po ' + (po > 1 ? po + ' ' : '') + 'týdnech, nejstarší první: ' + tydny.join(', ') + '">' + sloupky + '</svg>';
  }

  function karta(k, dnes) {
    var odkaz = k.url ? '<a class="projekty-odkaz" href="' + esc(k.url) + '" target="_blank" rel="noopener"' +
      ' aria-label="' + esc(k.nazev) + ' na GitHubu">↗</a>' : '';
    // Živý web: odkaz roztažený přes celou kartu (CSS), odkaz na GitHub leží nad ním.
    var web = k.web ? '<a class="projekty-web" href="' + esc(k.web) + '" target="_blank" rel="noopener"' +
      ' aria-label="' + esc(k.nazev) + ' – web"></a>' : '';
    // Další odkazy (App Store, Google Play, nápověda): vlastní řádek nad patičkou, nad odkazem přes kartu.
    var dalsi = (k.odkazy || []).map(function (o) {
      return '<a class="projekty-dalsi" href="' + esc(o.url) + '" target="_blank" rel="noopener">' +
        esc(o.nazev) + ' ↗</a>';
    }).join('');
    // Barva z banneru (tools/projekty.py, PALETA): jen název z malých písmen, jinak nic.
    var barva = /^[a-z]+$/.test(k.barva || '') ? ' projekty-barevna barva-' + k.barva : '';
    return '<article class="projekty-karta' + (k.web ? ' projekty-karta-web' : '') + barva + '">' + web +
      '<header><h3>' + esc(k.nazev) + '</h3>' +
      (k.jazyk ? '<span class="projekty-jazyk">' + esc(k.jazyk) + '</span>' : '') + '</header>' +
      (k.popis ? '<p class="projekty-popis">' + esc(k.popis) + '</p>' : '') +
      (k.stitky ? '<p class="projekty-stitky">' + k.stitky.map(esc).join(' · ') + '</p>' : '') +
      (k.tydny ? '<div class="projekty-aktivita">' + graf(k.tydny) + '<span>' + dniPrace(k.dni_prace) +
        '</span></div>' : '') +
      (dalsi ? '<p class="projekty-odkazy">' + dalsi + '</p>' : '') +
      '<footer><time datetime="' + esc(k.posledni) + '" title="' + datumCesky(k.posledni) + '">naposledy ' +
      pred(k.posledni, dnes) + '</time>' + odkaz + '</footer>' +
      '</article>';
  }

  // Projekt s vlastním boxem přes celý řádek (Domácí server): seznam vybraných aplikací.
  function boxSamostatny(b, dnes) {
    var aplikace = (b.aplikace || []).map(function (a) {
      return '<li><h4>' + esc(a.nazev) + '</h4>' + (a.popis ? '<p>' + esc(a.popis) + '</p>' : '') + '</li>';
    }).join('');
    var aktivita = b.tydny ? '<div class="projekty-aktivita">' + graf(b.tydny) +
      '<span>' + dniPrace(b.dni_prace) + '</span></div>' : '';
    return '<article class="projekty-karta projekty-box">' +
      '<header><div><h3>' + esc(b.nazev) + '</h3>' +
      (b.popis ? '<p class="projekty-popis">' + esc(b.popis) + '</p>' : '') + '</div>' + aktivita + '</header>' +
      (aplikace ? '<ul class="projekty-aplikace">' + aplikace + '</ul>' : '') +
      (b.posledni ? '<footer><time datetime="' + esc(b.posledni) + '" title="' + datumCesky(b.posledni) +
        '">naposledy ' + pred(b.posledni, dnes) + '</time></footer>' : '') +
      '</article>';
  }

  // Motiv Veselé (skiny.css): Starší projekty mají jeden přechod shora dolů přes celou mřížku (pokyn 2026-10-11).
  // Karta neví, kde v mřížce leží, proto dostane výřez: --prechod-h = výška mřížky, --prechod-y = odsazení karty
  // od vršku mřížky. Bez JS (nebo před prvním měřením) má každá karta celý přechod sama.
  function prechodPresKarty(grid) {
    var g = grid.getBoundingClientRect();
    grid.style.setProperty('--prechod-h', g.height + 'px');
    Array.prototype.forEach.call(grid.children, function (k) {
      k.style.setProperty('--prechod-y', (k.getBoundingClientRect().top - g.top) + 'px');
    });
  }

  // Rozklikávací „Starší projekty“ ukazují jen vybrané starší aplikace (data.starsi) jako karty;
  // zbytek archivu (data.archiv) se na webu neukazuje.
  function vykresli(data, dnes) {
    var aktivni = (data && data.aktivni) || [];
    var samostatne = (data && data.samostatne) || [];
    var starsi = (data && data.starsi) || [];
    if (!aktivni.length && !samostatne.length && !starsi.length) return;
    document.getElementById('projekty-grid').innerHTML =
      aktivni.map(function (k) { return karta(k, dnes); }).join('');
    document.getElementById('projekty-samostatne').innerHTML =
      samostatne.map(function (b) { return boxSamostatny(b, dnes); }).join('');
    if (starsi.length) {
      document.getElementById('projekty-archiv-pocet').textContent = starsi.length;
      var mrizka = document.getElementById('projekty-starsi-grid');
      mrizka.innerHTML = starsi.map(function (k) { return karta(k, dnes); }).join('');
      document.getElementById('projekty-archiv').hidden = false;
      // změří se při rozbalení (mřížka dostane rozměr) i při každé změně šířky a počtu sloupců
      if (window.ResizeObserver) new ResizeObserver(function () { prechodPresKarty(mrizka); }).observe(mrizka);
    }
    if (data.aktualizovano) {
      document.getElementById('projekty-data-k').textContent = 'Aktualizováno ' + aktualizovano(data.aktualizovano);
    }
    document.getElementById('projekty').hidden = false;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { pred: pred, dniPrace: dniPrace, esc: esc, datumCesky: datumCesky, aktualizovano: aktualizovano, graf: graf,
      boxSamostatny: boxSamostatny, karta: karta, prechodPresKarty: prechodPresKarty };
    return;
  }

  fetch('data/projekty.generated.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (data) { vykresli(data, new Date()); })
    .catch(function () { /* sekce zůstane skrytá */ });
})();
