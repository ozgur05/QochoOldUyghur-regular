#!/usr/bin/env python3
"""
verify_v1.002.py — Prove that v1.002 differs from v1.001 ONLY in the advance widths
of U+0020 (space) and U+00A0 (uni00A0), plus version metadata.

Checks
  1. U+0020 and U+00A0 advance width == 145 (TTF hmtx, OTF hmtx, OTF CFF charstrings, UFO .glif)
  2. Raw byte comparison of every SFNT table (TTF and OTF)
  3. Field-by-field comparison of the tables that are allowed to change (head, name, hmtx, CFF)
  4. Glyph outlines: per-glyph raw glyf bytes (TTF) and per-glyph drawn outlines (TTF + OTF)
  5. Protected glyphs (peuyg.fina, kaphuyg.fina_leshuyg.fina, peuyg.fina_leshuyg.fina):
     glyph data, metrics, GDEF class, GSUB/GPOS references
  6. OpenType layout tables (GSUB, GPOS, GDEF) and cmap byte-identical
  7. HarfBuzz RTL shaping (script Ougr) of a representative corpus: identical glyph
     sequence, clusters and offsets; advances identical except space/no-break space
  8. UFO source: every file identical except space.glif, uni00A_0.glif, fontinfo.plist

Exit status is non-zero if any check fails.
"""

import hashlib
import os
import sys
import zipfile

import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = {k: os.path.join(ROOT, f"QochoOldUyghur-Regular-v1.001{k}") for k in (".ttf", ".otf", "-UFO.zip")}
NEW = {k: os.path.join(ROOT, f"QochoOldUyghur-Regular-v1.002{k}") for k in (".ttf", ".otf", "-UFO.zip")}

SPACES = {"space", "uni00A0"}
PROTECTED = ["peuyg.fina", "kaphuyg.fina_leshuyg.fina", "peuyg.fina_leshuyg.fina"]
ALLOWED_TABLE_CHANGES = {"head", "name", "hmtx", "CFF "}

CORPUS = [
    # Müller, Uigurica [I] pp. 37-38 (as typed with AncientUyghurKeyboard)
    "𐽼𐽰𐽿𐾀𐽶𐽺𐽲𐾄𐽶 𐽰𐽳𐽶𐾁𐽳𐽿 𐽰𐽰𐾁𐾀𐽶𐾇",
    "𐾀𐽳𐽺𐽷𐽰 𐽶𐽰𐽺𐽷𐽰 𐾀𐽰𐽷 𐽷𐽳𐽶𐽽ــ𐾁𐽳𐽷",
    "𐽰𐽾𐽻𐽰𐽾 𐽶𐽹𐽰𐾇𐽰𐽰𐽺𐾀𐽰ــ𐽰𐽳𐽲𐾄 𐾀𐽳𐾁𐽼 𐽹𐽰𐽾𐽶𐽹",
    "𐾁𐽰𐽾𐽶 𐽰𐾀𐽰𐽳𐽶𐽴 𐾁𐽰𐽾𐽶 𐽼𐽰𐽾𐽽𐽰ــ𐽲𐾄𐽳𐽲𐽿𐽰𐽶𐽳𐽾𐾇𐽷𐽳𐽶𐽷𐽳𐽴",
    "𐽶𐽺𐾀𐽰 𐽶𐽳𐽾𐽰𐽷𐽶 𐽻𐽳𐽽𐽶𐽺𐽳𐽾𐾇𐽼𐽳𐽶𐾀𐽳𐽺 𐽰𐾀𐽰𐽳𐽶𐽴",
    "𐽶𐽺𐾀𐽰 𐾀𐽰𐽾 𐽰𐽰𐽷𐽶𐽼 𐽰𐽳𐽶𐽺𐽰𐽾 𐽷𐽳𐽶𐽺 𐾀𐽺𐽷𐽾𐽶",
    # ligatures kaph+lesh, kaph+waw, pe+lesh, pe+waw, mem+lesh in all positions
    "𐽷𐽻 𐽷𐽳 𐽼𐽻 𐽼𐽳 𐽹𐽻 𐽰𐽷𐽻 𐽰𐽷𐽳 𐽰𐽼𐽻 𐽰𐽼𐽳 𐽰𐽹𐽻 𐽰𐽷𐽻𐽰 𐽰𐽷𐽳𐽰 𐽰𐽼𐽻𐽰 𐽰𐽼𐽳𐽰 𐽰𐽹𐽻𐽰 𐽷𐽻𐽰 𐽷𐽳𐽰 𐽼𐽻𐽰 𐽼𐽳𐽰",
    # combining marks, gimel/heth + two dots, punctuation, NBSP, ZWJ/ZWNJ, tatweel, dotted circle
    "𐽲𐾄 𐽰𐽲𐾄𐽰 𐽰𐽲𐾄 𐾃𐾅𐾂𐾄 𐽰\u00a0𐽰 𐽰\u200d 𐽰\u200c𐽰 𐽰ـ𐽰 ◌𐾂 𐾆 𐾇 𐾈 𐾉 𐫲",
    # every letter isolated, initial, medial, final
    " ".join(chr(c) for c in range(0x10F70, 0x10F82)),
    " ".join(chr(c) * 3 for c in range(0x10F70, 0x10F82)),
]

failures = []


def check(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        failures.append(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def raw_tables(path):
    f = TTFont(path, lazy=True)
    return {tag: f.reader[tag] for tag in f.reader.keys()}


def outlines(font):
    gs = font.getGlyphSet()
    out = {}
    for g in font.getGlyphOrder():
        pen = RecordingPen()
        gs[g].draw(pen)
        out[g] = pen.value
    return out


def section(t):
    print(f"\n=== {t} ===")


def verify_binary(ext):
    old_p, new_p = OLD[ext], NEW[ext]
    old, new = TTFont(old_p), TTFont(new_p)
    section(f"{ext.upper()}  {os.path.basename(old_p)}  vs  {os.path.basename(new_p)}")

    # 1. space widths
    for cp, g in ((0x0020, "space"), (0x00A0, "uni00A0")):
        check(new.getBestCmap()[cp] == g, f"cmap U+{cp:04X} -> {g}")
        check(old["hmtx"][g] == (200, 0), f"v1.001 hmtx {g} = {old['hmtx'][g]} (baseline 200)")
        check(new["hmtx"][g] == (145, 0), f"v1.002 hmtx {g} = {new['hmtx'][g]} (target 145)")
    if "CFF " in new:
        for g in SPACES:
            c = new["CFF "].cff.topDictIndex[0].CharStrings[g]
            c.decompile()
            nom = getattr(new["CFF "].cff.topDictIndex[0].Private, "nominalWidthX", 0)
            check(c.program == [145 - nom, "endchar"], f"v1.002 CFF charstring {g} width = {c.program[0] + nom}")

    # 2. raw table bytes
    ro, rn = raw_tables(old_p), raw_tables(new_p)
    check(sorted(ro) == sorted(rn), f"same table set: {sorted(rn)}")
    changed = sorted(t for t in ro if ro[t] != rn.get(t))
    identical = sorted(t for t in ro if ro[t] == rn.get(t))
    print(f"  byte-identical tables: {identical}")
    print(f"  tables with byte changes: {changed}")
    check(set(changed) <= ALLOWED_TABLE_CHANGES, f"only allowed tables changed ({sorted(ALLOWED_TABLE_CHANGES)})")
    for t in ("glyf", "loca", "cmap", "GSUB", "GPOS", "GDEF", "OS/2", "post", "maxp", "hhea"):
        if t in ro:
            check(ro[t] == rn[t], f"table '{t}' byte-identical")

    # 3a. head: only fontRevision / modified / checkSumAdjustment may change
    ho, hn = old["head"].__dict__, new["head"].__dict__
    diff = sorted(k for k in ho if ho[k] != hn.get(k))
    check(set(diff) <= {"fontRevision", "modified", "checkSumAdjustment"}, f"head fields changed: {diff}")
    check(round(new["head"].fontRevision, 3) == 1.002, f"head.fontRevision = {new['head'].fontRevision:.5f}")

    # 3b. name: only IDs 3 and 5, only the version string
    no = {(r.nameID, r.platformID, r.platEncID, r.langID): r.toUnicode() for r in old["name"].names}
    nn = {(r.nameID, r.platformID, r.platEncID, r.langID): r.toUnicode() for r in new["name"].names}
    check(no.keys() == nn.keys(), "same name records")
    for k in sorted(no):
        if no[k] != nn[k]:
            ok = k[0] in (3, 5) and no[k].replace("1.001", "1.002") == nn[k]
            check(ok, f"name {k}: {no[k]!r} -> {nn[k]!r}")

    # 3c. hmtx: every glyph except the two spaces identical
    order = old.getGlyphOrder()
    check(order == new.getGlyphOrder(), f"glyph order identical ({len(order)} glyphs)")
    hdiff = [g for g in order if old["hmtx"][g] != new["hmtx"][g]]
    check(set(hdiff) == SPACES, f"hmtx differs only for {sorted(hdiff)}")

    # 4. outlines
    oo, on = outlines(old), outlines(new)
    odiff = [g for g in order if oo[g] != on[g]]
    check(not odiff, f"drawn outlines identical for all {len(order)} glyphs (diffs: {odiff})")
    if "glyf" in old:
        gdiff = [g for g in order if old["glyf"][g].compile(old["glyf"]) != new["glyf"][g].compile(new["glyf"])]
        check(not gdiff, f"compiled glyf data identical for all glyphs (diffs: {gdiff})")
    if "CFF " in old:
        co, cn = old["CFF "].cff.topDictIndex[0], new["CFF "].cff.topDictIndex[0]
        cdiff = []
        for g in order:
            a, b = co.CharStrings[g], cn.CharStrings[g]
            a.decompile(); b.decompile()
            if a.program != b.program:
                cdiff.append(g)
        check(set(cdiff) == SPACES, f"CFF charstrings differ only for {sorted(cdiff)}")
        for attr in ("FontBBox", "FullName", "FamilyName", "Weight", "isFixedPitch", "UnderlinePosition"):
            check(getattr(co, attr, None) == getattr(cn, attr, None), f"CFF TopDict {attr} unchanged")
        for attr in ("BlueValues", "OtherBlues", "StdHW", "StdVW", "defaultWidthX", "nominalWidthX"):
            check(getattr(co.Private, attr, None) == getattr(cn.Private, attr, None), f"CFF Private {attr} unchanged")

    # 5. protected glyphs
    gdef_o = old["GDEF"].table.GlyphClassDef.classDefs
    gdef_n = new["GDEF"].table.GlyphClassDef.classDefs
    for g in PROTECTED:
        check(old["hmtx"][g] == new["hmtx"][g], f"[protected] {g}: hmtx (advance, LSB) {new['hmtx'][g]} unchanged")
        check(oo[g] == on[g], f"[protected] {g}: outline / Bezier control points unchanged")
        if "glyf" in old:
            a = old["glyf"][g].compile(old["glyf"])
            b = new["glyf"][g].compile(new["glyf"])
            gn = new["glyf"][g]
            rsb = new["hmtx"][g][0] - gn.xMax
            check(a == b, f"[protected] {g}: glyf bytes sha256 {sha(b)[:16]}… identical; bbox=({gn.xMin},{gn.yMin},{gn.xMax},{gn.yMax}) RSB={rsb}")
        check(gdef_o.get(g) == gdef_n.get(g), f"[protected] {g}: GDEF class {gdef_n.get(g)} unchanged")
    for t in ("GSUB", "GPOS", "GDEF"):
        check(ro[t] == rn[t], f"[protected] {t} (substitutions, anchors, positioning) byte-identical")
    return new_p


def shape(path, text):
    blob = hb.Blob.from_file_path(path)
    font = hb.Font(hb.Face(blob))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = "rtl"
    buf.script = "Ougr"
    buf.language = "ug"
    hb.shape(font, buf, {})
    names = [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos]
    return [(n, i.cluster, p.x_advance, p.x_offset, p.y_offset)
            for n, i, p in zip(names, buf.glyph_infos, buf.glyph_positions)]


def verify_shaping(ext):
    section(f"HarfBuzz {hb.__version__} RTL shaping, script Ougr ({ext})")
    total_glyphs = total_spaces = 0
    for idx, text in enumerate(CORPUS):
        a, b = shape(OLD[ext], text), shape(NEW[ext], text)
        same_seq = [(x[0], x[1], x[3], x[4]) for x in a] == [(x[0], x[1], x[3], x[4]) for x in b]
        adv_ok = all(x[2] == y[2] or (x[0] in SPACES and x[2] == 200 and y[2] == 145) for x, y in zip(a, b))
        notdef = sum(1 for x in b if x[0] == ".notdef")
        # HarfBuzz renders hidden default-ignorables (ZWJ/ZWNJ) with the space glyph at
        # zero advance; only real U+0020/U+00A0 (advance 200 in v1.001) count as spaces.
        nsp = sum(1 for x in a if x[0] in SPACES and x[2] == 200)
        hidden = sum(1 for x in a if x[0] in SPACES and x[2] == 0)
        total_glyphs += len(b)
        total_spaces += nsp
        width_a, width_b = sum(x[2] for x in a), sum(x[2] for x in b)
        check(same_seq and adv_ok and notdef == 0 and width_a - width_b == 55 * nsp,
              f"corpus[{idx}] {len(b)} glyphs, {nsp} spaces: identical glyphs/clusters/offsets, "
              f"run width {width_a} -> {width_b} (= -55 x {nsp}), .notdef={notdef}"
              + (f", {hidden} hidden ZWJ/ZWNJ (zero advance, unchanged)" if hidden else ""))
    print(f"  shaped {total_glyphs} glyphs incl. {total_spaces} space glyphs")


def verify_ufo():
    section("UFO source  v1.001-UFO.zip vs v1.002-UFO.zip (and unpacked directory)")
    with zipfile.ZipFile(OLD["-UFO.zip"]) as zo, zipfile.ZipFile(NEW["-UFO.zip"]) as zn:
        no, nn = zo.namelist(), zn.namelist()
        check(no == nn, f"same {len(nn)} entries in same order")
        changed = [n for n in no if zo.read(n) != zn.read(n)]
        check(sorted(changed) == sorted([
            "QochoOldUyghur-Regular.ufo/fontinfo.plist",
            "QochoOldUyghur-Regular.ufo/glyphs/space.glif",
            "QochoOldUyghur-Regular.ufo/glyphs/uni00A_0.glif"]), f"changed UFO files: {changed}")
        for n in changed:
            a = zo.read(n).decode().splitlines()
            b = zn.read(n).decode().splitlines()
            for la, lb in zip(a, b):
                if la != lb:
                    print(f"    {n.split('/')[-1]}: {la.strip()!r} -> {lb.strip()!r}")
        unpacked = os.path.join(ROOT, "QochoOldUyghur-Regular-v1.002-UFO")
        mism = []
        for n in nn:
            if n.endswith("/"):
                continue
            p = os.path.join(unpacked, *n.split("/"))
            if not os.path.exists(p):
                mism.append(n)
            else:
                disk_b = open(p, "rb").read().replace(b"\r\n", b"\n")
                zip_b = zn.read(n).replace(b"\r\n", b"\n")
                if disk_b != zip_b:
                    mism.append(n)
        check(not mism, f"unpacked v1.002-UFO directory matches the zip ({len(nn)} files)")
        for g in PROTECTED:
            fn = "QochoOldUyghur-Regular.ufo/glyphs/" + {
                "peuyg.fina": "peuyg.fina.glif",
                "kaphuyg.fina_leshuyg.fina": "kaphuyg.fina_leshuyg.fina.glif",
                "peuyg.fina_leshuyg.fina": "peuyg.fina_leshuyg.fina.glif"}[g]
            check(zo.read(fn) == zn.read(fn), f"[protected] UFO {fn.split('/')[-1]} byte-identical (sha256 {sha(zn.read(fn))[:16]}…)")


def main():
    for p in list(OLD.values()) + list(NEW.values()):
        if not os.path.exists(p):
            sys.exit(f"missing: {p}")
    section("File hashes (sha256)")
    for p in list(OLD.values()) + list(NEW.values()):
        print(f"  {sha(open(p, 'rb').read())}  {os.path.basename(p)}")
    verify_binary(".ttf")
    verify_binary(".otf")
    verify_shaping(".ttf")
    verify_shaping(".otf")
    verify_ufo()
    section("RESULT")
    if failures:
        print(f"  {len(failures)} CHECK(S) FAILED")
        sys.exit(1)
    print("  ALL CHECKS PASSED — v1.002 differs from v1.001 only in U+0020/U+00A0 advance width (200 -> 145) and version metadata.")


if __name__ == "__main__":
    main()
