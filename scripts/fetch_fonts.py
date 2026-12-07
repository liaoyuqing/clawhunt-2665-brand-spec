#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载并实例化本规范使用的两款开源字体（构建期用，不随仓库分发字体二进制）。

上游只提供可变字体（variable font），而 ReportLab 嵌入与像素比对需要静态字重，
因此这里用 fontTools.varLib.instancer 生成 400/700 两个静态实例。

输出目录: .cache/fonts/
  NotoSansSC-Regular.ttf / NotoSansSC-Bold.ttf
  Inter-Regular.ttf / Inter-SemiBold.ttf / Inter-Bold.ttf

用法: python scripts/fetch_fonts.py [--force]
校验: 下载完成后比对 SHA-256（写死在下方，来源为 google/fonts 主干的同名文件）。
"""
from __future__ import annotations
import argparse
import hashlib
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "fonts"

SOURCES = {
    "NotoSansSC-VF.ttf": {
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf",
        "sha256": "a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da",
        "size": 17772300,
    },
    "Inter-VF.ttf": {
        "url": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf",
        "sha256": "29160a80ff49ddcab2c97711247e08b1fab27a484a329ce8b813d820dc559031",
        "size": 876576,
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _fetch(url: str, dest: Path) -> None:
    """优先用 curl（部分网络对 urllib 的 TLS 握手不友好），失败再退回 urllib。"""
    curl = shutil.which("curl")
    if curl:
        proc = subprocess.run(
            [curl, "-sSL", "--max-time", "180", "-o", str(dest), url],
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0 and dest.exists() and dest.stat().st_size > 0:
            return
        print(f"curl 失败(rc={proc.returncode})，改用 urllib: {proc.stderr.strip()[:160]}")
    with urllib.request.urlopen(url, timeout=180) as resp:
        dest.write_bytes(resp.read())


def download(name: str, meta: dict, force: bool) -> Path:
    dest = CACHE / name
    if dest.exists() and not force:
        if sha256(dest) == meta["sha256"]:
            print(f"cached  {name}  sha256 ok")
            return dest
        print(f"stale   {name}  sha256 不匹配，重新下载")
    CACHE.mkdir(parents=True, exist_ok=True)
    print(f"fetch   {meta['url']}")
    _fetch(meta["url"], dest)
    got = sha256(dest)
    if got != meta["sha256"]:
        dest.unlink(missing_ok=True)
        raise SystemExit(f"{name} SHA-256 不符: {got} != {meta['sha256']}")
    print(f"ok      {name}  {dest.stat().st_size} bytes  sha256 ok")
    return dest


def instantiate(src: Path, out: Path, axes: dict, force: bool) -> None:
    if out.exists() and not force and out.stat().st_mtime >= src.stat().st_mtime:
        print(f"cached  {out.name}")
        return
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    font = TTFont(str(src))
    inst = instancer.instantiateVariableFont(font, axes, inplace=False, updateFontNames=True)
    style = out.stem.split("-", 1)[1] if "-" in out.stem else "Regular"
    base_name = out.stem.split("-", 1)[0]
    family = {"NotoSansSC": "Noto Sans SC", "Inter": "Inter"}.get(base_name, base_name)
    # 明确改写 name 表：实例化后内部名仍可能残留 "Thin"，会让 PDF 里出现 NotoSansSC-Thin 这类误导性字重名
    for rec in list(inst["name"].names):
        if rec.nameID in (1, 2, 4, 6, 16, 17, 21, 22):
            inst["name"].removeNames(rec.nameID, rec.platformID, rec.platEncID, rec.langID)
    pairs = [
        (1, family),
        (2, style),
        (4, family + " " + style),
        (6, base_name + "-" + style),
        (16, family),
        (17, style),
    ]
    for name_id, value in pairs:
        inst["name"].setName(value, name_id, 3, 1, 0x409)
        inst["name"].setName(value, name_id, 1, 0, 0)
    inst.save(str(out))
    print(f"build   {out.name}  axes={axes}  style={style}  {out.stat().st_size} bytes")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--from-dir", help="离线模式：从该目录读取 NotoSansSC-VF.ttf / Inter-VF.ttf")
    a = ap.parse_args()
    if a.from_dir:
        src = Path(a.from_dir)
        CACHE.mkdir(parents=True, exist_ok=True)
        for name, meta in SOURCES.items():
            shutil.copy2(src / name, CACHE / name)
            got = sha256(CACHE / name)
            if got != meta["sha256"]:
                raise SystemExit(f"{name} SHA-256 不符: {got}")
            print(f"copy    {name}  sha256 ok")
        noto = CACHE / "NotoSansSC-VF.ttf"
        inter = CACHE / "Inter-VF.ttf"
    else:
        noto = download("NotoSansSC-VF.ttf", SOURCES["NotoSansSC-VF.ttf"], a.force)
        inter = download("Inter-VF.ttf", SOURCES["Inter-VF.ttf"], a.force)
    instantiate(noto, CACHE / "NotoSansSC-Regular.ttf", {"wght": 400}, a.force)
    instantiate(noto, CACHE / "NotoSansSC-Bold.ttf", {"wght": 700}, a.force)
    instantiate(inter, CACHE / "Inter-Regular.ttf", {"wght": 400, "opsz": 14}, a.force)
    instantiate(inter, CACHE / "Inter-SemiBold.ttf", {"wght": 600, "opsz": 14}, a.force)
    instantiate(inter, CACHE / "Inter-Bold.ttf", {"wght": 700, "opsz": 14}, a.force)
    print(f"fonts ready in {CACHE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())