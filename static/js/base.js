/* Qabul.uz — shared navbar/footer behaviour (base.html) */
(function () {
  'use strict';

  var header = document.getElementById('qbHeader');
  var progress = document.getElementById('qbProgress');
  var burger = document.getElementById('qbBurger');
  var mobile = document.getElementById('qbMobile');
  var toTop = document.getElementById('qbToTop');
  var ticking = false;

  function updateOnScroll() {
    var y = window.scrollY || document.documentElement.scrollTop;
    var max = document.documentElement.scrollHeight - window.innerHeight;
    if (header) header.classList.toggle('is-scrolled', y > 8);
    if (progress) progress.style.width = (max > 0 ? Math.min(100, (y / max) * 100) : 0) + '%';
    ticking = false;
  }

  window.addEventListener('scroll', function () {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(updateOnScroll);
    }
  }, { passive: true });
  window.addEventListener('resize', updateOnScroll);
  updateOnScroll();

  function setMenu(open) {
    if (!burger || !mobile) return;
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    mobile.classList.toggle('is-open', open);
    mobile.setAttribute('aria-hidden', open ? 'false' : 'true');
    document.body.classList.toggle('qb-no-scroll', open);
  }

  if (burger && mobile) {
    burger.addEventListener('click', function () {
      setMenu(burger.getAttribute('aria-expanded') !== 'true');
    });

    mobile.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('a')) setMenu(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setMenu(false);
    });

    document.addEventListener('click', function (e) {
      if (header && !header.contains(e.target)) setMenu(false);
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth > 1024) setMenu(false);
    });
  }

  if (toTop) {
    toTop.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
  /* ======================================================================
       Тема (cookie qb_theme).
       window.QB объявлен inline-скриптом в <head> (base.html).
       ====================================================================== */
    var QB = window.QB;
    var root = document.documentElement;
    var themeButtons = document.querySelectorAll('[data-theme-toggle]');
    var themeMeta = document.querySelector('meta[name="theme-color"]');
    var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var activeTransition = null;
  
    function currentTheme() {
      return root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    }
  
    function getThemeHint(theme) {
      var key = theme === 'dark' ? 'theme_to_light' : 'theme_to_dark';
      return window.I18n ? window.I18n.t(key) : '';
    }
  
    function paintTheme(theme) {
      var isDark = theme === 'dark';
      var hint = getThemeHint(theme);
      root.setAttribute('data-theme', theme);
      var customBg = window.UG_THEME_BG && window.UG_THEME_BG[theme];   // фон из UG_THEME (theme.js), если color2 изменён
      if (themeMeta) themeMeta.setAttribute('content', customBg || (isDark ? '#0B1120' : '#FFFFFF'));
      themeButtons.forEach(function (btn) {
        btn.setAttribute('aria-checked', isDark ? 'true' : 'false');
        if (hint) {
          btn.setAttribute('aria-label', hint);
          btn.setAttribute('title', hint);
        }
      });
    }
  
    function saveTheme(theme) {
      paintTheme(theme);
      QB.setCookie('qb_theme', theme);
    }
  
    function toggleTheme(e) {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
  
      if (!document.startViewTransition || reduceMotion) {
        saveTheme(next);
        return;
      }
  
      if (activeTransition && typeof activeTransition.skipTransition === 'function') {
        activeTransition.skipTransition();
      }
  
      var rect = e.currentTarget.getBoundingClientRect();
      var x = rect.left + rect.width / 2;
      var y = rect.top + rect.height / 2;
      var radius = Math.hypot(
        Math.max(x, window.innerWidth - x),
        Math.max(y, window.innerHeight - y)
      );
  
      var transition = document.startViewTransition(function () { saveTheme(next); });
      activeTransition = transition;
  
      transition.ready.then(function () {
        root.animate(
          { clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + radius + 'px at ' + x + 'px ' + y + 'px)'] },
          { duration: 520, easing: 'cubic-bezier(0.16, 1, 0.3, 1)', pseudoElement: '::view-transition-new(root)' }
        );
      }).catch(function () {});
  
      transition.finished.finally(function () {
        if (activeTransition === transition) activeTransition = null;
      });
    }
  
    paintTheme(currentTheme());
    themeButtons.forEach(function (btn) {
      btn.addEventListener('click', toggleTheme);
    });
  
    // Пока пользователь не выбирал тему вручную, следуем за системной
    if (window.matchMedia) {
      var systemDark = window.matchMedia('(prefers-color-scheme: dark)');
      var onSystemChange = function (ev) {
        if (!QB.getCookie('qb_theme')) paintTheme(ev.matches ? 'dark' : 'light');
      };
      if (systemDark.addEventListener) systemDark.addEventListener('change', onSystemChange);
    }
  
    // Другая вкладка сменила тему: при возврате на эту вкладку (и из bfcache) подхватываем cookie
    function syncThemeFromCookie() {
      var saved = QB.getCookie('qb_theme');
      if ((saved === 'dark' || saved === 'light') && saved !== currentTheme()) paintTheme(saved);
    }
    document.addEventListener('visibilitychange', function () { if (!document.hidden) syncThemeFromCookie(); });
    window.addEventListener('pageshow', function (e) { if (e.persisted) syncThemeFromCookie(); });

    /* ---------- Язык ----------
       Переводы, переключатель и cookie qb_lang — в static/js/i18n.js.
       Здесь только обновляем подсказку кнопки темы при смене языка. */
    if (window.I18n) window.I18n.onChange(function () { paintTheme(currentTheme()); });
})();

/* Переход по клику на карточку/строку: <div data-href="page.html?id=1">.
   Замена inline onclick (запрещён политикой CSP). Только относительные адреса. */
document.addEventListener('click', function (e) {
  var el = e.target.closest && e.target.closest('[data-href]');
  if (!el || e.target.closest('a, button')) return;
  var href = el.getAttribute('data-href') || '';
  if (/^[a-z][a-z0-9+.-]*:/i.test(href) || href.indexOf('//') === 0) return;
  window.location.href = href;
});
