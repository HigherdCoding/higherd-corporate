/* Events on every page, "Try your own" on the case pages, and the scenario context on the contact page.
   Rules: the business of a case never changes because of an answer. Nothing is sent unless an endpoint is configured,
   and "saved" / "sent" are only shown when the service has confirmed them. */
(function () {
  'use strict';
  var SITE = /*SITE*/{};
  var KEY = 'hg:scenario:' + SITE.business;
  function track(name, extra) {   // never pass free text, email addresses or scenario links to this function
    var ev = { event: name, site_family: SITE.business, locale: SITE.locale };
    for (var k in extra || {}) ev[k] = extra[k];
    (window.dataLayer = window.dataLayer || []).push(ev);
  }
  var store = { get: function (k) { try { return JSON.parse(sessionStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };

  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-ev]');
    if (!a || e.defaultPrevented) return;
    var x = {};
    if (a.dataset.evCase) x.case_id = a.dataset.evCase;
    if (a.dataset.evFrom) x.placement = a.dataset.evFrom;
    if (a.dataset.evTo) x.to_business = a.dataset.evTo;
    track(a.dataset.ev, x);
  });

  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }
  function by(list, id) { return list.filter(function (x) { return x.id === id; })[0]; }

  /* ---------- contact page: take the scenario over so nobody has to type it again ---------- */
  (function contact() {
    var form = document.querySelector('form[data-r4-contact]');
    if (!form) return;
    form.addEventListener('hg:sent', function () { track('solution_enquiry_submitted', { case_id: (saved() || {}).case_id }); });
    function saved() { return new URLSearchParams(location.search).get('scenario') === 'own' ? store.get(KEY) : null; }
    var s = saved();
    if (!s) return;
    var subject = document.getElementById('subject'), type = document.getElementById('requestType'), banner = document.getElementById('r4-contact-context');
    if (type) type.value = s.interest;
    if (subject) subject.value = s.summary;
    if (banner) {
      banner.hidden = false;
      banner.querySelector('p').textContent = SITE.ui.context + ' ' + s.summary;
      var back = banner.querySelector('a');
      back.hidden = false; back.href = s.path + '#try-your-own'; back.textContent = SITE.ui.back;
    }
  })();

  /* ---------- case page ---------- */
  var root = document.querySelector('[data-tryown]');
  if (!root) return;
  var D = JSON.parse(root.querySelector('[data-try-data]').textContent), U = D.ui, out = root.querySelector('[data-try-result]');
  var fields = {}, notice = root.querySelector('[data-try-notice]'), CASEKEY = 'hg:try:' + D.id, current, base = { case_id: D.id };
  root.querySelectorAll('[data-try]').forEach(function (f) { fields[f.dataset.try] = f; });

  function inputs() { return { role: fields.role.value, env: fields.env.value, problem: fields.problem.value, note: fields.note.value.trim() }; }
  function valid(v) { return v && by(D.roles, v.role) && by(D.envs, v.env) && by(D.problems, v.problem); }
  function fill(v) { ['role', 'env', 'problem', 'note'].forEach(function (k) { fields[k].value = v[k] || ''; }); }

  function compose(v) {
    var r = by(D.roles, v.role), en = by(D.envs, v.env), p = by(D.problems, v.problem);
    function put(t) { return t.replace('{party}', en.party).replace('{check}', en.check); }
    return { role: r.name, env: en.name, problem: p.name, note: v.note || '', line: r.line, focus: r.focus, approach: p.approach,
      steps: p.steps.map(function (s) { return s.map(put); }), outputs: p.outputs, measures: p.measures, assume: p.assume, dims: p.dims };
  }

  function list(items) { var u = el('ul'); items.forEach(function (x) { u.appendChild(el('li', '', x)); }); return u; }
  function render(r) {
    current = r;
    out.textContent = '';
    out.appendChild(el('p', 'hg-try__kind', U.kind));
    out.appendChild(el('h3', 'hg-try__t', r.problem));
    out.appendChild(el('p', 'hg-try__sub', r.role + ' · ' + r.env));
    var ap = el('div', 'hg-try__approach'); ap.appendChild(el('h4', '', U.approach)); ap.appendChild(el('p', '', r.approach)); ap.appendChild(el('p', 'hg-try__line', r.line)); out.appendChild(ap);
    var blocks = {
      steps: function (b) {
        var o = el('ol', 'hg-try__steps');
        r.steps.forEach(function (s) {
          var li = el('li'); li.appendChild(el('strong', '', s[0]));
          var d = el('dl');
          [[U.who, s[1]], [U.rec, s[2]]].forEach(function (x) { var w = el('div'); w.appendChild(el('dt', '', x[0])); w.appendChild(el('dd', '', x[1])); d.appendChild(w); });
          li.appendChild(d); o.appendChild(li);
        });
        b.appendChild(o);
      },
      outputs: function (b) { b.appendChild(list(r.outputs)); },
      measures: function (b) { b.appendChild(list(r.measures)); }
    };
    var names = { steps: U.steps, outputs: U.outputs, measures: U.measures }, wrap = el('div', 'hg-try__blocks');
    [r.focus].concat(['steps', 'outputs', 'measures'].filter(function (k) { return k !== r.focus; })).forEach(function (k, i) {
      var b = el('div', 'hg-try__block hg-try__block--' + k + (i ? '' : ' is-focus'));
      if (!i) b.appendChild(el('span', 'hg-try__tag', U.focus));
      b.appendChild(el('h4', '', names[k])); blocks[k](b); wrap.appendChild(b);
    });
    out.appendChild(wrap);
    if (D.dims.length) {
      var dm = el('div', 'hg-try__dims'); dm.appendChild(el('h4', '', U.dims)); var ul = el('ul');
      D.dims.forEach(function (d) { ul.appendChild(el('li', r.dims.indexOf(d[0]) >= 0 ? 'is-on' : '', d[1])); });
      dm.appendChild(ul); dm.appendChild(el('p', '', U.dimsnote)); out.appendChild(dm);
    }
    var as = el('div', 'hg-try__assume'); as.appendChild(el('h4', '', U.assume)); as.appendChild(list(r.assume));
    if (r.note) { as.appendChild(el('h4', '', U.yours)); as.appendChild(el('p', '', r.note)); }
    out.appendChild(as);
  }

  function update(kind) {
    var v = inputs();
    render(compose(v)); store.set(CASEKEY, v);
    if (kind) track('customization_changed', { case_id: D.id, field: kind, value: kind === 'note' ? undefined : v[kind] });
    reset_save();
  }
  root.querySelector('[data-try-form]').addEventListener('change', function (e) { if (e.target.dataset.try) { notice.hidden = true; update(e.target.dataset.try); } });
  fields.note.addEventListener('input', function () { render(compose(inputs())); store.set(CASEKEY, inputs()); });
  root.querySelector('[data-try-form]').addEventListener('submit', function (e) { e.preventDefault(); });
  root.querySelector('[data-try-reset]').addEventListener('click', function () { fill(D.start); notice.hidden = true; update('reset'); });

  root.querySelector('[data-try-discuss]').addEventListener('click', function () {
    var sum = [D.title, current.role, current.env, current.problem].join(' · ') + (current.note ? ' · ' + current.note : '');
    store.set(KEY, { case_id: D.id, interest: D.interest, path: location.pathname, summary: sum });
    track('solution_enquiry_started', base);
  });

  /* ---------- save & email ---------- */
  var save = root.querySelector('[data-try-save]'), status = root.querySelector('[data-try-status]'), retry = root.querySelector('[data-try-retry]');
  var btn = save.querySelector('[type=submit]'), mail = save.elements.email, busy = false, last = null;
  function say(t, bad) { status.textContent = t; status.hidden = !t; status.classList.toggle('is-bad', !!bad); }
  function reset_save() { if (!D.endpoint) return; last = null; retry.hidden = true; say(''); }
  function uid() { return window.crypto && crypto.randomUUID ? crypto.randomUUID() : 'r' + Date.now() + Math.random().toString(16).slice(2); }
  function call(body) {
    return fetch(D.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); });
  }
  function lock(on) { busy = on; btn.disabled = on; retry.disabled = on; }
  function mailstate(r) {
    if (r.email === 'delivered') { say(U.delivered + ' ' + mail.value.trim() + '.'); track('scenario_email_accepted', base); track('scenario_email_delivered', base); retry.hidden = true; }
    else if (r.email === 'accepted') { say(U.accepted + ' ' + mail.value.trim() + '.'); track('scenario_email_accepted', base); retry.hidden = true; }
    else { say(U.mailfail, true); track('scenario_email_failed', base); retry.hidden = false; }
  }
  function okmail() {
    var ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail.value.trim());
    mail.setAttribute('aria-invalid', String(!ok));
    if (!ok) { say(U.bademail, true); mail.focus(); }
    return ok;
  }
  function resend() {
    if (busy || !okmail()) return;
    lock(true); say(U.saving); track('scenario_email_requested', base);
    call({ action: 'email', scenarioId: last.id, email: mail.value.trim(), requestId: last.request })
      .then(mailstate, function () { mailstate({}); }).then(function () { lock(false); });
  }
  if (D.endpoint) {
    save.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      if (last && last.id) { if (!retry.hidden) resend(); return; }        // already saved: never a second copy
      if (!okmail()) return;
      last = last || { request: uid() };                                    // the same id on every retry, so the service can ignore duplicates
      lock(true); say(U.saving); track('scenario_save_requested', base);
      call({ action: 'save', requestId: last.request, email: mail.value.trim(), snapshot: {
        version: D.version, caseId: D.id, caseTitle: D.title, business: D.business, locale: D.locale, page: location.origin + location.pathname,
        createdAt: new Date().toISOString(), inputs: inputs(), result: current } })
        .then(function (r) {
          if (!r || !r.saved || !r.id) throw new Error('not saved');
          last.id = r.id; track('scenario_saved', base); track('scenario_email_requested', base); mailstate(r);
        })
        .catch(function () { say(U.savefail, true); })
        .then(function () { lock(false); });
    });
    retry.addEventListener('click', resend);
  }

  /* ---------- start: saved link > choices of this visit > the example ---------- */
  var here = store.get(CASEKEY), token = (location.hash.match(/^#scenario=([\w-]{16,200})$/) || [])[1];
  if (valid(here)) fill(here);
  render(compose(inputs()));
  if (token) {
    history.replaceState(null, '', location.pathname + location.search + '#try-your-own');   // the link does not stay in the address bar
    root.scrollIntoView();
    var gone = function () { notice.textContent = U.expired; notice.hidden = false; };
    if (!D.endpoint) gone();
    else call({ action: 'restore', token: token, caseId: D.id }).then(function (r) {
      var s = r && r.snapshot;
      if (!s || s.caseId !== D.id || s.business !== D.business || !s.result) return gone();
      if (valid(s.inputs)) { fill(s.inputs); store.set(CASEKEY, s.inputs); }
      render(s.result);                                                      // exactly the saved version, even if our texts have changed since
      notice.textContent = U.restored + ' ' + new Date(s.createdAt).toLocaleDateString(D.locale === 'de' ? 'de-DE' : 'en-GB') + '.';
      notice.hidden = false; track('saved_scenario_reopened', base);
    }, gone);
  }

  if ('IntersectionObserver' in window) {
    var seen = function (node, name, th) {
      var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); track(name, base); } }, { threshold: th });
      io.observe(node);
    };
    seen(root.querySelector('[data-try-form]'), 'customizer_viewed', .3);
    seen(out, 'solution_preview_viewed', .2);
  }
})();
