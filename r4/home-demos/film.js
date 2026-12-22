/* 1. Home: the use cases as a film reel. Ten frames (the five cases twice) form a drum, so it loops without an end.
   2. Footer: hovering the social icon lets a film run out of it towards the viewer, in true perspective. */
(function () {
  'use strict';
  var CASES = /*CASES*/[];
  var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  (function reel() {
    var film = document.querySelector('[data-film]');
    if (!film) return;
    var stage = film.querySelector('.hd-film__stage'), drum = film.querySelector('.hd-film__drum'), now = film.querySelector('.hd-film__now');
    var n = drum.children.length;
    for (var i = 0; i < n; i++) drum.appendChild(drum.children[i].cloneNode(true));
    var faces = [].slice.call(drum.children), N = faces.length, step = 360 / N, depth = .5 / Math.tan(Math.PI / N);
    film.classList.add('is-reel');
    film.querySelector('.hd-film__bar').hidden = false;
    faces.forEach(function (f, k) { f.style.transform = 'rotateY(' + k * step + 'deg) translateZ(calc(var(--w)*' + depth + '))'; });

    var pos = 0, target = 0, shown = -1, raf = 0, drag = null, moved = false;
    function mod(a, b) { return ((a % b) + b) % b; }
    function draw() {
      drum.style.transform = 'translateZ(calc(var(--w)*' + -depth + ')) rotateY(' + -pos * step + 'deg)';
      faces.forEach(function (f, k) {
        var d = Math.abs(mod(k - pos + N / 2, N) - N / 2);
        f.style.setProperty('--haze', Math.min(.8, d * .34).toFixed(3));
      });
      // centre the drum in the stage
      drum.style.marginLeft = 'calc((100% - var(--w))/2)';
      var k = mod(Math.round(pos), N);
      if (k !== shown) show(k);
    }
    function show(k) {
      shown = k;
      faces.forEach(function (f, i) {
        f.classList.toggle('is-now', i === k);
        f.firstElementChild.inert = i !== k;
        var v = f.querySelector('video');
        if (v && i !== k) v.pause();
      });
      now.innerHTML = faces[k].querySelector('.hd-film__text').innerHTML;
    }
    function tick() {
      raf = 0;
      pos += (target - pos) * .12;
      if (Math.abs(target - pos) < .0008) pos = target;
      draw();
      if (pos !== target) raf = requestAnimationFrame(tick);
    }
    function go(t) { target = t; if (reduced) { pos = t; draw(); } else if (!raf) raf = requestAnimationFrame(tick); }
    draw();

    film.addEventListener('click', function (e) {
      if (moved) { moved = false; e.preventDefault(); return; }
      var nav = e.target.closest('[data-film-step]'), play = e.target.closest('.hd-film__play');
      if (nav) return go(Math.round(target) + +nav.dataset.filmStep);
      if (play) {
        var v = document.createElement('video');
        v.src = play.dataset.video; v.controls = true; v.playsInline = true; v.setAttribute('aria-label', play.getAttribute('aria-label'));
        play.replaceWith(v); v.play(); v.focus();
        return;
      }
      if (e.target.closest('.hd-film__stage') && !e.target.closest('.is-now')) {
        go(Math.round(target) + (e.clientX > innerWidth / 2 ? 1 : -1)); // a click beside the centre frame turns the reel
      }
    });
    film.addEventListener('keydown', function (e) {
      if (e.target.tagName === 'VIDEO' || (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight')) return;
      e.preventDefault(); go(Math.round(target) + (e.key === 'ArrowRight' ? 1 : -1));
    });
    stage.addEventListener('dragstart', function (e) { e.preventDefault(); });
    stage.addEventListener('pointerdown', function (e) {
      moved = false;
      if (e.button || e.target.closest('video,button')) return;
      drag = { x: e.clientX, pos: pos, t: e.timeStamp };
    });
    addEventListener('pointermove', function (e) {
      if (!drag) return;
      var d = e.clientX - drag.x;
      if (!moved && Math.abs(d) < 6) return;
      moved = true; stage.classList.add('is-drag');
      pos = target = drag.pos - d / drum.offsetWidth; draw();
    });
    function drop(e) {
      if (!drag) return;
      var d = e.clientX - drag.x, quick = e.timeStamp - drag.t < 350 && Math.abs(d) > 30;
      if (moved) go(quick ? Math.round(drag.pos) - Math.sign(d) : Math.round(pos));
      drag = null; stage.classList.remove('is-drag');
      setTimeout(function () { moved = false; }, 0);
    }
    addEventListener('pointerup', drop);
    addEventListener('pointercancel', drop);

    // one quiet turn when the reel first comes into view, to show that it moves
    if (!reduced && 'IntersectionObserver' in window) {
      pos = -.6; draw(); shown = -1; target = 0;
      var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); go(target); } }, { threshold: .6 });
      io.observe(stage);
    }
  })();

  (function run() {
    if (!matchMedia('(hover: hover)').matches) return;
    var icon = document.querySelector('footer a[aria-label="LinkedIn"]');
    if (!icon) return;
    var li = icon.parentNode, n = CASES.length;
    var TALL = 158, TAPER = .15, PIC = .66, BASE = 96;   // film height at the near end, how fast it narrows, picture share, picture height at scale 1
    var box, links = [], label, slots = [], turn = 0, closing, rolling, over = -1, quiet;

    function tall(x) { return TALL - TAPER * x; }
    function build() {
      // five places, each picture as large as the film allows there
      var x = 14, i, j;
      for (i = 0; i < n; i++) {
        var h = PIC * tall(x) / (1 + PIC * TAPER * .8);
        slots.push({ x: x, h: h });
        x += h * 1.67;
      }
      var W = x + 8, mid = TALL / 2, holes = '';
      for (j = 12; j < W - 8;) {
        var t = tall(j), w = t * .05, q = t * .038, inset = t * .05;
        [mid - t / 2 + inset, mid + t / 2 - inset - q].forEach(function (y) {
          holes += '<rect x="' + j.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + q.toFixed(1) + '" rx="' + (q * .35).toFixed(1) + '"/>';
        });
        j += t * .105;
      }
      var a = tall(0) / 2, b = tall(W) / 2;
      box = document.createElement('div');
      box.className = 'hd-run';
      box.setAttribute('aria-hidden', 'true');
      box.style.width = W + 'px'; box.style.height = TALL + 'px';
      box.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + TALL + '" width="' + W + '" height="' + TALL + '"><defs><linearGradient id="hd-run-w"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#d3cee6"/></linearGradient></defs>' +
        '<path fill="url(#hd-run-w)" d="M10 ' + (mid - a + 1.5) + 'L' + (W - 6) + ' ' + (mid - b) + 'Q' + W + ' ' + (mid - b + .5) + ' ' + W + ' ' + (mid - b + 6) +
        'V' + (mid + b - 6) + 'Q' + W + ' ' + (mid + b - .5) + ' ' + (W - 6) + ' ' + (mid + b) + 'L10 ' + (mid + a - 1.5) + 'Q0 ' + (mid + a) + ' 0 ' + (mid + a - 10) + 'V' + (mid - a + 10) + 'Q0 ' + (mid - a) + ' 10 ' + (mid - a + 1.5) + 'Z"/>' +
        '<g fill="#bdb6d8">' + holes + '</g></svg>';
      CASES.forEach(function (c, k) {
        var l = document.createElement('a');
        l.href = c.href; l.tabIndex = -1;
        l.innerHTML = '<img src="/assets/video/' + c.id + '-thumb.webp" alt="">';
        l.addEventListener('mouseenter', function () { over = k; name(); });
        links.push(l); box.appendChild(l);
      });
      label = document.createElement('span');
      label.className = 'hd-run__name';
      box.appendChild(label);
      box.addEventListener('mouseleave', function () { over = -1; name(); });
      li.classList.add('hd-run__host');
      li.appendChild(box);
      quiet = li.closest('ul').previousElementSibling;
      if (quiet) quiet.classList.add('hd-run__quiet');
    }
    function slotOf(k) { return ((k - turn) % n + n) % n; }   // 0 is the nearest, largest place
    function place() {
      links.forEach(function (l, k) {
        var p = slotOf(k), s = slots[p], back = l.dataset.slot === '0' && p === n - 1;
        l.dataset.slot = p;
        function set() { l.style.transform = 'translate(' + s.x + 'px,' + (TALL - s.h) / 2 + 'px) scale(' + s.h / BASE + ')'; }
        if (!back) return set();
        // the nearest picture leaves and starts again at the icon
        l.classList.add('is-out');
        setTimeout(function () { l.style.transition = 'none'; set(); l.getBoundingClientRect(); l.style.transition = ''; l.classList.remove('is-out'); }, 320);
      });
    }
    function name() {
      label.classList.toggle('is-on', over >= 0);
      if (over < 0) return;
      var c = document.createElement('textarea'); c.innerHTML = CASES[over].title;   // titles arrive HTML-escaped
      label.textContent = c.value;
      var s = slots[slotOf(over)], half = label.offsetWidth / 2, mid = s.x + s.h * .8;
      label.style.left = Math.max(half, Math.min(box.offsetWidth - half, mid)) + 'px';
      label.style.top = (TALL - tall(mid)) / 2 + 'px';
    }
    function open() {
      clearTimeout(closing);
      if (!box) build();
      if (li.getBoundingClientRect().left < box.offsetWidth + 30 || box.classList.contains('is-open')) return;
      place(); box.getBoundingClientRect();
      box.classList.add('is-open');
      if (quiet) quiet.classList.add('is-hushed');
      if (!reduced) rolling = setInterval(function () { if (over < 0) { turn++; place(); } }, 2600);
    }
    function close() {
      clearTimeout(closing);
      closing = setTimeout(function () {
        if (!box) return;
        box.classList.remove('is-open');
        if (quiet) quiet.classList.remove('is-hushed');
        clearInterval(rolling);
      }, 260);
    }
    li.addEventListener('mouseenter', open);
    li.addEventListener('mouseleave', close);
  })();
})();
