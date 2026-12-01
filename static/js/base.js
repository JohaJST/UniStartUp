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
})();