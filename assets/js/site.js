/* Portfolio interactivity: Theme, EN/TR i18n, Filters, Lightbox, Live GitHub Release Sync */
(function () {
  'use strict';

  const THEME_KEY = 'zafer_portfolio_theme';
  const LANG_KEY = 'zafer_portfolio_lang';
  const GH_CACHE_PREFIX = 'zafer_gh_rel_';
  const GH_CACHE_TTL_MS = 15 * 60 * 1000;

  // 1. Theme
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

  // 3. Category filter (Home page)
  function initFilters() {
    const buttons = document.querySelectorAll('.filter-btn[data-filter]');
    const cards = document.querySelectorAll('#all-projects-grid .card[data-cat]');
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

  // 4. Accessible Screenshot Lightbox
  function initLightbox() {
    const imgs = document.querySelectorAll('.shot-card img');
    if (!imgs.length) return;
    const lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Image preview');
    const lbImg = document.createElement('img');
    lb.appendChild(lbImg);
    document.body.appendChild(lb);

    function close() { lb.classList.remove('open'); }
    lb.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    imgs.forEach(function (img) {
      img.addEventListener('click', function () {
        lbImg.src = img.src;
        lbImg.alt = img.alt;
        lb.classList.add('open');
      });
    });
  }

  // 5. Progressive GitHub Release API Sync (graceful static fallback on offline / rate limit)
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
        .catch(function () {
          // Keep verified static fallback silently
        });
    });
  }

  function applyReleaseData(elements, tag, url) {
    elements.forEach(function (el) {
      if (el.hasAttribute('data-gh-version')) {
        el.textContent = tag;
      }
      if (el.hasAttribute('data-gh-release-link') && url) {
        el.setAttribute('href', url);
      }
    });
  }

  // Boot
  applyTheme(getPreferredTheme());
  applyLang(getPreferredLang());

  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      const cur = document.documentElement.getAttribute('data-theme');
      applyTheme(cur === 'dark' ? 'light' : 'dark');
    });
  }
  const langBtn = document.getElementById('lang-toggle');
  if (langBtn) {
    langBtn.addEventListener('click', function () {
      const cur = document.documentElement.lang === 'tr' ? 'tr' : 'en';
      applyLang(cur === 'tr' ? 'en' : 'tr');
    });
  }

  initFilters();
  initLightbox();
  syncGitHubReleases();
})();
