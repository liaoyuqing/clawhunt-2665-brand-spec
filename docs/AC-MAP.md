# AC 对照表（评审用）

本文件把 5 条验收标准逐条映射到仓库内的文件与 `scripts/verify_spec.py` 的断言，便于直接抽查。全部 24 条断言可通过一条命令复跑（只需 Python 标准库，不联网、不需要字体）：

```bash
python scripts/verify_spec.py    # 24/24 PASS，末行 SPEC_CHECK_OK，退出码 0
```

| AC | 产物 | 断言（verify_spec.py） | 说明 |
| --- | --- | --- | --- |
| AC1 标识 3 组合 + 一键替换 | `logo/logo.svg`（5 个 symbol + 示例页） | `AC1 母版存在`、`AC1 三种组合`、`AC1 页面以 use 引用而非复制本体`（7 处）、`AC1 use 引用全部可解析`（45 处）、`AC1 一键替换脚本`、`AC1 替换前后哈希留痕`（9 行） | 三个组合为 logo-horizontal 396×96、logo-vertical 288×200、logo-mono 396×96，全部以 `<use>` 引用；`scripts/replace-logo.py` 改母版后重算 viewBox 并串跑派生脚本 |
| AC2 5 色三套值 + ≥4 组 4.5:1 | `colors/colors.json`、`colors/colors.csv`、`colors/palette.svg` | `AC2 五色齐全`、`AC2 每色 HEX/RGB/CMYK 三值齐全且自洽`（5×3）、`AC2 对比度声明与 WCAG 复算一致`（10 组）、`AC2 正文可用组合 ≥ 4`（7 组：13.05/10.53/14.26/10.53/13.05/14.26/4.83）、`AC2 CSV 与 JSON 同源同值` | CMYK 为无 ICC 朴素换算，已在文档 3.2 节声明并给打样校准要求 |
| AC3 开源字体 + 授权文件 + 4 级字号 | `typography/tokens.json`、`tokens.css`、`typography/fonts/licenses/OFL-NotoSansSC.txt`、`OFL-Inter.txt` | `AC3 中文黑体 + 西文无衬线各一款`、`AC3 授权文件为 OFL 1.1 原文`（2 份）、`AC3 四级字号`（48/32/20/14px）、`AC3 字号阶梯递减且互不重复`、`AC3 相邻级差在 1.3–1.8 之间`、`AC3 CSS 变量覆盖四级` | 字体二进制不入库（OFL 允许随使用者获取），授权原文随仓库分发 |
| AC4 ≥6 个可编辑矢量图形 | `shapes/shapes.svg`、`shapes/shapes.manifest.json` | `AC4 辅助图形 ≥ 6`（8 个 symbol）、`AC4 全部为可编辑矢量元素`（path/circle/rect/polygon，颜色走 currentColor）、`AC4 图形用途清单`（8 条）、`AC4 清单标注可编辑矢量` | 四分之一弧线、点阵、斜切条、嵌套框、轨道点、角标、三角堆叠、胶囊排 |
| AC5 无真实品牌/企业标识/肖像 | 全仓库 | `AC5 真实品牌名/人名 0 命中`（88 个黑名单词扫 37 个文本文件）、`AC5 仓库无位图肖像/照片`（0 个 jpg/gif/bmp/tiff）、`AC5 SVG 未嵌入位图` | 黑名单以 base64 存放，避免扫描器自身命中；另附人工复核 |

## 证据文件

- `docs/checks/verify_spec.log`：24 条断言的原始输出（含每条的实际数值）。
- `docs/checks/replace-logo.log`：AC1 演示替换的 9 行 before → after 哈希与 viewBox 变化。
- `docs/brand-spec.md` / `docs/brand-spec.pdf`：12 节规范正文（标识、色彩、字体、网格、图形、源文件命名、导出、AC 对照）。

## 已知边界

- 预览 PNG 由本机无头浏览器渲染、字体走系统兜底，仅作目检，不参与断言；印刷以矢量源文件为准。
- CMYK 数值需按印厂 ICC 打样校准（文档 3.2 已写明偏差方向）。
- `scripts/replace-logo.py` 的 `text_width_em()` 是等宽近似表，仅用于重算 viewBox 留白；真实排版以字体度量为准，演示日志给的是实测值。