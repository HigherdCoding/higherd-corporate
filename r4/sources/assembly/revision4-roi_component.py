"""Scoped, accessible Higherd ROI model for Revision 4.

Usage:
    from roi_component import CSS, SCRIPT, render_roi_panel
    section.append(render_roi_panel("DE"))
    # Add CSS to the document head and SCRIPT once near the end of body.
    # Compact variants link to canonical page 24 rather than duplicate the model.

All monetary inputs and outputs are in EUR millions. The two presets are
illustrative source scenarios, not measured customer results.
"""
from __future__ import annotations

import json
from lxml import etree, html

SOURCE_ANNUAL = "libfile_d0632ac664f08191b594431f18881a32"
SOURCE_PROGRAMME = "libfile_62896bf44fa08191834c18351e1b0da8"
MODEL_HREF = "workforce-matching-performance.html#roi-model"

TEXT = {
    "DE": {
        "eyebrow": "WIRKUNG VOR DER ENTSCHEIDUNG PRÜFEN",
        "title": "Was braucht es für mehr als 800% ROI?",
        "intro": "Verbinden Sie Ihre Personalentscheidung mit Nutzen und vollständigen Kosten. Ändern Sie die Annahmen und vergleichen Sie den Business Case.",
        "caption": "Modellierter Business Case; keine gemessenen Kundenergebnisse.",
        "presetsLabel": "Zeitraum und Umfang der Modellrechnung",
        "annualButton": "Jahresmodell",
        "programmeButton": "Transformation · 3 Jahre",
        "annualPeriod": "Jahresmodell · softwarebezogene Käuferkosten und zurechenbarer Nutzen im selben Jahr.",
        "programmePeriod": "Transformationsmodell · vollständige Programmkosten und kumulierter Nutzen über 3 Jahre, ohne Abzinsung.",
        "annualCost": "Jährliche Gesamtkosten",
        "annualBenefit": "Zurechenbarer Jahresnutzen",
        "programmeCost": "Gesamte Transformationskosten",
        "programmeBenefit": "Zurechenbarer Nutzen über 3 Jahre",
        "units": "Mio. €",
        "costHelp": "Alle Kosten im gewählten Umfang und Zeitraum einbeziehen.",
        "benefitHelp": "Bruttonutzen vor Abzug der eingegebenen Kosten.",
        "roiLabel": "Netto-ROI",
        "netLabel": "Nettonutzen",
        "ratioLabel": "Nutzen / Kosten",
        "threshold": "Für mehr als 800% Netto-ROI braucht dieses Szenario mehr als {amount} Mio. € zurechenbaren Nutzen.",
        "formula": "Netto-ROI = (zurechenbarer Nutzen − Gesamtkosten) ÷ Gesamtkosten × 100.",
        "reset": "Annahmen zurücksetzen",
        "resetTitle": "Die Ausgangswerte des gewählten Modells wiederherstellen",
        "error": "Geben Sie Kosten größer als 0 und einen Nutzen ab 0 ein. Beide Werte müssen endliche Zahlen sein.",
        "feedbackTitle": "Das Ergebnis schließt den Kreis.",
        "feedback": "Entscheidung umsetzen → Wirkung messen → Annahmen aktualisieren. Vergleichen Sie die tatsächlichen Ergebnisse mit diesem Modell, bevor Sie die nächste Entscheidung treffen.",
        "source": "Quellen: Higherd, SHRM Commercial Evidence, 2. Nov. 2026, S. 4 (Jahresmodell); Higherd Market Research, 1. Nov. 2026, S. 6 (3-Jahres-Modell).",
        "compactTitle": "800% Netto-ROI als prüfbares Modellziel",
        "compactBody": "Bei 1,2 Mio. € jährlichen Gesamtkosten liegt die Schwelle bei 10,8 Mio. € zurechenbarem Nutzen. Prüfen Sie Ihre eigenen Annahmen.",
        "compactLink": "Eigenen Business Case prüfen",
        "locale": "de-DE",
    },
    "EN": {
        "eyebrow": "TEST THE IMPACT BEFORE THE DECISION",
        "title": "What would it take to exceed 800% ROI?",
        "intro": "Connect the workforce decision to benefits and full costs. Change the assumptions and compare the business case.",
        "caption": "Modelled business case; not measured customer results.",
        "presetsLabel": "Model period and scope",
        "annualButton": "Annual model",
        "programmeButton": "Transformation · 3 years",
        "annualPeriod": "Annual model · software-related buyer costs and attributable benefits within the same year.",
        "programmePeriod": "Transformation model · full programme costs and cumulative benefits over 3 years, without discounting.",
        "annualCost": "Total annual costs",
        "annualBenefit": "Attributable annual benefit",
        "programmeCost": "Total transformation costs",
        "programmeBenefit": "Attributable benefit over 3 years",
        "units": "€M",
        "costHelp": "Include all costs within the selected scope and period.",
        "benefitHelp": "Gross benefit before deducting the entered costs.",
        "roiLabel": "Net ROI",
        "netLabel": "Net benefit",
        "ratioLabel": "Benefit / cost",
        "threshold": "To exceed 800% net ROI, this scenario needs more than {amount}M in attributable benefits.",
        "formula": "Net ROI = (attributable benefit − total cost) ÷ total cost × 100.",
        "reset": "Reset assumptions",
        "resetTitle": "Restore the starting inputs for the selected model",
        "error": "Enter costs above 0 and benefits of 0 or more. Both values must be finite numbers.",
        "feedbackTitle": "The outcome completes the loop.",
        "feedback": "Implement the decision → measure the impact → update the assumptions. Compare the observed results with this model before making the next decision.",
        "source": "Sources: Higherd, SHRM Commercial Evidence, 2 Nov 2026, p. 4 (annual model); Higherd Market Research, 1 Nov 2026, p. 6 (3-year model).",
        "compactTitle": "800% net ROI as a testable model target",
        "compactBody": "With €1.2M in total annual costs, the threshold is €10.8M in attributable benefits. Test your own assumptions.",
        "compactLink": "Test your business case",
        "locale": "en-GB",
    },
}


def _el(tag: str, text: str | None = None, **attrs: str) -> html.HtmlElement:
    node = html.Element(tag)
    for name, value in attrs.items():
        node.set(name.replace("_", "-"), value)
    if text is not None:
        node.text = text
    return node


def _append(parent: etree._Element, tag: str, text: str | None = None,
            **attrs: str) -> html.HtmlElement:
    node = _el(tag, text, **attrs)
    parent.append(node)
    return node


def render_roi_panel(lang: str, compact: bool = False) -> html.HtmlElement:
    """Return one detached HTML element; append into an existing section.

    Full panel: only page 24, within its existing section 5.
    Compact panel: a real local link to that full panel; no duplicate inputs.
    """
    language = lang.upper().split("-")[0]
    if language not in TEXT:
        raise ValueError("ROI panel language must be DE or EN")
    t = TEXT[language]
    root = _el(
        "aside" if compact else "div",
        **{
            "class": "higherd-roi higherd-roi--compact" if compact else "higherd-roi",
            "lang": language.lower(),
            "data-roi-source-annual-id": SOURCE_ANNUAL,
            "data-roi-source-annual-page": "4",
            "data-roi-source-programme-id": SOURCE_PROGRAMME,
            "data-roi-source-programme-page": "6",
            "data-roi-evidence-class": "modelled-scenario",
        },
    )
    if compact:
        root.set("data-roi-summary", "true")
        _append(root, "p", t["compactTitle"], **{"class": "higherd-roi__compact-title"})
        _append(root, "p", t["compactBody"], **{"class": "higherd-roi__compact-body"})
        _append(root, "a", t["compactLink"] + " →", href=MODEL_HREF,
                **{"class": "higherd-roi__link", "data-page-id": "24"})
        _append(root, "small", t["caption"], **{"class": "higherd-roi__caption"})
        return root

    root.set("id", "roi-model")
    root.set("data-roi-model", "true")
    root.set("data-roi-lang", language)
    root.set("data-roi-period", "1-year")
    root.set("data-roi-text", json.dumps(t, ensure_ascii=False))
    root.set("role", "region")
    root.set("aria-labelledby", "roi-model-title")

    header = _append(root, "div", **{"class": "higherd-roi__header"})
    _append(header, "p", t["eyebrow"], **{"class": "higherd-roi__eyebrow"})
    _append(header, "h3", t["title"], id="roi-model-title")
    _append(header, "p", t["intro"], **{"class": "higherd-roi__intro"})
    _append(header, "p", t["caption"], **{"class": "higherd-roi__caption"})

    controls = _append(root, "div", role="group",
                       **{"class": "higherd-roi__presets", "aria-label": t["presetsLabel"]})
    for key, label in (("annual", "annualButton"), ("programme", "programmeButton")):
        _append(controls, "button", t[label], type="button",
                **{"data-roi-preset": key, "aria-pressed": "true" if key == "annual" else "false"})
    _append(root, "p", t["annualPeriod"], id="roi-model-period",
            **{"class": "higherd-roi__period", "data-roi-period": ""})

    form = _append(root, "form", novalidate="novalidate",
                   **{"class": "higherd-roi__form", "aria-describedby": "roi-model-period"})
    fields = _append(form, "div", **{"class": "higherd-roi__fields"})
    for key, value in (("cost", "1.2"), ("benefit", "10.8")):
        field = _append(fields, "div", **{"class": "higherd-roi__field"})
        label = _append(field, "label", **{"for": "roi-model-" + key})
        _append(label, "span", t["annualCost" if key == "cost" else "annualBenefit"],
                **{"data-roi-label": key})
        _append(label, "span", t["units"], **{"class": "higherd-roi__unit"})
        _append(field, "input", id="roi-model-" + key, name=key, type="number",
                min="0", step="any", value=value, inputmode="decimal", required="required",
                **{"data-roi-field": key, "aria-describedby": "roi-model-" + key + "-help"})
        _append(field, "small", t[key + "Help"], id="roi-model-" + key + "-help",
                **{"class": "higherd-roi__help"})

    error = _append(form, "p", "", id="roi-model-error",
                    **{"class": "higherd-roi__error", "data-roi-error": "", "role": "alert", "hidden": "hidden"})
    outputs = _append(form, "div", **{"class": "higherd-roi__outputs", "aria-live": "polite", "aria-atomic": "true"})
    values = {"roi": "800%", "net": "9,6 Mio. €" if language == "DE" else "€9.6M",
              "ratio": "9,0×" if language == "DE" else "9.0×"}
    for key, label in (("roi", "roiLabel"), ("net", "netLabel"), ("ratio", "ratioLabel")):
        cell = _append(outputs, "div",
                       **{"class": "higherd-roi__result" + (" higherd-roi__result--primary" if key == "roi" else "")})
        _append(cell, "span", t[label], **{"class": "higherd-roi__result-label"})
        _append(cell, "output", values[key], **{
            "for": "roi-model-cost roi-model-benefit", "data-roi-output": key,
            "aria-label": t[label],
        })
    amount = "10,8" if language == "DE" else "€10.8"
    _append(form, "p", t["threshold"].replace("{amount}", amount),
            **{"class": "higherd-roi__threshold", "data-roi-threshold": ""})
    _append(form, "p", t["formula"], **{"class": "higherd-roi__formula"})
    _append(form, "button", t["reset"], type="button", title=t["resetTitle"],
            **{"class": "higherd-roi__reset", "data-roi-reset": ""})

    footer = _append(root, "div", **{"class": "higherd-roi__feedback"})
    _append(footer, "strong", t["feedbackTitle"])
    _append(footer, "p", t["feedback"])
    _append(root, "p", t["source"], **{"class": "higherd-roi__source"})
    return root


CSS = r"""
/* Scoped to the ROI component; original Higherd indigo, slate, white and cream. */
.higherd-roi{
  --roi-primary:#4f46e5;--roi-ink:#0f172a;--roi-muted:#475569;
  --roi-line:#e2e8f0;--roi-cream:#fff8ee;
  box-sizing:border-box;width:100%;margin:1.75rem 0 0;padding:clamp(1.25rem,3vw,2.25rem);
  border:1px solid var(--roi-line);border-radius:1.25rem;background:#fff;color:var(--roi-ink);
  text-align:left;scroll-margin-top:6rem;line-height:1.55;
}
.higherd-roi *{box-sizing:border-box}
.higherd-roi p{margin:0}
.higherd-roi .higherd-roi__eyebrow{
  margin:0 0 .55rem;color:var(--roi-primary);font-size:.72rem;
  font-weight:700;letter-spacing:.1em;
}
.higherd-roi h3{margin:0;font-size:clamp(1.4rem,2.5vw,2rem);line-height:1.2;font-weight:700;color:var(--roi-ink)}
.higherd-roi .higherd-roi__intro{max-width:62rem;margin:.75rem 0 0;color:var(--roi-muted)}
.higherd-roi .higherd-roi__caption{display:block;margin:.55rem 0 0;font-size:.78rem;color:#64748b}
.higherd-roi .higherd-roi__presets{display:flex;flex-wrap:wrap;gap:.5rem;margin:1.3rem 0 .7rem}
.higherd-roi button{font:inherit;cursor:pointer;line-height:1.3}
.higherd-roi .higherd-roi__presets button{
  padding:.65rem .85rem;border:1px solid var(--roi-line);border-radius:.65rem;
  background:#fff;color:var(--roi-muted);font-size:.85rem;font-weight:600;
}
.higherd-roi .higherd-roi__presets button[aria-pressed="true"]{
  border-color:var(--roi-primary);background:var(--roi-primary);color:#fff
}
.higherd-roi button:focus-visible,.higherd-roi input:focus-visible,.higherd-roi a:focus-visible{
  outline:3px solid var(--roi-primary);outline-offset:3px
}
.higherd-roi .higherd-roi__period{font-size:.84rem;color:var(--roi-muted);min-height:2.6em}
.higherd-roi .higherd-roi__form{margin-top:1.15rem}
.higherd-roi .higherd-roi__fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
.higherd-roi label{display:flex;flex-wrap:wrap;align-items:baseline;gap:.35rem .65rem;margin-bottom:.45rem;font-size:.9rem;font-weight:600}
.higherd-roi .higherd-roi__unit{color:#64748b;font-size:.8rem;font-weight:400}
.higherd-roi input{
  display:block;width:100%;padding:.85rem .9rem;border:1px solid #cbd5e1;border-radius:.65rem;
  background:#fff;color:var(--roi-ink);font:inherit;font-size:1.35rem;font-weight:600;line-height:1.3;
}
.higherd-roi input[aria-invalid="true"]{border:2px solid #b45309;background:var(--roi-cream)}
.higherd-roi .higherd-roi__help{display:block;margin-top:.4rem;font-size:.75rem;line-height:1.4;color:#64748b}
.higherd-roi .higherd-roi__error{margin:.8rem 0 0;padding:.65rem .8rem;background:var(--roi-cream);border-left:3px solid #b45309;color:#92400e;font-size:.85rem}
.higherd-roi [hidden]{display:none!important}
.higherd-roi .higherd-roi__outputs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.8rem;margin:1.2rem 0 .85rem}
.higherd-roi .higherd-roi__result{padding:1rem;border:1px solid var(--roi-line);border-radius:.75rem;background:#f8fafc;min-width:0}
.higherd-roi .higherd-roi__result--primary{background:var(--roi-cream);border-color:#eadfce}
.higherd-roi .higherd-roi__result-label{display:block;color:var(--roi-muted);font-size:.78rem;line-height:1.35}
.higherd-roi output{display:block;margin-top:.3rem;color:var(--roi-ink);font-size:clamp(1.25rem,2.5vw,1.8rem);font-weight:700;line-height:1.25;overflow-wrap:anywhere}
.higherd-roi .higherd-roi__result--primary output{color:var(--roi-primary)}
.higherd-roi .higherd-roi__threshold{color:var(--roi-ink);font-size:.88rem}
.higherd-roi .higherd-roi__formula{margin:.45rem 0 0;color:#64748b;font-size:.75rem}
.higherd-roi .higherd-roi__reset{margin:1rem 0 0;padding:.6rem .8rem;border:1px solid #cbd5e1;border-radius:.6rem;background:#fff;color:var(--roi-muted);font-size:.8rem}
.higherd-roi .higherd-roi__reset:hover{background:#f8fafc;border-color:var(--roi-primary)}
.higherd-roi .higherd-roi__feedback{margin-top:1.25rem;padding-top:1rem;border-top:1px solid var(--roi-line)}
.higherd-roi .higherd-roi__feedback strong{font-size:.9rem;color:var(--roi-ink)}
.higherd-roi .higherd-roi__feedback p{margin-top:.25rem;font-size:.85rem;color:var(--roi-muted)}
.higherd-roi .higherd-roi__source{margin-top:1rem;font-size:.68rem;line-height:1.45;color:#64748b}
.higherd-roi--compact{padding:1.2rem 1.4rem;background:var(--roi-cream);border-color:#eadfce}
.higherd-roi .higherd-roi__compact-title{font-size:1rem;font-weight:700;color:var(--roi-ink)}
.higherd-roi .higherd-roi__compact-body{margin:.45rem 0 .6rem;color:var(--roi-muted);font-size:.88rem}
.higherd-roi .higherd-roi__link{display:inline-block;color:var(--roi-primary);font-size:.9rem;font-weight:600;text-decoration:none}
.higherd-roi .higherd-roi__link:hover{text-decoration:underline}
@media(max-width:600px){
  .higherd-roi{padding:1.1rem;border-radius:1rem}
  .higherd-roi .higherd-roi__fields{grid-template-columns:1fr}
  .higherd-roi .higherd-roi__outputs{grid-template-columns:1fr 1fr;gap:.65rem}
  .higherd-roi .higherd-roi__result--primary{grid-column:1/-1}
  .higherd-roi .higherd-roi__period{min-height:0}
}
@media print{
  .higherd-roi{margin-top:1rem;padding:1.1rem;border:1px solid #cbd5e1;box-shadow:none;break-inside:avoid}
  .higherd-roi .higherd-roi__presets{display:flex!important}
  .higherd-roi .higherd-roi__reset{display:inline-block!important}
  .higherd-roi .higherd-roi__period{min-height:0;margin-top:.8rem}
  .higherd-roi input{appearance:textfield;-moz-appearance:textfield}
  .higherd-roi input::-webkit-inner-spin-button,.higherd-roi input::-webkit-outer-spin-button{appearance:none;margin:0}
}
"""

SCRIPT = r"""
(function (root) {
  "use strict";
  function parseValue(value) {
    if (typeof value === "number") return value;
    if (typeof value !== "string" || value.trim() === "") return NaN;
    return Number(value);
  }
  function calculate(costValue, benefitValue) {
    var cost = parseValue(costValue), benefit = parseValue(benefitValue);
    if (!Number.isFinite(cost) || cost <= 0 ||
        !Number.isFinite(benefit) || benefit < 0) return null;
    var netBenefit = benefit - cost;
    var ratio = benefit / cost;
    var roi = (benefit - cost) / cost * 100;
    var threshold = 9 * cost;
    if (![netBenefit, ratio, roi, threshold].every(Number.isFinite)) return null;
    return {cost:cost, benefit:benefit, netBenefit:netBenefit,
            ratio:ratio, roi:roi, threshold:threshold};
  }
  function init(context) {
    if (typeof document === "undefined") return;
    (context || document).querySelectorAll("[data-roi-model]").forEach(function (panel) {
      if (panel.dataset.roiInitialized === "true") return;
      var t;
      try { t = JSON.parse(panel.dataset.roiText); } catch (error) { return; }
      panel.dataset.roiInitialized = "true";
      var form = panel.querySelector("form");
      var cost = panel.querySelector('[data-roi-field="cost"]');
      var benefit = panel.querySelector('[data-roi-field="benefit"]');
      var errorBox = panel.querySelector("[data-roi-error]");
      var threshold = panel.querySelector("[data-roi-threshold]");
      var presets = {
        annual: {cost:"1.2", benefit:"10.8"},
        programme: {cost:"20", benefit:"180"}
      };
      var selected = "annual";
      var number = new Intl.NumberFormat(t.locale, {maximumFractionDigits:2});
      var ratioNumber = new Intl.NumberFormat(t.locale, {minimumFractionDigits:1, maximumFractionDigits:2});
      var money = function (value) {
        return panel.dataset.roiLang === "DE"
          ? number.format(value) + " Mio. €" : "€" + number.format(value) + "M";
      };
      function render() {
        var result = calculate(cost.value, benefit.value);
        var costNumber = parseValue(cost.value), benefitNumber = parseValue(benefit.value);
        var costBad = !Number.isFinite(costNumber) || costNumber <= 0;
        var benefitBad = !Number.isFinite(benefitNumber) || benefitNumber < 0;
        if (!result && !costBad && !benefitBad) costBad = benefitBad = true;
        [[cost,costBad],[benefit,benefitBad]].forEach(function (pair) {
          pair[0].setAttribute("aria-invalid", pair[1] ? "true" : "false");
          pair[0].setAttribute("aria-describedby",
            pair[0].id + "-help" + (pair[1] ? " roi-model-error" : ""));
        });
        errorBox.hidden = !!result;
        errorBox.textContent = result ? "" : t.error;
        panel.querySelector('[data-roi-output="roi"]').textContent = result ? number.format(result.roi) + "%" : "—";
        panel.querySelector('[data-roi-output="net"]').textContent = result ? money(result.netBenefit) : "—";
        panel.querySelector('[data-roi-output="ratio"]').textContent = result ? ratioNumber.format(result.ratio) + "×" : "—";
        threshold.hidden = !result;
        if (result) {
          var amount = (panel.dataset.roiLang === "DE" ? "" : "€") + number.format(result.threshold);
          threshold.textContent = t.threshold.replace("{amount}", amount);
        }
      }
      function choose(key) {
        if (!presets[key]) return;
        selected = key;
        cost.value = presets[key].cost;
        benefit.value = presets[key].benefit;
        panel.querySelector("[data-roi-period]").textContent = t[key + "Period"];
        panel.querySelector('[data-roi-label="cost"]').textContent = t[key + "Cost"];
        panel.querySelector('[data-roi-label="benefit"]').textContent = t[key + "Benefit"];
        panel.dataset.roiPeriod = key === "annual" ? "1-year" : "3-years";
        panel.querySelectorAll("[data-roi-preset]").forEach(function (button) {
          button.setAttribute("aria-pressed", button.dataset.roiPreset === key ? "true" : "false");
        });
        render();
      }
      form.addEventListener("submit", function (event) { event.preventDefault(); render(); });
      [cost, benefit].forEach(function (input) { input.addEventListener("input", render); });
      panel.querySelectorAll("[data-roi-preset]").forEach(function (button) {
        button.addEventListener("click", function () { choose(button.dataset.roiPreset); });
      });
      panel.querySelector("[data-roi-reset]").addEventListener("click", function () { choose(selected); });
      choose("annual");
    });
  }
  root.HigherdROI = {calculate:calculate, init:init};
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", function () { init(document); });
    } else { init(document); }
  }
})(typeof window !== "undefined" ? window : globalThis);
"""

