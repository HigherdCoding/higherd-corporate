#!/usr/bin/env python3
"""Populate the original Higherd UI with recovered bilingual copy and source media.

Existing pages retain their original section sequence, containers and CSS classes.
Missing case pages reuse the original case template. The Solutions index reuses
the original business-card grid. Legal pages are clearly marked review layouts.
"""
from pathlib import Path
from lxml import html, etree
from urllib.parse import urlparse, unquote
from copy import deepcopy
import base64, hashlib, json, mimetypes, re, shutil

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'corrected-website'
SITEMAP = json.loads((ROOT/'sitemap.json').read_text())
PAGES = SITEMAP['pages']
BY_ID = {p['id']:p for p in PAGES}
BY_ROUTE = {p['route']:p for p in PAGES}
REFS = {p['slug']:p for p in json.loads((ROOT/'reference/manifest.json').read_text())['pages']}
COPY = json.loads((ROOT/'content/canonical-copy.json').read_text())['pages']
EXTRA = json.loads((ROOT/'content/editorial-ui-copy.json').read_text())['pages']
DB = json.loads((ROOT/'content/nov23-content-db.json').read_text())
MEDIA = json.loads((ROOT/'assets/page-media.json').read_text())
CASES = json.loads((ROOT/'content/case-article-slots.json').read_text())['pages']
OUT = ROOT/'html'
SHARED = OUT/'assets'
SHARED.mkdir(parents=True,exist_ok=True)
REPORT = {'source':'https://hgwebsite.netlify.app','pages':[], 'editorial_adaptations':[
    'Complete deferred text slots from recovered current copy and documented workflows.',
    'Replace unsupported numeric and certification placeholders with descriptive content.',
    'Reuse original grid/case components for four missing content routes.',
    'Privacy and Terms are explicit review layouts because no approved legal text was found.'
]}
MEDIA_USES=[]
OFFER_IDS={'10':'site','11':'bim','12':'flow','13':'systems','14':'recruit','15':'teams','16':'match'}
OFFERS={o['key']:o for o in DB['offers']}


def lang_value(a,lang):
    if isinstance(a,dict): return a.get(lang) or a.get(lang.lower()) or a.get('EN') or a.get('en')
    if isinstance(a,list): return a[0 if lang=='DE' else 1]
    return a


def fields(id,lang): return COPY.get(id,{}).get(lang,{}).get('fields',{})


def tx(lang,de,en): return de if lang=='DE' else en


def local_href(id,lang,fragment=''): return BY_ID[id]['slug']+'.html'+fragment


def set_node(n,value,field='text'):
    if field=='tail': n.tail=value
    elif field=='text': n.text=value
    else:n.set(field,value)


def apply_slots(doc,inv,section,values):
    slots=inv['sections'][section-1]['text_slots']
    assert len(slots)==len(values),(section,len(slots),len(values))
    for slot,value in zip(slots,values):
        found=doc.xpath(slot['xpath'])
        assert len(found)==1,slot['xpath']
        set_node(found[0],value,slot.get('field','text'))


def section(doc,inv,n): return doc.xpath(inv['sections'][n-1]['xpath'])[0]


def new_p(parent, text, cls='mt-4 text-base leading-relaxed text-slate-600 sm:text-lg'):
    p=etree.SubElement(parent,'p',{'class':cls});p.text=text;return p


def place_before(parent,child,before):
    parent.insert(parent.index(before),child)


def copy_asset(path):
    path=Path(path)
    assert path.is_file(),path
    data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()[:16]
    name=digest+path.suffix.lower()
    dest=SHARED/name
    if not dest.exists():dest.write_bytes(data)
    return '../assets/'+name


def asset_record(asset_id,lang):
    record=MEDIA['assets'][asset_id]
    path=record.get('path_'+lang.lower()) or record.get('path_'+lang) or record.get('path') or record.get('local_path')
    path=lang_value(path,lang)
    return record,Path(path)


def img_dimensions(path):
    if path.suffix=='.svg':
        d=etree.fromstring(path.read_bytes());v=d.get('viewBox','').split()
        if len(v)==4:return round(float(v[2])),round(float(v[3]))
        return int(float(d.get('width','1200'))),int(float(d.get('height','900')))
    from PIL import Image
    with Image.open(path) as im:return im.size


def image_into(img,asset_id,lang,page_id,role,caption=True,context=None,photo=None):
    record,path=asset_record(asset_id,lang)
    src=copy_asset(path); w,h=img_dimensions(path)
    img.set('src',src);img.attrib.pop('srcset',None)
    img.set('width',str(w));img.set('height',str(h));img.set('loading','eager');img.set('decoding','async')
    alt=lang_value(record.get('alt') or record.get('caption') or asset_id,lang)
    img.set('alt',alt);img.set('data-source-asset',asset_id);img.set('data-media-role',role)
    kind=record.get('kind','product_screen')
    if photo is None:photo=kind in ['photo','project_photo','portrait','photomontage']
    fit='cover' if photo else 'contain'
    img.set('style',img.get('style','')+f';object-fit:{fit};object-position:center;background:#fff')
    label=lang_value(record.get('caption') or record.get('truth_label') or '',lang)
    if not label:
        label=tx(lang,'Illustrative Projektansicht','Illustrative project view') if photo else tx(lang,'Produktbeispiel · simulierte Daten','Product example · simulated data')
    if kind=='product_screen' and not re.search(r'simuliert|simulated',label,re.I):
        label+=tx(lang,' · simulierte Daten',' · simulated data')
    if record.get('credit'):label+=' · '+record['credit']
    # Card overlays already contain copy; place a compact source label at the top.
    if caption:
        parent=img.getparent()
        parent.set('style',parent.get('style','')+';position:relative')
        cap=etree.SubElement(parent,'div',{'class':'media-source-caption','data-media-caption':asset_id})
        if context:
            etree.SubElement(cap,'span',{'class':'media-context'}).text=context
        etree.SubElement(cap,'span',{'class':'media-truth'}).text=label
        if photo:
            cap.set('class','media-source-caption media-photo-caption')
        else:
            absolute='position:absolute' in img.get('style','').replace(' ','') or 'absolute' in img.get('class','').split()
            if absolute:img.set('style',img.get('style')+';height:calc(100% - 40px);bottom:auto')
            else:img.set('style',img.get('style')+';width:100%;padding-bottom:40px;box-sizing:border-box')
    MEDIA_USES.append({'page':page_id,'language':lang,'role':role,'asset':asset_id,'source_path':str(path),'delivered_path':src,'kind':kind,'caption':label,'alt':alt})


def image_plan(id,key):
    p=MEDIA['pages'].get(id,{})
    return p.get(key,[])


def related_copy(id,lang):
    target={'03':'04','04':'03','10':'11','11':'10','12':'13','13':'12','14':'15','15':'14','16':'12'}[id]
    t=fields(target,lang);f=fields(id,lang)
    typ={'03':'Decision Intelligence','04':'Decision Intelligence','10':'Project Management','11':'Project Management','12':'Project Intelligence','13':'Project Intelligence','14':'Workforce Management','15':'Workforce Management','16':'Project Intelligence'}[id]
    unchanged=id in ['10','12','13','14','15']
    return [f.get('more',tx(lang,'Weitere Lösungen für Ihr Projekt','More solutions for your project')),f.get('check',tx(lang,'Das passt dazu','Explore a related solution')),f.get('relatedType',typ) if unchanged else typ,f.get('relatedTitle') if unchanged else t.get('title',BY_ID[target]['title']),f.get('relatedBody') if unchanged else t.get('intro',''),f.get('relatedCta') if unchanged else tx(lang,'Ansehen','Explore')],target


def add_tabs(doc,sec,assets,lang,id,descriptions=None):
    buttons=sec.xpath('.//*[@role="tab"]')
    panel=sec.xpath('.//*[@role="tabpanel"]')
    if not panel or not assets:return
    panel=panel[0]; panel.set('id',f'tab-panel-{id}')
    img=panel.xpath('.//img')[0]
    image_into(img,assets[0],lang,id,'active-tab',context=None)
    active_class=buttons[0].get('class','') if buttons else ''
    inactive_class=buttons[1].get('class','') if len(buttons)>1 else active_class
    for k,b in enumerate(buttons):
        asset=assets[min(k,len(assets)-1)] if len(buttons)==len(assets) else assets[k%len(assets)]
        record,path=asset_record(asset,lang)
        b.set('data-tab-image',copy_asset(path));b.set('data-tab-alt',lang_value(record.get('alt') or record.get('caption') or asset,lang))
        tab_label=lang_value(record.get('caption') or '',lang)
        if record.get('kind')=='product_screen' and not re.search(r'simuliert|simulated',tab_label,re.I):tab_label+=tx(lang,' · simulierte Daten',' · simulated data')
        b.set('data-tab-label',tab_label);b.set('data-tab-panel',f'tab-panel-{id}')
        b.set('aria-controls',f'tab-panel-{id}')
        b.set('id',f'tab-{id}-{k}')
        b.set('data-active-class',active_class);b.set('data-inactive-class',inactive_class)
    panel.set('aria-labelledby',f'tab-{id}-0')


def use_original(id):
    p=BY_ID[id];slug=p['slug']
    if REFS[slug]['available']:base=slug
    elif id in ['19','20','21']:base='signature-plan-process'
    elif id=='05':base='project-management'
    elif id in ['26','27']:base='higherd-way'
    else:raise ValueError('No documented template '+id)
    directory=ROOT/'reference'/base
    doc=html.fromstring((directory/'local-static.html').read_bytes())
    inv=json.loads((directory/'inventory.json').read_text())
    return doc,inv,base


def build_service(doc,inv,id,lang):
    f=fields(id,lang);e=EXTRA[id][lang]
    apply_slots(doc,inv,1,[f['title'],f['intro']])
    apply_slots(doc,inv,2,[f['head'],f['output']])
    apply_slots(doc,inv,3,[e['whyTitle'],e['whyBody'],*e['whyItems']])
    tabvalues=[f['workflow'],f['qualification']]
    for i,desc in enumerate(e['tabDescriptions']):tabvalues.extend([f['tab'+str(i)],desc])
    tabvalues.append(f['caseCta']);apply_slots(doc,inv,4,tabvalues)
    apply_slots(doc,inv,5,[f['v0'],f['v1'],f['v2']])
    r,target=related_copy(id,lang);apply_slots(doc,inv,6,r)
    for a in section(doc,inv,6).xpath('.//a'):a.set('href',local_href(target,lang))
    apply_slots(doc,inv,7,[tx(lang,'Projekterfahrung','Project experience'),tx(lang,'Erfahrung aus Infrastruktur, Energie und industriellen Projekten.','Experience from infrastructure, energy and industrial projects.')])
    apply_slots(doc,inv,8,[f['inquiryHead'],f['inquiryBody'],f['helpCta']])
    approach=image_plan(id,'approach')
    if isinstance(approach,list):approach=approach[0]
    image_into(section(doc,inv,2).xpath('.//img')[0],approach,lang,id,'approach')
    views=image_plan(id,'views');add_tabs(doc,section(doc,inv,4),image_plan(id,'tab_views') or views,lang,id)
    for i,img in enumerate(section(doc,inv,5).xpath('.//img')):image_into(img,views[i],lang,id,f'product-view-{i+1}')
    href=local_href('18',lang) if id=='04' else DB['demos']['one']
    for a in section(doc,inv,4).xpath('.//a'):a.set('href',href)


def build_solution(doc,inv,id,lang):
    f=fields(id,lang);e=EXTRA[id][lang];o=OFFERS[OFFER_IDS[id]]
    apply_slots(doc,inv,1,[f['title'],f['intro']])
    words=f['head'].split();tail=' '.join(words[-2:]);prefix=' '.join(words[:-2])+' '
    approach=f['body']
    if f.get('output') and f['output'] not in approach:approach+=' '+f['output']
    vals=[prefix,tail,'',approach]
    for label,value in e['tokens']:vals.extend([label,value])
    apply_slots(doc,inv,2,vals)
    count=(len(inv['sections'][2]['text_slots'])-3)//2
    labels=e.get('tabLabels',[f['tab0'],f['tab1'],f['tab2']])
    assert len(labels)==count,(id,count,labels)
    vals=[f['workflow'],f['qualification']]
    for label,desc in zip(labels,e['tabDescriptions']):vals.extend([label,desc])
    vals.append(f['caseCta']);apply_slots(doc,inv,3,vals)
    apply_slots(doc,inv,4,[f['v0'],f['v1'],f['v2']])
    r,target=related_copy(id,lang);apply_slots(doc,inv,5,r)
    for a in section(doc,inv,5).xpath('.//a'):a.set('href',local_href(target,lang))
    apply_slots(doc,inv,6,[tx(lang,'Projekterfahrung','Project experience'),tx(lang,'Erfahrung aus Infrastruktur, Energie und industriellen Projekten.','Experience from infrastructure, energy and industrial projects.')])
    apply_slots(doc,inv,7,[f['inquiryHead'],f['inquiryBody'],f['helpCta']])
    mosaic=image_plan(id,'mosaic');views=image_plan(id,'views')
    for i,img in enumerate(section(doc,inv,2).xpath('.//img')):image_into(img,mosaic[i],lang,id,f'project-context-{i+1}')
    add_tabs(doc,section(doc,inv,3),image_plan(id,'tab_views') or views,lang,id)
    for i,img in enumerate(section(doc,inv,4).xpath('.//img')):image_into(img,views[i],lang,id,f'product-view-{i+1}')
    c={'10':'18','11':'18','12':'18','13':'18','14':'19','15':'20','16':'21'}[id]
    case_href=DB['demos']['one'] if id in ['10','13'] else DB['demos']['five'] if id=='12' else local_href(c,lang)
    for a in section(doc,inv,3).xpath('.//a'):a.set('href',case_href)


def primary_asset(id):
    p=MEDIA['pages'][id]
    for key in ['hero','mosaic','approach','views','cards','optional_context']:
        a=p.get(key)
        if a:return a[0] if isinstance(a,list) else a
    raise KeyError('No primary asset '+id)


def build_business_grid(doc,inv,id,lang):
    f=fields(id,lang);sec=section(doc,inv,1);header=sec.xpath('.//header')[0]
    header.xpath('.//h1')[0].text=f.get('title',BY_ID[id]['title'])
    new_p(header,f.get('intro',''))
    grid=sec.xpath('.//header/following-sibling::div')[0]
    proto=deepcopy(grid[0])
    members={'05':['06','07','08','09'],'06':['10','11'],'07':['12','13'],'08':['14','15'],'09':['16']}[id]
    for child in list(grid):grid.remove(child)
    for index,target in enumerate(members):
        a=deepcopy(proto);a.set('href',local_href(target,lang));item=a.xpath('.//article')[0]
        t=fields(target,lang);item.xpath('.//h2')[0].text=t.get('title',BY_ID[target]['title'])
        description=t.get('intro','')
        if id=='05':
            business_blocks=[b for b in COPY[id][lang]['blocks'] if any(x['name']=='Heading' for x in b['texts'])]
            if index<len(business_blocks):
                description=next(x['text'] for x in business_blocks[index]['texts'] if x['name']=='Copy')
        desc=new_p(item,description,'mt-4 text-base leading-relaxed text-slate-600')
        pic=item.xpath('.//img')[0]
        place_before(item,desc,pic.getparent())
        prescribed=image_plan(id,'cards')
        card_asset=prescribed[index] if index<len(prescribed) else primary_asset(target)
        image_into(pic,card_asset,lang,id,'offer-card-'+target)
        grid.append(a)


def build_hub(doc,inv,id,lang):
    f=fields(id,lang);sec=section(doc,inv,1);header=sec.xpath('.//header')[0]
    header.xpath('.//h1')[0].text=tx(lang,'The Higherd Way','The Higherd Way') if id=='02' else f.get('title',BY_ID[id]['title'])
    p=header.xpath('./p')[0]
    if id=='02':p.text=tx(lang,'Menschen zuerst. Dann Projekte. Dann digitale Systeme. Wir beginnen bei einem Arbeitspaket, das stockt: den Engpass klären, einen Entscheidungsfall erproben, den Ablauf im Alltag nutzen, die Veränderung messen und über den nächsten Einsatz entscheiden.','People first. Then projects. Then digital systems. Start with one work package that is stuck. Find the bottleneck, pilot one decision, put the process into daily use, measure the change and decide where to use it next.')
    else:p.text=f.get('intro','')
    grid=sec.xpath('.//ul')[0];proto=deepcopy(grid[0]);members={'02':['03','04','12','13','14','16','10','15'],'17':['18','19','20','21'],'22':['23','24']}[id]
    for child in list(grid):grid.remove(child)
    for target in members:
        li=deepcopy(proto);a=li.xpath('.//a')[0];a.set('href',local_href(target,lang))
        h=a.xpath('.//h2')[0]
        title=fields(target,lang).get('title')
        if not title and target in CASES:title=CASES[target][lang]['sections']['1'][0]
        h.text=title or BY_ID[target]['title']
        spans=a.xpath('.//div[contains(@class,"text-xs")]//span')
        if spans:spans[0].text=tx(lang,'Anwendungsbeispiel','Application example') if id=='17' else tx(lang,'Leistungen & Produkte','Services & products') if id=='02' else tx(lang,'Messmethodik','Measurement method')
        image_into(a.xpath('.//img')[0],primary_asset(target),lang,id,'hub-card-'+target)
        if a.xpath('./div[contains(@class,"media-source-caption") and not(contains(@class,"media-photo-caption"))]'):
            for overlay in a.xpath('./div[contains(@class,"bottom-0") and contains(@class,"p-6")]'):
                overlay.set('style',overlay.get('style','')+';bottom:40px')
        grid.append(li)


def build_case(doc,inv,id,lang):
    data=CASES[id][lang]['sections']
    for k,values in data.items():apply_slots(doc,inv,int(k),values)
    plan=MEDIA['pages'][id]
    areas=[(2,'environment','hero'),(3,'challenge','before'),(4,'evidence','after')]
    for s,key,source_key in areas:
        a=plan.get(key) or plan.get(source_key) or plan.get('optional_context') or primary_asset(id)
        if isinstance(a,list):a=a[0]
        image_into(section(doc,inv,s).xpath('.//img')[0],a,lang,id,key)
    related=plan.get('gallery') or plan.get('views') or plan.get('cards')
    for i,img in enumerate(section(doc,inv,7).xpath('.//img')):
        image_into(img,related[i%len(related)],lang,id,'gallery-'+str(i+1))
        img.getparent().set('data-media-gallery','true')
        for caption in img.getparent().xpath('./a/span'):
            caption.set('style','bottom:40px;padding:12px;font-size:14px;line-height:1.35;white-space:normal;color:#1b1524;background:#fff;max-height:70px;opacity:1;transform:none')
        asset,_=asset_record(related[i%len(related)],lang);source=asset.get('source',{})
        source_href=source.get('figma_url') or next(iter(source.get('figma_urls',[])),None)
        for anchor in img.getparent().xpath('./a'):
            if id=='20':href=DB['demos']['nine']
            elif id=='21':href=DB['demos']['six']
            elif id in ['23','24']:href=local_href('25',lang)
            else:href=source_href or local_href(id,lang)
            anchor.set('href',href)
    target={'18':'11','19':'14','20':'15','21':'16','23':'25','24':'25'}[id]
    for a in section(doc,inv,4).xpath('.//a'):a.set('href',local_href(target,lang))
    if id in ['23','24']:
        other='24' if id=='23' else '23'
        for a in section(doc,inv,8).xpath('.//a'):a.set('href',local_href(other,lang))


def build_home(doc,inv,lang):
    f=fields('01',lang)
    apply_slots(doc,inv,1,['The Higherd Way',f['intro'],tx(lang,'Menschen zuerst. Dann Projekte. Dann digitale Systeme.','People first. Then projects. Then digital systems.'),tx(lang,'Vier Geschäftsfelder. Eine gemeinsame Managementlogik.','Four business streams. One management logic.'),tx(lang,'The Higherd Way entdecken','Explore the Higherd Way'),f['helpCta']])
    intro_slot=inv['sections'][0]['text_slots'][1]
    intro_node=doc.xpath(intro_slot['xpath'])[0]
    intro_node.text=None
    lead=etree.SubElement(intro_node,'strong',{'style':'display:block;margin-bottom:8px;color:#151126'})
    lead.text=f['title'];lead.tail=f['intro']
    hero=image_plan('01','hero');hero=hero[0] if isinstance(hero,list) else hero
    image_into(section(doc,inv,1).xpath('.//img')[0],hero,lang,'01','hero')
    firstlinks=section(doc,inv,1).xpath('.//a');firstlinks[0].set('href',local_href('02',lang));firstlinks[1].set('href',local_href('25',lang))
    # Keep the original framed software area, replace its mock application only.
    s=section(doc,inv,2);s.xpath('.//h2')[0].text=tx(lang,'Higherd in Aktion','See Higherd in action')
    mock=s.xpath('.//div[contains(@class,"shadow-2xl") and contains(@class,"rounded-3xl")]')[0]
    for ch in list(mock):mock.remove(ch)
    holder=etree.SubElement(mock,'div',{'class':'relative','style':'height:530px'})
    img=etree.SubElement(holder,'img',{'style':'position:absolute;width:100%;height:100%;inset:0'})
    dash=image_plan('01','dashboard');dash=dash[0] if isinstance(dash,list) else dash
    image_into(img,dash,lang,'01','product-preview')
    labels=tx(lang,['QUALITÄT','AUFWAND','ZEIT','LESSONS LEARNED'],['QUALITY','EFFORT','TIME','LESSONS LEARNED'])
    preview_buttons=s.xpath('.//*[@role="tab"]')
    active_class=preview_buttons[0].get('class','');inactive_class=preview_buttons[1].get('class','')
    for k,(b,label) in enumerate(zip(preview_buttons,labels)):
        for ch in b:
            if ch.tag.endswith('svg'):ch.tail=label
        b.set('data-tab-panel','home-product-preview');b.set('data-tab-image',img.get('src'));b.set('data-tab-alt',img.get('alt'))
        b.set('data-active-class',active_class);b.set('data-inactive-class',inactive_class);b.set('id','home-preview-'+str(k))
    holder.set('id','home-product-preview')
    s=section(doc,inv,3)
    texts=[tx(lang,'Digitale Lösungen für Menschen','Digital Solutions for smart people'),tx(lang,'Projektarbeit, Informationen und verfügbare Fähigkeiten gehören zusammen. Wählen Sie den Bereich, in dem Ihr Team gerade Unterstützung braucht.','Project work, information and available skills belong together. Choose the area where your team needs support.')]
    for target in ['06','07','08','09']:
        t=fields(target,lang);texts.extend([t['title'],t['intro']])
    texts.append(tx(lang,'Project Management entdecken','Explore Project Management'));apply_slots(doc,inv,3,texts)
    add_tabs(doc,s,[primary_asset(x) for x in ['06','07','08','09']],lang,'01-streams')
    for b,target in zip(s.xpath('.//*[@role="tab"]'),['06','07','08','09']):
        b.set('data-tab-href',local_href(target,lang));b.set('data-tab-cta',tx(lang,fields(target,lang)['title']+' entdecken','Explore '+fields(target,lang)['title']))
    for a in s.xpath('.//a'):a.set('href',local_href('06',lang))
    apply_slots(doc,inv,4,[tx(lang,'Pilot in Vorbereitung','Coming pilot'),tx(lang,'Projektwissen für die nächste Entscheidung.','Project knowledge for the next decision.'),tx(lang,'Entdecken Sie','Meet'),'Vitena Intelligence',tx(lang,'Der Pilot untersucht, wie dokumentierte Entscheidungen, Maßnahmen und Lessons Learned die nächste Managemententscheidung unterstützen können.','The pilot explores how recorded decisions, actions and lessons learned can support the next management decision.'),tx(lang,'Pilotgespräch anfragen','Discuss the pilot'),tx(lang,'Vitena auf LinkedIn folgen','Follow Vitena on LinkedIn')])
    # The existing pilot visual remains a product visual; no human portrait is substituted.
    apply_slots(doc,inv,5,[tx(lang,'Entdecken Sie die passende Lösung.','Explore Intelligent Solutions.'),tx(lang,'Sehen Sie Higherd an einem konkreten Arbeitspaket.','See Higherd through a concrete work package.'),tx(lang,'Persönliche Demo','Personalised demo'),tx(lang,'Demo besprechen','Book your demo'),'1',tx(lang,'Arbeitspaket und offene Entscheidung mitbringen','Bring a work package and an open decision'),'2',tx(lang,'Passenden Ablauf gemeinsam auswählen','Choose the relevant workflow together'),'3',tx(lang,'Rollen, Nachweise und nächsten Schritt ansehen','Inspect the roles, evidence and next step'),tx(lang,'Demogespräch anfragen','Request a demo conversation'),tx(lang,'Direkt im Produkt','Explore the product'),tx(lang,'Produktansicht öffnen','Take a product tour'),'1',tx(lang,'Ein Anwendungsszenario auswählen','Choose an application scenario'),'2',tx(lang,'Den Ablauf im Produkt nachvollziehen','Follow the workflow in the product'),'3',tx(lang,'Eigenen Anwendungsfall besprechen','Discuss your own use case'),tx(lang,'Anwendungsfälle ansehen','Explore the use cases')])
    for a in section(doc,inv,5).xpath('.//a'):a.set('href',local_href('25',lang))
    for b in section(doc,inv,5).xpath('.//button'):
        b.tag='a';b.attrib.pop('type',None);b.set('href',local_href('17',lang))
    apply_slots(doc,inv,6,[tx(lang,'Intelligenz verbindet','Intelligence connects'),'Higherd ','Project Intelligence',tx(lang,'und','and'),'Higherd ','Site.OS',tx(lang,'Erfahrung aus komplexen Projekten','Experience from complex projects'),tx(lang,'Vitena auf LinkedIn','Vitena on LinkedIn'),tx(lang,'Einblicke in Projektarbeit, Menschen und digitale Systeme.','Perspectives on project work, people and digital systems.'),tx(lang,'Vitena auf LinkedIn besuchen','Visit Vitena on LinkedIn')])


def build_contact(doc,inv,lang):
    f=fields('25',lang)
    labels=tx(lang,['Ihr Name ','Unternehmen ','E-Mail ','Telefon ','Ihre Rolle ','Ihr Interesse ','Bitte auswählen','Projektmanagement','Project Intelligence','Workforce Management','Workforce Intelligence','Noch offen','Wie können wir Sie unterstützen? '],['Your name ','Company name ','Email ','Phone ','Your role ','Your interest ','Please select','Project Management','Project Intelligence','Workforce Management','Workforce Intelligence','Not sure yet','How can we help you? '])
    vals=[f['title'],f['intro'],'',tx(lang,'Womit wir Sie unterstützen','How we can help'),tx(lang,'Planprüfung, Projektsteuerung und Übergaben','Drawing review, project controls and handover'),tx(lang,'Entscheidungen, Workflows und vernetzte Informationen','Decisions, workflows and connected information'),tx(lang,'Kapazität, Recruiting und fachliche Passung','Capacity, recruiting and role fit'),tx(lang,'Zusammenarbeit mit Ihren vorhandenen Systemen','Working with your existing systems'),tx(lang,'Erfahrung aus Projekten mit','Project experience with'),tx(lang,'Ihr Anliegen','Your enquiry')]
    for label in labels[:6]:vals.extend([label,'*'])
    vals.extend(labels[6:12]);vals.extend([labels[12],'*',tx(lang,'Anfrage vorbereiten','Prepare enquiry')])
    apply_slots(doc,inv,1,vals)
    for inp in doc.xpath('//main//input|//main//textarea'):
        name=inp.get('name','');ph=inp.get('placeholder','')
        mappings={'Your name':tx(lang,'Ihr Name','Your name'),'Company name':tx(lang,'Unternehmen','Company name'),'Email address':tx(lang,'E-Mail-Adresse','Email address'),'Phone number':tx(lang,'Telefonnummer','Phone number'),'Role':tx(lang,'Ihre Rolle','Your role'),'Tell us about your project':tx(lang,'Beschreiben Sie Ihr Arbeitspaket oder Ihre offene Entscheidung.','Describe your work package or open decision.')}
        mappings.update({'Your company':tx(lang,'Ihr Unternehmen','Your company'),'Your role':tx(lang,'Ihre Rolle','Your role'),'Tell us what you need':tx(lang,'Beschreiben Sie Ihr Anliegen.','Tell us what you need')})
        if ph in mappings:inp.set('placeholder',mappings[ph])
    form=doc.xpath('//main//form')
    if form:
        form[0].set('action','mailto:info@higherd.de');form[0].set('method','post');form[0].set('enctype','text/plain')


def build_legal(doc,inv,id,lang):
    main=doc.xpath('//main')[0]
    for child in list(main):main.remove(child)
    s=etree.SubElement(main,'section',{'class':'bg-white py-16 sm:py-20 lg:py-24','data-site-section':'1'})
    wrap=etree.SubElement(s,'div',{'class':'mx-auto max-w-3xl px-4 sm:px-6 lg:px-8'})
    h=etree.SubElement(wrap,'h1',{'class':'text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl'})
    h.text=tx(lang,'Datenschutz','Privacy') if id=='26' else tx(lang,'Nutzungsbedingungen','Terms')
    p=new_p(wrap,tx(lang,'Seitenlayout vorbereitet; freigegebener Rechtstext ausstehend.','Page layout prepared; approved legal text pending.'))
    p.set('style','padding:20px;border-radius:16px;background:#f4effb;color:#4500A8;font-weight:600')
    if id=='26':
        text=tx(lang,'Diese Seite ist Bestandteil der Website-Arbeitsfassung. In den verfügbaren Website- und Unternehmensunterlagen konnte keine freigegebene Datenschutzerklärung für diese Corporate-Website gefunden werden. Deshalb ist hier noch keine verbindliche Datenschutzerklärung eingesetzt.','This page is part of the website review edition. No approved privacy notice for this corporate website was found in the available website and company materials. A binding privacy notice has therefore not been inserted.')
        sections=tx(lang,[('Vorgesehener Inhalt','Verantwortlicher und Kontakt; tatsächlich eingesetzte Website-Dienste und Formulare; Zwecke, Rechtsgrundlagen und Empfänger; Aufbewahrung, Übermittlungen und Betroffenenrechte.'),('Veröffentlichungsstand','Der freigegebene Text muss die tatsächlich eingesetzten Dienste und Datenflüsse dieser Website beschreiben. Die visuelle Vorlage ist vorbereitet.')],[('Intended content','Controller and contact; website services and forms actually used; purposes, legal bases and recipients; retention, transfers and data-subject rights.'),('Publication status','The approved notice must describe the services and data flows actually used by this website. The visual template is ready.')])
    else:
        text=tx(lang,'Diese Seite ist Bestandteil der Website-Arbeitsfassung. In den verfügbaren Unterlagen konnten keine freigegebenen Nutzungsbedingungen für diese Corporate-Website gefunden werden. Es werden daher keine Vertragsbedingungen, Haftungsregeln oder Leistungszusagen als bereits vereinbart dargestellt.','This page is part of the website review edition. No approved terms of use for this corporate website were found in the available materials. Contract terms, liability rules and service commitments are therefore not presented as already agreed.')
        sections=tx(lang,[('Vorgesehener Inhalt','Geltungsbereich der Website; Nutzung von Inhalten und Demonstrationen; Verweise auf externe Angebote; Verhältnis zu individuell vereinbarten Leistungen.'),('Veröffentlichungsstand','Die Seite übernimmt nach Freigabe den für die Corporate-Website vorgesehenen Originaltext. Produkt- und Projektverträge werden dadurch nicht ersetzt.')],[('Intended content','Scope of the website; use of content and demonstrations; links to external services; relationship to individually agreed services.'),('Publication status','After approval, this page will contain the original terms intended for the corporate website. Product and project agreements are not replaced by this page.')])
    new_p(wrap,text)
    for title,body in sections:
        h=etree.SubElement(wrap,'h2',{'class':'mt-12 text-2xl font-bold tracking-tight text-slate-900'});h.text=title
        new_p(wrap,body)
    new_p(wrap,tx(lang,'Kontakt: info@higherd.de','Contact: info@higherd.de'))


def simplify_data_assets(doc):
    # Shared assets make the review bundle portable and avoid repeating base64.
    for el,attr in [(e,'src') for e in doc.xpath('//img')]+[(e,'href') for e in doc.xpath('//link[@rel="stylesheet"]')]:
        url=el.get(attr,'')
        if not url.startswith('data:'):continue
        try:
            head,data=url.split(',',1)
            if ';base64' not in head:continue
            data=base64.b64decode(data)
            mime=head[5:].split(';')[0]
            ext={'text/css':'.css','image/svg+xml':'.svg','image/png':'.png','image/jpeg':'.jpg','image/webp':'.webp'}.get(mime,'.bin')
            digest=hashlib.sha256(data).hexdigest()[:16];dest=SHARED/(digest+ext)
            if not dest.exists():dest.write_bytes(data)
            el.set(attr,'../assets/'+dest.name)
        except Exception as e:raise RuntimeError('Cannot extract data asset') from e


def global_copy_and_links(doc,id,lang):
    translations={
      'Contact':'Kontakt','Solutions':'Lösungen','Our Work':'Unsere Arbeit','Get Started':'Gespräch anfragen','Get started':'Gespräch anfragen','Get Started Today':'Gespräch anfragen',
      'Decision Intelligence':'Decision Intelligence','System Intelligence':'System Intelligence','People, Culture & Skills':'Menschen, Kultur & Fähigkeiten','Integrated Solutions':'Integrierte Lösungen',
      'Project Controls':'Projektsteuerung','Decision Workflows':'Entscheidungsprozesse','System Integration':'Systemintegration','Engineering Recruiting':'Engineering Recruiting','Talent Matching':'Talent Matching',
      'Digital Construction Managemen':'Digitale Bauleitung','Digital Construction Management':'Digitale Bauleitung','Digital Teams as a Service':'Digital Teams as a Service','Company':'Unternehmen',
      'Signature and Plan Process Management':'Planprüfung und Freigabe','AI Use in Complex Projects':'KI in komplexen Projekten','Strategic Personal Planning':'Strategische Personalplanung','Matching Key Components':'Fachliche Passung und Teamwirkung',
      'Privacy':'Datenschutz','Terms':'Nutzungsbedingungen','Higherd unlocks':'Higherd stärkt','the power':'die Leistungsfähigkeit','of teams.':'von Teams.','Higherd. All rights reserved.':'Higherd. Alle Rechte vorbehalten.',
      'Explore HPM':'Project Management ansehen','Explore HPI':'Project Intelligence ansehen','Explore HWM':'Workforce Management ansehen','Explore HWI':'Workforce Intelligence ansehen'
    }
    shared=doc.xpath('/html/body/header|/html/body/footer')
    for container in shared:
        for t in list(container.xpath('.//text()')):
            norm=str(t).strip()
            if lang=='DE' and norm in translations:
                if t.is_tail:t.getparent().tail=translations[norm]
                else:t.getparent().text=translations[norm]
            elif norm=='Digital Construction Managemen':
                if t.is_tail:t.getparent().tail='Digital Construction Management'
                else:t.getparent().text='Digital Construction Management'
            elif lang=='EN' and norm=='Strategic Personal Planning':
                if t.is_tail:t.getparent().tail='Strategic Workforce Planning'
                else:t.getparent().text='Strategic Workforce Planning'
    footer=doc.xpath('/html/body/footer')[0]
    for a in footer.xpath('.//a[@aria-label="LinkedIn"]'):
        a.set('href','https://www.linkedin.com/pulse/strategische-personalplanung-warum-mehr-personal-nicht-vitena-uci-g51ae')
    for a in footer.xpath('.//a[@aria-label="Facebook" or @aria-label="Instagram"]'):
        a.getparent().remove(a)
    badge_texts=footer.xpath('.//span[contains(@class,"block text-lg") or contains(@class,"block text-[10px]")]')
    vals=tx(lang,['ROLLEN','KLAR','DATEN','KONTEXT','PRÜFUNG','NACHWEIS','FREIGABE','DOKUMENTIERT'],['ROLES','DEFINED','DATA','CONTEXT','REVIEW','EVIDENCE','RELEASE','RECORDED'])
    for n,value in zip(badge_texts,vals):n.text=value
    for t in list(footer.xpath('.//text()')):
        norm=str(t).strip()
        replacement={
          'Security & compliance':tx(lang,'Nachvollziehbare Entscheidungen','Traceable decisions'),
          'Built with trust at the core.':tx(lang,'Verantwortung und Nachweise gehören zusammen.','Keep responsibility and evidence together.'),
          'We take security, privacy and responsible technology seriously, helping organizations build and manage teams with confidence.':tx(lang,'Higherd verbindet Rollen, Projektinformationen und Entscheidungen mit den Menschen, die den nächsten Schritt verantworten.','Higherd connects roles, project information and decisions with the people responsible for the next step.')
        }.get(norm)
        if replacement is not None:
            if t.is_tail:t.getparent().tail=replacement
            else:t.getparent().text=replacement
    # The original navigation controls become direct links to the original hubs.
    buttons=doc.xpath('/html/body/header//button[not(@aria-label)]')
    for b,target in zip(buttons,['02','05','17']):
        b.tag='a';b.attrib.pop('type',None);b.attrib.pop('aria-expanded',None);b.set('href',local_href(target,lang))
    for a in doc.xpath('/html/body/header//a'):
        if a.text_content().strip()=='Log in':
            for ch in list(a):a.remove(ch)
            a.text='EN' if lang=='DE' else 'DE';other='EN' if lang=='DE' else 'DE'
            a.set('href','../'+other+'/'+BY_ID[id]['slug']+'.html');a.set('aria-label',tx(lang,'English version','Deutsche Version'))
    header=doc.xpath('/html/body/header')[0]
    mobile=etree.SubElement(header,'nav',{'id':'mobile-navigation','hidden':'hidden','aria-label':tx(lang,'Mobile Navigation','Mobile navigation')})
    for target,label in [('02','The Higherd Way'),('05',tx(lang,'Lösungen','Solutions')),('17',tx(lang,'Unsere Arbeit','Our Work')),('22','Business Impact'),('25',tx(lang,'Kontakt','Contact'))]:
        etree.SubElement(mobile,'a',{'href':local_href(target,lang)}).text=label
    other='EN' if lang=='DE' else 'DE'
    etree.SubElement(mobile,'a',{'href':'../'+other+'/'+BY_ID[id]['slug']+'.html'}).text=other
    for b in header.xpath('.//button[@aria-label="Open menu"]'):
        b.set('data-mobile-menu','mobile-navigation');b.set('aria-controls','mobile-navigation');b.set('aria-label',tx(lang,'Menü öffnen','Open menu'))
    for a in doc.xpath('//a[@href]'):
        url=a.get('href','');parsed=urlparse(url)
        if parsed.scheme in ['mailto','tel'] or url.startswith('../'):continue
        path=unquote(parsed.path)
        if parsed.netloc and parsed.netloc not in ['hgwebsite.netlify.app','higherd.de','www.higherd.de']:continue
        if url.endswith('.html') or '.html#' in url:continue
        path=SITEMAP['aliases'].get(path,path)
        if path in ['/getStarted','/demo','/platform']:path='/contact'
        if path in BY_ROUTE:
            target=BY_ROUTE[path];a.set('href',local_href(target['id'],lang))
        elif url=='#':a.set('href',local_href('25',lang))
    # Keep final CTA semantics consistent even when old placeholder targets varied.
    mainsecs=outer_sections(doc)
    for s in mainsecs:
        if 'border-t border-slate-200/80' in s.get('class',''):
            for a in s.xpath('.//a'):a.set('href',local_href('25',lang)+'?interest='+BY_ID[id]['slug'])
    doc.set('lang',lang.lower())
    page_title=fields(id,lang).get('title') or doc.xpath('//main//h1')[0].text_content().strip()
    page_intro=fields(id,lang).get('intro') or page_title
    doc.xpath('//title')[0].text=page_title+' | Higherd | '+lang
    for meta in doc.xpath('//meta[@name="description"]'):meta.set('content',page_intro)
    for link in doc.xpath('//link[@rel="preload"]'):
        link.getparent().remove(link)
    for script in doc.xpath('//script'):script.getparent().remove(script)
    for n,s in enumerate(outer_sections(doc),1):s.set('data-site-section',str(n))


def outer_sections(doc):
    return [s for s in doc.xpath('//main//section') if not s.xpath('ancestor::section')]


STYLE='''
.media-source-caption{position:absolute;z-index:2;bottom:0;left:0;right:0;height:40px;box-sizing:border-box;padding:5px 12px;display:flex;flex-direction:column;justify-content:center;gap:1px;background:#fff;border-top:1px solid #eae5f1;color:#4b3b64;font-size:11px;line-height:1.3;overflow:hidden}
.media-context{font-weight:600}.media-truth{display:block;font-size:10px;line-height:1.3}
.media-photo-caption{top:0;bottom:auto;height:auto;min-height:26px;background:rgba(255,255,255,.92);color:#40334e;border:0;padding:5px 10px;font-size:10px;pointer-events:none}
[data-media-gallery] img{padding-bottom:110px!important}[data-media-gallery]>span{bottom:40px;padding:12px!important;font-size:14px;line-height:1.35;white-space:normal!important;color:#1b1524;background:#fff;max-height:70px}
@media print{[data-media-gallery]>span{opacity:1!important;transform:none!important}}
#mobile-navigation{background:#fff;border-top:1px solid #e8e4ed;padding:16px 24px}#mobile-navigation[hidden]{display:none}#mobile-navigation a{display:block;padding:10px 0;color:#151126;font-weight:600}
@media(min-width:1024px){#mobile-navigation{display:none}}
@media(max-width:639px){.media-source-caption{font-size:10px;padding:4px 8px}.media-truth{font-size:9px}}
'''
SCRIPT='''document.addEventListener('click',e=>{const menu=e.target.closest('[data-mobile-menu]');if(menu){const n=document.getElementById(menu.dataset.mobileMenu);n.hidden=!n.hidden;menu.setAttribute('aria-expanded',String(!n.hidden));return;}const b=e.target.closest('[data-tab-image]');if(!b)return;const p=document.getElementById(b.dataset.tabPanel);if(!p)return;const im=p.querySelector('img');if(!im)return;im.src=b.dataset.tabImage;im.alt=b.dataset.tabAlt||'';const label=p.querySelector('.media-truth');if(label&&b.dataset.tabLabel)label.textContent=b.dataset.tabLabel;b.parentElement.querySelectorAll('[role="tab"]').forEach(x=>{x.setAttribute('aria-selected',x===b?'true':'false');if(x.dataset.activeClass)x.className=x===b?x.dataset.activeClass:x.dataset.inactiveClass;});p.setAttribute('aria-labelledby',b.id);if(b.dataset.tabHref){const a=b.closest('section').querySelector('a');if(a){a.href=b.dataset.tabHref;a.textContent=b.dataset.tabCta;}}});document.addEventListener('keydown',e=>{const b=e.target.closest('[role="tab"][data-tab-image]');if(!b||!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;const bs=Array.from(b.parentElement.querySelectorAll('[role="tab"]'));let i=bs.indexOf(b);i=e.key==='Home'?0:e.key==='End'?bs.length-1:(i+(e.key==='ArrowRight'?1:-1)+bs.length)%bs.length;e.preventDefault();bs[i].focus();bs[i].click();});'''


def main():
    for lang in ['DE','EN']:
        (OUT/lang).mkdir(parents=True,exist_ok=True)
        for p in PAGES:
            id=p['id'];doc,inv,base=use_original(id)
            original_sections=len(outer_sections(doc))
            if id=='01':build_home(doc,inv,lang)
            elif id in ['02','17','22']:build_hub(doc,inv,id,lang)
            elif id in ['03','04']:build_service(doc,inv,id,lang)
            elif id in ['05','06','07','08','09']:build_business_grid(doc,inv,id,lang)
            elif id in OFFER_IDS:build_solution(doc,inv,id,lang)
            elif id in ['18','19','20','21','23','24']:build_case(doc,inv,id,lang)
            elif id=='25':build_contact(doc,inv,lang)
            else:build_legal(doc,inv,id,lang)
            global_copy_and_links(doc,id,lang)
            style=etree.SubElement(doc.find('head'),'style',id='frontend-media-labels');style.text=STYLE
            script=etree.SubElement(doc.find('body'),'script');script.text=SCRIPT
            simplify_data_assets(doc)
            main_text=doc.xpath('//main')[0].text_content()
            assert not re.search(r'lorem ipsum|Screenshot [123]|CTA Label|This is the (?:heading|description|button|alt)|40% faster',main_text,re.I),(id,lang,'placeholder remains')
            dest=OUT/lang/(p['slug']+'.html')
            dest.write_bytes(etree.tostring(doc,method='html',encoding='utf-8',doctype='<!DOCTYPE html>'))
            REPORT['pages'].append({'id':id,'slug':p['slug'],'language':lang,'html':str(dest),'original_reference':base,'source_http_status':REFS[p['slug']]['http_status'],'original_sections':original_sections,'final_sections':len(outer_sections(doc)),'text_source':COPY.get(id,{}).get(lang,{}).get('sourceUrl'),'visible_placeholders':0,'status':'legal-text-pending' if id in ['26','27'] else 'prepared'})
    (ROOT/'build-report.json').write_text(json.dumps(REPORT,ensure_ascii=False,indent=2))
    (ROOT/'media-placement-report.json').write_text(json.dumps(MEDIA_USES,ensure_ascii=False,indent=2))
    print(json.dumps({'html_pages':len(REPORT['pages']),'media_placements':len(MEDIA_USES),'output':str(OUT)},indent=2))


if __name__=='__main__':main()
