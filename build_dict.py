#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据 alphabet.csv 生成 Rime 输入方案的码表和 schema 模板。

用法：
    python build_dict.py            # 输出 dist/<rime_schema_id>.dict.yaml 和 .schema.yaml

说明：
- 基础字母（form 不是 mark，且填了 codepoint + input）各自成条，例如 `a -> 字形a`。
- 组合附标（form=mark）也填 codepoint + input。脚本会为「基础字母 + 附标」自动生成
  组合条目：输出 = 基础字形 + 附标字形，编码 = 基础码 + 附标码。
  例如基础 `a`（码 a）+ 附标 `acute`（码 1）=> 编码 `a1` 输出 a+acute 两个字符。
- 附标行可用 targets 限定只贴在哪些字母上（写 letter 或 glyph 名，逗号/空格分隔；
  留空或 `*` 表示所有基础字母）。
- max_marks_per_base（config.json）控制一个字母最多叠几个附标，默认 1。
- 还没画的字形（glyphs/ 下没有同名 .svg）会被跳过并提示。

注意：码表里的字形是真实的 PUA 字符，文件必须保存为 UTF-8。
"""
import csv
import itertools
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
GLYPH_DIR = os.path.join(ROOT, "glyphs")
DIST_DIR = os.path.join(ROOT, "dist")
CONFIG_PATH = os.path.join(ROOT, "config.json")
ALPHABET_PATH = os.path.join(ROOT, "alphabet.csv")


def load_config():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_rows():
    rows = []
    seen = set()
    with open(ALPHABET_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, raw in enumerate(reader, start=2):
            r = {(k or "").strip(): (v or "").strip() for k, v in raw.items()}
            glyph = r.get("glyph", "")
            if not glyph:
                continue
            if glyph in seen:
                print(f"[错误] alphabet.csv 第 {line_no} 行：字形名重复 {glyph!r}", file=sys.stderr)
                sys.exit(1)
            seen.add(glyph)
            cp_raw = r.get("codepoint", "")
            cp = None
            if cp_raw:
                try:
                    cp = int(cp_raw.upper().replace("U+", "").replace("0X", ""), 16)
                except ValueError:
                    print(f"[错误] {glyph}: codepoint 不是十六进制：{cp_raw!r}", file=sys.stderr)
                    sys.exit(1)
                if not (0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0x10FFFD):
                    print(f"[错误] {glyph}: U+{cp:04X} 不在 PUA 私用区", file=sys.stderr)
                    sys.exit(1)
            rows.append({
                "glyph": glyph,
                "cp": cp,
                "letter": r.get("letter", ""),
                "form": r.get("form", "").lower(),
                "input": r.get("input", ""),
                "targets": r.get("targets", ""),
                "note": r.get("note", ""),
                "line": line_no,
                "drawn": os.path.exists(os.path.join(GLYPH_DIR, glyph + ".svg")),
            })
    return rows


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_dict_yaml(entries, schema_id):
    lines = [
        "# 由 build_dict.py 根据 alphabet.csv 自动生成",
        "---",
        f"name: {q(schema_id)}",
        'version: "0.1"',
        "sort: original",
        "use_preset_vocabulary: false",
        "columns:",
        "  - text",
        "  - code",
        "...",
        "",
    ]
    for e in entries:
        if "\t" in e["char"] or "\n" in e["char"] or "\t" in e["code"] or "\n" in e["code"]:
            continue
        lines.append(f"{e['char']}\t{e['code']}")
    return "\n".join(lines) + "\n"


def build_schema_yaml(cfg, entries, schema_id, family):
    codes = "".join(sorted({ch for e in entries for ch in e["code"]}))
    alphabet = codes.replace("'", "''")
    lines = [
        "# 由 build_dict.py 根据 alphabet.csv 自动生成",
        "# encoding: utf-8",
        "schema:",
        f"  name: {q(family)}",
        f"  schema_id: {q(schema_id)}",
        "  author:",
        '    - "conlang-kit"',
        "  description: |",
        f"    {family} 输入方案",
        "  version: 0.1",
        "",
        "switches:",
        "  - name: ascii_mode",
        "    reset: 0",
        "    states: [ 中, 英 ]",
        "",
        "engine:",
        "  processors:",
        "    - key_binder",
        "    - speller",
        "    - selector",
        "    - navigator",
        "    - express_editor",
        "  segmentors:",
        "    - abc_segmentor",
        "    - fallback_segmentor",
        "  translators:",
        "    - echo_translator",
        "    - table_translator",
        "  filters:",
        "    - uniquifier",
        "",
        "speller:",
        f"  alphabet: '{alphabet}'",
        "  auto_select: true",
        "",
        "translator:",
        "  enable_encoder: false",
        "  encode_commit_history: false",
        "  enable_completion: true",
        "  enable_sentence: false",
        "  enable_user_dict: false",
        f"  dictionary: {q(schema_id)}",
        "",
        "menu:",
        "  page_size: 9",
        "",
        "style:",
        "  horizontal: true",
        f"  font_face: {q(family)}",
        f"  candidate_font: {q(family)}",
        "",
    ]
    return "\n".join(lines)


def main():
    cfg = load_config()
    rows = load_rows()
    max_marks = cfg.get("max_marks_per_base", 1)
    try:
        max_marks = int(max_marks)
    except (TypeError, ValueError):
        max_marks = 1
    max_marks = max(0, max_marks)

    bases = [r for r in rows if r["form"] != "mark" and r["cp"] is not None and r["input"]]
    marks = [r for r in rows if r["form"] == "mark" and r["cp"] is not None and r["input"]]

    undrawn = [r["glyph"] for r in bases + marks if not r["drawn"]]
    if undrawn:
        print(f"[提示] 以下字形还没画（glyphs/ 下缺 svg），不会进码表：{', '.join(undrawn)}")
    bases = [r for r in bases if r["drawn"]]
    marks = [r for r in marks if r["drawn"]]

    if not bases:
        print("没有可用的基础字母（需要已画好的 glyph + codepoint + input）。", file=sys.stderr)
        sys.exit(1)
    if marks and max_marks == 0:
        print("[提示] max_marks_per_base = 0，不生成任何组合条目")
        marks = []

    entries = []
    for b in bases:
        base_char = chr(b["cp"])
        entries.append({"char": base_char, "code": b["input"], "kind": "base", "glyph": b["glyph"]})

        allowed = []
        for m in marks:
            t = m["targets"].strip()
            if t in ("", "*", "all", "ALL"):
                allowed.append(m)
            else:
                tokens = [x for x in re.split(r"[,\s]+", t) if x]
                if b["letter"] in tokens or b["glyph"] in tokens:
                    allowed.append(m)
        if not allowed:
            continue
        for k in range(1, min(max_marks, len(allowed)) + 1):
            for combo in itertools.combinations(allowed, k):
                char = base_char + "".join(chr(m["cp"]) for m in combo)
                code = b["input"] + "".join(m["input"] for m in combo)
                entries.append({
                    "char": char, "code": code, "kind": "base+mark",
                    "glyph": b["glyph"] + "+" + "+".join(m["glyph"] for m in combo),
                })

    # 检查重复输入码
    seen_codes = {}
    for e in entries:
        if e["code"] in seen_codes:
            print(f"[警告] 输入码 {e['code']!r} 重复：{seen_codes[e['code']]} 与 {e['glyph']}（候选里会重码）", file=sys.stderr)
        seen_codes[e["code"]] = e["glyph"]

    schema_id = cfg.get("rime_schema_id", "mylang")
    family = cfg.get("family", "MyLang")
    os.makedirs(DIST_DIR, exist_ok=True)

    dict_path = os.path.join(DIST_DIR, schema_id + ".dict.yaml")
    schema_path = os.path.join(DIST_DIR, schema_id + ".schema.yaml")
    with open(dict_path, "w", encoding="utf-8") as f:
        f.write(build_dict_yaml(entries, schema_id))
    with open(schema_path, "w", encoding="utf-8") as f:
        f.write(build_schema_yaml(cfg, entries, schema_id, family))

    n_base = sum(1 for e in entries if e["kind"] == "base")
    n_combo = len(entries) - n_base
    print(f"完成：{dict_path}")
    print(f"完成：{schema_path}")
    print(f"  基础字母 {n_base} 个，附标 {len(marks)} 个，组合条目 {n_combo} 个，共 {len(entries)} 条")
    print("部署：把这两个 yaml 拷到 Rime 用户文件夹，在 default.custom.yaml 的")
    print(f"schema_list 里加一行 `- schema: {schema_id}`，重新部署；并把候选字体设为 {family}。")


if __name__ == "__main__":
    main()
