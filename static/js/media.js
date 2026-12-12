/* ==========================================================================
   UniGo media registry: иконки направлений и предметов, логотипы вузов,
   фоны для hero-navy. Только картинки, никаких текстов и переводов
   (тексты живут в системе i18n, этот файл её не трогает).

   Подключается в base.html до app.js. Экспортирует window.UG_MEDIA.
   ========================================================================== */
(function () {
  'use strict';

  /* Путь к static/images/ вычисляем от адреса самого media.js
     (…/static/js/media.js → …/static/images/), чтобы работать с любым STATIC_URL. */
  var IMG_BASE = (function () {
    var src = document.currentScript && document.currentScript.src;
    return src ? src.replace(/js\/media\.js(\?.*)?$/, 'images/') : '/static/images/';
  })();
  function imgBase() { return IMG_BASE; }

  /* --------------------------------------------------------------------------
     1. ИКОНКИ (24×24, duotone: заливка-подложка + контур).
        Цвет задаётся через currentColor, подложка через .ug-d (opacity).
     -------------------------------------------------------------------------- */
  var P = {
    /* ---------- Направления ---------- */
    // Инженерия: шестерня + гаечный ключ
    engineering:
      '<circle class="ug-d" cx="9.5" cy="9.5" r="6.2"/>' +
      '<path d="M9.5 2.6v1.6M9.5 14.8v1.6M2.6 9.5h1.6M14.8 9.5h1.6M4.6 4.6l1.1 1.1M13.3 13.3l1.1 1.1M4.6 14.4l1.1-1.1M13.3 5.7l1.1-1.1"/>' +
      '<circle cx="9.5" cy="9.5" r="4.6"/><circle cx="9.5" cy="9.5" r="1.8"/>' +
      '<path d="M14.2 16.6l4.6 4.6a1.6 1.6 0 0 0 2.3-2.3l-4.6-4.6"/><path d="M20.6 13.4a3 3 0 0 1-3.6.5"/>',
    // Архитектура и дизайн: циркуль над зданием
    architecture:
      '<path class="ug-d" d="M3 21V12l5-3 5 3v9z"/>' +
      '<path d="M3 21h18M3 21V12l5-3 5 3v9M6 21v-4h4v4"/>' +
      '<circle cx="16.5" cy="3.6" r="1.3"/><path d="M15.9 4.8 13.4 12M17.1 4.8 20 13.5"/><path d="M14.3 9.6a4.6 4.6 0 0 0 4.7 1"/>',
    // IT: ноутбук, </> и искра ИИ
    it:
      '<rect class="ug-d" x="3.5" y="4" width="17" height="11.5" rx="1.6"/>' +
      '<rect x="3.5" y="4" width="17" height="11.5" rx="1.6"/><path d="M2 19.5h20l-1.5-4H3.5z"/>' +
      '<path d="m9 8-2 1.8L9 11.6M15 8l2 1.8-2 1.8M12.8 7.4l-1.6 4.8"/>' +
      '<path d="M20.5 1.2v2.4M19.3 2.4h2.4"/>',
    // Экономика и финансы: свечи + растущий тренд + монета
    finance:
      '<circle class="ug-d" cx="17.5" cy="17.5" r="4.5"/>' +
      '<path d="M4 3v15M4 6.5h0M8 7v9M12 4v8"/><rect x="2.8" y="8" width="2.4" height="5" rx=".6"/><rect x="6.8" y="9" width="2.4" height="4" rx=".6"/><rect x="10.8" y="5.5" width="2.4" height="4.5" rx=".6"/>' +
      '<path d="M2 21h8M14 4.5l3-1 1 3"/><path d="M17 3.5 12.5 12"/>' +
      '<circle cx="17.5" cy="17.5" r="4.5"/><path d="M17.5 15.2v4.6M18.9 16.1h-2a.8.8 0 0 0 0 1.6h1.2a.8.8 0 0 1 0 1.6h-2"/>',
    // Медицина: сердце с кардиограммой
    medicine:
      '<path class="ug-d" d="M12 20.5s-8-4.6-8-10.4A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 8 2.5c0 5.8-8 10.4-8 10.4z"/>' +
      '<path d="M12 20.5s-8-4.6-8-10.4A4.4 4.4 0 0 1 12 7.6a4.4 4.4 0 0 1 8 2.5c0 5.8-8 10.4-8 10.4z"/>' +
      '<path d="M5 12.5h3.2l1.4-2.6 2.2 5 1.6-3.4H19"/>',
    // Право: весы
    law:
      '<path class="ug-d" d="M2.5 13.5h6a3 3 0 0 1-6 0zM15.5 13.5h6a3 3 0 0 1-6 0z"/>' +
      '<path d="M12 3v17M7 20.5h10M4 6.5h16M12 3.2a1.2 1.2 0 1 0 0 .01"/>' +
      '<path d="M5.5 6.5 2.5 13.5h6zM18.5 6.5l-3 7h6z"/>',
    // Языки и филология: два облачка речи
    languages:
      '<path class="ug-d" d="M3 4h11a1.5 1.5 0 0 1 1.5 1.5v6A1.5 1.5 0 0 1 14 13H8l-4 3v-3H3A1.5 1.5 0 0 1 1.5 11.5v-6A1.5 1.5 0 0 1 3 4z"/>' +
      '<path d="M3 4h11a1.5 1.5 0 0 1 1.5 1.5v6A1.5 1.5 0 0 1 14 13H8l-4 3v-3H3A1.5 1.5 0 0 1 1.5 11.5v-6A1.5 1.5 0 0 1 3 4z"/>' +
      '<path d="M18 9h3a1.5 1.5 0 0 1 1.5 1.5v6A1.5 1.5 0 0 1 21 18h-1v3l-4-3h-4.5a1.5 1.5 0 0 1-1.5-1.5V16"/>' +
      '<path d="m5 11 2.5-5 2.5 5M5.8 9.5h3.4"/>',
    // Бизнес и менеджмент: портфель + стрелка роста
    business:
      '<rect class="ug-d" x="2.5" y="7" width="19" height="13" rx="2"/>' +
      '<rect x="2.5" y="7" width="19" height="13" rx="2"/><path d="M8.5 7V5a1.5 1.5 0 0 1 1.5-1.5h4A1.5 1.5 0 0 1 15.5 5v2"/>' +
      '<path d="m7 16 3.5-3.5 2.5 2.5 4-4M14.5 11H17v2.5"/>',

    /* ---------- Предметы ---------- */
    // Математика: Σ, π и линейка-угольник
    math:
      '<path class="ug-d" d="M3 21V9l12 12z"/>' +
      '<path d="M3 21V9l12 12zM6 18v-3l3 3z"/>' +
      '<path d="M15.5 3h6l-3.4 4 3.4 4h-6"/><path d="M12 14.5h8M14.3 14.5V20M18 14.5v4.2a1.3 1.3 0 0 0 2 1.1"/>',
    // Физика: атом
    physics:
      '<circle class="ug-d" cx="12" cy="12" r="9"/>' +
      '<ellipse cx="12" cy="12" rx="9.5" ry="3.8"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(120 12 12)"/>' +
      '<circle cx="12" cy="12" r="1.6" fill="currentColor"/>',
    // Английский / Reading: открытая книга + «Aa»
    english:
      '<path class="ug-d" d="M2 5.5c3-1.3 6.5-1 10 1 3.5-2 7-2.3 10-1V20c-3-1.3-6.5-1-10 1-3.5-2-7-2.3-10-1z"/>' +
      '<path d="M2 5.5c3-1.3 6.5-1 10 1 3.5-2 7-2.3 10-1V20c-3-1.3-6.5-1-10 1-3.5-2-7-2.3-10-1zM12 6.5V21"/>' +
      '<path d="m4.5 15 2-5.5 2 5.5M5.2 13.2h2.6M17.9 15v-3.2M17.9 12.6a1.7 1.7 0 1 0 0 2.4"/>',
    // Логика: пазл + искра идеи
    logic:
      '<path class="ug-d" d="M4 8h3.2a2 2 0 1 1 3.6 0H14v3.2a2 2 0 1 1 0 3.6V18H10.8a2 2 0 1 0-3.6 0H4z"/>' +
      '<path d="M4 8h3.2a2 2 0 1 1 3.6 0H14v3.2a2 2 0 1 1 0 3.6V18H10.8a2 2 0 1 0-3.6 0H4z"/>' +
      '<path d="M19 2.5v2.2M21.6 5.2l-1.5 1.5M16.4 5.2l1.5 1.5M19 9.2a1.6 1.6 0 1 0 0-.01"/>',
    // Химия: колба
    chemistry:
      '<path class="ug-d" d="M6.2 15h11.6l2.6 4.6A1.6 1.6 0 0 1 19 22H5a1.6 1.6 0 0 1-1.4-2.4z"/>' +
      '<path d="M9 2.5h6M10 2.5v6.3L3.6 19.6A1.6 1.6 0 0 0 5 22h14a1.6 1.6 0 0 0 1.4-2.4L14 8.8V2.5M6.2 15h11.6"/>' +
      '<circle cx="10" cy="18.4" r=".9"/><circle cx="14.2" cy="17.6" r="1.2"/>',
    // Биология: ДНК
    biology:
      '<path class="ug-d" d="M7 2c0 5 10 6 10 10s-10 5-10 10h10c0-5-10-6-10-10S17 7 17 2z" opacity=".1"/>' +
      '<path d="M7 2c0 5 10 6 10 10S7 17 7 22M17 2c0 5-10 6-10 10s10 5 10 10"/>' +
      '<path d="M8.5 5h7M10 8.5h4M10 15.5h4M8.5 19h7"/>',
    // История: свиток
    history:
      '<path class="ug-d" d="M6 3.5h11a2 2 0 0 1 2 2V18H8V5.5a2 2 0 0 0-2-2z"/>' +
      '<path d="M6 3.5h11a2 2 0 0 1 2 2V18M6 3.5a2 2 0 0 0-2 2V8h4M8 5.5V18a2.5 2.5 0 0 0 2.5 2.5h9A2.5 2.5 0 0 0 22 18h-9.5a2.5 2.5 0 0 1-2.5 2.5"/>' +
      '<path d="M11 8h5M11 11h5M11 14h3"/>',
    // География: глобус с меридианами и маркером
    geography:
      '<circle class="ug-d" cx="11" cy="13" r="8.5"/>' +
      '<circle cx="11" cy="13" r="8.5"/><path d="M2.5 13h17M11 4.5c2.4 2.3 3.5 5.2 3.5 8.5s-1.1 6.2-3.5 8.5c-2.4-2.3-3.5-5.2-3.5-8.5s1.1-6.2 3.5-8.5z"/>' +
      '<path d="M19.5 1.5a2.6 2.6 0 0 1 2.6 2.6c0 2-2.6 4.4-2.6 4.4s-2.6-2.4-2.6-4.4a2.6 2.6 0 0 1 2.6-2.6z"/>',

    /* ---------- Общее ---------- */
    university:
      '<path class="ug-d" d="M3 9h18v10H3z"/>' +
      '<path d="M2 21h20M3 9h18M12 2.5 2.5 8.2v.8h19v-.8zM5.5 9v9M9.5 9v9M14.5 9v9M18.5 9v9M3 18h18"/>'
  };

  /* Синонимы: icon_type/icon из базы → ключ иконки.
     Старые ключи (cog, pen, code, chart, calc, atom, lang, brain) поддержаны. */
  var ALIAS = {
    cog: 'engineering', muhandislik: 'engineering', engineering: 'engineering',
    pen: 'architecture', ad: 'architecture', design: 'architecture', architecture: 'architecture',
    code: 'it', it: 'it', cs: 'it',
    chart: 'finance', finance: 'finance', economics: 'finance',
    calc: 'math', math: 'math', matematika: 'math',
    atom: 'physics', physics: 'physics', fizika: 'physics',
    lang: 'english', english: 'english', reading: 'english',
    brain: 'logic', logic: 'logic', logika: 'logic'
  };

  function iconKey(type) {
    var k = String(type || '').toLowerCase();
    return P[k] ? k : (ALIAS[k] || 'university');
  }

  /* Голый SVG-иконка нужного размера (цвет наследуется) */
  function icon(type, size) {
    var s = size || 24;
    return '<svg class="ug-ico" width="' + s + '" height="' + s + '" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      P[iconKey(type)] + '</svg>';
  }

  /* Плитка с иконкой: цветная подложка, работает в светлой и тёмной теме.
     color — основной цвет записи (icon_color / color из базы). */
  function tile(type, color, opts) {
    opts = opts || {};
    var size = opts.size || 64;
    var cls = 'ug-tile' + (opts.cls ? ' ' + opts.cls : '');
    var safe = /^#[0-9a-f]{3,8}$/i.test(color || '') ? color : '#2563EB';
    return '<span class="' + cls + '" style="--ic:' + safe + '; --ts:' + size + 'px;">' +
      icon(type, Math.round(size * 0.56)) + '</span>';
  }

  /* --------------------------------------------------------------------------
     2. УНИВЕРСИТЕТЫ: логотипы (прозрачный PNG/SVG) и фоны hero.
        Логотип не прописывается в коде: файл static/images/universities/logos/<ключ>.png
        (ключ = ttpu, inha, ...) Django сам находит при загрузке страницы (<script id="ug-logos">,
        см. src/context_processors.py). Нет файла — показывается монограмма.
     -------------------------------------------------------------------------- */
  var UNIS = {
    ttpu:    { id: 1, short: 'TTPU',    color: '#0F2A5C', bg: 'turin_bg.jpg' },
    inha:    { id: 2, short: 'INHA',    color: '#1D4ED8', bg: null },
    tatu:    { id: 3, short: 'TATU',    color: '#334155', bg: null },
    wiut:    { id: 4, short: 'WIUT',    color: '#0F172A', bg: null },
    mdis:    { id: 5, short: 'MDIS',    color: '#B91C1C', bg: null },
    webster: { id: 6, short: 'WEBSTER', color: '#1E3A8A', bg: null },
    amity:   { id: 7, short: 'AMITY',   color: '#B45309', bg: null },
    bmu:     { id: 8, short: 'BMU',     color: '#25356F', bg: null },
    newuu:   { id: 9, short: 'NewUU',   color: '#0F2A5C', bg: null },
    cau:     { id: 10, short: 'CAU',    color: '#1B2A55', bg: null },
    kiut:    { id: 11, short: 'KIUT',   color: '#0033A0', bg: null }
  };
  var UNI_BY_ID = {};
  Object.keys(UNIS).forEach(function (k) { UNI_BY_ID[UNIS[k].id] = k; });

  function uni(keyOrId) {
    var k = String(keyOrId == null ? '' : keyOrId).toLowerCase();
    if (UNIS[k]) return UNIS[k];
    if (UNI_BY_ID[k]) return UNIS[UNI_BY_ID[k]];
    return null;
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  /* Ключ вуза (slug): ttpu, inha, ... Принимает ключ, id или название */
  function slug(keyOrId) {
    var k = String(keyOrId == null ? '' : keyOrId).toLowerCase();
    if (UNIS[k]) return k;
    if (UNI_BY_ID[k]) return UNI_BY_ID[k];
    return k.normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  }

  var LOGO_FILES = null;
  function logoFiles() {
    if (!LOGO_FILES) {
      var el = document.getElementById('ug-logos');
      try { LOGO_FILES = el ? JSON.parse(el.textContent) : {}; } catch (e) { LOGO_FILES = {}; }
    }
    return LOGO_FILES;
  }

  /* URL логотипа static/images/universities/logos/<slug>.<png|svg|webp|jpg> или null.
     Список реально существующих файлов отдаёт Django (<script id="ug-logos">), поэтому
     лишних запросов и ошибок 404 в консоли нет. */
  function uniLogoUrl(keyOrId) {
    var f = logoFiles()[slug(keyOrId)];
    return f ? imgBase() + 'universities/logos/' + f : null;
  }

  /* Знак вуза: логотип на белой плашке, иначе монограмма цвета вуза */
  function uniMark(keyOrId, opts) {
    opts = opts || {};
    var u = uni(keyOrId) || { short: opts.text || '?', color: opts.color || '#0F2A5C' };
    var size = opts.size || 76;
    var text = u.short || opts.text;
    var url = uniLogoUrl(keyOrId);
    var long = !url && String(text).length > 6;
    return '<span class="ug-mark' + (url ? ' has-logo' : '') + (long ? ' is-long' : '') + '" style="--mc:' + esc(u.color) +
      '; --ms:' + size + 'px;">' +
      (url ? '<img src="' + esc(url) + '" alt="' + esc(text) + '" loading="lazy">' : esc(text)) + '</span>';
  }

  /* --------------------------------------------------------------------------
     3. ФОНЫ hero-navy: только фото (вуз, направление, программа) под затемнением.
     -------------------------------------------------------------------------- */
  /* Затемнение: над фото плотнее (как было в шаблонах), без фото чуть легче */
  var SHADE = 'linear-gradient(135deg, rgba(15,42,92,0.90) 0%, rgba(21,56,120,0.74) 55%, rgba(13,34,74,0.88) 100%)';
  var SHADE_PHOTO = 'linear-gradient(135deg, rgba(15,42,92,0.93) 0%, rgba(21,56,120,0.82) 55%, rgba(13,34,74,0.91) 100%)';

  function heroBg(photo) {
    return photo ? [SHADE_PHOTO, "url('" + imgBase() + photo + "')"].join(', ') : SHADE;
  }

  /* Фон страницы направления: фото направления, если есть (иначе только градиент) */
  var DIR_PHOTO = { it: 'it_direction_bg.jfif' };

  function directionBg(dir) {
    return heroBg(DIR_PHOTO[iconKey(dir && (dir.icon_type || dir.icon))] || null);
  }

  /* Фон страниц вуза и программы: фото вуза (если есть) */
  function universityBg(keyOrId) { var u = uni(keyOrId); return heroBg(u && u.bg); }
  function trackBg(keyOrId) { return universityBg(keyOrId); }

  function setBg(el, value) {
    if (typeof el === 'string') el = document.getElementById(el) || document.querySelector(el);
    if (el) el.style.backgroundImage = value;
  }

  window.UG_MEDIA = {
    icon: icon,
    tile: tile,
    iconKey: iconKey,
    icons: Object.keys(P),
    universities: UNIS,
    uni: uni,
    slug: slug,
    uniLogoUrl: uniLogoUrl,
    uniMark: uniMark,
    heroBg: heroBg,
    directionBg: directionBg,
    universityBg: universityBg,
    trackBg: trackBg,
    setBg: setBg
  };
})();
