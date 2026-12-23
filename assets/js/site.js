/* Portfolio interactivity: Theme, EN/TR i18n, Live Search + Category/Tech Filters, Mobile Menu, Lightbox */
(function () {
  'use strict';

  const THEME_KEY = 'zafer_portfolio_theme';
  const LANG_KEY = 'zafer_portfolio_lang';

  // 1. Theme (Dark / Light)
  function getPreferredTheme() {
    try {
      const saved = localStorage.getItem(THEME_KEY);
      if (saved === 'light' || saved === 'dark') return saved;
    } catch (_) {}
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    try { localStorage.setItem(THEME_KEY, theme); } catch (_) {}
    const btn = document.getElementById('theme-toggle');
    if (btn) {
      const isDark = theme === 'dark';
      const lang = document.documentElement.lang || 'en';
      btn.setAttribute('aria-pressed', isDark ? 'true' : 'false');
      if (lang === 'tr') {
        btn.textContent = isDark ? 'Açık' : 'Koyu';
        btn.setAttribute('aria-label', isDark ? 'Açık temaya geç' : 'Koyu temaya geç');
      } else {
        btn.textContent = isDark ? 'Light' : 'Dark';
        btn.setAttribute('aria-label', isDark ? 'Switch to light theme' : 'Switch to dark theme');
      }
    }
  }

  // 2. Language (EN / TR)
  function getPreferredLang() {
    try {
      const saved = localStorage.getItem(LANG_KEY);
      if (saved === 'en' || saved === 'tr') return saved;
    } catch (_) {}
    return (navigator.language || 'en').toLowerCase().startsWith('tr') ? 'tr' : 'en';
  }

  function applyLang(lang) {
    document.documentElement.lang = lang;
    try { localStorage.setItem(LANG_KEY, lang); } catch (_) {}

    document.querySelectorAll('[data-en][data-tr]').forEach(function (el) {
      el.textContent = lang === 'tr' ? el.getAttribute('data-tr') : el.getAttribute('data-en');
    });
    document.querySelectorAll('[data-placeholder-en][data-placeholder-tr]').forEach(function (el) {
      el.setAttribute('placeholder', lang === 'tr' ? el.getAttribute('data-placeholder-tr') : el.getAttribute('data-placeholder-en'));
    });

    const btn = document.getElementById('lang-toggle');
    if (btn) {
      btn.textContent = lang === 'tr' ? 'EN' : 'TR';
      btn.setAttribute('aria-label', lang === 'tr' ? 'Switch to English' : 'Türkçeye geç');
    }

    // Refresh theme button label & catalog count in new language
    applyTheme(document.documentElement.getAttribute('data-theme') || 'dark');
    if (typeof window.__updateCatalogCount === 'function') {
      window.__updateCatalogCount();
    }
  }

  // 3. Mobile navigation menu
  function initMobileMenu() {
    const toggle = document.getElementById('menu-toggle');
    const nav = document.getElementById('primary-nav');
    if (!toggle || !nav) return;

    toggle.addEventListener('click', function () {
      const open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });

    nav.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        nav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // 4. Live Search + Category + Technology Filters (Home catalog)
  function initCatalogFilters() {
    const searchInput = document.getElementById('project-search');
    const catButtons = document.querySelectorAll('.filter-btn[data-cat-filter]');
    const techButtons = document.querySelectorAll('.filter-btn[data-tech-filter]');
    const cards = Array.prototype.slice.call(document.querySelectorAll('.catalog-card[data-cat]'));
    const countEl = document.getElementById('catalog-count');
    const emptyEl = document.getElementById('catalog-empty');
    const resetBtn = document.getElementById('catalog-reset');

    if (!cards.length) return;

    let activeCat = 'all';
    let activeTech = 'all';
    let query = '';

    function normalize(str) {
      // "IT" and "it" must match, and so must "İ", "I" and "ı".
      return (str || '').toLocaleLowerCase('tr-TR').replace(/ı/g, 'i').trim();
    }

    function update() {
      const q = normalize(query);
      let visible = 0;

      cards.forEach(function (card) {
        const cat = card.getAttribute('data-cat') || '';
        const tech = card.getAttribute('data-tech') || '';
        const hay = normalize(card.getAttribute('data-search') || card.textContent);

        const matchCat = activeCat === 'all' || cat === activeCat;
        const matchTech = activeTech === 'all' || tech === activeTech;
        const matchQuery = !q || hay.indexOf(q) !== -1;

        const show = matchCat && matchTech && matchQuery;
        card.style.display = show ? '' : 'none';
        if (show) visible++;
      });

      if (countEl) {
        const lang = document.documentElement.lang || 'en';
        countEl.textContent = lang === 'tr'
          ? (visible + ' / ' + cards.length + ' proje')
          : (visible + ' of ' + cards.length + ' projects');
      }
      if (emptyEl) {
        emptyEl.classList.toggle('visible', visible === 0);
      }
    }

    window.__updateCatalogCount = update;

    catButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeCat = btn.getAttribute('data-cat-filter') || 'all';
        catButtons.forEach(function (b) {
          const isMe = b === btn;
          b.classList.toggle('active', isMe);
          b.setAttribute('aria-pressed', isMe ? 'true' : 'false');
        });
        update();
      });
    });

    techButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeTech = btn.getAttribute('data-tech-filter') || 'all';
        techButtons.forEach(function (b) {
          const isMe = b === btn;
          b.classList.toggle('active', isMe);
          b.setAttribute('aria-pressed', isMe ? 'true' : 'false');
        });
        update();
      });
    });

    if (searchInput) {
      searchInput.addEventListener('input', function () {
        query = searchInput.value;
        update();
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        activeCat = 'all';
        activeTech = 'all';
        query = '';
        if (searchInput) searchInput.value = '';
        catButtons.forEach(function (b) {
          const isAll = b.getAttribute('data-cat-filter') === 'all';
          b.classList.toggle('active', isAll);
          b.setAttribute('aria-pressed', isAll ? 'true' : 'false');
        });
        techButtons.forEach(function (b) {
          const isAll = b.getAttribute('data-tech-filter') === 'all';
          b.classList.toggle('active', isAll);
          b.setAttribute('aria-pressed', isAll ? 'true' : 'false');
        });
        update();
        if (searchInput) searchInput.focus();
      });
    }

    update();
  }

  // 5. Lightbox for Detail Pages (Keyboard + Next/Prev)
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

  // Initialize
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

  initMobileMenu();
  initCatalogFilters();
  initLightbox();
})();
