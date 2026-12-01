/* Studio pages (Home, Apps, About, Contact) - see tools/build-root.py.
   1. Apps page: search, platform and category filters, kept in the URL so a
      filtered view can be shared or reached from the home page's category
      tiles (/apps/#cat-games).
   2. Every studio page: a one-time offer to switch to the reader's own
      language, written in that language. It never redirects - search engines
      and people who chose a language keep exactly the page they asked for. */
(function () {
  'use strict';

  /* ---------------------------------------------------------- 1. filters */
  var bar = document.getElementById('appsToolbar');
  if (bar) {
    var input = document.getElementById('appSearch');
    var count = document.getElementById('appsCount');
    var empty = document.getElementById('appsEmpty');
    var tiles = Array.prototype.slice.call(document.querySelectorAll('#catalog .app-tile'));
    var sections = Array.prototype.slice.call(document.querySelectorAll('[data-cat-section]'));
    var chips = Array.prototype.slice.call(bar.querySelectorAll('.apps-chip'));
    var segs = Array.prototype.slice.call(bar.querySelectorAll('.apps-seg-btn'));
    var state = { q: '', cat: 'all', platform: 'all' };

    var norm = function (s) {
      s = (s || '').toLowerCase();
      return s.normalize ? s.normalize('NFD').replace(/[̀-ͯ]/g, '') : s;
    };
    tiles.forEach(function (t) { t._s = norm(t.getAttribute('data-search')); });

    var fmt = function (n) {
      return n === 1 ? bar.getAttribute('data-shown-one')
                     : bar.getAttribute('data-shown-n').replace('{n}', n);
    };

    var press = function (list, attr, value) {
      list.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute(attr) === value ? 'true' : 'false'); });
    };

    var writeUrl = function () {
      var p = new URLSearchParams();
      if (state.q) p.set('q', state.q);
      if (state.platform !== 'all') p.set('platform', state.platform);
      var qs = p.toString();
      var hash = state.cat !== 'all' ? '#cat-' + state.cat : '';
      try { history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + hash); } catch (e) { }
    };

    var apply = function (fromUser) {
      var words = norm(state.q).split(/\s+/).filter(Boolean);
      var shown = 0;
      tiles.forEach(function (t) {
        var ok = (state.cat === 'all' || t.getAttribute('data-cat') === state.cat) &&
                 (state.platform === 'all' || t.getAttribute('data-platform') === state.platform) &&
                 words.every(function (w) { return t._s.indexOf(w) !== -1; });
        t.hidden = !ok;
        if (ok) shown++;
      });
      sections.forEach(function (s) {
        s.hidden = !s.querySelector('.app-tile:not([hidden])');
      });
      var filtering = state.q || state.cat !== 'all' || state.platform !== 'all';
      document.body.classList.toggle('js-filtering', !!filtering);
      count.textContent = filtering ? fmt(shown) : '';
      empty.hidden = shown !== 0;
      press(chips, 'data-cat', state.cat);
      press(segs, 'data-platform', state.platform);
      if (fromUser) writeUrl();
    };

    var toCatalog = function () {
      var top = document.getElementById('catalog').getBoundingClientRect().top + window.pageYOffset - bar.offsetHeight - 90;
      if (window.pageYOffset > top) window.scrollTo({ top: top, behavior: 'smooth' });
    };

    var timer;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () { state.q = input.value.trim(); apply(true); }, 120);
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { input.value = ''; state.q = ''; apply(true); }
    });
    chips.forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-cat');
        state.cat = (state.cat === v && v !== 'all') ? 'all' : v;
        apply(true);
        toCatalog();
      });
    });
    segs.forEach(function (b) {
      b.addEventListener('click', function () { state.platform = b.getAttribute('data-platform'); apply(true); });
    });
    document.getElementById('appsReset').addEventListener('click', function () {
      state = { q: '', cat: 'all', platform: 'all' };
      input.value = '';
      apply(true);
      input.focus();
    });
    document.addEventListener('keydown', function (e) {
      var tag = (e.target.tagName || '').toLowerCase();
      if (e.key === '/' && tag !== 'input' && tag !== 'textarea' && !e.target.isContentEditable) {
        e.preventDefault();
        input.focus();
      }
    });

    var readUrl = function () {
      var p = new URLSearchParams(location.search);
      state.q = p.get('q') || '';
      var plat = p.get('platform');
      state.platform = (plat === 'windows' || plat === 'android') ? plat : 'all';
      var m = /^#cat-([a-z]+)$/.exec(location.hash);
      state.cat = (m && document.getElementById('cat-' + m[1])) ? m[1] : 'all';
      input.value = state.q;
      apply(false);
    };
    window.addEventListener('hashchange', readUrl);
    bar.hidden = false;
    readUrl();
  }

  /* --------------------------------------------- 2. language suggestion */
  var KEY = 'dhin-lang-hint';
  var data;
  try {
    if (localStorage.getItem(KEY)) return;
    data = JSON.parse(document.getElementById('langHints').textContent);
  } catch (e) { return; }
  var current = document.documentElement.lang;
  var codes = Object.keys(data);
  var pick = function (tag) {
    tag = (tag || '').toLowerCase();
    var base = tag.split('-')[0];
    if (base === 'zh') {
      return /-(hant|tw|hk|mo)/.test(tag) ? 'zh-Hant' : 'zh-Hans';
    }
    if (base === 'pt') return 'pt-BR';
    if (base === 'no' || base === 'nn') base = 'nb';
    if (base === 'tl') base = 'fil';
    for (var i = 0; i < codes.length; i++) {
      if (codes[i].toLowerCase() === tag || codes[i].toLowerCase() === base) return codes[i];
    }
    return null;
  };
  var langs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
  var want = null;
  for (var i = 0; i < langs.length && !want; i++) want = pick(langs[i]);
  if (!want || want === current || !data[want]) return;

  var d = data[want];
  var box = document.createElement('div');
  box.className = 'lang-hint';
  box.setAttribute('role', 'region');
  box.setAttribute('aria-label', d[0]);
  box.lang = want;
  box.dir = (want === 'ar' || want === 'he') ? 'rtl' : 'ltr';
  var text = document.createElement('span');
  text.textContent = d[0];
  var link = document.createElement('a');
  link.className = 'btn btn-sm btn-dhin-primary rounded-pill px-3';
  link.href = d[3] + location.search + location.hash;
  link.hreflang = want;
  link.textContent = d[1];
  var close = document.createElement('button');
  close.type = 'button';
  close.setAttribute('aria-label', d[2]);
  close.innerHTML = '<i class="bi bi-x-lg" aria-hidden="true"></i>';
  var remember = function () { try { localStorage.setItem(KEY, '1'); } catch (e) { } };
  close.addEventListener('click', function () { remember(); box.remove(); });
  link.addEventListener('click', remember);
  box.appendChild(text);
  box.appendChild(link);
  box.appendChild(close);
  var show = function () {
    var consent = document.getElementById('consentBar');
    if (consent && !consent.hidden) document.body.classList.add('has-consent-bar');
    document.body.appendChild(box);
  };
  setTimeout(show, 1200);
})();
