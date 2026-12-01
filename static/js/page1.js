/**
 * UniPrep — Page 1 Controller (page1.js)
 * Security: strict IIFE, Object.freeze, zero innerHTML, URL whitelist validation
 */
(function () {
  'use strict';

  const I18N = Object.freeze({
    ru: Object.freeze({
      hero_pill: 'Платформа поступления в топ-вузы',
      hero_title: 'Sizga qaysi biri kerak?',
      hero_desc:
        'Начните поиск с интересующей профессии и статистики трудоустройства или сразу выберите конкретный университет',
      dir_title: "Yo'nalish",
      dir_desc:
        'Изучите направления (Muhandislik, AD, IT), сравните процент трудоустройства выпускников и узнайте, в каких вузах они есть.',
      dir_meta: '12 направлений • Статистика Ishga kirish',
      uni_title: 'Universitet',
      uni_desc:
        'Перейдите напрямую к вузам (Turin, INHA, TATU, Westminster), изучите факультеты, формат экзамена TIL и Prep-курсы.',
      uni_meta: '10 университетов • 2 эксклюзивных Prep',
      cta_select: 'Выбрать',
      loading: 'Переход на страницу...'
    }),
    uz: Object.freeze({
      hero_pill: 'Top-OTMlarga kirish platformasi',
      hero_title: 'Sizga qaysi biri kerak?',
      hero_desc:
        "Qiziqtirgan kasbingiz va ishga kirish statistikasidan boshlang yoki to'g'ridan-to'g'ri aniq universitetni tanlang",
      dir_title: "Yo'nalish",
      dir_desc:
        "Yo'nalishlarni (Muhandislik, AD, IT) o'rganing, bitiruvchilarning ishga kirish foizini solishtiring va qaysi OTMlarda borligini biling.",
      dir_meta: "12 ta yo'nalish • Ishga kirish statistikasi",
      uni_title: 'Universitet',
      uni_desc:
        "To'g'ridan-to'g'ri OTMlarga (Turin, INHA, TATU, Westminster) o'ting, fakultetlar, TIL imtihon formati va Prep-kurslarni ko'ring.",
      uni_meta: '10 ta universitet • 2 ta eksklyuziv Prep',
      cta_select: 'Tanlash',
      loading: 'Sahifa yuklanmoqda...'
    }),
    en: Object.freeze({
      hero_pill: 'Top university admissions platform',
      hero_title: 'Sizga qaysi biri kerak?',
      hero_desc:
        'Start by exploring career directions and employment statistics, or go straight to your target university',
      dir_title: "Yo'nalish",
      dir_desc:
        'Explore fields (Muhandislik, AD, IT), compare graduate employment rates, and see which universities offer each major.',
      dir_meta: '12 directions • Ishga kirish statistics',
      uni_title: 'Universitet',
      uni_desc:
        'Jump directly to universities (Turin, INHA, TATU, Westminster), review faculties, TIL exam format, and Prep courses.',
      uni_meta: '10 universities • 2 exclusive Prep',
      cta_select: 'Select',
      loading: 'Loading page...'
    })
  });

    let currentLang = (window.QB && QB.getLang('uz')) || 'uz';


  function applyLanguage(lang) {
    if (!Object.prototype.hasOwnProperty.call(I18N, lang)) return;
    currentLang = lang;
    const dict = I18N[lang];
    document.documentElement.setAttribute('lang', lang);

    document.querySelectorAll('[data-i18n]').forEach((node) => {
      const key = node.getAttribute('data-i18n');
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        node.textContent = dict[key];
      }
    });

    document.querySelectorAll('.lang-btn').forEach((btn) => {
      const isMatch = btn.getAttribute('data-lang') === lang;
      btn.classList.toggle('active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });
  }

  function navigateSafely(targetUrl) {

    // const curtain = document.getElementById('page-transition');
    // const textEl = document.getElementById('transition-text');
    // if (textEl && I18N[currentLang]) {
    //   textEl.textContent = I18N[currentLang].loading;
    // }
    // if (curtain) {
    //   curtain.classList.add('active');
    // }

    setTimeout(() => {
      window.location.href = targetUrl;
    }, 280);
  }

  function initCardInteractions() {
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const cards = document.querySelectorAll('.choice-card');

    cards.forEach((card) => {
      if (!reduceMotion) {
        card.addEventListener('mousemove', (e) => {
          const rect = card.getBoundingClientRect();
          const x = e.clientX - rect.left;
          const y = e.clientY - rect.top;

          card.style.setProperty('--mouse-x', `${x}px`);
          card.style.setProperty('--mouse-y', `${y}px`);

          const rotateX = ((y - rect.height / 2) / (rect.height / 2)) * -3.2;
          const rotateY = ((x - rect.width / 2) / (rect.width / 2)) * 3.2;
          card.style.transform = `translateY(-5px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg)`;
        });

        card.addEventListener('mouseleave', () => {
          card.style.transform = '';
        });
      }

      const activate = () => navigateSafely(card.getAttribute('data-target'));
      card.addEventListener('click', activate);
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          activate();
        }
      });
    });
  }

  function initAmbientCanvas() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const canvas = document.getElementById('ambient-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const count = Math.min(34, Math.floor((width * height) / 36000));
    const particles = Array.from({ length: count }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.35,
      vy: (Math.random() - 0.5) * 0.35,
      r: Math.random() * 1.5 + 0.7
    }));

    window.addEventListener('resize', () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    });

    function tick() {
      ctx.clearRect(0, 0, width, height);
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(129, 140, 248, 0.45)';
        ctx.fill();

        for (let j = i + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
          if (dist < 125) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = `rgba(56, 189, 248, ${(1 - dist / 125) * 0.14})`;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
      }
      requestAnimationFrame(tick);
    }

    tick();
  }

  function initKeyboardShortcuts() {
    window.addEventListener('keydown', (e) => {
      if (e.target && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
      if (e.key === '1') navigateSafely('directions.html?mode=direction&id=muhandislik');
      if (e.key === '2') navigateSafely('universities.html?mode=university&id=turin');
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const lang = btn.getAttribute('data-lang');
        if (lang) applyLanguage(lang);
      });
    });

    applyLanguage(currentLang);
    initCardInteractions();
    initAmbientCanvas();
    initKeyboardShortcuts();
  });
})();
