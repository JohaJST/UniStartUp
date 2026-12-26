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

  /* ---------- 2b. Макет экрана sample test: масштаб 1536×1024 под ширину блока + живые варианты ответа ---------- */
  var mock = document.getElementById('lpMock');
  var mockScreen = mock && mock.querySelector('.lp-mock__screen');
  function fitMock() {
    if (!mock || !mockScreen) return;
    var w = mock.clientWidth;
    if (!w) return;
    if (window.innerWidth >= 900) {
      mockScreen.style.zoom = String(w / 1536);
    } else {
      mockScreen.style.zoom = '';   /* на телефоне работает мобильная раскладка из unigo-screens.css, как на настоящей странице */
    }
  }
  if (mock) {
    window.addEventListener('resize', fitMock);
    if (window.ResizeObserver) new ResizeObserver(fitMock).observe(mock);
  }

  /* ---------- 2c. Живой макет: те же вопросы из БД и та же отрисовка (SampleExam.body), что у exam-format.html ---------- */
  var demoReady = null;          /* функция-обработчик «пользователь потрогал макет» (останавливает автотур) */
  function initDemo() {
    var X = window.SampleExam;
    if (!mock || !mock.hasAttribute('data-demo') || !X) return;
    var $ = function (id) { return document.getElementById(id); };
    var t = function (k, p) { return window.I18n ? I18n.t(k, p) : k; };
    var esc = function (v) { return String(v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var LET = function (i) { return '(' + 'abcde'[i] + ')'; };

    X.load().then(function (d) {
      var Q = d.list, N = Q.length;
      if (!N) return;
      /* Эти тексты дальше ставит draw(): статичные data-i18n с аргументами макета больше не нужны */
      ['lpDemoTitle', 'lpDemoOf', 'lpDemoFlagText', 'lpDemoDoneText', 'lpSolveQ'].forEach(function (id) { var el = $(id); if (el) el.removeAttribute('data-i18n'); });
      /* Стартуем с вопроса с рисунком, если он есть (самый наглядный), остальное — как на настоящей странице */
      var startAt = Math.max(0, Q.findIndex(function (q) { return !!q.image; }));
      var st = { answers: Array(N).fill(null), flags: [], current: startAt };
      var flagged = function (i) { return st.flags.indexOf(i) !== -1; };
      var answered = function () { return st.answers.filter(function (a) { return a !== null; }).length; };

      function draw() {
        var c = st.current;
        $('lpDemoTitle').textContent = t('ex_question', { n: c + 1 });
        $('lpDemoOf').textContent = t('ex_q_of', { n: c + 1, total: N });
        $('lpDemoProg').style.width = Math.max(100 * (c + 1) / N, 21) + '%';
        $('lpDemoBody').innerHTML = X.body(Q[c], st.answers[c], LET);
        $('lpDemoBody').querySelectorAll('.xopt').forEach(function (b) {
          b.type = 'button';
          b.onclick = function () { var i = +b.dataset.i; st.answers[c] = st.answers[c] === i ? null : i; touched(); draw(); };
        });
        var first = Math.floor(c / 15) * 15, grid = $('lpDemoGrid');
        grid.innerHTML = '';
        Q.slice(first, first + 15).forEach(function (_, k) {
          var i = first + k, b = document.createElement('button');
          b.type = 'button';
          b.textContent = i + 1;
          b.className = [st.answers[i] !== null ? 'done' : '', i === c ? 'cur' : '', flagged(i) ? 'flag' : ''].join(' ').trim();
          b.setAttribute('aria-label', t('ex_question', { n: i + 1 }));
          if (i === c) b.setAttribute('aria-current', 'true');
          b.onclick = function () { touched(); go(i); };
          grid.appendChild(b);
        });
        var f = flagged(c);
        $('lpDemoFlagText').textContent = t(f ? 'ex_flag_on' : 'ex_flag');
        ['lpDemoFlag', 'lpDemoFlag2'].forEach(function (id) { $(id).classList.toggle('flagged', f); $(id).setAttribute('aria-pressed', f ? 'true' : 'false'); });
        $('lpDemoPrev').disabled = c === 0;
        $('lpDemoNext').disabled = c === N - 1;
        drawSolution();
      }
      function go(i) { st.current = Math.max(0, Math.min(N - 1, i)); draw(); }
      function toggleFlag() { var i = st.current; st.flags = flagged(i) ? st.flags.filter(function (x) { return x !== i; }) : st.flags.concat(i); touched(); draw(); }
      $('lpDemoFlag').onclick = $('lpDemoFlag2').onclick = toggleFlag;
      $('lpDemoPrev').onclick = function () { touched(); go(st.current - 1); };
      $('lpDemoNext').onclick = function () { touched(); go(st.current + 1); };

      /* Submit в макете: не считаем баллы, а ведём на настоящий sample test */
      var done = $('lpDemoDone');
      $('lpDemoFinish').onclick = function () {
        touched();
        $('lpDemoDoneText').textContent = t('lp3_mx_done_d', { n: answered(), total: N });
        done.hidden = false;
        var link = done.querySelector('a'); if (link) link.focus();
      };
      $('lpDemoBack').onclick = function () { done.hidden = true; $('lpDemoFinish').focus(); };

      /* Вкладка «Решения и объяснения»: настоящий разбор того же вопроса (шаги и «почему не») */
      function drawSolution() {
        var box = $('lpSolve'); if (!box) return;
        var q = Q[st.current], ok = q.correct;
        var tag = $('lpSolveQ'); if (tag) { tag.removeAttribute('data-i18n'); tag.textContent = t('ex_question', { n: st.current + 1 }); }
        var html = '';
        if (ok != null) {
          html += '<div class="lp-result lp-result--ok"><b><svg class="lp-i" aria-hidden="true"><use href="#i-circle-check"/></svg>' +
            esc(t('lp3_sol_ok')) + ' ' + LET(ok) + ' ' + X.rich(q.options[ok]) + '</b></div>';
        }
        if (q.steps && q.steps.length) {
          html += '<ol class="lp-steps">' + q.steps.map(function (s) {
            return '<li>' + X.rich(s.text) + (s.math ? '<div class="lp-steps__math">' + X.tex(s.math, true) + '</div>' : '') + '</li>';
          }).join('') + '</ol>';
        }
        var wi = (q.why || []).findIndex(function (w) { return !!w; });
        if (wi !== -1) {
          html += '<div class="lp-result lp-result--bad"><b>' + esc(t('lp3_sol_why', { opt: LET(wi) })) + '</b> ' + X.rich(q.why[wi]) + '</div>';
        }
        box.innerHTML = html;
      }

      draw();
      if (window.I18n) I18n.onChange(draw);
      mock.classList.add('is-live');
    }).catch(function () { /* нет данных — остаётся статичный макет из разметки */ });

    function touched() {
      var hint = $('lpDemoHint'); if (hint) hint.classList.add('is-gone');
      if (demoReady) demoReady();
    }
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
    fitMock();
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
  demoReady = function () { autoplay = false; if (bar) bar.style.width = '0'; };
  initDemo();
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
        : 'Здравствуйте! Хочу получить доступ к UniGo Prep. Трек: ' + name + '.';
      tgLink.href = 'https://t.me/' + TG_USER + '?text=' + encodeURIComponent(text);
    }
  }
  document.querySelectorAll('.lp-track').forEach(function (btn) {
    btn.addEventListener('click', function () { setTrack(btn.getAttribute('data-track')); });
  });
  /* Кнопка «Выбрать этот трек» в карточке вуза: сначала выбираем трек, потом (ниже) открывается модалка */
  document.querySelectorAll('[data-pick-track]').forEach(function (btn) {
    btn.addEventListener('click', function () { setTrack(btn.getAttribute('data-pick-track')); });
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

    /* Маска телефона: «+998 » стереть нельзя, дальше только ASCII-цифры, формат +998 99 777 33 44 */
    var PHONE_PREFIX = '+998 ';
    var PHONE_RE = /^\+998 [0-9]{2} [0-9]{3} [0-9]{2} [0-9]{2}$/;
    function phoneDigits(raw, cap) {
      var d = String(raw).replace(/^\s*\+998/, '').replace(/[^0-9]/g, '');   /* свой префикс и всё, кроме ASCII-цифр, убираем */
      if (d.length > 9 && d.indexOf('998') === 0) d = d.slice(3);              /* вставка «998901234567» или «+998 90 …» */
      return cap === false ? d : d.slice(0, 9);
    }
    function phoneFormat(d) {
      var parts = [d.slice(0, 2), d.slice(2, 5), d.slice(5, 7), d.slice(7, 9)].filter(Boolean);
      return PHONE_PREFIX + parts.join(' ');
    }
    function applyPhoneMask() {
      var el = phoneInput, v = el.value;
      var caret = el.selectionStart == null ? v.length : el.selectionStart;
      var n = Math.min(phoneDigits(v.slice(0, caret), false).length, 9);   /* сколько цифр было слева от каретки */
      var d = phoneDigits(v), out = phoneFormat(d);
      var pos = PHONE_PREFIX.length;
      for (var i = PHONE_PREFIX.length, seen = 0; seen < Math.min(n, d.length) && i < out.length; i++) {
        if (out[i] !== ' ') { seen++; pos = i + 1; }
      }
      if (el.value !== out) el.value = out;
      if (document.activeElement === el) { try { el.setSelectionRange(pos, pos); } catch (e) {} }
    }
    phoneInput.value = PHONE_PREFIX;
    phoneInput.addEventListener('beforeinput', function (e) {
      if (e.inputType && e.inputType.indexOf('insert') === 0 && e.data && /[^0-9]/.test(e.data) && e.inputType === 'insertText') e.preventDefault();
    });
    ['input', 'change', 'blur'].forEach(function (ev) { phoneInput.addEventListener(ev, applyPhoneMask); });
    phoneInput.addEventListener('focus', function () { applyPhoneMask(); });
    /* каретка не заходит в «+998 » */
    function guardCaret() {
      var p = PHONE_PREFIX.length;
      if (phoneInput.selectionStart < p && phoneInput.selectionEnd < p) phoneInput.setSelectionRange(p, p);
      else if (phoneInput.selectionStart < p) phoneInput.setSelectionRange(p, phoneInput.selectionEnd);
    }
    ['click', 'keyup', 'select'].forEach(function (ev) { phoneInput.addEventListener(ev, guardCaret); });
    phoneInput.addEventListener('keydown', function (e) {
      if ((e.key === 'Backspace' && phoneInput.selectionStart <= PHONE_PREFIX.length && phoneInput.selectionEnd <= PHONE_PREFIX.length) ||
          (e.key === 'Delete' && phoneInput.selectionStart < PHONE_PREFIX.length)) e.preventDefault();
    });

    function say(key, ok) {
      status.hidden = false;
      status.className = 'lp-form__status ' + (ok ? 'is-ok' : 'is-err');
      status.textContent = window.I18n ? I18n.t(key) : key;
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      applyPhoneMask();
      var name = nameInput.value.trim(), phone = phoneInput.value;
      var phoneOk = PHONE_RE.test(phone);
      nameInput.setAttribute('aria-invalid', name ? 'false' : 'true');
      phoneInput.setAttribute('aria-invalid', phoneOk ? 'false' : 'true');
      if (!name || !phoneOk) { say('lp_173', false); return; }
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
        phoneInput.value = PHONE_PREFIX;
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
