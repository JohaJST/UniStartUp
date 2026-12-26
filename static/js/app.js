/* ==========================================================================
   Общие функции страниц: экранирование, обёртки i18n, ключи localStorage, тосты, анимации.
   Данные (направления, вузы, программы, предметы, экзамен) приходят с сервера, не из JS.
   ========================================================================== */

'use strict';

// 1. Security Sanitizer (XSS Protection)
function escapeHTML(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// 2. Тексты интерфейса (UZ / RU / EN) живут в static/i18n/<lang>.json,
//    движок — static/js/i18n.js (window.I18n). Ниже только тонкие обёртки
//    getLang / setLang / t / applyTranslations для скриптов страниц.

// 3. Unified LocalStorage Keys (All Pages + Prep Lead Form)
const STORAGE_KEYS = {
  MAT_LANG: 'qabul_mat_lang',
  STEPS: 'qabul_completed_steps_v1',
  LEAD_SAVED: 'qabul_last_lead'
};

function getLang() {
  return window.I18n ? I18n.getLang() : 'uz';
}

function setLang(lang) {
  return window.I18n ? I18n.setLang(lang) : Promise.resolve(lang);
}

function t(key, params) {
  return window.I18n ? I18n.t(key, params) : key;
}

function applyTranslations(scope) {
  if (window.I18n) I18n.apply(scope || document);
}

// «1+3 yil» / «1+3 года» / «4 years»: foundation + bachelor
function yearsLabel(foundation, bachelor) {
  return foundation
    ? t('common_years_fb', { f: foundation, b: bachelor, n: bachelor })
    : t('common_years', { n: bachelor });
}

// 5. Modal & Toast Helpers (Prep Course & Global Use)
function showToast(message) {
  const toast = document.getElementById('toastBox');
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 4000);
}

// 6. Common Animations (Sticky Navbar/Subbar, Progress Bars, Smart Count-up)
function initAnimations() {
  const navbar = document.querySelector('.navbar, .navbar-dark');
  const stickySub = document.querySelector('.sticky-subbar');

  window.addEventListener('scroll', () => {
    if (navbar) navbar.classList.toggle('scrolled', window.scrollY > 14);
    if (stickySub) stickySub.classList.toggle('visible', window.scrollY > 340);
  }, { passive: true });

  // Animate progress bars (Pages 2a, 6)
  setTimeout(() => {
    document.querySelectorAll('.progress-fill[data-width]').forEach(bar => {
      bar.style.width = bar.getAttribute('data-width') + '%';
    });
  }, 120);

  // Count-up numbers preserving original decimal places (e.g. 4.9 -> 1 dec, 2.75 -> 2 dec)
  document.querySelectorAll('[data-count]').forEach(el => {
    const raw = el.getAttribute('data-count');
    const target = parseFloat(raw);
    if (isNaN(target)) return;
    const suffix = el.getAttribute('data-suffix') || '';
    const decimals = raw.includes('.') ? raw.split('.')[1].length : 0;
    const duration = 950;
    const start = performance.now();

    function tick(now) {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = target * eased;
      el.textContent = (decimals > 0 ? val.toFixed(decimals) : Math.round(val)) + suffix;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
}

// 7. Bootstrap on DOMContentLoaded
// Переключатель языка обслуживает static/js/i18n.js (один обработчик на всю страницу)
document.addEventListener('DOMContentLoaded', () => {
  initAnimations();
});
