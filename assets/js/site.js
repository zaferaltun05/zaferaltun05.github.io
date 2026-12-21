/* Portfolio interactivity: Theme, EN/TR i18n, Filters, Enhanced Lightbox, Live GitHub Release Sync */
(function () {
  'use strict';

  const THEME_KEY = 'zafer_portfolio_theme';
  const LANG_KEY = 'zafer_portfolio_lang';
  const GH_CACHE_PREFIX = 'zafer_gh_rel_';
  const GH_CACHE_TTL_MS = 15 * 60 * 1000;

  // 1. Theme (Default Dark, respects saved preference or OS)
  function getPreferredTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === 'light' || saved === 'dark') return saved;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem(THEME_KEY, theme);
    const btn = document.getElementById('theme-toggle');
    if (btn) {
      btn.setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false');
      btn.textContent = theme === 'dark' ? 'LIGHT' : 'DARK';
    }
  }

  // 2. Language (EN / TR)
  function getPreferredLang() {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === 'en' || saved === 'tr') return saved;
    return (navigator.language || 'en').toLowerCase().startsWith('tr') ? 'tr' : 'en';
  }
  function applyLang(lang) {
    document.documentElement.lang = lang;
    localStorage.setItem(LANG_KEY, lang);
    document.querySelectorAll('[data-en][data-tr]').forEach(function (el) {
      el.textContent = lang === 'tr' ? el.getAttribute('data-tr') : el.getAttribute('data-en');
    });
    const btn = document.getElementById('lang-toggle');
    if (btn) {
      btn.textContent = lang === 'tr' ? 'EN' : 'TR';
      btn.setAttribute('aria-label', lang === 'tr' ? 'Switch to English' : 'Türkçeye geç');
    }
  }

  // 3. Category filter (Home page — filters both featured & compact grids)
  function initFilters() {
    const buttons = document.querySelectorAll('.filter-btn[data-filter]');
    const cards = document.querySelectorAll('[data-project-card][data-cat]');
    if (!buttons.length || !cards.length) return;
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        const filter = btn.getAttribute('data-filter');
        buttons.forEach(function (b) { b.classList.remove('active'); b.setAttribute('aria-pressed', 'false'); });
        btn.classList.add('active');
        btn.setAttribute('aria-pressed', 'true');
        cards.forEach(function (card) {
          const cat = card.getAttribute('data-cat');
          card.style.display = (filter === 'all' || cat === filter) ? '' : 'none';
        });
      });
    });
  }

  // 4. Enhanced Lightbox with Next/Prev + Keyboard Navigation
  function initLightbox() {
    const imgs = Array.prototype.slice.call(document.querySelectorAll('.shot-card img'));
    if (!imgs.length) return;

    let currentIdx = 0;
    const lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Screenshot preview');
    lb.innerHTML =
      '<div class="lb-bar">' +
        '<span class="lb-caption"></span>' +
        '<div class="lb-controls">' +
          '<button type="button" class="lb-btn lb-prev" aria-label="Previous image">&larr; Prev</button>' +
          '<button type="button" class="lb-btn lb-next" aria-label="Next image">Next &rarr;</button>' +
          '<button type="button" class="lb-btn lb-close" aria-label="Close preview">ESC &times;</button>' +
        '</div>' +
      '</div>' +
      '<img src="" alt="">';
    document.body.appendChild(lb);

    const lbImg = lb.querySelector('img');
    const lbCap = lb.querySelector('.lb-caption');

    function show(idx) {
      currentIdx = (idx + imgs.length) % imgs.length;
      const target = imgs[currentIdx];
      lbImg.src = target.src;
      lbImg.alt = target.alt;
      lbCap.textContent = target.alt + ' (' + (currentIdx + 1) + ' / ' + imgs.length + ')';
      lb.classList.add('open');
    }
    function close() { lb.classList.remove('open'); }

    imgs.forEach(function (img, i) {
      img.addEventListener('click', function () { show(i); });
    });
    lb.querySelector('.lb-close').addEventListener('click', close);
    lb.querySelector('.lb-prev').addEventListener('click', function (e) { e.stopPropagation(); show(currentIdx - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function (e) { e.stopPropagation(); show(currentIdx + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(currentIdx - 1);
      if (e.key === 'ArrowRight') show(currentIdx + 1);
    });
  }

  // 5. Progressive GitHub Release API Sync (graceful static fallback)
  function syncGitHubReleases() {
    const nodes = document.querySelectorAll('[data-gh-repo]');
    if (!nodes.length || typeof fetch !== 'function') return;

    const repoMap = {};
    nodes.forEach(function (el) {
      const repo = el.getAttribute('data-gh-repo');
      if (!repoMap[repo]) repoMap[repo] = [];
      repoMap[repo].push(el);
    });

    Object.keys(repoMap).forEach(function (repo) {
      const cacheKey = GH_CACHE_PREFIX + repo;
      try {
        const cachedRaw = localStorage.getItem(cacheKey);
        if (cachedRaw) {
          const cached = JSON.parse(cachedRaw);
          if (cached && cached.tag && (Date.now() - cached.ts) < GH_CACHE_TTL_MS) {
            applyReleaseData(repoMap[repo], cached.tag, cached.url);
            return;
          }
        }
      } catch (_) {}

      fetch('https://api.github.com/repos/' + repo + '/releases/latest', {
        headers: { 'Accept': 'application/vnd.github+json' }
      })
        .then(function (res) { return res.ok ? res.json() : null; })
        .then(function (data) {
          if (!data || !data.tag_name) return;
          const tag = data.tag_name;
          const url = data.html_url || ('https://github.com/' + repo + '/releases');
          try {
            localStorage.setItem(cacheKey, JSON.stringify({ tag: tag, url: url, ts: Date.now() }));
          } catch (_) {}
          applyReleaseData(repoMap[repo], tag, url);
        })
        .catch(function () {});
    });
  }

  function applyReleaseData(elements, tag, url) {
    elements.forEach(function (el) {
      if (el.hasAttribute('data-gh-version')) el.textContent = tag;
      if (el.hasAttribute('data-gh-release-link') && url) el.setAttribute('href', url);
    });
  }

  applyTheme(getPreferredTheme());
  applyLang(getPreferredLang());

  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
    });
  }
  const langBtn = document.getElementById('lang-toggle');
  if (langBtn) {
    langBtn.addEventListener('click', function () {
      applyLang(document.documentElement.lang === 'tr' ? 'en' : 'tr');
    });
  }

  initFilters();
  initLightbox();
  syncGitHubReleases();
})();
