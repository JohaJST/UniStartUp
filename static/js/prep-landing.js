/* UniGo Prep — лендинг платного курса (prep-landing.html) */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 0. Если фото не загрузилось — остаётся цветной градиент ---------- */
  document.querySelectorAll('.lp-photo img').forEach(function (img) {
    function hide() { img.style.visibility = 'hidden'; }
    if (img.complete && img.naturalWidth === 0) hide();
    img.addEventListener('error', hide);
  });

  /* ---------- 1. Появление блоков при скролле ---------- */
  var revealEls = document.querySelectorAll('[data-reveal], .lp-ring');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- 2. Тикающие таймеры (пробный экзамен) ---------- */
  function fmt(sec) {
    var h = Math.floor(sec / 3600);
    var m = Math.floor((sec % 3600) / 60);
    var s = sec % 60;
    var mm = (m < 10 ? '0' : '') + m;
    var ss = (s < 10 ? '0' : '') + s;
    return h > 0 ? (h < 10 ? '0' : '') + h + ':' + mm + ':' + ss : mm + ':' + ss;
  }
  var timers = Array.prototype.map.call(document.querySelectorAll('[data-countdown]'), function (el) {
    return { el: el, left: parseInt(el.getAttribute('data-countdown'), 10) || 0, start: parseInt(el.getAttribute('data-countdown'), 10) || 0 };
  });
  if (timers.length && !reduceMotion) {
    setInterval(function () {
      timers.forEach(function (t) {
        t.left = t.left > 0 ? t.left - 1 : t.start;
        t.el.textContent = fmt(t.left);
      });
    }, 1000);
  }

  /* ---------- 3. Тур по кабинету (табы + автопрокрутка) ---------- */
  var tabs = document.querySelectorAll('.lp-tab');
  var panes = document.querySelectorAll('.lp-pane');
  var bar = document.getElementById('lpTourBar');
  var tour = document.querySelector('.lp-tour');
  var current = 0;
  var autoplay = !reduceMotion;
  var STEP_MS = 5000;
  var stepStart = 0;
  var paused = false;
  var tourVisible = false;

  function show(i) {
    current = (i + tabs.length) % tabs.length;
    tabs.forEach(function (tab, n) {
      var on = n === current;
      tab.classList.toggle('is-active', on);
      tab.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    panes.forEach(function (pane, n) {
      pane.classList.toggle('is-active', n === current);
    });
    stepStart = performance.now();
  }

  tabs.forEach(function (tab, n) {
    tab.addEventListener('click', function () {
      autoplay = false; // пользователь выбрал сам — больше не листаем
      if (bar) bar.style.width = '0';
      show(n);
    });
  });

  if (tour) {
    tour.addEventListener('mouseenter', function () { paused = true; });
    tour.addEventListener('mouseleave', function () { paused = false; stepStart = performance.now(); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        tourVisible = entries[0].isIntersecting;
        if (tourVisible) stepStart = performance.now();
      }, { threshold: 0.35 }).observe(tour);
    }
  }

  function loop(now) {
    if (autoplay && tourVisible && !paused) {
      var p = Math.min(1, (now - stepStart) / STEP_MS);
      if (bar) bar.style.width = (p * 100) + '%';
      if (p >= 1) show(current + 1);
    }
    window.requestAnimationFrame(loop);
  }
  if (tabs.length) {
    show(0);
    window.requestAnimationFrame(loop);
  }

  /* ---------- 4. Выбор трека (синхронно в карточке цены и в модалке) ---------- */
  var TG_USER = 'Joha_JST';
  var tgLink = document.getElementById('lpTgLink');
  var selectedTrack = 'Westminster';

  function setTrack(name) {
    selectedTrack = name;
    document.querySelectorAll('.lp-track').forEach(function (btn) {
      var on = btn.getAttribute('data-track') === name;
      btn.classList.toggle('is-active', on);
      btn.setAttribute('aria-checked', on ? 'true' : 'false');
    });
    if (tgLink) {
      // Текст сообщения — на языке страницы (ключ lp_tg_msg в static/i18n/<lang>.json)
      var text = window.I18n
        ? I18n.t('lp_tg_msg', { name: name })
        : 'Здравствуйте! Хочу 3 бесплатных дня в UniGo Prep. Трек: ' + name + '.';
      tgLink.href = 'https://t.me/' + TG_USER + '?text=' + encodeURIComponent(text);
    }
  }
  document.querySelectorAll('.lp-track').forEach(function (btn) {
    btn.addEventListener('click', function () { setTrack(btn.getAttribute('data-track')); });
  });
  setTrack(selectedTrack);
  if (window.I18n) I18n.onChange(function () { setTrack(selectedTrack); });

  /* ---------- 5. Модалка заявки ---------- */
  var modal = document.getElementById('lpApply');
  var lastFocus = null;

  function openModal() {
    if (!modal) return;
    lastFocus = document.activeElement;
    modal.hidden = false;
    if (window.QBTrack) QBTrack('apply_open');
    document.body.classList.add('qb-no-scroll');
    var first = modal.querySelector('.lp-track.is-active');
    if (first) first.focus();
  }
  function closeModal() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove('qb-no-scroll');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.querySelectorAll('[data-open-apply]').forEach(function (btn) {
    btn.addEventListener('click', openModal);
  });
  document.querySelectorAll('[data-close-apply]').forEach(function (btn) {
    btn.addEventListener('click', closeModal);
  });
  if (modal) {
    modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeModal(); });

  /* ---------- 5b. Форма заявки: POST /api/lead/ ---------- */
  var form = document.getElementById('lpLeadForm');
  if (form) {
    var nameInput = document.getElementById('lpLeadName');
    var phoneInput = document.getElementById('lpLeadPhone');
    var submitBtn = document.getElementById('lpLeadSubmit');
    var status = document.getElementById('lpLeadStatus');

    function say(key, ok) {
      status.hidden = false;
      status.className = 'lp-form__status ' + (ok ? 'is-ok' : 'is-err');
      status.textContent = window.I18n ? I18n.t(key) : key;
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = nameInput.value.trim(), phone = phoneInput.value.trim();
      nameInput.setAttribute('aria-invalid', name ? 'false' : 'true');
      phoneInput.setAttribute('aria-invalid', phone.replace(/\D/g, '').length >= 9 ? 'false' : 'true');
      if (!name || phone.replace(/\D/g, '').length < 9) { say('lp_173', false); return; }
      var csrf = form.querySelector('[name=csrfmiddlewaretoken]');
      submitBtn.disabled = true;
      fetch(form.getAttribute('data-url'), {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf ? csrf.value : '' },
        body: JSON.stringify({
          name: name, phone: phone, track: selectedTrack,
          website: (document.getElementById('lpLeadWebsite') || {}).value || '',
          token: (document.getElementById('lpLeadToken') || {}).value || ''
        })
      }).then(function (r) {
        if (r.status === 429) { say('lp_176', false); return; }
        if (r.status === 400) { say('lp_173', false); return; }
        if (!r.ok) throw new Error('lead ' + r.status);
        form.reset();
        say('lp_174', true);
        if (window.QBTrack) QBTrack('lead_success', { track: selectedTrack });
      }).catch(function () {
        say('lp_175', false);
      }).then(function () { submitBtn.disabled = false; });
    });
    [nameInput, phoneInput].forEach(function (el) {
      el.addEventListener('input', function () { el.setAttribute('aria-invalid', 'false'); });
    });
    /* при повторном открытии убираем старое сообщение */
    document.querySelectorAll('[data-open-apply]').forEach(function (btn) {
      btn.addEventListener('click', function () { status.hidden = true; });
    });
  }

  /* ---------- 6. Sticky CTA: после hero, прячется у блока цены ---------- */
  var sticky = document.getElementById('lpSticky');
  var hero = document.querySelector('.lp-hero');
  var price = document.getElementById('lpPrice');
  var ticking = false;

  function updateSticky() {
    ticking = false;
    if (!sticky || !hero) return;
    var heroBottom = hero.getBoundingClientRect().bottom;
    var priceRect = price ? price.getBoundingClientRect() : null;
    var nearPrice = priceRect && priceRect.top < window.innerHeight && priceRect.bottom > 0;
    var on = heroBottom < 0 && !nearPrice;
    sticky.classList.toggle('is-on', on);
    sticky.setAttribute('aria-hidden', on ? 'false' : 'true');
    var btn = sticky.querySelector('button');
    if (btn) btn.tabIndex = on ? 0 : -1;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(updateSticky); }
  }, { passive: true });
  window.addEventListener('resize', updateSticky);
  updateSticky();
})();
