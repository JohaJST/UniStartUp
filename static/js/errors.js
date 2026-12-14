/* Страницы ошибок: кнопка «Назад» показывается, только если есть куда вернуться. */
(function () {
  var btn = document.querySelector('[data-err-back]');
  if (!btn) return;
  var sameSite = document.referrer && document.referrer.indexOf(location.origin) === 0;
  if (history.length > 1 && sameSite) {
    btn.hidden = false;
    btn.addEventListener('click', function () { history.back(); });
  }
})();
