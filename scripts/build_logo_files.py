#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 logo/logo.svg 母版派生三个单独组合的独立 SVG 文件。

母版中的 <defs> 段（含 5 个 symbol）被原样复制进每个派生文件，页面里只保留一个 <use>，
因此派生文件可独立打开、可独立交付，也便于 replace-logo.py 在替换后统一重导出。
用法: python scripts/build_logo_files.py
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "logo" / "logo.svg"

VARIANTS = {
    "logo-horizontal": {"file": "logo-horizontal.svg", "color": "#1F2A44", "title": "会员空间平台 · 横版组合"},
    "logo-vertical": {"file": "logo-vertical.svg", "color": "#1F2A44", "title": "会员空间平台 · 竖版组合"},
    "logo-mono": {"file": "logo-mono.svg", "color": "#000000", "title": "会员空间平台 · 单色组合"},
}


def symbol_box(defs: str, symbol_id: str) -> tuple[int, int]:
    """画板尺寸跟随母版 symbol 的 viewBox，替换标识后无需改本脚本。"""
    m = re.search(r'<symbol id="' + re.escape(symbol_id) + r'"[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', defs)
    if not m:
        raise SystemExit("母版中找不到 #" + symbol_id + " 的 viewBox")
    return int(float(m.group(1))), int(float(m.group(2)))


def extract_defs(src: str) -> str:
    m = re.search(r"<defs>.*?</defs>", src, re.S)
    if not m:
        raise SystemExit("logo.svg 中未找到 <defs> 段")
    return m.group(0)


def build(defs: str, symbol_id: str, meta: dict) -> str:
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- 由 scripts/build_logo_files.py 从 logo/logo.svg 派生，请勿手工编辑；改母版后重跑脚本。 -->",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{meta["w"]}" height="{meta["h"]}" '
        f'viewBox="0 0 {meta["w"]} {meta["h"]}" role="img" aria-label="{meta["title"]}">',
        f'  <title>{meta["title"]}</title>',
        defs,
        f'  <use href="#{symbol_id}" x="0" y="0" width="{meta["w"]}" height="{meta["h"]}" color="{meta["color"]}"/>',
        "</svg>",
        "",
    ])


def main() -> int:
    src = LOGO.read_text(encoding="utf-8")
    defs = extract_defs(src)
    written = []
    for symbol_id, meta in VARIANTS.items():
        out = LOGO.parent / meta["file"]
        w, h = symbol_box(defs, symbol_id)
        out.write_text(build(defs, symbol_id, {**meta, "w": w, "h": h}), encoding="utf-8")
        written.append(out.name)
    print("derived:", ", ".join(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())