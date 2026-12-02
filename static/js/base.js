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
       Тема (cookie qb_theme) и язык (cookie qb_lang).
       window.QB объявлен inline-скриптом в <head> (base.html).
       ====================================================================== */
    var QB = window.QB;
    var root = document.documentElement;
    var themeButtons = document.querySelectorAll('[data-theme-toggle]');
    var themeMeta = document.querySelector('meta[name="theme-color"]');
    var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var activeTransition = null;
  
    var SHELL_I18N = {
      uz: {
        theme_to_dark: "Tungi rejimni yoqish",
        theme_to_light: "Kunduzgi rejimni yoqish",
        nav_home: "Bosh sahifa",
        nav_dirs: "Yo'nalishlar",
        nav_unis: "Universitetlar",
        nav_exams: "Imtihonlar",
        nav_course: "Tayyorlov kursi",
        nav_contact: "Aloqa",
        footer_pages: "Sahifalar",
        footer_study: "O'qish",
        footer_results: "Natijalar",
        p4_materials: "Materiallar",
        p8_hero_title: "Turin'ga 3 oyda tayyorlaning",
        p8_hero_sub: "Turin Politexnika Universiteti va boshqa Italiya oliygohlari uchun muvaffaqiyatli qabul sari ishonchli yo'l.",
        p8_enroll: "Hoziroq yozilish",
        p8_footer_tag: "Ta'lim orqali katta imkoniyatlar.",
        p8_hours: "Har kuni 09:00 – 21:00",
        p8_tg_sub: "Telegram'da yozing",
        p8_addr1: "Toshkent, Uzbekiston",
        p8_addr2: "Kichik Xalqa Yoli, 17",
        p8_rights: "Barcha huquqlar himoyalangan."
      },
      ru: {
        theme_to_dark: "Включить тёмную тему",
        theme_to_light: "Включить светлую тему",
        nav_home: "Главная",
        nav_dirs: "Направления",
        nav_unis: "Университеты",
        nav_exams: "Экзамены",
        nav_course: "Подготовительный курс",
        nav_contact: "Контакты",
        footer_pages: "Страницы",
        footer_study: "Обучение",
        footer_results: "Результаты",
        p4_materials: "Материалы",
        p8_hero_title: "Подготовьтесь в Turin за 3 месяца",
        p8_hero_sub: "Надёжный путь к поступлению в Туринский политехнический университет и ведущие вузы Италии.",
        p8_enroll: "Записаться сейчас",
        p8_footer_tag: "Большие возможности через образование.",
        p8_hours: "Ежедневно 09:00 – 21:00",
        p8_tg_sub: "Напишите в Telegram",
        p8_addr1: "Ташкент, Узбекистан",
        p8_addr2: "Малая Кольцевая Дорога, 17",
        p8_rights: "Все права защищены."
      },
      en: {
        theme_to_dark: "Switch to dark mode",
        theme_to_light: "Switch to light mode",
        nav_home: "Home",
        nav_dirs: "Directions",
        nav_unis: "Universities",
        nav_exams: "Exams",
        nav_course: "Prep Course",
        nav_contact: "Contact",
        footer_pages: "Pages",
        footer_study: "Study",
        footer_results: "Results",
        p4_materials: "Materials",
        p8_hero_title: "Prepare for Turin in 3 Months",
        p8_hero_sub: "A proven pathway to admission at Politecnico di Torino and leading Italian technical universities.",
        p8_enroll: "Enroll Now",
        p8_footer_tag: "Bigger opportunities through education.",
        p8_hours: "Daily 09:00 – 21:00",
        p8_tg_sub: "Message on Telegram",
        p8_addr1: "Tashkent, Uzbekistan",
        p8_addr2: "Little Ring Road 17",
        p8_rights: "All rights reserved."
      }
    };
  
    function currentTheme() {
      return root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    }
  
    function getThemeHint(theme) {
      var lang = QB.getLang();
      var dict = SHELL_I18N[lang] || SHELL_I18N.uz;
      return theme === 'dark' ? dict.theme_to_light : dict.theme_to_dark;
    }
  
    function paintTheme(theme) {
      var isDark = theme === 'dark';
      var hint = getThemeHint(theme);
      root.setAttribute('data-theme', theme);
      if (themeMeta) themeMeta.setAttribute('content', isDark ? '#0B1120' : '#FFFFFF');
      themeButtons.forEach(function (btn) {
        btn.setAttribute('aria-checked', isDark ? 'true' : 'false');
        btn.setAttribute('aria-label', hint);
        btn.setAttribute('title', hint);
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
  
    /* ---------- Язык шапки/футера (на страницах без app.js) ---------- */
    // На страницах с app.js перевод делает он сам, здесь только активная кнопка, lang и подсказка темы
    var hasAppI18n = (typeof I18N !== 'undefined') && (typeof applyTranslations === 'function');
  
    function applyShellLang(lang) {
      root.setAttribute('lang', lang);
      paintTheme(currentTheme());
  
      document.querySelectorAll('.lang-btn').forEach(function (btn) {
        var on = btn.getAttribute('data-lang') === lang;
        btn.classList.toggle('active', on);
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
  
      if (hasAppI18n) return;
  
      var dict = SHELL_I18N[lang];
      if (!dict) return;
      document.querySelectorAll('.qb-header [data-i18n], .qb-cta-band [data-i18n], .qb-footer [data-i18n]').forEach(function (el) {
        var key = el.getAttribute('data-i18n');
        if (Object.prototype.hasOwnProperty.call(dict, key)) el.textContent = dict[key];
      });
    }
  
    document.querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var lang = btn.getAttribute('data-lang');
        QB.setLang(lang);
        applyShellLang(QB.getLang());
      });
    });
  
    applyShellLang(QB.getLang());
})();