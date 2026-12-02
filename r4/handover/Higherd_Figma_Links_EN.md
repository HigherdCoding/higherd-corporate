# Higherd — Figma source links and R4 review guide

Prepared for Eljon from the existing local provenance on 1 December 2026.

## Start here

**The supplied Revision 4 HTML is the updated website review. It has not been written back to Figma.** The Figma links below open the original source files and frames from which copy or product imagery was recovered. They are references for implementation, not a claim that those source frames contain the R4 website.

| Reference | Open | Use it for |
|---|---|---|
| Marketing_Higherd website source index | [Open existing Figma sitemap/source page](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=691-12) | Website copy provenance and marketing/product source views. |
| Higherd product source | [Open existing product file at the UC04 register](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9816-111464) | Original product UI frames for approvals, matching and workforce intelligence. |
| Original website architecture | [Netlify home](https://hgwebsite.netlify.app) · [Decision Workflow](https://hgwebsite.netlify.app/higherd-way/decision-workflow) · [Use-case structure](https://hgwebsite.netlify.app/our-work/signature-and-plan-process-management) | Original layout, hierarchy and section structure. The frontend copy and imagery on these references may be older. |
| Updated R4 review | Merge the four ZIP packages as described below, then open `Higherd_Website_DE_EN/EN/home.html` or `Higherd_Website_DE_EN/DE/home.html` | Updated picture sequence, captions, links, ROI model and interactions. These are package paths, not Figma links. |

### Open the complete R4 review

Extract all four archives into the **same parent folder**, allowing their `Higherd_Website_DE_EN` folders to merge:

1. `Higherd_Website_Code_DE_EN.zip`
2. `Higherd_R4_Project_Concepts.zip`
3. `Higherd_R4_Project_and_People_Photos.zip`
4. `Higherd_R4_Product_Platform_and_Models.zip`

Then open `Higherd_Website_DE_EN/EN/home.html` for English or `Higherd_Website_DE_EN/DE/home.html` for German. Keep the merged folder structure intact so the website can resolve the supplied pictures, platform views and model files.

### Architecture authority

The local source files identify the original Netlify DOM, the canonical 27-page sitemap and the placement guide as the architecture reference. `full-website/content/figma-frame-index.json` labels the marketing copy frames **COPY ONLY**; `latest-figma-copy.json` says their geometry, group count and navigation must not replace the canonical original architecture. A separate original-layout Figma file or frame is not identified in the supplied provenance. Do not label the recovered copy frames as that missing layout source.

A focused read-only check of the prior Eljon handover found the 23 November 2026 email titled “www.higherd.de | Zbatim 1:1 i faqes DE/EN dhe logoja zyrtare në krye”. It directs implementation from the supplied corporate website ZIP and its Figma-link PDF, but its body does not identify a separate original-layout Figma file. The local PDF was already included in this source check.

The Marketing source-index link is recorded in `figma-source-docs/Higherd_Website_Placement_and_Copy.pdf`, pages 1 and 15. The product entry and all used-media links are recorded in `full-website/revision4/service-product-media.json`. Source paths in this guide are provenance identifiers from the implementation workspace; the CSV gives the exact JSON locations.

## Website copy frames

These are the 46 recorded source frames for 23 core pages. Use them to trace earlier wording and its source. Use the current R4 handover for the revised connected story, captions and decisions. Pages 23–24 use sourced editorial adaptation; pages 26–27 have no dedicated current copy frame in this extraction.

| Page | Canonical page | English source | German source |
|---|---|---|---|
| 01 | Homepage (`home`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=692-19) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=692-12) |
| 02 | Higherd Way introduction (`higherd-way`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84680) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84679) |
| 03 | Project Controls (`project-controls`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84709) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84708) |
| 04 | Decision Workflows (`decision-workflows`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84714) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84713) |
| 05 | Solutions overview (`solutions`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-29) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-12) |
| 06 | Higherd Project Management (`project-management`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-31) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-14) |
| 07 | Higherd Project Intelligence (`project-intelligence`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-32) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-15) |
| 08 | Higherd Workforce Management (`workforce-management`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-33) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-16) |
| 09 | Higherd Workforce Intelligence (`workforce-intelligence`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-34) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-17) |
| 10 | Digital Construction Management / Site.OS (`digital-construction-management`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-35) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-18) |
| 11 | BIM & Plan Management (`bim-plan-management`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-36) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-19) |
| 12 | Workflow Automation (`workflow-automation`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-37) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-20) |
| 13 | Connected Project Systems (`connected-project-systems`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-38) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-21) |
| 14 | Engineering Recruiting & Headhunting (`engineering-recruiting`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84702) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84701) |
| 15 | Digital Teams as a Service (`digital-teams`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-40) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-23) |
| 16 | Talent Matching Platform (`talent-matching`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-41) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-24) |
| 17 | Our Work overview (`our-work`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-30) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-13) |
| 18 | Signature and Plan Process Management (`signature-plan-process`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-42) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-25) |
| 19 | AI Use in Complex Projects (`ai-complex-projects`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-43) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-26) |
| 20 | Strategic Personal Planning (`strategic-personal-planning`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-44) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-27) |
| 21 | Matching Key Components (`matching-key-components`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-45) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=698-28) |
| 22 | Business Impact overview (`business-impact`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84688) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84687) |
| 25 | Contact (`contact`) | [EN frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84693) | [DE frame](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=2069-84692) |

## Source frames for media actually used in R4

The current R4 media audit contains 96 used asset IDs. **36 of those assets have recorded Figma links, pointing to 35 distinct frames.** Every linked asset below is used in the delivered site, including media exposed through homepage tabs.

| Asset ID | Original view | R4 pages | Figma source |
|---|---|---|---|
| `capacity` | Internal support in the planning scenario | 06, 20 | [Marketing_Higherd · 1164:2130](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1164-2130) |
| `drawing` | Drawing review with comments | 01, 07 | [Marketing_Higherd · 1268:7185](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1268-7185) |
| `hiring` | Role requirements and hiring decision | 14, 19 | [Marketing_Higherd · 1773:73946](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1773-73946) |
| `match` | Requirements, candidates and team contribution | 14, 19 | [Marketing_Higherd · 1773:74742](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1773-74742) |
| `model` | Project model and connected systems | 01, 07 | [Marketing_Higherd · 1262:5946](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1262-5946) |
| `overview` | Project overview and open tasks | 01, 07 | [Marketing_Higherd · 1270:6450](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1270-6450) |
| `pdf` | Drawing document with structured information | 10, 12 | [Marketing_Higherd · 1001:17](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1001-17) |
| `source` | System connections and project sources | 12, 13 | [Marketing_Higherd · 1316:6955](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1316-6955) |
| `task` | Team tasks and responsibilities | 01, 07 | [Marketing_Higherd · 1268:5971](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1268-5971) |
| `team` | Internal candidates and availability | 20 | [Marketing_Higherd · 1156:1877](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1156-1877) |
| `uc04_client_approval` | Higherd product demo · Revision B at the client-approval step · illustrative data | 04, 18 | [Higherd · 9816:113132](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9816-113132) |
| `uc04_m04` | Completed review for revision A | 11, 18 | [Higherd · 9816:111926](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9816-111926) |
| `uc04_register` | Drawing register and revision status | 11, 18 | [Higherd · 9816:111464](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9816-111464) |
| `uc04_release` | Issued-document register | 11, 18 | [Higherd · 9816:113734](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9816-113734) |
| `uc04_review_b` | Revision B in the review workflow | 11, 18 | [Higherd · 9816:112529](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9816-112529) |
| `uc06_candidate_discovery` | Higherd product demo · Engineering candidate discovery · illustrative data | 02, 16 | [Higherd · 9272:871](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9272-871) |
| `uc06_evidence_assessment` | Higherd product demo · Candidate evidence and team contribution · illustrative data | 16, 21 | [Higherd · 9272:1238](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9272-1238) |
| `uc06_hiring_review` | Higherd product demo · Documented hiring review · illustrative data | 16, 21 | [Higherd · 9272:1972](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9272-1972) |
| `uc06_requirement` | Higherd product demo · Engineering work-package requirements · illustrative data | 16 | [Higherd · 9285:129](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9285-129) |
| `uc06_shortlist` | Higherd product demo · Candidate comparison and shortlist · illustrative data | 16, 21 | [Higherd · 9272:1605](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9272-1605) |
| `uc07_higherd_ai_answer` | Higherd product demo · Higherd AI explains the workshop staffing need · illustrative data | 01, 19 | [Marketing_Higherd · 1715:78](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1715-78) |
| `uc07_job_board` | Higherd product demo · Job board with roles and talent access · illustrative data | 14, 19 | [Marketing_Higherd · 1523:15639](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1523-15639) |
| `uc07_job_requirements` | Higherd product demo · Full Power Platform Developer role requirements · illustrative data | 14, 19 | [Marketing_Higherd · 1462:12676](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1462-12676) |
| `uc09_current_team` | Project-team baseline | 20 | [Marketing_Higherd · 1125:262](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1125-262) |
| `uc09_hiring_39h` | External hire in the planning scenario | 20 | [Marketing_Higherd · 1164:2435](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1164-2435) |
| `uc6gap` | Required capabilities and available capacity | 17, 21 | [Higherd · 9272:504](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9272-504) |
| `uc6projection` | Expected contribution in the example scenario | 21 | [Higherd · 9338:2468](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9338-2468) |
| `uc6report` | Job requirements and candidate comparison | 16 | [Higherd · 9338:2468](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9338-2468) |
| `wi_enterprise_overview` | Higherd product demo · Enterprise workforce and transformation overview · illustrative data | 01, 09 | [Higherd · 9252:436](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9252-436) |
| `wi_project_alignment` | Higherd product demo · Project-level workforce alignment · illustrative data | 09 | [Higherd · 9252:1168](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9252-1168) |
| `wi_scenario_baseline` | Higherd product demo · Workforce scenario baseline · illustrative data | 09 | [Higherd · 9440:15029](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9440-15029) |
| `wi_scenario_comparison` | Higherd product demo · Workforce scenario comparison · illustrative data | 09, 24 | [Higherd · 9440:15918](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9440-15918) |
| `wi_scenario_handoff` | Higherd product demo · Saved workforce scenario and decision handoff · illustrative data | 09, 24 | [Higherd · 9440:16339](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9440-16339) |
| `wi_workforce_measures` | Higherd product demo · Workforce measures and decision register · illustrative data | 05, 09 | [Higherd · 9252:802](https://www.figma.com/design/dah6UGzLUFAuWsfg4cIcfQ/Higherd?node-id=9252-802) |
| `workflow` | Review steps, owners and handoffs | 10, 12 | [Marketing_Higherd · 1000:1117](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1000-1117) |
| `wtasks` | Assigned tasks and work status | 10, 12 | [Marketing_Higherd · 1000:1695](https://www.figma.com/design/AcwV9esYjKbAfhZFI8Omjl/Marketing_Higherd?node-id=1000-1695) |

### Shared source: report and projection viewport

`uc6report` and `uc6projection` both come from Higherd frame `9338:2468`. The existing projection file is a lossless SVG viewport of `uc6report.jpg`, exposing the six Ways of Working projection cards and the normalized-demo explanation. It is not a second independent Figma frame. Preserve both supplied views and their scenario labels, but treat the viewport and full report as one underlying source for the image-reuse rule.

The final placement correction uses the full report on page 16 and its existing projection viewport on page 21. Page 21’s main evidence view uses the UC06 shortlist. The report and viewport therefore consume two uses of one underlying source per language.

## Assets without a recorded Figma frame

The other 60 used asset IDs are project photographs/concepts, existing illustrative people scenes, models or measurement templates with photo, Library, SharePoint or brief provenance. No Figma link has been invented for them. Use the asset handover manifest for their source, packaged filename, truth label and placements.

`cable`, `canopy`, `cassella_crossing`, `converter`, `converter_construction`, `converter_foundations`, `converter_site_context`, `darmstadt_bridge`, `funkturm`, `gateway_airport_aerial`, `gateway_canopy_photo_close`, `gateway_canopy_photo_mid`, `gateway_canopy_photo_wide`, `gateway_cutaway`, `gateway_district_aerial`, `gateway_station_photo`, `gateway_tunnel_section`, `governance`, `handover`, `hbf`, `hbf_whole`, `logistics_achim`, `logistics_gera`, `measure_comparison`, `measure_followup`, `measure_quality`, `measure_release`, `measure_scenarios`, `measure_work`, `people_digital_site_engineer`, `people_infrastructure_decision_team`, `people_site_four_person_review`, `people_site_leadership`, `people_site_plan_detail`, `people_site_plan_review`, `people_substation_day_review`, `people_substation_phone_tablet`, `people_substation_sunset_review`, `people_turbine_maintenance`, `photo_funkturm`, `photo_gateway`, `photo_hbf`, `photo_plant`, `photo_unterweser`, `plant`, `portal`, `portal_cut`, `portal_wide`, `rail`, `rail_hamburg_hannover`, `rail_viaduct_context`, `riederwald`, `s21`, `s21_perspective`, `s21_section`, `service_bim_review`, `service_rail_team`, `service_team_planning`, `switchgear_gallery`, `transformer_detail`.

## Implementation use

- Preserve the original native product views and the supplied DE/EN model variants. Do not redraw UI values or replace an illustrative scenario with a measured-result claim.
- Preserve source-photo credits and the distinction between historical project context, conceptual representation, AI-created people illustration and a product demo.
- Use the R4 placement manifest to connect each asset to its page and role. A Figma source link does not establish that a context photograph and a product demo show the same real client project.
- The link collection does not grant Figma access or change sharing permissions. No new export, Figma edit, upload or publication was performed for this guide.

## Register coverage

- 89 CSV reference rows: 2 Figma source-file entry points, 3 original-architecture web references, 2 R4 package-review paths, 46 website copy frames and 36 used-media frame mappings.
- 82 distinct recorded Figma URLs across two source files. Repeated URLs remain where they serve different documented assets or entry points.
- Asset scope comes from `full-website/revision4/image-usage-audit.json`, checked at `2026-12-01T20:39:29.283119+00:00`.
- CSV companion: `Higherd_Figma_Links_EN.csv`.
