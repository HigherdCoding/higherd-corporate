"""Builds www.higherd.de (Revision 4) into docs/.

    python build.py                      rebuild docs/ from r4/
    python build.py --import <bundle>    first copy a new handover bundle
                                         (the extracted Higherd_Website_DE_EN folder)
                                         into r4/ and convert its images into docs/assets/

German stays at the root, English under /en/. Page files come from the R4
handover (r4/pages/DE, r4/pages/EN) and keep their design, copy and scripts;
this script only turns them into the canonical routes of r4/sitemap.json,
points them at the optimised images and adds canonical / hreflang tags,
redirects for retired addresses, a 404 page, sitemap.xml and robots.txt.

Privacy and Terms are only published when their approved text exists in
r4/legal/<privacy|terms>.<de|en>.html (the body that replaces the placeholder
<main>). Until then the pages and their footer links are left out.
"""
import html
import io
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
R4 = os.path.join(ROOT, 'r4')
OUT = os.path.join(ROOT, 'docs')
KEEP = {'assets', 'CNAME', '.nojekyll'}


def read(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


# ---------------------------------------------------------------- import
def import_bundle(bundle):
    from PIL import Image

    for sub in ('pages', 'handover', 'sources'):
        shutil.rmtree(os.path.join(R4, sub), ignore_errors=True)
    for lang in ('DE', 'EN'):
        shutil.copytree(os.path.join(bundle, lang), os.path.join(R4, 'pages', lang))
    shutil.copytree(os.path.join(bundle, 'handover'), os.path.join(R4, 'handover'))
    shutil.copytree(os.path.join(bundle, 'sources'), os.path.join(R4, 'sources'))
    for f in ('README.md', 'START_HERE_EN.md', 'page-index.json'):
        if os.path.exists(os.path.join(bundle, f)):
            shutil.copy(os.path.join(bundle, f), os.path.join(R4, f))
    shutil.copy(os.path.join(bundle, 'sources', 'revision4', 'sitemap.json'), os.path.join(R4, 'sitemap.json'))

    src, dst = os.path.join(bundle, 'assets'), os.path.join(OUT, 'assets')
    favicon = os.path.join(dst, 'favicon.svg')
    keep_icon = read(favicon) if os.path.exists(favicon) else None
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    if keep_icon:
        write(favicon, keep_icon)
    names = {}
    for name in sorted(os.listdir(src)):
        path = os.path.join(src, name)
        base, ext = os.path.splitext(name)
        ext = ext.lower()
        if ext in ('.png', '.jpg', '.jpeg') and os.path.getsize(path) > 120_000:
            im = Image.open(path)
            im.load()
            if im.mode not in ('RGB', 'RGBA'):
                im = im.convert('RGBA' if 'transparency' in im.info or im.mode in ('LA', 'P') else 'RGB')
            if im.width > 2560:
                im = im.resize((2560, round(im.height * 2560 / im.width)), Image.LANCZOS)
            # screenshots and models (PNG) keep more detail than photographs
            im.save(os.path.join(dst, base + '.webp'), 'WEBP', quality=90 if ext == '.png' else 84, method=6)
            names[name] = base + '.webp'
        else:
            shutil.copy(path, os.path.join(dst, name))
            names[name] = name
    write(os.path.join(R4, 'asset-names.json'), json.dumps(names, indent=1, sort_keys=True) + '\n')
    total = sum(os.path.getsize(os.path.join(dst, n)) for n in os.listdir(dst))
    print('imported %d assets, %.1f MB' % (len(names), total / 1e6))


# ---------------------------------------------------------------- build
# ---------------------------------------------------------------- Higherd sites menu
# The same menu as on hi-gherd.com and job-export.com: the three sites plus Log in and Book a demo.
SITES = {
    'DE': dict(label='Higherd Websites', workforce='Workforce Software', wf='https://hi-gherd.com/de/', projects='Projekte',
               here='Sie sind hier', people='Menschen und Jobs', soon='öffnet bald', login='Anmelden', demo='Demo buchen'),
    'EN': dict(label='Higherd sites', workforce='Workforce software', wf='https://hi-gherd.com/', projects='Projects',
               here='You are here', people='People and jobs', soon='opens soon', login='Log in', demo='Book a demo'),
}
CHEV = ('<svg class="hg-menu__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')


def sites_menu(s, lang, home):
    t = SITES[lang]
    acts = ('<div class="hg-menu__acts"><a href="%slogin/">%s</a><a class="hg-menu__demo" href="%sdemo/">%s</a></div>'
            % (t['wf'], t['login'], t['wf'], t['demo']))
    panel = ('<div class="hg-menu__panel"><ul class="hg-menu__list">'
             '<li><a class="hg-menu__item" href="%s"><b>%s</b><small>hi-gherd.com</small></a></li>'
             '<li><a class="hg-menu__item" href="%s" aria-current="true"><b>%s</b><small>higherd.de · %s</small></a></li>'
             '<li><span class="hg-menu__item hg-menu__item--soon"><b>%s</b><small>job-export.com · %s</small></span></li></ul>%s</div>'
             % (t['wf'], t['workforce'], home, t['projects'], t['here'], t['people'], t['soon'], acts))
    right = '<div class="hidden items-center gap-1 lg:flex">'
    if s.count(right) != 1:
        print('warning: header right side not found', lang)
        return s
    s = s.replace(right, right + '<details class="hg-menu hg-menu--site hg-menu--right"><summary>%s%s</summary>%s</details>'
                  % (t['label'], CHEV, panel), 1)
    mob = ('<div class="hg-mob"><p>%s</p><a href="%s">%s · hi-gherd.com</a><span>%s · job-export.com (%s)</span>%s</div>'
           % (t['label'], t['wf'], t['workforce'], t['people'], t['soon'], acts))
    s, n = re.subn(r'(<nav id="mobile-navigation"[^>]*>.*?)(</nav>)', lambda m: m.group(1) + mob + m.group(2), s, count=1, flags=re.S)
    if not n:
        print('warning: mobile navigation not found', lang)
    return s


def build():
    site = json.loads(read(os.path.join(ROOT, 'site.json')))
    sitemap = json.loads(read(os.path.join(R4, 'sitemap.json')))
    assets = json.loads(read(os.path.join(R4, 'asset-names.json')))
    origin = site['origin'].rstrip('/')

    legal_ok = {
        slug: all(os.path.exists(os.path.join(R4, 'legal', '%s.%s.html' % (slug, l))) for l in ('de', 'en'))
        for slug in ('privacy', 'terms')
    }
    pages = [p for p in sitemap['pages'] if p['slug'] not in legal_ok or legal_ok[p['slug']]]
    route = {p['slug']: p['route'].rstrip('/') + '/' for p in sitemap['pages']}
    route['home'] = '/'
    published = {p['slug'] for p in pages}

    def url(slug, lang):
        r = route[slug]
        return r if lang == 'DE' else '/en' + r

    # clean docs/ but keep the converted assets and the domain file
    for name in os.listdir(OUT):
        if name in KEEP:
            continue
        p = os.path.join(OUT, name)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)

    slugs = '|'.join(sorted(map(re.escape, route), key=len, reverse=True))
    rel_link = re.compile(r'(?<![\w/.-])(' + slugs + r')\.html')
    lang_link = re.compile(r'\.\./(DE|EN)/(' + slugs + r')\.html')
    asset_ref = re.compile(r'\.\./assets/([A-Za-z0-9_.-]+)')
    legal_links = re.compile(r'<a\b[^>]*href="(privacy|terms)\.html"[^>]*>.*?</a>', re.S)

    refine = read(os.path.join(R4, 'refine.css'))  # visual polish on top of the R4 styles
    refine += '\n' + read(os.path.join(R4, 'interact.css'))
    refine += '\n' + read(os.path.join(R4, 'sites-menu', 'menu.css'))
    menu_js = read(os.path.join(R4, 'sites-menu', 'menu.js'))
    # home: film strip of use cases + "explore use cases / book a call" after "Higherd in Aktion";
    # film.js also adds the small film strip on the footer social icon of every page
    demos_dir = os.path.join(R4, 'home-demos')
    refine += '\n' + read(os.path.join(demos_dir, 'home-demos.css'))
    sys.path.insert(0, os.path.join(R4, 'try-own'))
    sys.path.insert(0, R4)
    from PIL import Image
    import photo_rights  # concept pictures in place of photos without a documented right of use
    import tryown  # "Try your own", the carousel cards and the quiet links (shared with hi-gherd.com)
    refine += '\n' + tryown.css()
    case_page = {i: c['slug'] for i, c in tryown.CASES.items() if c['biz'] == 'pi'}  # this site shows Project Intelligence only
    job_export = os.environ.get('HG_JOB_EXPORT') or site.get('jobExport')  # employer request page; None = "opens soon"
    film_js = read(os.path.join(demos_dir, 'film.js'))

    def film_frames(lang):
        return tryown.frames('pi', lang, lambda i: url(case_page[i], lang), '/assets/video/')

    os.makedirs(os.path.join(OUT, 'assets', 'video'), exist_ok=True)
    for f in os.listdir(demos_dir):
        if f.endswith(('.mp4', '.webp')):
            shutil.copy(os.path.join(demos_dir, f), os.path.join(OUT, 'assets', 'video', f))
    interact = read(os.path.join(R4, 'interact.js'))  # workflow rail, hotspots, ROI sliders

    # Dropi, the Higherd customer assistant (same files as job-export.com): one tip per page,
    # the ways on this site first, other Higherd sites only as the fallback
    refine += '\n' + read(os.path.join(R4, 'dropi', 'dropi.css'))
    dropi_js = read(os.path.join(R4, 'dropi', 'dropi.js'))
    dropi_cfg = json.loads(read(os.path.join(R4, 'dropi', 'dropi.json')))
    shutil.copy(os.path.join(R4, 'dropi', 'dropi.webp'), os.path.join(OUT, 'assets', 'dropi.webp'))

    def dropi(slug, lang):
        d, e = dropi_cfg[lang], html.escape
        tip = d['tips'].get(slug, d['default_tip'])
        img = '<img src="/assets/dropi.webp" alt="" width="%d" height="%d">'
        routes = ''.join('<li><a href="%s" data-dropi-route="%s">%s</a></li>' % (url(r['slug'], lang), r['slug'], e(r['label']))
                         for r in d['routes'] if r['slug'] in published)
        other = ''.join('<li><a href="%s" target="_blank" rel="noopener" data-dropi-route="%s">%s</a></li>'
                        % (e(o['href']), e(o['href']), e(o['label'])) for o in d['elsewhere'] if o.get('live'))
        more = '<p class="dropi__more">%s</p><ul class="dropi__else">%s</ul>' % (e(d['more']), other) if other else ''
        return ('<div class="dropi" data-dropi data-page="%s" hidden>'
                '<div class="dropi__panel" id="dropi-panel" role="dialog" aria-labelledby="dropi-title" hidden>'
                '<button class="dropi__x" type="button" data-dropi-close aria-label="%s">×</button>'
                '<div class="dropi__head">%s<p class="dropi__title" id="dropi-title">%s</p></div>'
                '<p class="dropi__text">%s</p><ul class="dropi__routes">%s</ul>%s</div>'
                '<div class="dropi__bubble" role="status" hidden>'
                '<button class="dropi__tip" type="button" data-dropi-open>%s<strong>%s →</strong></button>'
                '<button class="dropi__x" type="button" data-dropi-quiet aria-label="%s">×</button></div>'
                '<button class="dropi__btn" type="button" aria-controls="dropi-panel" aria-expanded="false" aria-label="%s">%s</button>'
                '</div>') % (slug, e(d['close']), img % (38, 48), e(d['hello']), e(tip), routes, more,
                             e(tip), e(d['show']), e(d['quiet']), e(d['open']), img % (64, 81))

    def roi_model(lang):
        """The full ROI calculator block from the Workforce & Matching Performance page."""
        s = read(os.path.join(R4, 'pages', lang, 'workforce-matching-performance.html'))
        start = s.rindex('<div', 0, s.index('id="roi-model"'))
        depth, i = 0, start
        for m in re.finditer(r'<(/?)div\b', s[start:]):
            depth += -1 if m.group(1) else 1
            if depth == 0:
                return s[start:start + m.start()] + '</div>'
        raise ValueError('ROI calculator not closed in ' + lang)

    for lang in ('DE', 'EN'):
        for p in pages:
            s = read(os.path.join(R4, 'pages', lang, p['slug'] + '.html'))
            s = re.sub(r'<!--.*?-->\s*', '', s, flags=re.S)  # capture comments (e.g. hosting notes)
            s = photo_rights.clear(s, p['slug'], lang, lambda f: Image.open(os.path.join(OUT, 'assets', assets[f])).size)
            # project pages stay with projects: links whose label does not say that they lead to workforce pages
            if p['slug'] in ('project-intelligence', 'project-management'):
                head, main = s.split('<main', 1)
                for old, new, label in (('ai-complex-projects.html', 'signature-plan-process.html', 'Higherd AI'),
                                        ('strategic-personal-planning.html', 'signature-plan-process.html', '02'),
                                        ('workforce-matching-performance.html', 'project-workflow-performance.html', '03'),
                                        ('workforce-matching-performance.html#outcome', 'project-workflow-performance.html#outcome', 'Assess the impact|Wirkung prüfen')):
                    main = re.sub(r'(<a\b[^>]*href=")%s("[^>]*>\s*(?:<[^>]+>\s*)*(?:%s))' % (re.escape(old), label), lambda m: m.group(1) + new + m.group(2), main)
                s = head + '<main' + main
            # main button of this site (brief of 17 Dec 2026)
            s = re.sub(r'(<a\b[^>]*href="contact\.html"[^>]*>\s*)(?:Get Started|Gespräch anfragen)(?=\s*<)', lambda m: m.group(1) + ('Discuss Your Project' if lang == 'EN' else 'Projekt besprechen'), s)

            # unpublished legal pages: drop their links rather than link to a placeholder
            s = legal_links.sub(lambda m: '' if not legal_ok[m.group(1)] else m.group(0), s)
            if p['slug'] in legal_ok:
                body = read(os.path.join(R4, 'legal', '%s.%s.html' % (p['slug'], lang.lower())))
                s = re.sub(r'<main\b.*?</main>', lambda m: body, s, count=1, flags=re.S)

            if p['slug'] == 'business-impact':
                # show the working calculator here instead of the teaser that links to it
                s, n = re.subn(r'<aside class="higherd-roi higherd-roi--compact".*?</aside>',
                               lambda m: '<div class="hd-roi-host">' + roi_model(lang) + '</div>', s, count=1, flags=re.S)
                if not n:
                    print('warning: ROI teaser not found on business-impact', lang)
            if p['slug'] == 'home':
                i = s.find('id="product-preview"')
                end = -1
                if i >= 0:  # insert after the closing tag of the product-preview section
                    start, depth = s.rindex('<section', 0, i), 0
                    for m in re.finditer(r'<(/?)section\b[^>]*>', s[start:]):
                        depth += -1 if m.group(1) else 1
                        if depth == 0:
                            end = start + m.end()
                            break
                if end < 0:
                    print('warning: product-preview not found on home', lang)
                else:
                    s = s[:end] + read(os.path.join(demos_dir, lang + '.html')).replace('{{frames}}', film_frames(lang)) + s[end:]
                # hero: the UC05 demo video instead of the rail photo (muted loop, no player bar; click or Enter/Space pauses)
                label = {'DE': ('Demo: Gleiche Pläne. Andere Anforderungen.', 'Illustratives Demo · Beispieldaten'),
                         'EN': ('Demo: Same plans. Different requirements.', 'Illustrative demo · sample data')}[lang]
                hero_video = ('<video class="hd-hero-video" autoplay muted loop playsinline disablepictureinpicture preload="metadata" '
                              'tabindex="0" onclick="this.paused?this.play():this.pause()" '
                              'onkeydown="if(event.key===\'Enter\'||event.key===\' \'){event.preventDefault();this.click()}" '
                              'poster="/assets/video/uc05-poster.webp" aria-label="%s" data-media-role="hero">'
                              '<source src="/assets/video/uc05-demo.mp4" type="video/mp4"></video>'
                              '<div class="r4-inline-caption"><span class="media-truth">%s</span></div>') % label
                s, n = re.subn(r'<img\b[^>]*data-media-role="hero"[^>]*>\s*<div class="r4-inline-caption">.*?</div>',
                               lambda m: hero_video, s, count=1, flags=re.S)
                if not n:
                    print('warning: hero image not found on home', lang)
                s = s.replace('<section class="relative overflow-hidden bg-[#f5f5f7]" data-site-section="1">',
                              '<section class="relative overflow-hidden hd-hero" data-site-section="1">', 1)
                if 'hd-hero"' not in s:
                    print('warning: hero section not found on home', lang)
            s = s.replace('</body>', '<script>%s</script></body>' % interact.replace('</', '<\\/'), 1)
            n = 0 if lang == 'EN' else 1
            reel = json.dumps([{'id': c['media'], 'href': url(c['slug'], lang), 'title': html.escape(c['title'][n])}
                               for c in tryown.CASES.values() if c['biz'] == 'pi'], ensure_ascii=False)
            for cid, slug in case_page.items():
                if slug == p['slug']:
                    # an enquiry from a PI case stays a PI enquiry
                    s = s.replace('contact.html?interest=project-management', 'contact.html?interest=project-intelligence')
                    s = tryown.insert(s, cid, lang, 'higherd.de', url('contact', lang), site.get('scenarioFlow'))
            s = s.replace('<footer', tryown.elsewhere('pi', lang, job_export) + '<footer', 1)
            s = s.replace('</body>', '<script>%s</script></body>' % tryown.js('pi', lang), 1)
            s = s.replace('</body>', '<script>%s</script></body>' % film_js.replace('/*CASES*/[]', reel).replace('</', '<\\/'), 1)
            s = s.replace('</body>', '%s<script>%s</script></body>' % (dropi(p['slug'], lang), dropi_js.replace('</', '<\\/')), 1)
            s = sites_menu(s, lang, url('home', lang))
            s = s.replace('</body>', '<script>%s</script></body>' % menu_js.replace('</', '<\\/'), 1)

            s = asset_ref.sub(lambda m: '/assets/' + assets[m.group(1)], s)
            s = lang_link.sub(lambda m: url(m.group(2), m.group(1)), s)
            s = rel_link.sub(lambda m: url(m.group(1), lang), s)

            if p['slug'] == 'contact' and site.get('leadFlow'):
                # enquiries go to the Power Automate lead flow instead of a prepared email
                s = s.replace('action="mailto:info@higherd.de" method="post" enctype="text/plain"',
                              'action="%s" method="post"' % html.escape(site['leadFlow']), 1)
                s = s.replace('>Prepare enquiry</button>', '>Send enquiry</button>', 1)
                s = s.replace('>Anfrage vorbereiten</button>', '>Anfrage senden</button>', 1)
                s = s.replace('</body>', '<script>%s</script></body>' % read(os.path.join(R4, 'lead-form.js')), 1)
                if 'action="mailto:' in s:
                    print('warning: contact form not switched in', lang)

            robots = 'index, follow' if site.get('index') else 'noindex'
            s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="%s">' % robots, s, count=1)
            seo = ('<link rel="canonical" href="{o}{me}"><link rel="alternate" hreflang="de" href="{o}{de}">'
                   '<link rel="alternate" hreflang="en" href="{o}{en}"><link rel="alternate" hreflang="x-default" href="{o}{de}">'
                   '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">'
                   '<style id="higherd-refine">' + refine.replace('{', '{{').replace('}', '}}') + '</style>').format(
                o=origin, me=url(p['slug'], lang), de=url(p['slug'], 'DE'), en=url(p['slug'], 'EN'))
            s = s.replace('</head>', seo + '</head>', 1)
            root = url('home', lang)
            s = s.replace('</head>', tryown.jsonld(origin, root, url(p['slug'], lang)[len(root):], lang, s) + '</head>', 1)

            leftover = re.findall(r'(?<![\w/.:-])[a-z-]+\.html', re.sub(r'<script\b.*?</script>', '', s, flags=re.S))
            if leftover:
                print('warning: unresolved links in %s/%s: %s' % (lang, p['slug'], sorted(set(leftover))))
            write(os.path.join(OUT, url(p['slug'], lang).strip('/'), 'index.html'), s)

    # retired addresses → canonical pages (both languages)
    aliases = dict(sitemap.get('aliases', {}))
    aliases['/our-work/projects'] = '/our-work'
    for old, new in aliases.items():
        for lang in ('DE', 'EN'):
            pre = '' if lang == 'DE' else '/en'
            target = pre + new.rstrip('/') + '/'
            write(os.path.join(OUT, (pre + old).strip('/'), 'index.html'),
                  '<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                  '<title>Higherd</title><link rel="canonical" href="%s%s"><meta http-equiv="refresh" content="0; url=%s">'
                  '</head><body><p><a href="%s">%s</a></p></body></html>\n'
                  % (lang.lower(), origin, target, target, target,
                     'Weiter zur Seite' if lang == 'DE' else 'Continue to the page'))

    write(os.path.join(OUT, '404.html'), '''<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Seite nicht gefunden | Higherd</title><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#fff;color:#0f172a;font:16px/1.6 Inter,system-ui,sans-serif;text-align:center;padding:24px}
h1{font-size:32px;margin:0 0 8px}p{color:#475569;margin:0 0 24px}a{display:inline-block;margin:4px;padding:12px 22px;border-radius:12px;background:#4f46e5;color:#fff;text-decoration:none;font-weight:600}a+a{background:#fff;color:#4f46e5;border:1px solid #4f46e5}</style>
</head><body><main><h1>Seite nicht gefunden</h1><p>Page not found</p><a href="/">Zur Startseite</a><a href="/en/">Home (EN)</a></main></body></html>
''')

    if site.get('index'):
        urls = ''.join('<url><loc>%s%s</loc></url>\n' % (origin, url(p['slug'], l)) for p in pages for l in ('DE', 'EN'))
        write(os.path.join(OUT, 'sitemap.xml'), '<?xml version="1.0" encoding="UTF-8"?>\n'
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
        write(os.path.join(OUT, 'robots.txt'), 'User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % origin)

    for f, _ in photo_rights.SWAP.values():  # kept in the git history until cleared
        p = os.path.join(OUT, 'assets', assets[f])
        if os.path.exists(p):
            os.remove(p)
    print('built %d pages x 2 languages, %d redirects%s' % (
        len(pages), len(aliases) * 2,
        '' if all(legal_ok.values()) else '; legal pages held back: ' + ', '.join(k for k, v in legal_ok.items() if not v)))


# ---------------------------------------------------------------- export under a sub-address
def export(dst, base):
    """Copies the built site into dst for serving under base (e.g. /site on hi-gherd.com):
    every root-relative link (/, /en/, /assets/…) gets the base in front. The domain file,
    404 page, sitemap and robots stay with www.higherd.de."""
    base = '/' + base.strip('/')
    tops = sorted((n for n in os.listdir(OUT) if n not in ('CNAME', '.nojekyll', '404.html', 'sitemap.xml', 'robots.txt')),
                  key=len, reverse=True)
    # a known top-level folder after a quote, or a bare "/" as a link target (not split('/') in scripts)
    root_ref = re.compile(r'''(["'(]|url=)/(?=(?:%s)(?:[/"'?#)]|$))|(href=["']|url=)/(?=["'])''' % '|'.join(map(re.escape, tops)))
    shutil.rmtree(dst, ignore_errors=True)
    n = 0
    for name in tops:
        src = os.path.join(OUT, name)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, name))
        else:
            os.makedirs(dst, exist_ok=True)
            shutil.copy(src, os.path.join(dst, name))
    for folder, _, files in os.walk(dst):
        for f in files:
            if f.endswith('.html'):
                p = os.path.join(folder, f)
                write(p, root_ref.sub(lambda m: (m.group(1) or m.group(2)) + base + '/', read(p)))
                n += 1
    print('exported %d pages to %s under %s/' % (n, dst, base))


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--import':
        import_bundle(os.path.abspath(sys.argv[2]))
    build()
    if len(sys.argv) == 5 and sys.argv[1] == '--export':
        export(os.path.abspath(sys.argv[2]), sys.argv[4] if sys.argv[3] == '--base' else '/site')
