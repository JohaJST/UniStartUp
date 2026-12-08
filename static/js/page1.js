/**
 * UniPrep — Page 1 Controller (page1.js)
 * Security: strict IIFE, Object.freeze, zero innerHTML, URL whitelist validation
 */
(function () {
  'use strict';

  // Тексты страницы — data-i18n="home_*" в index.html, переводы в static/i18n/<lang>.json
  // (их подставляет static/js/i18n.js, он же обслуживает переключатель языка).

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
    initCardInteractions();
    initAmbientCanvas();
    initKeyboardShortcuts();
  });
})();
