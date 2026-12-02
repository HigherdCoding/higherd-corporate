# Higherd website - English implementation handover

**Revision 4 · 1 December 2026 · Prepared for Eljon Enesi**

## 1. Delivery status and source order

Implement Revision 4 using the original editable Figma design and the supplied website bundle as the reference for current copy, images, interactions and links. The bundle contains **27 canonical pages in German and English: 54 HTML pages**. It is a review and implementation package; this handover does **not** establish that the Netlify website has been updated. Revision 4 has **not been written back into the live Figma files**. [S1, S2]

Use the sources in this order:

1. **Existing Figma/Netlify architecture:** preserve the established navigation, typography, components, colours and page families.
2. **Revision 4 HTML and PDFs:** use the current copy, image assignments, captions, case connections and implemented interaction behaviour.
3. **Source manifests:** use the documented provenance, credits, scenario classifications and exact asset mappings when editing or exporting.

The public [Netlify reference](https://hgwebsite.netlify.app/) supplies the original frontend structure. Its older copy must not overwrite the supplied Revision 4 text. The user prefers static image assets and editable Figma work; the HTML bundle is the implementation reference, not a replacement for the editable design. [S1, S2]

| Deliverable | How to use it |
|---|---|
| `Higherd_Website_Code_DE_EN.zip` | Website code, DE/EN pages and supporting resources; extract together with all three image ZIPs below. |
| `Higherd_R4_Project_Concepts.zip` | Project-concept originals, asset-ID index and placement CSV. |
| `Higherd_R4_Project_and_People_Photos.zip` | Project/site and people-scene originals, asset-ID index and placement CSV. |
| `Higherd_R4_Product_Platform_and_Models.zip` | Native product/platform exports and models, asset-ID index and placement CSV. |
| `Higherd_Website_EN.pdf` | Complete English compact edition: 27 pages, bookmarks and navigable links. Native product/model image dimensions are retained. |
| `Higherd_Website_DE.pdf` | Complete German compact counterpart. Keep both PDFs in the same folder so cross-language PDF links resolve. |
| `Higherd_Figma_Links_EN.md` and `.csv` | Exhaustive handover index of recorded Figma source links and their roles. |
| `sources/revision4/` in the website ZIP | Copy, image, journey, ROI and audit records. |
| `sources/assembly/` in the ZIP | Assembly and interaction source; implementation documentation, not a required production Python server. |

**Extract all four ZIPs into the same destination so their `Higherd_Website_DE_EN/` folders merge.** Then open `Higherd_Website_DE_EN/index.html`. Keep `DE/`, `EN/` and `assets/` together and preserve existing asset filenames. Opening the code ZIP without the three image packs will leave image files missing. Full image indexes are `Higherd_Asset_Index_EN.csv` and `Higherd_Media_Placements_DE_EN.csv`; pack-specific indexes sit under the merged `handover/` folder.

**Legal content:** review pages 26/27 are placeholders. Preserve existing approved legal pages and reconcile these routes with the **24 November 2026 DE/EN legal handover**, subject “Higherd Website | Datenschutz & Impressum DE/EN | Frontend-Handover und Freigabe”, before publishing. The placeholder status does not mean approved legal text is unavailable elsewhere. [S8]

## 2. Canonical sitemap and layout

The following IDs remain stable across both languages. The package uses `DE/<slug>.html` and `EN/<slug>.html`; `sitemap.json` maps these filenames to the canonical production routes below. Language switching must retain the current page. Existing Higherd Way links to the six shared offers use the same canonical Solution pages; do not create duplicate content pages for those entries. [S1]

| ID | Page | Canonical route |
|---|---|---|
| 01 | Home | `/` |
| 02 | The Higherd Way | `/higherd-way` |
| 03 | Project Controls | `/higherd-way/project-controls` |
| 04 | Decision Workflows | `/higherd-way/decision-workflow` |
| 05 | Solutions | `/solutions` |
| 06 | Project Management | `/solution-category/hpm` |
| 07 | Project Intelligence | `/solution-category/hpi` |
| 08 | Workforce Management | `/solution-category/hwm` |
| 09 | Workforce Intelligence | `/solution-category/hwi` |
| 10 | Digital Construction Management / Site.OS | `/solution/digital-construction-management` |
| 11 | BIM & Plan Management | `/solution/bim-plan-management` |
| 12 | Workflow Automation | `/solution/workflow-automation` |
| 13 | Connected Project Systems | `/solution/connected-project-systems` |
| 14 | Engineering Recruiting & Headhunting | `/solution/engineering-recruiting-and-headhunting` |
| 15 | Digital Teams as a Service | `/solution/digital-teams-as-a-service` |
| 16 | Talent Matching Platform | `/solution/talent-matching-platform` |
| 17 | Our Work | `/our-work` |
| 18 | Signature and Plan Process Management | `/our-work/signature-and-plan-process-management` |
| 19 | AI Use in Complex Projects | `/our-work/ai-use-in-complex-projects` |
| 20 | Strategic Personal Planning | `/our-work/strategic-personal-planning` |
| 21 | Matching Key Components | `/our-work/matching-key-components` |
| 22 | Business Impact | `/business-impact` |
| 23 | Project & Workflow Performance | `/business-impact/project-and-workflow-performance` |
| 24 | Workforce & Matching Performance | `/business-impact/workforce-and-matching-performance` |
| 25 | Contact | `/contact` |
| 26 | Privacy - review placeholder | `/privacy` |
| 27 | Terms - review placeholder | `/terms` |

Keep the homepage's six sections. Pages 03/04 and 06-16 use the existing eight-section case layout: title, context, challenge, solution/responsibility, solution components, before/after or comparison, connected views, next action. Cases 18-21 retain that structure. Impact pages 23/24 retain their additional related-impact section. Loop navigation, captions and the ROI component sit **inside existing sections**, rather than creating a different site architecture. [S1, S2]

## 3. The visual and visitor loop

Every image must explain a step: **work context → specific issue → responsible action → relevant product view → outcome or measurement → next decision**. A service establishes the work and responsibility; the product shows how it is handled; the case follows one decision; Business Impact explains the measurement and economic assumptions. The next action returns to a relevant offer or carries the context into Contact. [S3]

Preserve all seven routes, using the page IDs above:

| Route | Required path |
|---|---|
| Project Management - Gateway capacity | 05 → 06 → 20 → 24 → 06 |
| Project Management - related drawing process | 05 → 06 → 11 → 18 → 23 → 06 |
| Project Intelligence | 05 → 07 → 12 → 18 → 23 → 07 |
| Workforce Management - recruiting | 05 → 08 → 14 → 19 → 24 → 08 |
| Workforce Management - teams | 05 → 08 → 15 → 20 → 24 → 08 |
| Workforce Intelligence - matching | 05 → 09 → 16 → 21 → 24 → 09 |
| Workforce Intelligence - scenario | 05 → 09 → 20 → 24 → 09 |

Keep direct enquiry available. Shared impact pages need the relevant return destinations: page 23 returns to Project Management and Project Intelligence; page 24 returns to Project Management, Workforce Management and Workforce Intelligence. Gallery actions lead to cases, services or impact; private Figma/SharePoint source links are not visitor CTAs. [S3]

### Keep the case identities clear

- **18 - Frankfurt Hbf:** the illustrative drawing workflow follows revision A's condition, revision B's response, review and release. A photograph establishes project context; it does not prove a measured process result.
- **19 - UC07:** an illustrative rail-electrification staffing scenario separates development of deputy/approval routing from working-student action tracking. Higherd AI prepares requirements; the responsible person reviews evidence and decides. The Coburg concept is railway context, not a documented outcome of this staffing scenario.
- **20 - Gateway Gardens / UC09:** eight people share capacity. Compare a new lead at **39 hours/week** with **16 internally allocated hours**, leaving **23 hours** on the originating project. These are alternative scenarios, not consecutive achieved outcomes.
- **21 - UC06 / WP-EL-042:** protection-engineering commissioning requires **two FTE within eight weeks** in the illustrative example. Role fit, candidate evidence, availability and projected team contribution remain separate checks. [S2, S3]

Page 06 connects Gateway construction context to case 20's capacity decision. Page 07 uses Frankenschnellweg context, model, drawing and task views; its Frankfurt Hbf link is explicitly a **related application**. Charlottenburg photo/concept correspondence explains an information-mapping principle, not evidence of a deployed integration. [S3]

## 4. Images, framing and brand

| Area | Image purpose |
|---|---|
| Project Management | Project/site photographs and construction details, connected to the work and capacity required. |
| Project Intelligence | Project context followed by the relevant model, drawing, task or workflow view. |
| Workforce Management | People doing technical work, coordinating, reviewing plans and handing over responsibility. |
| Workforce Intelligence | Enterprise/workforce views, capability gaps, evidence, scenarios and human decisions. |

Use each content motif **once wherever possible and never more than twice per language**. Crops, renamed files, language variants and alternate representations of the same motif count together. Functional production logos are excluded. Resolve underlying families using original composition and Figma-frame provenance as well as file hashes. For example, `uc6projection` is a crop of `uc6report` and counts in the same family. Page 21's evidence view uses `uc06_shortlist` so that the report/projection family stays within the limit. [S4]

Keep landscape imagery in landscape frames and complete platform views on white. Put the caption and purpose directly beside or below the image. Retain the original indigo controls, white/cream surfaces, typography and footer colours. Keep the removed pink/violet decorative image glows absent; do not recolour project photographs or native product interfaces. Preserve the existing homepage AI-section treatment. [S2, S4]

A `sequence` gallery develops one decision. A `related_applications` gallery identifies different projects using the same process. Do not silently turn unrelated images into one site's progression. Gateway's internal/external staffing choices are a branch comparison. Photograph/concept and whole/section pairs are different representations, not before-and-after proof. [S3]

Use the supplied asset/placement CSVs, `service-product-media.json`, image inventories and `media-placement-report.json` to resolve source asset IDs to delivered files. Keep credits, classifications and any review-only flags. AI-created people scenes stay labelled illustrative; do not describe them as verified photographs of named employees or a client team. Platform data remains simulated where documented. Website copy/captions are bilingual; native screenshots retain their original export language. Do not substitute PDF screenshots for native image exports. [S4]

The product name is **Higherd AI** throughout headings, copy, CTAs, alt text and metadata. Replace product references to “Vitena Intelligence” or “Vitena AI”. Keep **Vitena Xhori** as the human quote author. “Follow Vitena” belongs beside her quote and links to [her LinkedIn profile](https://de.linkedin.com/in/vitenaxhori). [S5]

## 5. Components, interactions and economic evidence

| Component | Existing location and implementation reference |
|---|---|
| Detail media frames | Sections 2-4; `.r4-media-frame`, `data-loop-case`, `data-loop-role`. Copy alignment: `aligned-copy.json`. |
| Connected gallery | Section 7; `.r4-story-card`, `data-r4-gallery`, adjacent purpose/caption and a relevant action. |
| Four-step journey | `.r4-loop-nav` inside section 1. Section anchors include `context`, `decision`, `workflow`, `outcome`, `connected-views`, `next-step`. |
| Home tabs | Section 2's four project/model/review/action states; section 3's four business streams. Update image, alt text, purpose and CTA together. |
| ROI calculator | Page 24, existing section 5, `#roi-model`. Source: `roi_component.py`. Compact links appear on pages 01, 09 and 22. |
| Contact context | Page 25; `requestType`, `subject` and the contextual return link. Source: `journey_enhancements.py`. |

The two Python component files above are supplied under `sources/assembly/` with the `revision4-` prefix. Port their behaviour into the existing frontend rather than introducing a Python runtime requirement. Retain keyboard-accessible tabs, mobile navigation, visible focus, meaningful alt text and localized validation. [S6]

### ROI: keep the scope and arithmetic visible

The calculator is a **modelled business case**, not a measured customer result:

**Net ROI = (attributable gross benefit − total attributable cost) ÷ total attributable cost × 100.**

- **Annual software-related buyer model:** €1.0M software plus €0.2M buyer integration/operation costs = **€1.2M total annual cost**. **€10.8M attributable annual benefit** gives exactly **800% net ROI**, €9.6M net benefit and a 9.0× benefit/cost ratio. Exceeding 800% requires more than €10.8M under those assumptions.
- **Three-year transformation model:** **€20M full programme cost** and **€180M cumulative attributable benefit** give 800% undiscounted net ROI. Do not substitute the software subscription for the programme-cost denominator.
- **Separate Project Intelligence estimate:** at least **800 engineering hours/month**, or 9,600/year at equal usage, is estimated capacity potential. It is not an 800% ROI result or automatically cash saved. [S7]

Preserve the model labels, period, source note, reset behaviour and accessible invalid-input state. Require positive finite cost and nonnegative finite benefit. The loop ends with implementation, measurement and updated assumptions. PDFs show the printed initial state; their calculator controls do not execute. [S6, S7]

### Contact behaviour

The delivered form prepares an email through `mailto:info@higherd.de`; it has **no form backend, CRM submission or booking confirmation**. Carry `interest`, `case` and `from` into the enquiry. Accept only the four known business-stream values and known page/case IDs. `scenario=commercial_800` identifies the separate illustrative business case. Prefill existing fields without overwriting user edits. Any backend integration is a separate implementation task. [S6]

## 6. Implementation order and acceptance

1. **Establish the baseline:** merge the code ZIP and all three image ZIPs, review the English PDF and original editable Figma, and map existing routes to the 27 IDs.
2. **Implement one complete route first:** Gateway 06 → 20 → 24 → 06, including the image story, ROI link, return actions and Contact context. Then implement the Hbf route and the remaining five routes.
3. **Apply the media/copy mappings:** use the supplied native assets and adjacent captions. Retain project/scenario identity when moving between images and product views.
4. **Port the interactions:** tabs, mobile navigation, contextual enquiry and the single canonical ROI model. Keep DE/EN counterparts aligned.
5. **Reconcile release content:** retain approved legal pages and check the 24 November legal handover. Confirm the intended Contact delivery method before describing any submission success.
6. **Review the staged implementation:** use the checks below, then obtain the owner's release decision. A reference ZIP or PDF is not itself a production deployment.

### Acceptance criteria

- All 27 canonical pages exist in both languages; the language switch retains page identity. All seven routes close through case, impact and the relevant offer or enquiry.
- Internal links and section anchors resolve. Gallery CTAs do not send visitors to internal design/source storage. Home tabs update the corresponding image, caption and CTA together, including keyboard use.
- Media stays complete and legible at desktop and mobile widths. Captions remain attached to images; there is no horizontal overflow, clipped screenshot or missing image. Original arrow glyphs and brand colours remain intact.
- No content family exceeds two uses per language. Credits, illustrative-scene labels and simulated-data labels survive implementation. Related projects and staffing alternatives are clearly identified.
- The annual ROI preset returns 800% for 1.2/10.8 and 900% for 1.2/12; the three-year preset returns 800% for 20/180. Zero cost produces an accessible error; reset restores the selected model. No named client is credited with an unverified 800% outcome.
- Contact preserves the selected case or commercial-model context and respects user edits. Existing approved legal pages remain available; review placeholders are not published over them.

The supplied audits cover all 54 HTML pages, media-family reuse and the seven visitor routes. Runtime checks recorded **30 cases and 526 assertions** passing, covering ROI presets/validation, mobile behaviour, the eight home-tab states and contact context. Use the final bundled audit records for the delivery status and recheck these behaviours after porting them to the production frontend. [S4, S6]

## 7. Figma and source index

Use **`Higherd_Figma_Links_EN.md` and `Higherd_Figma_Links_EN.csv`** for the exhaustive source index. The starting links below do not mean Revision 4 was written into Figma. The specific DE/EN website frames are **copy-provenance nodes**, not proof that they contain the original architecture or updated Revision 4 layout. Implement against the original editable design and the current reference bundle. Access sharing is handled separately.

- [Marketing_Higherd source file](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd)
- [English desktop home/copy source - “Who owns the next approval?”](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=692-19)
- [German desktop home/copy source](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=692-12)
- [Higherd platform source frame recorded in the media registry](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9742-30627)

Paths below are relative to the extracted website bundle. They preserve detailed per-page Figma nodes, image provenance and implementation decisions without repeating the full inventories here.

| Ref. | Source |
|---|---|
| S1 | `sources/revision4/sitemap.json`; `page-index.json`; bundle `README.md`. |
| S2 | `sources/base-copy/canonical-copy.json`; `sources/revision4/detail-case-slots.json`, `detail-case-provenance.json`, `aligned-copy.json`; base case/article copy. |
| S3 | `sources/revision4/visual-loop-proposal.json`, `journey-copy-proposal.json`, `journey-link-audit.json`. |
| S4 | `sources/revision4/image-plan.json`, `service-product-media.json`, image inventories, `media-placement-report.json`, `image-usage-audit.json`, `background-removal-report.json`; `sources/media-source-notes/`. |
| S5 | `sources/revision4/quote-and-brand.json`; sourced catalogue quotation and recorded profile destination. |
| S6 | `sources/assembly/revision4-journey_enhancements.py`, `revision4-roi_component.py`; `sources/revision4/interaction-audit.json`. |
| S7 | `sources/revision4/roi-evidence.json` and `.md`: SHRM Commercial Evidence, 2 Nov 2026 p.4; Market Research, 1 Nov 2026 p.6; EN catalogue p.15 / printed p.26 for the engineering-hours estimate. |
| S8 | Existing 24 November 2026 DE/EN legal email handover to Eljon; reconcile its approved content with this review package before release. |
