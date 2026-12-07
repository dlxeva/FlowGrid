# FlowGrid（FLG）

[English](./README.md) | [简体中文](./README.zh-CN.md)

> 面向多 AI 宿主、多模型推导密集型非代码工作的本地优先（local-first）项目状态上下文引擎。

> 📝 背景长文：[代码项目有 Git，非代码项目靠什么让 AI 接力？](https://aizhiz.com/zh/posts/ai-agent-handoff-non-coding-projects/) · [FlowGrid 项目续接实验](https://aizhiz.com/zh/posts/2026-08-13-flowgrid-project-continuity/)  
> English essays: [Why non-coding projects need a handoff layer](https://aizhiz.com/posts/ai-agent-handoff-non-coding-projects/) · [FlowGrid: preserving judgment across agent handoffs](https://aizhiz.com/posts/2026-08-13-flowgrid-project-continuity/)

![版本](https://img.shields.io/badge/version-0.4.0a1-4c6ef5)
![阶段](https://img.shields.io/badge/stage-prerelease--validation-4c6ef5)
![运行方式](https://img.shields.io/badge/runtime-local--first-2b8a3e)
![入口](https://img.shields.io/badge/interface-host%20%2B%20CLI-495057)
[![CI](https://github.com/dlxeva/FlowGrid/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/dlxeva/FlowGrid/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-%3E%3D3.10-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/dlxeva/FlowGrid)](./LICENSE)

FlowGrid 让项目背后的判断跨会话、跨模型、跨本地 AI 宿主持续可用。它把已审核决策、原始证据、待审核候选和有边界的续接上下文，以可读文件形式保存在项目目录中。

主要使用入口是 AI 宿主里的自然语言；`flg` CLI 是宿主在后台操作、用户随时可以检查的底层协议。

> **当前阶段（`v0.4.0a1` 预发布验证期）：** `master` 已实现来源审阅续接、区块/引文级目标绑定、候选审阅跟进、按任务关键词召回旧决策、归档决策关系识别以及可选本地任务续接。长期实际收益与更广泛的宿主可靠性仍在验证中，尚未发布稳定版 `v0.4.0`。详见 [CHANGELOG.md](./CHANGELOG.md)。

## 为什么需要 FlowGrid

长期运行的策略、产品、运营和研究项目会不断积累对话与材料：新会话不可能重读全部历史，而普通摘要往往会删掉**“当初为什么这么选”**以及**“哪些方案已经否决”**。

| 没有 FlowGrid | 使用 FlowGrid |
| --- | --- |
| 新开会话或换个模型后，AI 忘了上个月的约束，把已否决的方案又重新提了一遍。 | 启动上下文载入有边界的项目事实，以及 `DECISIONS.md` 里的选择理由、放弃方案和反转条件。 |
| 抽出来的笔记、AI 随口建议和正式拍板混在同一段摘要里，真假难分。 | 原始证据、待审核候选、正式决策和派生视图严格分层，未审核内容不会自动升格。 |
| 活工作台账更新后，旧摘要继续静音生效，误导下一轮协作。 | 基于 SHA-256 的新鲜度检查能识别来源或工作区块变化，在宿主沿用过期结论前触发复核。 |

## 在 AI 宿主里快速开始

克隆仓库并以 editable 模式安装，再把内置的 `flowgrid-operator` skill 安装到本机检测到的 AI 宿主（`~/.codex/skills`、`~/.claude/skills`、`~/.agents/skills`、`~/.hermes/skills`、`~/.zcode/skills`）：

```bash
git clone https://github.com/dlxeva/FlowGrid.git
cd FlowGrid
pip install -e .
flg onboard --skip-demo --yes
```

随后在常用 AI 宿主里打开你的项目目录，直接用自然语言继续即可：

> 用 FLG 管理并继续这个项目。

宿主会自动定位项目、读取已审核和待审核状态、在后台执行必要的 `flg` 命令，只向你汇报实质变化、未解歧义或需要拍板的边界。用户无需手工维护账本。

如果想在一次性目录中体验引导 demo，直接运行 `flg onboard`（不带 `--skip-demo`）。当前宿主集成边界见 [AI 宿主首次使用](./docs/first-run-in-hosts.md) 和 [宿主使用说明](./docs/host-usage.md)。

## 核心机制：三层项目状态

![FlowGrid 项目续接生命周期](./docs/assets/flowgrid-lifecycle.svg)

FlowGrid 将项目状态拆分为权威等级不同的三层：

| 层级 | 内容 | 权威边界 |
| --- | --- | --- |
| **1. 权威来源与正式账本** | 已声明来源文件，以及审核后的 `PROJECT.md`、`FRAMING.md`、`DECISIONS.md`（及可选 `DECISIONS-ARCHIVE.md`）、`SNAPSHOT.md`、`PROGRESS.md` | 当前项目事实，受各来源声明的范围约束 |
| **2. 待审核变化** | 带来源归属与显式跟进状态的 `status: pending_review` patch 和 capture | 仅为候选状态，宿主不得当作已确认事实 |
| **3. 可重建视图** | Context Pack（`resume`）、Continuity Manifest（`manifest`）、Source-backed Work View（`work`）、证据索引与 handoff 输出 | 派生导航与启动材料；可丢弃并从第一、二层随时重建 |

正式账本始终保持人类可读的 Markdown，原始会话留档可回查。任何抽取出的句子或 Agent 提议，在通过审核边界前都不会成为正式决策。

## v0.4 核心能力

### 决策日志与归档关系识别
`DECISIONS.md` 记录**选了什么、为什么选、放弃了什么、反转条件、预期影响**以及显式**决策关系**（`supersedes`、`supports`、`conflicts_with`、`depends_on`）。
- `flg trace <id>` 和 `flg impact <id>` 追溯来源片段并推导可能需要复核的下游决策，不自动修改状态。
- 旧条目归档至 `DECISIONS-ARCHIVE.md` 后，`flg doctor` 将指向归档 ID 的关系识别为信息性的 `Archived relation refs`（不再误报为 `unknown_target` 断链），`flg trace` 明确标出 `(archived)` 且不会悄悄复活归档条目。
- `flg status` 直接从 `DECISIONS.md` 读取实时正式决策总数、状态分布及归档条目数。

### 按任务关键词召回旧决策（Task-aware Context）
当项目积累几十上百条决策后，可使用 `flg context --mode resume --query "关键词或决策ID"` 按显式 ID 和英文词 / 中文二字词确定性召回历史相关决策；非活跃历史单列在只读参考区，命中反转条件时显式提示回查原件。不依赖向量库、远程模型或账本迁移。详见 [任务相关上下文](./docs/product/task-aware-context.md)。

### 来源审阅续接（支持文件 / 引文 / 区块三级绑定）
当会议或新材料改变既有计划时，宿主可通过 `flg source prepare` / `record` 记录实际读过的行范围、字节哈希以及受影响的工作项和判断。
- 目标绑定默认采用整文件哈希（`scope: "file"`），同时支持可选的 **`scope: "quote"`**（唯一引文哈希）和 **`scope: "block"`**（成对单行 `start_marker` / `end_marker` 区块哈希）——修改同一份活台账里的其他无关段落不会再触发误报漂移，而修改被绑定引文或区块本身仍会立刻要求复核。
- 证据变化后旧候选动作自动隐藏；可用 `flg source resolve` 以已复核的新回执接替过期回执并保留完整历史。详见 [来源审阅与处理续接](./docs/product/source-continuity.md)。

### 候选审阅跟进闭环
`flg capture followups` 与 `flg capture followup-record` 明确区分未审候选、已审待证、到期或引用变化触发的重审，以及带明确理由的关闭（`absorbed`、`expired`、`rejected`）。时间变久或引用漂移只触发复核，永不自动升格或静默清空。详见 [候选审阅闭环](./docs/product/candidate-followup.md)。

### Source-backed Work View（对接现有活台账）
如果项目已经在用一份活工作台账或执行文档记录当前事项，直接在 `.flg/state.json` 中声明即可，不必另抄一份：

```json
{
  "work_source": {
    "schema_version": "1",
    "path": "docs/work-ledger.md",
    "start_marker": "<!-- current-work:start -->",
    "end_marker": "<!-- current-work:end -->"
  }
}
```

运行 `flg context --mode work` 会基于声明区块（而非整份文件）的 SHA-256 生成有边界的 `.flg/context/work-view.md`。修改 marker 之外的内容不会让视图过期；修改区块内容会在 `flg doctor --strict` 中报 stale，并在 Continuity Manifest 中隐藏过期行动文本，直到人工或宿主复核并重建。

### 实验性本地任务续接（默认关闭）
按项目显式启用后，`flg task` 跨会话保留任务身份、隔离过期执行尝试、记录未决等待项并核验带版本绑定的本地产物，不改动正式账本。详见 [实验性本地任务续接](./docs/product/task-continuity.md)。

## 核心流程

1. **初始化**：`flg init '项目名' --type proposal`（英文为主账本可加 `--language en`）。
2. **校准 framing**：`flg frame` 检查 `FRAMING.md` 完整度与证据依据。
3. **捕获工作段**：`flg closeout --transcript session-notes.md` 将带说话人标签的原始笔记归档到 `.flg/sessions/` 并生成 patch（不要把 `DECISIONS.md`、`SNAPSHOT.md` 等结构化账本作为普通 closeout 输入）。单条实时判断可用 `flg capture add`。
4. **审核与合并**：
   ```bash
   flg review --patch .flg/patches/<patch-file>.md --report-only --require-decision-impact
   flg review --patch .flg/patches/<patch-file>.md --autonomous --require-decision-impact
   flg merge --patch .flg/patches/<patch-file>.md --yes
   ```
   autonomous review 只吸收带明确用户/客户归属且要素完整的候选；Agent 提议、空壳或含糊项保持 pending。
5. **从有边界上下文续接**：运行 `flg status` 和 `flg context --mode resume --budget 4000`（需要召回旧决策时加 `--query "..."`，紧凑导航用 `--mode manifest` 或 `--mode work`）。

## CLI 参考

宿主通常在后台自动调用这些命令；用户也可以随时直接运行用于检查、自动化和排错。

| 命令 | 用途 |
| --- | --- |
| `flg onboard [--skip-demo] [--yes]` | 检查环境并安装 `flowgrid-operator` skill |
| `flg init <name> [--language en\|zh]` | 初始化项目账本与 `.flg/` 状态 |
| `flg frame` | 检查 framing 完整度并生成 frame patch |
| `flg status` | 查看 `DECISIONS.md` 实时计数、patch、capture 与任务提示 |
| `flg context --mode resume [--query TEXT]` | 生成启动 Context Pack（可选按任务关键词召回旧决策） |
| `flg context --mode manifest \| work` | 生成紧凑 Continuity Manifest 或 Source-backed Work View |
| `flg closeout --transcript <file>` | 归档原始会话并抽取候选变更到 patch |
| `flg session save <file>` | 以稳定路径归档原始会话至 `.flg/sessions/` |
| `flg capture add \| list \| show \| review` | 记录并审核实时判断候选 |
| `flg capture followups \| followup-record` | 跟踪未审、待证、漂移及带理由关闭的候选 |
| `flg review --patch <file> [--report-only \| --autonomous]` | 质量筛查并选择性吸收有明确归属的 patch 候选 |
| `flg merge --patch <file> --yes` | 将已接受决策与常规进展合并进正式账本 |
| `flg patch supersede \| discard <id> --reason <text>` | 正式关闭过期或不可吸收的 patch 并保留审计记录 |
| `flg source inventory \| prepare \| record \| pending \| show` | 盘点来源并登记带版本绑定的审阅范围与目标 |
| `flg source acknowledge \| resolve \| trace` | 确认提示、以新回执接替过期回执或按文件反向追溯 |
| `flg evidence \| trace \| impact <decision-id>` | 查看证据、决策关系（含归档引用）与下游复核影响 |
| `flg doctor [--strict]` / `flg reindex` | 检查跨文件一致性，或从 `DECISIONS.md` 重建证据索引 |
| `flg handoff` / `flg export-handoff` | 生成或导出可续接 handoff 摘要包 |
| `flg task ...` / `flg delivery ...` / `flg wiki ...` | 可选本地任务续接、当前交付契约与 Wiki 索引 |
| `flg audit <path>` / `flg import <source>` | 审计或导入已有项目目录 |

运行 `flg <command> --help` 查看完整参数。

## 项目结构

```text
example-project/
├── PROJECT.md
├── FRAMING.md
├── DECISIONS.md
├── DECISIONS-ARCHIVE.md   # 可选；归档 ID 由 doctor/trace 识别但不复活
├── SNAPSHOT.md
├── PROGRESS.md
├── GOAL_EVOLUTION.md
├── CONSTRAINTS.md
└── .flg/
    ├── CONTRACT.md
    ├── state.json
    ├── processing-receipts.json
    ├── patches/
    ├── captures/
    ├── sessions/
    └── context/
```

## 适用边界与验证

FlowGrid 面向单个项目 owner 或小团队，服务于需要跨会话、跨宿主延续的推导密集型工作（方案、策略、产品与运营治理、研究 brief、复盘）。它**不是**通用项目管理软件、代码 Agent 编排器，也不做绕过审核边界的自动拍板。

FlowGrid 为 **local-first**（而非承诺所有路径绝对离线）：仅在用户显式传入 `--allow-remote-llm` 授权时才会调用远程模型抽取。文件存在、来源健康、自动化测试与真人审核属于各自独立的证据层。

安装后可运行本地验证：

```bash
python -m pytest -q
python scripts/check_current_state.py
FLOWGRID_SMOKE_SOURCE=1 python scripts/smoke_test.py
flg doctor --strict   # 在已初始化的项目目录内运行
```

## 公开评测成绩与相关仓库

[![AML 学术文本榜 #8](https://img.shields.io/badge/AML%20Academic%20Textual-%238-7C3AED)](https://agentmemories.ai/leaderboard/academic/textual)

独立项目 [FlowGrid AML Retriever](https://github.com/dlxeva/flowgrid-aml-retriever) 在首期公开 Agent Memory Leaderboard Academic Textual 赛道位列 **第 8 名**（综合分 **43.98**，与榜首相差 1.08 分）。它与 FlowGrid Core 共享来源、时间状态与冲突保留思路，但属于独立评测系统，不代表 FlowGrid Core 的产品成熟度或用户采用证明。

FlowGrid 生态下的独立实验与核心仓（非 FlowGrid Core 运行时依赖）：

- **[flowgrid-agent-memory](https://github.com/dlxeva/flowgrid-agent-memory)** — 独立的证据优先、受控治理本地 Agent 记忆核（**FlowGrid** 则是面向人与宿主协作的项目状态工作流协议）。
- **[flowgrid-aml-retriever](https://github.com/dlxeva/flowgrid-aml-retriever)** — 面向 Agent Memory Leaderboard 的确定性 `Add`/`Search` 检索实现。
- **[flowgrid-memory-runtime](https://github.com/dlxeva/flowgrid-memory-runtime)** — 面向受控 Agent 记忆的运行时实验。
- **[flowgrid-qwen-memory-agent](https://github.com/dlxeva/flowgrid-qwen-memory-agent)** — Qwen Cloud 记忆 Agent 集成实验。

## 文档索引

- [协议说明](./docs/protocol.md) · [当前状态](./docs/product/current-state.md) · [变更记录](./CHANGELOG.md)
- [Context Pack 契约](./docs/product/context-pack-contract.md) · [任务相关上下文](./docs/product/task-aware-context.md)
- [来源审阅与处理续接](./docs/product/source-continuity.md) · [候选审阅闭环](./docs/product/candidate-followup.md)
- [判断捕获流程](./docs/product/judgment-capture-pipeline.md) · [决策关系](./docs/product/decision-relations-v0.md)
- [实验性本地任务续接](./docs/product/task-continuity.md) · [用户痛点模型](./docs/product/user-pain-model.md)
- [虚构客户方案续接案例](./docs/use-cases/client-solution-continuation.md) · [开发日志](./docs/devlog/README.md)
- [安全策略](./SECURITY.md) · [贡献指南](./CONTRIBUTING.md)

![FlowGrid 当前系统图](./docs/assets/flowgrid-system-map.zh-CN.svg)

## 治理与许可证

FlowGrid Core 采用 [MIT License](./LICENSE)。名称与 logo 使用规则见 [TRADEMARK.md](./TRADEMARK.md)，安全问题报告请遵循 [SECURITY.md](./SECURITY.md)。
