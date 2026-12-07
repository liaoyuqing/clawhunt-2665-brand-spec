#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 logo/logo.svg 中的文字标转成路径，生成 logo/logo-outlined.svg（无字体环境备用）。

母版 logo.svg 保持 <text>（文字不转曲）；本脚本只在派生文件里做轮廓化，
字形取自 Noto Sans SC Bold（OFL），需要先运行 scripts/fetch_fonts.py 生成静态字重。

用法: python scripts/fetch_fonts.py && python scripts/build_outlined_logo.py
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "logo" / "logo.svg"
OUT = ROOT / "logo" / "logo-outlined.svg"
FONT_DIR = ROOT / ".cache" / "fonts"
DEFAULT_WORDMARK = "会员空间平台"
TEXT_RE = None  # 由 main() 按母版实际文字标构造


def parse_attrs(s: str) -> dict:
    out = {}
    for m in re.finditer(r'([a-zA-Z-]+)="([^"]*)"', s):
        out[m.group(1)] = m.group(2)
    return out


def outline(font, attrs: dict, wordmark: str) -> str:
    from fontTools.pens.svgPathPen import SVGPathPen

    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm
    size = float(attrs.get("font-size", 40))
    spacing = float(attrs.get("letter-spacing", 0))
    x = float(attrs.get("x", 0))
    y = float(attrs.get("y", 0))
    anchor = attrs.get("text-anchor", "start")
    scale = size / upm
    spacing_units = spacing / scale

    glyphs = font.getGlyphSet()
    pieces = []
    offsets = []
    pen_x = 0.0
    for ch in wordmark:
        name = cmap[ord(ch)]
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        pieces.append((pen_x, pen.getCommands()))
        offsets.append(pen_x)
        pen_x += hmtx[name][0] + spacing_units
    advance = pen_x - spacing_units  # 末字不加字距，与 SVG text-anchor 的算法一致
    start = x - advance * scale / 2 if anchor == "middle" else x

    body = []
    for ox, d in pieces:
        body.append(f'      <path transform="translate({ox:.3f} 0)" d="{d}"/>')
    return "\n".join([
        f'      <g transform="translate({start:.3f} {y:.3f}) scale({scale:.6f} {-scale:.6f})" fill="currentColor">',
        *body,
        "      </g>",
    ])


def main() -> int:
    if not (FONT_DIR / "NotoSansSC-Bold.ttf").exists():
        raise SystemExit("缺少 .cache/fonts/NotoSansSC-Bold.ttf，请先运行 python scripts/fetch_fonts.py")
    from fontTools.ttLib import TTFont

    src = LOGO.read_text(encoding="utf-8")
    defs = re.search(r"<defs>.*?</defs>", src, re.S).group(0)
    # 文字标与画板尺寸都从母版读取，替换标识后无需改本脚本
    wm = re.search(r'<symbol id="logo-horizontal"[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)".*?<text [^>]*>([^<]*)</text>', defs, re.S)
    if not wm:
        raise SystemExit("母版 logo-horizontal 中找不到文字标")
    global TEXT_RE
    WORDMARK = wm.group(3)
    TEXT_RE = re.compile(r"<text ([^>]*)>" + re.escape(WORDMARK) + r"</text>")
    art_w, art_h = int(float(wm.group(1))), int(float(wm.group(2)))
    fonts = {
        400: TTFont(str(FONT_DIR / "NotoSansSC-Regular.ttf")),
        700: TTFont(str(FONT_DIR / "NotoSansSC-Bold.ttf")),
    }

    def repl(m: re.Match) -> str:
        attrs = parse_attrs(m.group(1))
        weight = int(float(attrs.get("font-weight", 400)))
        font = fonts[700 if weight >= 600 else 400]
        outlined = outline(font, attrs, WORDMARK)
        return outlined

    defs_out, n = TEXT_RE.subn(repl, defs)
    if n != 3:
        raise SystemExit(f"预期替换 3 处文字标，实际 {n} 处")

    out = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- 由 scripts/build_outlined_logo.py 从 logo/logo.svg 生成：文字标已轮廓化为 path，不依赖字体。 -->",
        "<!-- 母版 logo.svg 保留 text；本文件仅用于无字体环境（印刷厂、第三方预览、旧版工具链）。 -->",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{art_w}" height="{art_h}" viewBox="0 0 {art_w} {art_h}" role="img" aria-label="{WORDMARK} · 横版组合（文字已转曲）">',
        f"  <title>{WORDMARK} · 横版组合（文字已转曲）</title>",
        defs_out,
        f'  <use href="#logo-horizontal" x="0" y="0" width="{art_w}" height="{art_h}" color="#1F2A44"/>',
        "</svg>",
        "",
    ])
    OUT.write_text(out, encoding="utf-8")
    print(f"outlined -> {OUT.relative_to(ROOT)}  ({OUT.stat().st_size} bytes, 3 处文字标已转曲)")
    return 0


if __name__ == "__main__":
    sys.exit(main())