#!/usr/bin/env python3
"""Revision 4: connected visual stories, visitor journeys and a sourced ROI model."""
from pathlib import Path
from copy import deepcopy
from lxml import html, etree
import importlib.util, json, re, shutil
from urllib.parse import urlencode, urlsplit, parse_qs
from roi_component import render_roi_panel, CSS as ROI_CSS, SCRIPT as ROI_SCRIPT
from journey_enhancements import enhance, STYLE as JOURNEY_CSS, SCRIPT as JOURNEY_SCRIPT

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
spec=importlib.util.spec_from_file_location('higherd_previous_builder',BASE/'build_website.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.OUT=HERE/'html';m.SHARED=m.OUT/'assets';m.SHARED.mkdir(parents=True,exist_ok=True)
m.MEDIA=json.loads((HERE/'service-product-media.json').read_text())
DETAILS=json.loads((HERE/'detail-case-slots.json').read_text())['pages']
LINKS=json.loads((HERE/'detail-case-links.json').read_text())
QUOTE=json.loads((HERE/'quote-and-brand.json').read_text())
PLAN=json.loads((HERE/'visual-loop-proposal.json').read_text())
JOURNEY=json.loads((HERE/'journey-copy-proposal.json').read_text())
NARRATIVES=PLAN['page_narratives']
for asset,family in PLAN['family_overrides'].items():m.MEDIA['assets'][asset]['visual_family_id']=family
for pid,slots in PLAN['placements'].items():
    if pid not in m.MEDIA['pages']:continue
    media=m.MEDIA['pages'][pid]
    for role,value in slots.items():
        asset=value['asset'] if isinstance(value,dict) else value
        if role in ['environment','challenge','evidence','hero']:media[role]=asset
    if 'environment' in slots:media['primary']=media['hero']=media['environment']
    gallery=[slots['gallery-'+str(i)] for i in [1,2,3] if 'gallery-'+str(i) in slots]
    if gallery:media['gallery']=[x['asset'] if isinstance(x,dict) else x for x in gallery]
    if pid=='05':media['cards']=[slots['offer-card-'+x] for x in ['06','07','08','09']]
    media['lead_rule']='Use the same named scenario through context, work, control and follow-up. Related applications must be labelled.'
PLAN['counting_rule']='At most two uses of an underlying content image or motif per language; crops and related renderings count together. Home active panels are the same placement as their selected tabs.'
PLAN['limits']={'maximum_per_family_per_locale':2}
PLAN['image_architecture']='Context → work and responsibility → controlled decision → measured outcome → next decision.'
PLAN['retired_assets']=['higherd_ai_panel']
PLAN['reuse_justifications']=PLAN.get('intentional_paired_representations',[])
m.MEDIA['image_plan']='revision4/image-plan.json'
(HERE/'image-plan.json').write_text(json.dumps(PLAN,ensure_ascii=False,indent=2))
(HERE/'service-product-media.json').write_text(json.dumps(m.MEDIA,ensure_ascii=False,indent=2))
m.CASES.update(DETAILS)
if (HERE/'aligned-copy.json').exists():
    for pid,langs in json.loads((HERE/'aligned-copy.json').read_text()).get('pages',{}).items():
        for lang,data in langs.items():
            m.CASES[pid][lang]['sections'].update(data.get('sections',data))
m.MEDIA_USES=[]
PROFILE='https://de.linkedin.com/in/vitenaxhori'
CASES=set(['18','19','20','21','23','24'])
DETAIL_IDS=set(DETAILS)
REPORT={'revision':4,'source':'https://hgwebsite.netlify.app','request':[
 'Show a named visual story from work context to decision, impact and the next action.',
 'Connect each use case to business impact and its relevant offer; preserve contact context.',
 'Make the 800% ROI model visible with source assumptions and interactive calculation.',
 'Use each content motif once wherever possible and never more than twice per language.',
 'Use the full existing project-image range, especially on Project Management and Project Intelligence.',
 'Use people in operational settings for Workforce Management and relevant platform views for Workforce Intelligence.',
 'Follow the original frontend image architecture: reality, responsibility, workflow, evidence.',
 'Remove decorative pink/violet image overlays while preserving the original layout and brand controls.'
], 'pages':[]}


def placement(page,role):
    value=PLAN['placements'][page][role]
    return {'asset':value} if isinstance(value,str) else value


def asset_for(page,role):
    return placement(page,role)['asset']


def primary_asset(pid):
    plan=m.MEDIA['pages'][pid]
    for key in ['card','lead','hero','environment','dashboard','cards','views','mosaic','optional_context']:
        value=plan.get(key)
        if value:return value[0] if isinstance(value,list) else value
    raise KeyError('No media lead '+pid)


def media_label(record,lang):
    kind=record.get('kind','')
    truth=record.get('truth_classification','')
    if kind=='product_screen' or 'demo' in truth:
        return m.tx(lang,'Beispielansicht; simulierte Daten','Example view; simulated data')
    if 'measurement' in truth or 'measure' in record.get('path',''):
        return m.tx(lang,'Messvorlage; keine Messwerte','Measurement template; no measured values')
    if kind=='model':return m.tx(lang,'Higherd-Modell','Higherd model')
    if kind=='project_concept':return m.tx(lang,'Illustratives Projektkonzept','Illustrative project concept')
    if 'illustrative' in truth or kind=='project_concept':
        return m.tx(lang,'Illustrative Szene','Illustrative scene')
    value=m.lang_value(record.get('caption') or '',lang)
    if record.get('credit'):value+='; '+record['credit']
    return value


def is_photo(record):
    return record.get('kind') in ['photo','project_photo','portrait','photomontage','service_photo','illustrative_photo'] or record.get('truth_classification') in ['existing_illustrative_people_scene','existing_ai_created_service_photo']


def image_into(img,asset_id,lang,page_id,role,caption=True,context=None,photo=None):
    asset_id=asset_for(page_id,role)
    record,path=m.asset_record(asset_id,lang);src=m.copy_asset(path);w,h=m.img_dimensions(path)
    img.set('src',src);img.attrib.pop('srcset',None)
    img.set('width',str(w));img.set('height',str(h));img.set('loading','eager');img.set('decoding','async')
    img.set('alt',m.lang_value(record.get('alt') or record.get('caption') or asset_id,lang))
    img.set('data-source-asset',asset_id);img.set('data-media-role',role)
    photograph=is_photo(record) if photo is None else photo
    options=placement(page_id,role)
    fit=options.get('fit') or ('contain' if record.get('project') or record.get('kind')=='project_concept' else 'cover' if photograph else 'contain')
    position=options.get('object_position',record.get('object_position','center')) if photograph else 'center'
    label=media_label(record,lang)
    parent=img.getparent()
    if role in ['environment','challenge','evidence']:
        parent.set('class','r4-media-frame');parent.attrib.pop('style',None)
        # The old portrait mask cropped landscape project views. Keep the two-column
        # section, while allowing each image to retain its actual proportions.
        outer=parent.getparent()
        if 'max-w-70' in outer.get('class',''):outer.set('class','relative w-full')
        parent.set('data-loop-case',m.lang_value(NARRATIVES[page_id]['case_tag'],lang))
        parent.set('data-loop-role',role)
        img.set('class','r4-media-image');img.set('style','object-fit:'+fit+';object-position:'+position)
        number=['environment','challenge','evidence'].index(role)
        caption_box=etree.SubElement(parent,'div',{'class':'r4-media-caption'})
        etree.SubElement(caption_box,'span',{'class':'r4-media-kicker'}).text=f'{number+1:02d} · '+m.lang_value(NARRATIVES[page_id]['case_tag'],lang)
        etree.SubElement(caption_box,'p',{'class':'r4-media-purpose'}).text=NARRATIVES[page_id]['purpose_bridges'][lang][number]
        etree.SubElement(caption_box,'small',{'class':'media-truth'}).text=label
    elif role.startswith('gallery-'):
        img.set('class','r4-gallery-image');img.set('style','object-fit:'+fit+';object-position:'+position)
    elif role.startswith('hub-card-'):
        img.set('class','r4-hub-image');img.set('style','object-fit:'+fit+';object-position:'+position)
        img.set('data-truth-label',label)
    else:
        # Homepage and catalogue stay in their original sections and containers.
        img.set('style','position:relative;display:block;width:100%;height:auto;max-height:530px;object-fit:'+fit+';object-position:'+position)
        parent.set('style','position:relative;display:block;height:auto;aspect-ratio:auto;background:white;overflow:hidden')
        if caption:
            note=etree.SubElement(parent,'div',{'class':'r4-inline-caption'})
            etree.SubElement(note,'span',{'class':'media-truth'}).text=label
    m.MEDIA_USES.append({'page':page_id,'language':lang,'role':role,'asset':asset_id,
                        'source_path':str(path),'delivered_path':src,'kind':record.get('kind'),
                        'fit':fit,'object_position':position,'caption':label,'alt':img.get('alt')})


m.primary_asset=primary_asset;m.image_into=image_into


def original_case():
    root=BASE/'reference/signature-plan-process'
    return html.fromstring((root/'local-static.html').read_bytes()),json.loads((root/'inventory.json').read_text())


def use_original(pid):
    if pid in DETAIL_IDS:
        d,i=original_case();return d,i,'signature-plan-process'
    return m.use_original(pid)


def page_title(pid,lang):
    return m.fields(pid,lang).get('title') or (m.CASES.get(pid,{}).get(lang,{}).get('sections',{}).get('1') or [m.BY_ID[pid]['title']])[0]


def case_link(pid,lang):
    cases={'03':m.DB['demos']['one'],'04':'18','06':'18','07':m.DB['demos']['five'],
           '08':'19','09':'20','10':m.DB['demos']['one'],'11':'18','12':m.DB['demos']['five'],
           '13':m.DB['demos']['one'],'14':'19','15':'20','16':'21',
           '18':'11','19':'14','20':'15','21':'16','23':'25','24':'25'}
    target={'06':'20','07':'18'}.get(pid,JOURNEY['pages'][pid]['case_cta']['target_page'])
    return m.local_href(target,lang)


def build_detail(doc,inv,pid,lang):
    for number,values in m.CASES[pid][lang]['sections'].items():m.apply_slots(doc,inv,int(number),values)
    plan=m.MEDIA['pages'][pid]
    for number,key in [(2,'environment'),(3,'challenge'),(4,'evidence')]:
        asset=asset_for(pid,key)
        image_into(m.section(doc,inv,number).xpath('.//img')[0],asset,lang,pid,key)
    gallery=m.section(doc,inv,7)
    for child in list(gallery):gallery.remove(child)
    gallery.set('class','bg-white r4-gallery-section')
    wrap=etree.SubElement(gallery,'div',{'class':'r4-gallery-wrap'})
    narrative=NARRATIVES[pid]
    etree.SubElement(wrap,'p',{'class':'r4-eyebrow'}).text=m.lang_value(narrative['case_tag'],lang)
    etree.SubElement(wrap,'h2',{'class':'r4-gallery-heading'}).text=m.lang_value(narrative['gallery_heading'],lang)
    mode=narrative['gallery_mode']
    intro=m.tx(lang,'Drei Ansichten; ein Arbeitszusammenhang. Öffnen Sie den zugehörigen Ablauf und prüfen Sie anschließend die Wirkung.','Three views; one working context. Open the related workflow, then assess its impact.')
    if mode=='related_applications':intro=m.tx(lang,'Weitere Anwendungen derselben Methode. Die Motive zeigen unterschiedliche Projekte; jedes Beispiel führt zum passenden Arbeitsablauf.','Further applications of the same method. These images show different projects; each example leads to its relevant workflow.')
    if pid=='23':intro=m.tx(lang,'Prüfqualität messen und dieselbe Messlogik auf weitere Arbeitspakete übertragen. Die Projektmotive sind separate Anwendungsbeispiele.','Measure review quality, then apply the same measurement logic to other work packages. The project images are separate application examples.')
    if pid=='20':intro=m.tx(lang,'Option A und B sind Alternativen im selben Planungsszenario. Verfügbarkeit und Nachweise ergänzen den Vergleich; nach der Umsetzung wird die Entwicklung erneut geprüft.','Options A and B are alternatives within the same planning scenario. Availability and evidence inform the comparison; after implementation, the change is reviewed again.')
    if pid=='06':intro=m.tx(lang,'Detail, Bauabschnitt und Nutzungskontext gehören zu Gateway Gardens. Die Fotos erklären den Arbeitszusammenhang; die Kapazitätssimulation oben zeigt die zugehörige Entscheidungsfrage.','Detail, work area and operating context all belong to Gateway Gardens. The photographs explain the work; the capacity scenario above shows the related decision.')
    etree.SubElement(wrap,'p',{'class':'r4-gallery-intro'}).text=intro
    grid=etree.SubElement(wrap,'div',{'class':'r4-story-grid'})
    targets=narrative['next_page_ids']
    for i in range(3):
        role='gallery-'+str(i+1);asset=asset_for(pid,role);record,_=m.asset_record(asset,lang)
        target=targets[min(i,len(targets)-1)]
        card=etree.SubElement(grid,'article',{'class':'r4-story-card','data-r4-gallery':mode,
            'data-loop-case':m.lang_value(narrative['case_tag'],lang),'data-loop-role':role})
        img=etree.SubElement(card,'img');image_into(img,asset,lang,pid,role)
        body=etree.SubElement(card,'div',{'class':'r4-story-body'})
        kicker=(m.tx(lang,'Anwendung','Application') if mode=='related_applications' else m.tx(lang,'Ansicht','View'))+' '+str(i+1)
        if pid=='20':kicker=m.tx(lang,['Option A','Option B','Entscheidungsgrundlage'],['Option A','Option B','Decision evidence'])[i]
        etree.SubElement(body,'p',{'class':'r4-eyebrow'}).text=kicker
        title=placement(pid,role).get('caption') or record.get('caption') or record['alt']
        etree.SubElement(body,'h3').text=m.lang_value(title,lang)
        etree.SubElement(body,'p',{'class':'r4-story-description'}).text=m.lang_value(record.get('caption') or record['alt'],lang)
        etree.SubElement(body,'small',{'class':'media-truth'}).text=media_label(record,lang)
        etree.SubElement(body,'a',{'href':m.local_href(target,lang),'class':'r4-text-link'}).text=m.tx(lang,'Weiter: ','Continue: ')+page_title(target,lang)+' →'
    closing=etree.SubElement(wrap,'p',{'class':'r4-loop-close'})
    closing.text=m.lang_value(narrative['close_loop'],lang)+' '
    etree.SubElement(closing,'a',{'href':m.local_href(JOURNEY['pages'][pid]['impact_page'],lang)+'#outcome'}).text=m.tx(lang,'Wirkung prüfen →','Assess the impact →')
    for a in m.section(doc,inv,4).xpath('.//a'):
        a.set('href',case_link(pid,lang))
    if pid in ['23','24']:
        other='24' if pid=='23' else '23'
        for a in m.section(doc,inv,8).xpath('.//a'):a.set('href',m.local_href(other,lang))
    features=LINKS['pages'].get(pid,{}).get('section5Links',[])
    if features:
        headings=m.section(doc,inv,5).xpath('.//h3')
        for item in features:
            h=headings[item['itemIndex']]
            target=m.local_href(item['canonicalPageId'],lang) if item.get('canonicalPageId') else LINKS['demoUrls'][item['demo']]
            text=h.text;h.text=None
            etree.SubElement(h,'a',{'href':target,'class':'hover:underline'}).text=text


def active_navigation(doc,pid,lang):
    # A reused case template must keep the actual page's navigation context.
    if pid in ['02','03','04']:target='02'
    elif '05'<=pid<='16':target='05'
    elif '17'<=pid<='24':target='17'
    elif pid=='25':target='25'
    else:target=None
    prefix='flex items-center gap-1 rounded-lg px-3 py-2 text-m font-medium transition-colors '
    inactive='text-slate-950 hover:bg-slate-100 hover:text-slate-900'
    active='bg-slate-100 text-slate-900'
    for a in doc.xpath('/html/body/header//nav[not(@id)]/a'):
        selected=bool(target and a.get('href')==m.local_href(target,lang))
        a.set('class',prefix+(active if selected else inactive))
        if selected:a.set('aria-current','page' if target==pid else 'true')
        else:a.attrib.pop('aria-current',None)


def patch_home(doc,inv,lang):
    m.build_home(doc,inv,lang)
    s=m.section(doc,inv,2)
    s.xpath('.//h2')[0].text=m.tx(lang,'Higherd in Aktion','See Higherd in action')
    # Each authored tab gets its own relevant source view; active IMG is the same placement.
    for index,b in enumerate(s.xpath('.//*[@role="tab"]')):
        item=PLAN['home_product_tabs'][index];record,path=m.asset_record(item['asset'],lang)
        b.set('data-tab-image',m.copy_asset(path));b.set('data-tab-alt',m.lang_value(record.get('alt') or record['caption'],lang))
        b.set('data-tab-label',media_label(record,lang));b.set('data-tab-fit','contain')
        label=m.lang_value(item['label'],lang)
        if len(b):
            for child in b:child.tail=label
        else:b.text=label
        b.set('data-source-asset',item['asset'])
    # Keep the existing original Home AI section and its blue colour treatment.
    ai=m.section(doc,inv,4)
    for text in list(ai.xpath('.//text()')):
        value=str(text).replace('Vitena Intelligence','Higherd AI').replace('Vitena AI','Higherd AI')
        if text.is_tail:text.getparent().tail=value
        else:text.getparent().text=value
    for oldimg in ai.xpath('.//img'):
        holder=oldimg.getparent();holder.getparent().remove(holder)
    for a in ai.xpath('.//a[contains(@href,"linkedin.com")]'):a.getparent().remove(a)
    # The original grid already includes a right column; put the real AI panel there.
    grid=ai.xpath('.//div[contains(@class,"lg:grid-cols-[minmax")]')[0]
    right=grid[-1];right.attrib.pop('aria-hidden',None)
    right.set('class','relative py-12 sm:py-14 lg:py-20')
    frame=etree.SubElement(right,'div',{'class':'relative aspect-4/3 overflow-hidden rounded-3xl shadow-lg ring-1 ring-slate-200/60'})
    img=etree.SubElement(frame,'img',{'style':'position:absolute;width:100%;height:100%;inset:0'})
    image_into(img,m.MEDIA['pages']['01'].get('ai','higherd_ai_panel'),lang,'01','higherd-ai')
    # Keep the original blue background, copy and CTA; no human follow link in the AI block.
    for p in ai.xpath('.//p'):
        if p.text and ('Pilot' in p.text or 'pilot' in p.text):
            p.text=m.tx(lang,'Higherd AI macht aus einer beschriebenen Arbeitssituation prüfbare Rollenanforderungen. Die verantwortliche Person prüft die Vorschläge und entscheidet.','Higherd AI turns a described work situation into reviewable role requirements. The accountable person reviews the proposals and decides.')
    q=m.section(doc,inv,6)
    bridge=q.xpath('.//div[contains(@class,"order-2")]/a')[0]
    spans=bridge.xpath('./span')
    spans[0].text='Vitena Xhori · Owner & CEO'
    spans[1].text='“'+QUOTE['quote'][lang]['text']+'”'
    spans[2].text=QUOTE['followVitena'][lang]
    bridge.set('href',PROFILE)
    # The original quote icon and signature remain beside the human quotation.
    for node in q.xpath('.//span[normalize-space(text())="Site.OS"]'):node.text='Workforce Intelligence'
    # The company/team dashboard is the initial Workforce Intelligence tab.
    stream=m.section(doc,inv,3);buttons=stream.xpath('.//*[@role="tab"]')
    for b,target in zip(buttons,['06','07','08','09']):
        asset=PLAN['home_stream_tabs'][target];record,path=m.asset_record(asset,lang)
        b.set('data-tab-image',m.copy_asset(path));b.set('data-tab-alt',m.lang_value(record.get('alt') or record['caption'],lang))
        b.set('data-source-asset',asset)
        b.set('data-tab-fit','cover' if is_photo(record) else 'contain')
        b.set('data-tab-position',record.get('object_position','center'))
        b.set('data-tab-label',media_label(record,lang))
    if len(buttons)==4:
        b=buttons[3];panel=stream.xpath('.//*[@role="tabpanel"]')[0];img=panel.xpath('.//img')[0]
        img.set('src',b.get('data-tab-image'));img.set('alt',b.get('data-tab-alt'))
        img.set('data-source-asset',PLAN['home_stream_tabs']['09'])
        img.set('style',re.sub(r'object-fit:[^;]+','object-fit:contain',img.get('style',''))+';height:calc(100% - 22px);bottom:auto')
        for label in panel.xpath('.//div[contains(@class,"r2-media-label")]'):label.set('class','r2-media-label r2-platform-label')
        for note in panel.xpath('.//span[contains(@class,"media-truth")]'):note.text=b.get('data-tab-label')
        for use in m.MEDIA_USES:
            if use['page']=='01-streams' and use['language']==lang:
                asset=PLAN['home_stream_tabs']['09'];record,path=m.asset_record(asset,lang)
                use.update(asset=asset,source_path=str(path),delivered_path=img.get('src'),kind=record['kind'],fit='contain',caption=b.get('data-tab-label'),alt=img.get('alt'))
        for button in buttons:
            selected=button is b;button.set('aria-selected',str(selected).lower())
            button.set('class',button.get('data-active-class') if selected else button.get('data-inactive-class'))
        panel.set('aria-labelledby',b.get('id'))
        for a in stream.xpath('.//a'):a.set('href',m.local_href('09',lang));a.text=m.tx(lang,'Workforce Intelligence entdecken','Explore Workforce Intelligence')


def brand_and_metadata(doc,lang):
    for text in list(doc.xpath('//text()[not(ancestor::style) and not(ancestor::script)]')):
        value=str(text)
        for old in ['Vitena Intelligence','VITENA INTELLIGENCE','Vitena AI','VITENA AI']:
            value=value.replace(old,'Higherd AI')
        if value=='Higherd. Alle Rechte vorbehalten.':value=' '+value
        if value!=str(text):
            if text.is_tail:text.getparent().tail=value
            else:text.getparent().text=value
    for el in doc.xpath('//*[@alt or @title or @aria-label]'):
        for attr in ['alt','title','aria-label']:
            if attr in el.attrib:
                value=el.get(attr)
                for old in ['Vitena Intelligence','Vitena AI']:value=value.replace(old,'Higherd AI')
                el.set(attr,value)
    for a in doc.xpath('//footer//a[@aria-label="LinkedIn"]'):a.set('href',PROFILE)


def neutral_image_surrounds(doc):
    removed=[]
    for el in list(doc.xpath('//main//div[@class]')):
        cls=el.get('class','')
        decorative=(('bg-fuchsia-' in cls and 'blur-' in cls)
                    or ('bg-violet-' in cls and 'blur-' in cls)
                    or ('bg-purple-500/20' in cls and 'rounded-full' in cls)
                    or ('radial-gradient' in cls and '237_233_254' in cls))
        if decorative and not len(el) and not el.text_content().strip():
            removed.append(cls);el.getparent().remove(el)
    return removed


STYLE='''
.r2-media-label{position:absolute;z-index:2;left:16px;right:16px;bottom:8px;font-size:10px;line-height:1.25;color:var(--color-slate-500);background:transparent;pointer-events:none}
.r2-photo-label{color:white;text-shadow:0 1px 3px #000;bottom:8px}
.r2-card-truth{margin-top:8px;font-size:10px;line-height:1.3;color:rgba(255,255,255,.8)}
.r2-gallery-truth{display:block;margin-top:8px;font-size:10px;line-height:1.3;font-weight:400;color:rgba(255,255,255,.85)}
[data-r2-gallery]::before{opacity:1!important;z-index:1;pointer-events:none}
[data-r2-gallery="platform"]::before{height:128px;background-image:linear-gradient(to top,rgba(0,0,0,.76) 0%,rgba(0,0,0,.66) 88%,transparent 100%)}
[data-r2-gallery]::after{pointer-events:none}
[data-r2-gallery]>a>span{white-space:normal!important;text-overflow:clip!important}
#mobile-navigation{background:var(--color-white);border-top:1px solid var(--color-slate-200);padding:16px 24px}#mobile-navigation[hidden]{display:none}#mobile-navigation a{display:block;padding:10px 0;color:var(--color-slate-900);font-weight:600}
@media(min-width:1024px){#mobile-navigation{display:none}}
'''
SCRIPT=m.SCRIPT.replace("im.alt=b.dataset.tabAlt||'';","im.alt=b.dataset.tabAlt||'';if(b.dataset.tabFit){im.style.objectFit=b.dataset.tabFit;im.style.objectPosition=b.dataset.tabPosition||'center';im.style.height=b.dataset.tabFit==='cover'?'100%':'calc(100% - 22px)';const note=p.querySelector('.r2-media-label');if(note)note.className='r2-media-label '+(b.dataset.tabFit==='cover'?'r2-photo-label':'r2-platform-label');}")


def main():
    shutil.copyfile(BASE/'sitemap.json',HERE/'sitemap.json')
    for lang in ['DE','EN']:
        (m.OUT/lang).mkdir(parents=True,exist_ok=True)
        for page in m.PAGES:
            pid=page['id'];doc,inv,base=use_original(pid)
            if pid in DETAIL_IDS or pid in CASES:build_detail(doc,inv,pid,lang)
            elif pid=='01':patch_home(doc,inv,lang)
            elif pid in ['02','17','22']:m.build_hub(doc,inv,pid,lang)
            elif pid=='05':m.build_business_grid(doc,inv,pid,lang)
            elif pid=='25':m.build_contact(doc,inv,lang)
            else:m.build_legal(doc,inv,pid,lang)
            m.global_copy_and_links(doc,pid,lang);brand_and_metadata(doc,lang);active_navigation(doc,pid,lang)
            enhance(doc,inv,pid,lang,m,JOURNEY,NARRATIVES,PLAN,page_title,render_roi_panel)
            removed=neutral_image_surrounds(doc)
            etree.SubElement(doc.find('head'),'style',id='visual-journey-revision4').text=JOURNEY_CSS+ROI_CSS
            etree.SubElement(doc.find('body'),'script').text=JOURNEY_SCRIPT+ROI_SCRIPT
            m.simplify_data_assets(doc)
            text=doc.xpath('//main')[0].text_content()
            assert not re.search(r'lorem ipsum|Screenshot [123]|CTA Label|This is the (?:heading|description|button|alt)|40% faster|Vitena Intelligence|Vitena AI',text,re.I),(pid,lang,'unresolved copy')
            out=m.OUT/lang/(page['slug']+'.html')
            out.write_bytes(etree.tostring(doc,method='html',encoding='utf-8',doctype='<!DOCTYPE html>'))
            REPORT['pages'].append({'id':pid,'slug':page['slug'],'language':lang,'html':str(out),
                                     'original_reference':base,'final_sections':len(m.outer_sections(doc)),
                                     'removed_decorations':len(removed),
                                     'status':'legal-text-pending' if pid in ['26','27'] else 'prepared'})
    (HERE/'build-report.json').write_text(json.dumps(REPORT,ensure_ascii=False,indent=2))
    (HERE/'media-placement-report.json').write_text(json.dumps(m.MEDIA_USES,ensure_ascii=False,indent=2))
    print(json.dumps({'html_pages':len(REPORT['pages']),'case_template_detail_pages':len(DETAIL_IDS),
                       'media_placements':len(m.MEDIA_USES),'output':str(m.OUT)},indent=2))


if __name__=='__main__':main()
