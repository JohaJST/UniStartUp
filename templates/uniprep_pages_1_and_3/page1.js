/**
 * UniPrep — Page 1 Controller (page1.js)
 * Security features:
 * - Strict IIFE scope isolation (no global pollution)
 * - Frozen i18n dictionary (Object.freeze) against prototype/state tampering
 * - Safe textContent manipulation only (Zero innerHTML XSS vectors)
 * - Whitelisted internal URL navigation validator
 */
(function () {
  'use strict';

  // 1. Immutable i18n Dictionary
  const I18N = Object.freeze({
    uz: Object.freeze({
      metric_uni: 'Universitet',
      metric_prep: 'Eksklyuziv Prep (Turin / West)',
      step_subtitle: "Boshlang'ich yo'nalishni tanlang",
      hero_title_1: 'Sizga qaysi biri',
      hero_title_2: 'kerak?',
      hero_desc:
        "Kelajakdagi kasbingiz bo'yicha yo'nalishlar statistikasini tahlil qiling yoki to'g'ridan-to'g'ri maqsadli universitetingiz va kirish imtihonlari (TIL / Sample Try) bilan tanishing.",
      dir_tag: 'SOHA VA KARYERA',
      dir_title: "Yo'nalish",
      dir_desc:
        "Sohalar bo'yicha ishga kirish foizi (58% gacha), bitiruvchilar yutuqlari (achievement) va ushbu yo'nalish mavjud bo'lgan universitetlar ro'yxati.",
      prev_dir_col1: "Yo'nalishlar",
      prev_dir_col2: 'Univer / Ishga kirish',
      dir_cta: "Yo'nalishni tanlash",
      uni_tag: 'OLIYGOH VA IMTIHON',
      uni_title: 'Universitet',
      uni_desc:
        'Turin, INHA, TATU, Westminster kabi TOP oliygohlar, Foundation/Bachelor tizimi, kerakli fanlar (roadmap) va TIL imtihon formati.',
      prev_uni_col1: 'TOP Universitetlar',
      prev_uni_col2: 'Trek & Tayyorlov',
      uni_cta: 'Universitetni tanlash',
      quick_jump: "Page 3 holatlarini tezkor ochish:",
      loading: "Page 3 yuklanmoqda..."
    }),
    ru: Object.freeze({
      metric_uni: 'Университетов',
      metric_prep: 'Эксклюзив Prep (Turin / West)',
      step_subtitle: 'Выберите точку старта обучения',
      hero_title_1: 'Что вам нужно',
      hero_title_2: 'для старта?',
      hero_desc:
        'Анализируйте статистику трудоустройства и достижения по направлениям или сразу переходите к целевому университету, трекам и формату экзамена TIL.',
      dir_tag: 'СФЕРА И КАРЬЕРА',
      dir_title: 'Направление (Yoʻnalish)',
      dir_desc:
        'Процент трудоустройства выпускников (до 58%), реальные достижения студентов (achievement) и список вузов, где преподается специальность.',
      prev_dir_col1: 'Направления',
      prev_dir_col2: 'Вузы / Трудоустройство',
      dir_cta: 'Выбрать направление',
      uni_tag: 'ВУЗЫ И ЭКЗАМЕНЫ',
      uni_title: 'Университет (Universitet)',
      uni_desc:
        'Детальный разбор Turin, INHA, TATU, Westminster: система Foundation + Bachelor, цепочки предметов (roadmap) и пробные тесты Sample Try.',
      prev_uni_col1: 'ТОП Университеты',
      prev_uni_col2: 'Трек и Подготовка',
      uni_cta: 'Выбрать университет',
      quick_jump: 'Быстрый переход к состояниям Page 3:',
      loading: 'Переход на Page 3...'
    }),
    en: Object.freeze({
      metric_uni: 'Universities',
      metric_prep: 'Exclusive Prep (Turin / West)',
      step_subtitle: 'Select your starting point',
      hero_title_1: 'Which path do you',
      hero_title_2: 'need today?',
      hero_desc:
        'Explore employment statistics and student achievements by career direction, or dive straight into your target university, degree tracks, and TIL exam format.',
      dir_tag: 'CAREER & FIELD',
      dir_title: 'Direction (Yoʻnalish)',
      dir_desc:
        'Graduate employment rates (up to 58%), student achievements, and the complete list of universities offering each major.',
      prev_dir_col1: 'Directions',
      prev_dir_col2: 'Unis / Employment',
      dir_cta: 'Explore by Direction',
      uni_tag: 'CAMPUS & EXAMS',
      uni_title: 'University (Universitet)',
      uni_desc:
        'In-depth profiles for Turin, INHA, TATU, Westminster: Foundation + Bachelor structure, subject roadmaps, and Sample Try tests.',
      prev_uni_col1: 'TOP Universities',
      prev_uni_col2: 'Track & Prep',
      uni_cta: 'Explore by University',
      quick_jump: 'Quick-jump to Page 3 states:',
      loading: 'Loading Page 3...'
    })
  });

  let currentLang = 'uz';

  // 2. Security Helper: Validate internal target URL before navigation
  function isSafeInternalTarget(url) {
    if (typeof url !== 'string') return false;
    const trimmed = url.trim();
    return /^page3\.html(\?[a-zA-Z0-9_=&-]+)?$/.test(trimmed);
  }

  // 3. Language Switching Logic (Safe textContent updates)
  function applyLanguage(lang) {
    if (!Object.prototype.hasOwnProperty.call(I18N, lang)) return;
    currentLang = lang;
    const dict = I18N[lang];
    document.documentElement.setAttribute('lang', lang);

    const nodes = document.querySelectorAll('[data-i18n]');
    nodes.forEach((node) => {
      const key = node.getAttribute('data-i18n');
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        node.textContent = dict[key];
      }
    });

    const langButtons = document.querySelectorAll('.lang-btn');
    langButtons.forEach((btn) => {
      const isMatch = btn.getAttribute('data-lang') === lang;
      btn.classList.toggle('active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });
  }

  // 4. 3D Tilt & Radial Spotlight Effect on Choice Cards
  function initCardInteractions() {
    const cards = document.querySelectorAll('.choice-card');

    cards.forEach((card) => {
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        // Update CSS custom properties for radial spotlight
        card.style.setProperty('--mouse-x', `${x}px`);
        card.style.setProperty('--mouse-y', `${y}px`);

        // Compute subtle 3D tilt angle (max 4.5 deg)
        const centerX = rect.width / 2;
        const centerY = rect.height / 2;
        const rotateX = ((y - centerY) / centerY) * -4.5;
        const rotateY = ((x - centerX) / centerX) * 4.5;

        card.style.transform = `translateY(-6px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg)`;
      });

      card.addEventListener('mouseleave', () => {
        card.style.transform = '';
      });

      // Click & Keyboard activation
      const triggerNavigation = () => {
        const targetUrl = card.getAttribute('data-target');
        navigateSafely(targetUrl);
      };

      card.addEventListener('click', triggerNavigation);
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          triggerNavigation();
        }
      });
    });
  }

  // 5. Smooth Animated Curtain Transition
  function navigateSafely(targetUrl) {
    if (!isSafeInternalTarget(targetUrl)) {
      console.warn('Blocked potentially unsafe navigation target:', targetUrl);
      return;
    }

    const curtain = document.getElementById('page-transition');
    const transitionText = document.getElementById('transition-text');
    if (transitionText && I18N[currentLang]) {
      transitionText.textContent = I18N[currentLang].loading;
    }
    if (curtain) {
      curtain.classList.add('active');
    }

    setTimeout(() => {
      window.location.href = targetUrl;
    }, 320);
  }

  // 6. Interactive Ambient Particle Network Canvas
  function initAmbientCanvas() {
    const canvas = document.getElementById('ambient-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const particleCount = Math.min(42, Math.floor((width * height) / 28000));
    const particles = Array.from({ length: particleCount }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.45,
      vy: (Math.random() - 0.5) * 0.45,
      radius: Math.random() * 1.8 + 0.8
    }));

    window.addEventListener('resize', () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    });

    function renderFrame() {
      ctx.clearRect(0, 0, width, height);

      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;

        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(129, 140, 248, 0.55)';
        ctx.fill();

        for (let j = i + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dx = p.x - p2.x;
          const dy = p.y - p2.y;
          const dist = Math.hypot(dx, dy);

          if (dist < 135) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = `rgba(56, 189, 248, ${(1 - dist / 135) * 0.18})`;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
      }
      requestAnimationFrame(renderFrame);
    }

    renderFrame();
  }

  // 7. Global Keyboard Shortcuts (1 -> Direction, 2 -> University)
  function initKeyboardShortcuts() {
    window.addEventListener('keydown', (e) => {
      if (e.target && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
      if (e.key === '1') {
        navigateSafely('page3.html?mode=direction&id=muhandislik');
      } else if (e.key === '2') {
        navigateSafely('page3.html?mode=university&id=turin');
      }
    });
  }

  // Initialize on DOMContentLoaded
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const lang = btn.getAttribute('data-lang');
        if (lang) applyLanguage(lang);
      });
    });

    initCardInteractions();
    initAmbientCanvas();
    initKeyboardShortcuts();
  });
})();
