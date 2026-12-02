# Recovered frontend image rules — Revision 3

## Decision

The original media system assigns each visual a specific purpose. It calls for documentary project context, relevant product views, clear models of responsibility and handover, and verified proof. It does not call for repeating a few people photographs throughout the website. The latest user instruction narrows reuse to one preferred placement and at most two per language, prioritizes project imagery in Project Management and Project Intelligence, and assigns people imagery to Workforce Management.

The source instruction on color is explicit: **“Use Higherd purple/orange only as UI/brand accents. Project photography stays natural; avoid purple overlays that make real work look synthetic.”** The user's objection to pink decorative areas therefore agrees with the underlying image philosophy.

## Source priority

| Priority | Source | Contribution and limits |
|---|---|---|
| 1 | Latest user instruction and attached screenshot | Maximum two uses when necessary; all relevant project images especially in PM/PI; technical-work people in WM; remove unwanted pink decoration. Earlier user instruction places relevant platform views mainly in WI and renames the product Higherd AI. |
| 2 | `architecture-sources/Higherd_Media_Frontend_Implementation_Handout_v2_MediaDatabase.docx` | Mandatory taxonomy, provenance, truth labels, asset/placement separation, contextual alt/crop, no Sara. Fully read. |
| 2 | `figma-source-docs/Higherd_Website_Placement_and_Copy.pdf` | Exact project and native UC04 screenshot references, including relationship/caption constraints. |
| 3 | `architecture-sources/Higherd_Website_Asset_Placement_Guide_EN.pdf`, 12 October 2026 | All 14 pages read. Canonical routes, sections, media IDs and placement. Explicitly states that a brief does not prove availability or approval. |
| 4 | `full-website/revision3/frontend-rules-sources/Higherd_Image_Video_Architecture(3).docx` | Full source recovered and read; media purpose, natural color rule, project reality → control → proof. Library file `libfile_50dee42fc4688191a89e34f99694a9ab`. |
| 5 | `architecture-sources/Higherd_Website_Frontend_Content_Book(2).docx` | Relevant conventions, media/product sections and QA. |
| 6 | `full-website/work/Higherd_Website_Picture_Architecture_Reference.txt` and `01_Website_Copy_Assets.txt` | Original environment briefs and atmosphere guidance. Legacy Sara guidance and older naming are superseded. |

**Taxonomy correction:** the older Image & Video Architecture uses C for UI and D for KPI. The mandatory newer handout uses **C = KPI proof, D = product UI**. The JSON normalizes to the newer handout and keeps this incompatibility explicit.

## Stream mapping

| Stream | Main imagery | Supporting visual |
|---|---|---|
| Project Management | Distinct real project/context masters, including BIM sections and the relevant rail, station, grid, industrial or transport environments | Correct plan/approval/field-control UI; ownership and handover model when needed |
| Project Intelligence | Project imagery first, tied to the operational problem | Native workflow, integration and decision views; system/process models |
| Workforce Management | Different people doing technical work: inspection, plans, coordination, technical leadership, distributed delivery | Role/resource/capacity models and actual service outputs |
| Workforce Intelligence | Relevant original Higherd platform views, especially workforce/company-goal decisions | Skills, role, capacity and matching models; relevant shortlist result |

A governance diagram is a proper visual for Decision Workflow. A system/interface model is a proper visual for Connected Systems. Contact and legal pages do not need decorative photographs. This preserves the original media logic while reducing forced repetition.

## Existing people imagery recovered

Twenty-seven existing files were downloaded and visually reviewed. **Nine are recommended distinct operational motifs and one is optional.** Every candidate is marked `model_generated: true` in its Library metadata. They are illustrative scenes, not documentary employee or client photographs. The inventory includes suitable German/English alt text and labels, original Library IDs, paths, SHA256 hashes, dimensions and motif families.

| Inventory ID | Scene | Suggested context |
|---|---|---|
| `people_site_plan_review` | Three people reviewing a drawing in an unfinished building | Digital Teams; onsite delivery |
| `people_substation_phone_tablet` | Worker coordinating by phone with a tablet at a substation site | Engineering Recruiting; onsite coordination |
| `people_site_leadership` | Technical lead discussing work in a site office | Workforce Management; leadership capacity |
| `people_site_plan_detail` | Two colleagues checking a plan at a desk | Workforce Management; technical fit |
| `people_site_four_person_review` | Four-person plan review | Strategic Workforce Planning; responsibilities |
| `people_substation_day_review` | Three engineers reviewing plans in a substation | Engineering Recruiting; technical competence |
| `people_substation_sunset_review` | Two engineers reviewing plans in the field | Workforce Management; field coordination |
| `people_turbine_maintenance` | Two technicians checking turbine equipment | Engineering Recruiting; specialist competence |
| `people_infrastructure_decision_team` | Four-person project decision meeting | Strategic Workforce Planning; team decisions |
| `people_digital_site_engineer` — optional | Solo engineer beside digital plans | Secondary technical-work context; less operational than the strongest scenes |

## Repetition and exclusions

The existing Revision 2 files `service_team_planning` and `service_team_review` are near-identical versions of the same orange-jacket laptop trio. The newly recovered digital-plans image repeats this family. They must not be treated as three different scenes.

The new orange-PPE BIM pair repeats the original A-03 pair/composition in yellow PPE. The new onsite video, remote review, dashboard and plan-review images share one trio and setting. Only the plain plan-review variant is preferred; other members are alternatives, not extra diversity.

The recovered stacked-hands image repeats old A-04's generic teamwork motif and conflicts with the original operational image philosophy. Social posters, purple/orange comic illustrations and dark mood images are excluded. The social posters were not cropped into fabricated clean masters. The dashboard inside a generated team photo is not a native product screen.

## Exact important IDs and contexts

- **A-03** is the original portrait BIM coordination context. **B-BIM1** is a separate landscape before/after plan-review brief. Do not equate them simply because both involve drawings.
- **E-DW1** describes prepare → review → decide → approve → record → escalate governance. **D-05** is the decision workflow; **D-DW1** is the open-decision overview. Their briefs do not establish that finished assets exist.
- **E-SYS1** is the system/interface model; **D-SYS1** is the integrated control view. **D-WF1/D-WF2** cover workflow configuration and active/overdue ownership/escalation.
- **E-REC1/E-REC2** connect the work package, responsibility, competence, phase and interface to experience and availability. **E-DT1/D-DT1** explain team roles, onboarding, interfaces, reporting and capacity.
- Native **UC04** reference file: `dah6UGzLUFAuWsfg4cIcfQ`; Index B register `9816:111464`; M04 maintenance access `9816:112529`; released issue `9816:113734`. Its environment is `01a_Higherd_Frankfurt_Hbf_BIM_Schnitt_Konzept.png`. The caption must preserve Vitena's freelance drawing-coordination relationship and the illustrative status of the A/B revision sequence.

## Files prepared

- `frontend-image-rules.json`: source hierarchy, current overrides, normalized media system, business-stream roles, original briefs, exact IDs and validation checklist.
- `people-image-inventory.json`: complete candidate inventory with visual review, sources, alt/captions, image-family deduplication and recommendations.
- `people-recommended-contact.jpg`: compact inspection sheet of the nine recommended scenes and one optional scene.

No images were generated, no page builder or placement mapping was changed, and no publication was performed by this recovery task.
