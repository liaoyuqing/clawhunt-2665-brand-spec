#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 colors/palette.json 生成 colors.json、colors.csv 与 palette.svg。

- RGB: 由 HEX 直接解析；
- CMYK: 无 ICC 的朴素换算（见 cmyk_formula），同时保留一位小数的精确值；
- 对比度: WCAG 2.1 相对亮度公式，脚本可复算，结果与文档表格一致。

用法: python scripts/gen_color_assets.py
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "colors" / "palette.json"
OUT_JSON = ROOT / "colors" / "colors.json"
OUT_CSV = ROOT / "colors" / "colors.csv"
OUT_SVG = ROOT / "colors" / "palette.svg"

CMYK_FORMULA = (
    "K = 1 - max(R',G',B')；C = (1-R'-K)/(1-K)；M = (1-G'-K)/(1-K)；Y = (1-B'-K)/(1-K)，"
    "其中 R'=R/255 等；为无 ICC 的朴素换算，K=1 时 C=M=Y=0。"
)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_cmyk(rgb: tuple[int, int, int]) -> tuple[float, float, float, float]:
    r, g, b = (v / 255.0 for v in rgb)
    k = 1.0 - max(r, g, b)
    if k >= 0.999999:
        return 0.0, 0.0, 0.0, 100.0
    return tuple(round(x * 100.0, 1) for x in (
        (1 - r - k) / (1 - k),
        (1 - g - k) / (1 - k),
        (1 - b - k) / (1 - k),
        k,
    ))


def _lin(c: int) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return round((hi + 0.05) / (lo + 0.05), 2)


def level(ratio: float) -> str:
    if ratio >= 7.0:
        return "AAA"
    if ratio >= 4.5:
        return "AA"
    if ratio >= 3.0:
        return "AA-large"
    return "fail"


def build_json(palette: dict) -> dict:
    by_key = {}
    colors = []
    for c in palette["colors"]:
        rgb = hex_to_rgb(c["hex"])
        exact = rgb_to_cmyk(rgb)
        entry = {
            "key": c["key"],
            "name_zh": c["name_zh"],
            "hex": c["hex"],
            "rgb": {"r": rgb[0], "g": rgb[1], "b": rgb[2]},
            "rgb_css": "rgb(%d, %d, %d)" % rgb,
            "cmyk": {k: int(round(v)) for k, v in zip("cmyk", exact)},
            "cmyk_exact": {k: v for k, v in zip("cmyk", exact)},
            "cmyk_css": "cmyk(%d%%, %d%%, %d%%, %d%%)" % tuple(int(round(v)) for v in exact),
            "role": c["role"],
            "usage": c["usage"],
            "usage_short": c.get("usage_short", c["usage"][:12]),
        }
        by_key[c["key"]] = entry
        colors.append(entry)
    # 纯白不属品牌色，仅用于对比度组合与导出底色
    by_key["white"] = {"key": "white", "name_zh": "纯白", "hex": "#FFFFFF", "rgb": {"r": 255, "g": 255, "b": 255}}

    pairs = []
    for i, p in enumerate(palette["pairs"], start=1):
        fg, bg = by_key[p["fg"]], by_key[p["bg"]]
        ratio = contrast(hex_to_rgb(fg["hex"]), hex_to_rgb(bg["hex"]))
        pairs.append({
            "id": "P%d" % i,
            "label": p["label"],
            "fg": p["fg"],
            "bg": p["bg"],
            "fg_hex": fg["hex"],
            "bg_hex": bg["hex"],
            "ratio": ratio,
            "level": level(ratio),
            "body_text_ok": ratio >= 4.5,
            "usage": p["usage"],
        })

    return {
        "meta": {
            "name": palette["meta"]["name"],
            "version": palette["meta"]["version"],
            "source": "colors/palette.json",
            "generator": "scripts/gen_color_assets.py",
            "cmyk_method": "naive-rgb-to-cmyk",
            "cmyk_formula": CMYK_FORMULA,
            "cmyk_disclaimer": "无 ICC 配置下的换算值，印刷前须由印厂按实际纸墨与 ICC 打样校准；本表不可直接当作印厂最终分色值。",
            "contrast_method": "WCAG 2.1：L = 0.2126R + 0.7152G + 0.0722B（sRGB 线性化后），对比度 = (L1+0.05)/(L2+0.05)，L1 为较亮色。",
            "contrast_threshold": {"body_text": 4.5, "large_text": 3.0, "graphics": 3.0},
            "print_notes": palette["print_notes"],
        },
        "colors": colors,
        "contrast_pairs": pairs,
    }


def build_csv(doc: dict) -> str:
    lines = ["key,name_zh,role,hex,r,g,b,c,m,y,k,usage"]
    for c in doc["colors"]:
        if c["key"] == "white":
            continue
        k = c["cmyk"]
        lines.append(",".join([
            c["key"], c["name_zh"], c["role"], c["hex"],
            str(c["rgb"]["r"]), str(c["rgb"]["g"]), str(c["rgb"]["b"]),
            str(k["c"]), str(k["m"]), str(k["y"]), str(k["k"]),
            '"' + c["usage"] + '"',
        ]))
    return "\n".join(lines) + "\n"


def build_svg(doc: dict) -> str:
    colors = [c for c in doc["colors"] if c["key"] != "white"]
    card_w, card_h, gap = 208, 300, 24
    width = 40 * 2 + card_w * 5 + gap * 4
    height = 40 + 28 + 20 + card_h + 40
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- 由 scripts/gen_color_assets.py 生成，勿手工编辑。 -->",
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="会员空间平台色板">' % (width, height, width, height),
        "  <title>会员空间平台色板（5 色，含 HEX / RGB / CMYK）</title>",
        '  <rect width="%d" height="%d" fill="#FFFFFF"/>' % (width, height),
        '  <text x="40" y="52" font-family="Inter, \'Noto Sans SC\', sans-serif" font-size="20" font-weight="600" fill="#1F2A44">色板 · Palette v1.0</text>',
        '  <text x="40" y="76" font-family="Inter, \'Noto Sans SC\', sans-serif" font-size="12" fill="#6B7280">CMYK 为无 ICC 朴素换算值，印刷以打样为准</text>',
    ]
    for i, c in enumerate(colors):
        x = 40 + i * (card_w + gap)
        y = 108
        k = c["cmyk"]
        r = c["rgb"]
        parts += [
            '  <rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="#FFFFFF" stroke="#E5E5E5"/>' % (x, y, card_w, card_h),
            '  <rect x="%d" y="%d" width="%d" height="150" rx="6" fill="%s"/>' % (x, y, card_w, c["hex"]),
            '  <rect x="%d" y="%d" width="%d" height="10" fill="%s"/>' % (x, y + 140, card_w, c["hex"]),
            '  <text x="%d" y="%d" font-family="Inter, \'Noto Sans SC\', sans-serif" font-size="15" font-weight="600" fill="#1F2A44">%s %s</text>' % (x + 16, y + 182, c["name_zh"], c["role"]),
            '  <text x="%d" y="%d" font-family="Inter, monospace" font-size="13" fill="#1F2A44">%s</text>' % (x + 16, y + 206, c["hex"]),
            '  <text x="%d" y="%d" font-family="Inter, monospace" font-size="11" fill="#6B7280">RGB %d, %d, %d</text>' % (x + 16, y + 228, r["r"], r["g"], r["b"]),
            '  <text x="%d" y="%d" font-family="Inter, monospace" font-size="11" fill="#6B7280">CMYK %d%% %d%% %d%% %d%%</text>' % (x + 16, y + 248, k["c"], k["m"], k["y"], k["k"]),
            '  <text x="%d" y="%d" font-family="Inter, \'Noto Sans SC\', sans-serif" font-size="11" fill="#6B7280">%s</text>' % (x + 16, y + 272, c["usage_short"]),
        ]
    parts.append("</svg>")
    parts.append("")
    return "\n".join(parts)


def main() -> int:
    palette = json.loads(SRC.read_text(encoding="utf-8"))
    doc = build_json(palette)
    OUT_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_CSV.write_text(build_csv(doc), encoding="utf-8")
    OUT_SVG.write_text(build_svg(doc), encoding="utf-8")
    ok = sum(1 for p in doc["contrast_pairs"] if p["body_text_ok"])
    n = len([c for c in doc["colors"] if c["key"] != "white"])
    print("colors: %d swatches, %d contrast pairs, %d >= 4.5:1" % (n, len(doc["contrast_pairs"]), ok))
    for p in doc["contrast_pairs"]:
        print("  %s %-16s %6.2f %-9s body=%s" % (p["id"], p["label"], p["ratio"], p["level"], p["body_text_ok"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())