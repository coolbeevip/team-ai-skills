---
name: team-codebase-report
description: 为人和 AI 建立可追溯的软件项目工程知识文档，覆盖业务、架构、机制、工程、运行与演进。Build evidence-based software project knowledge documentation (SPKDS) for engineers and agents.
license: PolyForm-Noncommercial-1.0.0
metadata:
  author: coolbeevip
  version: "0.9.1"
triggers:
  - 建立软件项目工程知识库
  - generate SPKDS documentation
  - 帮我分析这个项目
  - 生成代码库架构报告
  - 检查报告是否遗漏核心业务模块
  - 接手陌生代码库
  - 带我走读这个功能
  - generate a codebase report
  - understand an unfamiliar repository
  - walk me through this feature
---

# 软件项目工程知识文档

## 触发边界

根据请求选择工作范围。编写或审阅项目 README 使用 `team-codebase-readme`。

| 用户要解决的问题 | 执行路径 |
| --- | --- |
| 了解一个功能、调用链或项目摘要 | 按「源码取证」追到可观察结果，在对话中回答。 |
| 系统理解一个项目 | 从源码分别盘点能力和模块，按「完整报告」生成 SPKDS。 |
| 检查遗漏、复审或更新已有报告 | 先按请求范围从当前实现重建预期清单，再对照原报告。请求更新时修订受影响的章节、图和索引，保留有效锚点。 |

## 输入物

目标仓库（默认当前项目）、分析版本和范围。更新已有报告时确定其路径或所属工作区。超大仓库可按部署单元或业务域分段，在同一报告中注明实际覆盖范围。

## 运行时配置

读取目标项目已有的 `team-spec/config.yml` 并应用 `access_policy`。写作语言依次采用本轮要求、`language` 和用户语言。`writing_style.guide` 指向已有文件时，读取并应用其行文规则。只读走读和预览可直接进行。正式写入项目工作区需要补全配置时使用 `team-config-init`。用户指定外部目录时在该处交付，保持目标仓库只读。

## 输出物

完整报告默认写入 `team-spec/active/{slug}/design/engineering.html`，单页离线阅读。沿用明确的工作区或报告路径，新分析可按日期和项目名确定 slug。多个已有目标无法区分时请用户指定。用户明确要求 Markdown 知识库时，在指定目录以 README 导航，保留章节编号、对象锚点和双向链接。局部走读按需沉淀到原报告。

## 源码取证

1. 从实际启用的入口或行为测试开始，核对构建目标、注册和调用关系。代码生成项目追到协议源文件、生成步骤与消费入口。需要枚举候选路径时，在获准读取的范围内运行下列命令。`{skill_dir}` 为当前技能目录。[扫描脚本](./scripts/scan_codebase.py)仅枚举路径，默认将 JSON 输出到 stdout。`--exclude` 可重复，`--max-files` 限制数量，显式传入 `--output` 才保存文件。遇到截断或未识别的文件类型，沿实际构建与导入关系补查。

   ```bash
   python3 {skill_dir}/scripts/scan_codebase.py <repo_path>
   ```

2. 选一个真实输入，沿调用、参数、条件、状态写入和返回值追到调用方可见的结果，用实际断言核对能改变结果的分支。只采信实现、生效的机器配置与实际验证。跳过 README、设计文档、提交说明、历史报告中的事实主张，以及注释、文档字符串、示例说明和 TODO。名称与日志文案本身不能证明行为。
3. 每个关键判断和图中关系就近标注仓库相对路径及符号、行号或迁移标识。有远端时可链接到分析提交。区分源码可证的默认值、依据实现作出的推断、需要部署或业务证据的问题。未定位到实现时写明已查范围。

## 完整报告

先按[业务内容验收](./references/BUSINESS-REVIEW.md)交叉核对入口与领域实现。分别记录用户能得到哪些结果，以及哪些模块承担实现责任；保留两份清单供验收使用。

按 [SPKDS 章节与证据规范](./references/SPKDS.md)组织六层、18 章。用同一组业务对象串起能力、模块、场景和源码索引。图表要求、证据分级和双向追溯任务见该规范。HTML 采用[单页模板](./assets/engineering.html)，排版及浏览器验收见规范中的「HTML 交付」。

## 完成标准

局部走读在能指出入口、关键分支、结果与证据边界时结束。完整报告从独立清单取键，按每项能力和模块重复传入对应参数，运行[只读结构检查](./scripts/check_business_coverage.py)。

```bash
python3 {skill_dir}/scripts/check_business_coverage.py <engineering.html> --core <capability> --module <module>
```

Markdown 交付核对相同的章节、覆盖关系和跨文件链接。按业务验收的六个问题回查正文与实现，实际走通业务到源码、源码到业务两条路径。编写或更新报告时，直接补齐仓库可证的缺口并复查。只读复审给出缺口位置和源码依据。证据超出范围时说明已查位置、所缺输入及影响。

## 最终回复

单次走读给出调用路径和源码依据。完整报告给出成品链接、分析范围、主要结论、业务验收判定、实际补齐的能力及剩余证据边界。
