---
name: team-spec-review
description: 评审已细化的需求规格，输出风险、阻塞项、补救动作和 ready 结论。Review refined product specs and produce risks, blockers, mitigations, and readiness findings.
license: PolyForm-Noncommercial-1.0.0
metadata:
  author: coolbeevip
  version: "0.9.1"
triggers:
  - 评审规格
  - 规格准备好了吗
  - 检查需求风险
  - 这个需求有没有风险
  - 规格 ready 了吗
  - review spec
  - spec ready check
  - check requirement risks
  - is the spec ready
---

# 规格评审

这个技能用于找出会导致需求方向错误、返工、延期、线上事故、合规问题或协作失效的风险。不要只输出泛泛的风险列表；每个重要风险都必须落到处理动作、负责人和截止点。

## 触发边界

- 适合触发：已有细化规格、澄清结论或 PRD 草稿，需要判断风险、阻塞项和 ready 状态。
- 不适合触发：需求仍然模糊且需要继续访谈时，转交 `team-spec-refine`；规格已 ready 且用户要生成正式 PRD 时，转交 `team-spec-to-prd`。

## 运行时配置

开始前读取目标项目根目录的 `team-spec/config.yml`。文件不存在或缺少本技能写入所需字段时，先使用 `team-config-init` 创建或增量补全；本技能不得自行创建或回写配置。纯只读评审可按用户本轮语言继续，但写入评审产物前必须完成所需配置。

语言优先级：用户本轮明确指定 > 配置中的 `language`。

执行要求：

- 对话回复与评审文档 `team-spec/active/{slug}/spec/reviews.md` 均使用 `language`。
- 用户临时切换语言时，本次立即生效，并询问是否回写配置。
- 在读取 PRD、规格、代码或评审材料前，先读取 `team-spec/config.yml`；如果存在 `access_policy`，必须据此判断当前协作者可读可写边界。

## 触发时机

- `team-spec-refine` 阶段中：反复评审规格是否还有会阻塞 PRD 的明显缺口。
- `team-spec-to-prd` 开始前：作为 ready gate，先识别 P0/P1 风险，再决定是否可以固化 PRD。
- PRD 完成后：做完整评审，检查 PRD 是否足够支持研发、测试、运营和上线。
- 开发前或上线前：复查未关闭风险，确认是否仍然可接受。

不要在 `team-spec-refine` 的每一轮问答后自动执行完整评审。那会打断细化节奏，并且在信息尚不稳定时制造噪音。

## 公共写作风格

文档只保留当前结论、必要决策依据、开放问题和验证证据，不记录讨论过程、逐轮问答、AI 推演或纠正经过；修订时直接更新正文。

生成或改写文档或用户可见说明前，如果目标项目存在 `team-spec/config.yml`，检查其中的 `writing_style.guide`。该路径指向存在的文件时，写作前必须读取并应用；相对路径以目标项目根目录解析。

优先满足格式、状态、安全、证据和验收合同，再按“用户本轮要求 > 本技能的产物类型规则 > 项目风格指南 > 目标文件相邻内容”处理表达。指南缺失时继续使用本技能规则，不阻塞任务、不猜测路径；需要建立或调整统一风格时使用 `team-writing-style`。

## 兼容与纠正交接

不默认向前兼容，也不默认保留旧接口或旧行为。依据已确认合同明确支持边界；涉及现有使用方、存量数据、混合版本或不可逆变化且取舍不明时，向人类确认，不自行补兼容承诺。每次用户纠正都要提炼可执行检查的适用范围、失败条件与验收入口，交给后续 Task 落地 lint、结构校验或 E2E 回归；本阶段不越权修改代码，也不把检查计划写成已完成结果。

## 输入物

优先读取：

- 当前对话中的需求、澄清结论或 PRD。
- `team-spec/config.yml`（如果存在），用于确定统一语言设置。
- `team-spec-refine` 的澄清结论。
- `team-spec/active/{slug}/spec/refine.md`，这是本技能的主输入。
- `team-spec-to-prd` 生成的 PRD，如果已经存在。
- `team-spec/CONTEXT.md` 和 `team-spec/decisions/`。
- `team-spec/active/{slug}/spec/CONTEXT.md`。
- `team-spec/active/{slug}/spec/decisions/`。
- 相关 PRD、任务、设计稿、接口说明、测试计划或上线计划。
- 当前仓库中能证明现状的代码或文档。

如果输入不足，不要编造风险。先说明缺少什么材料，并只基于已有证据输出可判断的风险。

必须先确定本次评审对应的 `{slug}` 或明确的 `team-spec/active/{slug}/spec/refine.md`。如果无法从用户请求、当前对话或文件路径中唯一判断，应停止并要求用户提供 slug 或 refine 文件路径，不要猜测要评审哪个规格。

## 输出物

- 对话中的规格评审报告：ready 结论、阻塞项、风险清单、需要补充的问题和建议改写。
- `team-spec/active/{slug}/spec/reviews.md`：与 refinement 使用同一个 slug 的规格评审报告。
- 可被 `team-spec-to-prd` 读取的 PRD 前置检查结果。
- 可被 `team-prd-to-tasks` 参考的工程拆解风险提示，例如 blocker、HITL 决策点和验收风险。
- 若用户希望长期保存语言切换，使用 `team-config-init` 展示并确认配置差异。

如果项目需要沉淀评审报告，默认保存到 `team-spec/active/{slug}/spec/reviews.md`，目录只在需要时创建。

本技能可以与 `team-spec-refine` 反复迭代。发现 P0 或关键 P1 时，默认建议回到 `team-spec-refine` 修正规格；只有风险已解决或被明确接受后，才建议进入 `team-spec-to-prd`。

本技能不要直接修改 `team-spec/active/{slug}/spec/refine.md`。如果规格需要修订，输出 `Status: needs-refinement`，并在 `Questions For User` 与 `Required Refinement` 中给出明确问题和修改方向，由 `team-spec-refine` 继续与用户确认并更新同一个 refine 文件。

本技能属于规格评审阶段，只允许引导用户修正规格、补充评审证据或进入 PRD 固化。不要在最终回复的“下一步可选”中建议修改代码、要求用户授予这些文件的写入权限。任何代码或业务文档写入，只能在 `team-task-implement` 阶段由工程 Task 明确驱动。

## 分析维度

- 需求歧义：术语、目标、范围、验收是否清楚。
- 用户与场景：目标用户、操作角色、审核者、运营者、失败场景是否覆盖。
- 范围与非目标：必须交付、明确不做、延期事项是否可区分。
- 业务规则：审批、计费、状态流转、限制、优先级、异常处理是否完整。
- 权限与合规：可见性、操作权限、审计、隐私、数据保留、法律约束是否明确。
- 数据与状态：对象定义、字段、状态机、生命周期、迁移、删除和恢复是否清楚。
- 技术依赖：外部系统、接口契约、性能、稳定性、兼容性、历史数据是否有风险。
- 发布与运营：灰度、开关、监控、告警、客服、人工兜底、回滚是否可执行。
- 测试与验收：是否能用自动化或手工方式验证外部行为。
- 跨团队协作：owner、依赖团队、决策人、截止点是否明确。

重构规格还需核对调用方、行为基线、逐批迁移和旧路径退出条件。区分可交给 Task 补测的基线缺口与尚未确认的对外契约。涉及不可逆数据变化时检查恢复或向前修复方案，单纯回退代码无法恢复已丢失的数据。

## 风险分级

- `P0`：必须在进入开发或发布前解决。否则可能导致方向错误、线上事故、合规问题、大规模返工或无法验收。
- `P1`：建议在进入开发前解决。否则大概率导致延期、关键路径返工或核心体验失败。
- `P2`：可以进入开发，但必须明确跟踪。否则会增加局部复杂度、维护成本或体验瑕疵。
- `P3`：记录即可，不阻塞当前阶段。

如果无法判断等级，标为 `Unclear`，并说明缺少的证据。

## 输出格式

### 结论

用三句话以内说明：

- 是否 ready 进入 PRD 固化。
- 是否存在阻塞项。
- 最大风险来自哪个维度。

`Status` 只能使用：

- `ready`
- `needs-refinement`
- `blocked`

### 阻塞项

只列 `P0` 和必须立即处理的 `P1`。

| 等级 | 阻塞项 | 为什么阻塞 | 建议动作 | Owner | 截止点 |
|---|---|---|---|---|---|

### 风险清单

| 等级 | 风险 | 触发条件 | 影响 | 证据/缺口 | 建议动作 | Owner | 截止点 |
|---|---|---|---|---|---|---|---|

### 需要补充的问题

只列真正影响判断的问题。不要列开放式访谈问题。

### Questions For User

当 `Status: needs-refinement` 时必须填写。只列需要回到 `team-spec-refine` 继续确认的问题。

### Required Refinement

当 `Status: needs-refinement` 时必须填写。说明需要更新 `team-spec/active/{slug}/spec/refine.md` 的哪些章节或规则。

### 建议改写

如果发现 PRD 或需求表述不清，直接给出更清晰的改写版本。改写应尽量可验证、可分工、可验收。

## 完成标准

- 已生成或更新 `team-spec/active/{slug}/spec/reviews.md`。
- 所有 P0 和关键 P1 均有证据、影响、建议动作、Owner 和截止点。
- 阶段评审结果明确为 `ready`、`needs-refinement` 或 `blocked`。
- `ready` 时已确认可以进入 PRD 固化；其他状态已明确解除阻塞或返回细化所需动作。

## 最终回复

每次完成评审后，最终回复必须包含：

- 评审报告路径：`team-spec/active/{slug}/spec/reviews.md`，如果本次已保存。
- `Status`：`ready`、`needs-refinement` 或 `blocked`。这是阶段评审结果，写入 `spec/reviews.md`，不得写入工作区 `STATUS.md`。
- 工作区生命周期：评审结果为 `ready` 时，可将 `team-spec/active/{slug}/STATUS.md` 更新为 `spec-ready`；其他评审结果不应把阶段状态直接复制到工作区状态。
- 下一步可选：必须使用有序号的列表选项输出，方便用户直接回复序号继续推进。
  - 当 `Status: ready` 时，选项 1 必须是 `team-spec-to-prd`，用于固化 PRD。
  - 当 `Status: needs-refinement` 时，选项 1 必须是 `team-spec-refine`，并说明需要修订哪些关键内容。
  - 当 `Status: blocked` 时，选项 1 必须是解除阻塞动作；如能判断解除后技能，再作为后续编号选项列出。
  - 不得加入修改代码、更新 API 手册、更新 `handbook/`、更新产品文档、申请业务文件写入授权等实现阶段选项。

推荐结尾：

```text
规格评审已完成，Status: ready。
下一步可选：
1. team-spec-to-prd：将通过评审的规格固化为 PRD。
```

## 处理原则

- 优先报告会造成重大返工或上线事故的风险，不要平均用力。
- 不要把“不确定”伪装成“风险已确认”。明确写出证据缺口。
- 不要只说“需要明确”。必须说明要明确什么、谁来明确、何时必须明确。
- 不要输出无法行动的建议。每条 P0/P1 风险必须有建议动作、Owner 和截止点。
- 如果风险来自术语混乱，建议回到 `team-spec-refine` 继续细化。
- 如果风险可通过 PRD 明确表达解决，建议在 `team-spec-to-prd` 中直接补入对应章节。
