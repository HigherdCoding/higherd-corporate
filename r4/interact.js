/* Interactive layer on top of the R4 pages (added to every page by build.py).
   1. Solution pages: the three connected views become a step-through workflow,
      and a floating progress strip follows the reader through the page stages.
   2. Home: hotspots on the "See Higherd in action" product views.
   3. ROI calculator: sliders next to the inputs and a cost / benefit / 800% bar view.
   Everything is progressive: without JavaScript the original R4 page stays as it is. */
(function () {
  'use strict';
  var DE = (document.documentElement.lang || '').toLowerCase().indexOf('de') === 0;
  var T = DE ? {
    step: 'Schritt', of: 'von', prev: 'Zurück', next: 'Weiter', flow: 'Arbeitsablauf in drei Schritten',
    progress: 'Ihr Weg durch diese Seite', hotspot: 'Hinweis anzeigen', close: 'Schließen',
    hint: 'Punkte im Bild antippen für Details',
    cost: 'Kosten', benefit: 'Zurechenbarer Nutzen', target: 'Nötig für 800 % ROI', bars: 'Kosten und Nutzen im Vergleich',
    ucOpen: function (uc) { return uc + '-Demo öffnen'; },
    over: 'Über dem 800-%-Ziel', at: 'Genau auf dem 800-%-Ziel', under: 'Noch unter dem 800-%-Ziel', slider: 'Schieberegler'
  } : {
    step: 'Step', of: 'of', prev: 'Back', next: 'Next', flow: 'Workflow in three steps',
    progress: 'Your path through this page', hotspot: 'Show note', close: 'Close',
    hint: 'Tap the dots in the view for details',
    cost: 'Cost', benefit: 'Attributable benefit', target: 'Needed for 800% ROI', bars: 'Cost and benefit compared',
    ucOpen: function (uc) { return 'Open the ' + uc + ' demo'; },
    over: 'Above the 800% target', at: 'Exactly at the 800% target', under: 'Still below the 800% target', slider: 'slider'
  };
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* ------------------------------------------------ 0. use cases: pictures open the UC's own page */
  var UC_PAGES = {
    UC06: 'https://hi-gherd.com/wi-demo-2026/',
    UC07: 'https://hi-gherd.com/wi-demo-2026-UC07/' + (DE ? '?lang=de' : ''),
    UC01: 'https://hi-gherd.com/pi-demo-2026-UC01/',
    UC05: 'https://hi-gherd.com/pi-demo-2026-UC05/',
    UC09: 'https://hi-gherd.com/wi-demo-2026-UC09/'
  };
  // cases the pages name by project rather than by number (Frankfurt Hbf has no demo of its own)
  var UC_BY_NAME = [
    [/Frankenschnellweg/, 'UC01'],
    [/\bS21\b|Glare-protection wall|Blendschutzwand/, 'UC05'],
    [/Gateway Gardens/, 'UC09']
  ];
  function ucOf(text) {
    text = text || '';
    var m = /\bUC0?(\d{1,2})\b/.exec(text);
    if (m) {
      var key = 'UC' + (m[1].length < 2 ? '0' : '') + m[1];
      return UC_PAGES[key] ? key : null;
    }
    for (var i = 0; i < UC_BY_NAME.length; i++) if (UC_BY_NAME[i][0].test(text)) return UC_BY_NAME[i][1];
    return null;
  }
  function ucBadge(uc) {
    var b = el('span', 'hd-uc-badge', T.ucOpen(uc) + ' ↗');
    b.setAttribute('aria-hidden', 'true');
    return b;
  }
  // wrap a picture (or a group of pictures) in a link to the use case
  function ucLink(uc, content) {
    var a = el('a', 'hd-uc-link');
    a.href = UC_PAGES[uc];
    a.target = '_blank';
    a.rel = 'noopener';
    a.setAttribute('aria-label', T.ucOpen(uc) + (DE ? ' (neuer Tab)' : ' (opens in a new tab)'));
    content.parentNode.insertBefore(a, content);
    a.appendChild(content);
    a.appendChild(ucBadge(uc));
    return a;
  }
  function initUcLinks() {
    // pictures in the page story: the frame says which use case it belongs to
    Array.prototype.forEach.call(document.querySelectorAll('.r4-media-frame[data-loop-case]'), function (frame) {
      var uc = ucOf(frame.dataset.loopCase), img = frame.querySelector(':scope > img');
      if (uc && img) ucLink(uc, img);
    });
    // overview cards: the card itself opens the internal page, the picture opens the use case
    Array.prototype.forEach.call(document.querySelectorAll('a.r4-hub-link'), function (card) {
      var body = card.querySelector('.r4-hub-body'), img = card.querySelector('img');
      var uc = body && ucOf(body.textContent);
      if (!uc || !img) return;
      var box = el('span', 'hd-uc-pic');
      img.parentNode.insertBefore(box, img);
      box.appendChild(img);
      box.appendChild(ucBadge(uc));
      box.title = T.ucOpen(uc);
      box.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        window.open(UC_PAGES[uc], '_blank', 'noopener');
      });
    });
  }

  /* ------------------------------------------------ 1a. step-through workflow */
  function initFlow(section, index) {
    var grid = section.querySelector('.r4-story-grid');
    var cards = grid ? Array.prototype.slice.call(grid.querySelectorAll('.r4-story-card')) : [];
    if (cards.length < 2) return;
    var id = 'hd-flow-' + index;
    var steps = cards.map(function (card) {
      var img = card.querySelector('img');
      var body = card.querySelector('.r4-story-body');
      return {
        img: img,
        title: (body.querySelector('h3') || {}).textContent || '',
        desc: (body.querySelector('.r4-story-description') || {}).textContent || '',
        truth: (body.querySelector('.media-truth') || {}).textContent || '',
        link: body.querySelector('a')
      };
    });

    var flow = el('div', 'hd-flow');
    flow.setAttribute('aria-label', T.flow);
    flow.setAttribute('role', 'region');
    var rail = el('div', 'hd-flow__rail');
    rail.setAttribute('role', 'tablist');
    rail.setAttribute('aria-label', T.flow);
    var bar = el('span', 'hd-flow__bar');
    bar.setAttribute('aria-hidden', 'true');
    var fill = el('span', 'hd-flow__fill');
    bar.appendChild(fill);
    rail.appendChild(bar);

    var stage = el('div', 'hd-flow__stage');
    stage.setAttribute('role', 'tabpanel');
    stage.id = id + '-panel';
    var media = el('div', 'hd-flow__media');
    var flowUc = ucOf(cards[0].dataset.loopCase);
    var copy = el('div', 'hd-flow__copy');
    var count = el('p', 'hd-flow__count');
    var title = el('h3', 'hd-flow__title');
    var desc = el('p', 'hd-flow__desc');
    var truth = el('small', 'media-truth hd-flow__truth');
    var link = el('a', 'r4-text-link hd-flow__link');
    var nav = el('div', 'hd-flow__nav');
    var prev = el('button', 'hd-flow__btn', '← ' + T.prev);
    var next = el('button', 'hd-flow__btn hd-flow__btn--primary', T.next + ' →');
    prev.type = next.type = 'button';
    nav.appendChild(prev);
    nav.appendChild(next);
    [count, title, desc, truth, link, nav].forEach(function (n) { copy.appendChild(n); });
    stage.appendChild(media);
    stage.appendChild(copy);
    if (flowUc) ucLink(flowUc, media);

    var tabs = steps.map(function (s, i) {
      var b = el('button', 'hd-flow__tab');
      b.type = 'button';
      b.id = id + '-tab-' + i;
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-controls', stage.id);
      var n = el('span', 'hd-flow__num', String(i + 1).padStart(2, '0'));
      n.setAttribute('aria-hidden', 'true');
      b.appendChild(n);
      b.appendChild(el('span', 'hd-flow__label', s.title));
      b.addEventListener('click', function () { show(i, false); });
      rail.appendChild(b);
      var pic = s.img.cloneNode(false);
      pic.className = 'hd-flow__img';
      pic.removeAttribute('style');
      pic.loading = 'lazy';
      media.appendChild(pic);
      s.pic = pic;
      return b;
    });

    var current = -1;
    function show(i, focus) {
      if (i === current) return;
      current = i;
      var s = steps[i];
      tabs.forEach(function (b, k) {
        var on = k === i;
        b.setAttribute('aria-selected', String(on));
        b.tabIndex = on ? 0 : -1;
        b.classList.toggle('is-done', k < i);
      });
      steps.forEach(function (x, k) { x.pic.classList.toggle('is-on', k === i); });
      fill.style.transform = 'scaleX(' + (steps.length > 1 ? i / (steps.length - 1) : 1) + ')';
      count.textContent = T.step + ' ' + (i + 1) + ' ' + T.of + ' ' + steps.length;
      title.textContent = s.title;
      desc.textContent = s.desc;
      truth.textContent = s.truth;
      truth.hidden = !s.truth;
      if (s.link) { link.href = s.link.getAttribute('href'); link.textContent = s.link.textContent; link.hidden = false; }
      else link.hidden = true;
      stage.setAttribute('aria-labelledby', tabs[i].id);
      prev.disabled = i === 0;
      next.hidden = i === steps.length - 1;
      if (focus) tabs[i].focus();
    }
    prev.addEventListener('click', function () { if (current > 0) show(current - 1, false); });
    next.addEventListener('click', function () { if (current < steps.length - 1) show(current + 1, false); });
    rail.addEventListener('keydown', function (e) {
      var k = e.key, i = current;
      if (k === 'ArrowRight' || k === 'ArrowDown') i = (current + 1) % steps.length;
      else if (k === 'ArrowLeft' || k === 'ArrowUp') i = (current - 1 + steps.length) % steps.length;
      else if (k === 'Home') i = 0;
      else if (k === 'End') i = steps.length - 1;
      else return;
      e.preventDefault();
      show(i, true);
    });

    flow.appendChild(rail);
    flow.appendChild(stage);
    grid.parentNode.insertBefore(flow, grid);
    grid.hidden = true;
    show(0, false);
  }

  /* ------------------------------------------------ 1b. floating progress strip */
  function initProgress() {
    var path = document.querySelector('.r4-stage-path');
    if (!path) return;
    var links = Array.prototype.slice.call(path.querySelectorAll('a[href^="#"]'));
    var targets = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    if (links.length < 3 || targets.some(function (t) { return !t; })) return;

    var strip = el('nav', 'hd-progress');
    strip.setAttribute('aria-label', T.progress);
    var list = el('ol', 'hd-progress__list');
    var items = links.map(function (a, i) {
      var li = el('li', 'hd-progress__item');
      var b = el('a', 'hd-progress__link');
      b.href = a.getAttribute('href');
      b.appendChild(el('span', 'hd-progress__dot', String(i + 1)));
      b.appendChild(el('span', 'hd-progress__text', a.textContent.trim()));
      li.appendChild(b);
      list.appendChild(li);
      return b;
    });
    strip.appendChild(list);
    document.body.appendChild(strip);

    var hero = path.closest('section');
    var footer = document.querySelector('footer');
    var ticking = false;
    function update() {
      ticking = false;
      var vh = window.innerHeight;
      var heroGone = hero ? hero.getBoundingClientRect().bottom < 80 : true;
      var footerIn = footer ? footer.getBoundingClientRect().top < vh - 40 : false;
      strip.classList.toggle('is-visible', heroGone && !footerIn);
      var line = vh * 0.4, active = 0;
      targets.forEach(function (t, i) { if (t.getBoundingClientRect().top <= line) active = i; });
      items.forEach(function (b, i) {
        b.classList.toggle('is-done', i < active);
        if (i === active) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener('resize', update);
    update();
  }

  /* ------------------------------------------------ 2. hotspots on the home product views */
  // x / y in percent of the image; keyed by the image's asset name
  var HOTSPOTS = {
    '43d6c4d8da4a6b21': [
      { x: 52, y: 61, en: ['Affected section', 'The covered stretch and its portal: the section the next three views follow.'],
        de: ['Betroffener Abschnitt', 'Die Einhausung mit Portal: der Abschnitt, dem die nächsten drei Ansichten folgen.'] },
      { x: 76, y: 66, en: ['Retaining walls', 'The component whose detail is under review: model, drawing and task all refer to it.'],
        de: ['Stützwände', 'Das Bauteil, dessen Detail geprüft wird: Modell, Plan und Aufgabe beziehen sich darauf.'] },
      { x: 50, y: 40, en: ['Project context first', 'One shared picture of the project before anyone goes into the detail.'],
        de: ['Erst der Projektkontext', 'Ein gemeinsames Bild des Projekts, bevor es ins Detail geht.'] }
    ],
    'dc25a9201df62b60': [
      { x: 18, y: 19, en: ['Saved position', 'The model opens directly at retaining wall RW-12, not at the start of the project.'],
        de: ['Gespeicherte Position', 'Das Modell öffnet direkt an Stützwand RW-12, nicht am Projektanfang.'] },
      { x: 78, y: 79, en: ['Shared model', 'Orbit, pan and zoom in the connected InfraWorks model without leaving Higherd.'],
        de: ['Gemeinsames Modell', 'Im verbundenen InfraWorks-Modell drehen, verschieben und zoomen, ohne Higherd zu verlassen.'] },
      { x: 72, y: 90.5, en: ['Connected apps', 'InfraWorks, PlanRadar, iTWO, Revit and more: the systems the project already uses.'],
        de: ['Verbundene Anwendungen', 'InfraWorks, PlanRadar, iTWO, Revit und weitere: die Systeme, die das Projekt schon nutzt.'] },
      { x: 82.5, y: 17.5, en: ['Back to the workflow', 'Once the location and responsibility are clear, return to the task in one click.'],
        de: ['Zurück zum Workflow', 'Sind Ort und Zuständigkeit geklärt, geht es mit einem Klick zurück zur Aufgabe.'] }
    ],
    '492a8d4a0e24e6f1': [
      { x: 40, y: 37, en: ['Comment on the drawing', 'Each comment is pinned to the exact place on the sheet and keeps its revision.'],
        de: ['Kommentar am Plan', 'Jeder Kommentar sitzt genau an der Stelle im Plan und behält seinen Revisionsstand.'] },
      { x: 86, y: 26, en: ['Comments report', 'Builds itself as comments are added: who said what, where, and when.'],
        de: ['Kommentarbericht', 'Entsteht automatisch mit jedem Kommentar: wer, was, wo und wann.'] },
      { x: 97.5, y: 63, en: ['Plan stamp', 'Revision, reviewer, task and review status in one block on the drawing.'],
        de: ['Planstempel', 'Revision, Prüfer, Aufgabe und Prüfstatus in einem Block am Plan.'] },
      { x: 92.5, y: 80, en: ['Review result', 'Sign, sign with comments or decline; the comments stay linked to the drawing.'],
        de: ['Prüfergebnis', 'Freigeben, mit Kommentaren freigeben oder ablehnen; die Kommentare bleiben am Plan.'] }
    ],
    '1d0758b6bebe9456': [
      { x: 34.5, y: 36, en: ['Workflow step', 'Every task shows the step it belongs to and where it stands.'],
        de: ['Workflow-Schritt', 'Jede Aufgabe zeigt, zu welchem Schritt sie gehört und wo sie steht.'] },
      { x: 73, y: 25.5, en: ['One owner, one date', 'A named person and a due date for each task, so nothing waits without an owner.'],
        de: ['Eine Person, ein Termin', 'Eine benannte Person und ein Termin je Aufgabe; nichts wartet ohne Zuständigkeit.'] },
      { x: 75.5, y: 41.5, en: ['Model link', 'The purple link opens the task\'s position in the shared model.'],
        de: ['Modell-Link', 'Der violette Link öffnet die Position der Aufgabe im gemeinsamen Modell.'] },
      { x: 97, y: 25.5, en: ['Next action', 'Open the PDF, comment, sign or hand over straight from the task row.'],
        de: ['Nächster Schritt', 'PDF öffnen, kommentieren, freigeben oder übergeben, direkt aus der Aufgabenzeile.'] }
    ]
  };

  function initHotspots() {
    var panel = document.getElementById('home-product-preview');
    var img = panel && panel.querySelector('img');
    if (!img) return;
    var wrap = el('div', 'hd-hs');
    img.parentNode.insertBefore(wrap, img);
    wrap.appendChild(img);
    var layer = el('div', 'hd-hs__layer');
    wrap.appendChild(layer);
    // the section follows the Frankenschnellweg case (UC01): the picture opens its demo,
    // the dots keep their notes (a link cannot hold the dot buttons, so the badge is the link)
    var sectionUc = ucOf((panel.closest('section') || panel).textContent);
    if (sectionUc) {
      var go = el('a', 'hd-uc-badge hd-uc-badge--link', T.ucOpen(sectionUc) + ' ↗');
      go.href = UC_PAGES[sectionUc];
      go.target = '_blank';
      go.rel = 'noopener';
      wrap.appendChild(go);
      wrap.classList.add('hd-uc-pic');
      img.addEventListener('click', function () { window.open(UC_PAGES[sectionUc], '_blank', 'noopener'); });
    }
    var hint = el('p', 'hd-hs__hint', T.hint);
    hint.setAttribute('aria-hidden', 'true');
    wrap.appendChild(hint);
    var open = null;

    function close() {
      if (!open) return;
      open.btn.setAttribute('aria-expanded', 'false');
      open.tip.hidden = true;
      open.btn.parentNode.classList.remove('is-open');
      open = null;
    }
    function render() {
      close();
      layer.textContent = '';
      var key = (img.getAttribute('src') || '').split('/').pop().split('.')[0];
      var spots = HOTSPOTS[key] || [];
      wrap.classList.toggle('has-spots', spots.length > 0);
      spots.forEach(function (s, i) {
        var txt = DE ? s.de : s.en;
        var spot = el('div', 'hd-hs__spot');
        spot.style.left = s.x + '%';
        spot.style.top = s.y + '%';
        if (s.x > 62) spot.classList.add('is-left');
        if (s.y > 70) spot.classList.add('is-up');
        var btn = el('button', 'hd-hs__dot');
        btn.type = 'button';
        btn.setAttribute('aria-expanded', 'false');
        btn.setAttribute('aria-label', T.hotspot + ': ' + txt[0]);
        btn.appendChild(el('span', 'hd-hs__n', String(i + 1)));
        var tip = el('div', 'hd-hs__tip');
        tip.id = 'hd-hs-tip-' + key + '-' + i;
        tip.setAttribute('role', 'note');
        tip.hidden = true;
        tip.appendChild(el('strong', null, txt[0]));
        tip.appendChild(el('span', null, txt[1]));
        btn.setAttribute('aria-describedby', tip.id);
        spot.appendChild(btn);
        spot.appendChild(tip);
        layer.appendChild(spot);
        var me = { btn: btn, tip: tip };
        function openMe() {
          if (open && open.btn === btn) return;
          close();
          open = me;
          btn.setAttribute('aria-expanded', 'true');
          tip.hidden = false;
          spot.classList.add('is-open');
          wrap.classList.add('was-used');
        }
        btn.addEventListener('click', function (e) {
          e.stopPropagation();
          if (open && open.btn === btn) close(); else openMe();
        });
        spot.addEventListener('mouseenter', function () { if (matchMedia('(hover: hover)').matches) openMe(); });
        spot.addEventListener('mouseleave', function () { if (matchMedia('(hover: hover)').matches) close(); });
        btn.addEventListener('focus', openMe);
      });
    }
    document.addEventListener('click', function (e) { if (!wrap.contains(e.target)) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) { var b = open.btn; close(); b.focus(); } });
    new MutationObserver(render).observe(img, { attributes: true, attributeFilter: ['src'] });
    render();
  }

  /* ------------------------------------------------ 3. ROI calculator: sliders and bars */
  function initRoi(panel) {
    var cost = panel.querySelector('[data-roi-field="cost"]');
    var benefit = panel.querySelector('[data-roi-field="benefit"]');
    if (!cost || !benefit || panel.dataset.hdRoi) return;
    panel.dataset.hdRoi = '1';
    var lang = panel.dataset.roiLang === 'DE';
    var nf = new Intl.NumberFormat(lang ? 'de-DE' : 'en-GB', { maximumFractionDigits: 1 });
    var money = function (v) { return lang ? nf.format(v) + ' Mio. €' : '€' + nf.format(v) + 'M'; };

    function slider(input) {
      var r = document.createElement('input');
      r.type = 'range';
      r.className = 'hd-roi-range';
      r.min = '0';
      r.step = '0.1';
      var label = panel.querySelector('label[for="' + input.id + '"] [data-roi-label]');
      r.setAttribute('aria-label', (label ? label.textContent : '') + ' (' + T.slider + ')');
      input.insertAdjacentElement('afterend', r);
      r.addEventListener('input', function () {
        input.value = r.value;
        input.dispatchEvent(new Event('input', { bubbles: true }));
      });
      return r;
    }
    var rc = slider(cost), rb = slider(benefit);

    var viz = el('div', 'hd-roi-bars');
    viz.setAttribute('aria-hidden', 'true');
    var rows = [['cost', T.cost], ['benefit', T.benefit], ['target', T.target]].map(function (d) {
      var row = el('div', 'hd-roi-bars__row hd-roi-bars__row--' + d[0]);
      row.appendChild(el('span', 'hd-roi-bars__label', d[1]));
      var track = el('span', 'hd-roi-bars__track');
      var fill = el('span', 'hd-roi-bars__fill');
      track.appendChild(fill);
      row.appendChild(track);
      var val = el('span', 'hd-roi-bars__val');
      row.appendChild(val);
      viz.appendChild(row);
      return { fill: fill, val: val };
    });
    var verdict = el('p', 'hd-roi-bars__verdict');
    viz.appendChild(verdict);
    var outputs = panel.querySelector('.higherd-roi__outputs');
    outputs.insertAdjacentElement('afterend', viz);

    function sync() {
      var c = parseFloat(cost.value), b = parseFloat(benefit.value);
      var ok = isFinite(c) && c > 0 && isFinite(b) && b >= 0;
      viz.hidden = !ok;
      var annual = panel.dataset.roiPeriod !== '3-years';
      var cMax = Math.max(annual ? 5 : 60, ok ? Math.ceil(c * 1.5) : 0);
      var bMax = Math.max(annual ? 30 : 300, ok ? Math.ceil(b * 1.5) : 0, ok ? Math.ceil(c * 12) : 0);
      rc.max = String(cMax);
      rb.max = String(bMax);
      if (isFinite(c)) rc.value = String(c);
      if (isFinite(b)) rb.value = String(b);
      [[rc, c, cMax], [rb, b, bMax]].forEach(function (x) {
        var p = isFinite(x[1]) ? Math.min(100, Math.max(0, x[1] / x[2] * 100)) : 0;
        x[0].style.setProperty('--p', p + '%');
      });
      if (!ok) return;
      var t = 9 * c, top = Math.max(c, b, t);
      [c, b, t].forEach(function (v, i) {
        rows[i].fill.style.width = (v / top * 100) + '%';
        rows[i].val.textContent = money(v);
      });
      var at = Math.abs(b - t) <= t * 1e-9, above = b > t && !at;
      viz.classList.toggle('is-above', above || at);
      verdict.textContent = at ? T.at : above ? T.over : T.under;
    }
    [cost, benefit].forEach(function (i) { i.addEventListener('input', sync); });
    panel.addEventListener('click', function (e) {
      if (e.target.closest('[data-roi-preset],[data-roi-reset]')) setTimeout(sync, 0);
    });
    sync();
  }

  /* ------------------------------------------------ 4. home: the Higherd AI phone is a working mini chat.
     Same answers as the UC07 demo. No audio (Vitena, 23 Nov 2026) and the full AI
     working is not on the page: that button leads to an appointment. */
  var AI = DE ? {
    crumb: 'HIGHERD / WORKFORCE', role: 'Projektleiterin', title: 'Wo das Team überlastet ist', sub: 'Higherd AI · Workshop-Ergebnisse',
    you: 'Sie', writing: 'Higherd AI schreibt …', ready: 'Higherd AI · Antwort bereit', listen: 'Gespräch mit Higherd AI',
    full: 'Vollständige KI-Auswertung', jobs: 'Stellenanforderungen öffnen', cont: 'Weiter mit Higherd AI sprechen',
    ph: 'Frage an Higherd AI …', send: 'Senden', again: 'Von vorn beginnen', demo: 'Komplettes UC07-Demo öffnen',
    note: 'Beispielansicht; simulierte Daten', book: 'Termin buchen', contact: '/contact/',
    lock: 'Wie Higherd AI zu diesen Ergebnissen kommt – Workshop-Belege, Aufgaben- und Skill-Zuordnung, die Prüfungen hinter jedem Matchingbericht – zeigen wir Ihnen in einem Termin.',
    jobsIntro: 'Zwei Rollen geben den liegengebliebenen Aufgaben eine verantwortliche Person:',
    roles: [['Power Platform Developer', '40 h/Woche', ['Vertretungsregel in Power Automate und SharePoint testen', 'Überfällige Freigaben an die Vertretung leiten']],
            ['Werkstudent Projektmanagement', '16 h/Woche', ['Maßnahmenregister in Excel oder Teams pflegen', 'Beschlüsse festhalten und offene Punkte übergeben']]],
    qs: [['reg', 'Wo ist mein Team überlastet, und was sollte ich zuerst besetzen?'], ['both', 'Warum brauchen wir beide Rollen?'],
         ['dec', 'Wie entscheide ich über die Einstellungen?'], ['imp', 'Wie messen wir die Wirkung?']],
    a: {
      reg: 'Im Register stehen 148 Personen. Der Workshop ergab eine Kapazitätslücke von 15 FTE. Ingenieure haken weiter Freigaben nach und übernehmen Übergaben. Geben Sie zuerst jeder dieser Aufgaben eine verantwortliche Person.',
      both: 'Der Power Platform Developer baut und testet wiederkehrende Abläufe. Das Werkstudium verfolgt Beschlüsse und übergibt offene Punkte. Beide sind nötig, um diese Arbeit abzudecken.',
      dec: 'Lesen Sie die einzelnen Matchingberichte und wählen Sie je veröffentlichter Stelle eine Person. Beide Namen erscheinen auf Gerdas Dashboard. Bestätigen Sie dort beide Einstellungen.',
      imp: 'Vergleichen Sie Ingenieurzeit für Freigaben, offene Punkte nach Übergaben und frei gewordene Stunden mit dem Ausgangswert aus dem Workshop. Beide Einstellungen decken die zwei Aufgaben ab. Die Lücke von 15 FTE muss weiter gemessen werden.',
      none: 'Dieses geführte Gespräch behandelt Auslastung, Rollen, Matchingberichte und die Entscheidung im Dashboard. Wählen Sie eines dieser Themen oder stellen Sie eine passende Frage.'
    }
  } : {
    crumb: 'HIGHERD / WORKFORCE', role: 'Project Leader', title: 'Where the team is stretched', sub: 'Higherd AI · Workshop findings',
    you: 'You', writing: 'Higherd AI is writing …', ready: 'Higherd AI · answer ready', listen: 'Conversation with Higherd AI',
    full: 'View the full AI work', jobs: 'Open job requirements', cont: 'Continue speaking with Higherd AI',
    ph: 'Ask Higherd AI …', send: 'Send', again: 'Start again', demo: 'Open the full UC07 demo',
    note: 'Example view; simulated data', book: 'Book an appointment', contact: '/en/contact/',
    lock: 'How Higherd AI reached these results – the workshop evidence, the task and skill map, the checks behind every matching report – we show you in an appointment.',
    jobsIntro: 'Two roles give the work that stalls an owner:',
    roles: [['Power Platform Developer', '40 h/week', ['Test deputy routing in Power Automate and SharePoint', 'Route overdue approvals to a deputy']],
            ['Working Student, Project Management', '16 h/week', ['Maintain an action register in Excel or Teams', 'Record decisions and hand over open actions']]],
    qs: [['reg', 'Where is my team stretched, and what should I hire for first?'], ['both', 'Why do we need both roles?'],
         ['dec', 'How do I decide on the two hires?'], ['imp', 'How do we measure the impact?']],
    a: {
      reg: 'The register lists 148 people. The workshop found a 15 FTE capacity gap. Engineers still chase approvals and cover handovers. Start by giving each of those jobs an owner.',
      both: 'The Power Platform Developer builds and tests recurring workflows. The working student follows up decisions and hands over open actions. Both are essential to cover this work.',
      dec: 'Read each individual matching report and select one person for each posted job. Both names appear on Gerda’s dashboard. Confirm both hires there.',
      imp: 'Compare engineering time spent chasing approvals, open actions after handover and hours released with the workshop baseline. Both hires cover the two responsibilities. The wider 15 FTE gap still needs measurement.',
      none: 'This guided conversation covers workload, role responsibilities, matching reports and the dashboard decision. Choose one of those topics or ask a related question.'
    }
  };
  function aiTopic(q) {
    if (/approve.*hire|confirm|decide|decision|select|report|candidate|bestätig|freigeben|entscheid|matchingbericht|kandidat/i.test(q)) return 'dec';
    if (/measur|impact|track|hours returned|wirkung|messen/i.test(q)) return 'imp';
    if (/(both|student|specialist|roles?\b|own|coordination|automation|beide|rolle|aufgaben|werkstud|übernimmt)/i.test(q) && !/first|stretched|gap|zuerst|überlast|lücke/i.test(q)) return 'both';
    if (/stretched|workload|team|gap|capacity|hire|workshop|148|15|handover|approval|meeting|leave|absen|delay|überlast|auslast|lücke|kapazit|übergabe|freigabe|abwesen|urlaub|besprech/i.test(q)) return 'reg';
    return 'none';
  }

  function initAiPhone() {
    var img = document.querySelector('main img[data-media-role="higherd-ai"]');
    if (!img) return;
    var frame = img.parentElement;
    var phone = el('div', 'hd-ai');
    phone.setAttribute('role', 'region');
    phone.setAttribute('aria-label', 'Higherd AI');
    var head = el('div', 'hd-ai__head');
    head.appendChild(el('span', 'hd-ai__crumb', AI.crumb));
    head.appendChild(el('strong', null, 'Higherd AI'));
    var who = el('div', 'hd-ai__who');
    var pic = el('img');
    pic.src = '/assets/hd-gerda.webp'; pic.alt = ''; pic.width = 44; pic.height = 44;
    var name = el('span');
    name.appendChild(el('b', null, 'Gerda Maybach'));
    name.appendChild(el('small', null, AI.role));
    who.appendChild(pic); who.appendChild(name);
    var title = el('div', 'hd-ai__title');
    title.appendChild(el('h3', null, AI.title));
    title.appendChild(el('p', null, AI.sub));
    var status = el('div', 'hd-ai__status');
    var statusText = el('span', 'hd-ai__statustext', AI.listen);
    var wave = el('span', 'hd-ai__wave');
    wave.setAttribute('aria-hidden', 'true');
    for (var i = 0; i < 22; i++) {
      var bar = el('i');
      bar.style.setProperty('--h', (30 + ((i * 37) % 70)) + '%');
      bar.style.animationDelay = (i * 60 % 700) + 'ms';
      wave.appendChild(bar);
    }
    status.appendChild(statusText); status.appendChild(wave);
    var log = el('div', 'hd-ai__log');
    log.setAttribute('aria-live', 'polite');
    log.tabIndex = 0;
    var chips = el('div', 'hd-ai__chips');
    var foot = el('div', 'hd-ai__foot');
    var cont = el('button', 'hd-ai__btn hd-ai__btn--p hd-ai__cont', AI.cont);
    cont.type = 'button';
    var form = el('form', 'hd-ai__form');
    form.hidden = true;
    var input = el('input');
    input.type = 'text'; input.placeholder = AI.ph; input.setAttribute('aria-label', AI.ph); input.maxLength = 200;
    var send = el('button', 'hd-ai__send', '↑');
    send.type = 'submit'; send.setAttribute('aria-label', AI.send);
    form.appendChild(input); form.appendChild(send);
    var demo = el('a', 'hd-ai__demo', AI.demo + ' ↗');
    demo.href = UC_PAGES.UC07; demo.target = '_blank'; demo.rel = 'noopener';
    foot.appendChild(cont); foot.appendChild(form); foot.appendChild(demo);
    var note = el('div', 'hd-ai__note');
    note.appendChild(el('span', 'media-truth', AI.note));
    // iPhone-style device: bezel, Dynamic Island, status bar, home indicator
    var device = el('div', 'hd-phone');
    var screen = el('div', 'hd-phone__screen');
    var island = el('span', 'hd-phone__island');
    island.setAttribute('aria-hidden', 'true');
    var bar = el('div', 'hd-phone__bar');
    bar.setAttribute('aria-hidden', 'true');
    bar.innerHTML = '<span>9:41</span><span class="hd-phone__icons">' +
      '<svg viewBox="0 0 18 12" width="18" height="12"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/></svg>' +
      '<svg viewBox="0 0 16 12" width="16" height="12"><path d="M8 11.5 5.6 9a3.4 3.4 0 0 1 4.8 0z"/><path d="M3.5 6.9a6.4 6.4 0 0 1 9 0l-1.4 1.4a4.4 4.4 0 0 0-6.2 0z"/><path d="M1.3 4.7a9.5 9.5 0 0 1 13.4 0l-1.4 1.4a7.5 7.5 0 0 0-10.6 0z"/></svg>' +
      '<svg viewBox="0 0 27 13" width="27" height="13"><rect x=".5" y=".5" width="22" height="12" rx="3.5" fill="none" stroke="currentColor" opacity=".45"/><rect x="2.5" y="2.5" width="16" height="8" rx="2"/><path d="M24.5 4.5v4a2 2 0 0 0 0-4z" opacity=".45"/></svg></span>';
    var home = el('div', 'hd-phone__home');
    home.setAttribute('aria-hidden', 'true');
    [bar, head, who, title, status, log, chips, foot, home].forEach(function (n) { phone.appendChild(n); });
    screen.appendChild(island); screen.appendChild(phone);
    device.appendChild(screen);
    var wrap = el('div', 'hd-phone-wrap');
    wrap.appendChild(device); wrap.appendChild(note);

    var asked = {}, busy = false, timer;
    function scrollLog() { log.scrollTop = log.scrollHeight; }
    function bubble(kind, label, text) {
      var b = el('div', 'hd-ai__msg hd-ai__msg--' + kind);
      if (label) b.appendChild(el('span', 'hd-ai__who-l', label));
      var p = el('p', null, text || '');
      b.appendChild(p);
      log.appendChild(b);
      scrollLog();
      return b;
    }
    function typeInto(p, text, done) {
      if (reduced) { p.textContent = text; scrollLog(); done(); return; }
      var words = text.split(' '), n = 0;
      (function tick() {
        n++;
        p.textContent = words.slice(0, n).join(' ');
        scrollLog();
        if (n < words.length) timer = setTimeout(tick, 38);
        else done();
      })();
    }
    function think(fn) {
      busy = true;
      phone.classList.add('is-writing');
      statusText.textContent = AI.writing;
      renderChips();
      var dots = bubble('ai hd-ai__msg--dots', null, '');
      dots.querySelector('p').innerHTML = '<i></i><i></i><i></i>';
      timer = setTimeout(function () {
        dots.remove();
        fn(function () {
          busy = false;
          phone.classList.remove('is-writing');
          statusText.textContent = AI.ready;
          renderChips();
        });
      }, reduced ? 0 : 650);
    }
    function ask(q, key) {
      if (busy) return;
      key = key || aiTopic(q);
      bubble('q', AI.you, q);
      if (key !== 'none') asked[key] = true;
      think(function (done) {
        var b = bubble('ai', 'Higherd AI', '');
        typeInto(b.querySelector('p'), AI.a[key], done);
      });
    }
    function showJobs() {
      if (busy) return;
      bubble('q', AI.you, AI.jobs);
      think(function (done) {
        var b = bubble('ai', 'Higherd AI', AI.jobsIntro);
        AI.roles.forEach(function (r) {
          var c = el('div', 'hd-ai__role');
          var h = el('div', 'hd-ai__role-h');
          h.appendChild(el('b', null, r[0]));
          h.appendChild(el('small', null, r[1]));
          c.appendChild(h);
          var ul = el('ul');
          r[2].forEach(function (t) { ul.appendChild(el('li', null, t)); });
          c.appendChild(ul);
          b.appendChild(c);
        });
        scrollLog();
        done();
      });
    }
    function showLock() {
      if (busy) return;
      bubble('q', AI.you, AI.full);
      think(function (done) {
        var b = bubble('ai hd-ai__msg--lock', '🔒 Higherd AI', AI.lock);
        var a = el('a', 'hd-ai__btn hd-ai__btn--p', AI.book + ' →');
        a.href = AI.contact;
        b.appendChild(a);
        scrollLog();
        done();
      });
    }
    function chip(label, fn, cls) {
      var b = el('button', 'hd-ai__btn' + (cls ? ' ' + cls : ''), label);
      b.type = 'button';
      b.disabled = busy;
      b.addEventListener('click', fn);
      chips.appendChild(b);
    }
    function renderChips() {
      chips.textContent = '';
      var next = AI.qs.filter(function (q) { return !asked[q[0]]; })[0];
      if (next) chip(next[1], function () { ask(next[1], next[0]); }, 'hd-ai__btn--p');
      else chip(AI.again, reset, 'hd-ai__btn--p');
      chip('🔒 ' + AI.full, showLock);
      chip(AI.jobs, showJobs);
    }
    function reset() {
      clearTimeout(timer);
      busy = false; asked = {};
      phone.classList.remove('is-writing');
      log.textContent = '';
      statusText.textContent = AI.listen;
      ask(AI.qs[0][1], 'reg');
    }
    cont.addEventListener('click', function () {
      cont.hidden = true; form.hidden = false; input.focus();
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (!q || busy) return;
      input.value = '';
      ask(q);
    });

    frame.parentNode.replaceChild(wrap, frame);
    // first answer appears as the phone scrolls into view
    asked.reg = true;
    bubble('q', AI.you, AI.qs[0][1]);
    var first = bubble('ai', 'Higherd AI', reduced ? AI.a.reg : '');
    renderChips();
    if (!reduced && 'IntersectionObserver' in window) {
      busy = true; renderChips();
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return;
        io.disconnect();
        phone.classList.add('is-writing');
        statusText.textContent = AI.writing;
        typeInto(first.querySelector('p'), AI.a.reg, function () {
          busy = false; phone.classList.remove('is-writing'); statusText.textContent = AI.ready; renderChips();
        });
      }, { threshold: .4 });
      io.observe(phone);
    } else first.querySelector('p').textContent = AI.a.reg;
  }

  function start() {
    document.documentElement.classList.add('hd-js');
    initAiPhone();
    if (reduced) document.documentElement.classList.add('hd-reduced');
    initUcLinks();
    Array.prototype.forEach.call(document.querySelectorAll('.r4-gallery-section'), initFlow);
    initProgress();
    initHotspots();
    var panels = document.querySelectorAll('[data-roi-model]');
    // the R4 script sets up the calculator first; wait for it
    var tries = 0;
    (function wait() {
      var ready = Array.prototype.every.call(panels, function (p) { return p.dataset.roiInitialized === 'true'; });
      if (ready || tries++ > 40) Array.prototype.forEach.call(panels, initRoi);
      else setTimeout(wait, 50);
    })();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
