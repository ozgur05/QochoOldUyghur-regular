#!/usr/bin/env python3
"""
build_v1.002.py — Build QochoOldUyghur-Regular v1.002 from the v1.001 baseline.

Approved change (and the ONLY functional change):
    U+0020 SPACE           (glyph "space")   advance width 200 -> 145 units
    U+00A0 NO-BREAK SPACE  (glyph "uni00A0") advance width 200 -> 145 units

Version metadata updated:
    head.fontRevision 1.001 -> 1.002, name IDs 3 and 5, UFO fontinfo.plist versionMinor 1 -> 2.

Everything else (glyph outlines, all other advance widths and side bearings, cmap,
GSUB/GPOS/GDEF, OS/2, post, maxp, vertical metrics, hhea extrema) is carried over
from v1.001 untouched. Bounding-box / extrema recalculation is deliberately disabled
(recalcBBoxes=False) so no font-wide metric normalization can occur.

The v1.001 files are only read, never written.

Usage:  python tools/build_v1.002.py      (run from the repository root or anywhere)
Requires: fontTools >= 4.40
"""

import io
import os
import sys
import zipfile
from datetime import datetime, timezone

from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SRC_TTF = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.001.ttf")
SRC_OTF = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.001.otf")
SRC_UFO_ZIP = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.001-UFO.zip")

DST_TTF = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.002.ttf")
DST_OTF = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.002.otf")
DST_UFO_ZIP = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.002-UFO.zip")
DST_UFO_DIR = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.002-UFO")

SPACE_GLYPHS = ("space", "uni00A0")
OLD_ADVANCE = 200
NEW_ADVANCE = 145
OLD_VERSION = "1.001"
NEW_VERSION = "1.002"
NEW_REVISION = 1.002
# Fixed build timestamp so the build is reproducible.
BUILD_TIME = datetime(2026, 12, 11, 0, 0, 0, tzinfo=timezone.utc)


def build_binary(src, dst):
    font = TTFont(src, recalcBBoxes=False, recalcTimestamp=False)
    cmap = font.getBestCmap()
    assert cmap[0x0020] == "space" and cmap[0x00A0] == "uni00A0", "unexpected cmap"

    # 1. hmtx: the only metric change.
    hmtx = font["hmtx"]
    for g in SPACE_GLYPHS:
        adv, lsb = hmtx[g]
        assert (adv, lsb) == (OLD_ADVANCE, 0), f"{g}: expected (200, 0), found {(adv, lsb)}"
        hmtx[g] = (NEW_ADVANCE, 0)

    # 2. CFF flavour: the advance width is also stored in the charstring.
    if "CFF " in font:
        top = font["CFF "].cff.topDictIndex[0]
        priv = top.Private
        nominal = getattr(priv, "nominalWidthX", 0)
        cs = top.CharStrings
        for g in SPACE_GLYPHS:
            c = cs[g]
            c.decompile()
            assert c.program == [OLD_ADVANCE - nominal, "endchar"], f"{g}: unexpected charstring {c.program}"
            c.program = [NEW_ADVANCE - nominal, "endchar"]

    # 3. Version metadata.
    font["head"].fontRevision = NEW_REVISION
    font["head"].modified = timestampSinceEpoch(int(BUILD_TIME.timestamp()))
    for rec in font["name"].names:
        if rec.nameID in (3, 5):
            s = rec.toUnicode()
            assert OLD_VERSION in s, f"name ID {rec.nameID}: {s!r}"
            rec.string = s.replace(OLD_VERSION, NEW_VERSION)

    font.save(dst)
    print(f"built {os.path.relpath(dst, ROOT)}")


def patch_ufo_entry(name, data):
    """Return patched bytes for the three UFO files that change; None otherwise."""
    base = name.rsplit("/", 1)[-1]
    if base in ("space.glif", "uni00A_0.glif"):
        old = f'<advance width="{OLD_ADVANCE}"/>'.encode()
        new = f'<advance width="{NEW_ADVANCE}"/>'.encode()
        assert data.count(old) == 1, f"{name}: advance tag not found exactly once"
        return data.replace(old, new)
    if base == "fontinfo.plist":
        old = b"<key>versionMinor</key>\r\n\t<integer>1</integer>"
        new = b"<key>versionMinor</key>\r\n\t<integer>2</integer>"
        if data.count(old) != 1:  # tolerate LF line endings
            old, new = old.replace(b"\r\n", b"\n"), new.replace(b"\r\n", b"\n")
        assert data.count(old) == 1, "fontinfo.plist: versionMinor not found exactly once"
        return data.replace(old, new)
    return None


def build_ufo():
    changed = []
    with zipfile.ZipFile(SRC_UFO_ZIP) as zin, zipfile.ZipFile(DST_UFO_ZIP, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            patched = patch_ufo_entry(info.filename, data)
            if patched is not None:
                data = patched
                changed.append(info.filename)
            out_info = zipfile.ZipInfo(info.filename, date_time=BUILD_TIME.timetuple()[:6])
            out_info.compress_type = info.compress_type
            out_info.external_attr = info.external_attr
            zout.writestr(out_info, data)
            if not info.is_dir():
                path = os.path.join(DST_UFO_DIR, *info.filename.split("/"))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as fp:
                    fp.write(data)
    assert len(changed) == 3, f"expected 3 changed UFO files, got {changed}"
    print(f"built {os.path.relpath(DST_UFO_ZIP, ROOT)} and {os.path.relpath(DST_UFO_DIR, ROOT)}/")
    for c in changed:
        print(f"  modified: {c}")


def main():
    for p in (SRC_TTF, SRC_OTF, SRC_UFO_ZIP):
        if not os.path.exists(p):
            sys.exit(f"missing baseline file: {p}")
    build_binary(SRC_TTF, DST_TTF)
    build_binary(SRC_OTF, DST_OTF)
    build_ufo()


if __name__ == "__main__":
    main()
