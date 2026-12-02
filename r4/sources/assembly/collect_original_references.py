#!/usr/bin/env python3
"""Read-only HTTP capture of the exact canonical website reference routes."""
import base64
import concurrent.futures
import copy
import datetime
import hashlib
import json
import mimetypes
import pathlib
import re
import threading
import urllib.error
import urllib.parse
import urllib.request

from lxml import etree, html

WORK = pathlib.Path('/workspace/scratch/1bbf4bea68cf')
ROOT = WORK / 'full-website/reference'
ROOT.mkdir(parents=True, exist_ok=True)
ORIGIN = 'https://hgwebsite.netlify.app'
SITEMAP = json.loads((WORK / 'full-website/sitemap.json').read_text())
PAGES = SITEMAP['pages']
CAPTURED = datetime.datetime.now(datetime.timezone.utc).isoformat()
EXCLUDE = {'script', 'style', 'template', 'noscript'}


def norm(value):
    return ' '.join((value or '').split())


def visible_text(el):
    return norm(' '.join(t for t in el.xpath('.//text()[not(ancestor::script) and not(ancestor::style) and not(ancestor::noscript)]')))


def fetch_url(url, timeout=25):
    try:
        request = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (website-reference-document-capture)'})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = response.read()
            return {'url':url, 'final_url':response.url, 'http_status':response.status,
                    'content_type':response.headers.get('Content-Type',''), 'data':data}
    except urllib.error.HTTPError as error:
        return {'url':url, 'final_url':error.url, 'http_status':error.code,
                'content_type':error.headers.get('Content-Type',''), 'data':error.read(), 'error':str(error)}
    except Exception as error:
        return {'url':url, 'http_status':None, 'data':b'', 'error':str(error)}


def inventory(doc, url):
    tree = doc.getroottree()
    xpath = tree.getpath
    body = doc.find('body')
    main = doc.find('.//main')
    if main is None:
        main = body if body is not None else doc

    def hidden(el):
        return [{'xpath':xpath(a), 'class':a.get('class'), 'hidden':a.get('hidden'), 'aria_hidden':a.get('aria-hidden')}
                for a in [el, *el.iterancestors()] if isinstance(a.tag,str) and
                ('hidden' in a.attrib or a.get('aria-hidden') == 'true' or 'hidden' in (a.get('class') or '').split())]

    def slots(container):
        result = []
        for el in container.iter():
            if not isinstance(el.tag,str) or el.tag in EXCLUDE or any(a.tag in EXCLUDE for a in el.iterancestors()):
                continue
            for field in ['text', 'tail']:
                value = getattr(el, field)
                if norm(value):
                    result.append({'xpath':xpath(el),'field':field,'tag':el.tag,'class':el.get('class'),
                                   'text':value,'normalized':norm(value),'hidden_context':hidden(el)})
        return result

    def images(container):
        return [{'xpath':xpath(el), 'src':el.get('src'), 'url':urllib.parse.urljoin(url,el.get('src','')),
                 'srcset':el.get('srcset'), 'alt':el.get('alt'), 'class':el.get('class'), 'style':el.get('style'),
                 'width':el.get('width'), 'height':el.get('height'),
                 'containers':[{'xpath':xpath(a),'tag':a.tag,'class':a.get('class'),'style':a.get('style')}
                               for a in list(el.iterancestors())[:3]]}
                for el in container.xpath('.//img')]

    def heading_rows(container):
        return [{'xpath':xpath(e),'tag':e.tag,'text':visible_text(e),'class':e.get('class')}
                for e in container.xpath('.//h1|.//h2|.//h3|.//h4')]

    all_sections = main.xpath('.//section')
    sections = [s for s in all_sections if not any(a.tag == 'section' and a in all_sections for a in s.iterancestors())]
    if not sections:
        sections = [e for e in main if isinstance(e.tag,str) and e.tag not in EXCLUDE]
    section_rows = []
    for index, section in enumerate(sections, 1):
        headings = heading_rows(section)
        section_rows.append({'index':index,'xpath':xpath(section),'tag':section.tag,'class':section.get('class'),
                             'label':headings[0]['text'] if headings else section.get('aria-label') or 'Section '+str(index),
                             'headings':headings,'text':visible_text(section),'text_slots':slots(section),'image_slots':images(section)})
    links = [{'xpath':xpath(e),'label':visible_text(e),'href':e.get('href'),
              'absolute_url':urllib.parse.urljoin(url,e.get('href','')),'class':e.get('class')}
             for e in doc.xpath('//a[@href]')]
    result = {'source_url':url,'captured_at':CAPTURED,'title':doc.xpath('string(//title)'),
              'h1':[visible_text(e) for e in main.xpath('.//h1')],
              'visibility_note':'SSR DOM inventory. Hidden navigation is retained and flagged; browser-computed visibility is not inferred.',
              'main_xpath':xpath(main),'sections':section_rows,'heading_outline':heading_rows(main),
              'main_text_slots':slots(main),'all_text_slots':slots(body if body is not None else doc),
              'image_slots':images(body if body is not None else doc),'main_image_slots':images(main),'links':links,
              'media_slots':[{'xpath':xpath(e),'tag':e.tag,'src':e.get('src'),'poster':e.get('poster'),'class':e.get('class')}
                             for e in doc.xpath('//video|//video/source|//iframe')],
              'inline_background_slots':[{'xpath':xpath(e),'style':e.get('style'),'class':e.get('class')}
                                         for e in doc.xpath('//*[@style]') if 'url(' in e.get('style','')]}
    for key, query in [('header','//body/header'),('footer','//body/footer')]:
        elements = doc.xpath(query)
        result[key] = {'xpath':xpath(elements[0]),'class':elements[0].get('class'),'text':visible_text(elements[0]),'text_slots':slots(elements[0])} if elements else None
    return result


def collect_page(page):
    folder = ROOT / page['slug']
    folder.mkdir(exist_ok=True)
    response = fetch_url(ORIGIN + page['route'])
    data = response.pop('data')
    raw = folder / 'original.html'
    raw.write_bytes(data)
    record = {**page, **response, 'captured_at':CAPTURED,'original_html':str(raw),'bytes':len(data),
              'available':False,'local_static_html':None,'inventory_json':None}
    if data and 'html' in response.get('content_type',''):
        try:
            doc = html.fromstring(data)
            inv = inventory(doc, response.get('final_url') or response['url'])
            record.update({'title':inv['title'],'h1':inv['h1'],'section_order':[{'index':s['index'],'label':s['label'],'xpath':s['xpath'],'class':s['class']} for s in inv['sections']],
                           'text_slots_count':len(inv['main_text_slots']),'image_slots_count':len(inv['main_image_slots'])})
            record['soft_404'] = any('404' == text or 'page could not be found' in text.lower() for text in inv['h1'])
            record['available'] = response['http_status'] == 200 and not record['soft_404']
            path = folder / 'inventory.json';path.write_text(json.dumps(inv,ensure_ascii=False,indent=2));record['inventory_json'] = str(path)
            (folder/'visible-copy.txt').write_text('\n\n'.join((str(s['index'])+'. '+s['label']+'\n'+s['text']) for s in inv['sections']))
            (folder/'response.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
        except Exception as error:
            record['parse_error'] = str(error)
    print(json.dumps({'stage':'page','slug':page['slug'],'status':record['http_status'],'available':record['available'],
                      'h1':record.get('h1'),'sections':len(record.get('section_order',[]))},ensure_ascii=False),flush=True)
    return record


priority = {'home':0,'engineering-recruiting':1,'project-management':2,'signature-plan-process':3,'contact':4}
ordered = sorted(PAGES,key=lambda p:priority.get(p['slug'],10+int(p['id'])))
records = []
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    for record in pool.map(collect_page,ordered):
        records.append(record)
        (ROOT/'manifest.partial.json').write_text(json.dumps({'captured_at':CAPTURED,'origin':ORIGIN,'pages':records},ensure_ascii=False,indent=2))
records.sort(key=lambda r:r['id'])

# Reuse the already captured original CSS, fonts, logo and common images.
assets = {}
old_manifest = WORK/'corrected-website/reference/asset-manifest.json'
if old_manifest.exists():
    for a in json.loads(old_manifest.read_text()):
        if a.get('local_path') and pathlib.Path(a['local_path']).exists() and a.get('status') == 'downloaded':
            assets[a['url']] = {**a,'reused':True}
jobs = {}
def add_asset(raw, base_url, kind):
    if not raw or raw.startswith(('data:','#','blob:')):
        return
    url = urllib.parse.urljoin(base_url,raw)
    if url not in assets:
        jobs.setdefault(url,{'url':url,'kind':kind})

for record in records:
    if not record['available']:
        continue
    doc = html.fromstring(pathlib.Path(record['original_html']).read_bytes())
    url = record.get('final_url') or record['url']
    for e in doc.xpath('//link[@rel="stylesheet"]'):
        add_asset(e.get('href'),url,'css')
    for e in doc.xpath('//img[@src]'):
        add_asset(e.get('src'),url,'image')
    for e in doc.xpath('//video[@poster]'):
        add_asset(e.get('poster'),url,'image')
    for e in doc.xpath('//*[@style]'):
        for u in re.findall(r'url\(["\x27]?(.*?)["\x27]?\)',e.get('style','')):
            add_asset(u,url,'css_asset')

def collect_asset(job):
    response = fetch_url(job['url'],40)
    data = response.pop('data')
    result = {**job,**response}
    if response['http_status'] == 200:
        ext = mimetypes.guess_extension(response.get('content_type','').split(';')[0]) or pathlib.Path(urllib.parse.urlsplit(job['url']).path).suffix or '.bin'
        file = ROOT/'_assets'/(hashlib.sha256(job['url'].encode()).hexdigest()[:20]+ext)
        file.parent.mkdir(exist_ok=True);file.write_bytes(data)
        result.update({'status':'downloaded','local_path':str(file),'bytes':len(data)})
    else:
        result['status']='error'
    return result

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for result in pool.map(collect_asset,jobs.values()):assets[result['url']]=result
jobs = {}
for asset in list(assets.values()):
    if asset.get('status') == 'downloaded' and ('text/css' in asset.get('content_type','') or asset.get('kind') == 'css'):
        css = pathlib.Path(asset['local_path']).read_text()
        for raw in re.findall(r'url\(["\x27]?(.*?)["\x27]?\)',css):
            add_asset(raw,asset['url'],'css_asset')
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for result in pool.map(collect_asset,jobs.values()):assets[result['url']]=result

def data_uri(url):
    asset = assets.get(url,{})
    if asset.get('status') != 'downloaded':
        return None
    mime = asset.get('content_type','').split(';')[0] or mimetypes.guess_type(asset['local_path'])[0] or 'application/octet-stream'
    return 'data:'+mime+';base64,'+base64.b64encode(pathlib.Path(asset['local_path']).read_bytes()).decode()

def embed_css(css_url):
    asset = assets.get(css_url,{})
    if asset.get('status') != 'downloaded':
        return None
    css = pathlib.Path(asset['local_path']).read_text()
    def replace(match):
        raw = match.group(1).strip().strip('"\'')
        if raw.startswith('data:'):
            return match.group(0)
        target = urllib.parse.urljoin(css_url,raw)
        uri = data_uri(target)
        return 'url("'+uri+'")' if uri else match.group(0)
    css = re.sub(r'url\(([^)]+)\)',replace,css)
    return 'data:text/css;base64,'+base64.b64encode(css.encode()).decode()

for record in records:
    if not record['available']:
        continue
    raw = pathlib.Path(record['original_html']).read_bytes()
    doc = html.fromstring(raw)
    url = record.get('final_url') or record['url']
    missing = []
    for e in doc.xpath('//link[@rel="stylesheet"]'):
        target=urllib.parse.urljoin(url,e.get('href',''));uri=embed_css(target)
        if uri:e.set('href',uri)
        else:missing.append(target)
    for e in doc.xpath('//img[@src]'):
        if e.get('src','').startswith('data:'):continue
        target=urllib.parse.urljoin(url,e.get('src',''));uri=data_uri(target)
        if uri:
            e.set('src',uri)
            # The original selected src is retained as an embedded bitmap; srcset
            # network alternatives must not override it during offline rendering.
            if e.get('srcset'):e.attrib.pop('srcset')
        else:missing.append(target)
        e.set('loading','eager')
    for e in doc.xpath('//video[@poster]'):
        target=urllib.parse.urljoin(url,e.get('poster',''));uri=data_uri(target)
        if uri:e.set('poster',uri)
        else:missing.append(target)
    for e in doc.xpath('//*[@style]'):
        def inline_replace(match):
            raw_url=match.group(1).strip().strip('"\'')
            target=urllib.parse.urljoin(url,raw_url);uri=data_uri(target)
            if not uri:missing.append(target)
            return 'url("'+uri+'")' if uri else match.group(0)
        e.set('style',re.sub(r'url\(([^)]+)\)',inline_replace,e.get('style','')))
    for e in doc.xpath('//script|//link[@rel="preload"]|//link[@rel="modulepreload"]'):
        parent=e.getparent()
        if parent is not None:parent.remove(e)
    for e in doc.xpath('//a[@href]'):
        if e.get('href'):e.set('href',urllib.parse.urljoin(url,e.get('href')))
    static=ROOT/record['slug']/'local-static.html'
    static.write_bytes(etree.tostring(doc,method='html',encoding='utf-8',doctype='<!DOCTYPE html>'))
    record.update({'local_static_html':str(static),'static_bytes':static.stat().st_size,'missing_static_assets':list(dict.fromkeys(missing))})
    (ROOT/record['slug']/'response.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))

manifest={'captured_at':CAPTURED,'origin':ORIGIN,'canonical_source':str(WORK/'full-website/sitemap.json'),
          'pages':records,'summary':{'canonical_pages':len(records),'available':sum(r['available'] for r in records),
          'unavailable':[{k:r.get(k) for k in ['slug','route','http_status','planned','error']} for r in records if not r['available']],
          'asset_errors':[a for a in assets.values() if a.get('status') != 'downloaded']}}
(ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
(ROOT/'asset-manifest.json').write_text(json.dumps(list(assets.values()),ensure_ascii=False,indent=2))
print(json.dumps({'stage':'complete',**manifest['summary']},ensure_ascii=False),flush=True)
