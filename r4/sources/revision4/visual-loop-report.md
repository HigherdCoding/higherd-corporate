# Revision 4 — connected visual stories

## Decision

Revision 3 distributed the available images across the site, but several pages changed project or scenario without explaining why. Revision 4 gives each page a named context and a visible decision: **work context → specific issue → responsible action → relevant product view → outcome or measurement → next decision**. The existing 27-page sitemap and case-page section architecture remain the basis of the work.

The exact placement and bilingual caption policy is in `visual-loop-proposal.json`. A `sequence` gallery develops one decision; a `related_applications` gallery explicitly identifies different projects using the same process. Different projects are never silently presented as one site.

## Principal connections

| Page or group | Visual connection |
|---|---|
| Homepage and Project Intelligence | Frankenschnellweg context, model, drawing review and next task share one project identity. |
| Project Management and workforce-planning case | Gateway Gardens context leads to the related team-capacity decision. Internal and external capacity are alternative options, not consecutive outcomes. |
| Digital Construction Management and automation | The glare-protection wall, component detail, drawing package, workflow and assigned task explain the same review process. |
| BIM & Plan Management and signature-plan case | Frankfurt Hbf Level B moves from project context to register, revision review and release. |
| Workforce Intelligence and talent matching | Enterprise goals, capability gaps, evidence, scenario comparison and human approval form a decision loop. UC06 protection-engineering views remain distinct from UC07 recruiting views. |
| Connected Systems | Charlottenburg photograph and concept explain shared asset identity. SuedLink, rail and Funkturm are explicitly labelled related applications. |
| Business Impact | Measurement and the separately sourced ROI model connect to the operational decision, follow-up and recalibration. |

## Framing

Landscape project images stay in landscape frames within the existing grid. Native product views remain complete on white. Captions sit directly beside or below their image; the artificial caption reserve and detached black caption plate should be removed. A short purpose sentence and a shared case tag connect each context image with its product view.

## Source honesty

- Existing people scenes are AI-created illustrations, not verified photographs of named Higherd employees or a client team.
- Project photographs provide historical context; they do not prove that Higherd caused a completed construction outcome.
- Native UI exports retain their original scenario values and simulated-data status. A screenshot from another example is labelled as a workflow illustration, never a deployment claim.
- Whole/section and photograph/concept pairs are different representations of a scene. They are not before-and-after evidence.
- An ROI claim must retain its source assumptions, period, denominator and measured or modelled status. The picture beside it is not itself proof of the financial result.

## Quantitative checks and audit status

The authored proposal contains **142 placements per language, 96 asset IDs, 88 underlying families and all 39 existing project assets**. No family exceeds two uses. Active homepage images count through their tab states only.

Three purposeful same-page pairs consume the full two-use allowance: S21 perspective/section on page 10, Frankfurt Hbf whole/section on page 11, and Charlottenburg photograph/concept on page 13. `plant` and `photo_plant` now share the `charlottenburg_plant` family.

`audit_media.py` independently reads the delivered HTML, hashes source files, checks family reuse and project coverage, and permits these exact documented pairs. It also checks that the previously removed decorative pink/violet elements remain absent. Its proposal input supplies pair policy and family overrides, not usage counts. **The delivered-site audit has not been run at this handoff; it must run after the build completes.** Visual framing, visible labels, caption proximity and financial claims still require the separate page and content review.


## Delivered verification

The delivered DE/EN HTML passes the media and journey audits: 54 pages, all 39 project assets, 142 semantic media placements per language, 96 asset files and 88 underlying families. No family exceeds two uses. All original decorative pink/violet image effects are absent. Seven visitor routes close through a use case, impact and a relevant offer. Runtime checks pass 30 cases and 526 assertions, including both ROI presets, mobile inputs, all eight home tabs and preserved contact context.

## Handover source-family correction; 1 December 2026

The existing `uc6projection` viewport and `uc6report` share one underlying Figma source. Page21 now uses `uc06_shortlist` for the evidence panel; the complete report on page16 and projection on page21 total two uses per language. The related Our Work summary follows the updated bridge. The audit was rerun on all54HTMLpages and still passes with96assetIDs,88families and all39projectassets. Only these two page identities required new DE/EN renders; interactive logic was unchanged.
