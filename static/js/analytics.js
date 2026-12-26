/* Аналитика воронки (Umami). Без cookie. Если Umami не подключён — ничего не делает.
   В события НИКОГДА не кладём имя, телефон и другие персональные данные. */
(function () {
  'use strict';

  window.QBTrack = function (name, props) {
    try {
      if (!window.umami || typeof window.umami.track !== 'function') return;
      var data = { lang: window.QB ? window.QB.getLang() : '' };
      if (props) { for (var k in props) { if (Object.prototype.hasOwnProperty.call(props, k)) data[k] = props[k]; } }
      window.umami.track(name, data);
    } catch (err) { /* аналитика не должна ломать сайт */ }
  };

  // Любая кнопка/ссылка с data-track-cta="место" считается кликом по призыву к действию
  document.addEventListener('click', function (e) {
    var el = e.target.closest ? e.target.closest('[data-track-cta]') : null;
    if (el) window.QBTrack('cta_click', { place: el.getAttribute('data-track-cta') });
  });
})();
