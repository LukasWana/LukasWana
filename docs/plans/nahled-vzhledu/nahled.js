// Náhled tří směrů (jen scratchpad)
(function () {
  var h = document.documentElement, q = new URLSearchParams(location.search);
  var hod = new Date().getHours();
  h.dataset.smer = q.get('smer') || 'a';
  h.dataset.cas = q.get('cas') || (hod < 5 || hod >= 21 ? 'noc' : hod < 9 ? 'svitani' : hod < 17 ? 'den' : 'zapad');

  // kruhové prolnutí od místa kliknutí
  var x = innerWidth - 80, y = 30;
  addEventListener('pointerdown', function (e) { x = e.clientX; y = e.clientY; }, true);
  window.prechod = function (zmen) {
    if (h.dataset.smer === 'nyni' || !document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) return zmen();
    document.startViewTransition(zmen).ready.then(function () {
      var r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      h.animate({ clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + r + 'px at ' + x + 'px ' + y + 'px)'] },
        { duration: 650, easing: 'cubic-bezier(.4,0,.2,1)', pseudoElement: '::view-transition-new(root)' });
    });
  };

  // stíny listí pro Přírodu (pevné semínko)
  var s = 11, n = function () { s = (s * 16807) % 2147483647; return s / 2147483647; }, list = '';
  for (var i = 0; i < 170; i++) {
    var lx = 1000 - Math.pow(n(), 1.7) * 700, ly = Math.pow(n(), 1.7) * 800;
    if (i % 2) lx = n() * 330, ly = 1000 - n() * 380;
    list += '<ellipse cx="' + lx + '" cy="' + ly + '" rx="' + (16 + n() * 30) + '" ry="' + (7 + n() * 11) + '" transform="rotate(' + (n() * 180) + ' ' + lx + ' ' + ly + ')" opacity="' + (.08 + n() * .16) + '"/>';
  }
  var listi = 'url("data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" preserveAspectRatio="none" fill="#3f5a22">' + list + '</svg>') + '") center/100% 100%';

  var svetlo = document.createElement('div');
  svetlo.id = 'svetlo';
  var lista = document.createElement('div');
  lista.id = 'smery';
  var volby = [['smer', 'nyni', 'Teď'], ['smer', 'a', 'A Dotažené'], ['smer', 'b', 'B Denní světlo'], ['smer', 'c', 'C Materiály'],
    ['cas', 'svitani', 'svítání'], ['cas', 'den', 'den'], ['cas', 'zapad', 'západ'], ['cas', 'noc', 'noc']];
  lista.innerHTML = volby.map(function (v, i) {
    return (i === 4 ? '<span class="oddel cas"></span>' : '') + '<button class="' + v[0] + '" data-k="' + v[0] + '" data-v="' + v[1] + '">' + v[2] + '</button>';
  }).join('');
  document.body.append(svetlo, lista);

  function obnov() {
    svetlo.style.background = h.dataset.smer === 'c' && h.dataset.skin === 'priroda' ? listi : '';
    lista.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', h.dataset[b.dataset.k] === b.dataset.v); });
  }
  lista.addEventListener('click', function (e) {
    e.stopPropagation();
    var b = e.target.closest('button');
    if (b) window.prechod(function () { h.dataset[b.dataset.k] = b.dataset.v; obnov(); });
  });
  new MutationObserver(obnov).observe(h, { attributes: true, attributeFilter: ['data-skin', 'data-rezim', 'data-smer', 'data-cas'] });
  obnov();
})();
