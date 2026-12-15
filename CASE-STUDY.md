# 案例研究：一张能进论文的图差在哪

> 对应题目：科研数据图表生成与编辑（challenge-1bd90d8a）
> 示例：`examples/transformer-benchmark/`（真实论文 arXiv:1706.03762 Table 2 数据）+ `demo/`（scatter、heatmap 两个 spec）

## 1. 人类经验是什么

给期刊画过图的人有一份刻在肌肉记忆里的清单：

- **期刊规范是硬约束**：Nature 双栏图宽 89mm、图内字号 5-7pt、色觉无障碍色板（Okabe-Ito）、文字绝不转曲（"Do not outline text" 是 Nature 官方 author guidelines 原文）；IEEE/PLOS 各有各的数。
- **柱高/点位必须从源数据逐个可追**：每根柱对应源表哪个数、误差线是 SEM 还是 SD，交图前自己对着原始表核一遍。
- **图例、单位、色阶与数据一一对应**——错一个就是审稿意见。

基础 Agent 的典型失败：图看起来像样，但柱高和源数据对不上、字号不合规、文字转曲无法编辑。

## 2. Skill 怎么编码这段经验

- **期刊 profiles**（references/styles/nature|ieee|plos|default.json）：数值取自各刊官方 author guidelines（带 URL 与核对日期），字号范围由校验器自动检查。
- **glyphs.json 显式映射**（chartgen.py 产出）：每根柱/点/色块 → 源数值 → 来源（哪张表哪行哪列）→ SVG 像素几何。
- **回读校验**（verify_svg.py）：从渲染出的 SVG **实测**矩形高度/圆点坐标/误差线长度/扇区角度，用 SVG 自身刻度**独立重建**像素→数值标定（不信任渲染器记录），反算数值与源数据比对（公差 = 轴跨度 0.5%）。
- **可编辑性**：SVG 文字保持 `<text>`（校验器检查防转曲）、PDF Type 42。

## 3. 增益怎么验证（现场可演示）

- **篡改检测**：把渲染好的图中数值 28.4 偷改成 33.4 → 校验器 exit 1，精确报出被篡改的 glyph——基础 Agent 只产位图，没有映射表就**不可能**做这种核验。
- **Y 轴标定独立性**：校验器不读渲染器自述的坐标，而是从 SVG 自身刻度重建——「验证器不信任被验证方」的设计原则。

`python scripts/smoke_test.py` 可完整复跑 examples/demo 全部用例（chartgen + verify），复现上述核验。

## 4. 创新边界（相对已有方案）

- **基础 LLM Agent（无 Skill）**：直接写绘图代码，柱高/点位/色阶与源数据的对应不可追溯、
  图例系列易错配、只产 PNG 位图且文字转曲。本 Skill 用 `glyphs.json` 显式绑定每个图元到
  源表行列，回读 SVG 实测几何并反算数值——只产位图的方案**无法**做这种核验。
- **通用绘图库（裸 matplotlib/ggplot/plotly）**：能画图但不自带「期刊字号/线宽/配色」规则，
  也不校验误差线含义、显著性、样本量；样式散落在一次性脚本里无法复用。本 Skill 把期刊规范做成
  nature/ieee/plos/default 四份可复用 profile，校验器自动检查字号范围与色觉无障碍色板。
- **现成工具（BioRender/GraphPad/Excel）**：交互式但多为位图或私有工程，导出参数与色彩空间
  不易固定、批量一致性靠人工。本 Skill 输出可编辑 SVG（`<text>` 不转曲）+ 矢量 PDF + 300dpi
  PNG，source locator + sha256 支持「从图回溯到源数据、从数据定位到图元」双向核对。
- **相邻课题**：本课题只负责数据图表的生成、样式、标注校验与源数据关联；统计方法选择与显著性
  计算是否成立、实验方案与路线设计、论文排版与投稿格式由相邻课题承担，本 Skill 不判断统计方法
  本身的对错。
