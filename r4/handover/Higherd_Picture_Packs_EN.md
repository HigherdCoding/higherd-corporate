# Higherd R4 — picture-pack handover

The three archives contain **96 used asset IDs and 104 distinct unchanged image files**. The eight additional files are the separate German and English versions of eight precise models/templates. All **39 project assets** are included. The placement CSV contains **284 rows: 142 in each language**, including eight homepage tab states in each edition.

| Archive | Image files | Size (MB) |
|---|---:|---:|
| `Higherd_R4_Project_Concepts.zip` | 26 | 80.74 |
| `Higherd_R4_Project_and_People_Photos.zip` | 26 | 41.94 |
| `Higherd_R4_Product_Platform_and_Models.zip` | 52 | 7.14 |

## How to use this archive

Extract this archive into the same parent folder as the R4 website code archive and the other picture archives. Keep the existing paths. All packages merge into `Higherd_Website_DE_EN/`; images are at `assets/<original-hash>.<extension>`, matching the HTML exactly. The code package supplies the page files and other supporting assets.

The CSV index supplies a readable asset ID and display filename for every hashed file. The display filename is an index name, not a second binary copy. Each original file is packaged once. Distinct perspectives and source/section representations remain separate files. The placement CSV includes every authored image use in both languages, including all eight homepage tab states; a visible active tab image is not counted twice.

## Implementation rules

Preserve original proportions, image values, source credits and truth labels. Keep native product views complete; do not recolour, regenerate, stretch or remove scenario disclaimers. Landscape project images use landscape frames. Place the supplied purpose caption directly beside or below its image. Preserve the named case or the explicitly separate related-application context.

Use a picture or underlying source family at most twice in each language. A crop is part of its original source family. `uc6projection` is an existing viewport of `uc6report`; it is not a new independent screenshot. The original source frames and all existing viewport bytes are preserved in this handover.

Project concepts and AI-created people scenes are illustrative. Historical project photos are context, not proof of Higherd delivery. Product values are demo/scenario values unless separately verified. Blank measurement templates are not results. Whole/section or photo/concept pairs are representations, not before-and-after evidence. The index retains the supplied source and reuse notes.

Figma links identify existing source designs. Revision 4 website edits are in the delivered HTML, captions and manifests; they have not been written back to those Figma files.

## Full indexes

- `Higherd_Asset_Index_EN.csv`: 104 file variants, named asset identifiers, original filenames, provenance, truth classification and exact packaged paths.
- `Higherd_Media_Placements_DE_EN.csv`: 284 page/role/locale placements with the current visible captions, case tags, alt text and source links.
- `Higherd_Content_Asset_Paths.txt`: the 104 exact content-asset paths, allowing the separate code package to omit these binaries while retaining its fonts, CSS, scripts and brand assets.
- `Higherd_Figma_Links_EN.md` and `.csv`: source design links; these do not imply that R4 was written back to Figma.

## Verification

Every packaged image was compared with both its original registered source and the actual R4 HTML asset by SHA256. Every ZIP was reopened and its image hashes checked. Each archive is below 95,000,000 bytes. Images are not re-encoded or edited. Source-family use was checked after treating the existing UC06 projection viewport as part of the full report.
