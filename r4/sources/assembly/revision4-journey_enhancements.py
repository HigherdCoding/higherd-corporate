"""Revision 4 presentation and navigation; no additional top-level page sections."""
from lxml import etree
from urllib.parse import urlencode, urlsplit, parse_qs
import json

STYLE = '''
.r4-media-frame{width:100%;overflow:hidden;border:1px solid #e2e8f0;border-radius:24px;background:#fff;box-shadow:0 10px 24px #0f172a0b}
.r4-media-image{position:relative!important;display:block;width:100%!important;height:340px!important;max-height:none;inset:auto!important;background:#fff;padding:0!important}
.r4-media-caption{position:relative;padding:16px 20px 18px;border-top:1px solid #e2e8f0;background:#fff}
.r4-media-kicker,.r4-eyebrow{display:block;color:#4f46e5;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;line-height:1.55}
.r4-media-purpose{margin:7px 0;color:#334155;font-size:14px;line-height:1.5}
.media-truth{display:block;color:#64748b;font-size:10px;line-height:1.5}
.r4-inline-caption{padding:10px 14px;background:white;border-top:1px solid #f1f5f9}
.r4-gallery-section{padding:56px 24px 64px}
.r4-gallery-wrap{max-width:1152px;margin:0 auto}
.r4-gallery-heading{font-size:30px;font-weight:700;line-height:1.2;color:#0f172a;margin:8px 0 12px;letter-spacing:-.02em}
.r4-gallery-intro{max-width:850px;font-size:16px;line-height:1.6;color:#475569;margin:0 0 28px}
.r4-story-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.r4-story-card{min-width:0;display:flex;flex-direction:column;border:1px solid #e2e8f0;border-radius:18px;background:#fff;overflow:hidden;box-shadow:0 4px 12px #0f172a06;transition:box-shadow .15s,border-color .15s}
.r4-story-card:hover,.r4-story-card:focus-within{border-color:#4f46e5;box-shadow:0 8px 22px #0f172a12}
.r4-gallery-image{display:block;width:100%;height:230px;background:#fff;object-fit:contain;object-position:center;border-bottom:1px solid #e2e8f0}
.r4-story-body{padding:20px;display:flex;flex-direction:column;align-items:flex-start;flex:1;gap:8px}
.r4-story-body h3{font-size:18px;font-weight:700;line-height:1.35;color:#0f172a}
.r4-story-description{font-size:13px;line-height:1.5;color:#475569}
.r4-text-link,.r4-loop-close a{font-size:13px;line-height:1.4;font-weight:650;color:#4f46e5;text-decoration:none}
.r4-text-link{margin-top:auto;padding-top:14px}
.r4-text-link:hover,.r4-loop-close a:hover{text-decoration:underline}
.r4-loop-close{border-left:3px solid #4f46e5;padding:12px 18px;margin-top:24px;background:#f8fafc;color:#334155;font-size:14px;line-height:1.65}
.r4-loop-nav{max-width:1152px;margin:28px auto 0;padding:0 24px;text-align:left}
.r4-loop-nav>p{font-size:12px;font-weight:650;color:#475569;margin-bottom:10px}
.r4-loop-nav ol{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.r4-loop-nav li{min-width:0}
.r4-loop-nav a{height:100%;display:flex;gap:9px;align-items:center;padding:11px 12px;background:white;border:1px solid #e2e8f0;border-radius:10px;color:#334155;font-size:12px;line-height:1.35}
.r4-loop-nav a:hover,.r4-loop-nav a:focus-visible{border-color:#4f46e5;color:#4f46e5}
.r4-loop-nav .r4-step-number{font-size:11px;font-weight:700;color:#4f46e5}
.r4-stage-path{max-width:1152px;margin:14px auto 0;padding:0 24px;display:flex;flex-wrap:wrap;justify-content:center;gap:8px;color:#64748b;font-size:11px}
.r4-stage-path a:hover{color:#4f46e5}
.r4-final-actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px;align-items:center}
.r4-action{display:inline-flex;align-items:center;padding:12px 18px;border-radius:10px;font-size:14px;line-height:1.4;font-weight:600;background:#4f46e5;color:white;border:1px solid #4f46e5}
.r4-action--secondary{background:white;color:#334155;border-color:#cbd5e1}
.r4-action:hover{filter:brightness(.96)}
.r4-return-links{display:flex;gap:18px;flex-wrap:wrap;margin-top:20px;font-size:13px;color:#4f46e5}
.r4-cta-column{width:100%;max-width:520px;flex-shrink:0}.r4-cta-column .r4-final-actions{margin-top:0}.higherd-roi{position:relative;text-align:left}.higherd-roi--compact{max-width:1152px;margin:32px auto 0!important}
.r4-hub-link{display:flex!important;position:relative!important;flex-direction:column!important;aspect-ratio:auto!important;background:#fff;border:1px solid #e2e8f0;border-radius:18px;overflow:hidden;box-shadow:0 4px 12px #0f172a06}
.r4-hub-link:before,.r4-hub-link:after{display:none!important}
.r4-hub-image{position:relative!important;inset:auto!important;width:100%!important;height:240px!important;display:block;object-fit:contain;background:#fff;opacity:1!important;transform:none!important}
.r4-hub-body{position:relative;padding:20px 22px 24px;background:#fff;color:#0f172a}
.r4-hub-body h2{font-size:22px;font-weight:700;line-height:1.3;margin:8px 0 10px;color:#0f172a}
.r4-hub-body p{font-size:14px;line-height:1.6;color:#475569}
.r4-hub-body small{margin-top:12px}
.r4-hub-actions{display:flex;flex-wrap:wrap;gap:12px;max-width:1152px;margin:28px auto 0}
.r4-card-bridge{font-size:12px;line-height:1.55;color:#4f46e5;margin-top:12px;border-top:1px solid #e2e8f0;padding-top:12px}
.r4-tab-purpose{font-size:15px;line-height:1.6;color:#334155;margin:12px 0}
.r4-tab-action{display:inline-block;font-size:14px;color:#4f46e5;font-weight:650;margin:4px 0 12px}
.r4-home-story{padding:16px 24px;background:#fff;border-top:1px solid #e2e8f0}
.r4-home-intro{max-width:820px;margin:16px auto 24px;font-size:16px;line-height:1.65;color:#475569;text-align:center}
.r4-proof-note{max-width:1152px;margin:28px auto 0;padding:24px;border:1px solid #e2e8f0;border-radius:16px;background:#fff8ee}
.r4-proof-note strong{display:block;font-size:28px;color:#0f172a;line-height:1.25;margin-bottom:10px}
.r4-proof-note p{font-size:15px;line-height:1.6;color:#334155}
.r4-proof-note small{display:block;margin-top:12px;font-size:11px;color:#64748b;line-height:1.5}
.r4-contact-context{margin-bottom:20px;padding:18px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;color:#334155;font-size:14px;line-height:1.6}
.r4-contact-context[hidden]{display:none}
.r4-contact-context a{display:block;color:#4f46e5;font-weight:600;margin-top:8px}
.r4-impact-links{margin:24px auto;max-width:1152px;padding:0 24px;display:flex;flex-wrap:wrap;gap:14px}
#mobile-navigation{background:#fff;border-top:1px solid #e2e8f0;padding:16px 24px}#mobile-navigation[hidden]{display:none}#mobile-navigation a{display:block;padding:10px 0;color:#0f172a;font-weight:600}
@media(min-width:1024px){#mobile-navigation{display:none}}
@media(max-width:767px){.r4-story-grid{grid-template-columns:1fr}.r4-gallery-image{height:auto;max-height:360px;min-height:180px}.r4-loop-nav ol{grid-template-columns:repeat(2,minmax(0,1fr))}.r4-media-image{height:auto!important;max-height:400px}.r4-gallery-section{padding:40px 20px}.r4-gallery-heading{font-size:26px}.r4-hub-image{height:220px!important}.r4-media-caption{padding:14px 16px}.r4-loop-nav{padding:0 16px}.r4-action{width:100%;justify-content:center}.r4-stage-path{line-height:1.5}.r4-home-story{padding:14px 16px}}
@media print{.r4-story-card,.r4-media-frame,.higherd-roi{break-inside:avoid}.r4-loop-nav a{color:#334155}}
'''

SCRIPT = r'''document.addEventListener('click',e=>{
 const menu=e.target.closest('[data-mobile-menu]');if(menu){const n=document.getElementById(menu.dataset.mobileMenu);n.hidden=!n.hidden;menu.setAttribute('aria-expanded',String(!n.hidden));return;}
 const b=e.target.closest('[data-tab-image]');if(!b)return;const p=document.getElementById(b.dataset.tabPanel);if(!p)return;
 const im=p.querySelector('img');if(!im)return;im.src=b.dataset.tabImage;im.alt=b.dataset.tabAlt||'';im.dataset.sourceAsset=b.dataset.sourceAsset||'';im.style.objectFit=b.dataset.tabFit||'contain';im.style.objectPosition=b.dataset.tabPosition||'center';
 const label=p.querySelector('.media-truth');if(label&&b.dataset.tabLabel)label.textContent=b.dataset.tabLabel;
 const purpose=p.querySelector('.r4-tab-purpose');if(purpose&&b.dataset.tabPurpose)purpose.textContent=b.dataset.tabPurpose;
 const action=p.querySelector('.r4-tab-action')||b.closest('section').querySelector('a');if(action&&b.dataset.tabHref){action.href=b.dataset.tabHref;action.textContent=b.dataset.tabCta;}
 b.closest('section').querySelectorAll('[data-r4-tab-route]').forEach(a=>{if(b.dataset.tabHref){a.href=b.dataset.tabHref;a.textContent=b.dataset.tabCta;}});
 b.parentElement.querySelectorAll('[role="tab"]').forEach(x=>{x.setAttribute('aria-selected',String(x===b));if(x.dataset.activeClass)x.className=x===b?x.dataset.activeClass:x.dataset.inactiveClass;});p.setAttribute('aria-labelledby',b.id);
});
document.addEventListener('keydown',e=>{const b=e.target.closest('[role="tab"][data-tab-image]');if(!b||!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;const bs=Array.from(b.parentElement.querySelectorAll('[role="tab"]'));let i=bs.indexOf(b);i=e.key==='Home'?0:e.key==='End'?bs.length-1:(i+(e.key==='ArrowRight'?1:-1)+bs.length)%bs.length;e.preventDefault();bs[i].focus();bs[i].click();});
(()=>{const form=document.querySelector('form[data-r4-contact]');if(!form)return;const q=new URLSearchParams(location.search);const data=JSON.parse(form.dataset.r4Contact);const interest=q.get('interest'),caseId=q.get('case'),from=q.get('from'),scenario=q.get('scenario');
 const field=document.getElementById('requestType'),subject=document.getElementById('subject');
 if(field&&data.streams.includes(interest)&&!field.value)field.value=interest;
 const trusted=(map,key)=>Object.prototype.hasOwnProperty.call(map,key)&&typeof map[key]==='string'?map[key]:null;
 const selectedCase=trusted(data.cases,caseId),selectedScenario=trusted(data.scenarios,scenario);
 const context=selectedScenario||selectedCase;
 if(subject&&context&&!subject.value)subject.value=context;
 const banner=document.getElementById('r4-contact-context');if(banner&&context){banner.hidden=false;banner.querySelector('p').textContent=data.prefix+context;const back=banner.querySelector('a');const returnPage=trusted(data.pages,from)||trusted(data.pages,caseId);if(returnPage){back.href=returnPage;back.textContent=data.back;}else back.hidden=true;}
})();'''


def enhance(doc,inv,pid,lang,m,JOURNEY,NARRATIVES,PLAN,page_title,render_roi_panel):
    tx=lambda de,en:de if lang=='DE' else en
    sec=lambda n:doc.xpath('//main//section[@data-site-section=$n]',n=str(n))[0]
    content=lambda n:sec(n).xpath('./div[not(@aria-hidden="true") and contains(@class,"max-w-")]')[0]
    local=lambda target:m.local_href(target,lang)
    p=JOURNEY['pages'][pid]
    href=lambda entry:local(entry['target_page'])+('?' + urlencode(entry['query']) if entry.get('query') else '')
    title=lambda target:page_title(target,lang)

    if pid in NARRATIVES:
        anchors={1:'journey',2:'context',3:'decision',4:'workflow',5:'method',6:'outcome',7:'connected-views',8:'next-step'}
        if pid in ['23','24']:anchors[8]='related-impact';anchors[9]='next-step'
        for number,anchor in anchors.items():sec(number).set('id',anchor)
        nav=etree.SubElement(content(1),'nav',{'class':'r4-loop-nav','aria-label':tx('Ihr Weg durch den Anwendungsfall','Your path through the use case')})
        etree.SubElement(nav,'p').text=tx('Vom Arbeitskontext zur nächsten Entscheidung','From work context to the next decision')
        ol=etree.SubElement(nav,'ol')
        items=[(p['stream_page'],tx('Leistung & Aufgabe','Offer & task')),(p['canonical_case_page'],tx('Anwendungsfall','Use case')),(p['impact_page'],tx('Wirkung & ROI','Impact & ROI')),('25',tx('Auf Ihr Projekt übertragen','Apply to your project'))]
        for i,(target,label) in enumerate(items):
            li=etree.SubElement(ol,'li');a=etree.SubElement(li,'a',{'href':href(p['final_secondary']) if target=='25' else local(target)})
            number=etree.SubElement(a,'span',{'class':'r4-step-number'});number.text=f'{i+1:02d}';number.tail=label
        path=etree.SubElement(content(1),'div',{'class':'r4-stage-path'})
        for target,label in [('context',tx('Kontext','Context')),('decision',tx('Arbeitsbedarf','Work need')),('workflow',tx('Entscheidung','Decision')),('outcome',tx('Ergebnis prüfen','Review outcome')),('next-step',tx('Nächster Schritt','Next action'))]:
            a=etree.SubElement(path,'a',{'href':'#'+target});a.text=label
            if target!='next-step':a.tail=' → '
        # The role-specific CTA follows the depicted story, not the old template.
        for a in sec(4).xpath('.//a'):
            a.set('href',href(p['case_cta']))
            for child in list(a):a.remove(child)
            a.text=m.lang_value(p['case_cta']['label'],lang)
        final=sec(9 if pid in ['23','24'] else 8)
        for a in list(final.xpath('.//a')):a.getparent().remove(a)
        holder=final.xpath('./div')[0] if final.xpath('./div') else final
        column=holder.xpath('./div')[1] if len(holder.xpath('./div'))>1 else etree.SubElement(holder,'div')
        column.set('class','r4-cta-column')
        actions=etree.SubElement(column,'div',{'class':'r4-final-actions'})
        for key,cls in [('final_primary','r4-action'),('final_secondary','r4-action r4-action--secondary')]:
            entry=p[key];etree.SubElement(actions,'a',{'href':href(entry),'class':cls}).text=m.lang_value(entry['label'],lang)+' →'
        returns=etree.SubElement(column,'div',{'class':'r4-return-links'})
        targets=[p['stream_page']]
        if pid=='23':targets=['06','07','18']
        if pid=='24':targets=['06','08','09','20','21']
        for target in dict.fromkeys(targets):
            if target!=pid:etree.SubElement(returns,'a',{'href':local(target)}).text=tx('Zurück zu ','Return to ')+title(target)
        # Keep the six operational routes explicit in main content.
        route_targets=[]
        for route in JOURNEY['closed_routes']:
            for source,target in zip(route['path'],route['path'][1:]):
                if source==pid:route_targets.append(target)
        extra=[t for t in dict.fromkeys(route_targets) if t!=pid and t not in targets]
        if extra:
            related=etree.SubElement(sec(5),'div',{'class':'r4-impact-links'})
            for target in extra:etree.SubElement(related,'a',{'href':local(target),'class':'r4-text-link'}).text=title(target)+' →'
        if pid=='24':
            inner=content(5)
            inner.append(render_roi_panel(lang))
            actions[-1].set('href',actions[-1].get('href')+'&scenario=commercial_800')
            # Keep the operational case discovery and the commercial model distinct.
            etree.SubElement(returns,'a',{'href':href(p['final_secondary'])}).text=tx('Anwendungsfall besprechen','Discuss the operational use case')
        if pid=='09':content(6).append(render_roi_panel(lang,compact=True))
        if pid=='23':
            note=etree.SubElement(sec(5),'aside',{'class':'r4-proof-note','id':'engineering-hours'})
            etree.SubElement(note,'strong').text=tx('≥800 Engineering-Stunden pro Monat','≥800 engineering hours per month')
            etree.SubElement(note,'p').text=tx('Geschätztes Potenzial aus dem Higherd-Project-Intelligence-Katalog; 9.600 Stunden pro Jahr bei zwölf vergleichbaren Monaten. Prüfen Sie diesen Ansatz gegen Ihren Ausgangswert, den tatsächlichen Prozessumfang und die Wiederholbarkeit.','Estimated potential in the Higherd Project Intelligence catalogue; 9,600 hours per year over twelve comparable months. Test this estimate against your baseline, actual process scope and repeatability.')
            etree.SubElement(note,'small').text=tx('Quelle: Higherd Portfolio Catalogue, aktualisiert am 26.11.2026. Potenzialschätzung; keine hier nachgewiesene Kundenmessung. Stundenpotenzial und Prozent-ROI sind unterschiedliche Kennzahlen.','Source: Higherd Portfolio Catalogue, updated 26 November 2026. Potential estimate; not a measured customer result demonstrated here. Hours and percentage ROI are separate measures.')
            etree.SubElement(note,'a',{'href':local('24')+'#roi-model','class':'r4-text-link'}).text=tx('Nutzen und Kosten im ROI-Modell verbinden →','Connect benefits and costs in the ROI model →')
    if pid in ['02','17','22']:
        # Keep the original hub grid; attach project, purpose and destination in one card.
        for img in list(sec(1).xpath('.//img[@data-media-role]')):
            a=next(x for x in img.iterancestors() if x.tag=='a')
            heading=a.xpath('.//h2')[0].text_content();target=img.get('data-media-role').replace('hub-card-','')
            image=img;image.getparent().remove(image)
            for child in list(a):a.remove(child)
            a.set('class','r4-hub-link');a.attrib.pop('style',None);a.append(image)
            body=etree.SubElement(a,'div',{'class':'r4-hub-body'})
            etree.SubElement(body,'span',{'class':'r4-eyebrow'}).text=tx('Anwendungsfall','Use case') if pid=='17' else tx('Wirkung prüfen','Assess impact') if pid=='22' else tx('Arbeit → Entscheidung → Wirkung','Work → decision → impact')
            etree.SubElement(body,'h2').text=heading
            if target in NARRATIVES:description=m.lang_value(NARRATIVES[target]['case_tag'],lang)+'. '+NARRATIVES[target]['purpose_bridges'][lang][2]
            else:description=title(target)
            etree.SubElement(body,'p').text=description
            etree.SubElement(body,'small',{'class':'media-truth'}).text=image.get('data-truth-label','')
            etree.SubElement(body,'span',{'class':'r4-text-link','style':'display:block;margin-top:12px'}).text=tx('Ablauf ansehen →','Explore the workflow →')
        header=sec(1).xpath('.//header')[0]
        intro=p.get('intro') or p.get('loop_intro')
        if intro:header.xpath('./p')[0].text=m.lang_value(intro,lang)
        links=etree.SubElement(sec(1),'div',{'class':'r4-hub-actions'})
        for target,label in [('17',tx('Anwendungsfälle','Use cases')),('22',tx('Wirkung & ROI','Impact & ROI')),('05',tx('Leistungen & Produkte','Services & products'))]:
            if target!=pid:etree.SubElement(links,'a',{'href':local(target),'class':'r4-action r4-action--secondary'}).text=label+' →'
        if pid=='22':sec(1).append(render_roi_panel(lang,compact=True))
    if pid=='05':
        h1=sec(1).xpath('.//h1')[0]
        for paragraph in h1.getparent().xpath('./p'):paragraph.text=m.lang_value(p['intro'],lang)
        for img in sec(1).xpath('.//img[@data-media-role]'):
            target=img.get('data-media-role').replace('offer-card-','')
            a=next(x for x in img.iterancestors() if x.tag=='a')
            etree.SubElement(a,'p',{'class':'r4-card-bridge'}).text=m.lang_value(p['card_bridges'][target],lang)
    if pid=='01':
        s=sec(2);h=s.xpath('.//h2')[0]
        intro=etree.Element('p',{'class':'r4-home-intro'})
        intro.text=tx('Frankenschnellweg; vom Projektkontext zur verantworteten Aufgabe. Die vier Ansichten führen durch denselben beispielhaften Arbeitsablauf.','Frankenschnellweg; from project context to an accountable task. Four views follow the same illustrative workflow.')
        h.addnext(intro)
        purposes=tx(['Projekt und betroffenen Abschnitt verstehen.','Das Bauteil im Modell verorten und Zuständigkeit klären.','Den zugehörigen Plan prüfen; den Kommentar am richtigen Stand halten.','Die offene Aufgabe einer verantwortlichen Person zuordnen und den nächsten Schritt verfolgen.'],['Understand the project and affected section.','Locate the component in the model and agree responsibility.','Review the related drawing; keep the comment with the correct revision.','Assign the open task to an accountable person and track the next action.'])
        targets=['07','13','12','23']
        panel=s.xpath('.//*[@id="home-product-preview"]')[0]
        panel.set('role','tabpanel');panel.set('aria-labelledby','home-preview-0')
        panel.xpath('.//img')[0].set('style','display:block;width:100%;height:470px;object-fit:contain;background:#fff')
        story=etree.SubElement(panel,'div',{'class':'r4-home-story'})
        etree.SubElement(story,'p',{'class':'r4-tab-purpose'}).text=purposes[0]
        etree.SubElement(story,'a',{'class':'r4-tab-action','href':local(targets[0])}).text=title(targets[0])+' →'
        for i,b in enumerate(s.xpath('.//*[@role="tab"]')):
            b.set('data-tab-purpose',purposes[i]);b.set('data-tab-href',local(targets[i]));b.set('data-tab-cta',title(targets[i])+' →')
        streams=sec(3)
        for a in streams.xpath('.//a'):a.set('data-r4-tab-route','true')
        panel=streams.xpath('.//*[@role="tabpanel"]')[0]
        panel.xpath('.//img')[0].set('style','display:block;width:100%;height:420px;object-fit:contain;background:#fff')
        purposes=tx(['Arbeit und Bauabschnitt koordinieren; zur passenden Projektentscheidung wechseln.','Projektinformationen mit Prüfung, Zuständigkeit und nächster Aufgabe verbinden.','Aus der konkreten Arbeit ein Mandat machen; die passenden Menschen einbinden.','Unternehmensziel, Fähigkeiten und Kapazität vergleichen; Wirkung nach der Entscheidung prüfen.'],['Coordinate the work and construction area; move into the relevant project decision.','Connect project information with review, responsibility and the next task.','Turn the work into a mandate; involve the right people.','Compare company goals, skills and capacity; review the impact after the decision.'])
        story=etree.SubElement(panel,'div',{'class':'r4-home-story'})
        etree.SubElement(story,'p',{'class':'r4-tab-purpose'}).text=purposes[3]
        etree.SubElement(story,'a',{'class':'r4-tab-action','href':local('09')}).text=title('09')+' →'
        for i,b in enumerate(streams.xpath('.//*[@role="tab"]')):b.set('data-tab-purpose',purposes[i])
        content(5).append(render_roi_panel(lang,compact=True))
        for a in sec(4).xpath('.//a'):a.set('href',local('19'));a.text=tx('Higherd AI im Anwendungsfall ansehen →','Explore Higherd AI in the use case →')
    if pid=='25':
        form=doc.xpath('//main//form')[0]
        data={'streams':['project-management','project-intelligence','workforce-management','workforce-intelligence'],
              'cases':{key:title(key) for key in ['18','19','20','21']},
              'pages':{key:local(key) for key in m.BY_ID},
              'scenarios':{key:m.lang_value(value,lang) for key,value in p['scenario_lookup'].items()},
              'prefix':tx('Ihr Gespräch startet bei: ','Your conversation starts with: '),
              'back':tx('Zurück zum Ausgangspunkt →','Return to the starting point →')}
        form.set('data-r4-contact',json.dumps(data,ensure_ascii=False))
        context=etree.Element('div',{'id':'r4-contact-context','class':'r4-contact-context','hidden':'hidden'})
        etree.SubElement(context,'p');etree.SubElement(context,'a',{'href':local('17')})
        form.insert(0,context)
    # Normalize leftover original-template enquiry links to the four real choices.
    stream=p.get('stream_page')
    for a in doc.xpath('//main//a[contains(@href,"contact.html?interest=")]'):
        parsed=urlsplit(a.get('href'));q=parse_qs(parsed.query)
        interest=q.get('interest',[''])[0]
        if interest not in ['project-management','project-intelligence','workforce-management','workforce-intelligence']:
            if stream:q['interest']=[m.BY_ID[stream]['slug']]
            else:q.pop('interest',None)
            query=urlencode({k:v[0] for k,v in q.items()});a.set('href',parsed.path+('?' +query if query else ''))
