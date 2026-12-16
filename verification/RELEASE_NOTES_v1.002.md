# QochoOldUyghur-Regular v1.002

**QochoOldUyghur-Regular v1.002** is a targeted typographic metric release built directly from the `v1.001` baseline to calibrate inter-word spacing against F. W. K. Müller's classical *Uigurica [I]* (1908) typesetting while preserving 100% of the typeface's glyph outlines, non-space metrics, and OpenType shaping tables.

## Summary of Changes (`v1.001` → `v1.002`)

**Only `U+0020` and `U+00A0` advance widths were changed from `200` to `145` font units (`1000 UPM`):**

| Character | Glyph Name | `v1.001` Advance | `v1.002` Advance | Delta (`Δ`) |
| :--- | :--- | :---: | :---: | :---: |
| **`U+0020` (`SPACE`)** | `space` | `200 u` (`0.200 em`) | **`145 u` (`0.145 em`)** | `-55 u` (`-27.5%`) |
| **`U+00A0` (`NO-BREAK SPACE`)** | `uni00A0` | `200 u` (`0.200 em`) | **`145 u` (`0.145 em`)** | `-55 u` (`-27.5%`) |

Version metadata updated: `head.fontRevision` (`1.001` → `1.002`), OpenType `name` IDs `3` and `5` (`Version 1.002`), and UFO `fontinfo.plist` (`versionMinor` `1` → `2`).

## Explicit Confirmation of Glyph & Feature Preservation

All other `107` glyphs in the `109`-glyph inventory—**explicitly including the three protected glyphs `peuyg.fina`, `kaphuyg.fina_leshuyg.fina`, and `peuyg.fina_leshuyg.fina`**—remain **100% unchanged**:

| Protected Glyph | `gid` | `hmtx (advance, LSB)` | Bounding Box & `RSB` | `GDEF` Class | Verification |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`peuyg.fina`** | `70` | `(515, 49)` | `(49, 0, 519, 484)`, `RSB = -4` | `1` | Byte-identical `glyf`, CFF & UFO `.glif` |
| **`kaphuyg.fina_leshuyg.fina`** | `54` | `(604, 42)` | `(42, -245, 609, 240)`, `RSB = -5` | `2` | Byte-identical `glyf`, CFF & UFO `.glif` |
| **`peuyg.fina_leshuyg.fina`** | `83` | `(612, 37)` | `(37, -231, 617, 239)`, `RSB = -5` | `2` | Byte-identical `glyf`, CFF & UFO `.glif` |

- **Byte-for-byte identical OpenType tables (`TTF`):** `glyf`, `loca`, `cmap`, `GSUB`, `GPOS`, `GDEF`, `OS/2`, `hhea`, `maxp`, `post`.
- **HarfBuzz RTL (`Ougr`) shaping verified:** `397` shaped glyphs across `10` test strings in both `.ttf` and `.otf` produce `0` `.notdef` glyphs, identical contextual substitutions/ligatures/mark offsets, `0`-advance `ZWJ`/`ZWNJ`, and an exact `-55 × N_spaces` run-width reduction.

## Typographic Calibration Against Müller (*Uigurica [I]*, 1908, pp. 37–38)

| Scale-Invariant Ratio | Müller 1908 Reference | `v1.001` (`200 u`) | `v1.002` (`145 u`) |
| :--- | :---: | :---: | :---: |
| **Gap / Above-baseline core tooth height (`H_x`)** | `0.720–0.741` | `1.003` (`+39%`) | **`0.763`** |
| **Gap / Baseline stroke ribbon thickness (`T_base`)** | `2.087–2.146` | `2.699` (`+29%`) | **`2.053`** |
| **Optical baseline-zone gap / Average character width** | `0.653–0.671` | `0.841` (`+29%`) | **`0.657`** |
| **Mean ink-to-ink inter-word gap @ `28 pt`** | — | `6.42 pt` (`229.4 u`) | **`4.89 pt` (`174.5 u`)** |

## Release Assets & Checksums

- **`QochoOldUyghur-Regular-v1.002.ttf`** — TrueType OpenType desktop/web font (`SHA-256: ab004593f93dc41a275c18cfa09d2c29e97edd1f502abee708eee12c54fac232`)
- **`QochoOldUyghur-Regular-v1.002.otf`** — CFF OpenType font (`SHA-256: 1a1997f165e7810237b7167d751c55ae54e298064dfd46bbe1383b0aca951b56`)
- **`QochoOldUyghur-Regular-v1.002-UFO.zip`** — Unified Font Object (UFO v3) master source archive (`SHA-256: 29cc7449d092e4dafc4ff9a747ea27e015bb8cc4c8a8b8e17425856be9015f6e`)
- **`QochoOldUyghur-Regular-v1.002-Verification.zip`** — Complete verification report, automated diff/shaping scripts, ratio logs, and visual comparison figure
- **`v1.002_spacing_comparison_Muller1908_v1.001_v1.002.png`** — Side-by-side 300-DPI comparison of Müller 1908 letterpress vs. `v1.001` vs. `v1.002`
- **`SHA256SUMS.txt`** — SHA-256 checksums for all release assets
