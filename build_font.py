#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把手绘 SVG 打包成 TrueType 字体（含 PUA cmap 与连笔 calt 规则）。

用法：
    python build_font.py               # 输出到 dist/<PS名>.ttf
    python build_font.py --strict      # 有任何字形没画就报错

依赖：fontTools（已随目录放在 libs/ 里，无需再安装）。
"""
import argparse
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "libs"))

from fontTools.feaLib.builder import addOpenTypeFeatures  # noqa: E402
from fontTools.fontBuilder import FontBuilder  # noqa: E402
from fontTools.pens.cu2quPen import Cu2QuPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from fontTools.svgLib.path import parse_path  # noqa: E402

GLYPH_DIR = os.path.join(ROOT, "glyphs")
DIST_DIR = os.path.join(ROOT, "dist")
BUILD_DIR = os.path.join(ROOT, "build")
CONFIG_PATH = os.path.join(ROOT, "config.json")
ALPHABET_PATH = os.path.join(ROOT, "alphabet.csv")
JOIN_RULES_PATH = os.path.join(ROOT, "join_rules.json")
LAYOUT_RULES_PATH = os.path.join(ROOT, "layout_rules.json")
NAME_RE = re.compile(r"^[A-Za-z0-9_'-]{1,64}$")
FORMS = ("iso", "init", "medi", "fina")
MARK_SIDES = ("above", "below", "left", "right", "center")


def font_name(name):
    """CSV 里的字形名可含撇号等字符；字体内部的 glyph 名转成安全形式。"""
    out = []
    for ch in name:
        if re.match(r"[A-Za-z0-9_.-]", ch):
            out.append(ch)
        else:
            out.append("u%04X" % ord(ch))
    return "".join(out)


def load_config():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_alphabet(cfg):
    rows = []
    seen = set()
    with open(ALPHABET_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "glyph" not in [c.strip() for c in reader.fieldnames]:
            raise ValueError("alphabet.csv 需要表头：glyph,codepoint,advance,letter,form,input,note")
        for line_no, raw in enumerate(reader, start=2):
            r = {(k or "").strip(): (v or "").strip() for k, v in raw.items()}
            name = r.get("glyph", "")
            if not name:
                continue
            if not NAME_RE.match(name):
                raise ValueError(f"alphabet.csv 第 {line_no} 行：字形名不合法：{name!r}")
            if name in seen:
                raise ValueError(f"alphabet.csv 第 {line_no} 行：字形名重复：{name!r}")
            seen.add(name)
            adv_raw = r.get("advance", "")
            try:
                advance = int(adv_raw) if adv_raw else int(cfg.get("default_advance", 600))
            except ValueError:
                raise ValueError(f"alphabet.csv 第 {line_no} 行：advance 需要整数：{adv_raw!r}")
            cp_raw = r.get("codepoint", "")
            cp = None
            if cp_raw:
                hexstr = cp_raw.upper().replace("U+", "").replace("0X", "")
                try:
                    cp = int(hexstr, 16)
                except ValueError:
                    raise ValueError(f"alphabet.csv 第 {line_no} 行：codepoint 需要十六进制：{cp_raw!r}")
                if not (0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0x10FFFD):
                    raise ValueError(f"alphabet.csv 第 {line_no} 行：{cp_raw!r} 不在 PUA 私用区")
            form = r.get("form", "").lower()
            if form and form not in FORMS and form != "mark":
                raise ValueError(f"alphabet.csv 第 {line_no} 行：form 只能是 {FORMS}、mark 或留空：{form!r}")
            anchor = r.get("anchor", "").lower()
            if form == "mark":
                anchor = anchor or "above"
            if anchor and anchor not in MARK_SIDES:
                raise ValueError(f"alphabet.csv 第 {line_no} 行：anchor 只能是 {MARK_SIDES} 或留空：{anchor!r}")
            rows.append({
                "glyph": name, "codepoint": cp, "advance": advance,
                "fglyph": font_name(name),
                "letter": r.get("letter", ""), "form": form,
                "input": r.get("input", ""), "anchor": anchor,
                "targets": r.get("targets", ""), "note": r.get("note", ""),
                "line": line_no,
            })
    return rows


def read_svg_paths(svg_path):
    """读取 SVG 中所有 path 的 d；返回 d 列表。"""
    try:
        tree = ET.parse(svg_path)
    except ET.ParseError as e:
        raise ValueError(f"{os.path.basename(svg_path)} 不是合法 SVG：{e}")
    root = tree.getroot()
    ds = []
    for el in root.iter():
        tag = el.tag.split("}")[-1] if isinstance(el.tag, str) else ""
        if tag == "path" and el.get("d"):
            if el.get("transform"):
                print(f"  [警告] {os.path.basename(svg_path)} 的 path 带 transform，已忽略 transform")
            ds.append(el.get("d"))
    return ds


def build_glyph(svg_path, ascender):
    """SVG(y 向下, 顶=ascender) -> 字体坐标(y 向上, 基线=0) 的 TTGlyph。"""
    tt_pen = TTGlyphPen(None)
    cu2qu = Cu2QuPen(tt_pen, max_err=1.0, reverse_direction=True)
    transform = TransformPen(cu2qu, (1, 0, 0, -1, 0, ascender))
    for d in read_svg_paths(svg_path):
        parse_path(d, transform)
    return tt_pen.glyph()


def make_notdef(advance=600):
    pen = TTGlyphPen(None)
    # 一个简单的空心方框
    pen.moveTo((50, 0))
    pen.lineTo((50, 700))
    pen.lineTo((advance - 50, 700))
    pen.lineTo((advance - 50, 0))
    pen.closePath()
    pen.moveTo((100, 50))
    pen.lineTo((advance - 100, 50))
    pen.lineTo((advance - 100, 650))
    pen.lineTo((100, 650))
    pen.closePath()
    return pen.glyph()


def join_rules(rows):
    """为同时有 iso/init/medi/fina 的字母生成 calt 规则文本。没有则返回空列表。"""
    by_letter = defaultdict(dict)
    for r in rows:
        if r["letter"] and r["form"]:
            by_letter[r["letter"]][r["form"]] = r["fglyph"]
    joining = []
    for letter, forms in by_letter.items():
        if all(k in forms for k in FORMS):
            joining.append((letter, forms))
    if not joining:
        return []

    context = []
    for _, forms in joining:
        for f in FORMS:
            context.append(forms[f])

    lines = []
    lines.append("@J = [ " + " ".join(context) + " ];")
    lines.append("")
    lines.append("feature calt {")
    lines.append("  lookup medial {")
    for _, forms in joining:
        lines.append(f"    sub @J {forms['iso']}' @J by {forms['medi']};")
    lines.append("  } medial;")
    lines.append("  lookup initial {")
    for _, forms in joining:
        lines.append(f"    sub {forms['iso']}' @J by {forms['init']};")
    lines.append("  } initial;")
    lines.append("  lookup final {")
    for _, forms in joining:
        lines.append(f"    sub @J {forms['iso']}' by {forms['fina']};")
    lines.append("  } final;")
    lines.append("} calt;")
    return lines


def _load_vowel_classes(rows):
    """元音所属的 a/i/u 类来自规则页保存的 join_rules.json；缺失时退回备注判断。"""
    classes = {}
    if os.path.exists(JOIN_RULES_PATH):
        try:
            with open(JOIN_RULES_PATH, encoding="utf-8") as f:
                classes = {k: v for k, v in (json.load(f).get("classes") or {}).items()}
        except Exception as e:  # noqa: BLE001
            print(f"  [警告] join_rules.json 读取失败：{e}")
    if not classes:
        for r in rows:
            if "Vocalm" in r.get("note", ""):
                classes[r["glyph"]] = "a"
        if classes:
            print("  [警告] join_rules.json 没有 classes；元音暂时都按 a 类处理")
    return classes


def _stroke_xmax(glyph_name, row, glyphs):
    """取字形笔画中心线的最大 x（用于 V→C 间距）；没有 strokes.json 时用轮廓 - 半笔宽。"""
    path = os.path.join(GLYPH_DIR, glyph_name + ".strokes.json")
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                st = json.load(f)
            xs = [p["x"] for s in st for p in s.get("points", [])]
            if xs:
                return max(xs)
        except Exception:  # noqa: BLE001
            pass
    if row:
        g = glyphs.get(row["fglyph"])
        if g is not None and getattr(g, "numberOfContours", 0):
            return getattr(g, "xMax", 0) - 35
    return 0


def layout_fea_lines(rows, glyphs, cfg):
    """字母级元音/辅音连写定位：用 GPOS pair 调整前一字母的 advance。

    约定（规则见 layout_rules.json）：
    - 辅音→元音：元音原点相对辅音原点的偏移为 onset_dx[辅音][a/i/u]；
    - 元音→辅音：下一辅音原点 = 当前元音笔画最右端 + gap（默认 200；零间距组为 0）；
    - 元音→元音：下一个元音原点 = 当前元音笔画最右端 + 下一元音类间距（a/u 200，i 300）；
    - 元音→lesh：lesh 原点 = 元音原点 + vowel_to_lesh_origin；
    - lesh→后面的字母：下一字母原点 = lesh 笔画最右端 + after_lesh_gap。
    """
    if not os.path.exists(LAYOUT_RULES_PATH):
        return []
    try:
        with open(LAYOUT_RULES_PATH, encoding="utf-8") as f:
            layout = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(f"  [警告] layout_rules.json 读取失败，跳过字母定位规则：{e}")
        return []

    classes = _load_vowel_classes(rows)
    class_idx = {"a": 0, "i": 1, "u": 2}
    base_rows = [r for r in rows if r["form"] != "mark"]
    eligible = [r for r in base_rows if r["fglyph"] in glyphs]
    by_glyph = {r["glyph"]: r for r in eligible}
    adv = {r["glyph"]: r["advance"] for r in eligible}
    fg = {r["glyph"]: r["fglyph"] for r in eligible}
    vowels = [r["glyph"] for r in eligible if r["glyph"] in classes]
    exclude = set(layout.get("onset_exclude", []))
    onsets = [r["glyph"] for r in eligible if r["glyph"] in layout.get("onset_dx", {})
              and r["glyph"] not in vowels and r["glyph"] not in exclude]
    if not vowels or not onsets:
        return []
    if "lesh" not in by_glyph:
        return []

    onset_dx = layout.get("onset_dx", {})
    ra_override = layout.get("ra_dx_override", {}) or {}
    zero_gap = set(layout.get("zero_gap_consonants", []) or [])
    default_gap = int(layout.get("default_vc_gap", 200))
    vv_gaps = layout.get("vowel_vowel_gap", {}) or {}
    vv_default = int(vv_gaps.get("a", 200))
    v_to_lesh = int(layout.get("vowel_to_lesh_origin", 400))
    after_lesh = int(layout.get("after_lesh_gap", 300))
    xright = {r["glyph"]: _stroke_xmax(r["glyph"], by_glyph.get(r["glyph"]), glyphs) for r in eligible}

    pairs = []

    # C → V
    for c in onsets:
        triple = onset_dx.get(c)
        if not triple or len(triple) < 3:
            print(f"  [警告] layout_rules.json 缺少辅音 {c} 的 a/i/u dx，跳过它的 C→V 规则")
            continue
        for v in vowels:
            if v == "ra" and c in ra_override:
                desired = int(ra_override[c])
            else:
                cls = classes.get(v)
                idx = class_idx.get(str(cls).lower())
                if idx is None:
                    print(f"  [警告] 元音 {v} 的分类 {cls!r} 不是 a/i/u，跳过")
                    continue
                desired = int(triple[idx])
            adjust = int(round(desired - adv[c]))
            pairs.append(f"  pos {fg[c]} {fg[v]} <0 0 {adjust} 0>;")

    # V → C（按元音右端 + 下一辅音类别间距）
    for v in vowels:
        xr = xright.get(v, 0)
        for c in onsets:
            gap = 0 if c in zero_gap else default_gap
            adjust = int(round((xr + gap) - adv[v]))
            pairs.append(f"  pos {fg[v]} {fg[c]} <0 0 {adjust} 0>;")

    # V → V（下一元音按类别留 200/300；i 类 300）
    for v in vowels:
        xr = xright.get(v, 0)
        for u in vowels:
            cls = str(classes.get(u, "a")).lower()
            gap = int(vv_gaps.get(cls, vv_default))
            adjust = int(round((xr + gap) - adv[v]))
            pairs.append(f"  pos {fg[v]} {fg[u]} <0 0 {adjust} 0>;")

    # V → lesh（lesh 作为尾音 l）
    lesh = "lesh"
    for v in vowels:
        adjust = int(round(v_to_lesh - adv[v]))
        pairs.append(f"  pos {fg[v]} {fg[lesh]} <0 0 {adjust} 0>;")

    # lesh → 后面的任何基础字母（空三格）
    lesh_right = xright.get(lesh, _stroke_xmax(lesh, by_glyph.get(lesh), glyphs))
    for r in eligible:
        if r["glyph"] == lesh:
            continue
        adjust = int(round((lesh_right + after_lesh) - adv[lesh]))
        pairs.append(f"  pos {fg[lesh]} {fg[r['glyph']]} <0 0 {adjust} 0>;")

    if not pairs:
        return []
    lines = ["feature kern {"] + pairs + ["} kern;", ""]
    return lines


def bbox(g):
    if getattr(g, "numberOfContours", 0) == 0:
        return None
    return g.xMin, g.yMin, g.xMax, g.yMax


def base_anchor(g, side, gap):
    """基字形在某一侧用于附着附标的锚点（字体坐标）。"""
    b = bbox(g)
    if not b:
        return None
    xmin, ymin, xmax, ymax = b
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    if side == "above":
        return round(cx), round(ymax + gap)
    if side == "below":
        return round(cx), round(ymin - gap)
    if side == "left":
        return round(xmin - gap), round(cy)
    if side == "right":
        return round(xmax + gap), round(cy)
    return round(cx), round(cy)  # center


def mark_anchor(g, side):
    """附标字形自己的附着点（字体坐标）。"""
    b = bbox(g)
    if not b:
        return None
    xmin, ymin, xmax, ymax = b
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    if side == "above":
        return round(cx), round(ymin)
    if side == "below":
        return round(cx), round(ymax)
    if side == "left":
        return round(xmax), round(cy)
    if side == "right":
        return round(xmin), round(cy)
    return round(cx), round(cy)  # center


def auto_features_fea(rows, glyphs, cfg, fea_path):
    """自动生成连笔 calt 与组合附标 mark/mkmk 规则。返回是否生成了内容。"""
    join_lines = join_rules(rows)
    layout_lines = layout_fea_lines(rows, glyphs, cfg)
    gap = int(cfg.get("mark_gap", 40))
    marks = [r for r in rows if r["form"] == "mark" and r["fglyph"] in glyphs]

    # 每个附着侧收集 (行, 附标附着点)
    sides = {}
    for r in marks:
        side = r["anchor"] or "above"
        ma = mark_anchor(glyphs[r["fglyph"]], side)
        if ma is None:
            print(f"  [警告] 附标 {r['glyph']} 是空的（没画轮廓），跳过它的定位规则")
            continue
        sides.setdefault(side, []).append((r, ma))

    if not join_lines and not sides and not layout_lines:
        return False

    lines = []
    lines.append("# 自动生成（由 build_font.py 根据 alphabet.csv 生成）")
    lines.append("# 连笔：四形态齐全的字母用 calt 做 iso/init/medi/fina 替换。")
    lines.append("# 附标：mark/mkmk 用字形包围盒自动计算锚点，mark_gap 为留空间距。")
    lines.append("languagesystem DFLT dflt;")
    lines.append("")

    if join_lines:
        lines.extend(join_lines)
        lines.append("")

    if layout_lines:
        lines.extend(layout_lines)
        lines.append("")

    if sides:
        for side, items in sides.items():
            for r, ma in items:
                lines.append(f"markClass {r['fglyph']} <anchor {ma[0]} {ma[1]}> @MARK_{side};")
        lines.append("")
        lines.append("feature mark {")
        for side, items in sides.items():
            for r in rows:
                if r["form"] == "mark" or r["fglyph"] not in glyphs:
                    continue
                ba = base_anchor(glyphs[r["fglyph"]], side, gap)
                if ba is None:
                    continue
                lines.append(f"  pos base {r['fglyph']} <anchor {ba[0]} {ba[1]}> mark @MARK_{side};")
        lines.append("} mark;")
        lines.append("")
        lines.append("feature mkmk {")
        for side, items in sides.items():
            if side == "center":
                continue
            for r, ma in items:
                ba = base_anchor(glyphs[r["fglyph"]], side, gap)
                if ba is None:
                    continue
                lines.append(f"  pos mark {r['fglyph']} <anchor {ba[0]} {ba[1]}> mark @MARK_{side};")
        lines.append("} mkmk;")
        lines.append("")

    os.makedirs(os.path.dirname(fea_path), exist_ok=True)
    with open(fea_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return True


def main():
    ap = argparse.ArgumentParser(description="把 glyphs/*.svg 打包成 TTF 字体")
    ap.add_argument("--strict", action="store_true", help="有字形未画就报错退出")
    args = ap.parse_args()

    cfg = load_config()
    rows = load_alphabet(cfg)
    upm = int(cfg.get("upm", 1000))
    asc = int(cfg.get("ascender", 800))
    desc = int(cfg.get("descender", -200))
    if asc - desc != upm:
        print(f"[警告] ascender - descender = {asc - desc}，与 upm={upm} 不一致，请检查 config.json")
    if not rows:
        print("alphabet.csv 里没有字形。", file=sys.stderr)
        sys.exit(1)

    missing = [r["glyph"] for r in rows if not os.path.exists(os.path.join(GLYPH_DIR, r["glyph"] + ".svg"))]
    if args.strict and missing:
        print("以下字形还没画（glyphs/ 下缺 svg）：", ", ".join(missing), file=sys.stderr)
        sys.exit(1)
    have = [r for r in rows if r["glyph"] not in missing]
    if missing:
        print(f"[提示] 跳过 {len(missing)} 个未画字形：{', '.join(missing)}")

    glyph_order = [".notdef"]
    glyphs = {".notdef": make_notdef()}
    advances = {".notdef": int(cfg.get("default_advance", 600))}
    cmap = {}
    for r in have:
        name = r["glyph"]
        fname = r["fglyph"]
        svg_path = os.path.join(GLYPH_DIR, name + ".svg")
        try:
            glyphs[fname] = build_glyph(svg_path, asc)
        except Exception as e:  # noqa: BLE001
            print(f"[错误] {name}.svg 解析失败：{e}", file=sys.stderr)
            sys.exit(1)
        glyph_order.append(fname)
        # 组合附标不占水平宽度（advance=0），CSV 里的 advance 只当作手绘画布宽度
        advances[fname] = 0 if r["form"] == "mark" else r["advance"]
        if r["codepoint"] is not None:
            if r["codepoint"] in cmap:
                print(f"[错误] 码位 U+{r['codepoint']:04X} 被多个字形占用（{cmap[r['codepoint']]} 与 {fname}）", file=sys.stderr)
                sys.exit(1)
            cmap[r["codepoint"]] = fname

    family = cfg.get("family", "MyLang")
    style = cfg.get("style", "Regular")
    ps_name = re.sub(r"[^A-Za-z0-9]", "", family + "-" + style) or "MyLang-Regular"
    full_name = f"{family} {style}"

    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    glyf = fb.setupGlyf(glyphs)
    for name, g in glyphs.items():
        g.recalcBounds(glyf)

    metrics = {}
    y_max, y_min = 0, 0
    for name in glyph_order:
        g = glyphs[name]
        lsb = getattr(g, "xMin", 0) if g.numberOfContours else 0
        metrics[name] = (advances[name], lsb)
        if g.numberOfContours:
            y_max = max(y_max, g.yMax)
            y_min = min(y_min, g.yMin)
    # 字体纵向度量至少覆盖所有字形的实际墨迹范围；
    # 这样伸出画布/底线的笔画不会被行框或裁剪框切掉，同时字形坐标不做任何移动。
    line_ascent = max(asc, y_max)
    line_descent = min(desc, y_min)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=line_ascent, descent=line_descent, lineGap=0)
    fb.setupNameTable({
        "familyName": family,
        "styleName": style,
        "uniqueFontIdentifier": f"{ps_name};1.0",
        "fullName": full_name,
        "version": "Version 1.0",
        "psName": ps_name,
        "description": f"{family} constructed script font",
    })
    fb.setupOS2(
        sTypoAscender=line_ascent,
        sTypoDescender=line_descent,
        sTypoLineGap=0,
        usWinAscent=line_ascent,
        usWinDescent=-line_descent,
        sxHeight=int(cfg.get("x_height", 500)),
        sCapHeight=asc,
        achVendID="NONE",
    )
    fb.setupPost()

    # OpenType 连笔规则
    custom_fea = os.path.join(ROOT, "features.fea")
    if os.path.exists(custom_fea):
        fea_to_use = custom_fea
        print("使用自定义连笔规则 features.fea")
    else:
        auto_fea = os.path.join(BUILD_DIR, "auto_features.fea")
        fea_to_use = auto_fea if auto_features_fea(rows, glyphs, cfg, auto_fea) else None
        if fea_to_use:
            print("已自动生成连笔/附标规则 build/auto_features.fea")
    if fea_to_use:
        try:
            addOpenTypeFeatures(fb.font, fea_to_use)
        except Exception as e:  # noqa: BLE001
            print(f"[错误] 连笔规则编译失败（{fea_to_use}）：{e}", file=sys.stderr)
            sys.exit(1)

    os.makedirs(DIST_DIR, exist_ok=True)
    out_path = os.path.join(DIST_DIR, ps_name + ".ttf")
    fb.save(out_path)
    print(f"完成：{out_path}")
    print(f"  字形 {len(glyph_order)} 个（含 .notdef），映射码位 {len(cmap)} 个")
    if missing:
        print(f"  未画字形 {len(missing)} 个（已跳过）")
    print(f"  字体家族名：{family}   样式：{style}")
    print("  下一步：安装这个字体，再运行 python build_dict.py 生成 Rime 码表。")


if __name__ == "__main__":
    main()
