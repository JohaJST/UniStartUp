/* ==========================================================================
   UniGo — единый движок переводов интерфейса (window.I18n)

   Откуда берутся тексты
     static/i18n/uz.json, ru.json, en.json — ВСЕ статические тексты платформы.
     Django кладёт словарь текущего языка прямо в <head>
     (<script type="application/json" id="qb-i18n">), поэтому первая
     отрисовка сразу на нужном языке. При переключении языка нужный JSON
     догружается один раз и кэшируется.

   Язык
     Язык страницы задаёт префикс адреса (/uz/…, /ru/…, /en/…); Django отдаёт его в <html lang="…">.
     Cookie qb_lang только запоминает выбор для редиректа с корня «/» (её пишет I18n.setLang()
     и первая отрисовка страницы). Смена языка ведёт на тот же путь в другом языке.
     Динамические данные из БД переводит Django (django-modeltranslation).

   Разметка
     data-i18n="key"                 → textContent
     data-i18n-args='{"n": 5}'       → параметры для {n} и форм множественного числа
     data-i18n-attr="placeholder:key; aria-label:key2"  → атрибуты
     data-i18n-placeholder="key"     → placeholder (старый формат, поддерживается)
     <body data-i18n-mode="reload">  → страница с данными из БД: при смене
                                       языка перезагружается, чтобы Django
                                       отдал данные на новом языке.

   JS
     I18n.t('key', { n: 3 })  I18n.getLang()  I18n.setLang('ru')
     I18n.apply(rootEl)       I18n.onChange(fn)  или событие 'i18n:change'

   Формат значения в JSON
     "строка с {brand} и {n}"  или для множественного числа
     { "one": "{n} программа", "few": "{n} программы", "many": "{n} программ", "other": "{n} программы" }
   ========================================================================== */
(function () {
  'use strict';

  var LANGS = ['uz', 'ru', 'en'];
  var DEFAULT_LANG = 'uz';
  var COOKIE = 'qb_lang';
  var PREFIX = /^\/(uz|ru|en)(?=\/|$)/;
  var root = document.documentElement;
  var script = document.currentScript;
  var baseUrl = (script && script.getAttribute('data-i18n-url')) || '/static/i18n/';
  var version = (script && script.getAttribute('data-i18n-version')) || '';

  var dicts = {};
  var pending = {};
  var listeners = [];
  var warned = {};
  var pluralRules = {};

  function readCookie(name) {
    var parts = document.cookie ? document.cookie.split('; ') : [];
    for (var i = 0; i < parts.length; i++) {
      var idx = parts[i].indexOf('=');
      if (idx > -1 && parts[i].slice(0, idx) === name) {
        try { return decodeURIComponent(parts[i].slice(idx + 1)); } catch (e) { return parts[i].slice(idx + 1); }
      }
    }
    return '';
  }

  function writeCookie(name, value) {
    var secure = location.protocol === 'https:' ? '; Secure' : '';
    document.cookie = name + '=' + encodeURIComponent(value) +
      '; path=/; max-age=' + (365 * 24 * 60 * 60) + '; SameSite=Lax' + secure;
  }

  function normalize(lang) {
    lang = String(lang || '').toLowerCase().slice(0, 2);
    return LANGS.indexOf(lang) > -1 ? lang : '';
  }

  // Язык страницы выбрал сервер (<html lang>); cookie — запасной вариант
  var lang = normalize(root.getAttribute('lang')) || normalize(readCookie(COOKIE)) || DEFAULT_LANG;
  root.setAttribute('lang', lang);

  // Тот же путь с запросом и якорем на другом языке; только на своём сайте (меняем лишь первый сегмент)
  function urlFor(target) {
    if (!PREFIX.test(location.pathname)) return '';
    return location.pathname.replace(PREFIX, '/' + target) + location.search + location.hash;
  }

  // canonical и og:url после живой смены языка указывают на адрес нового языка
  function retargetMeta() {
    var swap = function (value) {
      return String(value || '').replace(/^(https?:\/\/[^\/]+)\/(uz|ru|en)(?=\/|$)/, '$1/' + lang);
    };
    var link = document.querySelector('link[rel="canonical"]');
    if (link) link.setAttribute('href', swap(link.getAttribute('href')));
    var og = document.querySelector('meta[property="og:url"]');
    if (og) og.setAttribute('content', swap(og.getAttribute('content')));
  }

  var inline = document.getElementById('qb-i18n');
  if (inline) {
    try { dicts[lang] = JSON.parse(inline.textContent || '{}'); } catch (e) { dicts[lang] = {}; }
  }

  /* ---------- Перевод ---------- */

  function brand() {
    return (document.body && document.body.getAttribute('data-brand')) || '';
  }

  function plural(value, n, forLang) {
    if (value === null || typeof value !== 'object') return value;
    var form = 'other';
    if (typeof n === 'number' && window.Intl && Intl.PluralRules) {
      if (!pluralRules[forLang]) pluralRules[forLang] = new Intl.PluralRules(forLang);
      form = pluralRules[forLang].select(n);
    }
    return value[form] !== undefined ? value[form] : value.other;
  }

  function format(str, params) {
    return String(str).replace(/\{(\w+)\}/g, function (m, name) {
      if (name === 'brand') return brand();
      return params && params[name] !== undefined ? params[name] : m;
    });
  }

  function has(key, forLang) {
    var d = dicts[forLang || lang];
    return !!d && Object.prototype.hasOwnProperty.call(d, key);
  }

  function t(key, params, forLang) {
    var l = forLang || lang;
    if (!has(key, l)) {
      if (!warned[key]) { warned[key] = true; if (window.console) console.warn('[i18n] нет перевода: ' + key + ' (' + l + ')'); }
      return key;
    }
    var n = params && params.n !== undefined ? Number(params.n) : undefined;
    return format(plural(dicts[l][key], n, l), params);
  }

  function readArgs(el) {
    var raw = el.getAttribute('data-i18n-args');
    if (!raw) return undefined;
    try { return JSON.parse(raw); } catch (e) { return undefined; }
  }

  function each(scope, selector, fn) {
    var list = scope.querySelectorAll(selector);
    for (var i = 0; i < list.length; i++) fn(list[i]);
    if (scope.matches && scope.matches(selector)) fn(scope);
  }

  function apply(scope) {
    scope = scope || document;

    each(scope, '[data-i18n]', function (el) {
      var key = el.getAttribute('data-i18n');
      if (key && has(key)) el.textContent = t(key, readArgs(el));
    });

    each(scope, '[data-i18n-placeholder]', function (el) {
      var key = el.getAttribute('data-i18n-placeholder');
      if (key && has(key)) el.setAttribute('placeholder', t(key));
    });

    each(scope, '[data-i18n-attr]', function (el) {
      el.getAttribute('data-i18n-attr').split(';').forEach(function (pair) {
        var idx = pair.indexOf(':');
        if (idx < 0) return;
        var attr = pair.slice(0, idx).trim();
        var key = pair.slice(idx + 1).trim();
        if (attr && key && has(key)) el.setAttribute(attr, t(key, readArgs(el)));
      });
    });

    paintSwitchers();
  }

  var SWITCH = '.qb-lang [data-lang], .lang-btn[data-lang]';

  function paintSwitchers() {
    each(document, SWITCH, function (btn) {
      var on = btn.getAttribute('data-lang') === lang;
      btn.classList.toggle('active', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  /* ---------- Загрузка словарей ---------- */

  function load(target) {
    if (dicts[target]) return Promise.resolve(dicts[target]);
    if (pending[target]) return pending[target];
    var url = baseUrl + target + '.json' + (version ? '?v=' + encodeURIComponent(version) : '');
    pending[target] = fetch(url, { credentials: 'same-origin', cache: 'force-cache' })
      .then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        return res.json();
      })
      .then(function (data) {
        delete data._meta;
        dicts[target] = data;
        return data;
      })
      .finally(function () { delete pending[target]; });
    return pending[target];
  }

  /* ---------- Смена языка ---------- */

  function emit() {
    listeners.slice().forEach(function (fn) {
      try { fn(lang); } catch (e) { if (window.console) console.error(e); }
    });
    // Совместимость со старыми страницами: window.onLanguageChanged = render…
    if (typeof window.onLanguageChanged === 'function') {
      try { window.onLanguageChanged(lang); } catch (e) { if (window.console) console.error(e); }
    }
    try { document.dispatchEvent(new CustomEvent('i18n:change', { detail: { lang: lang } })); } catch (e) { /* старые браузеры */ }
  }

  function setLang(next) {
    next = normalize(next);
    if (!next) return Promise.resolve(lang);
    writeCookie(COOKIE, next);
    if (next === lang) { paintSwitchers(); return Promise.resolve(lang); }

    var target = urlFor(next);
    function go() { if (target) location.assign(target); else location.reload(); }

    // Страница с данными из БД: Django отдаёт её на новом языке по адресу нового языка
    if (document.body && document.body.getAttribute('data-i18n-mode') === 'reload') {
      go();
      return Promise.resolve(next);
    }

    root.classList.add('i18n-switching');
    return load(next).then(function () {
      lang = next;
      root.setAttribute('lang', lang);
      if (target) { try { history.replaceState(history.state, '', target); } catch (e) { /* адрес не обновился: не страшно */ } }
      retargetMeta();
      apply(document);
      emit();
      return lang;
    }).catch(function () {
      // Нет сети / файла — пусть сервер отрисует страницу на новом языке
      go();
      return next;
    }).finally(function () {
      root.classList.remove('i18n-switching');
    });
  }

  function onChange(fn) {
    if (typeof fn === 'function') listeners.push(fn);
  }

  /* ---------- Переключатель (один обработчик на все .qb-lang на странице) ---------- */

  document.addEventListener('click', function (e) {
    var btn = e.target.closest && e.target.closest(SWITCH);
    if (!btn) return;
    e.preventDefault();
    setLang(btn.getAttribute('data-lang'));
  });

  // Догружаем словарь заранее, когда курсор/фокус на кнопке языка
  function prefetch(e) {
    var btn = e.target.closest && e.target.closest(SWITCH);
    if (btn) load(normalize(btn.getAttribute('data-lang')) || lang).catch(function () {});
  }
  document.addEventListener('pointerover', prefetch, { passive: true });
  document.addEventListener('focusin', prefetch);

  /* ---------- Первая отрисовка ---------- */

  // Пока тексты не подставлены, [data-i18n] скрыты (класс снимается сразу после apply)
  root.classList.add('i18n-pending');
  var revealTimer = setTimeout(function () { root.classList.remove('i18n-pending'); }, 2500);

  function boot() {
    // Выбор запоминаем по адресу страницы: корень «/» поведёт на этот язык (cookie нужна только для этого)
    if (readCookie(COOKIE) !== lang) writeCookie(COOKIE, lang);
    apply(document);
    clearTimeout(revealTimer);
    root.classList.remove('i18n-pending');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  window.I18n = {
    LANGS: LANGS.slice(),
    DEFAULT_LANG: DEFAULT_LANG,
    t: function (key, params) { return t(key, params); },
    has: function (key) { return has(key); },
    getLang: function () { return lang; },
    setLang: setLang,
    apply: apply,
    load: load,
    onChange: onChange
  };
})();
