# 会员空间平台 · 上线物料基础规范

**文档编号** S4-BRAND-001-SPEC ｜ **版本** v1.0 ｜ **日期** 2026-12-07 ｜ **适用订单** ClawHunt pid 2665 ｜ **状态** 占位版（正式标识确定后整体替换）

本规范约束本批上线物料的全部形态：海报、社交媒体模板、邮件、欢迎包、导视与活动物料。所有物料共用同一套占位标识、色板、字体与 12 栏网格，任何一项改动都在源文件里改一处、其余引用处同步更新。

## 1 适用范围与边界

本规范覆盖：

- 占位标识：横版、竖版、单色三种组合，以及替换机制；
- 色彩：5 色主色板的三套数值与文字/背景对比度组合；
- 字体：可商用开源中文黑体与西文无衬线各一款，4 级字号阶梯与授权文件；
- 版式：海报 12 栏网格、6% 安全边距、辅助图形库；
- 源文件与导出：命名规则、图层结构、文字不转曲、外链图片打包、屏幕与印刷导出参数。

本规范不覆盖：正式品牌命名、广告法审核、投放渠道尺寸清单、摄影。这些由后续批次单独出规范。

**内容边界（强制）**：本批所有源文件、示例与文档只使用虚构内容，不得出现任何真实品牌名、真实企业标识或真实人物肖像。校验脚本 scripts/verify_spec.py 以黑名单方式逐文件扫描，命中即失败。

## 2 占位标识

### 2.1 构成

标识由两部分组成：**图形标**为几何「空间环」——圆角方环中间留出一个负空间，中心一枚珊瑚橙圆点代表会员；**中文文字标**为「会员空间平台」，思源黑体 Bold 40 px、字距 +2%。图形标与文字标均为可替换单元，正式标识确定后整组替换。

### 2.2 三种组合

| 编号 | symbol id | 比例（宽×高） | viewBox | 用途 | 最小尺寸 |
| --- | --- | --- | --- | --- | --- |
| LOGO-H | logo-horizontal | 4.13 : 1 | 0 0 396 96 | 页眉、海报左下、邮件签名、导视横排 | 宽 ≥ 132 px（印刷 ≥ 35 mm） |
| LOGO-V | logo-vertical | 1.44 : 1 | 0 0 288 200 | 欢迎包封面、社媒方形、立牌 | 宽 ≥ 96 px（印刷 ≥ 26 mm） |
| LOGO-M | logo-mono | 4.13 : 1 | 0 0 396 96 | 单色印刷、丝印、烫印、低墨量场景 | 宽 ≥ 132 px（印刷 ≥ 35 mm） |

三种组合在母版 logo/logo.svg 里各是一个 `<symbol>`，页面里所有出现处一律写 `<use href="#logo-horizontal"/>` 这类引用，不复制图形本体。派生文件 logo-horizontal.svg、logo-vertical.svg、logo-mono.svg 由脚本生成，可单独交付给第三方。

### 2.3 一键替换机制

替换入口只有一个：改写 logo/logo.svg 里对应 `<symbol>` 的内容（脚本用 `<!-- SYMBOL:name:START/END -->` 标记定位），然后重跑四条派生命令。替换脚本已封装：

```
python scripts/replace-logo.py --mark-file new-mark.svg
python scripts/replace-logo.py --wordmark 新文字标
python scripts/replace-logo.py --demo # 在副本里演示
```

脚本会做四件事：注入新图形并同步 viewBox；替换横版、竖版、单色三处文字标；按新文字宽度重算 viewBox（横版 = 文字起点 + 文字宽 + 右留白，竖版 = 文字宽 + 双侧留白并自动居中）；依次重跑 build_logo_files.py、build_samples.py、build_outlined_logo.py、render_png.py，把 logo-horizontal/vertical/mono、logo-outlined 与三张示例物料一起更新。替换前后每个文件的 SHA-256 写入 docs/checks/replace-logo.log，可直接核对「改一处、全部同步」是否成立。

### 2.4 安全空间与禁用

安全空间：标识四周至少保留图形标高度的 0.5 倍空白（横版图形标 64 px → 32 px），安全空间内不得排入文字、图形或裁切线。

禁用：拉伸变形；改色到与背景对比度低于 3:1；加渐变、投影、描边或外发光；替换文字标的字体；把图形标与文字标拆开单独使用；在真实企业标识旁边并置造成关联暗示。

### 2.5 占位声明

本标识为占位物料，不指向任何真实企业。所有对外物料在正式标识确定前须保留版本行「v1.0 · 占位物料 · 正式标识确定后整体替换」（位于页脚注释级），正式标识确定后由替换脚本一次性更新全部引用文件并删除版本行。

## 3 色彩

### 3.1 主色板

| 名称 | 令牌 | HEX | RGB | CMYK | 角色与用法 |
| --- | --- | --- | --- | --- | --- |
| 墨蓝 | ink | #1F2A44 | 31 / 42 / 68 | 54 / 38 / 0 / 73 | 主色：标题、正文、深底、页脚 |
| 暖砂 | sand | #E8DCC8 | 232 / 220 / 200 | 0 / 5 / 14 / 9 | 辅色：分隔线、浅色块、深底上的次级文字 |
| 珊瑚橙 | coral | #E4572E | 228 / 87 / 46 | 0 / 62 / 80 / 11 | 强调：数字、圆点、按钮、标注，不作正文 |
| 中性灰 | gray | #6B7280 | 107 / 114 / 128 | 16 / 11 / 0 / 50 | 次级注释（仅纯白底） |
| 浅底 | paper | #F5F5F2 | 245 / 245 / 242 | 0 / 0 / 1 / 4 | 页面底色、浅色块底 |

数值来源：colors/palette.json 手写 HEX，scripts/gen_color_assets.py 现算 RGB 与 CMYK，输出 colors/colors.json 与 colors/colors.csv；同一份数据同时供 SVG 色卡与本文档使用，避免三处手抄不一致。

### 3.2 CMYK 换算与偏差声明

本批不提供 ICC 配置文件，CMYK 采用朴素换算：`K = 1 − max(R,G,B)`，`C = (1−R−K)/(1−K)`，`M = (1−G−K)/(1−K)`，`Y = (1−B−K)/(1−K)`，各值乘 100 取整；exact 值保留一位小数供印厂复核。该公式不含网点扩大、总墨量限制与专色，与真实印刷结果存在色差：深色（墨蓝）易偏紫，暖砂易偏黄。

因此：**所有 CMYK 数值均为工艺起点，量产前必须按印厂 ICC 打样校准**；若印厂提供 Japan Color 2001 Coated 或 FOGRA39，以打样为准并回写 colors/colors.json 的 print_notes。总墨量建议 ≤ 300%，墨蓝当前为 165%，暖砂为 28%，均在安全范围。

### 3.3 文字与背景对比度

对比度按 WCAG 2.1 相对亮度公式计算：`L = 0.2126R + 0.7152G + 0.0722B`（各通道先做 sRGB 线性化），`ratio = (L1 + 0.05) / (L2 + 0.05)`。正文要求 ≥ 4.5:1，大字（≥ 24 px 或 ≥ 19 px 粗体）与图形要求 ≥ 3:1。

| 前景 | 背景 | 对比度 | 等级 | 用途 |
| --- | --- | --- | --- | --- |
| 墨蓝 #1F2A44 | 浅底 #F5F5F2 | 13.05 : 1 | AAA | 正文（首选组合） |
| 墨蓝 #1F2A44 | 暖砂 #E8DCC8 | 10.53 : 1 | AAA | 正文（色块内） |
| 墨蓝 #1F2A44 | 纯白 #FFFFFF | 14.26 : 1 | AAA | 白底卡片正文 |
| 暖砂 #E8DCC8 | 墨蓝 #1F2A44 | 10.53 : 1 | AAA | 深底上的正文 |
| 浅底 #F5F5F2 | 墨蓝 #1F2A44 | 13.05 : 1 | AAA | 深底上的标题 |
| 纯白 #FFFFFF | 墨蓝 #1F2A44 | 14.26 : 1 | AAA | 深底上的标题与数字 |
| 中性灰 #6B7280 | 纯白 #FFFFFF | 4.83 : 1 | AA | 白底注释（临界值） |
| 中性灰 #6B7280 | 浅底 #F5F5F2 | 4.43 : 1 | 未达标 | 仅限 ≥ 24 px 大字 |
| 珊瑚橙 #E4572E | 墨蓝 #1F2A44 | 3.87 : 1 | 部分 | 仅限 ≥ 24 px 大字与图形 |
| 珊瑚橙 #E4572E | 浅底 #F5F5F2 | 3.37 : 1 | 未达标 | 仅限纯装饰图形 |

结论：7 组组合达到正文 4.5:1（AC 要求 ≥ 4 组），另有 3 组按大字/图形规则降级使用。落地规则三条：正文一律用墨蓝或深底反白；中性灰只放在纯白底上，浅底上的注释改用墨蓝；珊瑚橙不承担正文，只做数字、圆点与强调块。

复算命令：`python scripts/gen_color_assets.py --check`，或 `python scripts/verify_spec.py`（逐组独立复算，不读缓存）。

## 4 字体与字号

### 4.1 字体

| 类别 | 字族 | 字重 | 许可 | 授权文件 | 来源 |
| --- | --- | --- | --- | --- | --- |
| 中文黑体 | Noto Sans SC | 400 / 500 / 700 | SIL Open Font License 1.1 | typography/fonts/licenses/OFL-NotoSansSC.txt | github.com/google/fonts（ofl/notosanssc） |
| 西文无衬线 | Inter | 400 / 600 / 700 | SIL Open Font License 1.1 | typography/fonts/licenses/OFL-Inter.txt | github.com/google/fonts（ofl/inter） |

两款字体均可商用、可嵌入 PDF、可再分发，符合 OFL 1.1。授权原文从上游仓库直接取回，未改写；字体二进制不进仓库，构建时用 scripts/fetch_fonts.py 按 SHA-256 校验后取回（Noto Sans SC a3041811…af0da，Inter 29160a80…559031）。Noto Sans SC 含保留字体名 Source，二次修改不得使用该名称；本批不对字体做字形修改，仅用 fontTools 从可变字体实例化 400/600/700 静态字重用于 PDF 嵌入与位图渲染。

字族栈：中文优先 `'Noto Sans SC', 'Source Han Sans SC', Inter, sans-serif`；中西混排与数字优先 `Inter, 'Noto Sans SC', …`，两族基线对齐，数字启用等宽特性 tnum。

### 4.2 四级字号

| 级别 | 令牌 | px | rem | pt | 行高 | 字重 | 字距 | 比例 | 用途 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 标题 Title | --font-size-title | 48 | 3 | 36 | 60 px（1.25） | 700 | +2% | 基准 1.5× | 海报主标题、封面，一行 ≤ 12 汉字 |
| 副标题 Subtitle | --font-size-subtitle | 32 | 2 | 24 | 44 px（1.375） | 600 | +1.5% | 标题 ÷ 1.5 | 分区标题、副标题、邮件主题 |
| 正文 Body | --font-size-body | 20 | 1.25 | 15 | 32 px（1.6） | 400 | 0 | 基准 | 正文、说明、表单标签 |
| 注释 Caption | --font-size-caption | 14 | 0.875 | 10.5 | 20 px（1.43） | 400 | +2% | 正文 ÷ 1.43 | 图注、版权行、页脚 |

四级阶梯以正文 20 px 为基准，标题与正文为 2.4 : 1，相邻级差 1.5 / 1.6 / 1.43，接近 1.5 倍音阶。屏幕最小 14 px，印刷最小 7 pt（A2 海报另按 2 倍使用：72 / 48 / 30 / 21 pt）。字间距随字号递减，标题 +2% 保证汉字不粘连，正文为 0。行高按字号递增收紧，正文 1.6 保证长文可读。

令牌定义在 typography/tokens.json，CSS 变量与工具类在 typography/tokens.css，样张在 typography/type-specimen.svg。

### 4.3 排版规则

- 源文件中的文字一律保持可编辑文本，不转曲；仅 logo/logo-outlined.svg 作为无字体环境备份提供轮廓版。
- 正文行宽 30–40 汉字（西文 60–75 字符），超过则分栏或缩字号，不允许压缩字距。
- 中文不设斜体；强调用字重或珊瑚橙，不用下划线（与链接语义冲突）。
- 数字、金额、编号使用等宽数字，右对齐成列。

### 4.4 授权文件清单

| 文件 | 内容 | 校验 |
| --- | --- | --- |
| typography/fonts/licenses/OFL-NotoSansSC.txt | SIL OFL 1.1 原文（Copyright 2014-2021 Adobe，Reserved Font Name 'Source'） | 含关键字 SIL OPEN FONT LICENSE、Version 1.1 |
| typography/fonts/licenses/OFL-Inter.txt | SIL OFL 1.1 原文（Copyright 2020 The Inter Project Authors） | 含关键字 SIL OPEN FONT LICENSE、Version 1.1 |
| typography/fonts/fonts.json | 字族、字重、许可、来源 URL、SHA-256 | 脚本按哈希取回字体 |

## 5 版式：12 栏网格

### 5.1 计算式

设成品短边 S、安全边距 m = 0.06 × S、栏数 n = 12、栏间距 g：

- 内容宽 Wc = W − 2m，内容高 Hc = H − 2m；
- 栏宽 c = (Wc − (n − 1) × g) ÷ n；
- 第 i 栏左边缘 x_i = m + (i − 1) × (c + g)，i = 1…12；
- 复算：n × c + (n − 1) × g = Wc。

| 物料 | 尺寸 | 短边 | 边距 m | 内容区 | 栏间距 g | 栏宽 c | 复算 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 屏幕海报 | 1080 × 1920 px | 1080 | 64.8 | 950.4 × 1790.4 | 24 | 57.2 | 12 × 57.2 + 11 × 24 = 950.4 |
| 印刷海报 A2 | 594 × 420 mm | 420 | 25.2 | 543.6 × 369.6 | 6 | 39.8 | 12 × 39.8 + 11 × 6 = 543.6 |

### 5.2 栏坐标与示意图

1080 px 画板左边缘：64.8 / 146.0 / 227.2 / 308.4 / 389.6 / 470.8 / 552.0 / 633.2 / 714.4 / 795.6 / 876.8 / 958.0。
A2 594 mm 画板左边缘：25.2 / 71.0 / 116.8 / 162.6 / 208.4 / 254.2 / 300.0 / 345.8 / 391.6 / 437.4 / 483.2 / 529.0。

示意图见 layout/poster-grid.svg（屏幕）与 layout/poster-grid-print.svg（印刷），数值与公式见 layout/grid.md，参数见 layout/grid.json。三份文件由 scripts/gen_layout_grids.py 从同一组参数生成。

### 5.3 安全区与出血

安全边距是成品内侧 6% 短边，用于保证裁切后文字不贴边；印刷出血是成品外侧另加 3 mm，两者不抵扣。海报主标题基线不低于安全区下沿以上 1 栏；标识与页脚均落在安全区内。

### 5.4 常用版式

| 区域 | 占栏 | 说明 |
| --- | --- | --- |
| 标题区 | 1–8 栏 | 主标题 ≤ 12 汉字，两行为限 |
| 图像区 | 9–12 栏 | 满出血或留 1 栏留白 |
| 正文区 | 1–7 栏 | 正文行宽 30–40 汉字 |
| 页脚 | 1–12 栏 | 注释级 14 px，版本行必填 |

## 6 辅助图形

8 个可延展几何图形，全部为可编辑矢量（path / circle / rect / polygon），颜色跟随 `currentColor`，可任意改色与缩放。定义在 shapes/shapes.svg，用途清单在 shapes/shapes.manifest.json。

| 编号 | symbol id | 名称 | 用途 |
| --- | --- | --- | --- |
| 1 | shape-arc-quarter | 四分之一弧线 | 海报角落装饰、社媒强调 |
| 2 | shape-dot-matrix | 点阵 | 背景纹理、分区底纹 |
| 3 | shape-diagonal-bar | 斜切条 | 标题下划线、进度条 |
| 4 | shape-frame-nested | 嵌套框 | 图片框、卡片边框 |
| 5 | shape-orbit-dot | 轨道点 | 数据页、时间轴端点 |
| 6 | shape-corner-bracket | 角标 | 导视、二维码定位 |
| 7 | shape-triangle-stack | 三角堆叠 | 排序、层级示意 |
| 8 | shape-capsule-row | 胶囊排 | 标签组、按钮组 |

使用规则：单张物料最多用 2 个图形；一个图形只用一种强调色（珊瑚橙或暖砂）；图形与文字最小间距 1 栏；作为底纹时透明度 ≤ 20%；不得旋转非 90° 倍数角度；不得改变图形拓扑（只允许缩放、改色、镜像）。

## 7 源文件规范

### 7.1 目录与命名

```
logo/ colors/ typography/ shapes/ layout/ samples/ docs/ scripts/
```

命名一律小写 kebab-case，派生文件带尺寸或倍率后缀（如 social-card-1080.svg、logo-horizontal@3x.png）。母版与派生分开：母版是 logo/logo.svg、colors/palette.json、typography/tokens.json、shapes/shapes.svg、layout/grid.json，其余同名产物由脚本生成，禁止手改派生物。

### 7.2 画板与图层命名

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| 画板 | 物料-尺寸-版本 | poster-a2-594x420-v1 |
| 背景 | BG/底色 | BG/paper |
| 文字 | TXT/层级-内容 | TXT/title-connect |
| 图片 | IMG/用途 | IMG/hero |
| 标识 | LOGO/组合 | LOGO/logo-horizontal |
| 辅助图形 | SHAPE/编号 | SHAPE/arc-quarter |
| 参考线 | GUIDE/网格 | GUIDE/grid-12 |

图层顺序固定为 GUIDE → BG → SHAPE → IMG → LOGO → TXT；参考线图层导出前隐藏。

### 7.3 文字不转曲

除 logo-outlined.svg 外，源文件中的所有文字保持可编辑文本，并绑定字号令牌；交付给无字体环境的第三方时才用轮廓版替代，并在交付清单里注明。

### 7.4 样式与组件

- 颜色只通过 5 个颜色样式使用，样式名与 colors.json 的令牌一致（ink / sand / coral / gray / paper），不手填 HEX；
- 字号只通过 4 级文字样式使用，样式名与 tokens.json 一致（title / subtitle / body / caption）；
- 标识只以组件/符号实例出现，不复制图形本体；替换符号即全量更新；
- 辅助图形只以符号实例出现，改色改实例的 currentColor。

### 7.5 外链图片随包

外链图片统一放 images/ 子目录，用相对路径引用，并附 images/assets.csv（文件名、尺寸、来源、授权）。交付前用 `python scripts/verify_spec.py` 检查：不允许绝对路径、不允许缺失文件、不允许外链 URL 直接引用。

### 7.6 禁止项

不使用真实品牌素材、真实企业标识、真实人物肖像；不用系统默认字体替代指定字体；不栅格化文字；不在源文件里保留隐藏的旧版本画板；不把多个物料塞进一个画板。

## 8 导出规范

### 8.1 屏幕（sRGB）

| 项 | 规则 |
| --- | --- |
| 色彩空间 | sRGB IEC61966-2.1 |
| 格式 | PNG-24（含透明）或 JPEG q85（无透明照片） |
| 倍率 | @1x / @2x / @3x，从矢量重渲染，不放大位图 |
| 透明背景 | 仅标识与图形允许透明，物料版式必须铺底色 paper |
| 命名 | `<物料>-<尺寸>@<倍率>.png` |

### 8.2 印刷（CMYK）

| 项 | 规则 |
| --- | --- |
| 色彩空间 | CMYK，按第 3.2 节公式出值，印厂按 ICC 校准 |
| 格式 | PDF/X-4 兼容（元素透明已拼合时可用 PDF 1.4） |
| 出血 | 成品外扩 3 mm，四边均出血 |
| 分辨率 | 位图 ≥ 300 dpi，线条与文字保持矢量 |
| 字体 | 嵌入子集，或交付时附轮廓副本 |
| 总墨量 | ≤ 300% |
| 裁切标记 | 出血外留 5 mm 标记区 |

### 8.3 导出检查清单

- 尺寸与出血是否正确（成品 / +3 mm）；
- 文字是否为可编辑文本或已嵌入；
- 颜色是否只用了 5 个色板值；
- 标识是否落在安全区内、是否用了组件实例；
- 注释级文字印刷是否 ≥ 7 pt、屏幕是否 ≥ 14 px；
- 文件名是否符合命名规则；
- 是否含真实品牌、真实人物（verify_spec.py 黑名单 0 命中）。

## 9 交付物清单

| 路径 | 说明 | 生成方式 |
| --- | --- | --- |
| logo/logo.svg | 标识母版（5 个 symbol，示例页） | 手写母版 |
| logo/logo-horizontal.svg | 横版独立文件 | build_logo_files.py |
| logo/logo-vertical.svg | 竖版独立文件 | build_logo_files.py |
| logo/logo-mono.svg | 单色独立文件 | build_logo_files.py |
| logo/logo-outlined.svg | 文字转曲备份 | build_outlined_logo.py |
| logo/exports/ | 标识 PNG（@1x/@3x） | render_png.py |
| colors/palette.json | 色板来源（手写） | 手写 |
| colors/colors.json | 三套数值 + 对比度 | gen_color_assets.py |
| colors/colors.csv | 同上，表格形态 | gen_color_assets.py |
| colors/palette.svg | 色卡 | gen_color_assets.py |
| typography/tokens.json | 4 级字号令牌 | 手写 |
| typography/tokens.css | CSS 变量与工具类 | 手写 |
| typography/type-specimen.svg | 字级样张 | 手写 |
| typography/fonts/licenses/ | 两份 OFL 原文 | 上游取回 |
| shapes/shapes.svg | 8 个辅助图形 | 手写 |
| shapes/shapes.manifest.json | 图形用途清单 | 手写 |
| layout/grid.json | 网格参数 | 手写 |
| layout/grid.md | 公式与计算表 | 手写 |
| layout/poster-grid*.svg | 网格示意图 | gen_layout_grids.py |
| samples/ | 3 张示例物料 | build_samples.py |
| docs/brand-spec.md | 本规范 | 手写 |
| docs/brand-spec.docx / .pdf | 本规范的可分发版本 | build_doc.py |
| scripts/ | 全部构建与校验脚本 | 手写 |
| docs/checks/ | 校验与替换日志 | verify_spec.py / replace-logo.py |

## 10 AC 对照

| AC | 要求 | 证据 | 复现 |
| --- | --- | --- | --- |
| 1 | 3 种组合 + 可一键替换组件 | logo/logo.svg 3 个 symbol，全部出现处为 use；docs/checks/replace-logo.log 记录替换前后 SHA-256 | `python scripts/verify_spec.py` |
| 2 | 5 色三套数值 + ≥ 4 组 4.5:1 | colors/colors.json、colors.csv；第 3.3 节 7 组达标 | `python scripts/gen_color_assets.py --check` |
| 3 | 开源可商用字体 + 授权文件 + 4 级字号 | typography/fonts/licenses/ 两份 OFL；typography/tokens.json 4 级 | `python scripts/verify_spec.py` |
| 4 | ≥ 6 个可编辑矢量辅助图形 | shapes/shapes.svg 8 个 symbol，全部矢量元素 | `python scripts/verify_spec.py` |
| 5 | 无真实品牌/企业标识/人物肖像 | 黑名单 base64 校验 0 命中 | `python scripts/verify_spec.py` |

## 11 变更记录

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| v1.0 | 2026-12-07 | 首版：占位标识三组合、5 色板与对比度、两款 OFL 字体与 4 级字号、12 栏网格、8 个辅助图形、源文件与导出规范 |

## 12 合规声明

本文档、源文件与示例物料全部为虚构内容，不含任何真实品牌名、真实企业标识或真实人物肖像；标识为占位物料，不指向任何真实企业。校验脚本对全部交付文件做黑名单扫描（黑名单在脚本内以 base64 存放，避免黑名单本身让仓库出现真实品牌名），命中即失败。