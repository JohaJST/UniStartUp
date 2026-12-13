/* ==========================================================================
   Пробный экзамен (exam-format.html, result.html): общие функции.
   Вопросы, варианты, решения и переводы uz/ru/en приходят из БД: GET /api/exam/<id>/sample/ (core/exam_data.py).
   Формулы пишутся в TeX между $...$ и выводятся KaTeX (static/vendor/katex).
   ========================================================================== */
window.SampleExam = (function () {
  var script = document.currentScript;
  var DATA_URL = script.getAttribute('data-url');
  var STATIC = script.getAttribute('data-static') || '/static/';
  var KEYS = { STATE: 'ug_exam_state_v2', RESULT: 'ug_exam_result_v2' };
  var cache = null;

  /* Загружает JSON; list — вопросы экзамена: пул повторяется до config.total_questions (как в оригинале) */
  function load() {
    if (!cache) {
      cache = fetch(DATA_URL, { credentials: 'same-origin' })
        .then(function (r) { if (!r.ok) throw new Error('sample exam: ' + r.status); return r.json(); })
        .then(function (d) {
          var total = d.config.total_questions || d.questions.length;
          d.list = Array.from({ length: total }, function (_, i) { return d.questions[i % d.questions.length]; });
          return d;
        });
    }
    return cache;
  }

  var lang = function () { return window.I18n ? window.I18n.getLang() : 'uz'; };
  /* Строка или {uz, ru, en} → текст на текущем языке */
  function pick(v) {
    if (v == null) return '';
    if (typeof v === 'string') return v;
    return v[lang()] || v.uz || v.en || '';
  }
  function tex(s, display) {
    return window.katex ? window.katex.renderToString(s, { throwOnError: false, displayMode: !!display }) : s;
  }
  function rich(v) { return pick(v).replace(/\$([^$]+)\$/g, function (_, m) { return tex(m); }); }
  function img(path) { return /^(https?:)?\//.test(path) ? path : STATIC + path; }
  function time(s) {
    return [s / 3600, s / 60 % 60, s % 60].map(function (v) { return String(Math.floor(v)).padStart(2, '0'); }).join(':');
  }

  /* Текст вопроса + варианты (как body() в оригинале). Рисунок — <img> из static на месте svg */
  function body(q, chosen, letters) {
    var opts = '<div class="opts">' + q.options.map(function (o, i) {
      return '<button class="xopt' + (chosen === i ? ' on' : '') + '" data-i="' + i + '" aria-pressed="' + (chosen === i) + '">' +
        '<span class="radio"></span><span>' + letters(i) + '</span><span>' + rich(o) + '</span></button>';
    }).join('') + '</div>';
    return '<div class="qtext">' + rich(q.text) + '</div>' +
      (q.image ? '<div class="withfig"><img class="qimg" src="' + img(q.image) + '" alt="">' + opts + '</div>'
               : '<div class="plain">' + opts + '</div>');
  }

  /* Масштаб экрана 1536×1024 под окно (fit() из оригинала; учитывается высота навбара сайта) */
  function fit(wrap, screen) {
    var wide = innerWidth >= 900;
    var header = document.querySelector('header.qb-header');
    var avail = innerHeight - (header ? header.getBoundingClientRect().height : 0);
    var k = wide ? Math.min(wrap.clientWidth / 1536, Math.max(avail, 400) / 1024) : 1;
    screen.style.zoom = k;
    screen.style.width = wide ? wrap.clientWidth / k + 'px' : '';
    screen.style.height = wide ? Math.max(1024, avail / k) + 'px' : '';
  }

  return { KEYS: KEYS, load: load, pick: pick, tex: tex, rich: rich, img: img, time: time, body: body, fit: fit };
})();
