#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 layout/grid.json 现算 12 栏网格，生成 layout/poster-grid.svg 与 poster-grid-print.svg。

所有数值都从参数算出来，不手抄：安全边距 = 短边 × 6%，栏宽 = (内容宽 − 11 × 沟槽) / 12，
并输出复算式供核对。

用法: python scripts/gen_layout_grids.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRID = ROOT / "layout" / "grid.json"

STYLE = """  <style>
    .bg { fill: #F5F5F2; }
    .board { fill: #FFFFFF; }
    .col { fill: #E4572E; opacity: .10; }
    .guide { fill: none; stroke: #1F2A44; stroke-opacity: .55; stroke-width: 1; stroke-dasharray: 6 6; }
    .tick { stroke: #1F2A44; stroke-opacity: .35; stroke-width: 1; }
    .head { font-family: 'Noto Sans SC', 'Source Han Sans SC', Inter, sans-serif; font-size: 18px; font-weight: 600; fill: #1F2A44; }
    .sub { font-family: Inter, 'Noto Sans SC', sans-serif; font-size: 14px; fill: #6B7280; }
    .dim { font-family: Inter, monospace; font-size: 18px; fill: #1F2A44; }
    .dim-sm { font-family: Inter, monospace; font-size: 13px; fill: #1F2A44; }
    .legend { font-family: Inter, 'Noto Sans SC', monospace; font-size: 15px; fill: #1F2A44; }
  </style>"""


def num(value: float) -> str:
    text = ("%.1f" % value).rstrip("0").rstrip(".")
    return text if text else "0"


def metrics(cfg: dict) -> dict:
    w, h = float(cfg["width"]), float(cfg["height"])
    short = min(w, h)
    margin = round(short * cfg["margin_ratio"], 1)
    cols = int(cfg["columns"])
    gutter = float(cfg["gutter"])
    content_w = w - 2 * margin
    content_h = h - 2 * margin
    col_w = round((content_w - (cols - 1) * gutter) / cols, 1)
    check = col_w * cols + (cols - 1) * gutter
    return {
        "w": w, "h": h, "short": short, "margin": margin, "cols": cols,
        "gutter": gutter, "content_w": content_w, "content_h": content_h,
        "col_w": col_w, "check": check, "unit": cfg["unit"],
    }


def artboard(cfg: dict, m: dict, board_x: float, board_y: float) -> str:
    unit = m["unit"]
    canvas_w = board_x * 2 + m["w"]
    dim_y = board_y + m["h"] + 24
    legend_y = [dim_y + 28, dim_y + 50, dim_y + 72]
    canvas_h = legend_y[-1] + 20
    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append("<!-- 由 scripts/gen_layout_grids.py 按 layout/grid.json 现算生成，勿手工改数字。 -->")
    out.append('<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" role="img" aria-label="%s 12 栏网格">'
               % (num(canvas_w), num(canvas_h), num(canvas_w), num(canvas_h), cfg["name"]))
    out.append("  <title>%s · 12 栏网格（%s × %s %s）</title>" % (cfg["name"], num(m["w"]), num(m["h"]), unit))
    out.append(STYLE)
    out.append('  <rect class="bg" width="%s" height="%s"/>' % (num(canvas_w), num(canvas_h)))
    out.append('  <text class="head" x="%s" y="44">%s · 12 栏网格</text>' % (num(board_x), cfg["name"]))
    out.append('  <text class="sub" x="%s" y="68">画板 %s × %s %s · 安全边距 = 短边 %s × 6%% = %s %s · 沟槽 %s %s</text>'
               % (num(board_x), num(m["w"]), num(m["h"]), unit, num(m["short"]), num(m["margin"]), unit, num(m["gutter"]), unit))
    out.append('  <rect class="board" x="%s" y="%s" width="%s" height="%s"/>' % (num(board_x), num(board_y), num(m["w"]), num(m["h"])))

    x0 = board_x + m["margin"]
    y0 = board_y + m["margin"]
    step = m["col_w"] + m["gutter"]
    for i in range(m["cols"]):
        out.append('  <rect class="col" x="%s" y="%s" width="%s" height="%s"/>'
                   % (num(x0 + i * step), num(y0), num(m["col_w"]), num(m["content_h"])))
    out.append('  <rect class="guide" x="%s" y="%s" width="%s" height="%s"/>'
               % (num(x0), num(y0), num(m["content_w"]), num(m["content_h"])))
    tick_y1, tick_y2 = y0 - 6, y0
    for i in range(m["cols"]):
        left = x0 + i * step
        out.append('  <line class="tick" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (num(left), num(tick_y1), num(left), num(tick_y2)))
        right = left + m["col_w"]
        out.append('  <line class="tick" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (num(right), num(tick_y1), num(right), num(tick_y2)))

    label_y = y0 + 110
    col_label_x = x0 + m["col_w"] / 2 + 4
    gutter_label_x = x0 + m["col_w"] + m["gutter"] / 2 + 3
    out.append('  <text class="dim-sm" x="%s" y="%s" transform="rotate(-90 %s %s)">栏宽 %s</text>'
               % (num(col_label_x), num(label_y), num(col_label_x), num(label_y), num(m["col_w"])))
    out.append('  <text class="dim-sm" x="%s" y="%s" transform="rotate(-90 %s %s)">沟槽 %s</text>'
               % (num(gutter_label_x), num(label_y), num(gutter_label_x), num(label_y), num(m["gutter"])))

    out.append('  <text class="dim" x="%s" y="%s">内容区 %s × %s %s</text>'
               % (num(board_x), num(dim_y), num(m["content_w"]), num(m["content_h"]), unit))
    out.append('  <text class="legend" x="%s" y="%s">%d 栏 = %d × %s + %d × %s = %s %s</text>'
               % (num(board_x), num(legend_y[0]), m["cols"], m["cols"], num(m["col_w"]), m["cols"] - 1, num(m["gutter"]), num(m["check"]), unit))
    out.append('  <text class="legend" x="%s" y="%s">栏宽 = (内容宽 %s − %d × 沟槽 %s) / %d = %s %s</text>'
               % (num(board_x), num(legend_y[1]), num(m["content_w"]), m["cols"] - 1, num(m["gutter"]), m["cols"], num(m["col_w"]), unit))
    out.append('  <text class="legend" x="%s" y="%s">安全边距 = 短边 %s × 6%% = %s %s（四边相同）</text>'
               % (num(board_x), num(legend_y[2]), num(m["short"]), num(m["margin"]), unit))
    out.append("</svg>")
    out.append("")
    return "\n".join(out)


def main() -> int:
    data = json.loads(GRID.read_text(encoding="utf-8"))
    for cfg in data["layouts"]:
        m = metrics(cfg)
        board_x = 80 if m["w"] > 800 else 40
        svg = artboard(cfg, m, board_x, 110)
        out = ROOT / "layout" / cfg["artboard"]
        out.write_text(svg, encoding="utf-8")
        print("grid   %-24s %s × %s %s  边距 %s  栏宽 %s  复算 %s"
              % (cfg["artboard"], num(m["w"]), num(m["h"]), m["unit"], num(m["margin"]), num(m["col_w"]), num(m["check"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())