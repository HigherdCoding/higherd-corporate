# www.higherd.de

German at the root, English under `/en/`. GitHub Pages serves `docs/`.

Revision 4 (1 December 2026) comes from the R4 handover in `r4/`
(pages, sitemap, handover CSVs and source records). Rebuild with:

    python build.py

A new handover bundle (the extracted `Higherd_Website_DE_EN` folder with all
four ZIPs merged) is imported with `python build.py --import <folder>`; this
also converts its images to WebP in `docs/assets/`.

The contact form sends enquiries to the Power Automate lead flow in `site.json`
(`leadFlow`); the script is `r4/lead-form.js`.

Privacy and Terms are published only once their approved text is placed in
`r4/legal/privacy.de.html`, `privacy.en.html`, `terms.de.html`, `terms.en.html`.
`site.json` → `"index": true` turns on search indexing, sitemap.xml and robots.txt.
