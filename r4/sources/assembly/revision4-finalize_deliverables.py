#!/usr/bin/env python3
"""Package Revision 4 only after all 54 source-matched renders and journey audits are ready."""
from pathlib import Path
from urllib.parse import unquote, urlparse
from collections import Counter
import argparse
import io
import math
import hashlib
import html as html_std
import json
import re
import shutil
import zipfile

import fitz
from lxml import html
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
DEST = BASE.parent / 'output/full-website-revision4'
SM = json.loads((ROOT / 'sitemap.json').read_text())
PAGES = SM['pages']
ORDER = {p['slug']: i for i, p in enumerate(PAGES)}
TITLES = {}
METRICS = []


def load_inputs():
    """Keep the original strict gate; produce no outputs for stale renders."""
    assert len(PAGES) == 27
    for required in [
        'image-plan.json', 'image-usage-audit.json', 'background-removal-report.json',
        'project-image-inventory.json', 'people-image-inventory.json',
        'frontend-image-rules.json', 'visual-loop-proposal.json',
        'journey-copy-proposal.json', 'journey-link-audit.json', 'roi-evidence.json',
    ]:
        assert (ROOT / required).is_file(), ('Missing Revision 4 provenance', required)
    for audit in ['image-usage-audit.json', 'background-removal-report.json', 'journey-link-audit.json']:
        check = json.loads((ROOT / audit).read_text())
        assert check['status'] == 'pass' and not check['issues'], (audit, check.get('issues'))
    journey_audit = json.loads((ROOT / 'journey-link-audit.json').read_text())
    assert journey_audit['revision_audited'] == 4 and journey_audit['html_pages_checked'] == 54
    roi_evidence = json.loads((ROOT / 'roi-evidence.json').read_text())
    assert roi_evidence['status'] == 'source_recovered'
    TITLES.clear()
    METRICS.clear()
    for lang in ['DE', 'EN']:
        for p in PAGES:
            source = ROOT / 'html' / lang / (p['slug'] + '.html')
            d = html.fromstring(source.read_bytes())
            title = d.xpath('//main//h1')[0].text_content().strip()
            TITLES[lang, p['slug']] = (
                'Startseite' if lang == 'DE' else 'Home'
            ) if p['id'] == '01' else title
            metric = json.loads(
                (ROOT / 'render' / lang / (p['slug'] + '.metrics.json')).read_text()
            )
            assert metric['pdfPages'] == 1 and metric['width'] == 1440
            assert metric['fonts'] == 'loaded'
            assert not metric['failedImages'] and not metric['failedFonts']
            assert metric['contentWidth'] <= 1441
            assert metric['sourceSha256'] == hashlib.sha256(source.read_bytes()).hexdigest(), (
                lang, p['slug'], 'render is stale'
            )
            assert (ROOT / 'render' / lang / (p['slug'] + '.pdf')).is_file()
            assert (ROOT / 'render' / lang / (p['slug'] + '.png')).is_file()
            METRICS.append({
                'id': p['id'], 'language': lang, 'slug': p['slug'], 'title': title,
                'height_px': metric['height'], 'sections': len(metric['sections']),
                'main_images': metric['mainImageCount'],
                'visible_images': metric['visibleMainImageCount'],
                'source_sha256': metric['sourceSha256'],
                'image_errors': 0, 'font_errors': 0,
            })
    assert len(METRICS) == 54


def anchor_point(language,slug,url):
    fragment=urlparse(unquote(url)).fragment
    if not fragment:return fitz.Point(0,0)
    metrics=json.loads((ROOT/'render'/language/(slug+'.metrics.json')).read_text())
    anchor=next((x for x in metrics.get('anchors',[]) if x['id']==fragment),None)
    # Chromium prints CSS px at 0.75 PDF points. Keep the destination in context.
    return fitz.Point(0,max(0,anchor['y']-24)*0.75) if anchor else fitz.Point(0,0)


def build_pdf(languages, name):
    document = fitz.open()
    sequence, lookup, toc = [], {}, []
    for lang in languages:
        if len(languages) > 1:
            toc.append([
                1, 'Deutsch · 27 Seiten' if lang == 'DE' else 'English · 27 pages',
                len(document) + 1,
            ])
        for p in PAGES:
            path = ROOT / 'render' / lang / (p['slug'] + '.pdf')
            with fitz.open(path) as src:
                document.insert_pdf(src)
            lookup[lang, p['slug']] = len(sequence)
            sequence.append((lang, p))
            toc.append([
                2 if len(languages) > 1 else 1,
                p['id'] + ' · ' + TITLES[lang, p['slug']], len(sequence),
            ])
    links = Counter()
    for page_index, (lang, p) in enumerate(sequence):
        page = document[page_index]
        for link in list(page.get_links()):
            target = link.get('file') or link.get('uri', '')
            match = re.search(r'/html/(DE|EN)/([^/?#]+)\.html', unquote(target))
            if not match:
                assert link['kind'] not in [fitz.LINK_LAUNCH, fitz.LINK_GOTOR], target
                if link['kind'] == fitz.LINK_URI:
                    links['external'] += 1
                continue
            to_lang, to_slug = match.groups()
            assert to_slug in ORDER, (target, to_slug)
            # Preserve the annotation xref. Deleting/reinserting links can leave
            # transient stale link handles in MuPDF's live page cache.
            if (to_lang, to_slug) in lookup:
                page.update_link({
                    'kind': fitz.LINK_GOTO, 'xref': link['xref'], 'from': link['from'],
                    'page': lookup[to_lang, to_slug], 'to': anchor_point(to_lang,to_slug,target), 'zoom': 0,
                })
                links['internal'] += 1
            else:
                page.update_link({
                    'kind': fitz.LINK_GOTOR, 'xref': link['xref'], 'from': link['from'],
                    'file': f'Higherd_Website_{to_lang}.pdf', 'page': ORDER[to_slug],
                    'to': fitz.Point(0, 0), 'zoom': 0,
                })
                links['other_language_pdf'] += 1
    document.set_toc(toc)
    document.set_metadata({
        'title': 'Higherd · Website · ' + ' / '.join(languages) + ' · Revision 4',
        'author': 'Higherd',
        'subject': (
            'Original Netlify colours and case layout with connected project, people and platform sequences. '
            'Use cases link to impact, offers and contextual discovery. The 800% ROI value is an illustrative model target. '
            'Revision 4, review edition, 1 December 2026.'
        ),
        'keywords': 'Higherd, website, DE, EN, original frontend, revision 4, visual journey, ROI model, review edition',
        'creator': 'Higherd website review assembly',
    })
    catalog = document.pdf_catalog()
    document.xref_set_key(catalog, 'PageMode', '/UseOutlines')
    document.xref_set_key(catalog, 'PageLayout', '/SinglePage')
    document.xref_set_key(catalog, 'ViewerPreferences', '<< /DisplayDocTitle true >>')
    document.xref_set_key(
        catalog, 'OpenAction',
        f'[{document.page_xref(0)} 0 R /FitH {document[0].rect.height}]',
    )
    document.save(DEST / name, garbage=4, deflate=True, clean=True)
    result = {
        'filename': name, 'pages': len(document), 'bookmarks': len(toc),
        'links': dict(links), 'bytes': (DEST / name).stat().st_size,
    }
    document.close()
    with fitz.open(DEST / name) as verify:
        assert len(verify) == len(languages) * 27
        for page in verify:
            assert len(page.get_text().strip()) > 200
            assert not any('/workspace/' in str(x) for x in page.get_links())
    return result


def link_signature(link):
    """Compare semantic destinations; rewritten PDF object numbers may differ."""
    def plain(value):
        if isinstance(value, (fitz.Point, fitz.Rect)):
            return tuple(round(float(x), 6) for x in value)
        return value
    return tuple((key, plain(link.get(key))) for key in [
        'kind', 'from', 'page', 'to', 'zoom', 'file', 'uri', 'nameddest',
    ])


def compaction_photo_dimensions():
    """Use only dimensions of registered, actually placed photo/project assets.

    Product/model dimensions take precedence. A collision stops the operation
    rather than allowing a platform image to be treated as a photograph.
    """
    registry = json.loads((ROOT / 'service-product-media.json').read_text())['assets']
    used = set()
    for source in (ROOT / 'html').glob('*/*.html'):
        used.update(html.fromstring(source.read_bytes()).xpath('//img/@data-source-asset'))
    photographs, protected = {}, {}
    for asset_id in sorted(used):
        record = registry[asset_id]
        group = photographs if record.get('kind') in ['photo', 'project_concept'] else protected
        paths = {record.get(key) for key in ['path', 'path_de', 'path_en'] if record.get(key)}
        for path in paths:
            if Path(path).suffix.lower() == '.svg':
                size = tuple(record.get('dimensions', []))
                if len(size) != 2:
                    continue
            else:
                with Image.open(path) as picture:
                    size = picture.size
            group.setdefault(size, set()).add(asset_id)
    collisions = set(photographs) & set(protected)
    assert not collisions, ('Photo/UI dimension collision; no downsampling permitted', collisions)
    return {size: sorted(ids) for size, ids in photographs.items()}


def build_compact_pdf(source_name, output_name):
    """Recompress selected image streams only; preserve PDF drawing resources.

    This is the verified Revision 2 xref method. In particular, do not call
    rewrite_images: that general rewrite produced pattern-resource warnings.
    Existing ICC spaces, soft masks, colour-key masks and interpolation settings
    remain attached to their original image objects. Registered photograph and
    project-concept dimensions select JPEG82/chroma2 and at most1400px on the
    longest edge. Masked/alpha photographs retain their original dimensions.
    Product/model views retain native dimensions and JPEG88/chroma0.
    """
    source_path, output_path = DEST / source_name, DEST / output_name
    temporary_path = output_path.with_name(output_path.stem + '.optimizing.pdf')
    photo_dimensions = compaction_photo_dimensions()
    compressed, skipped, intended_dimensions = [], Counter(), {}
    with fitz.open(source_path) as document:
        images = {image[0]: image for page in document for image in page.get_images(full=True)}
        mask_xrefs = {image[1] for image in images.values() if image[1]}
        for xref, image_info in sorted(images.items()):
            width, height, bpc = image_info[2:5]
            if xref in mask_xrefs:
                skipped['transparency_mask'] += 1
                continue
            if min(width, height) <= 240 or bpc != 8:
                skipped['dimensions_or_bit_depth'] += 1
                continue
            original_stream = document.xref_stream_raw(xref)
            if not original_stream or len(original_stream) < 80000:
                skipped['small_stream'] += 1
                continue
            extracted = document.extract_image(xref)
            if not extracted or extracted.get('colorspace') not in [1, 3]:
                skipped['unsupported_colorspace'] += 1
                continue
            photo_assets = photo_dimensions.get((width, height), [])
            is_photo = bool(photo_assets)
            has_mask = any(document.xref_get_key(xref, key)[0] != 'null'
                           for key in ['SMask', 'Mask'])
            quality, subsampling = (82, 2) if is_photo else (88, 0)
            target_size = (width, height)
            with Image.open(io.BytesIO(extracted['image'])) as picture:
                if picture.mode not in ['RGB', 'L']:
                    skipped['unsupported_pillow_mode'] += 1
                    continue
                assert picture.size == (width, height)
                if is_photo and not has_mask and max(width, height) > 1400:
                    scale = 1400 / max(width, height)
                    target_size = (round(width * scale), round(height * scale))
                    picture = picture.resize(target_size, Image.Resampling.LANCZOS)
                encoded = io.BytesIO()
                picture.save(encoded, 'JPEG', quality=quality, optimize=True, subsampling=subsampling)
                jpeg = encoded.getvalue()
            if len(jpeg) >= len(original_stream) * .88:
                skipped['insufficient_saving'] += 1
                continue
            preserved = {
                key: document.xref_get_key(xref, key)
                for key in ['ColorSpace', 'SMask', 'Mask', 'Interpolate']
            }
            document.update_stream(xref, jpeg, compress=False)
            document.xref_set_key(xref, 'Filter', '/DCTDecode')
            document.xref_set_key(xref, 'DecodeParms', 'null')
            if target_size != (width, height):
                document.xref_set_key(xref, 'Width', str(target_size[0]))
                document.xref_set_key(xref, 'Height', str(target_size[1]))
            intended_dimensions[xref] = target_size
            for key, before in preserved.items():
                assert document.xref_get_key(xref, key) == before, (xref, key)
            compressed.append({
                'source_xref': xref, 'source_width': width, 'source_height': height,
                'width': target_size[0], 'height': target_size[1],
                'original_stream_bytes': len(original_stream), 'jpeg_bytes': len(jpeg),
                'quality': quality, 'subsampling': subsampling,
                'classification': 'registered_photo_or_project_concept' if is_photo else 'native_product_model_or_other_image',
                'dimension_matching_asset_ids': photo_assets,
                'dimensions_changed': target_size != (width, height),
                'mask_present_dimensions_preserved': has_mask,
            })
        # Leave page content and pattern resources intact: no clean/rewrite pass.
        document.save(temporary_path, garbage=4, deflate=True)
    with fitz.open(source_path) as original, fitz.open(temporary_path) as compact:
        assert not compact.is_encrypted and not compact.is_repaired
        assert len(original) == len(compact)
        assert original.get_toc() == compact.get_toc()
        link_count = 0
        for before, after in zip(original, compact):
            assert before.get_text() == after.get_text(), (output_name, before.number, 'text')
            assert before.rect == after.rect and before.mediabox == after.mediabox
            assert before.cropbox == after.cropbox and before.rotation == after.rotation
            old_links, new_links = before.get_links(), after.get_links()
            assert [link_signature(x) for x in old_links] == [link_signature(x) for x in new_links]
            expected_dimensions = sorted((
                *intended_dimensions.get(x[0], (x[2], x[3])), x[4]
            ) for x in before.get_images(full=True))
            actual_dimensions = sorted((x[2], x[3], x[4]) for x in after.get_images(full=True))
            assert expected_dimensions == actual_dimensions, (output_name, before.number, 'intended photo dimensions')
            link_count += len(new_links)
        result = {
            'filename': output_name, 'pages': len(compact),
            'bytes': temporary_path.stat().st_size, 'original_bytes': source_path.stat().st_size,
            'bookmarks': len(compact.get_toc()), 'links': link_count,
            'text_unchanged': True, 'geometry_unchanged': True,
            'bookmarks_unchanged': True, 'link_targets_unchanged': True,
            'native_product_model_dimensions_unchanged': True,
            'photo_dimensions_verified_against_intended_sizes': True,
            'masked_image_dimensions_unchanged': True,
            'compressed_images': len(compressed),
            'downsampled_photo_images': sum(x['dimensions_changed'] for x in compressed),
            'method': 'Selective image xref recompression from full original PDFs. Registered photo/project-concept images use JPEG82/chroma2 and a maximum1400px longest edge; masked/alpha images are not resized. Product/model views keep native dimensions and JPEG88/chroma0. Original ICC colourspaces, transparency masks, text and vector drawing instructions are preserved.',
            'thresholds': {'min_dimension_exclusive': 240, 'bits_per_component': 8,
                           'min_raw_stream_bytes': 80000, 'max_encoded_ratio_exclusive': .88,
                           'photo_quality': 82, 'photo_subsampling': 2,
                           'photo_max_longest_edge': 1400, 'skip_resize_if_masked': True,
                           'product_model_quality': 88, 'product_model_subsampling': 0,
                           'optimize': True},
            'skipped_images': dict(skipped), 'compressed_image_records': compressed,
        }
    temporary_path.replace(output_path)
    return result


def make_solutions_image(mode='main'):
    """Export the clean DE render, optionally trimmed before the footer."""
    source = ROOT / 'render/DE/solutions.png'
    target = DEST / 'Higherd_Loesungen_Bildkorrektur.png'
    metrics = json.loads((ROOT / 'render/DE/solutions.metrics.json').read_text())
    source_html = ROOT / 'html/DE/solutions.html'
    assert metrics['sourceSha256'] == hashlib.sha256(source_html.read_bytes()).hexdigest()
    if mode == 'full':
        shutil.copyfile(source, target)
        with Image.open(target) as picture:
            dimensions = list(picture.size)
    else:
        assert mode == 'main'
        with Image.open(source) as picture:
            scale = picture.width / metrics['width']
            sections = metrics['sections']
            main_bottom = max(section['y'] + section['height'] for section in sections)
            footer_top = metrics.get('footer', {}).get('y', main_bottom)
            bottom = min(picture.height, math.ceil(min(main_bottom, footer_top) * scale))
            # Keep the original header and main section; never use feedback markup.
            picture.crop((0, 0, picture.width, bottom)).save(target, optimize=True)
            dimensions = [picture.width, bottom]
    return {'filename': target.name, 'bytes': target.stat().st_size,
            'dimensions': dimensions, 'mode': mode, 'source': str(source),
            'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest()}


def make_overview():
    width, height, cols, rows, margin, header = 520, 780, 5, 6, 40, 140
    canvas = Image.new(
        'RGB', (cols * width + 2 * margin, rows * height + header + margin),
        '#f5f5f7',
    )
    draw = ImageDraw.Draw(canvas)
    font_root = Path('/usr/share/fonts/truetype/dejavu')
    titlefont = ImageFont.truetype(str(font_root / 'DejaVuSans-Bold.ttf'), 36)
    bodyfont = ImageFont.truetype(str(font_root / 'DejaVuSans.ttf'), 19)
    smallfont = ImageFont.truetype(str(font_root / 'DejaVuSans.ttf'), 15)
    draw.text(
        (margin, 30), 'Higherd · Vollständige Website · Revision 4',
        font=titlefont, fill='#0f172b',
    )
    draw.text(
        (margin, 83),
        '27 Seiten · deutsche Ansicht · dieselben Seiten sind vollständig auf Englisch enthalten',
        font=bodyfont, fill='#45556c',
    )
    for i, p in enumerate(PAGES):
        x, y = margin + (i % cols) * width, header + (i // cols) * height
        draw.rounded_rectangle(
            (x + 8, y + 8, x + width - 8, y + height - 8), 18,
            fill='#ffffff', outline='#e2e8f0', width=2,
        )
        title = p['id'] + ' · ' + TITLES['DE', p['slug']]
        words, lines, current = title.split(), [], ''
        for word in words:
            proposed = (current + ' ' + word).strip()
            if draw.textlength(proposed, font=bodyfont) > width - 55:
                lines.append(current)
                current = word
            else:
                current = proposed
        if current:
            lines.append(current)
        for n, line in enumerate(lines[:3]):
            draw.text((x + 24, y + 23 + n * 26), line, font=bodyfont, fill='#0f172b')
        im = Image.open(ROOT / 'render/DE' / (p['slug'] + '.png')).convert('RGB')
        im.thumbnail((width - 48, height - 135), Image.Resampling.LANCZOS)
        canvas.paste(im, (x + (width - im.width) // 2, y + 105))
        if p['id'] in ['26', '27']:
            draw.text(
                (x + 24, y + height - 35), 'Rechtstext ausstehend',
                font=smallfont, fill='#4f46e5',
            )
    path = DEST / 'Higherd_Website_Seitenuebersicht.png'
    canvas.save(path, optimize=True)
    return path


INDEX_HEAD = '''<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Higherd · Website DE / EN · Revision 4</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f5f5f7;color:#0f172b;font:16px/1.5 system-ui,sans-serif}
main{max-width:1220px;margin:auto;padding:64px 24px}
h1{font-size:clamp(34px,5vw,58px);letter-spacing:-.04em;margin:8px 0 16px}
.eyebrow{color:#4f46e5;font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase}
.lead{max-width:840px;color:#45556c}
.actions{display:flex;gap:14px;flex-wrap:wrap;margin:28px 0 38px}
.actions a{padding:12px 20px;background:#4f46e5;color:#fff;border-radius:10px;text-decoration:none}
.actions a:hover{filter:brightness(.94)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
article{background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:24px;min-height:220px}
article h2{font-size:20px;line-height:1.25;margin:14px 0 10px}
article p{font-size:12px;overflow-wrap:anywhere;color:#45556c}
article div{display:flex;gap:20px;margin-top:18px}
article a{font-size:14px;color:#4f46e5;font-weight:600}
.number{font-size:12px;color:#4f46e5;background:#f8fafc;padding:4px 8px;border-radius:6px}
.note{display:inline-block;font-size:12px;color:#45556c;background:#f8fafc;padding:4px 8px;border-radius:6px}
</style></head><body><main>
<div class="eyebrow">Higherd · Revision 4 · 1. Dezember 2026</div>
<h1>Die gesamte Website.<br>Deutsch und Englisch.</h1>
<p class="lead">27 Seiten in beiden Sprachen. Projekt- und Teamsituation, Arbeitsschritt,
Entscheidung und Wirkung gehören zu einem nachvollziehbaren Ablauf. Die Angebote
führen zu passenden Anwendungsfällen, zur Bewertung der Wirkung und zum nächsten
Gespräch. Die ursprünglichen Markenfarben und Seitenvorlagen bleiben erhalten.
Das ROI-Modell in Workforce Intelligence macht die Annahmen hinter dem Ziel von
800% Netto-ROI prüfbar; es zeigt kein gemessenes Kundenergebnis.</p>
<div class="actions"><a href="DE/home.html">Deutsche Website öffnen</a>
<a href="EN/home.html">Open English website</a></div><div class="grid">'''

README = '''# Higherd — vollständige Website DE / EN · Revision 4

Stand: 1. Dezember 2026.

## Öffnen

Das ZIP vollständig entpacken und index.html öffnen. Von dort aus sind alle
27 Seiten in Deutsch und Englisch erreichbar. Die Dateien unter assets/ gehören
dazu; sie dürfen nicht getrennt werden. Es ist kein Installationsschritt nötig.

## Umfang

25 Inhaltsseiten plus Datenschutz und Nutzungsbedingungen, jeweils DE und EN.
Die beiden rechtlichen Seiten enthalten einen sichtbaren Hinweis auf den noch
ausstehenden freigegebenen Originaltext. Sie sind vorbereitete Layouts und keine
fertigen Rechtstexte.

Die Kontaktansicht nutzt mailto:info@higherd.de zum Vorbereiten einer E-Mail im
lokalen Mailprogramm. Das Paket enthält keinen Formularserver. Externe Links zu
den vorhandenen Demos und Quellen benötigen eine Internetverbindung.
Produktansichten bleiben in der Sprache ihres vorhandenen Originalexports;
Website-Texte und Bildunterschriften sind auf Deutsch und Englisch vorhanden.

## Aufbau und Farben

Die ursprünglichen Netlify-Seiten bestimmen Typografie, Komponenten und Rahmen.
Die pinken und violetten dekorativen Leuchtflächen im Inhaltsbereich wurden
entfernt. Die bestehenden Markenfarben an Bedienelementen und im Footer sowie
die Originalfarben der Plattformansichten bleiben erhalten. Projektbilder
behalten ihre natürlichen Farben. Die Home-Seite behält ihre sechs Abschnitte.

Die vorhandene Use-Case-Vorlage „Signature and Plan Process Management“ wurde
auf 13 Leistungs- und Produktdetailseiten übertragen: die Seiten 03 und 04 sowie
06 bis 16. Ihre acht Abschnitte sind Titel, Projektumfeld, Herausforderung,
Rolle beziehungsweise Lösung im Einsatz, vier Lösungsbausteine, Vorher/Nachher,
drei Medienansichten und Kontaktaufruf. Die vorhandenen Fallstudien und
Business-Impact-Seiten verwenden weiterhin ihre dokumentierten Originalvorlagen.

21 kanonische Originalseiten waren verfügbar. Für die fehlende Solutions-Übersicht
und drei Fallstudien werden vorhandene Originalvorlagen verwendet. Die beiden
rechtlichen Seiten nutzen die gemeinsame Originalgestaltung.

## Texte und Medien

Neuere Texte wurden aus dem vorhandenen aktuellen Figma-Stand wiedergewonnen
und mit den Änderungen vom 25. November abgeglichen. Zusätzliche redaktionelle
Texte füllen die ursprünglichen, zuvor leeren Inhaltspositionen. Die Herkunft und
die Zuordnung zu den Abschnitten sind in sources/ dokumentiert.

Revision 4 gleicht auf den 19 Detail-, Anwendungsfall- und Wirkungsseiten die
Überschriften und Absätze der vorhandenen Abschnitte 2 bis 4 mit dem jeweiligen
Bildkontext ab. Bereits passende Texte bleiben erhalten. Die ursprünglichen
Listen und die Zahl der Inhaltspositionen bleiben unverändert. Ausgangstexte,
Änderungen und Projektzuordnung sind in sources/revision4/aligned-copy.json
nachvollziehbar.

Die Bildzuordnung nutzt die vorhandenen Projekt- und Kontextmotive vor allem
auf Project Management und Project Intelligence. Workforce Management zeigt
Menschen bei technischer Arbeit und in der Projektabstimmung. Workforce
Intelligence zeigt passende Originalansichten der Plattform. Die Bilder werden
als nachvollziehbare Folge von Umfeld, Aufgabe, Entscheidung und Nachweis
eingeordnet. Eine zusätzliche Projektanwendung wird als verwandtes Beispiel
gekennzeichnet und nicht als späterer Zustand desselben Projekts ausgegeben.

Jedes Inhaltsmotiv wird vorzugsweise einmal, höchstens zweimal je Sprachfassung
verwendet. Alternative Ausschnitte, neue Dateinamen und Sprachvarianten zählen
zum selben Motiv. Wiederkehrende Produktionslogos und funktionale Markenzeichen
sind von dieser Inhaltsbildgrenze ausgenommen. Die Zuordnung und jede Verwendung
sind in image-plan.json und image-usage-audit.json unter sources/revision4/ belegt.

Die Bilder und Plattformansichten stammen aus vorhandenem Material. In Revision 4
wurde kein neues Motiv generiert. Native Originale ersetzen, soweit vorhanden,
kleinere Katalogausschnitte. Kennzeichnungen für illustrative Szenen, simulierte
Daten und Messvorlagen bleiben sichtbar. Quelle, Bildnachweis und etwaige
Beschränkung auf die interne Gestaltungsvorschau sind in den Inventaren
dokumentiert; das Paket ist eine Review-Ausgabe.

Das Workforce-Barometer und seine Szenarien sind vor allem Workforce Intelligence
zugeordnet. Die AI-Sektion heißt Higherd AI und zeigt das vollständige vorhandene
„Full AI work“-Plattformpanel. „Follow Vitena“ steht beim im Katalog belegten Zitat
und führt zum verifizierten LinkedIn-Profil.
Leere Messvorlagen stellen keine erzielten Kundenergebnisse dar.

## Bildfolge, Anwendung und Wirkung

Die Detailseiten verbinden die Abbildungen mit dem jeweiligen Arbeitskontext.
Kurze Übergänge erklären, welche Aufgabe als Nächstes folgt. Die Navigation führt
vom Angebot zum Anwendungsfall, zur Business-Impact-Seite und zurück zum passenden
Angebot oder zum Gespräch über die eigene Ausgangslage. Quellenlinks zu internen
Figma- oder SharePoint-Dateien ersetzen diesen Besucherweg nicht.

Sieben verknüpfte Besucherwege decken die vier Geschäftsbereiche ab. Für Project
Management führt der Gateway-Gardens-Weg über die Kapazitätsentscheidung zur
Workforce-Wirkung und zurück zum Angebot. Daneben bleibt der verwandte
Planprüfungsweg über BIM & Plan Management, das Hbf-Beispiel und Project Impact
erreichbar. Die vollständigen Wege und ihre tatsächlich vorhandenen Links sind
in journey-copy-proposal.json und journey-link-audit.json dokumentiert.

Die Kontaktansicht übernimmt, wenn der Aufruf diese Angaben enthält, den gewählten
Geschäftsbereich und den zugehörigen Anwendungsfall. So bleibt der Gesprächskontext
nach dem Wechsel der Seite erkennbar. Sie bereitet weiterhin eine E-Mail vor;
sie bestätigt keine Buchung und keinen Versand über einen Formularserver.

## ROI als nachvollziehbares Modell

Die Workforce-Impact-Seite enthält einen interaktiven Business-Case-Rechner mit
zwei getrennten Modellumfängen: softwarebezogene Käuferkosten über ein Jahr und
vollständige Transformationskosten über drei Jahre. Nutzen und Kosten müssen
zum selben Umfang und Zeitraum gehören. Die Formel lautet:

Netto-ROI = (zurechenbarer Bruttonutzen − Gesamtkosten) ÷ Gesamtkosten × 100.

Das illustrative Jahresmodell erreicht bei 1,2 Mio. Euro Gesamtkosten und
10,8 Mio. Euro zurechenbarem Nutzen genau 800% Netto-ROI. Für mehr als 800%
braucht es unter diesen Annahmen mehr als 10,8 Mio. Euro Nutzen. Das alternative
3-Jahres-Modell setzt 20 Mio. Euro vollständige Transformationskosten und
180 Mio. Euro kumulierten Bruttonutzen an; es ist nicht abgezinst.

Diese Werte sind Modellannahmen und Zielhürden. Sie belegen kein gemessenes
Kundenergebnis und werden keinem abgebildeten Projekt zugeschrieben. Das
geschätzte Potenzial von mindestens 800 Engineeringstunden pro Monat gehört
zu einem getrennten Project-Intelligence-Beispiel und ist keine ROI-Prozentzahl.
Nach der Entscheidung folgt die Messung der tatsächlichen Wirkung; daraus
werden die Annahmen für den nächsten Durchlauf aktualisiert.

Der Rechner funktioniert in den HTML-Seiten. Die PDF-Ausgaben zeigen den
sichtbaren Ausgangszustand der Modellrechnung; ihre Eingabefelder und Schalter
führen keine Berechnung aus. Die Quellen und ihre Grenzen sind in
sources/revision4/roi-evidence.json und roi-evidence.md dokumentiert.

## Navigation und PDF-Ausgaben

Die HTML-Seiten verlinken lokal aufeinander; die Sprachumschaltung führt zur
entsprechenden Seite der anderen Sprache. Produkt- und Serviceseiten sind den
richtigen Navigationsgruppen zugeordnet.

Die separat bereitgestellten PDF-Ausgaben zeigen jede Webseite als eine lange
Desktop-Seite bei 1440 Pixeln Breite. Lesezeichen folgen der Sitemap. Interne
Website-Links springen zur passenden PDF-Seite. Die zweisprachige PDF enthält
alle 54 Seiten. Für Sprachwechsel zwischen den einsprachigen PDFs müssen die
deutsche und englische Datei im selben Ordner liegen.

Die kompakten PDF-Versionen enthalten dieselben Seiten, Texte, Lesezeichen und
Linkziele. Fotos und illustrative Projektansichten werden für den mobilen Abruf
mit JPEG-Qualität 82 und höchstens 1400 Pixeln an der längsten Kante exportiert.
Bilder mit Transparenzmasken behalten ihre Abmessungen. Produkt- und Modellansichten
bleiben in ihrer nativen Auflösung und verwenden JPEG-Qualität 88. Seitenlayout,
Schrift, Vektorgrafik, ICC-Farbräume und Transparenzmasken bleiben erhalten.
Die kompakten Dateien werden direkt aus den vollständigen PDFs erstellt; bereits
komprimierte PDF-Bilder werden nicht erneut als Ausgangsmaterial verwendet.
Higherd_Loesungen_Bildkorrektur.png zeigt bei aktivierter Ausgabe die aktuelle
deutsche Solutions-Ansicht ohne die handschriftlichen Markierungen der Rückmeldung.

## Dateien

- DE/ und EN/: vollständige Webseiten.
- assets/: gemeinsam verwendete Bilder, Produktansichten, Schrift- und Stilressourcen.
- page-index.json: Seiten, Sprachen und kanonische Routen.
- sources/revision4/: aktuelle Text-, Medien-, Bildfolgen-, Link-, ROI-, Zitat- und Baunachweise.
- sources/base-copy/ und sources/base-media/: zugrunde liegende Quellenzuordnungen.
- sources/audits/ und sources/qa/: Farbvergleich und Prüfprotokolle.
- sources/assembly/: dokumentierte Erstellungs- und Rendering-Skripte.

Das Paket enthält die referenzierten Website-Ressourcen und kompakte Nachweise.
Große Original-HTML-Dumps, Zwischenrenders und Kontaktbögen sind nicht beigefügt.
'''


def copy_provenance(stage):
    sources = stage / 'sources'
    sources.mkdir(exist_ok=True)
    copied = []

    def copy_file(source, relative):
        if not source.is_file():
            return
        target = sources / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        copied.append({
            'file': str(relative), 'source_path': str(source),
            'bytes': source.stat().st_size,
            'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        })

    revision_files = [
        'sitemap.json', 'build-report.json', 'media-placement-report.json',
        'service-product-media.json', 'service-gallery-captions.json',
        'detail-case-slots.json', 'detail-case-provenance.json',
        'detail-case-links.json', 'quote-and-brand.json', 'content-qa-raw.json',
        'photo-candidates/source-index.json', 'assets/higherd-ai-source-catalog.json',
        'image-plan.json', 'image-usage-audit.json', 'background-removal-report.json',
        'project-image-inventory.json', 'people-image-inventory.json',
        'platform-image-inventory.json', 'frontend-image-rules.json', 'frontend-image-rules-report.md',
        'background-removal-recommendation.json', 'repetition-baseline.json',
        'inventory/recovered-project-masters.json',
        'inventory/recovered-project-extras.json',
        'inventory/project-source-pack-index.json',
        'visual-loop-proposal.json', 'visual-loop-plan.json', 'visual-loop-report.json', 'visual-loop-report.md',
        'journey-copy-proposal.json', 'journey-copy-proposal.md', 'journey-link-audit.json',
        'aligned-copy.json', 'roi-evidence.json', 'roi-evidence.md',
    ]
    revision_files = sorted(set(revision_files) | {
        path.name for pattern in ['*audit*.json', '*report*.json', '*inventory*.json']
        for path in ROOT.glob(pattern)
    })
    for relative in revision_files:
        copy_file(ROOT / relative, Path('revision4') / relative)
    project_inventory = json.loads((ROOT / 'project-image-inventory.json').read_text())
    for index, source_name in enumerate(project_inventory.get('source_documents', []), 1):
        source = Path(source_name)
        if source.suffix.lower() in ['.md', '.txt']:
            copy_file(source, Path('media-source-notes') / f'{index:02d}-{source.name}')
    for name in [
        'canonical-copy.json', 'editorial-ui-copy.json', 'case-article-slots.json',
        'case-article-provenance.json', 'nov23-content-db.json',
    ]:
        copy_file(BASE / 'content' / name, Path('base-copy') / name)
    for name in ['asset-registry.json', 'page-media.json']:
        copy_file(BASE / 'assets' / name, Path('base-media') / name)
    copy_file(
        BASE / 'reference/template-index.json',
        Path('base-template/template-index.json'),
    )
    for name in ['colour-template-audit.json', 'stylesheet-comparison.json']:
        copy_file(ROOT / 'reference-audit' / name, Path('audits') / name)
    for source in sorted((ROOT / 'qa').glob('*.json')):
        copy_file(source, Path('qa') / source.name)

    # Keep route provenance, without repeating the large inline slot inventories.
    original = json.loads((BASE / 'reference/manifest.json').read_text())
    compact = {
        'origin': original['origin'], 'captured_at': original.get('captured_at'),
        'summary': original.get('summary'),
        'pages': [
            {key: p.get(key) for key in [
                'id', 'slug', 'route', 'url', 'http_status', 'available',
                'captured_at', 'h1', 'planned',
            ]}
            for p in original['pages']
        ],
    }
    (sources / 'base-template').mkdir(exist_ok=True)
    (sources / 'base-template/original-route-manifest.json').write_text(
        json.dumps(compact, ensure_ascii=False, indent=2)
    )
    (sources / 'final-render-verification.json').write_text(
        json.dumps(METRICS, ensure_ascii=False, indent=2)
    )

    script_sources = [
        (ROOT / 'build_website.py', 'revision4-build_website.py'),
        (ROOT / 'prepare_image_plan.py', 'revision4-prepare_image_plan.py'),
        (ROOT / 'audit_media.py', 'revision4-audit_media.py'),
        (ROOT / 'audit_journeys.py', 'revision4-audit_journeys.py'),
        (ROOT / 'build_journey_copy_proposal.py', 'revision4-build_journey_copy_proposal.py'),
        (ROOT / 'build_aligned_copy.py', 'revision4-build_aligned_copy.py'),
        (ROOT / 'roi_component.py', 'revision4-roi_component.py'),
        (ROOT / 'journey_enhancements.py', 'revision4-journey_enhancements.py'),
        (ROOT / 'finalize_deliverables.py', 'revision4-finalize_deliverables.py'),
        (ROOT / 'build_service_product_media.py', 'revision4-build_service_product_media.py'),
        (ROOT / 'assemble_frontend_image_rules.py', 'revision4-assemble_frontend_image_rules.py'),
        (ROOT / 'inventory/build-project-inventory.py', 'revision4-build-project-inventory.py'),
        (BASE / 'build_website.py', 'base-build_website.py'),
        (BASE / 'render_pages.py', 'render_pages.py'),
        (BASE / 'collect_original_references.py', 'collect_original_references.py'),
        (ROOT / 'reference-audit/capture_current_reference.py', 'capture_current_reference.py'),
    ]
    for source, name in script_sources:
        copy_file(source, Path('assembly') / name)
    (sources / 'assembly/README.md').write_text(
        'These scripts document the Revision 4 assembly pipeline. Their original '
        'research inputs and renderer installation belong to the working project. '
        'The delivered website is self-contained in DE/, EN/ and assets/ and does '
        'not require these scripts. Detailed source, text, media, link, quote, '
        'colour, background-removal, per-motif usage, visual journey, ROI model and QA mappings are included in the other sources folders.\n'
    )
    (sources / 'source-file-manifest.json').write_text(
        json.dumps(copied, ensure_ascii=False, indent=2)
    )
    return len(copied)


def source_package():
    stage = ROOT / 'package/Higherd_Website_DE_EN'
    if stage.exists():
        # This is the generated packaging stage only. Each ZIP starts clean.
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    assets, items = set(), []
    for lang in ['DE', 'EN']:
        (stage / lang).mkdir()
        for p in PAGES:
            src = ROOT / 'html' / lang / (p['slug'] + '.html')
            shutil.copyfile(src, stage / lang / src.name)
            assets.update(
                html_std.unescape(name)
                for name in re.findall(r'\.\./assets/([^"\s<>]+)', src.read_text())
            )
            items.append({
                'id': p['id'], 'language': lang, 'title': TITLES[lang, p['slug']],
                'html': lang + '/' + src.name, 'canonical_route': p['route'],
                'status': 'legal-text-pending' if p['id'] in ['26', '27'] else 'prepared',
            })
    assert len(items) == 54
    (stage / 'assets').mkdir()
    pending = list(assets)
    copied = set()
    while pending:
        name = pending.pop()
        if name in copied:
            continue
        assert Path(name).name == name and not any(c in name for c in ['?', '#']), name
        source = ROOT / 'html/assets' / name
        assert source.is_file(), source
        shutil.copyfile(source, stage / 'assets' / name)
        copied.add(name)
        if source.suffix.lower() == '.css':
            for raw in re.findall(r'url\(([^)]+)\)', source.read_text()):
                url = raw.strip().strip('"\'')
                if url.startswith(('data:', '#')):
                    continue
                assert not urlparse(url).scheme, ('nonlocal packaged CSS resource', url)
                dependency = unquote(url)
                assert Path(dependency).name == dependency, dependency
                if dependency not in copied:
                    pending.append(dependency)

    cards = []
    for p in PAGES:
        title = html_std.escape(TITLES['DE', p['slug']])
        notice = (
            '<span class="note">Rechtstext ausstehend</span>'
            if p['id'] in ['26', '27'] else ''
        )
        cards.append(
            f'<article><span class="number">{p["id"]}</span><h2>{title}</h2>'
            f'<p>{html_std.escape(p["route"])}</p>{notice}<div>'
            f'<a href="DE/{p["slug"]}.html">Deutsch öffnen</a>'
            f'<a href="EN/{p["slug"]}.html">Open English</a></div></article>'
        )
    (stage / 'index.html').write_text(INDEX_HEAD + ''.join(cards) + '</div></main></body></html>')
    (stage / 'README.md').write_text(README)
    (stage / 'page-index.json').write_text(json.dumps(items, ensure_ascii=False, indent=2))
    provenance_files = copy_provenance(stage)
    zip_path = DEST / 'Higherd_Website_DE_EN_HTML_Assets.zip'
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=7) as z:
        for file in sorted(stage.rglob('*')):
            if file.is_file():
                z.write(file, file.relative_to(stage.parent))
    with zipfile.ZipFile(zip_path) as z:
        assert z.testzip() is None
    return {
        'filename': zip_path.name, 'html_pages': 54, 'shared_assets': len(copied),
        'provenance_files': provenance_files, 'bytes': zip_path.stat().st_size,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solutions-image', choices=['none', 'full', 'main'], default='main',
                        help='Optional clean German Solutions PNG; main keeps header/cards and omits footer.')
    args = parser.parse_args(argv)
    load_inputs()
    DEST.mkdir(parents=True, exist_ok=True)
    outputs = []
    for langs, name in [
        (['DE', 'EN'], 'Higherd_Website_DE_EN.pdf'),
        (['DE'], 'Higherd_Website_DE.pdf'),
        (['EN'], 'Higherd_Website_EN.pdf'),
    ]:
        outputs.append(build_pdf(langs, name))
    compact_reports = [
        build_compact_pdf('Higherd_Website_DE_EN.pdf', 'Higherd_Website_DE_EN_kompakt.pdf'),
        build_compact_pdf('Higherd_Website_DE.pdf', 'Higherd_Website_DE_kompakt.pdf'),
    ]
    compact_report_text = json.dumps(compact_reports, ensure_ascii=False, indent=2)
    (ROOT / 'qa').mkdir(exist_ok=True)
    (ROOT / 'qa/compact-delivery-verification.json').write_text(compact_report_text)
    (DEST / 'compact-delivery-verification.json').write_text(compact_report_text)
    outputs.extend(compact_reports)
    overview = make_overview()
    outputs.append({'filename': overview.name, 'bytes': overview.stat().st_size})
    outputs.append(source_package())
    assert len(outputs) == 7
    supplementary = []
    if args.solutions_image != 'none':
        supplementary.append(make_solutions_image(args.solutions_image))
    report = {
        'date': '2026-12-01', 'revision': 4, 'canonical_pages': 27,
        'languages': ['DE', 'EN'], 'rendered_pages': 54,
        'case_template_detail_pages': ['03', '04'] + [f'{n:02d}' for n in range(6, 17)],
        'legal_text_pending': ['26', '27'], 'outputs': outputs,
        'supplementary_outputs': supplementary, 'pages': METRICS,
        'content_image_policy': {'preferred_uses_per_language': 1, 'maximum_uses_per_language': 2,
                                 'production_logos_and_functional_brand_marks_excluded': True,
                                 'new_media_generated': False},
        'revision_summary': {
            'visual_story': 'Existing project, people and platform images are assigned a stated case and process role; adjacent copy explains the transition.',
            'visitor_journey': 'Offer → relevant use case → business impact → relevant offer or contextual discovery.',
            'roi_treatment': '800% net ROI is an explicitly labelled illustrative model target, not a measured customer outcome. The annual software-related model and full three-year transformation model remain separate.',
            'interaction': 'The ROI model recalculates in HTML. PDFs preserve the visible initial model state and page navigation; calculator controls are not executable in PDFs.',
            'source_documents': ['visual-loop-proposal.json', 'journey-copy-proposal.json', 'journey-link-audit.json', 'roi-evidence.json'],
        },
    }
    (DEST / 'Higherd_Website_Lieferumfang.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2)
    )
    print(json.dumps({k: v for k, v in report.items() if k != 'pages'}, indent=2))


if __name__ == '__main__':
    main()
