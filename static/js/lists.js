/* ==========================================================================
   Списки, которые Django отдаёт готовой разметкой (направления, вузы):
   только клиентский поиск и фильтр по категории + иконки-плитки.
   Данные не рисуются в JS: они приходят из БД, здесь лишь прячутся строки.
   ========================================================================== */
'use strict';

window.UG_LISTS = (function () {
  /* <span data-ug-tile="it" data-ug-color="#059669" data-ug-size="64"> → плитка из UG_MEDIA */
  function hydrateTiles(root) {
    if (!window.UG_MEDIA) return;
    (root || document).querySelectorAll('[data-ug-tile]').forEach(function (el) {
      var size = parseInt(el.getAttribute('data-ug-size'), 10) || 64;
      el.outerHTML = UG_MEDIA.tile(el.getAttribute('data-ug-tile'), el.getAttribute('data-ug-color'), { size: size });
    });
  }

  /* Та же нормализация, что core/search.py: регистр, ё/е, апострофы o' o‘ oʻ, пробелы. */
  var APOS = /['\u2018\u2019\u201b\u02bb\u02bc\u02b9\u02bd\u2032`\u00b4]/g;
  function normalize(text) {
    text = String(text || '');
    if (text.normalize) text = text.normalize('NFKC');
    return text.toLowerCase().replace(/ё/g, 'е').replace(APOS, '').replace(/\s+/g, ' ').trim();
  }

  function $(sel) { return sel ? document.querySelector(sel) : null; }

  /* opts: rows (селектор строк с data-search и, для чипов, data-cat), search (поле поиска),
     chips (кнопки категорий с data-cat), empty (блок «ничего не найдено»), total (элемент с data-i18n-args {n}) */
  function filterList(opts) {
    hydrateTiles();
    var rows = Array.prototype.slice.call(document.querySelectorAll(opts.rows));
    var input = $(opts.search);
    var chips = opts.chips ? Array.prototype.slice.call(document.querySelectorAll(opts.chips)) : [];
    var empty = $(opts.empty);
    var total = $(opts.total);
    var cat = 'all';
    /* Строки нормализуются один раз, а не при каждом нажатии клавиши */
    var haystack = rows.map(function (row) { return normalize(row.getAttribute('data-search')); });

    function run() {
      var words = input ? normalize(input.value).split(' ').filter(Boolean) : [];
      var shown = 0;
      rows.forEach(function (row, i) {
        /* несколько слов: должны найтись все (в любом порядке) */
        var ok = (cat === 'all' || row.getAttribute('data-cat') === cat) &&
                 words.every(function (w) { return haystack[i].indexOf(w) > -1; });
        row.hidden = !ok;
        if (ok) shown++;
      });
      if (empty) empty.hidden = shown !== 0;
      if (total) {
        total.setAttribute('data-i18n-args', JSON.stringify({ n: shown }));
        if (window.I18n) I18n.apply(total.parentElement);
      }
    }

    if (input) input.addEventListener('input', run);
    chips.forEach(function (btn) {
      btn.addEventListener('click', function () {
        chips.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        cat = btn.getAttribute('data-cat');
        run();
      });
    });
    run();
  }

  return { filterList: filterList, hydrateTiles: hydrateTiles, normalize: normalize };
})();
