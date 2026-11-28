/* Shanpar Live Product Search (Home Page)
   Supports word-by-word partial matching across product names, chemical families,
   4 main categories, elements, grades, CAS numbers, and form synonyms (e.g. liq -> liquid/solution). */
(function () {
  'use strict';

  var DATA = window.SHANPAR_V4;
  if (!DATA) return;

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  };

  var input = $('#ps-input');
  var clearBtn = $('#ps-clear');
  var statusEl = $('#ps-status');
  var resultsEl = $('#ps-results');
  var showAllWrap = $('#ps-more-wrap');
  var showAllBtn = $('#ps-more-btn');
  var catBtns = $$('[data-ps-cat]');
  var quickBtns = $$('[data-ps-quick]');

  if (!input || !resultsEl || !statusEl) return;

  var PRODUCTS = DATA.products;
  var FAM_MAP = {};
  DATA.families.forEach(function (f) { FAM_MAP[f.id] = f.t; });
  var EL_MAP = {};
  DATA.elements.forEach(function (e) { EL_MAP[e.s] = e.t; });

  /* Map each product into Shanpar's 4 Main Product Categories */
  function getCategories(p) {
    var cats = [];
    if (p.m.indexOf('pharma') !== -1) cats.push('APIs & Nutraceuticals');
    if (p.m.indexOf('food') !== -1) cats.push('Mineral Fortifiers');
    if (p.f === 'premixes') cats.push('Mineral Premixes');
    if (p.m.indexOf('speciality') !== -1 || !cats.length) cats.push('Specialty Chemicals');
    return cats;
  }

  /* Form / application synonyms so partial queries like "liq" or "powder" catch relevant products */
  var SYNONYMS = [
    { prefix: 'liquid', words: ['solution', 'suspension', 'syrup'] },
    { prefix: 'liquor', words: ['solution'] },
    { prefix: 'suspension', words: ['suspension', 'jetomised'] },
    { prefix: 'solution', words: ['solution'] },
    { prefix: 'tablet', words: ['dc grade', 'granular', 'granules'] },
    { prefix: 'granule', words: ['granular', 'granules', 'dc grade'] },
    { prefix: 'powder', words: ['powder', 'fine', 'anhydrous'] },
    { prefix: 'pharma', words: ['pharmaceutical', 'bp', 'ep', 'usp', 'ip', 'nf'] },
    { prefix: 'nutraceutical', words: ['nutraceutical', 'chelate', 'glycinate', 'orotate'] },
    { prefix: 'fortifier', words: ['fortifier', 'food', 'fcc'] },
    { prefix: 'specialty', words: ['speciality', 'specialty', 'acs', 'pure'] },
    { prefix: 'speciality', words: ['speciality', 'specialty', 'acs', 'pure'] },
    { prefix: 'iron', words: ['iron', 'ferr'] },
    { prefix: 'chelate', words: ['chelate', 'glycinate', 'bisglycinate', 'lysinate', 'picolinate'] }
  ];

  function expandToken(token) {
    var expanded = [token];
    var matchedLabel = null;
    if (token.length >= 2) {
      SYNONYMS.forEach(function (syn) {
        if (syn.prefix.indexOf(token) === 0 || token.indexOf(syn.prefix) === 0) {
          syn.words.forEach(function (w) {
            if (expanded.indexOf(w) === -1) expanded.push(w);
          });
          if (!matchedLabel && syn.prefix === 'liquid') matchedLabel = 'Liquid / Solution';
        }
      });
    }
    return { terms: expanded, label: matchedLabel };
  }

  /* Precompute searchable corpus for every product */
  PRODUCTS.forEach(function (p) {
    p._cats = getCategories(p);
    p._famName = FAM_MAP[p.f] || '';
    p._elNames = p.e.map(function (s) { return EL_MAP[s] + ' ' + s; }).join(' ');
    p._searchBlob = [
      p.n,
      p.q,
      p._famName,
      p._cats.join(' '),
      p._elNames,
      p.g.join(' '),
      p.cas || ''
    ].join(' ').toLowerCase();
    p._casDigits = (p.cas || '').replace(/\D/g, '');
  });

  var activeCat = 'all';
  var limit = 8;

  function highlightText(text, tokens) {
    var safe = esc(text);
    if (!tokens.length) return safe;
    var clean = tokens.filter(function (t) { return t.length >= 2 && /^[a-z0-9-]+$/i.test(t); });
    if (!clean.length) return safe;
    var pattern = new RegExp('(' + clean.map(function (t) {
      return t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }).join('|') + ')', 'gi');
    return safe.replace(pattern, '<mark>$1</mark>');
  }

  function runSearch() {
    var raw = input.value;
    var trimmed = raw.trim();
    if (clearBtn) clearBtn.hidden = !raw.length;

    if (!trimmed && activeCat === 'all') {
      statusEl.hidden = true;
      resultsEl.hidden = true;
      resultsEl.innerHTML = '';
      if (showAllWrap) showAllWrap.hidden = true;
      return;
    }

    statusEl.hidden = false;
    resultsEl.hidden = false;

    var tokens = trimmed ? trimmed.toLowerCase().split(/[\s,+/]+/).filter(Boolean) : [];
    var synonymLabels = [];
    var tokenInfos = tokens.map(function (t) {
      var info = expandToken(t);
      if (info.label && synonymLabels.indexOf(info.label) === -1) synonymLabels.push(info.label);
      return { raw: t, terms: info.terms };
    });

    var matches = [];
    PRODUCTS.forEach(function (p) {
      if (activeCat !== 'all' && p._cats.indexOf(activeCat) === -1) return;

      if (!tokenInfos.length) {
        matches.push({ p: p, score: (p.g.length ? 10 : 0) + (p.d === 'yes' ? 5 : 0) });
        return;
      }

      var score = 0;
      var ok = tokenInfos.every(function (ti) {
        var tDigits = ti.raw.replace(/\D/g, '');
        var casMatch = tDigits.length >= 3 && p._casDigits.indexOf(tDigits) !== -1;
        var textMatch = ti.terms.some(function (term) {
          return p._searchBlob.indexOf(term) !== -1;
        });
        if (!casMatch && !textMatch) return false;

        if (p.n.toLowerCase().indexOf(ti.raw) === 0) score += 80;
        else if (p.n.toLowerCase().indexOf(ti.raw) !== -1) score += 45;
        else if (p._famName.toLowerCase().indexOf(ti.raw) !== -1) score += 30;
        else if (p._cats.join(' ').toLowerCase().indexOf(ti.raw) !== -1) score += 25;
        else score += 15;
        return true;
      });

      if (ok) {
        if (trimmed && p.n.toLowerCase().indexOf(trimmed.toLowerCase()) === 0) score += 100;
        if (p.g.length) score += 6;
        matches.push({ p: p, score: score });
      }
    });

    matches.sort(function (a, b) {
      return b.score - a.score || a.p.n.localeCompare(b.p.n);
    });

    renderStatus(trimmed, tokens, synonymLabels, matches.length);
    renderCards(matches, tokens);
  }

  function renderStatus(trimmed, tokens, synonymLabels, total) {
    if (!trimmed && activeCat === 'all') {
      statusEl.innerHTML =
        '<span class="ps-searching">Showing <strong>featured products</strong> from <strong>' + PRODUCTS.length + '</strong> compounds across 4 categories</span>' +
        '<span class="ps-count">Type any name, category or family above</span>';
      return;
    }

    var parts = [];
    if (trimmed) {
      var wordChips = tokens.map(function (t) { return '<span class="ps-token">' + esc(t) + '</span>'; }).join(' ');
      parts.push('You are searching: ' + wordChips);
    }
    if (synonymLabels.length) {
      parts.push('Including: <strong>' + esc(synonymLabels.join(', ')) + '</strong>');
    }
    if (activeCat !== 'all') {
      parts.push('Category: <strong>' + esc(activeCat) + '</strong>');
    }

    statusEl.innerHTML =
      '<span class="ps-searching">' + parts.join(' · ') + '</span>' +
      '<span class="ps-count"><strong>' + total + '</strong> product' + (total === 1 ? '' : 's') + ' found</span>';
  }

  function renderCards(matches, tokens) {
    if (!matches.length) {
      resultsEl.innerHTML =
        '<div class="ps-empty">' +
          '<p><strong>No matching products found</strong> for your current search.</p>' +
          '<p>Try another word (e.g. <em>Calcium</em>, <em>Citrate</em>, <em>Premix</em>, <em>Liquid</em>, or <em>USP</em>) or <a href="contact.html">contact us for custom grades</a>.</p>' +
        '</div>';
      if (showAllWrap) showAllWrap.hidden = true;
      return;
    }

    var visible = matches.slice(0, limit);
    resultsEl.innerHTML = visible.map(function (item) {
      var p = item.p;
      var gradesHtml = p.g.length
        ? p.g.slice(0, 4).map(function (g) { return '<span class="ps-grade">' + esc(g) + '</span>'; }).join('')
        : '<span class="ps-grade ps-grade-pure">Pure / Custom</span>';
      var casHtml = p.cas ? 'CAS ' + highlightText(p.cas, tokens) : 'CAS on confirmation';

      return '<article class="ps-card">' +
        '<div class="ps-card-top">' +
          '<span class="ps-cat-badge">' + highlightText(p._cats[0], tokens) + '</span>' +
          '<span class="ps-cas">' + casHtml + '</span>' +
        '</div>' +
        '<h3 class="ps-card-title">' + highlightText(p.n, tokens) + '</h3>' +
        '<p class="ps-card-fam">Family: <strong>' + highlightText(p._famName, tokens) + '</strong></p>' +
        '<div class="ps-card-foot">' +
          '<div class="ps-grades">' + gradesHtml + '</div>' +
          '<a class="ps-see-btn" href="product.html?id=' + encodeURIComponent(p.id) + '">See the product <span aria-hidden="true">→</span></a>' +
        '</div>' +
      '</article>';
    }).join('');

    if (showAllWrap && showAllBtn) {
      if (matches.length > limit) {
        showAllWrap.hidden = false;
        showAllBtn.textContent = 'Show all ' + matches.length + ' matching products';
      } else {
        showAllWrap.hidden = true;
      }
    }
  }

  input.addEventListener('input', function () {
    limit = 8;
    runSearch();
  });

  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      input.value = '';
      limit = 8;
      runSearch();
      input.focus();
    });
  }

  catBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeCat = btn.getAttribute('data-ps-cat') || 'all';
      catBtns.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', String(on));
      });
      limit = 8;
      runSearch();
    });
  });

  quickBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      input.value = btn.getAttribute('data-ps-quick') || '';
      limit = 8;
      runSearch();
      input.focus();
    });
  });

  if (showAllBtn) {
    showAllBtn.addEventListener('click', function () {
      limit = PRODUCTS.length;
      runSearch();
    });
  }

  runSearch();
})();
