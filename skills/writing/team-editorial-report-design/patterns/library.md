# 组合版式

每一行对应可运行的真实内容示例。使用时复制示例中同名 id 的 section，保留图形语义，替换为经核对的材料。示例覆盖 Python 公历规则；输出给读者时改用具体论点作标题。所有版式在 800px 以下按 DOM 顺序单列，数据表与复杂图在 .plate 内局部滚动；时间轴继续按时间阅读，代码块保留横向查阅。横纵轴、分支和边界的 SVG 原语见组件文件。

| 模式 | 目的与适用材料 | 层级与读序 | 12 栏跨度 | 焦点与实现 |
|---|---|---|---|---|
| 封面 | 引入具体场景 | 题名→主图→读者问题 | 7+5 | [场景题与主图](../examples/patterns.html#cover) |
| 章节开场 | 把阅读转向关键判断 | 疑问→例外→短答 | 8+4 | [问题句](../examples/patterns.html#opener) |
| 非对称双栏 | 结论与短例 | 主张→例证 | 8+4 | [结论占宽栏](../examples/patterns.html#asymmetry) |
| 多栏编辑 | 并列的同层条件 | 同层分项→各自结果 | 4+4+4 | [同基线关键词](../examples/patterns.html#columns) |
| 图文交错 | 同对象的全貌和局部 | 规则→局部表象 | 5+7 | [解释紧贴图证](../examples/patterns.html#alternating) |
| 核心观点 | 需记住的一个结论 | 断言→适用条件 | 8+4 | [整面短句](../examples/patterns.html#thesis) |
| 关键数字 | 有来源和分母的数值 | 数值→单位→口径 | 5+7 | [带单位大数字](../examples/patterns.html#number) |
| 信息图 | 整体与组成 | 总量→分解 | 8+4 | [结构比例](../examples/patterns.html#infographic) |
| 业务流程 | 从输入取得结果 | 输入→判断→产出 | 4+8 | [动作次序](../examples/patterns.html#process) |
| 数据叙事 | 同口径比较 | 判断→尺度→来源 | 4+8 | [共零点条长](../examples/patterns.html#data) |
| 系统架构 | 职责与接口 | 边界→协作→边界外 | 8+4 | [一个完整交接](../examples/patterns.html#architecture) |
| 对比分析 | 同尺度的两种结果 | 共同条件→差异 | 6+6 | [两侧对应位置](../examples/patterns.html#comparison) |
| 决策分析 | 条件决定行动 | 条件→选择→影响 | 4+8 | [条件与去向](../examples/patterns.html#decision) |
| 时间轴 | 有先后的事件 | 时间→事件→变化 | 12 | [时间定位](../examples/patterns.html#timeline) |
| 风险与约束 | 规则误用的后果 | 触发→后果→控制 | 4+8 | [受影响对象](../examples/patterns.html#risk) |
| 工程调用链 | 可定位路径 | 输入→函数→结果 | 4+8 | [调用和返回](../examples/patterns.html#trace) |
| 源码证据 | 关键符号及其意义 | 解释→可核查摘录 | 5+7 | [精确表达式](../examples/patterns.html#source) |
| 测试验证 | 输入与实际观察 | 断言→观察→范围 | 4+8 | [输入输出成对](../examples/patterns.html#verification) |
| 总结与展望 | 结论与待确认项 | 已知→边界→行动 | 7+5 | [可执行判断](../examples/patterns.html#outlook) |
