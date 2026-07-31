/* study-notes — 画面用の補助（目次・見出しリンク・トップへ戻る・テーマ切替）
   印刷 / PDF には出ない（CSS 側で非表示）。 */
(function () {
  'use strict';

  /* ---- テーマ（light / dark / OS 準拠） ---- */
  var root = document.documentElement;
  try {
    var saved = localStorage.getItem('theme');
    if (saved === 'dark' || saved === 'light') root.setAttribute('data-theme', saved);
  } catch (e) { /* localStorage が使えなくても表示は壊さない */ }

  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest && ev.target.closest('.theme-toggle');
    if (!btn) return;
    var isDark = root.getAttribute('data-theme') === 'dark' ||
      (!root.getAttribute('data-theme') &&
        window.matchMedia('(prefers-color-scheme: dark)').matches);
    var next = isDark ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) { /* 保存できなくてもよい */ }
    btn.setAttribute('aria-label', next === 'dark' ? 'ライトモードに切り替え' : 'ダークモードに切り替え');
  });

  /* ---- 目次と見出しアンカー（ノート本文のみ） ---- */
  var page = document.querySelector('.page');
  if (!page || !document.body.classList.contains('note')) return;

  var heads = Array.prototype.slice.call(page.querySelectorAll('h2'));
  if (heads.length < 3) return;

  var used = {};
  heads.forEach(function (h, i) {
    if (!h.id) {
      var base = (h.textContent || '').trim().replace(/\s+/g, '-').slice(0, 40) || ('sec-' + i);
      var id = base;
      while (used[id]) id = base + '-' + (used[base] = (used[base] || 1) + 1);
      used[id] = 1;
      h.id = id;
    }
    var a = document.createElement('a');
    a.className = 'anchor';
    a.href = '#' + h.id;
    a.textContent = '#';
    a.setAttribute('aria-hidden', 'true');
    h.appendChild(a);
  });

  var nav = document.createElement('nav');
  nav.className = 'toc';
  nav.setAttribute('aria-label', '目次');
  var title = document.createElement('p');
  title.className = 'toc-t';
  title.textContent = '目次';
  nav.appendChild(title);

  var ol = document.createElement('ol');
  var links = heads.map(function (h) {
    var li = document.createElement('li');
    var a = document.createElement('a');
    a.href = '#' + h.id;
    a.textContent = (h.textContent || '').replace(/#$/, '').trim();
    li.appendChild(a);
    ol.appendChild(li);
    return a;
  });
  nav.appendChild(ol);

  var lead = page.querySelector('.lead');
  (lead || page.querySelector('h1')).insertAdjacentElement('afterend', nav);

  /* 読んでいる位置を目次に反映 */
  if ('IntersectionObserver' in window) {
    var visible = {};
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      var currentIndex = -1;
      heads.forEach(function (h, i) {
        if (h.getBoundingClientRect().top <= 90) currentIndex = i;
        else if (visible[h.id] && currentIndex < 0) currentIndex = i;
      });
      links.forEach(function (a, i) { a.classList.toggle('current', i === currentIndex); });
    }, { rootMargin: '-80px 0px -70% 0px', threshold: 0 });
    heads.forEach(function (h) { obs.observe(h); });
  }

  /* ---- トップへ戻る ---- */
  var top = document.createElement('button');
  top.className = 'to-top';
  top.type = 'button';
  top.setAttribute('aria-label', 'ページ先頭へ戻る');
  top.textContent = '↑';
  top.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  document.body.appendChild(top);

  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () {
      top.classList.toggle('show', window.scrollY > 800);
      ticking = false;
    });
  }, { passive: true });
})();
