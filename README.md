# kdp-bleed-preflight

Zero-dependency **Amazon KDP US Paperback** specification calculator and **read-only** PDF page-box preflight tool (Python CLI + static browser calculator).

- **Live calculator (zero login, zero uploads, zero cookies)**: https://lsustc.github.io/kdp-bleed-preflight/
- **Field guide (why 8.5x8.5" KDP PDFs throw 120 bleed/margin errors)**: https://gist.github.com/lsustc/b07835f3faa53a47fa5d67112c8592b4
- **License**: MIT
- **Scope**: Read-only spec calculation and PDF `MediaBox` / `CropBox` / `TrimBox` / `BleedBox` inspection for **US KDP Paperback** interiors and covers (does not cover Hardcover).

> Independent open-source tool, not affiliated with Amazon KDP. Always inspect final print files in Amazon's official KDP Print Previewer before publishing.

## Why this exists

Authors building paperbacks in Typst, LaTeX, Pandoc, Word, Canva, or Affinity repeatedly hit the same KDP geometry rejections:
- Adding 4-side bleed instead of KDP's **3-side interior bleed** (`+0.125"` outer width, `+0.25"` height, **`0"` on the inside spine**).
- Crossing a mirrored inside-gutter tier (`150 -> 151`, `300 -> 301`, `500 -> 501`, `700 -> 701` pages) without updating inner margins.
- Hitting lower KDP page caps on oversized/A4 trims (`8.5"x8.5"` and `8.5"x11"` cap at 590 white/premium pages; `8.27"x11.69"` A4 does not allow Standard Color).
- Leaving a few pages at the wrong box size or orientation inside a merged PDF.

## Features

- **Zero dependencies**: Python 3.9+ standard library only (`zlib`, `re`, `argparse`, `json`).
- **All 16 US KDP Paperback trim sizes** (`5"x8"` through `8.5"x11"` and `8.27"x11.69"` A4).
- **5-tier mirrored inside gutters** (`0.375"` / `0.5"` / `0.625"` / `0.75"` / `0.875"`) and outer/top/bottom safe margins (`0.25"` no-bleed, `0.375"` with bleed).
- **4 paper types & cover spine math**: White (`0.002252"`), Cream (`0.0025"`), Standard Color (`0.002252"`), Premium Color (`0.002347"`), full-wrap inches/mm/300 DPI pixels, 79-page spine text threshold (`0.0625"` safe margin each side), and back-cover ISBN barcode exclusion zone (`2.0" x 1.2"` at `0.25"` offset).
- **Read-only PDF page-box preflight**: Parses `/MediaBox`, `/CropBox`, `/TrimBox`, `/BleedBox`, inherited `/Pages` boxes, `/Rotate`, and `FlateDecode` `/ObjStm` compressed streams, reporting exact failing page numbers and returning exit code `1` on violations for CI/Makefile checks.
- **Typesetting snippets**: Output ready-to-paste `--format typst`, `--format latex`, or `--format json`.

## Quick Start (CLI)

No installation required—clone or download and run directly with Python 3.9+:

```bash
# 1. Calculate specs for an 8.5" x 8.5" 120-page white-paper paperback with 3-side bleed
python kdp_preflight.py spec --trim 8.5x8.5 --pages 120 --paper white --bleed

# 2. Generate a Typst or LaTeX geometry snippet
python kdp_preflight.py spec --trim 6x9 --pages 240 --paper cream --format typst
python kdp_preflight.py spec --trim 6x9 --pages 240 --paper cream --format latex

# 3. Run read-only page-box preflight on a local interior PDF (returns exit code 1 on errors)
python kdp_preflight.py check manuscript.pdf --trim 8.5x8.5 --paper white --bleed
python kdp_preflight.py check manuscript.pdf --trim 8.5x8.5 --bleed --json

# 4. List all 16 official trim sizes and trim-specific page limits
python kdp_preflight.py list-trims
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Need to repair a rejected interior PDF?

This repository is strictly **read-only** and intentionally does not rewrite PDFs. If your interior PDF fails bleed, gutter, or Live Element Margin checks and you do not want to re-layout in your source editor, [TrimGuard KDP](https://trimguard.deepfundai.com/?sample=bleed&utm_source=github) runs locally in the browser (zero uploads, zero cookies) using lossless PDF Form XObject transforms—with free full-book preflight and free 5-page fixed PDF export before paying, plus a separate free 300 DPI cover spine reference PNG template (a visual guide only, not a cover PDF editor).
