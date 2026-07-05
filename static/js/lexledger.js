/* ============================================================
   LEX & LEDGER — Premium JS v3
   White-First · Parallax · 3D Cards · Smooth Everything
   ============================================================ */

(function () {
  'use strict';

  /* ── Theme — DEFAULT: light ────────────────────────────── */
  const getTheme = () =>
    localStorage.getItem('ll-theme') || 'light';

  const applyTheme = (theme) => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('ll-theme', theme);
    const btn = document.getElementById('theme-toggle');
    if (btn) btn.innerHTML = theme === 'light'
      ? '<i class="bi bi-moon-stars-fill"></i>'
      : '<i class="bi bi-sun"></i>';
  };

  const initTheme = () => {
    applyTheme(getTheme());
    const btn = document.getElementById('theme-toggle');
    if (btn) btn.addEventListener('click', () =>
      applyTheme(getTheme() === 'light' ? 'dark' : 'light'));
  };

  /* ── Reading Progress ──────────────────────────────────── */
  const initReadingProgress = () => {
    const bar = document.getElementById('reading-progress');
    if (!bar) return;
    const update = () => {
      const s = window.scrollY;
      const d = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = (d > 0 ? (s / d) * 100 : 0) + '%';
    };
    window.addEventListener('scroll', update, { passive: true });
  };

  /* ── Sticky Header ─────────────────────────────────────── */
  const initHeader = () => {
    const header = document.getElementById('header');
    if (!header) return;
    const onScroll = () => header.classList.toggle('scrolled', window.scrollY > 40);
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  };

  /* ── Mobile Nav ─────────────────────────────────────────── */
  const initMobileNav = () => {
    const toggle = document.querySelector('.mobile-nav-toggle');
    const nav    = document.getElementById('navmenu');
    if (!toggle || !nav) return;
    toggle.addEventListener('click', () => {
      nav.classList.toggle('mobile-open');
      toggle.classList.toggle('bi-list');
      toggle.classList.toggle('bi-x');
    });
    document.addEventListener('click', (e) => {
      if (!nav.contains(e.target) && !toggle.contains(e.target)) {
        nav.classList.remove('mobile-open');
        toggle.classList.add('bi-list');
        toggle.classList.remove('bi-x');
      }
    });
  };

  /* ── Scroll-to-Top ─────────────────────────────────────── */
  const initScrollTop = () => {
    const btn = document.getElementById('scroll-top');
    if (!btn) return;
    window.addEventListener('scroll', () => {
      btn.classList.toggle('visible', window.scrollY > 400);
    }, { passive: true });
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  };

  /* ── Intersection Observer Animations ──────────────────── */
  const initAnimations = () => {
    if (!window.IntersectionObserver) return;
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add('visible');
          obs.unobserve(e.target);
        }
      });
    }, { threshold: 0.07, rootMargin: '0px 0px -30px 0px' });
    document.querySelectorAll('[data-animate]').forEach(el => obs.observe(el));
  };

  /* ── Topic Filter Bar ──────────────────────────────────── */
  const initTopicFilter = () => {
    const chips = document.querySelectorAll('[data-filter-chip]');
    if (!chips.length) return;
    chips.forEach(chip => {
      chip.addEventListener('click', () => {
        const filter = chip.dataset.filterChip;
        chips.forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        const cards = document.querySelectorAll('[data-pillar]');
        cards.forEach(card => {
          const wrapper = card.closest('.article-card-wrapper');
          if (wrapper) {
            const show = filter === 'all' || card.dataset.pillar === filter;
            wrapper.style.opacity = show ? '' : '0';
            wrapper.style.display = show ? '' : 'none';
          }
        });
      });
    });
  };

  /* ── Newsletter Form ───────────────────────────────────── */
  const initNewsletterForms = () => {
    document.querySelectorAll('.ll-newsletter-form').forEach(form => {
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn  = form.querySelector('button[type="submit"]');
        const orig = btn.textContent;
        btn.textContent = 'Sending…';
        btn.disabled    = true;
        try {
          const resp = await fetch(form.action, {
            method: 'POST', body: new FormData(form),
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
          });
          const json = await resp.json();
          showToast(json.message || 'Check your inbox to confirm!', 'success');
          form.reset();
        } catch {
          showToast('Something went wrong — please try again.', 'error');
        } finally {
          btn.textContent = orig;
          btn.disabled    = false;
        }
      });
    });
  };

  /* ── Comment Form (AJAX) ─────────────────────────────────── */
  const initCommentForm = () => {
    const form = document.getElementById('comment-form');
    if (!form) return;
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        const resp = await fetch(form.action || window.location.href, {
          method: 'POST',
          body: new FormData(form),
          headers: { 'X-Requested-With': 'XMLHttpRequest' }
        });
        const json = await resp.json();
        showToast(json.message || 'Comment submitted!', json.ok ? 'success' : 'error');
        if (json.ok) form.reset();
      } catch {
        showToast('Something went wrong — please try again.', 'error');
      }
    });
  };

  /* ── Contact Form (AJAX) ────────────────────────────────── */
  const initContactForm = () => {
    document.querySelectorAll('form').forEach(form => {
      const btn = form.querySelector('button');
      if (!btn || !btn.textContent.includes('Send Message')) return;
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
          const resp = await fetch(form.action || window.location.href, {
            method: 'POST',
            body: new FormData(form),
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
          });
          const json = await resp.json();
          showToast(json.message || 'Message sent!', json.ok ? 'success' : 'error');
          if (json.ok) form.reset();
        } catch {
          showToast('Something went wrong — please try again.', 'error');
        }
      });
    });
  };

  /* ── Toast ─────────────────────────────────────────────── */
  const showToast = (msg, type = 'success') => {
    let c = document.getElementById('toast-container');
    if (!c) {
      c = document.createElement('div');
      c.id = 'toast-container';
      c.className = 'toast-container';
      document.body.appendChild(c);
    }
    const t = document.createElement('div');
    t.className = `toast ${type}`;
    t.innerHTML = `<i class="bi ${type === 'success' ? 'bi-check-circle success-icon' : 'bi-exclamation-circle error-icon'}"></i><span>${msg}</span>`;
    c.appendChild(t);
    setTimeout(() => {
      t.style.opacity   = '0';
      t.style.transform = 'translateX(100%)';
      t.style.transition = '0.28s ease';
      setTimeout(() => t.remove(), 300);
    }, 4000);
  };
  window.showToast = showToast;

  /* ── Smooth Anchor Scroll ──────────────────────────────── */
  const initSmoothScroll = () => {
    document.querySelectorAll('a[href^="#"]').forEach(a => {
      a.addEventListener('click', e => {
        const target = document.querySelector(a.getAttribute('href'));
        if (target) {
          e.preventDefault();
          const top = target.getBoundingClientRect().top + window.scrollY - 80;
          window.scrollTo({ top, behavior: 'smooth' });
        }
      });
    });
  };

  /* ── Back Button ─────────────────────────────────────────── */
  const initBackBtn = () => {
    const btn = document.getElementById('back-btn');
    if (btn) btn.addEventListener('click', () => history.back());
  };

  /* ── 3D Card Tilt — Article Cards ──────────────────────── */
  const initCardTilt = () => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (window.innerWidth < 768) return;

    const INTENSITY = 10;

    const applyTilt = (card) => {
      let glare = card.querySelector('.card-glare');
      if (!glare) {
        glare = document.createElement('div');
        glare.className = 'card-glare';
        glare.style.cssText = `
          position:absolute;inset:0;border-radius:inherit;
          pointer-events:none;z-index:4;opacity:0;
          background:radial-gradient(circle at 50% 50%, rgba(255,255,255,0.08) 0%, transparent 60%);
          transition:opacity 0.3s ease;
        `;
        card.style.position = 'relative';
        card.appendChild(glare);
      }

      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const cx   = rect.left + rect.width  / 2;
        const cy   = rect.top  + rect.height / 2;
        const dx   = (e.clientX - cx) / (rect.width  / 2);
        const dy   = (e.clientY - cy) / (rect.height / 2);
        const rx   = -dy * INTENSITY;
        const ry   =  dx * INTENSITY;

        card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-4px)`;
        glare.style.opacity  = '1';
        glare.style.background = `radial-gradient(circle at ${50 + dx*30}% ${50 + dy*30}%, rgba(255,255,255,0.07) 0%, transparent 60%)`;
      });

      card.addEventListener('mouseleave', () => {
        card.style.transform = '';
        glare.style.opacity  = '0';
      });
    };

    document.querySelectorAll('.article-card, .hero-featured-card').forEach(applyTilt);
  };

  /* ── 3D Topic Cards — Enhanced Tilt ──────────────────────── */
  const initTopicCardTilt = () => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (window.innerWidth < 768) return;

    document.querySelectorAll('.topic-card').forEach(card => {
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = (e.clientX - rect.left) / rect.width;
        const y = (e.clientY - rect.top)  / rect.height;
        const rotX = (0.5 - y) * 14;
        const rotY = (x - 0.5) * 14;
        card.style.transform = `perspective(800px) rotateX(${rotX}deg) rotateY(${rotY}deg) translateY(-8px) scale(1.02)`;
      });

      card.addEventListener('mouseleave', () => {
        card.style.transform = '';
        card.style.transition = 'transform 0.5s cubic-bezier(0.2,0,0,1)';
        setTimeout(() => card.style.transition = '', 500);
      });

      card.addEventListener('mouseenter', () => {
        card.style.transition = 'transform 0.15s ease, box-shadow 0.35s ease, border-color 0.35s ease';
      });
    });
  };

  /* ── Parallax — Hero gradients + featured image ─────────── */
  const initParallax = () => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (window.innerWidth < 768) return;

    const g1  = document.querySelector('.hero-gradient-1');
    const g2  = document.querySelector('.hero-gradient-2');
    const faImg = document.querySelector('.fa-img img, .fa-img .post-img-placeholder');

    const onScroll = () => {
      const sy = window.scrollY;
      if (g1) g1.style.transform = `translateY(${sy * 0.15}px)`;
      if (g2) g2.style.transform = `translateY(${sy * -0.1}px)`;
      if (faImg) faImg.style.transform = `translateY(${sy * 0.06}px)`;
    };

    window.addEventListener('scroll', onScroll, { passive: true });
  };

  /* ── Smooth counter animation for stats ────────────────── */
  const initCounters = () => {
    const counters = document.querySelectorAll('.hero-stat-val, .author-stat-val');
    if (!counters.length) return;

    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        const el   = e.target;
        const text = el.textContent.trim();
        const num  = parseInt(text.replace(/\D/g, ''));
        const suffix = text.replace(/[\d]/g, '');
        if (isNaN(num) || num === 0) return;

        let start = 0;
        const dur = 900;
        const step = (timestamp) => {
          if (!start) start = timestamp;
          const prog = Math.min((timestamp - start) / dur, 1);
          const ease = 1 - Math.pow(1 - prog, 3);
          el.textContent = Math.round(ease * num) + suffix;
          if (prog < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
        obs.unobserve(el);
      });
    }, { threshold: 0.6 });

    counters.forEach(c => obs.observe(c));
  };

  /* ── TOC Active tracking ─────────────────────────────────── */
  const initTOC = () => {
    const toc = document.querySelector('.toc-list');
    if (!toc) return;
    const items    = [...toc.querySelectorAll('li')];
    const headings = items.map(li => {
      const a = li.querySelector('a');
      return a ? document.querySelector(a.getAttribute('href')) : null;
    }).filter(Boolean);

    const progressLine = toc.querySelector('.toc-progress-line');

    const update = () => {
      let activeIdx = 0;
      headings.forEach((h, i) => {
        if (h.getBoundingClientRect().top <= 100) activeIdx = i;
      });
      items.forEach((li, i) => li.classList.toggle('active', i === activeIdx));

      if (progressLine && items.length) {
        const activeItem = items[activeIdx];
        const pct = ((activeIdx + 1) / items.length) * 100;
        progressLine.style.height = pct + '%';
      }
    };

    window.addEventListener('scroll', update, { passive: true });
    update();
  };

  /* ── Stagger card delay ─────────────────────────────────── */
  const initCardStagger = () => {
    document.querySelectorAll('.article-card-wrapper').forEach((wrapper, i) => {
      wrapper.style.transitionDelay = `${i * 0.04}s`;
    });
  };

  /* ── Hero hero card stagger ─────────────────────────────── */
  const initHeroEntrance = () => {
    const heroLeft  = document.querySelector('.hero-left');
    const heroRight = document.querySelector('.hero-right');
    if (heroLeft)  heroLeft.style.animation  = 'fade-up 0.8s 0.05s ease both';
    if (heroRight) heroRight.style.animation = 'fade-right 0.8s 0.2s ease both';
  };

  /* ── Init all ──────────────────────────────────────────── */
  document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initReadingProgress();
    initHeader();
    initMobileNav();
    initScrollTop();
    initAnimations();
    initTopicFilter();
    initNewsletterForms();
    initCommentForm();
    initContactForm();
    initSmoothScroll();
    initBackBtn();
    initCardStagger();
    initCardTilt();
    initTopicCardTilt();
    initParallax();
    initCounters();
    initTOC();
    initHeroEntrance();
  });

})();
