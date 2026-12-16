# Qocho Old Uyghur Regular (`v1.002`)

![Qocho Old Uyghur Regular Specimen](photo_2026-11-20_13-05-15.jpg)

**Qocho Old Uyghur Regular** is an OpenType typeface for the [Old Uyghur script](https://en.wikipedia.org/wiki/Old_Uyghur_script) covering the Unicode [Old Uyghur block (`U+10F70–U+10FAF`)](https://www.unicode.org/Public/17.0.0/charts/PDF/U10F70.pdf) and Manichaean punctuation (`U+10AF2`, Double Dot Within Dot).

The typeface is a glyph-by-glyph geometric reconstruction synthesized from two reference sources—**Noto Serif Old Uyghur** (`95 u` baseline ribbon, scaled by `17/19 ≈ 0.8947`) and **Uigurica Regular** (`75 u` baseline ribbon, scaled by `17/15 ≈ 1.1333`)—normalized to a unified `85.00 u` baseline ribbon with `0.00%` aspect distortion while following the contextual joining and OpenType shaping model documented in [Unicode proposal L2/20-191](https://www.unicode.org/L2/L2020/20191-old-uyghur.pdf).

## What's New in `v1.002`

- **Calibrated Inter-Word Space Metrics (`200 u → 145 u`):** Reduced the advance widths of `U+0020` (`space`) and `U+00A0` (`uni00A0`, No-Break Space) from `200` units (`0.200 em`) to **`145` units (`0.145 em`)**, matching the inter-word spacing proportions of F. W. K. Müller's classical *Uigurica [I]* (1908) typography relative to the script's above-baseline letter height (`H_x ≈ 229 u`) and `85 u` baseline ribbon.
- **100% Glyph & Feature Preservation:** All 109 glyph outlines, Bézier control points, non-space advance widths, horizontal side bearings, anchors, `cmap`, and OpenType layout tables (`GSUB`, `GPOS`, `GDEF`) are byte-for-byte identical to `v1.001`.
- **Reproducible Build & Verification Suite:** Added [`tools/build_v1.002.py`](tools/build_v1.002.py), [`tools/verify_v1.002.py`](tools/verify_v1.002.py), and [`verification/README.md`](verification/README.md).

## Repository Contents

| File / Folder | Description |
| :--- | :--- |
| `QochoOldUyghur-Regular-v1.002.ttf` | **Recommended:** Compiled TrueType OpenType font (`v1.002`, calibrated `145 u` space) |
| `QochoOldUyghur-Regular-v1.002.otf` | Compiled CFF OpenType font (`v1.002`, calibrated `145 u` space) |
| `QochoOldUyghur-Regular-v1.002-UFO/` | Unpacked Unified Font Object (UFO) master source directory (`v1.002`) |
| `QochoOldUyghur-Regular-v1.002-UFO.zip` | Compressed archive of the `v1.002` UFO master source |
| `tools/` & `verification/` | Reproducible `v1.002` build/verification scripts, logs, and Müller 1908 visual comparison |
| `QochoOldUyghur-Regular-v1.001.{ttf,otf}` & `-UFO.zip` | Preserved `v1.001` baseline (`abvm`/`blwm`/`mark` GPOS anchoring, `200 u` space) |
| `QochoOldUyghur-Regular-v1.000.{ttf,otf}` & `-UFO/` / `.zip` | Preserved initial `v1.000` baseline release and `QochoOldUyghurv1.000HarfBuzzTestResult.pdf` |

## Technical Specifications (`v1.002`)

| Property | Value |
| :--- | :--- |
| **Version** | `1.002` (`109/109` glyphs finalized) |
| **Glyph Inventory** | `103` non-empty outlines + `6` zero-contour format/control slots (`space`, `uni00A0`, `uni200C`, `NULL`, `CR`, `uni200D`) |
| **Unicode Coverage** | Old Uyghur (`U+10F70–U+10FAF`) + Manichaean Double Dot Within Dot (`U+10AF2`) + `U+0640`, `U+25CC`, `U+200C`, `U+200D`, `U+00A0` |
| **Units per Em (UPM)** | `1000` |
| **Space Advance (`U+0020`, `U+00A0`)** | `145 u` (`0.145 em`) |
| **Vertical Metrics** | `Ascender = 1069`, `Descender = -313`, `CapHeight = 617`, `xHeight = 235` |
| **Baseline Ribbon (`T_base`)** | `85.00 u` |
| **GSUB Features** | `aalt`, `dlig`, `fina`, `init`, `medi`, `rclt`, `rlig`, `salt` |
| **GPOS Features** | `abvm`, `blwm`, `dist`, `mark` |
| **GDEF Table** | Present |

## Installation & Usage

1. Download `QochoOldUyghur-Regular-v1.002.ttf` (recommended for general use) or `QochoOldUyghur-Regular-v1.002.otf`.
2. Install the font through your operating system's font manager (Windows Fonts, macOS Font Book, or `~/.local/share/fonts` on Linux). If an older version (`v1.000` or `v1.001`) is installed, replace/overwrite it so applications pick up `v1.002`.
3. Use an OpenType- and HarfBuzz-compatible application (such as LibreOffice, Chrome/Firefox/Edge, XeLaTeX/LuaLaTeX, or modern text editors) with Unicode Old Uyghur text (`U+10F70–U+10FAF`).

## License

[Add your chosen license here, e.g., SIL Open Font License 1.1 (OFL-1.1)]
