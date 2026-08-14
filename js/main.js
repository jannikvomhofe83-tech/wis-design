/* ==========================================================================
   WIS Design — motion engine
   Lenis smooth scroll · GSAP ScrollTrigger/SplitText · Barba page transitions
   ========================================================================== */
(function () {
  'use strict';

  document.documentElement.classList.remove('no-js');

  // Bound BEFORE the GSAP guard on purpose: if the animation library is unavailable
  // the form must still not fall back to a GET that leaks the enquiry into the URL.
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { buildForms(document); });
  else buildForms(document);

  if (typeof window.gsap === 'undefined') {
    // Fail open: content must never stay hidden because a script did not load.
    document.documentElement.classList.add('anim-failed');
    return;
  }

  gsap.registerPlugin(ScrollTrigger);
  var hasSplit = typeof window.SplitText !== 'undefined';

  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var vw = function () { return window.innerWidth; };
  var isDesktop = function () { return vw() > 991; };

  var splits = [];     // SplitText instances, reverted on teardown
  var cleanups = [];    // timers/observers that ScrollTrigger.kill() cannot reach
  var revealsBuilt = false;

  /* ------------------------------------------------------ smooth scroll */
  var lenis = null;

  function initScroll() {
    if (reduced || typeof window.Lenis === 'undefined') return;
    lenis = new Lenis({
      duration: 1.05,
      easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); },
      smoothWheel: true,
      syncTouch: false
    });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (time) { lenis.raf(time * 1000); });
    gsap.ticker.lagSmoothing(0);
    window.lenis = lenis;
  }

  function lockScroll(on) {
    document.documentElement.style.overflow = on ? 'hidden' : '';
    document.body.style.overflow = on ? 'hidden' : '';
    if (lenis) { on ? lenis.stop() : lenis.start(); }
    if (on) window.scrollTo(0, 0);
  }

  function scrollTop() {
    if (lenis) lenis.scrollTo(0, { immediate: true });
    window.scrollTo(0, 0);
  }

  /* ------------------------------------------------------ custom cursor */
  function initCursor() {
    var cursor = document.querySelector('.cursor');
    if (!cursor || !isDesktop() || reduced) return;
    var drag = cursor.querySelector('.cursor-drag');
    var setX = gsap.quickTo(cursor, 'x', { duration: .28, ease: 'power3' });
    var setY = gsap.quickTo(cursor, 'y', { duration: .28, ease: 'power3' });
    var mx = 0, my = 0, dirty = false;

    window.addEventListener('mousemove', function (e) {
      mx = e.clientX; my = e.clientY; dirty = true;
    }, { passive: true });

    // One hit-test per frame instead of one per mousemove event.
    gsap.ticker.add(function () {
      if (!dirty) return;
      dirty = false;
      setX(mx); setY(my);
      var el = document.elementFromPoint(mx, my);
      var target = el && el.closest ? el.closest('[data-cursor]') : null;
      if (drag) drag.classList.toggle('active', !!target && target.dataset.cursor === 'drag');
    });
  }

  /* ------------------------------------------------------------- header */
  var header = {
    el: null,
    h: 80,
    lastY: 0,
    init: function () {
      this.el = document.querySelector('.header');
      if (!this.el) return;
      this.h = this.el.offsetHeight;
      this.bindNav();
      this.onScroll();
      window.addEventListener('scroll', this.onScroll.bind(this), { passive: true });
      window.addEventListener('resize', function () { this.h = this.el.offsetHeight; }.bind(this));
    },
    onScroll: function () {
      if (!this.el) return;
      var y = window.scrollY;
      var h = this.h || 80;
      var dy = y - this.lastY;
      this.el.classList.toggle('on-scroll', y > h);
      // Ignore Lenis' easing tail, otherwise the hide state flickers back off instantly.
      if (Math.abs(dy) < 4) return;
      if (y > h * 3 && dy > 0) this.el.classList.add('on-hide');
      else if (dy < 0 || y <= h * 3) this.el.classList.remove('on-hide');
      this.lastY = y;
    },
    bindNav: function () {
      var self = this;
      var ham = this.el.querySelector('.header-ham');
      var setOpen = function (open) {
        self.el.classList.toggle('on-open-nav', open);
        if (ham) {
          ham.classList.toggle('active', open);
          ham.setAttribute('aria-expanded', String(open));
          ham.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen');
        }
        lockScroll(open);
      };
      if (ham) {
        ham.setAttribute('aria-expanded', 'false');
        ham.addEventListener('click', function (e) {
          e.preventDefault();
          setOpen(!self.el.classList.contains('on-open-nav'));
        });
      }
      this.el.querySelectorAll('.header-menu-link, .header-menu .btn').forEach(function (a) {
        a.addEventListener('click', function () { setOpen(false); });
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && self.el.classList.contains('on-open-nav')) setOpen(false);
      });
    },
    setMode: function (container) {
      if (!this.el) return;
      this.el.classList.remove('on-light', 'on-dark');
      this.el.classList.add('on-' + (container.dataset.header || 'dark'));
    },
    markCurrent: function () {
      var path = location.pathname.split('/').pop() || 'index.html';
      this.el && this.el.querySelectorAll('.header-link, .header-menu-link').forEach(function (a) {
        var href = (a.getAttribute('href') || '').split('/').pop();
        a.classList.toggle('is-current', href === path);
      });
    }
  };

  /* ------------------------------------------------------------- loader */
  function runLoader(done) {
    var loader = document.querySelector('.loader');
    var seen = sessionStorage.getItem('wis_loaded') === '1';

    if (!loader) { done(); return; }
    if (seen || reduced) { loader.remove(); done(); return; }

    var front = loader.querySelector('.loader-logo-front');
    var logo = loader.querySelector('.loader-logo');
    var bg = loader.querySelector('.loader-bg-inner');
    var count = loader.querySelector('.loader-count');
    var counter = { v: 0 };

    lockScroll(true);

    var tl = gsap.timeline({
      onComplete: function () {
        loader.remove();
        sessionStorage.setItem('wis_loaded', '1');
        lockScroll(false);
      }
    });

    gsap.set(logo, { autoAlpha: 1 });
    gsap.set(bg, { scale: 1.25, y: 0 });

    tl.to(front, {
        clipPath: 'polygon(0 0, 100% 0, 100% 100%, 0 100%)',
        duration: 2.1,
        ease: 'power1.inOut'
      })
      .to(counter, {
        v: 100,
        duration: 2.1,
        ease: 'power1.inOut',
        onUpdate: function () { if (count) count.textContent = String(Math.round(counter.v)).padStart(3, '0'); }
      }, '<')
      .to(bg, { scale: 1, y: '-8%', duration: 2.4, ease: 'power2.out' }, '<')
      // curtain lifts
      .to(logo, { scale: .82, yPercent: -160, autoAlpha: 0, duration: .8, ease: 'power2.inOut' })
      .to(count, { autoAlpha: 0, duration: .4 }, '<')
      .to(bg, { scale: 1.18, autoAlpha: 0, duration: 1.1, ease: 'power2.inOut' }, '<+.1')
      .to('.loader-noise', { autoAlpha: 0, duration: .6 }, '<')
      .to(loader, { autoAlpha: 0, duration: .7, ease: 'power2.inOut' }, '<+.2')
      // hero composes itself WHILE the curtain lifts, so there is no dead beat
      .add(done, '-=.75');

    // If everything is already decoded, don't make the visitor watch a fake progress bar.
    Promise.all([
      new Promise(function (r) {
        if (document.readyState === 'complete') r();
        else window.addEventListener('load', r, { once: true });
      }),
      document.fonts ? document.fonts.ready : Promise.resolve()
    ]).then(function () {
      if (tl.time() < 1.6) gsap.to(tl, { timeScale: 1.9, duration: .4, overwrite: true });
    });
  }

  /* --------------------------------------------------- reveal animations */
  function buildReveals(scope) {
    // Rebuilt on every language switch — drop the previous pass or triggers pile up.
    ScrollTrigger.getAll().forEach(function (st) { if (st.vars.id === 'reveal') st.kill(); });
    var q = function (sel) { return Array.prototype.slice.call(scope.querySelectorAll(sel)); };

    // masked line-by-line headline reveal
    q('[data-reveal="lines"]').forEach(function (el) {
      if (hasSplit && !reduced) {
        splits.push(new SplitText(el, {
          type: 'lines',
          linesClass: 'split-line',
          mask: 'lines',          // GSAP wraps each line in its own clipping mask
          autoSplit: true,        // re-splits after font load and on resize
          onSplit: function (self) {
            // self.lines ARE the elements to move — they already sit inside the masks.
            return gsap.fromTo(self.lines,
              { yPercent: 115 },
              {
                yPercent: 0,
                duration: 1.15,
                stagger: .085,
                ease: 'power3.out',
                force3D: true,
                scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=12%', once: true }
              });
          }
        }));
      } else {
        gsap.set(el, { autoAlpha: 0, y: 40 });
        gsap.to(el, {
          autoAlpha: 1, y: 0, duration: 1, ease: 'power3.out',
          scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=12%', once: true }
        });
      }
    });

    // simple fade-up
    q('[data-reveal="up"]').forEach(function (el) {
      gsap.set(el, { autoAlpha: 0, y: 34 });
      gsap.to(el, {
        autoAlpha: 1, y: 0,
        duration: 1.05,
        delay: parseFloat(el.dataset.delay || 0),
        ease: 'power3.out',
        scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=8%', once: true }
      });
    });

    // staggered children
    q('[data-reveal="stagger"]').forEach(function (el) {
      var kids = el.children;
      gsap.set(kids, { autoAlpha: 0, y: 42 });
      gsap.to(kids, {
        autoAlpha: 1, y: 0,
        duration: 1.05,
        stagger: .09,
        ease: 'power3.out',
        scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=8%', once: true }
      });
    });

    // image clip reveal
    q('[data-reveal="clip"]').forEach(function (el) {
      gsap.set(el, { clipPath: 'inset(0% 0% 100% 0%)' });
      gsap.to(el, {
        clipPath: 'inset(0% 0% 0% 0%)',
        duration: 1.35,
        ease: 'power3.inOut',
        scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=10%', once: true }
      });
    });

    // counting numbers — written into a child so i18n never captures a half-counted value
    q('[data-count]').forEach(function (el) {
      var target = parseFloat(el.dataset.count);
      var suffix = el.dataset.suffix || '';
      var o = { v: 0 };
      gsap.to(o, {
        v: target,
        duration: 1.9,
        ease: 'power2.out',
        scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=10%', once: true },
        onUpdate: function () { el.textContent = Math.round(o.v) + suffix; }
      });
    });

    revealsBuilt = true;
  }

  /* ------------------------------------------------------------ parallax */
  function buildParallax(scope) {
    if (reduced) return;
    scope.querySelectorAll('[data-parallax]').forEach(function (el) {
      var amount = parseFloat(el.dataset.parallax) || 14;
      // Scale must give more slack than the travel consumes, or an edge shows at the extremes.
      var scale = 1 / (1 - amount / 100) + 0.02;
      gsap.set(el, { scale: scale, force3D: true });
      gsap.fromTo(el,
        { yPercent: -amount / 2 },
        {
          yPercent: amount / 2,
          ease: 'none',
          force3D: true,
          scrollTrigger: {
            trigger: el.parentElement,
            start: 'top bottom',
            end: 'bottom top',
            scrub: .6,
            invalidateOnRefresh: true
          }
        });
    });
  }

  /* ------------------------------------------------------------- marquee */
  function buildMarquee(scope) {
    scope.querySelectorAll('.marquee').forEach(function (m) {
      var track = m.querySelector('.marquee-track');
      if (!track || track.dataset.built) return;
      var speed = Math.max(70, parseFloat(m.dataset.speed) || 90);   // px per second
      var original = track.innerHTML;

      var guard = 0;
      while (track.scrollWidth < vw() * 2 && guard < 12) { track.innerHTML += original; guard++; }

      var clone = track.cloneNode(true);
      clone.setAttribute('aria-hidden', 'true');
      m.appendChild(clone);

      var total = track.scrollWidth;
      var rev = m.classList.contains('is-reverse');

      // Two independent CSS animations drift apart — their start times are stamped
      // whenever each element first resolves style. One tween driving BOTH tracks
      // cannot desynchronise, so the seam stays closed for good.
      [track, clone].forEach(function (t) { t.style.animation = 'none'; t.dataset.built = '1'; });
      gsap.set([track, clone], { x: 0, force3D: true });

      var tween = gsap.to([track, clone], {
        x: (rev ? '+=' : '-=') + total,
        duration: total / speed,
        ease: 'none',
        repeat: -1,
        modifiers: { x: gsap.utils.unitize(gsap.utils.wrap(-total, 0)) }
      });

      // ease the hover pause instead of snapping the belt to a halt
      m.addEventListener('mouseenter', function () { gsap.to(tween, { timeScale: 0, duration: .5, overwrite: true }); });
      m.addEventListener('mouseleave', function () { gsap.to(tween, { timeScale: 1, duration: .5, overwrite: true }); });

      cleanups.push(function () { tween.kill(); });
    });
  }

  /* ---------------------------------------------------------- hero scrub */
  function buildHero(scope) {
    var hero = scope.querySelector('.hero');
    if (!hero || reduced) return;
    var backdrop = hero.querySelector('.hero-backdrop');
    // The rotator owns each slide image's scale, so the scroll scrub takes the
    // wrapper instead — otherwise the two tweens fight over the same property.
    var bg = hero.querySelector('.hero-bg');
    var text = hero.querySelector('.hero-text');

    var dots = hero.querySelector('.hero-dots');
    var tl = gsap.timeline({
      scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom 85%', scrub: .6 }
    });
    if (dots) tl.fromTo(dots, { autoAlpha: 1, y: 0 }, { autoAlpha: 0, y: -30 }, .1);
    if (backdrop) tl.fromTo(backdrop, { backdropFilter: 'blur(0px)' }, { backdropFilter: 'blur(16px)' }, 0);
    if (bg) tl.fromTo(bg, { scale: 1, yPercent: 0 }, { scale: 1.05, yPercent: 4 }, 0);
    if (text) tl.fromTo(text, { autoAlpha: 1, y: 0, scale: 1 }, { autoAlpha: 0, y: -60, scale: .96 }, .18);
  }

  /* --------------------------------- headings draw their own rule on scroll */
  function buildRuleDraw(scope) {
    if (reduced) return;
    scope.querySelectorAll('.sec-head').forEach(function (head) {
      var rule = document.createElement('span');
      rule.className = 'sec-rule';
      head.appendChild(rule);
      gsap.fromTo(rule, { scaleX: 0 }, {
        scaleX: 1, ease: 'none',
        scrollTrigger: { trigger: head, start: 'top bottom-=15%', end: 'bottom center', scrub: .7 }
      });
    });
  }

  /* ------------------------------ project cards lift and settle as they arrive */
  function buildCardRise(scope) {
    if (reduced) return;
    scope.querySelectorAll('.ref-card, .mat-card, .svc-card').forEach(function (card) {
      var media = card.querySelector('img');
      if (!media) return;
      gsap.fromTo(media, { scale: 1.24 }, {
        scale: 1, duration: 1.6, ease: 'power3.out',
        scrollTrigger: { trigger: card, start: 'top bottom-=8%', once: true }
      });
    });
  }

  /* ------------------------------------------------- rotating hero slides */
  function buildHeroRotator(scope) {
    var hero = scope.querySelector('[data-hero-rotate]');
    if (!hero) return;

    var slides = Array.prototype.slice.call(hero.querySelectorAll('.hero-slide'));
    var words  = Array.prototype.slice.call(hero.querySelectorAll('.hero-word'));
    var dots   = Array.prototype.slice.call(hero.querySelectorAll('.hero-dot'));
    if (slides.length < 2) return;

    var DUR = 4200;          // a touch quicker than five seconds, per the client
    var index = 0;
    var timer = null;
    var fill = null;
    var hovering = false;

    gsap.set(slides.slice(1), { autoAlpha: 0 });
    gsap.set(words.slice(1), { autoAlpha: 0, yPercent: 108 });
    gsap.set(slides[0].querySelector('.hero-slide-img'), { scale: 1 });

    function paintDots() {
      dots.forEach(function (d, n) { d.classList.toggle('is-active', n === index); });
    }

    function runFill() {
      if (fill) fill.kill();
      var bars = dots.map(function (d) { return d.querySelector('.hero-dot-fill'); });
      gsap.set(bars, { scaleX: 0 });
      if (!bars[index] || reduced) return;
      fill = gsap.fromTo(bars[index], { scaleX: 0 },
        { scaleX: 1, duration: DUR / 1000, ease: 'none' });
    }

    function go(next) {
      if (next === index) return;
      var from = index;
      index = next;

      var outImg = slides[from].querySelector('.hero-slide-img');
      var inImg  = slides[index].querySelector('.hero-slide-img');

      // cross-dissolve with a slow push-in, so the cut never feels like a slideshow
      gsap.to(slides[from], { autoAlpha: 0, duration: 1.15, ease: 'power2.inOut' });
      gsap.to(outImg, { scale: 1.06, duration: 1.6, ease: 'power2.inOut' });
      gsap.fromTo(slides[index], { autoAlpha: 0 }, { autoAlpha: 1, duration: 1.15, ease: 'power2.inOut' });
      gsap.fromTo(inImg, { scale: 1.1 }, { scale: 1, duration: 2.6, ease: 'power2.out' });
      slides.forEach(function (sl, n) { sl.classList.toggle('is-active', n === index); });

      // the metier word slides out of the mask upward, the next one follows it in
      gsap.to(words[from], { yPercent: -108, autoAlpha: 0, duration: .6, ease: 'power3.in' });
      gsap.fromTo(words[index], { yPercent: 108, autoAlpha: 0 },
        { yPercent: 0, autoAlpha: 1, duration: .8, delay: .15, ease: 'power3.out' });
      words.forEach(function (w, n) { w.classList.toggle('is-active', n === index); });

      paintDots();
      runFill();
    }

    function start() {
      clearInterval(timer);
      if (hovering || reduced) return;
      timer = setInterval(function () { go((index + 1) % slides.length); }, DUR);
      runFill();
    }
    function stop() { clearInterval(timer); if (fill) fill.pause(); }

    dots.forEach(function (d, i) {
      d.addEventListener('click', function () { go(i); start(); });
    });
    hero.addEventListener('mouseenter', function () { hovering = true; stop(); });
    hero.addEventListener('mouseleave', function () { hovering = false; if (fill) fill.play(); start(); });

    // only run while the hero is actually on screen
    ScrollTrigger.create({
      trigger: hero, start: 'top bottom', end: 'bottom top',
      onToggle: function (self) { self.isActive ? start() : stop(); }
    });

    paintDots();
    cleanups.push(function () { clearInterval(timer); if (fill) fill.kill(); });
  }

  /* --------------------------------------------------- scatter (floats) */
  function buildScatter(scope) {
    var sec = scope.querySelector('.scatter');
    if (!sec || reduced) return;
    sec.querySelectorAll('.scatter-item').forEach(function (el, i) {
      var dir = i % 2 === 0 ? 1 : -1;
      gsap.fromTo(el,
        { yPercent: 42 * dir, autoAlpha: 0, rotate: dir * -2 },
        {
          yPercent: -42 * dir, autoAlpha: 1, rotate: 0,
          ease: 'none',
          scrollTrigger: { trigger: sec, start: 'top bottom', end: 'bottom top', scrub: 1.1 }
        });
    });
  }

  /* ------------------------------------------- sub-page hero slow push-in */
  function buildHeroPush(scope) {
    if (reduced) return;
    scope.querySelectorAll('[data-hero-push]').forEach(function (img) {
      gsap.fromTo(img, { scale: 1.14 }, { scale: 1, duration: 2.6, ease: 'power2.out' });
      gsap.to(img, {
        yPercent: 12, ease: 'none',
        scrollTrigger: { trigger: img.parentElement, start: 'top top', end: 'bottom top', scrub: .6 }
      });
    });
  }

  /* ------------------------------------------ closing panel unfolds on scroll */
  function buildUnfold(scope) {
    if (reduced) return;
    scope.querySelectorAll('[data-unfold]').forEach(function (el) {
      gsap.fromTo(el,
        { clipPath: 'inset(14% 10% round 2.4rem)' },
        {
          clipPath: 'inset(0% 0% round 0rem)',
          ease: 'none',
          scrollTrigger: { trigger: el, start: 'top bottom', end: 'top 25%', scrub: .8 }
        });
    });
  }

  /* ------------------------------------------------- magnetic primary buttons */
  function buildMagnetic(scope) {
    if (!isDesktop() || reduced) return;
    scope.querySelectorAll('[data-magnetic]').forEach(function (el) {
      var setX = gsap.quickTo(el, 'x', { duration: .5, ease: 'power3' });
      var setY = gsap.quickTo(el, 'y', { duration: .5, ease: 'power3' });
      el.addEventListener('mousemove', function (e) {
        var r = el.getBoundingClientRect();
        setX((e.clientX - (r.left + r.width / 2)) * .32);
        setY((e.clientY - (r.top + r.height / 2)) * .42);
      });
      el.addEventListener('mouseleave', function () { setX(0); setY(0); });
    });
  }

  /* ------------------------------ word-by-word reveal for the biggest headings */
  function buildWordReveal(scope) {
    if (!hasSplit || reduced) return;
    scope.querySelectorAll('[data-reveal="words"]').forEach(function (el) {
      splits.push(new SplitText(el, {
        type: 'lines,words', linesClass: 'split-line', mask: 'lines', autoSplit: true,
        onSplit: function (self) {
          return gsap.fromTo(self.words,
            { yPercent: 118, rotate: 2 },
            {
              yPercent: 0, rotate: 0, duration: 1.15, stagger: .035, ease: 'power3.out',
              scrollTrigger: { id: 'reveal', trigger: el, start: 'top bottom-=12%', once: true }
            });
        }
      }));
    });
  }

  /* --------------------------------------------------------------- tabs */
  function buildTabs(scope) {
    var root = scope.querySelector('.tabs');
    if (!root) return;

    var tabs   = Array.prototype.slice.call(root.querySelectorAll('.tabs-tab'));
    var panels = Array.prototype.slice.call(root.querySelectorAll('.tabs-panel'));
    var bgs    = Array.prototype.slice.call(root.querySelectorAll('.tabs-bg-item'));
    var mains  = Array.prototype.slice.call(root.querySelectorAll('.tabs-gallery-main img'));
    var thumbs = Array.prototype.slice.call(root.querySelectorAll('.tabs-thumb'));
    if (!tabs.length) return;

    var DUR = 6000;
    var index = 0;
    var timer = null;
    var running = false;
    var paused = false;
    var hovering = false;
    var focusing = false;

    root.style.setProperty('--tab-dur', (DUR / 1000) + 's');

    function paint(i) {
      [[tabs, 'is-active'], [panels, 'is-active'], [bgs, 'is-active'],
       [mains, 'is-active'], [thumbs, 'is-active']].forEach(function (pair) {
        pair[0].forEach(function (el, n) { el.classList.toggle(pair[1], n === i); });
      });
      tabs.forEach(function (t, n) { n === i ? t.setAttribute('aria-current', 'true') : t.removeAttribute('aria-current'); });
    }

    // The progress bar lives on ::after, so it can only be driven through the WAAPI.
    function barAnims(i) {
      var line = tabs[i] && tabs[i].querySelector('.tabs-tab-line');
      return line && line.getAnimations ? line.getAnimations({ subtree: true }) : [];
    }
    function setBarPlay(on) {
      barAnims(index).forEach(function (a) { on ? a.play() : a.pause(); });
    }
    function restartBar(i) {
      barAnims(i).forEach(function (a) { a.cancel(); a.play(); });
      setBarPlay(running && !paused);
    }

    function go(i, auto) {
      if (i === index && auto) return;
      index = i;
      paint(i);
      restartBar(i);
      if (!auto) restart();
    }

    function next() { go((index + 1) % tabs.length, true); }

    function restart() {
      clearInterval(timer);
      if (running && !paused) timer = setInterval(next, DUR);
    }

    function syncPaused() {
      paused = hovering || focusing;
      root.classList.toggle('is-paused', paused);
      restart();
      setBarPlay(running && !paused);
    }

    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { go(i, false); });
      t.addEventListener('focus', function () { focusing = true; syncPaused(); });
      t.addEventListener('blur', function () { focusing = false; syncPaused(); });
    });
    thumbs.forEach(function (t, i) { t.addEventListener('click', function () { go(i, false); }); });

    // WCAG 2.2.2: auto-advancing content must be pausable.
    root.addEventListener('mouseenter', function () { hovering = true; syncPaused(); });
    root.addEventListener('mouseleave', function () { hovering = false; syncPaused(); });

    ScrollTrigger.create({
      trigger: root,
      start: 'top bottom-=20%',
      end: 'bottom top+=20%',
      onToggle: function (self) {
        running = self.isActive;
        root.classList.toggle('is-live', self.isActive);
        if (!self.isActive) { clearInterval(timer); setBarPlay(false); return; }
        // bar and timer start from the same instant, on arrival — not behind the loader
        restartBar(index);
        restart();
      }
    });

    paint(0);
    setBarPlay(false);          // stays frozen until the section scrolls into view
    cleanups.push(function () { clearInterval(timer); });
  }

  /* --------------------------------------------------------- accordion */
  function buildAccordion(scope) {
    scope.querySelectorAll('.acc').forEach(function (acc) {
      var items = Array.prototype.slice.call(acc.querySelectorAll('.acc-item'));
      items.forEach(function (item) {
        var head = item.querySelector('.acc-head');
        var body = item.querySelector('.acc-body');
        if (!head || !body) return;
        head.setAttribute('aria-expanded', 'false');
        head.addEventListener('click', function () {
          var open = item.classList.contains('is-open');
          items.forEach(function (other) {
            if (other === item || !other.classList.contains('is-open')) return;
            other.classList.remove('is-open');
            var oh = other.querySelector('.acc-head');
            if (oh) oh.setAttribute('aria-expanded', 'false');
            gsap.to(other.querySelector('.acc-body'), { height: 0, duration: .55, ease: 'power2.inOut' });
          });
          item.classList.toggle('is-open', !open);
          head.setAttribute('aria-expanded', String(!open));
          gsap.to(body, {
            height: open ? 0 : 'auto',
            duration: .6,
            ease: 'power2.inOut',
            onComplete: function () { ScrollTrigger.refresh(true); }
          });
        });
      });
    });
  }

  /* ------------------------------------------------------------- forms */
  function buildForms(scope) {
    scope.querySelectorAll('form[data-form]').forEach(function (form) {
      if (form.dataset.bound) return;
      form.dataset.bound = '1';
      form.addEventListener('submit', function (e) {
        var endpoint = form.dataset.endpoint;
        if (endpoint) return;          // a real endpoint is wired: let the browser POST it

        // No backend yet — hand the enquiry to the visitor's mail client so it still
        // reaches info@wis-design.com instead of vanishing. See README.
        e.preventDefault();
        if (!form.reportValidity()) return;

        var data = new FormData(form);
        var lines = [];
        form.querySelectorAll('input, select, textarea').forEach(function (field) {
          if (!field.name) return;
          var label = form.querySelector('label[for="' + field.id + '"]');
          lines.push((label ? label.textContent.trim() : field.name) + ': ' + (data.get(field.name) || '—'));
        });

        var subject = 'Projektanfrage über wis-design.com';
        var href = 'mailto:info@wis-design.com'
          + '?subject=' + encodeURIComponent(subject)
          + '&body=' + encodeURIComponent(lines.join('\n'));

        var status = form.querySelector('.form-status');
        if (status) {
          status.textContent = 'Ihr E-Mail-Programm öffnet sich mit der fertigen Anfrage — '
            + 'bitte nur noch absenden. Alternativ: info@wis-design.com';
          if (window.gsap) gsap.fromTo(status, { autoAlpha: 0, y: 10 }, { autoAlpha: 1, y: 0, duration: .5 });
        }
        window.location.href = href;
      });
    });
  }

  /* ------------------------------------------------------ anchor links */
  function buildAnchors(scope) {
    scope.querySelectorAll('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var id = a.getAttribute('href');
        if (id.length < 2) return;
        var target = document.querySelector(id);
        if (!target) return;
        e.preventDefault();
        if (lenis) lenis.scrollTo(target, { offset: -80 });
        else target.scrollIntoView({ behavior: 'smooth' });
      });
    });
  }

  /* ------------------------------------------------- language switcher */
  function buildLang(scope) {
    // Homepage-only feature, but the header/footer it translates live OUTSIDE the
    // Barba container — so the translation sweep always runs against the document.
    var isHome = scope.matches && scope.matches('[data-i18n-root]')
      ? true
      : !!(scope.querySelector && scope.querySelector('[data-i18n-root]'));
    if (!isHome) return;

    var buttons = document.querySelectorAll('.lang button');
    if (!buttons.length) return;

    function apply(lang) {
      // innerHTML swaps would orphan every SplitText mask, so revert them first.
      splits.forEach(function (s) { try { s.revert(); } catch (err) {} });
      splits = [];

      document.querySelectorAll('[data-de]').forEach(function (el) {
        var val = lang === 'en' ? el.dataset.en : el.dataset.de;
        if (val != null && val !== '') el.innerHTML = val;
      });
      document.documentElement.lang = lang;
      buttons.forEach(function (b) { b.classList.toggle('is-active', b.dataset.lang === lang); });
      try { localStorage.setItem('wis_lang', lang); } catch (err) {}

      if (revealsBuilt) buildReveals(scope);   // re-split against the new text
      ScrollTrigger.refresh();
    }

    // stash the German original so switching back is lossless ([data-count] is
    // rewritten every frame by its counter, so it must stay out of the sweep)
    document.querySelectorAll('[data-en]:not([data-count])').forEach(function (el) {
      if (!el.dataset.de) el.dataset.de = el.innerHTML;
    });

    buttons.forEach(function (b) {
      if (b.dataset.bound) return;
      b.dataset.bound = '1';
      b.addEventListener('click', function () { apply(b.dataset.lang); });
    });

    var saved = null;
    try { saved = localStorage.getItem('wis_lang'); } catch (err) {}
    apply(saved === 'en' ? 'en' : 'de');
  }

  /* -------------------------------------------------------------- boot */
  function initContainer(container) {
    buildLang(container);        // must run first: it rewrites innerHTML
    header.setMode(container);
    header.markCurrent();
    buildHero(container);
    buildHeroRotator(container);
    buildScatter(container);
    buildReveals(container);
    buildParallax(container);
    buildMarquee(container);
    buildTabs(container);
    buildAccordion(container);
    buildHeroPush(container);
    buildUnfold(container);
    buildMagnetic(container);
    buildWordReveal(container);
    buildRuleDraw(container);
    buildCardRise(container);
    buildForms(container);
    buildAnchors(container);
    ScrollTrigger.refresh();
  }

  function teardown() {
    cleanups.forEach(function (fn) { try { fn(); } catch (e) {} });
    cleanups = [];
    ScrollTrigger.getAll().forEach(function (st) { st.kill(); });
    splits.forEach(function (s) { try { s.revert(); } catch (e) {} });
    splits = [];
    revealsBuilt = false;
  }

  function revealHero(container) {
    var hero = (container || document).querySelector('.hero-text, .page-hero-inner');
    if (hero && !reduced) {
      gsap.fromTo(hero.children,
        { autoAlpha: 0, y: 48 },
        { autoAlpha: 1, y: 0, duration: 1.25, stagger: .12, ease: 'power3.out' });
    }
    var scroll = document.querySelector('.hero-scroll');
    if (scroll) gsap.fromTo(scroll, { autoAlpha: 0 }, { autoAlpha: 1, duration: 1, delay: .8 });
  }

  function boot() {
    initScroll();
    initCursor();
    header.init();

    var container = document.querySelector('[data-barba="container"]') || document.body;

    // Split lines against the real font, not the fallback, so masks measure correctly.
    var fontsReady = document.fonts
      ? Promise.race([document.fonts.ready, new Promise(function (r) { setTimeout(r, 1200); })])
      : Promise.resolve();

    // Bound before the font wait: until this runs, link clicks behave differently
    // (native navigation), and that inconsistency is exactly where clicks got lost.
    initTransitions();

    fontsReady.then(function () {
      initContainer(container);
      runLoader(function () { revealHero(container); });
    });

    var lastW = vw();
    window.addEventListener('resize', debounce(function () {
      // Crossing a breakpoint changes clone counts and column logic — cheapest correct reset.
      var crossed = [479, 767, 991].some(function (b) { return (lastW < b) !== (vw() < b); });
      if (crossed) { location.reload(); return; }
      lastW = vw();
      ScrollTrigger.refresh();
    }, 250));
  }

  /* ---------------------------------------------------- page transitions */
  /* Barba was swallowing clicks: with preventRunning it silently ignores a link
     pressed while the previous transition is still running, and rebuilding the
     next page (SplitText over a dozen headings) keeps it running for a while.
     The visitor clicks, nothing happens, and they reload. A fade-out followed by
     a real navigation looks the same and can never drop a click. */
  function initTransitions() {
    var overlay = document.querySelector('.trans');
    if (!overlay || reduced) return;

    var leaving = false;

    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a');
      if (!a) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;

      var href = a.getAttribute('href') || '';
      if (!href || href.charAt(0) === '#' || a.target === '_blank'
          || /^(mailto:|tel:|https?:)/.test(href) || a.hasAttribute('download')) return;

      // A click during an in-flight fade goes through immediately rather than
      // being dropped — a swallowed click is what made the site feel broken.
      if (leaving) { e.preventDefault(); window.location.href = href; return; }

      e.preventDefault();
      leaving = true;

      var main = document.querySelector('[data-barba="container"]') || document.body;
      gsap.timeline({
        onComplete: function () { window.location.href = href; }
      })
        .to(overlay, { autoAlpha: 1, duration: .34, ease: 'power2.inOut' })
        .to(main, { autoAlpha: 0, y: -20, duration: .3, ease: 'power2.in' }, '<');

      // never strand the visitor if navigation is slow to start
      setTimeout(function () { window.location.href = href; }, 700);
    });
  }

  function debounce(fn, wait) {
    var t;
    return function () {
      var args = arguments, self = this;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(self, args); }, wait);
    };
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
