# Qocho Old Uyghur Regular v1.002 — Verification Report

## Change

| Glyph | Unicode | v1.001 advance | v1.002 advance |
| :--- | :--- | ---: | ---: |
| `space` | U+0020 SPACE | 200 u | **145 u** |
| `uni00A0` | U+00A0 NO-BREAK SPACE | 200 u | **145 u** |

This is the only functional change. The other changes are version metadata only: `head.fontRevision` 1.001 → 1.002, name IDs 3 and 5, and UFO `fontinfo.plist` `versionMinor` 1 → 2.

At 28 pt the space shrinks from 5.60 pt to 4.06 pt.

## Reproduce

```
python tools/build_v1.002.py     # builds v1.002 TTF, OTF, UFO zip + unpacked UFO from v1.001 (read-only)
python tools/verify_v1.002.py    # full diff v1.001 vs v1.002; exits non-zero on any unintended change
```

The full output is in [`verify_v1.002.log`](verify_v1.002.log), where all checks pass.

## Structural verification (from `verify_v1.002.log`)

- **TTF tables, byte-identical:** `glyf`, `loca`, `cmap`, `GSUB`, `GPOS`, `GDEF`, `OS/2`, `hhea`, `maxp`, `post`.
  - Tables that changed: `hmtx` (only `space` and `uni00A0`), `head` (only `fontRevision`, `modified`, `checkSumAdjustment`), `name` (only IDs 3 and 5).
- **OTF:** the same results. `CFF ` changed only in the `space` and `uni00A0` charstring widths. TopDict and Private dict are unchanged.
- **Glyphs:** all 109 have identical drawn outlines and compiled `glyf` data. `hmtx` differs only for `space` and `uni00A0`.
- **Protected glyphs:** byte-identical glyph data, metrics, GDEF class and UFO `.glif`:

  | Glyph | advance, LSB | bbox | RSB |
  | :--- | :--- | :--- | ---: |
  | `peuyg.fina` | 515, 49 | (49, 0, 519, 484) | -4 |
  | `kaphuyg.fina_leshuyg.fina` | 604, 42 | (42, -245, 609, 240) | -5 |
  | `peuyg.fina_leshuyg.fina` | 612, 37 | (37, -231, 617, 239) | -5 |

- **UFO:** 115 entries. Only `space.glif`, `uni00A_0.glif` and `fontinfo.plist` differ.
- **HarfBuzz shaping** (RTL, script `Ougr`, 10-string corpus, 397 glyphs, TTF and OTF):
  - Glyph sequence, clusters and mark offsets are identical.
  - The run width shrinks by exactly 55 u per U+0020/U+00A0.
  - There are no `.notdef` glyphs.
  - ZWJ/ZWNJ still have zero advance.

## Typographic verification against Müller, *Uigurica* [I] (1908), pp. 37–38

The test document is `Uigurica [I] - 37-38.docx`, exported by LibreOffice 26.8, the same application that produced the original PDF. The gaps are ink-to-ink between words, normalised so that a raster scan and the vector font can be compared:

| Ratio (15 matched word gaps) | Müller 1908 | v1.001 | v1.002 |
| :--- | ---: | ---: | ---: |
| gap / above-baseline letter height | 0.720 | 1.003 (+39 %) | **0.763 (+6 %)** |
| gap / baseline stroke thickness | 2.087 | 2.699 (+29 %) | **2.053 (−2 %)** |
| optical gap (baseline zone) / avg. character width | 0.653 | 0.841 (+29 %) | **0.657 (+1 %)** |
| mean gap (28 pt) | — | 6.42 pt | **4.89 pt** |

The v1.001 measurement reproduces the original investigation exactly, which validates the pipeline.

![Müller 1908 vs v1.001 vs v1.002](v1.002_spacing_comparison_Muller1908_v1.001_v1.002.png)

## Microsoft Word note

Exporting the same document from Microsoft Word 2016 embeds `space` at 5.592 pt with v1.001 and 4.054 pt with v1.002, so Word applies the new width.

However, Word 2016 does not perform Old Uyghur contextual joining in either version. This is a limitation of Word's text shaper and is not affected by this change. Use LibreOffice, or another HarfBuzz-based application, for correctly joined Old Uyghur text.
