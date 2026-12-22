/* Higherd contact form → Power Automate lead flow (same flow as hi-gherd.com).
   Added to the R4 contact pages by build.py. The R4 context script still prefills
   interest and subject from ?interest, ?case, ?scenario and ?from first. */
(() => {
  const form = document.querySelector('form[data-r4-contact]');
  if (!form || !form.action.startsWith('https://')) return;
  const de = document.documentElement.lang.toLowerCase().startsWith('de');
  const T = de ? {
    name: 'Bitte geben Sie Ihren Namen ein.', company: 'Bitte geben Sie Ihr Unternehmen ein.',
    email: 'Bitte geben Sie eine gültige E-Mail-Adresse ein.', phone: 'Bitte geben Sie eine gültige Telefonnummer ein.',
    role: 'Bitte geben Sie Ihre Funktion ein.', requestType: 'Bitte wählen Sie ein Thema aus.',
    subject: 'Bitte schreiben Sie uns kurz, worum es geht.', sending: 'Wird gesendet…',
    failed: 'Die Anfrage konnte nicht gesendet werden. Bitte versuchen Sie es erneut oder schreiben Sie an info@higherd.de.',
    doneTitle: 'Vielen Dank!', done: 'Wir haben Ihre Anfrage erhalten und melden uns in Kürze.',
    source: 'Anfrage über higherd.de (DE)', from: 'Ausgangsseite',
  } : {
    name: 'Please enter your name.', company: 'Please enter your company name.',
    email: 'Please enter a valid email address.', phone: 'Please enter a valid phone number.',
    role: 'Please enter your role in the company.', requestType: 'Please choose what you are interested in.',
    subject: 'Please tell us how we can help.', sending: 'Sending…',
    failed: 'Something went wrong while sending. Please try again or write to info@higherd.de.',
    doneTitle: 'Thank you!', done: 'We have received your enquiry and will get back to you shortly.',
    source: 'Enquiry via higherd.de (EN)', from: 'Starting page',
  };
  // Interest values the lead flow already uses on hi-gherd.com
  const interest = {
    'project-management': 'Project Management', 'project-intelligence': 'Project Intelligence',
    'workforce-management': 'Workforce Management', 'workforce-intelligence': 'Workforce Intelligence',
    'not-sure-yet': 'Not sure yet',
  };
  const names = ['name', 'company', 'email', 'phone', 'role', 'requestType', 'subject'];
  const fields = names.map((n) => form.elements[n]).filter(Boolean);
  form.noValidate = true;

  const problem = (f) => {
    const v = f.value.trim();
    if (!v) return T[f.name];
    if (f.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return T.email;
    if (f.type === 'tel' && !/^[0-9 +()\/.-]{6,}$/.test(v)) return T.phone;
    return '';
  };
  const show = (f) => {
    const msg = problem(f);
    let err = document.getElementById(f.id + '-error');
    if (!err) {
      err = document.createElement('p');
      err.id = f.id + '-error';
      err.className = 'mt-1 text-xs font-medium';
      err.style.color = '#b42318';
      f.insertAdjacentElement('afterend', err);
    }
    err.textContent = msg;
    if (msg) { f.setAttribute('aria-invalid', 'true'); f.setAttribute('aria-describedby', err.id); }
    else { f.removeAttribute('aria-invalid'); f.removeAttribute('aria-describedby'); }
    return msg;
  };
  fields.forEach((f) => {
    f.required = true;
    f.addEventListener('blur', () => { if (f.value.trim()) show(f); });
    f.addEventListener('input', () => { if (f.hasAttribute('aria-invalid')) show(f); });
    f.addEventListener('change', () => { if (f.hasAttribute('aria-invalid')) show(f); });
  });

  const status = document.createElement('p');
  status.setAttribute('role', 'status');
  status.setAttribute('aria-live', 'polite');
  status.className = 'mt-4 text-sm font-medium';
  status.style.color = '#b42318';
  const button = form.querySelector('[type=submit]');
  button.parentElement.insertAdjacentElement('beforebegin', status);

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    status.textContent = '';
    const wrong = fields.filter(show);
    if (wrong.length) { wrong[0].focus(); return; }
    const v = (n) => form.elements[n].value.trim();
    const q = new URLSearchParams(location.search);
    const banner = document.getElementById('r4-contact-context');
    const context = banner && !banner.hidden ? banner.querySelector('p').textContent.trim() : '';
    const from = q.get('from');
    const label = button.textContent;
    button.disabled = true;
    button.textContent = T.sending;
    try {
      const r = await fetch(form.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          Name: v('name'), Company: v('company'), Email: v('email'), Phone: v('phone'), Role: v('role'),
          Interest: interest[v('requestType')] || 'Not sure yet',
          More: [v('subject'), '', T.source + (context ? ' · ' + context : ''),
                 /^\d{2}$/.test(from || '') ? T.from + ' ' + from : ''].filter((x, i) => x || i === 1).join('\n').trim(),
        }),
      });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const done = document.createElement('div');
      done.tabIndex = -1;
      done.className = 'mt-6 rounded-2xl border border-slate-200 bg-white p-6';
      done.innerHTML = '<p class="text-lg font-semibold text-slate-900"></p><p class="mt-2 text-sm text-slate-600"></p>';
      form.dispatchEvent(new Event('hg:sent')); // confirmed by the lead flow, counted in try-own/tryown.js
      done.children[0].textContent = T.doneTitle;
      done.children[1].textContent = T.done;
      form.hidden = true;
      form.insertAdjacentElement('afterend', done);
      done.focus();
    } catch {
      status.textContent = T.failed;
    } finally {
      button.disabled = false;
      button.textContent = label;
    }
  });
})();
