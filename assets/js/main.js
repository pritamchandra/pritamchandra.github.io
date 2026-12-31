/* Site behaviour. Plain JavaScript, no dependencies beyond KaTeX (loaded just
   before this file). Without JavaScript every section and sidebar is simply
   visible, so nothing here is required to read the site. */
(function () {
  'use strict';

  const root = document.documentElement;
  const phone = window.matchMedia('(max-width: 700px)');
  const all = (selector) => Array.from(document.querySelectorAll(selector));
  const onClick = (selector, fn) => all(selector).forEach((el) => el.addEventListener('click', (e) => fn(el, e)));
  const store = {
    get(key) { try { return localStorage.getItem(key); } catch (e) { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* private mode */ } }
  };
  const pageIs = (name) => document.body.classList.contains('page-' + name);

  /* ---------- light / dark ---------- */
  const darkQuery = window.matchMedia('(prefers-color-scheme: dark)');
  const isDark = () => {
    const chosen = root.getAttribute('data-theme');
    return chosen ? chosen === 'dark' : darkQuery.matches;
  };
  const paintTheme = () => all('[data-action="toggle-theme"]').forEach((button) => {
    /* U+FE0E asks phones for the plain glyph rather than the colour emoji */
    button.textContent = isDark() ? '☾︎' : '☀︎';
    button.setAttribute('aria-pressed', isDark());
  });
  onClick('[data-action="toggle-theme"]', () => {
    const theme = isDark() ? 'light' : 'dark';
    root.setAttribute('data-theme', theme);
    store.set('theme', theme);
    paintTheme();
  });
  darkQuery.addEventListener('change', paintTheme);
  paintTheme();

  /* ---------- text size ---------- */
  const SIZES = [90, 100, 110, 120, 135, 150, 165, 180]; /* percent; also in default.html */
  const sizeIndex = () => {
    const saved = parseInt(store.get('textStep'), 10);
    if (saved >= 0 && saved < SIZES.length) return saved;
    /* nothing chosen yet: the stylesheet says where this page starts */
    return parseInt(getComputedStyle(root).getPropertyValue('--size-step'), 10);
  };
  const paintSize = () => {
    const i = sizeIndex();
    all('[data-action="size-dec"]').forEach((b) => { b.disabled = i === 0; });
    all('[data-action="size-inc"]').forEach((b) => { b.disabled = i === SIZES.length - 1; });
  };
  const stepSize = (by) => {
    const i = Math.min(SIZES.length - 1, Math.max(0, sizeIndex() + by));
    store.set('textStep', i);
    root.style.fontSize = SIZES[i] + '%';
    paintSize();
  };
  onClick('[data-action="size-dec"]', () => stepSize(-1));
  onClick('[data-action="size-inc"]', () => stepSize(1));
  paintSize();

  /* ---------- sidebar: a column on wide screens, a slide-in menu on phones ---------- */
  const openClass = () => (phone.matches ? 'drawer-open' : 'sidebar-open');
  const paintToggle = () => all('[data-action="toggle-sidebar"]').forEach((b) => {
    b.setAttribute('aria-pressed', root.classList.contains(openClass()));
  });
  const closeDrawer = () => { root.classList.remove('drawer-open'); paintToggle(); };
  /* the menu button, and any link written as [menu](#menu) */
  onClick('[data-action="toggle-sidebar"], a[href="#menu"]', (el, e) => {
    e.preventDefault();
    root.classList.toggle(openClass());
    paintToggle();
  });
  onClick('[data-action="close-drawer"], .sidebar a', closeDrawer);
  window.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeDrawer(); });
  phone.addEventListener('change', () => {
    closeDrawer();
    /* a section chosen on a narrow screen stays visible on a wide one */
    if (!phone.matches && pageIs('home') && root.dataset.tab !== 'about') root.classList.add('sidebar-open');
    paintToggle();
    paintSize();
  });
  paintToggle();

  /* ---------- home: sections ---------- */
  if (pageIs('home')) {
    const sections = all('main > section');
    const links = all('.toc a');
    const fromHash = () => {
      const id = location.hash.slice(1);
      return id === 'all' || sections.some((s) => s.id === id) ? id : 'about';
    };
    const mark = (id) => links.forEach((a) => a.classList.toggle('current', a.hash === '#' + id));
    const show = (id) => { root.dataset.tab = id; mark(id); };
    const followHash = () => {
      const id = fromHash();
      show(id);
      if (!phone.matches && id !== 'about') { root.classList.add('sidebar-open'); paintToggle(); }
    };

    show(fromHash());
    /* on phones a contents link switches the view instead of scrolling */
    onClick('.toc a', (a, e) => {
      if (!phone.matches) return;
      e.preventDefault();
      if (location.hash !== a.hash) history.pushState(null, '', a.hash);
      show(a.hash.slice(1));
      window.scrollTo(0, 0);
    });
    window.addEventListener('popstate', followHash);
    window.addEventListener('hashchange', followHash);

    /* on wide screens the contents mark the section being read */
    if (window.IntersectionObserver) {
      const spy = new IntersectionObserver((entries) => {
        /* under "All" on a phone the menu keeps "All" marked */
        if (phone.matches && root.dataset.tab === 'all') return;
        entries.forEach((entry) => { if (entry.isIntersecting) mark(entry.target.id); });
      }, { rootMargin: '-15% 0px -70% 0px' });
      sections.forEach((s) => spy.observe(s));
    }
  }

  /* ---------- blog home: All / Collections / Pages ---------- */
  if (pageIs('blog-home')) {
    const filterBy = (kind) => {
      all('.entry').forEach((li) => { li.hidden = kind !== 'all' && li.dataset.kind !== kind; });
      all('.year').forEach((year) => { year.hidden = !year.querySelector('.entry:not([hidden])'); });
      all('[data-filter]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.filter === kind));
    };
    onClick('[data-filter]', (button) => { filterBy(button.dataset.filter); closeDrawer(); });
    /* a timeline year that the filter has hidden brings everything back */
    onClick('.year-list a', (a) => {
      const year = document.getElementById(a.hash.slice(1));
      if (year && year.hidden) filterBy('all');
    });
  }

  /* ---------- reading list and films: by year; films also by "has a review" ---------- */
  let shownYear = 'all';
  let reviewedOnly = false;
  const paintRows = () => {
    const everything = shownYear === 'all';
    all('.reading-row').forEach((row) => {
      row.hidden = (!everything && row.dataset.year !== shownYear) || (reviewedOnly && !row.hasAttribute('data-review'));
    });
    /* a group's heading goes when none of its rows are left */
    all('[data-row-group]').forEach((group) => { group.hidden = !group.querySelector('.reading-row:not([hidden])'); });
    /* favourites and the "All" heading belong to the full list */
    all('[data-full-list]').forEach((el) => { el.hidden = !everything; });
    all('[data-reading-year]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.readingYear === shownYear));
    all('[data-film-count]').forEach((el) => {
      const shown = all('.reading-row').filter((row) => !row.hidden).length;
      el.textContent = everything && !reviewedOnly ? el.dataset.all : shown + (reviewedOnly ? ' reviewed' : '') + (shown === 1 ? ' film' : ' films');
    });
    all('[data-reviewed-toggle]').forEach((b) => { b.textContent = reviewedOnly ? 'See all films' : 'See reviewed films only'; });
  };
  onClick('[data-reading-year]', (button) => { shownYear = button.dataset.readingYear; paintRows(); closeDrawer(); });
  onClick('[data-reviewed-toggle]', () => {
    reviewedOnly = !reviewedOnly;
    /* kept in the address, so coming back from a review keeps the short list */
    history.replaceState(null, '', reviewedOnly ? '#reviewed' : location.pathname + location.search);
    paintRows();
  });
  if (location.hash === '#reviewed' && pageIs('films')) { reviewedOnly = true; paintRows(); }

  /* ---------- share: copy a page, chapter or piece link ---------- */
  const copyWithoutClipboardApi = (text) => {
    const area = document.createElement('textarea');
    area.value = text;
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    try { document.execCommand('copy'); } catch (e) { /* nothing else to try */ }
    area.remove();
  };
  onClick('[data-action="copy-link"]', (button) => {
    const url = button.dataset.url;
    const done = () => {
      button.classList.add('is-copied');
      clearTimeout(button.copyTimer);
      button.copyTimer = setTimeout(() => button.classList.remove('is-copied'), 1500);
    };
    const fallback = () => { copyWithoutClipboardApi(url); done(); };
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, fallback);
    else fallback();
  });

  /* ---------- Bible verse popups: hover, focus or tap ---------- */
  const verseRefs = all('.verse-ref');
  if (verseRefs.length) {
    let verses = {};
    try { verses = JSON.parse(document.getElementById('bible-verses-data').textContent); } catch (e) { /* no data */ }

    const popup = document.createElement('div');
    popup.className = 'verse-popup';
    popup.setAttribute('role', 'tooltip');
    popup.hidden = true;
    document.body.appendChild(popup);
    let active = null;

    const place = () => {
      const box = active.getBoundingClientRect();
      const maxLeft = window.scrollX + root.clientWidth - popup.offsetWidth - 10;
      let left = box.left + window.scrollX;
      if (left > maxLeft) left = Math.max(window.scrollX + 10, maxLeft);
      popup.style.top = (box.bottom + window.scrollY + 6) + 'px';
      popup.style.left = left + 'px';
    };
    const showVerse = (ref) => {
      const text = verses[ref.dataset.verse];
      if (!text) return;
      popup.textContent = text;
      popup.hidden = false;
      active = ref;
      place();
    };
    const hideVerse = () => { popup.hidden = true; active = null; };

    verseRefs.forEach((ref) => {
      ref.addEventListener('mouseenter', () => showVerse(ref));
      ref.addEventListener('mouseleave', hideVerse);
      ref.addEventListener('focus', () => showVerse(ref));
      ref.addEventListener('blur', hideVerse);
      ref.addEventListener('click', (e) => {
        e.preventDefault();
        if (active === ref) hideVerse(); else showVerse(ref);
      });
    });
    document.addEventListener('click', (e) => {
      if (active && !e.target.closest('.verse-ref, .verse-popup')) hideVerse();
    });
    window.addEventListener('scroll', () => { if (active) place(); }, { passive: true });
    window.addEventListener('resize', () => { if (active) place(); });
  }

  /* ---------- top bar: hide on the way down, return on the way up ---------- */
  const nav = document.querySelector('.site-nav');
  let lastY = window.scrollY;
  let waiting = false;
  window.addEventListener('scroll', () => {
    if (waiting) return;
    waiting = true;
    requestAnimationFrame(() => {
      const y = window.scrollY;
      nav.classList.toggle('is-hidden', y > lastY && y > 80);
      lastY = y;
      waiting = false;
    });
  }, { passive: true });

  /* ---------- tables: one too wide for the column scrolls in its own box ---------- */
  all('main table').forEach((table) => {
    const box = document.createElement('div');
    box.className = 'scroll-x';
    table.replaceWith(box);
    box.appendChild(table);
  });

  /* ---------- maths ---------- */
  if (window.renderMathInElement) {
    window.renderMathInElement(document.body, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '\\[', right: '\\]', display: true },
        { left: '$', right: '$', display: false },
        { left: '\\(', right: '\\)', display: false }
      ],
      /* a dollar sign in a film title or review is money, not maths */
      ignoredClasses: ['no-math'],
      throwOnError: false
    });
    const equations = all('.katex-display > .katex');
    const inline = all('.katex').filter((katex) => !katex.closest('.katex-display'));
    /* Only an equation wider than its column is set flush left (see main.css). */
    const boxes = equations.map((equation) => equation.closest('.katex-display'));
    /* An inline formula too long for its line cannot wrap, so it scrolls by
       itself. The line is the block's width without its padding. */
    const tooLong = (katex) => {
      const block = katex.closest('p, li, td, th, h1, h2, h3, div, .thm-label');
      if (!block || !block.clientWidth) return false;
      const style = getComputedStyle(block);
      const line = block.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
      return katex.getBoundingClientRect().width > line + 1;
    };
    /* all the measuring first, then all the changes: quick on long pages */
    const fit = () => {
      inline.forEach((katex) => katex.classList.remove('katex-long'));
      inline.filter(tooLong).forEach((katex) => katex.classList.add('katex-long'));
      const wide = boxes.map((box) => box.scrollWidth > box.clientWidth + 1);
      boxes.forEach((box, i) => box.classList.toggle('katex-overflowing', wide[i]));
    };
    let queued = false;
    const refit = () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; fit(); });
    };
    fit();
    /* Again whenever the column changes size (the text-size buttons, turning
       the phone, opening a section) and when the maths fonts arrive. */
    const column = document.querySelector('main');
    if (window.ResizeObserver && column) new ResizeObserver(refit).observe(column);
    else window.addEventListener('resize', refit);
    if (document.fonts) document.fonts.addEventListener('loadingdone', refit);
  }
})();
