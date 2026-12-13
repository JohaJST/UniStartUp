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

    function run() {
      var q = input ? input.value.trim().toLowerCase() : '';
      var shown = 0;
      rows.forEach(function (row) {
        var ok = (cat === 'all' || row.getAttribute('data-cat') === cat) &&
                 (!q || (row.getAttribute('data-search') || '').indexOf(q) > -1);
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

  /* Кнопка «+N» раскрывает скрытые профессии в строке; повторный клик сворачивает. Клик не открывает строку (button). */
  function jobsToggle(sel) {
    document.querySelectorAll(sel).forEach(function (btn) {
      btn.addEventListener('click', function () {
        var box = btn.closest('[data-jobs]');
        var open = btn.getAttribute('aria-expanded') !== 'true';
        box.querySelectorAll('.dir-job-extra').forEach(function (el) { el.hidden = !open; });
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        box.classList.toggle('is-open', open);
        btn.querySelector('[data-jobs-label]').textContent = open ? '−' : '+' + btn.getAttribute('data-more');
      });
    });
  }

  return { filterList: filterList, jobsToggle: jobsToggle, hydrateTiles: hydrateTiles };
})();
