#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键替换占位标识：改写 logo/logo.svg 母版里的 symbol，再重导出全部引用它的文件。

母版只维护一份 <defs>；派生 SVG（logo-horizontal / logo-vertical / logo-mono /
logo-outlined / samples/*）全部由脚本重新生成。所以替换标识只改这一处，所有引用处
同步更新——这就是订单 AC1 要求的“可一键替换的组件”。

用法：
  python scripts/replace-logo.py --mark-file new-mark.svg --wordmark 示例会员空间平台
  python scripts/replace-logo.py --wordmark 示例会员空间平台 --dry-run
  python scripts/replace-logo.py --demo      # 在 .cache/replace-demo 副本里演示，不动交付物

选项：
  --mark-file PATH   新图形 SVG；取其 viewBox 与内部元素替换 #logo-mark
  --mono-mark-file   新单色图形 SVG；不传则 #logo-mark-mono 保持不变
  --wordmark TEXT    新文字标；按字符宽度重算横版/竖版/单色 viewBox
  --dry-run          只打印改动与新哈希，不落盘
  --no-rebuild       只改母版，不调用派生脚本
  --demo             复制仓库到 .cache/replace-demo 后演示完整替换流程
  --label TEXT       写入 docs/checks/replace-logo.log 的批次标签
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "logo" / "logo.svg"
LOG = ROOT / "docs" / "checks" / "replace-logo.log"
DEMO_MARK = ROOT / ".cache" / "demo-mark.svg"

ORDER = [
    "logo/logo.svg",
    "logo/logo-horizontal.svg",
    "logo/logo-vertical.svg",
    "logo/logo-mono.svg",
    "logo/logo-outlined.svg",
    "logo/exports/logo-horizontal@3x.png",
    "samples/poster-a2.svg",
    "samples/social-card-1080.svg",
    "samples/welcome-card-a5.svg",
]

# 近似字宽（em），只用于重算 viewBox 留白；真实排版以字体度量为准。
EM_CJK, EM_UPPER, EM_LOWER, EM_DIGIT, EM_SPACE, EM_PUNCT = 1.0, 0.68, 0.55, 0.62, 0.30, 0.35


def text_width_em(text: str) -> float:
    total = 0.0
    for ch in text:
        if ord(ch) > 0x2E7F:
            total += EM_CJK
        elif ch == " ":
            total += EM_SPACE
        elif ch.isdigit():
            total += EM_DIGIT
        elif ch.isupper():
            total += EM_UPPER
        elif ch.islower():
            total += EM_LOWER
        else:
            total += EM_PUNCT
    return total


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16] if path.exists() else "MISSING"


def span(src: str, sid: str) -> tuple[int, int]:
    s = src.find("<!-- SYMBOL:" + sid + ":START -->")
    e = src.find("<!-- SYMBOL:" + sid + ":END -->")
    if s < 0 or e < 0:
        raise SystemExit("母版中找不到 #" + sid + " 的 SYMBOL 标记")
    return s, e


def svg_inner(text: str) -> str:
    body = re.sub(r"<\?xml[^>]*\?>", "", text)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", body, re.S)
    return (m.group(1) if m else body).strip()


def read_viewbox(text: str) -> str:
    m = re.search(r'viewBox="([^"]+)"', text)
    return m.group(1).strip() if m else "0 0 64 64"


def replace_symbol(src: str, sid: str, viewbox: str, inner: str) -> str:
    s, e = span(src, sid)
    block = src[s:e]
    m = re.search(r"<symbol\b[^>]*>", block)
    if not m:
        raise SystemExit("符号 #" + sid + " 结构异常")
    head = m.group(0)
    new_head = re.sub(r'viewBox="[^"]*"', 'viewBox="' + viewbox + "\"", head, count=1)
    titles = re.findall(r"<title>.*?</title>", block, re.S)
    kept = "\n      " + titles[0] if titles else ""
    body = "\n      " + inner.replace("\n", "\n      ")
    new_block = "\n    " + new_head + kept + body + "\n    </symbol>\n    "
    return src[:s] + new_block + src[e:]


def replace_wordmark(src: str, sid: str, word: str) -> str:
    s, e = span(src, sid)
    block = src[s:e]
    m = re.search(r"(<text\b[^>]*>)([^<]*)(</text>)", block)
    if not m:
        raise SystemExit("#" + sid + " 中没有文字标 <text>")
    return src[:s] + block[: m.start(2)] + word + block[m.end(2):] + src[e:]


def num(value: str, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def resize(src: str, sid: str, min_w: int, pad: float, center_text: bool) -> tuple[str, int]:
    s, e = span(src, sid)
    block = src[s:e]
    sm = re.search(r"<symbol\b[^>]*>", block)
    vm = re.search(r'viewBox="([^"]*)"', sm.group(0))
    vb = [num(v) for v in vm.group(1).split()]
    tm = re.search(r"<text\b([^>]*)>([^<]*)</text>", block)
    if not tm:
        return src, 0
    attrs, word = tm.group(1), tm.group(2)
    fm = re.search(r'font-size="([\d.]+)"', attrs)
    lm = re.search(r'letter-spacing="(-?[\d.]+)"', attrs)
    xm = re.search(r'\bx="(-?[\d.]+)"', attrs)
    size = num(fm.group(1) if fm else "40", 40)
    spacing = num(lm.group(1) if lm else "0", 0)
    x = num(xm.group(1) if xm else "0", 0)
    width = text_width_em(word) * size + spacing * max(0, len(word) - 1)
    need = width + 2 * pad if center_text else x + width + pad
    new_w = max(min_w, int(need + 0.999))
    new_w += new_w % 2
    if new_w == int(vb[2]):
        return src, 0
    new_block = block.replace(vm.group(0), 'viewBox="0 0 %d %d"' % (new_w, int(vb[3])), 1)
    if center_text:
        new_block = new_block.replace('x="%d"' % int(x), 'x="%d"' % (new_w // 2), 1)
    return src[:s] + new_block + src[e:], new_w - int(vb[2])


def run(script: str) -> bool:
    path = ROOT / "scripts" / script
    if not path.exists():
        return False
    extra = ["--all"] if script == "render_png.py" else []
    p = subprocess.run([sys.executable, str(path), *extra], capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = (p.stdout or p.stderr).strip().splitlines()
    if p.returncode != 0:
        print("  ! " + script + " 失败: " + (p.stderr or p.stdout).strip()[:300])
        return False
    print("  + " + script + ": " + (tail[-1] if tail else "ok"))
    return True


def demo() -> int:
    if not DEMO_MARK.exists():
        raise SystemExit("缺少演示图形 " + str(DEMO_MARK))
    target = ROOT / ".cache" / "replace-demo"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns("replace-demo"))
    print("demo root: " + str(target))
    cmd = [
        sys.executable,
        str(target / "scripts" / "replace-logo.py"),
        "--mark-file", str(target / ".cache" / "demo-mark.svg"),
        "--wordmark", "示例会员空间平台",
        "--label", "demo",
    ]
    code = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace").returncode
    # 把副本里的演示日志并入交付仓库日志，作为 AC1「一键替换」的可复现证据
    demo_log = target / "docs" / "checks" / "replace-logo.log"
    if demo_log.exists():
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write("# demo run in .cache/replace-demo（副本演示，交付物未被修改）\n")
            fh.write(demo_log.read_text(encoding="utf-8"))
    return code


def main() -> int:
    ap = argparse.ArgumentParser(description="一键替换占位标识并重导出派生文件")
    ap.add_argument("--mark-file")
    ap.add_argument("--mono-mark-file")
    ap.add_argument("--wordmark")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-rebuild", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--label", default="manual")
    args = ap.parse_args()

    if args.demo:
        return demo()
    if not (args.mark_file or args.mono_mark_file or args.wordmark):
        ap.error("至少给出 --mark-file / --mono-mark-file / --wordmark 之一（或用 --demo）")

    src = LOGO.read_text(encoding="utf-8")
    before = {p: sha(ROOT / p) for p in ORDER}
    changes: list[str] = []

    if args.mark_file:
        text = Path(args.mark_file).read_text(encoding="utf-8")
        vb = read_viewbox(text)
        src = replace_symbol(src, "logo-mark", vb, svg_inner(text))
        changes.append("#logo-mark <- " + Path(args.mark_file).name + " (viewBox " + vb + ")")

    if args.mono_mark_file:
        text = Path(args.mono_mark_file).read_text(encoding="utf-8")
        vb = read_viewbox(text)
        src = replace_symbol(src, "logo-mark-mono", vb, svg_inner(text))
        changes.append("#logo-mark-mono <- " + Path(args.mono_mark_file).name)

    if args.wordmark:
        for sid in ("logo-horizontal", "logo-vertical", "logo-mono"):
            src = replace_wordmark(src, sid, args.wordmark)
        changes.append("文字标 -> " + args.wordmark + "（横版/竖版/单色 3 处）")

    src, dw_h = resize(src, "logo-horizontal", 396, 24, False)
    src, dw_v = resize(src, "logo-vertical", 288, 24, True)
    src, dw_m = resize(src, "logo-mono", 396, 24, False)
    if dw_h or dw_v or dw_m:
        changes.append("viewBox 重算: 横版 %+d px、竖版 %+d px、单色 %+d px" % (dw_h, dw_v, dw_m))

    for line in changes:
        print(" * " + line)

    if args.dry_run:
        print("[dry-run] 母版新 sha256(16) = " + hashlib.sha256(src.encode("utf-8")).hexdigest()[:16] + "（未写入）")
        return 0

    LOGO.write_text(src, encoding="utf-8")
    rebuilt: list[str] = []
    if not args.no_rebuild:
        print("重导出：")
        for script in ("build_logo_files.py", "build_samples.py", "build_outlined_logo.py", "render_png.py"):
            if run(script):
                rebuilt.append(script)

    after = {p: sha(ROOT / p) for p in ORDER}
    rows = []
    for p in ORDER:
        flag = "changed" if before[p] != after[p] else "same"
        rows.append("  %-40s %s -> %s  [%s]" % (p, before[p], after[p], flag))
    print("")
    print("sha256（前 16 位）before -> after")
    print("\n".join(rows))

    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("# " + datetime.now().isoformat(timespec="seconds") + " | " + args.label + " | " + "; ".join(changes) + "\n")
        fh.write("\n".join(rows) + "\n")
        fh.write("  rebuilt: " + (", ".join(rebuilt) if rebuilt else "none") + "\n")
    print("log -> " + str(LOG.relative_to(ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())