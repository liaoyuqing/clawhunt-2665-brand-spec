#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 logo/logo.svg 的 <defs> 注入样例模板，生成 samples 下的三个物料样例。

样例只写 <use href="#logo-xxx"/>，不复制标识本体，因此替换标识后重跑本脚本，
所有引用它的样例一起更新——这就是“一键替换”的落地方式。

用法: python scripts/build_samples.py
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "logo" / "logo.svg"
SHAPES = ROOT / "shapes" / "shapes.svg"
TPL_DIR = ROOT / "samples" / "_templates"
OUT_DIR = ROOT / "samples"


def main() -> int:
    src = MASTER.read_text(encoding="utf-8")
    m = re.search(r"<defs>.*?</defs>", src, re.S)
    if not m:
        raise SystemExit("logo.svg 缺少 <defs>")
    defs = m.group(0)
    shapes_src = SHAPES.read_text(encoding="utf-8")
    sm = re.search(r"<defs>.*?</defs>", shapes_src, re.S)
    shapes = sm.group(0) if sm else ""
    count = 0
    for tpl in sorted(TPL_DIR.glob("*.svg.tpl")):
        text = tpl.read_text(encoding="utf-8")
        if "{{DEFS}}" not in text:
            raise SystemExit(f"{tpl.name} 缺少 {{{{DEFS}}}} 占位")
        out_text = text.replace("{{SHAPES}}", shapes).replace("{{DEFS}}", defs)
        if '<use href="#logo-' not in out_text:
            raise SystemExit(f"{tpl.name} 没有引用任何 logo symbol")
        out = OUT_DIR / tpl.name.replace(".tpl", "")
        out.write_text(out_text, encoding="utf-8")
        print(f"sample  {out.name}  ({out.stat().st_size} bytes)")
        count += 1
    print(f"samples: {count} written from {MASTER.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())