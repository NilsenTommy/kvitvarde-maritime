(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); }, all = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var norm = function (s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };
  var terms = function (s) { return norm(s).split(/\s+/).filter(Boolean); };
  var menu = $('.menu');
  menu.onclick = function () { menu.setAttribute('aria-expanded', menu.getAttribute('aria-expanded') !== 'true'); };
  // the list of categories beside a category starts closed on a phone
  var side = $('.side'); if (side && matchMedia('(max-width:900px)').matches) side.open = false;

  // filter the cards or signs on this page
  var narrow = $('[data-narrow]');
  if (narrow) {
    var cards = all('.shelf .item, .signs figure').map(function (el) { return [el, norm(el.textContent)]; });
    narrow.oninput = function () {
      var t = terms(narrow.value), n = 0;
      cards.forEach(function (c) { var ok = t.every(function (x) { return c[1].indexOf(x) >= 0; }); c[0].hidden = !ok; n += ok; });
      all('.group').forEach(function (g) { g.hidden = !$('figure:not([hidden]), .item:not([hidden])', g); });
      $('.none').hidden = n > 0;
    };
  }

  // the finder over all products
  var form = $('.finder'); if (!form) return;
  var old = { bridge: 'bridge', machinery: 'propulsion', propulsion: 'propulsion', mooring: 'deck', cargo: 'cargo', wind: 'propulsion', safety: 'safety', light: 'lights' }[location.hash.slice(1)];
  if (old) { location.replace(old + '/index.html'); return; }
  var STEP = 48, data, hits = [], shown = 0, box = $('#results'), grid = $('.grid', box), more = $('#more'), F = form.elements;
  var load = function () { return data || (data = fetch('../assets/catalogue.json').then(function (r) { if (!r.ok) throw r; return r.json(); }).catch(function (e) { data = null; throw e; })); };
  function add() {
    hits.slice(shown, shown += STEP).forEach(function (h) {
      var a = document.createElement('a'), i = new Image(), b = document.createElement('b'), s = document.createElement('span'), p = h[1];
      a.className = 'item'; a.href = p[0] + '.html'; i.loading = 'lazy'; i.width = 780; i.height = 530; i.alt = ''; i.src = '../assets/img/models/' + p[0] + '.webp';
      b.textContent = p[1]; s.textContent = p[2] + ', ' + (p[5] || p[4]); a.append(i, b, s); grid.append(a);
    });
    more.hidden = shown >= hits.length;
  }
  var run = 0;
  function go() {
    var q = F.q.value.trim(), line = F.line.value, dept = F.dept.value, on = q || line || dept, me = ++run;
    var u = new URLSearchParams(); if (q) u.set('q', q); if (line) u.set('line', line); if (dept) u.set('dept', dept);
    history.replaceState(0, '', location.pathname + (on ? '?' + u : ''));
    box.hidden = !on; $('#browse').hidden = $('#all').hidden = !!on; if (!on) return;
    load().then(function (d) {
      if (me !== run) return;
      var t = terms(q); hits = [];
      d.items.forEach(function (p) {
        var c = d.cats[p[3]]; if ((line && (c[2] === 'today' && p[5] ? 'period' : c[2]) !== line) || (dept && c[1] !== dept)) return;
        var name = norm(p[1]), rest = norm([p[0], p[2], p[6], c[0]].join(' ')), score = 0;
        for (var i = 0; i < t.length; i++) {
          var at = name.indexOf(t[i]);
          if (at >= 0) score += at === 0 ? 4 : /\W/.test(name[at - 1]) ? 3 : 1; else if (rest.indexOf(t[i]) >= 0) score += .5; else return;
        }
        hits.push([score, p]);
      });
      if (t.length) hits.sort(function (a, b) { return b[0] - a[0]; });
      $('#count').textContent = hits.length ? hits.length.toLocaleString('en') + (hits.length === 1 ? ' product' : ' products') : 'No products match. Try a shorter word, or choose All in the lists above.';
      grid.textContent = ''; shown = 0; add();
    }).catch(function () { if (me === run) $('#count').textContent = 'The product list could not be loaded. Check the connection and try again.'; });
  }
  var u = new URLSearchParams(location.search); F.q.value = u.get('q') || ''; F.line.value = u.get('line') || ''; F.dept.value = u.get('dept') || '';
  if (!F.line.value) F.line.value = ''; if (!F.dept.value) F.dept.value = '';
  form.oninput = go; form.onsubmit = function (e) { e.preventDefault(); go(); F.q.blur(); }; more.onclick = add; go();
})();
