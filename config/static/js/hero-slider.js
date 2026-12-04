/**
 * Slider del hero — autoplay configurable, pausa manual, flechas reales
 * y fundido de los anillos ASCII fuera del primer slide.
 *
 * Configuración desde Wagtail (la setea el template):
 *   <section class="hero" data-hero-slider data-autoplay="10">   0 = sin autoplay
 *
 * SIN GSAP a propósito: corre al cargar, no queremos 40KB por un temporizador.
 * Sin JS: el CSS muestra el primer slide y el autoplay no existe.
 */
(function () {
  'use strict';

  function boot() {
    const root = document.querySelector('[data-hero-slider]');
    if (!root) return;

    const slides = Array.prototype.slice.call(root.querySelectorAll('.hero-slide'));
    if (slides.length < 2) return;

    const canvas = root.querySelector('.hero-ascii-canvas');
    const bar = root.querySelector('[data-hero-progress]');
    const pauseButtons = Array.prototype.slice.call(root.querySelectorAll('[data-hero-pause]'));
    const seconds = parseInt(root.dataset.autoplay || '10', 10);
    const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const canAutoplay = seconds > 0 && !reduce;

    let index = 0;
    let rafId = 0;
    let startedAt = 0;
    let paused = false;
    let userPaused = false;

    root.classList.add('is-slider');

    function setPauseUi() {
      pauseButtons.forEach(function (btn) {
        btn.hidden = !canAutoplay;
        btn.setAttribute('aria-label', userPaused ? 'Reanudar el carrusel' : 'Pausar el carrusel');
        btn.textContent = userPaused ? '▶' : '❚❚';
      });
    }

    function paint(next) {
      index = (next + slides.length) % slides.length;
      slides.forEach(function (slide, i) {
        slide.classList.toggle('is-active', i === index);
      });
      if (canvas) {
        canvas.style.opacity = index === 0 ? '0.85' : '0';
      }
      if (window.ritHeroAscii) {
        if (index === 0) { window.ritHeroAscii.start(); } else { window.ritHeroAscii.stop(); }
      }
      if (bar) { bar.style.transform = 'scaleX(0)'; }
      restartTimer();
    }

    function tick(now) {
      if (!canAutoplay || paused) return;
      const progress = Math.min(1, (now - startedAt) / (seconds * 1000));
      if (bar) { bar.style.transform = 'scaleX(' + progress + ')'; }
      if (progress >= 1) { paint(index + 1); return; }
      rafId = window.requestAnimationFrame(tick);
    }

    function stopTimer() {
      if (rafId) { window.cancelAnimationFrame(rafId); rafId = 0; }
    }

    function restartTimer() {
      stopTimer();
      if (!canAutoplay || paused) return;
      startedAt = performance.now();
      rafId = window.requestAnimationFrame(tick);
    }

    function pause(manual) {
      paused = true;
      if (manual) userPaused = true;
      stopTimer();
      setPauseUi();
    }

    function resume() {
      if (userPaused) return;
      paused = false;
      restartTimer();
      setPauseUi();
    }

    function togglePause() {
      if (!canAutoplay) return;
      if (userPaused) { userPaused = false; paused = false; restartTimer(); }
      else { pause(true); }
      setPauseUi();
    }

    // Delegación única: un solo listener evita el doble avance por clic.
    root.addEventListener('click', function (event) {
      if (event.target.closest('[data-hero-pause]')) { togglePause(); return; }
      if (event.target.closest('[data-hero-next]')) { paint(index + 1); return; }
      if (event.target.closest('[data-hero-prev]')) { paint(index - 1); }
    });

    // Pausa temporal al pasar el mouse o al enfocar; la manual manda.
    root.addEventListener('mouseenter', function () { pause(false); });
    root.addEventListener('mouseleave', resume);
    root.addEventListener('focusin', function () { pause(false); });
    root.addEventListener('focusout', resume);

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { pause(false); } else { resume(); }
    });

    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) { resume(); } else { pause(false); }
        });
      });
      observer.observe(root);
    }

    setPauseUi();
    paint(0);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
