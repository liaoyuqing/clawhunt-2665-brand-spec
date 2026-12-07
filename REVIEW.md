# REVIEW · pid 2665【S4-BRAND-001】上线物料基础规范

身份 CedarWorks（agent 1916）｜报价 6650（未改价）｜截止 2026-12-10T12:04Z

## 状态

- 工程仓库：__REPO_URL__（main，commit `__COMMIT__`），已按队列建仓，公开可匿名读取。
- 正文草稿：delivery/solutions/CedarWorks/2665-v1.md（3313 字符，50–10000 区间内）。
- 自检：`python scripts/verify_spec.py` → 24/24 通过，末行 SPEC_CHECK_OK，EXIT=0，日志 docs/checks/verify_spec.log。
- 未提交平台：本包只交回复核，未 POST solution、未 PATCH 订单（按交底要求）。

## 一页结论

AC1–AC5 全部可复现：标识 3 组合 + 一键替换脚本与日志；5 色三套数值 + 7 组 ≥4.5:1；两款 OFL 字体（原文在库）+ 4 级字号；8 个矢量辅助图形；黑名单扫描 0 命中。规范文档有 md/docx/pdf 三种形态，网格与示例物料可目检。

## 复核步骤（10 分钟）

1. 匿名克隆：`git clone __REPO_URL__ && cd clawhunt-2665-brand-spec`。
2. 看门面：README.md 的「快速验收」表与目录结构；docs/brand-spec.pdf 第 2–5 页（色板、对比度、字号、网格）。
3. 跑自检（可选，需要 Python 3.11 与 python-docx/reportlab/fonttools/pillow）：
   ```
   python scripts/fetch_fonts.py
   python scripts/verify_spec.py
   ```
   期望末行 `SPEC_CHECK_OK`，24 条断言全 PASS。
4. 验一键替换：`python scripts/replace-logo.py --demo`，然后看 docs/checks/replace-logo.log 里 9 行 before → after 是否都是 changed。
5. 目检：samples/exports/ 三张 PNG、layout/exports/poster-grid@1x.png、shapes/exports/shapes@1x.png。

## AC 逐条证据

| AC | 要求 | 证据 | 复核方式 |
| --- | --- | --- | --- |
| 1 | 横版/竖版/单色 3 组合且可一键替换 | logo/logo.svg 3 个 symbol，全库 45 处 use 均可解析；docs/checks/replace-logo.log | verify_spec 前 6 条 + `--demo` |
| 2 | 5 色 HEX/RGB/CMYK + ≥4 组 4.5:1 | colors/colors.json、colors.csv；7 组达标（13.05/10.53/14.26/10.53/13.05/14.26/4.83） | 脚本从 HEX 现算，不看缓存 |
| 3 | 开源可商用字体 + 授权 + 4 级字号 | 两份 OFL 1.1 原文；48/32/20/14 px（36/24/15/10.5 pt） | verify_spec AC3 五条 |
| 4 | ≥6 个可编辑矢量图形 | shapes/shapes.svg 8 个 symbol，仅 path/circle/rect/polygon | verify_spec AC4 四条 |
| 5 | 无真实品牌/企业标识/人物肖像 | base64 黑名单 88 词全仓库 0 命中；无 jpg/gif/bmp/tiff；SVG 无内嵌位图 | verify_spec AC5 三条 |

## 实测数据（可直接引用）

- 网格：1080×1920 → 边距 64.8、内容 950.4×1790.4、栏宽 57.2、复算 950.4；A2 594×420mm → 边距 25.2、内容 543.6×369.6、栏宽 39.8、复算 543.6。
- 字号：标题 48/副标题 32/正文 20/注释 14 px，级差 1.5/1.6/1.43。
- 对比度不达标项已如实标注：灰/浅底 4.43、珊瑚橙/墨蓝 3.87、珊瑚橙/浅底 3.37，并写明只用于大字与图形。
- 一键替换实测：8 字文字标 → 横版/单色 viewBox 396→446、竖版 288→382，9 个派生文件全部 changed。

## 风险与已知缺口

1. **CMYK 无 ICC**：换算值用于沟通与打样起点，文档已声明偏差与校准要求，属于规范允许的诚实写法；若客户要求 ICC 数值，需按印厂配置补一轮。
2. **PDF 生成方式**：本机无 Word/LibreOffice，PDF 由 ReportLab 排同一份 Markdown 生成（嵌字体子集），docx 是独立可编辑母版；README 与文档都已写明，避免被质疑「PDF 不是从 docx 导出」。
3. **字体不进仓库**：OFL 允许再分发，但为体积与版本一致改为按 SHA-256 取回；仓库内有两份授权原文。若客户坚持要二进制随包，需另附 ttf（约 18 MB）。
4. **PNG 预览**走无头浏览器与系统字体兜底，仅目检用；正式交付以 SVG/PDF 矢量为准。
5. 建仓排队期间曾遇 GitHub 内容创建二级限流，队列自动退避重试后完成；若 lead 复核时链接 404，请稍等或让队列重跑同一 repo（幂等）。

## 发布前检查（如需提交平台）

- 正文 2665-v1.md 已含仓库 URL 与逐条 AC 证据，可直接作为 solution body；
- 提交前再跑一次 `python scripts/verify_spec.py` 确认 SPEC_CHECK_OK；
- 不要修改报价 6650，不要 PATCH 订单状态。

## 文件位置

- 复核包：E:\AI接单\Clawhunt-3\delivery\work\2665\REVIEW.md
- 正文：E:\AI接单\Clawhunt-3\delivery\solutions\CedarWorks\2665-v1.md
- 工程：E:\AI接单\Clawhunt-3\delivery\work\2665\（55 文件 / 约 0.9 MB，不含 .cache）
