---
name: team-editorial-report-design
description: 将已核实的材料设计为数字出版物，制作真实内容样板并用浏览器校样。Design evidence-led editorial HTML reports with reusable layouts and browser proofs.
license: PolyForm-Noncommercial-1.0.0
metadata:
  author: coolbeevip
  version: "0.9.1"
triggers:
  - 设计数字出版物
  - 制作报告设计样板集
  - 诊断报告视觉节奏
  - design an editorial report
  - create a report design showcase
  - review report art direction
---

# 数字报告编辑设计

## 触发边界

用于设计、诊断或校样数字报告及可组合的编辑版式。代码取证沿用上游仓库分析。

## 输入物

报告原稿、真实数据及其口径、允许使用的图片、参考作品、指定读者与阅读任务。沿用已指定的工作区或文件路径。处理代码库时承接 team-codebase-report 的事实与核心模块清单；其他领域直接使用该领域的一手材料。

## 运行时配置

读取 team-spec/config.yml，遵循 access_policy 和 language；writing_style.guide 指向存在文件时先读取。需初始化工作区配置时使用 team-config-init。只读诊断和预览可直接进行。

## 输出物

先交付真实内容的章节样板、可打开的 HTML、截图和评审记录。生成目标项目的产物放在其 team-spec/active/{slug}/design/ 下；私有材料只保存在目标项目。用户确认设计方向后再制作正式报告。

## 编辑与艺术指导

1. 确定读者阅读后要做的判断。记录已证实的事实、可用图像与测量口径。阅读[案例与设计原则](./references/design.md)，在参考作品的实际画面中辨认第一焦点、跨栏、对齐线、次级文字与密度转折。区分观察、推测和迁移方案。
2. 用一行安排每个章节：论点、关键证据、第一眼、第二眼、与上一章的关系。业务全景沿用户结果叙事；架构评审用所有权、失败边界和取舍组织证据；工程走读从复现条件走到分支、源码和可以复验的结果。先请用户确认要生成的读者类型，已明确选定时直接继续。
3. 参考[模式索引](./patterns/library.md)选择版式，内嵌[出版样式与 tokens](./themes/publication.css)，复用[图形实现](./components/figures.html)。需要跨域实例时打开[日历规则样张](./examples/calendar.html)。允许按材料调整跨度、叙事顺序和主视觉。没有测量数据时用关系、约束或案例承担图版。
4. 制作能连续阅读的样板。桌面两级目录可收起；窄屏按 DOM 阅读顺序重排；只折叠源码依据。用本地相对链接关联同批报告，图附释义、来源和适用边界。打印时移除导航，检查分页与灰度可辨性。
5. 按[反模式](./anti-patterns/repair.md)逐项排查；用[视觉评分规则](./evaluation/rubric.md)将问题绑定到实际截图。修正并重新截图，保留前后差异和未证实项。将可迁移的修正加入对应模式，在另一类内容上复验后再作为默认做法。

## 浏览器校样

使用 [截图工具](./scripts/proof.py) 对本地 HTML 取样。参数为输入 HTML、--out 目录和可选 --browser Chromium 路径。默认仅列计划，加 --render 实际写入桌面、窄屏、章节截图与打印 PDF。依赖 Python playwright 及本机 Chromium，可用独立虚拟环境安装 playwright；缺少浏览器时报告缺口。校样阻断网络请求，使用新输出目录避免覆盖已评审的证据。打印 PDF 只作校样。

## 完成标准

每种已选读者任务都有真实内容样板。至少检查开场、证据内页和收束段；对比任务还要按视口核对两个可比较对象能否同时进入视野。工程检查通过后，用截图评审定位问题并复验。

## 最终回复

提供样板入口、设计依据、前后截图、人工评审尚待确认的判断与正式报告的边界。
