#!/usr/bin/env python3
"""Prepare section 2/3/4 copy aligned to the final visual plan; do not edit the builder."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
SOURCE_PATHS = [ROOT / 'detail-case-slots.json', BASE / 'content/case-article-slots.json']
source = {}
for path in SOURCE_PATHS:
    source.update(json.loads(path.read_text())['pages'])
visual = json.loads((ROOT / 'visual-loop-proposal.json').read_text())
page_ids = sorted(visual['page_narratives'])
assert len(page_ids) == 19

# Only heading and paragraph slots change. Lists and existing CTA labels are
# preserved; the builder owns destination-specific CTA labels and navigation.
replacements = {
 '03': {
  '2': {
   'DE': ['Vom Baufeld zum prüfbaren Abschnitt', 'Das Baufeld Unterweser zeigt den technischen Kontext: Fundamente, Anlagen und Schnittstellen müssen prüfbar abgegrenzt werden. Wir verbinden den jeweiligen Abschnitt mit Prüftermin, Nachweis und Verantwortung.'],
   'EN': ['From the construction field to a reviewable section', 'The Unterweser construction field establishes the technical context: foundations, equipment and interfaces need a defined inspection scope. We connect each section with its review date, evidence and accountable person.'],
  },
  '3': {
   'DE': ['Welche Prüfung hält den nächsten Abschnitt auf?', 'Am konzeptionellen Fundamentbeispiel wird der Prüfumfang konkret. Bauleitung und Projektleitung grenzen den Abschnitt ab, verbinden offene Punkte mit dem Planstand und legen fest, welche Nachweise die nächste Entscheidung benötigt.'],
   'EN': ['Which inspection is holding up the next section?', 'The conceptual foundation view makes the inspection scope concrete. The site team and project lead define the section, connect open issues to the drawing revision and agree the evidence needed for the next decision.'],
  },
  '4': {
   'DE': ['Verantwortung bis zur Übergabe festhalten', 'Die illustrative Konverterbaustelle führt den Prüfpunkt zurück zur Ausführung. Die Bauleitung stellt die Nachweise bereit; die Projektleitung klärt mit der entscheidungsberechtigten Person, was freigegeben werden kann und welcher Punkt weiter offen bleibt.'],
   'EN': ['Keep ownership clear through handover', 'The illustrative converter-site scene connects the inspection issue back to construction. The site team supplies the evidence; the project lead and authorised decision-maker agree what can be released and what remains open.'],
  },
 },
 '06': {
  '2': {
   'DE': ['Gateway Gardens: vom Projektumfeld zur Bauaufgabe', 'Luftbild und Baustellenansichten verorten die Arbeit in Gateway Gardens. Für den nächsten Bauabschnitt müssen Planstand, Prüfungen, Übergabe und die verfügbare Projektleitung zusammenpassen.'],
   'EN': ['Gateway Gardens: from project setting to construction work', 'The aerial and site views place the work in Gateway Gardens. The next construction section needs an agreed drawing revision, reviews, handover requirements and available project leadership.'],
  },
  '3': {
   'DE': ['Was braucht der nächste Bauabschnitt?', 'Die Baustellenübersicht macht den Umfang der Aufgabe greifbar. Die Projektleitung klärt zuerst Planstand, offene Prüfungen und Freigabe. Daraus wird sichtbar, welche Koordination und Kapazität für die Ausführung bereitstehen müssen.'],
   'EN': ['What does the next construction section need?', 'The site overview makes the scope of work tangible. The project lead first agrees the drawing revision, outstanding reviews and release requirements. This identifies the coordination and capacity needed for delivery.'],
  },
  '4': {
   'DE': ['Die Aufgabe mit verfügbarer Kapazität verbinden', 'Die Plattformansicht zeigt interne Verstärkung im illustrativen Gateway-Gardens-Planungsszenario. Die Abteilungsleitung prüft verfügbare Stunden und bestehende Zusagen. Im zugehörigen Anwendungsfall wird diese Option mit einer neuen Besetzung der Projektleitung verglichen.'],
   'EN': ['Connect the work to available capacity', 'The platform view shows internal support in the illustrative Gateway Gardens planning scenario. The department lead checks available hours and existing commitments. The associated use case compares this option with a new appointment for project leadership.'],
  },
 },
 '07': {
  '2': {
   'DE': ['Vom Projektkontext zur offenen Entscheidung', 'Das konzeptionelle Tunnelmotiv am Frankenschnellweg eröffnet den Projektkontext. Die folgenden Produktansichten erläutern, wie ein betroffener Abschnitt mit Modell, Planunterlage und offener Aufgabe verbunden wird.'],
   'EN': ['From project context to the open decision', 'The conceptual Frankenschnellweg tunnel view establishes the project setting. The product views explain how an affected section can be connected to its model, drawing and outstanding task.'],
  },
  '3': {
   'DE': ['Welches Detail braucht eine Entscheidung?', 'Der konzeptionelle Stützwandschnitt grenzt die technische Frage ein. Von dieser Stelle aus werden die benötigte Unterlage, der Prüfweg und die zuständige Rolle bestimmt. So bleibt die nächste Aufgabe mit ihrem Projektbezug verbunden.'],
   'EN': ['Which detail needs a decision?', 'The conceptual retaining-wall section narrows down the technical question. That location determines the required document, review route and accountable role. The next task stays connected to its project context.'],
  },
  '4': {
   'DE': ['Aus dem Prüfpunkt wird eine zugewiesene Aufgabe', 'Die Projektübersicht führt offene Aufgaben und Zuständigkeiten zusammen. Modell, Zeichnung und Aufgabenansicht zeigen den Weg zum nächsten Schritt. Der verlinkte Planlauf am Frankfurt Hbf ist ein verwandtes Anwendungsbeispiel für dieselbe Freigabelogik.'],
   'EN': ['Turn the review issue into an assigned task', 'The project overview brings open tasks and owners together. Model, drawing and task views show the route to the next action. The linked Frankfurt Hbf drawing workflow is a related application of the same approval logic.'],
  },
 },
 '09': {
  '2': {
   'DE': ['Unternehmensziele geben der Personalentscheidung Richtung', 'Die Unternehmensübersicht verbindet Workforce und Transformation. Legen Sie den Ausgangswert fest und prüfen Sie, zu welchen der sechs Ziele eine Maßnahme beitragen soll. Dieser gemeinsame Bezug bleibt beim Wechsel auf die Projektebene erhalten.'],
   'EN': ['Company goals give workforce decisions direction', 'The enterprise overview connects the workforce with transformation. Define the baseline and identify which of the six goals a measure should support. This shared context stays in place when moving to the project level.'],
  },
  '3': {
   'DE': ['Welche Projektaufgabe braucht eine andere Besetzung?', 'Die Projektansicht übersetzt das Unternehmensziel in eine konkrete Kapazitäts- und Kompetenzfrage. Vergleichen Sie interne Verstärkung und externe Besetzung mit denselben Annahmen, bevor Sie deren modellierten Beitrag zu den Zielen bewerten.'],
   'EN': ['Which project task needs a different staffing choice?', 'The project view translates the company goal into a specific question about capacity and capability. Compare internal support and external hiring using the same assumptions before assessing their modelled contribution to the goals.'],
  },
  '4': {
   'DE': ['Maßnahme, Verantwortung und Nachmessung verbinden', 'Das Maßnahmen- und Entscheidungsregister hält fest, welche Option geprüft wird, wer entscheidet und welche Annahmen gelten. Vereinbaren Sie zugleich die spätere Messung. Die tatsächliche Entwicklung fließt anschließend in den nächsten Szenarienvergleich ein.'],
   'EN': ['Connect the measure, its owner and follow-up', 'The measures and decision register records the option under review, the decision-maker and the assumptions. Agree the follow-up measurement at the same time. Actual development then informs the next scenario comparison.'],
  },
 },
 '10': {
  '2': {
   'DE': ['Bauteil und Prüfung im selben Arbeitsstand', 'Die konzeptionellen Ansichten der S21-Blendschutzwand verorten einen konkreten Bauteil. Von diesem Bezug aus verbindet Higherd Site.OS offene Punkte, Prüfungen und Übergaben mit dem jeweiligen Abschnitt.'],
   'EN': ['Keep the component and its review in one work status', 'The conceptual S21 glare-protection wall views locate a specific component. From that reference, Higherd Site.OS connects open issues, reviews and handovers to the relevant section.'],
  },
  '3': {
   'DE': ['Welcher Nachweis fehlt für diesen Abschnitt?', 'Die Perspektive der Blendschutzwand macht den Prüfbereich sichtbar. Bauleitung und Projektleitung bestimmen den offenen Punkt, den zugehörigen Planstand und die verantwortliche Prüfrolle. Erst mit dieser Zuordnung lässt sich die nächste Entscheidung vorbereiten.'],
   'EN': ['Which evidence is missing for this section?', 'The glare-protection wall perspective makes the review area visible. The site team and project lead identify the open issue, the relevant drawing revision and the responsible reviewer. This connection provides the basis for the next decision.'],
  },
  '4': {
   'DE': ['Aus dem Bauteil wird ein Prüfpaket', 'Die illustrative Planunterlage zeigt, wie Angaben für die Prüfung strukturiert werden. Der anschließende Workflow verbindet Dokument, zuständige Person und Aufgabe. Die Bauleitung kann damit den benötigten Nachweis bis zur Übergabe verfolgen.'],
   'EN': ['Turn the component into a review package', 'The illustrative drawing document shows how review information is structured. The following workflow connects the document, accountable person and task. The site team can then trace the required evidence through to handover.'],
  },
 },
 '11': {
  '2': {
   'DE': ['Frankfurt Hbf: vom Projektbezug zum Planstand', 'Gesamtansicht und konzeptioneller Schnitt verorten die Planfrage im Frankfurt-Hbf-Beispiel. Das Planmanagement verbindet diesen Projektbezug mit Liefertermin, Revision, Prüfung und dem freigegebenen Stand.'],
   'EN': ['Frankfurt Hbf: from project context to drawing revision', 'The whole view and conceptual section locate the drawing question in the Frankfurt Hbf example. Drawing management connects that context to the delivery date, revision, review and released issue.'],
  },
  '3': {
   'DE': ['Welchen Planstand darf die Baustelle verwenden?', 'Im illustrativen Planlauf bleibt die Auflage aus Index A mit der betroffenen Stelle verbunden. Für Index B müssen Fachprüfung, Bestätigung der Bauüberwachung und Freigaberecht zusammenkommen. Der konzeptionelle Schnitt zeigt den räumlichen Bezug dieser Prüffrage.'],
   'EN': ['Which drawing revision can the site use?', 'In the illustrative workflow, the condition in revision A stays connected to the affected location. Revision B brings together technical review, site confirmation and approval authority. The conceptual section gives this review question its spatial context.'],
  },
  '4': {
   'DE': ['Das Planregister hält den Revisionsbezug fest', 'Der Registereintrag verankert Prüfung und Entscheidung im richtigen Index. Die folgenden Ansichten zeigen die Bedingung in Revision A, ihre Bearbeitung in Revision B und die freigegebene Ausgabe. Nachweis und Freigaberecht bleiben dem jeweiligen Planstand zugeordnet.'],
   'EN': ['The drawing register retains the revision reference', 'The register anchors the review and decision to the correct revision. The following views show the condition in revision A, its response in revision B and the released issue. Evidence and release authority remain linked to the applicable drawing revision.'],
  },
 },
 '13': {
  '2': {
   'DE': ['Bestand und Informationsmodell aufeinander beziehen', 'Das Charlottenburg-Motiv zeigt den Anlagenbestand; die folgende konzeptionelle Ansicht macht die Zuordnung zum Modell greifbar. Ein gemeinsamer Informationsweg braucht dafür eine eindeutige Kennung, eine führende Quelle und klare Zuständigkeit.'],
   'EN': ['Connect the existing asset to its information model', 'The Charlottenburg photograph establishes the existing asset; the following conceptual view makes its relationship to the model tangible. A shared information flow needs a unique identifier, a source of record and clear ownership.'],
  },
  '3': {
   'DE': ['Denselben Anlagenpunkt in beiden Ansichten erkennen', 'Der konzeptionelle Anlagenschnitt führt die Frage vom sichtbaren Bestand zur Modellstelle. An einem konkreten Prüfpunkt klären wir Quelle, Kennung, Zugriffsrechte und Verantwortung, bevor die Verbindung zwischen Systemen ausgearbeitet wird.'],
   'EN': ['Identify the same asset location in both views', 'The conceptual plant section takes the question from the visible asset to its model location. At a specific review point, we agree the source, identifier, permissions and owner before developing the connection between systems.'],
  },
  '4': {
   'DE': ['Die Quelle mit dem richtigen Projektbezug verbinden', 'Die illustrative Konfigurationsansicht erläutert, wie Quellen und Zielsysteme zugeordnet werden. Das Projektteam prüft diesen Informationsweg an einer gemeinsamen Kennung. Die weiteren Projektmotive zeigen getrennte Anwendungsfelder für dasselbe Prinzip.'],
   'EN': ['Connect the source to the correct project reference', 'The illustrative configuration view explains how sources and target systems are mapped. The project team checks this information flow using a shared identifier. The additional project images show separate applications of the same principle.'],
  },
 },
 '14': {
  '4': {
   'DE': ['Anforderungen vor der Auswahl prüfen', 'Das UC07-Rollenprofil konkretisiert die Aufgaben für die Power-Platform-Entwicklung. Die laufende Aufgabenverfolgung erhält ein eigenes Profil für die studentische Unterstützung. Projektleitung und Recruitingteam prüfen für jede Rolle Anforderungen, Nachweise und Verfügbarkeit, bevor eine Empfehlung zur Besetzung wird.'],
   'EN': ['Review requirements before selecting people', 'The UC07 role brief specifies the Power Platform development work. Ongoing action tracking receives a separate brief for working-student support. The project lead and hiring team review requirements, evidence and availability for each role before a recommendation becomes an appointment.'],
  },
 },
 '16': {
  '4': {
   'DE': ['Eine prüfbare Shortlist für die Entscheidung', 'Die Kandidatenübersicht führt die fachlichen Anforderungen mit Nachweisen und Verfügbarkeit zusammen. Projektleitung und Recruitingteam prüfen die Begründung jedes Vorschlags. Die anschließende Teamprojektion bleibt ein gesonderter Teil der Abwägung; die verantwortliche Person dokumentiert die Auswahl.'],
   'EN': ['A reviewable shortlist for the decision', 'The candidate overview connects technical requirements with evidence and availability. The project lead and hiring team examine the reasons for each recommendation. The subsequent team projection remains a separate part of the assessment; the accountable person records the selection.'],
  },
 },
 '19': {
  '2': {
   'DE': ['Wenn Freigaben während des Urlaubs liegen bleiben', 'Das konzeptionelle Coburg-Motiv eröffnet den Bahnkontext. Im illustrativen UC07-Bahnelektrifizierungsszenario bleiben Freigaben während der Abwesenheit der Projektleitung liegen. Eine Entwicklungskraft richtet Vertretungswege ein; eine studentische Kraft hält Entscheidungen, Zuständige und Fristen aktuell.'],
   'EN': ['When approvals pause during leave', 'The conceptual Coburg view establishes the railway setting. In the illustrative UC07 railway-electrification scenario, approvals wait while the project lead is away. A developer sets up deputy routing; a working student keeps decisions, owners and deadlines current.'],
  },
 },
 '20': {
  '3': {
   'DE': ['Eine Projektaufgabe, zwei Kapazitätsoptionen', 'Der konzeptionelle Gateway-Gardens-Schnitt verortet die Aufgabe, für die Leitungskapazität benötigt wird. Die Demo vergleicht eine neue Leitung mit 39 Wochenstunden und interne Verstärkung mit 16 Stunden; 23 Stunden bleiben im Herkunftsprojekt. Beide Optionen werden an denselben Zielen geprüft.'],
   'EN': ['One project responsibility, two capacity options', 'The conceptual Gateway Gardens section locates the work that needs leadership capacity. The demo compares a new lead with 39 hours per week and internal support with 16 hours; 23 hours remain on the originating project. Both options are assessed against the same goals.'],
  },
  '4': {
   'DE': ['Den gemeinsamen Ausgangswert des Teams prüfen', 'Die Teamansicht zeigt die Ausgangssituation vor dem Vergleich. Die Abteilungsleitung prüft verfügbare Kapazität und bestehende Zusagen. Auf dieser Grundlage werden interne Verstärkung und externe Besetzung als Alternativen bewertet; die tatsächliche Teamwirkung wird nach der Entscheidung gesondert gemessen.'],
   'EN': ['Review the shared team baseline', 'The team view shows the starting point before comparison. The department lead checks available capacity and existing commitments. Internal support and external hiring are assessed as alternatives against this baseline; actual team impact is measured separately after the decision.'],
  },
 },
 '21': {
  '2': {
   'DE': ['Schutztechnik für die Inbetriebnahme', 'Der konzeptionelle Unterweser-Anlagenschnitt veranschaulicht den technischen Einsatzbereich. Im illustrativen UC06-Beispiel benötigt das Arbeitspaket WP-EL-042 innerhalb von acht Wochen zwei Vollzeitäquivalente in der Schutztechnik. Anforderungen, Nachweise und Verfügbarkeit führen zur begründeten Auswahl.'],
   'EN': ['Protection engineering for commissioning', 'The conceptual Unterweser converter section illustrates the technical setting. In the illustrative UC06 example, work package WP-EL-042 needs two full-time equivalents in protection engineering within eight weeks. Requirements, evidence and availability support a reasoned selection.'],
  },
 },
 '23': {
  '2': {
   'DE': ['Vom Projektbeispiel zur vergleichbaren Messung', 'Der konzeptionelle Riederwaldtunnel-Schnitt veranschaulicht das Bauumfeld. Für die Messung wählen Sie einen wiederkehrenden Plansatz oder eine Einreichung und definieren vollständigen Eingang, Prüfung und Freigabe. Vergleichen Sie gleichartige Vorgänge über einen festgelegten Zeitraum.'],
   'EN': ['From the project example to a comparable measurement', 'The conceptual Riederwald tunnel section illustrates the construction setting. For measurement, choose a recurring drawing or submission package and define complete receipt, review and release. Compare equivalent packages over an agreed period.'],
  },
  '4': {
   'DE': ['Eingang und Freigabe als Messpunkte festhalten', 'Die Messvorlage erfasst, wann ein vollständiger Vorgang eingeht und wann er autorisiert freigegeben wird. Die Prozessverantwortlichen legen Ausgangswert, Ziel und Nachmessung fest. Erfasster Arbeitsaufwand bleibt von der verstrichenen Wartezeit getrennt.'],
   'EN': ['Record receipt and release as measurement points', 'The template records when a complete package arrives and when its release is authorised. The process owner agrees the baseline, target and follow-up. Recorded handling effort remains separate from elapsed waiting time.'],
  },
 },
 '24': {
  '3': {
   'DE': ['Arbeit, Fähigkeiten und Kapazität zuerst festhalten', 'Die Messvorlage beginnt beim Arbeitspaket: Welche Fähigkeiten werden benötigt, welche Stunden sind verfügbar und welche Zusagen gelten bereits? Diese Ausgangslage trägt den späteren Szenarienvergleich. Rollenpassung, modellierte Teamwirkung und gemessene Entwicklung werden jeweils mit eigener Definition bewertet.'],
   'EN': ['Record the work, capabilities and capacity first', 'The measurement template starts with the work package: which capabilities are required, which hours are available and which commitments already exist? This baseline supports the later scenario comparison. Role fit, modelled team impact and observed development each retain their own definition.'],
  },
 },
}

pages = {}
changes = []
for pid in page_ids:
    pages[pid] = {}
    for language in ['DE', 'EN']:
        sections = {number: deepcopy(source[pid][language]['sections'][number]) for number in ['2', '3', '4']}
        for number, languages in replacements.get(pid, {}).items():
            pair = languages[language]
            assert len(pair) == 2
            for index, value in enumerate(pair):
                previous = sections[number][index]
                sections[number][index] = value
                if previous != value:
                    changes.append({'page': pid, 'language': language, 'section': number,
                                    'slot': index, 'previous': previous, 'updated': value})
        for number, expected_count in [('2', 2), ('3', 6), ('4', 3)]:
            assert len(sections[number]) == len(source[pid][language]['sections'][number]) == expected_count
            assert sections[number][2:] == source[pid][language]['sections'][number][2:]
        pages[pid][language] = {'sections': sections}

report = {
    'revision': 4,
    'status': 'ready_for_section_merge',
    'scope': 'All 19 detail, case and impact pages, DE/EN. Only heading/paragraph slots 0 and 1 in existing sections 2, 3 and 4 may change. Bullet lists, CTA slots and outer architecture are preserved.',
    'merge_rule': 'For each page and language, update the existing sections dictionary with these three section lists. Do not replace the entire page or language dictionary.',
    'source_files': [{'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in SOURCE_PATHS],
    'visual_source': 'visual-loop-proposal.json',
    'truth_rules': [
        'Project photographs establish context, not a claim that Higherd delivered a measured outcome there.',
        'Concept images and illustrative platform scenarios remain identified as such.',
        'The Coburg motif is railway context for the separate illustrative UC07 staffing scenario.',
        'The Unterweser concept establishes technical context for illustrative UC06; no real staffing outcome is implied.',
        'Charlottenburg photo/concept correspondence does not establish a deployed Higherd system integration.',
        'Gateway staffing variants are alternatives, not successive completed events.',
        'The 800% ROI model is handled by the separately sourced ROI component, not attributed to these photographs or named cases.',
    ],
    'navigation_notes': {
        '06': 'Gateway context → case20 → impact24 → Project Management; retain the related plan-process route via11→18→23.',
        '07': 'Frankenschnellweg context → model/drawing/task views; any Hbf18 link must be labelled a related application.',
        '03_10_13': 'The original section4 CTA text still says road project. The builder must use the destination-specific CTA labels from journey-copy-proposal.json.',
    },
    'pages_unchanged_in_these_sections': sorted(set(page_ids) - set(replacements)),
    'changed_slots': len(changes),
    'changes': changes,
    'pages': pages,
}
(ROOT / 'aligned-copy.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps({'pages': len(pages), 'changed_slots': len(changes),
                  'unchanged_pages': report['pages_unchanged_in_these_sections'],
                  'path': str(ROOT / 'aligned-copy.json')}, ensure_ascii=False))
