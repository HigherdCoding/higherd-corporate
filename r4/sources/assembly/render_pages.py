#!/usr/bin/env python3
"""Render local website HTML with Chromium CLI, preserving desktop geometry.

Single document:
  "$CODEX_PRIMARY_RUNTIME_PYTHON" render_pages.py input.html output.pdf --png output.png
Canonical bilingual batch (only after the source HTML is ready):
  "$CODEX_PRIMARY_RUNTIME_PYTHON" render_pages.py --batch --workers 4

This uses local-document CLI conversion only. It does not use CDP, Playwright,
remote browser control, or a live website. Input HTML files are never modified.
"""
import argparse
import base64
import concurrent.futures
import hashlib
import json
import mimetypes
import os
import pathlib
import re
import signal
import subprocess
import sys
import time
import urllib.parse

import fitz
from lxml import etree, html

HERE = pathlib.Path(__file__).resolve().parent
BINARIES = [
    HERE / 'renderer/debian-root/usr/lib/chromium/chromium-headless-shell',
    HERE.parent / 'corrected-website/renderer/debian-root/usr/lib/chromium/chromium-headless-shell',
]
DEFAULT_BINARY = next((p for p in BINARIES if p.exists()), BINARIES[-1])


def freeze_width_media(css, width):
    """Resolve original CSS width conditions to their desktop-screen truth value.

    Chromium's native print viewport otherwise selects mobile rules even with a
    large CSS page width. Declarations and rule order remain exactly the same.
    """
    pattern = re.compile(
        r'@media\s*(not\s+all\s+and\s+)?\(\s*'
        r'(?:(min|max)-width\s*:\s*([\d.]+)(rem|px)|'
        r'width\s*(>=|<=|>|<)\s*([\d.]+)(rem|px))\s*\)'
    )
    resolutions = []
    def replace(match):
        invert, mode, amount, unit, operator, range_amount, range_unit = match.groups()
        threshold = float(amount or range_amount) * (16 if (unit or range_unit) == 'rem' else 1)
        operator = operator or ('>=' if mode == 'min' else '<=')
        active = {'>=':width >= threshold,'<=':width <= threshold,'>':width > threshold,'<':width < threshold}[operator]
        if invert:
            active = not active
        resolutions.append({'source':match.group(0),'active':active})
        return '@media all' if active else '@media not all'
    result = pattern.sub(replace, css)
    unresolved = [q for q in re.findall(r'@media([^{}]+)\{', result) if 'width' in q]
    if unresolved:
        raise RuntimeError('Unresolved responsive media queries: '+repr(unresolved))
    return result, resolutions


def local_path(url, base_uri):
    resolved = urllib.parse.urljoin(base_uri, url)
    parsed = urllib.parse.urlsplit(resolved)
    if parsed.scheme != 'file':
        raise RuntimeError('Local rendering requires a local asset or data URI: '+resolved)
    path = pathlib.Path(urllib.parse.unquote(parsed.path))
    if not path.is_file():
        raise FileNotFoundError('Local rendering asset is missing: '+str(path))
    return path


def data_uri(path):
    mime = mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
    return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()


def read_css(href, base_uri):
    if href.startswith('data:'):
        header, payload = href.split(',',1)
        css = base64.b64decode(payload).decode() if ';base64' in header else urllib.parse.unquote(payload)
        return css, base_uri, 'embedded stylesheet'
    path = local_path(href,base_uri)
    return path.read_text(), path.as_uri(), str(path)


def embed_css_resources(css, css_base_uri):
    resources = []
    def replace(match):
        raw = match.group(1).strip().strip('"\'')
        if raw.startswith(('data:','#')):
            return match.group(0)
        path = local_path(raw,css_base_uri)
        resources.append(str(path))
        return 'url("'+data_uri(path)+'")'
    result = re.sub(r'url\(([^)]+)\)',replace,css)
    if re.search(r'@import\s',result):
        raise RuntimeError('A CSS @import must be made local and flattened before document rendering')
    return result,resources


def local_only_font_families(css):
    families=[]
    for block in re.findall(r'@font-face\s*\{([^{}]*)\}',css):
        family=re.search(r'font-family\s*:\s*([^;]+)',block)
        source=re.search(r'(?:^|;)\s*src\s*:\s*([^;]+)',block)
        if family and source and 'local(' in source.group(1) and 'url(' not in source.group(1):
            families.append(family.group(1).strip().strip('"\''))
    return families


def run_chromium(binary, source, workdir, action, width, deadline, budget):
    flags = [
        str(binary),'--headless','--no-sandbox','--disable-gpu',
        '--disable-dev-shm-usage','--disable-background-networking',
        '--no-first-run','--no-default-browser-check','--no-pdf-header-footer',
        '--run-all-compositor-stages-before-draw','--force-prefers-reduced-motion',
        '--hide-scrollbars',f'--window-size={width},900',f'--virtual-time-budget={budget}',
        f'--user-data-dir={workdir / "browser-profile"}',*action,source.as_uri(),
    ]
    remaining = deadline-time.monotonic()
    if remaining <= 0:
        raise TimeoutError('Per-page rendering deadline exceeded')
    process = subprocess.Popen(flags,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    try:
        stdout,stderr = process.communicate(timeout=remaining)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid,signal.SIGKILL)
        stdout,stderr = process.communicate()
        raise TimeoutError('Chromium exceeded the per-page rendering deadline')
    label = 'measure' if '--dump-dom' in action else 'print'
    (workdir/(label+'.stderr.log')).write_bytes(stderr)
    if process.returncode:
        raise RuntimeError(f'Chromium exited {process.returncode}: '+stderr[-1600:].decode(errors='replace'))
    return stdout


MEASUREMENT_SCRIPT = r'''
async function recordLocalDocumentMetrics() {
  const marker = document.querySelector('meta[name="local-render-metrics"]');
  marker.content = 'waiting-fonts';
  await document.fonts.ready;
  marker.content = 'waiting-images';
  await Promise.race([
    Promise.all(Array.from(document.images).map(i => i.decode().catch(() => undefined))),
    new Promise(resolve => setTimeout(resolve, 750))
  ]);
  await new Promise(resolve => setTimeout(resolve, 50));
  const rect = e => { const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}; };
  const main = document.querySelector('main') || document.body;
  let sections = Array.from(main.querySelectorAll('[data-site-section]'));
  if (!sections.length) {
    const all = Array.from(main.querySelectorAll('section'));
    sections = all.filter(s => !all.some(a => a!==s && a.contains(s)));
  }
  if (!sections.length) {
    let container = main;
    while (container.children.length === 1 && ['DIV','ARTICLE'].includes(container.children[0].tagName)) container=container.children[0];
    sections=Array.from(container.children).filter(e => !['SCRIPT','STYLE','TEMPLATE'].includes(e.tagName));
  }
  function visibleRect(e) {
    let r=e.getBoundingClientRect();
    if (!r.width || !r.height) return null;
    let left=Math.max(0,r.left),right=Math.min(window.innerWidth,r.right),top=Math.max(0,r.top),bottom=r.bottom;
    for (let a=e;a;a=a.parentElement) {
      const style=getComputedStyle(a);
      if (style.display==='none' || ['hidden','collapse'].includes(style.visibility) || Number(style.opacity)===0) return null;
      if (a!==e && /(hidden|clip|scroll|auto)/.test(style.overflowX+' '+style.overflowY)) {
        const q=a.getBoundingClientRect();
        if (/(hidden|clip|scroll|auto)/.test(style.overflowX)) {left=Math.max(left,q.left);right=Math.min(right,q.right);}
        if (/(hidden|clip|scroll|auto)/.test(style.overflowY)) {top=Math.max(top,q.top);bottom=Math.min(bottom,q.bottom);}
      }
    }
    return right>left && bottom>top ? {x:left,y:top,width:right-left,height:bottom-top} : null;
  }
  const images=Array.from(main.querySelectorAll('img')).map((e,i)=>({
    index:i+1,alt:e.alt,source:e.getAttribute('src')?.startsWith('data:')?'embedded image':e.getAttribute('src'),
    naturalWidth:e.naturalWidth,naturalHeight:e.naturalHeight,complete:e.complete,
    class:e.className,...rect(e),visibleRect:visibleRect(e)
  }));
  // scrollHeight is an integer and can round a fractional footer bottom down.
  // Printing at that rounded value moves a whole footer row onto page two.
  // Use the actual flow-layout bottom before rounding up, without extra padding.
  const footerElement=document.querySelector('body>footer');
  const layoutBottom=Math.max(document.body.getBoundingClientRect().bottom,
    document.documentElement.getBoundingClientRect().bottom,
    main.getBoundingClientRect().bottom,
    footerElement?footerElement.getBoundingClientRect().bottom:0)+window.scrollY;
  const scrollHeight=Math.max(document.body.scrollHeight,document.documentElement.scrollHeight);
  const result={
    anchors:Array.from(main.querySelectorAll('[id]')).filter(e=>e.id).map(e=>({id:e.id,...rect(e)})),
    width:window.innerWidth,contentWidth:document.documentElement.scrollWidth,
    height:Math.ceil(Math.max(scrollHeight,layoutBottom)),scrollHeight,layoutBottom,
    fonts:document.fonts.status,
    failedFonts:Array.from(document.fonts).filter(f=>f.status==='error').map(f=>({family:f.family,style:f.style,weight:f.weight})),
    failedImages:Array.from(document.images).filter(i=>!i.complete||!i.naturalWidth).map(i=>({alt:i.alt,source:i.getAttribute('src')?.slice(0,200)})),
    mainImageCount:images.length,visibleMainImageCount:images.filter(i=>i.visibleRect).length,mainImages:images,
    sections:sections.map((e,i)=>({index:i+1,id:e.getAttribute('data-site-section'),tag:e.tagName.toLowerCase(),
      heading:e.querySelector('h1,h2,h3')?.textContent?.trim()||'',class:e.className,...rect(e)})),
    header:document.querySelector('body>header')?rect(document.querySelector('body>header')):null,
    footer:document.querySelector('body>footer')?rect(document.querySelector('body>footer')):null
  };
  marker.content=JSON.stringify(result);
}
window.addEventListener('load',()=>recordLocalDocumentMetrics());
'''


def render_document(source, output, png, *, binary=DEFAULT_BINARY, width=1440, timeout=60, budget=4500):
    started=time.monotonic();deadline=started+timeout
    source=pathlib.Path(source).resolve();output=pathlib.Path(output).resolve()
    png=pathlib.Path(png).resolve() if png else None
    output.parent.mkdir(parents=True,exist_ok=True)
    workdir=output.parent/'work'/output.stem;workdir.mkdir(parents=True,exist_ok=True)
    original=source.read_bytes();source_hash=hashlib.sha256(original).hexdigest()
    doc=html.fromstring(original);head=doc.find('head')
    if head is None:raise RuntimeError('Source document requires a head element')
    # Relative images and stylesheet paths always resolve beside the input file,
    # even though the temporary measurement/print document lives elsewhere.
    for existing in head.xpath('./base'):head.remove(existing)
    base_uri=source.parent.as_uri()+'/'
    base=etree.Element('base',href=base_uri);head.insert(0,base)
    resolutions=[];css_sources=[];css_resources=[];local_font_fallbacks=[]
    for link in doc.xpath('//link[@rel="stylesheet"]'):
        css,css_base,label=read_css(link.get('href',''),base_uri)
        local_font_fallbacks.extend(local_only_font_families(css))
        css,resources=embed_css_resources(css,css_base)
        css,resolved=freeze_width_media(css,width)
        resolutions.extend(resolved);css_sources.append(label);css_resources.extend(resources)
        link.set('href','data:text/css;base64,'+base64.b64encode(css.encode()).decode())
    for inline in doc.xpath('//style'):
        if inline.text:
            local_font_fallbacks.extend(local_only_font_families(inline.text))
            css,resources=embed_css_resources(inline.text,base_uri)
            css,resolved=freeze_width_media(css,width)
            inline.text=css;resolutions.extend(resolved);css_resources.extend(resources)
    controls=etree.SubElement(head,'style',id='local-document-print-controls')
    def print_style(height):
        return f'@page {{size:{width}px {height}px;margin:0}} html {{width:{width}px}} * {{-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}}'
    controls.text=print_style(20000)
    for image in doc.xpath('//img'):image.set('loading','eager')
    marker=etree.SubElement(head,'meta',name='local-render-metrics',content='pending')
    script=etree.SubElement(head,'script',id='local-document-measurement');script.text=MEASUREMENT_SCRIPT
    measure=workdir/'measure.html';measure.write_bytes(etree.tostring(doc,method='html',encoding='utf-8',doctype='<!DOCTYPE html>'))
    dump_bytes=run_chromium(binary,measure,workdir,['--dump-dom'],width,deadline,budget)
    dump=html.fromstring(dump_bytes);values=dump.xpath('//meta[@name="local-render-metrics"]/@content')
    if not values or not values[0].startswith('{'):
        (workdir/'measure.dump.html').write_bytes(dump_bytes)
        raise RuntimeError('Local metrics script did not finish: '+repr(values))
    metrics=json.loads(values[0])
    # Next's original stylesheet declares an Arial-based local-only Inter
    # fallback. Its absence on Linux is harmless when the embedded Inter fonts
    # load; retain it as diagnostic metadata, not as a failed supplied font.
    metrics['unavailableLocalFallbackFonts']=[f for f in metrics['failedFonts'] if f['family'].strip('"\'') in local_font_fallbacks]
    metrics['failedFonts']=[f for f in metrics['failedFonts'] if f['family'].strip('"\'') not in local_font_fallbacks]
    metrics.update({'source':str(source),'sourceSha256':source_hash,'cssSources':css_sources,
                    'embeddedCssResourcePaths':sorted(set(css_resources)),'responsiveMediaResolutions':resolutions})
    if metrics['fonts']!='loaded' or metrics['failedFonts']:
        raise RuntimeError('Font loading failed: '+json.dumps(metrics['failedFonts']))
    if metrics['failedImages']:
        raise RuntimeError('Images failed to load: '+json.dumps(metrics['failedImages'],ensure_ascii=False))
    if metrics['contentWidth']>width+1:
        raise RuntimeError('Horizontal overflow: '+str(metrics['contentWidth'])+'px at '+str(width)+'px viewport')
    if not 200 <= metrics['height'] <= 19000:
        raise RuntimeError('Unsupported full-page height: '+str(metrics['height']))
    if not metrics['sections']:
        raise RuntimeError('No main sections or content blocks could be measured')
    height=metrics['height'];controls.text=print_style(height)
    head.remove(script);marker.set('content',json.dumps(metrics,separators=(',',':')))
    printable=workdir/'print.html';printable.write_bytes(etree.tostring(doc,method='html',encoding='utf-8',doctype='<!DOCTYPE html>'))
    run_chromium(binary,printable,workdir,[f'--print-to-pdf={output}'],width,deadline,budget)
    with fitz.open(output) as pdf:
        if len(pdf)!=1:raise RuntimeError(f'Expected one full-height PDF page, got {len(pdf)}')
        rect=pdf[0].rect
        if abs(rect.width-width*.75)>1 or abs(rect.height-height*.75)>1:
            raise RuntimeError('PDF page size differs from measured desktop geometry: '+str(rect))
        metrics.update({'pdfPages':len(pdf),'pdfPagePoints':list(rect),'pdfBytes':output.stat().st_size,'pdfTextCharacters':len(pdf[0].get_text())})
        if png:
            png.parent.mkdir(parents=True,exist_ok=True)
            pixmap=pdf[0].get_pixmap(matrix=fitz.Matrix(4/3,4/3),alpha=False);pixmap.save(str(png))
            metrics.update({'pngPixels':[pixmap.width,pixmap.height],'pngBytes':png.stat().st_size})
    if hashlib.sha256(source.read_bytes()).hexdigest()!=source_hash:
        raise RuntimeError('Source HTML changed concurrently during rendering')
    metrics['durationSeconds']=round(time.monotonic()-started,2)
    metrics_path=output.with_suffix('.metrics.json');metrics_path.write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
    return {'status':'ok','source':str(source),'pdf':str(output),'png':str(png) if png else None,'metrics':str(metrics_path),
            'width':width,'height':height,'sections':len(metrics['sections']),'mainImages':metrics['mainImageCount'],
            'visibleMainImages':metrics['visibleMainImageCount'],'fonts':metrics['fonts'],'failedImages':metrics['failedImages'],
            'durationSeconds':metrics['durationSeconds']}


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('source',nargs='?',type=pathlib.Path)
    parser.add_argument('output_pdf',nargs='?',type=pathlib.Path)
    parser.add_argument('--png',type=pathlib.Path)
    parser.add_argument('--batch',action='store_true')
    parser.add_argument('--root',type=pathlib.Path,default=HERE)
    parser.add_argument('--langs',nargs='+',choices=['DE','EN'],default=['DE','EN'])
    parser.add_argument('--slugs',nargs='*')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--binary',type=pathlib.Path,default=DEFAULT_BINARY)
    parser.add_argument('--width',type=int,default=1440)
    parser.add_argument('--timeout',type=float,default=60)
    args=parser.parse_args()
    options={'binary':args.binary,'width':args.width,'timeout':args.timeout}
    if not args.batch:
        if not args.source or not args.output_pdf:parser.error('Provide source and output_pdf, or explicitly select --batch')
        print(json.dumps(render_document(args.source,args.output_pdf,args.png,**options),ensure_ascii=False,indent=2));return
    if args.source or args.output_pdf:parser.error('Positional paths cannot be combined with --batch')
    if not 1<=args.workers<=4:parser.error('--workers must be between1 and4')
    root=args.root.resolve();pages=json.loads((root/'sitemap.json').read_text())['pages']
    if args.slugs:
        unknown=set(args.slugs)-{p['slug'] for p in pages}
        if unknown:parser.error('Unknown canonical slugs: '+', '.join(sorted(unknown)))
        pages=[p for p in pages if p['slug'] in args.slugs]
    jobs=[{'lang':lang,'slug':p['slug'],'source':root/'html'/lang/(p['slug']+'.html'),
           'pdf':root/'render'/lang/(p['slug']+'.pdf'),'png':root/'render'/lang/(p['slug']+'.png')}
          for lang in args.langs for p in pages]
    missing=[str(j['source']) for j in jobs if not j['source'].is_file()]
    if missing:parser.error('Batch input HTML is not ready: '+json.dumps(missing))
    output_root=root/'render';output_root.mkdir(parents=True,exist_ok=True)
    def render_job(job):
        try:result=render_document(job['source'],job['pdf'],job['png'],**options)
        except Exception as error:
            result={'status':'error','source':str(job['source']),'error':str(error)}
            job['pdf'].parent.mkdir(parents=True,exist_ok=True)
            job['pdf'].with_suffix('.error.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
        return {'language':job['lang'],'slug':job['slug'],**result}
    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(render_job,job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            result=future.result();results.append(result);print(json.dumps(result,ensure_ascii=False),flush=True)
            (output_root/'batch-results.partial.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    results.sort(key=lambda r:(r['language'],r['slug']))
    summary={'total':len(results),'successful':sum(r['status']=='ok' for r in results),'failed':sum(r['status']!='ok' for r in results),'results':results}
    (output_root/'batch-results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    print(json.dumps({k:summary[k] for k in ['total','successful','failed']}),flush=True)
    if summary['failed']:raise SystemExit(1)


if __name__=='__main__':
    main()
