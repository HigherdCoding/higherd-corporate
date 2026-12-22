"""Try your own: renders the customization section, the carousel cards and the quiet links to the other businesses.
Used by build.py (higherd.de) and by the hi-gherd.com builder, so both sites behave the same."""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import BANK, CASES, DIMS, RESULT_VERSION, UI  # noqa: E402

BIZ = {'pi': 'project-intelligence', 'wi': 'workforce-intelligence'}


def tr(x, i):
    """Turns every (EN, DE) pair inside x into one language."""
    if isinstance(x, tuple) and len(x) == 2 and all(isinstance(v, str) for v in x):
        return x[i]
    if isinstance(x, tuple) and len(x) == 2 and all(isinstance(v, tuple) for v in x) and all(isinstance(v, str) for w in x for v in w):
        return x[i]
    if isinstance(x, dict):
        return {k: tr(v, i) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tr(v, i) for v in x]
    return x


def step(st, i):
    return [st[0][i], st[1][i], st[2][i]]


def text(name, lang):
    return UI[name][0 if lang == 'EN' else 1]


def data(cid, lang, site, contact, endpoint):
    i, c = (0 if lang == 'EN' else 1), CASES[cid]
    bank = BANK[c['biz']]
    probs = []
    for pid in c['problems']:
        p = next(q for q in bank['problems'] if q['id'] == pid)
        probs.append(dict(id=pid, name=p['name'][i], approach=p['approach'][i], steps=[step(s, i) for s in p['steps']], dims=p.get('dims', []),
                          outputs=[o[i] for o in p['outputs']], measures=[o[i] for o in p['measures']], assume=[o[i] for o in p['assume']]))
    return dict(v=1, version=RESULT_VERSION, id=cid, business=c['biz'], site=site, locale=lang.lower(), title=c['name'][i],
                start=dict(role=c['role'], env=c['env'], problem=c['problem']), roles=tr(bank['roles'], i), envs=tr(bank['envs'], i), problems=probs,
                dims=[[d, n[i]] for d, n in DIMS] if c['biz'] == 'wi' else [], contact=contact, interest=BIZ[c['biz']], endpoint=endpoint,
                ui={k: v[i] for k, v in UI.items()})


def section(cid, lang, site, contact, endpoint=None):
    t, d = (lambda k: html.escape(text(k, lang))), data(cid, lang, site, contact, endpoint)
    def sel(key, opts):
        o = ''.join('<option value="%s"%s>%s</option>' % (x['id'], ' selected' if x['id'] == d['start'][key] else '', html.escape(x['name'])) for x in opts)
        return '<label class="hg-try__f"><span>%s</span><select data-try="%s" autocomplete="off">%s</select></label>' % (t(key), key, o)
    off = '' if endpoint else ' disabled'
    return ('<section id="try-your-own" class="hg-try" data-tryown data-case="%s" data-business="%s" aria-labelledby="try-title"><div class="hg-try__in">'
            '<header class="hg-try__head"><h2 id="try-title">%s</h2><p>%s</p></header><noscript><p class="hg-try__msg">%s</p></noscript>'
            '<p class="hg-try__msg" data-try-notice role="status" hidden></p>'
            '<div class="hg-try__grid"><form class="hg-try__panel" data-try-form novalidate>%s%s%s'
            '<label class="hg-try__f"><span>%s <small>(%s)</small></span><textarea data-try="note" rows="3" maxlength="400" autocomplete="off" aria-describedby="try-note-help"></textarea></label>'
            '<p class="hg-try__help" id="try-note-help">%s</p><button type="button" class="hg-try__link" data-try-reset>%s</button></form>'
            '<div class="hg-try__result" data-try-result aria-live="polite"></div></div>'
            '<div class="hg-try__next"><form class="hg-try__save" data-try-save novalidate><h3>%s</h3><p>%s</p>'
            '<div class="hg-try__row"><label class="hg-try__f"><span>%s</span><input type="email" name="email" autocomplete="email" required%s></label>'
            '<button type="submit" class="hg-try__btn"%s>%s</button></div><p class="hg-try__help">%s</p>'
            '<p class="hg-try__msg" data-try-status role="status"%s>%s</p><button type="button" class="hg-try__link" data-try-retry hidden>%s</button></form>'
            '<div class="hg-try__talk"><p>%s</p><a class="hg-try__btn hg-try__btn--ghost" data-try-discuss href="%s">%s</a></div></div>'
            '</div><script type="application/json" data-try-data>%s</script></section>') % (
        cid, d['business'], t('title'), t('lead'), t('noscript'), sel('role', d['roles']), sel('env', d['envs']), sel('problem', d['problems']),
        t('note'), t('opt'), t('notehelp'), t('reset'), t('savehead'), t('savetext'), t('email'), off, off, t('savehead'), t('privacy'),
        ' hidden' if endpoint else '', '' if endpoint else t('off'), t('retry'), t('discusstext'),
        html.escape('%s?interest=%s&from=%s&scenario=own' % (contact, d['interest'], cid)), t('discuss'), json.dumps(d, ensure_ascii=False).replace('</', '<\\/'))


def insert(s, cid, lang, site, contact, endpoint=None):
    """Puts the section under the solution views (before "next step") and a button to it at the top of the case."""
    i = s.index('id="next-step"')
    a = s.rindex('<section', 0, i)
    s = s[:a] + section(cid, lang, site, contact, endpoint) + s[a:]
    jump = '<p class="hg-try__jump"><a class="hg-try__btn" href="#try-your-own" data-ev="try_own_clicked" data-ev-case="%s" data-ev-from="case_page">%s</a></p>' % (cid, html.escape(text('ownbtn', lang)))
    s, n = re.subn(r'(<h1\b[^>]*>.*?</h1>(?:\s*<p\b[^>]*>.*?</p>)?)', lambda m: m.group(1) + jump, s, count=1, flags=re.S)
    assert n, 'h1 ' + cid
    return s


def frames(biz, lang, href, media):
    """The carousel cards of one business: image/video, title, one S-A-O paragraph and the two direct actions."""
    i, out = (0 if lang == 'EN' else 1), ''
    play = ('Play demo', 'Demo abspielen')[i]
    for cid, c in CASES.items():
        if c['biz'] != biz:
            continue
        e, u = html.escape, href(cid)
        ttl = e(c['title'][i])
        img = '<img src="%s%s-frame.webp" alt="" width="1440" height="810" loading="lazy" decoding="async">' % (media, c['media'])
        ev = 'data-ev-case="%s" data-ev-from="carousel"' % cid
        pic = ('<div class="hd-film__pic"><a class="hd-film__cover" href="%s" aria-label="%s: %s" data-ev="case_full_clicked" %s>%s</a>%s</div>'
               % (u, e(text('full', lang)), ttl, ev, img,
                  '<button class="hd-film__play" type="button" data-video="%s%s-demo.mp4" aria-label="%s: %s">%s · %s</button>' % (media, c['media'], play, ttl, play, c['video']) if c.get('video') else ''))
        sao = ' '.join('<b>%s:</b> %s' % (e(text(k, lang)), e(v)) for k, v in zip('sao', c['sao'][i]))
        out += ('<li class="hd-film__face"><div class="hd-film__stock">%s</div><div class="hd-film__text"><p class="hd-demo__tag">%s</p><h3 class="hd-demo__title">%s</h3>'
                '<p class="hd-demo__text">%s</p><p class="hd-demo__acts"><a class="hd-demos__btn hd-demos__btn--ghost" href="%s" aria-label="%s: %s" data-ev="case_full_clicked" %s>%s</a>'
                '<a class="hd-demos__btn hd-demos__btn--primary" href="%s#try-your-own" aria-label="%s: %s" data-ev="try_own_clicked" %s>%s</a></p></div></li>'
                % (pic, e(c['tag'][i]), ttl, sao, u, e(text('full', lang)), ttl, ev, e(text('full', lang)), u, e(text('ownbtn', lang)), ttl, ev, e(text('ownbtn', lang))))
    return out


def elsewhere(biz, lang, job_export=None):
    """Quiet links at the bottom of the page. The only place, with the menu, where a visitor can change business."""
    e = html.escape
    first = ('wi', 'https://hi-gherd.com/' + ('' if lang == 'EN' else 'de/')) if biz == 'pi' else ('pi', 'https://www.higherd.de/' + ('en/' if lang == 'EN' else ''))
    a = '<a href="%s" data-ev="business_switch" data-ev-to="%s">%s</a>' % (first[1], first[0], e(text(first[0], lang)))
    b = ('<a href="%s" data-ev="business_switch" data-ev-to="wm">%s</a>' % (e(job_export), e(text('wm', lang))) if job_export
         else '<span>%s (%s)</span>' % (e(text('wm', lang)), e(text('soon', lang))))
    return '<aside class="hg-else" aria-label="%s"><p>%s</p>%s%s</aside>' % (e(text('else_', lang)), e(text('else_', lang)), a, b)


HUB = {'higherd-way': ('higherd-way/', ('The Higherd Way', 'The Higherd Way')), 'solution': ('solutions/', ('Solutions', 'Lösungen')), 'solution-category': ('solutions/', ('Solutions', 'Lösungen')),
       'our-work': ('our-work/', ('Our Work', 'Unsere Arbeit')), 'business-impact': ('business-impact/', ('Business Impact', 'Business Impact'))}


def jsonld(origin, root, path, lang, s):
    """Organization on the home page, breadcrumbs on every other page. Only facts that are visible on the site."""
    if not path:
        d = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Higherd Solutions', 'url': origin + root,
             'sameAs': ['https://www.linkedin.com/company/82263184/', 'https://www.instagram.com/higherd_solutions/']}
    else:
        i, items = (0 if lang == 'EN' else 1), [('Higherd', root)]
        hub = HUB.get(path.split('/')[0])
        if hub and hub[0] != path:
            items.append((hub[1][i], root + hub[0]))
        h1 = re.search(r'<h1\b[^>]*>(.*?)</h1>', s, re.S)
        items.append((html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else path, root + path))
        d = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': n + 1, 'name': a, 'item': origin + b} for n, (a, b) in enumerate(items)]}
    return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False).replace('</', '<\\/')


def css():
    return open(os.path.join(HERE, 'tryown.css'), encoding='utf-8').read()


def js(biz, lang):
    s = open(os.path.join(HERE, 'tryown.js'), encoding='utf-8').read()
    u = {k: text(k, lang) for k in ('context', 'back')}
    return s.replace('/*SITE*/{}', json.dumps(dict(business=biz, locale=lang.lower(), ui=u), ensure_ascii=False)).replace('</', '<\\/')
