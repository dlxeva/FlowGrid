# FlowGrid (FLG)

[English](./README.md) | [简体中文](./README.zh-CN.md)

> A local-first project-state context engine for people who use multiple AI hosts
> and models on rationale-heavy, non-coding work.

> 📝 Background: [Why non-coding projects need a handoff layer](https://aizhiz.com/posts/ai-agent-handoff-non-coding-projects/) · [FlowGrid: preserving judgment across agent handoffs](https://aizhiz.com/posts/2026-08-13-flowgrid-project-continuity/)  
> 背景长文：[代码项目有 Git，非代码项目靠什么让 AI 接力？](https://aizhiz.com/zh/posts/ai-agent-handoff-non-coding-projects/) · [FlowGrid 项目续接实验](https://aizhiz.com/zh/posts/2026-08-13-flowgrid-project-continuity/)

![Version](https://img.shields.io/badge/version-0.4.0a1-4c6ef5)
![Stage](https://img.shields.io/badge/stage-prerelease--validation-4c6ef5)
![Runtime](https://img.shields.io/badge/runtime-local--first-2b8a3e)
![Interface](https://img.shields.io/badge/interface-host%20%2B%20CLI-495057)
[![CI](https://github.com/dlxeva/FlowGrid/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/dlxeva/FlowGrid/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-%3E%3D3.10-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/dlxeva/FlowGrid)](./LICENSE)

FlowGrid keeps the judgment behind a project available across sessions, models, and local AI hosts. It stores reviewed decisions, their evidence, pending candidates, and bounded continuation context as plain files inside your project directory.

The primary interface is natural language in an AI host. The `flg` CLI is the underlying protocol that the host operates and that people can inspect.

> **Current stage (`v0.4.0a1` prerelease validation):** Source-review continuity, scoped target bindings, explicit candidate follow-up, task-aware context queries, archive-aware relations, and opt-in task continuation are implemented on `master`. Longitudinal effectiveness and broader host reliability remain under validation; this is not the stable `v0.4.0` release. See [CHANGELOG.md](./CHANGELOG.md).

## Why FlowGrid

Long-running strategy, product, operations, and research projects accumulate more conversation than the next model should reload—while ordinary summaries strip out **why** a choice was made and **what** was already rejected.

| Without FlowGrid | With FlowGrid |
| --- | --- |
| A new session or different model forgets last month's constraints and re-proposes a rejected path. | Startup context loads bounded project truth plus `DECISIONS.md` rationale, rejected alternatives, and reversal conditions. |
| Extracted notes, agent proposals, and confirmed choices blend into one flat summary. | Raw evidence, pending candidates, confirmed decisions, and derived views stay strictly separated. |
| Updating a live work document silently leaves stale summaries driving the next session. | SHA-256 freshness checks detect changed work blocks and source drift before the host acts on stale claims. |

## Start in an AI Host

Clone and install in editable mode, then install the bundled `flowgrid-operator` skill into detected local hosts (`~/.codex/skills`, `~/.claude/skills`, `~/.agents/skills`, `~/.hermes/skills`, `~/.zcode/skills`):

```bash
git clone https://github.com/dlxeva/FlowGrid.git
cd FlowGrid
pip install -e .
flg onboard --skip-demo --yes
```

Then open your project directory in your usual AI host and speak naturally:

> Use FLG to manage and continue this project.

The host locates the project, reads reviewed and pending state, runs the required `flg` commands in the background, and surfaces only material changes, ambiguities, or decisions that need your input. You should not have to maintain a ledger by hand.

To try a guided sample walkthrough in a disposable directory, run `flg onboard` without `--skip-demo`. See [First run in AI hosts](./docs/first-run-in-hosts.md) and [Host usage](./docs/host-usage.md) for current integration boundaries.

## How It Works: Three-Layer State

![FlowGrid project continuation lifecycle](./docs/assets/flowgrid-lifecycle.svg)

FlowGrid separates project state into three layers with distinct authority:

| Layer | Contents | Authority |
| --- | --- | --- |
| **1. Authoritative sources & formal ledger** | Declared source files plus reviewed `PROJECT.md`, `FRAMING.md`, `DECISIONS.md` (and optional `DECISIONS-ARCHIVE.md`), `SNAPSHOT.md`, and `PROGRESS.md` | Current project truth, bounded by each source's declared scope |
| **2. Pending changes** | `status: pending_review` patches and captures with provenance and explicit follow-up state | Candidate state only; hosts must not present it as confirmed truth |
| **3. Rebuildable views** | Context Packs (`resume`), Continuity Manifest (`manifest`), Source-backed Work View (`work`), evidence index, and handoff output | Derived navigation and startup artifacts; disposable and rebuildable from Layers 1 and 2 |

FlowGrid keeps raw transcripts inspectable, preserves human-readable Markdown for the formal ledger, and never promotes an extracted sentence or agent suggestion into a formal decision without passing the review boundary.

## Core Capabilities (v0.4)

### Decision Logs & Archive-Aware Relations
`DECISIONS.md` records **what** was decided, **why**, **rejected alternatives**, **reversal conditions**, **expected impact**, and explicit **relations** (`supersedes`, `supports`, `conflicts_with`, `depends_on`).
- `flg trace <id>` and `flg impact <id>` inspect evidence episodes and downstream review candidates without auto-mutating state.
- When older entries are moved to `DECISIONS-ARCHIVE.md`, `flg doctor` treats references to archived IDs as informational archive links rather than broken `unknown_target` errors, and `flg trace` labels them `(archived)` without reviving them as active truth.
- `flg status` reads live formal decision totals and status counts directly from `DECISIONS.md`.

### Task-Aware Context Recall
When a project grows past dozens of decisions, `flg context --mode resume --query "<intent>"` retrieves older task-relevant decisions deterministically (by explicit ID and English-word / Chinese-bigram overlap), keeps non-current history in a separate reference-only section, and flags overlapping reversal conditions for source review. No embeddings, remote model, or schema migration are required. See [Task-aware context](./docs/product/task-aware-context.md).

### Source Review Continuity (File, Quote, and Block Scopes)
When a meeting or attachment changes conditions, the host records the exact reviewed line spans, byte hashes, and affected work/judgments via `flg source prepare` / `record`.
- Targets default to full-file binding (`scope: "file"`), and also support opt-in **`scope: "quote"`** (unique anchor text hash) and **`scope: "block"`** (bounded `start_marker` / `end_marker` section hash) so edits to unrelated sections in a live work ledger do not cause false target drift while changes inside the bound quote or block still require review.
- Changed evidence hides stale candidate actions; `flg source resolve` retires a stale receipt through a current reviewed replacement while retaining history. See [Source review and processing continuity](./docs/product/source-continuity.md).

### Explicit Candidate Follow-Up
`flg capture followups` and `flg capture followup-record` separate unreviewed captures from reviewed evidence waits, date/reference-triggered reviews, and explicitly reasoned closures (`absorbed`, `expired`, `rejected`). Age or reference drift requests review—never automatic promotion or silent cleanup. See [Candidate follow-up](./docs/product/candidate-followup.md).

### Source-backed Work View
If your project already maintains a live work ledger, declare it in `.flg/state.json` instead of duplicating status across files:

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

Running `flg context --mode work` builds a bounded `.flg/context/work-view.md` hashed over the declared block (not the whole file). Editing outside the markers does not expire the view; changing the block marks it stale in `flg doctor --strict` and withholds stale action text from the Continuity Manifest until inspected and rebuilt.

### Experimental Opt-In Task Continuation
Disabled by default, `flg task` retains explicit task identity, fences superseded execution attempts, preserves unresolved waits, and checks version-bound local artifacts across sessions without changing formal ledgers. See [Local task continuation](./docs/product/task-continuity.md).

## Core Workflow

1. **Initialize:** `flg init 'Example Project' --type proposal --language en` (omit `--language en` for Chinese-first ledgers).
2. **Frame:** `flg frame` checks `FRAMING.md` completeness and evidence basis.
3. **Capture:** `flg closeout --transcript session-notes.md` archives raw notes under `.flg/sessions/` and extracts a patch (do not feed structured ledger files like `DECISIONS.md` or `SNAPSHOT.md` as raw transcripts). Use `flg capture add` for a single real-time candidate.
4. **Review & Merge:**
   ```bash
   flg review --patch .flg/patches/<patch-file>.md --report-only --require-decision-impact
   flg review --patch .flg/patches/<patch-file>.md --autonomous --require-decision-impact
   flg merge --patch .flg/patches/<patch-file>.md --yes
   ```
   Autonomous review adopts only well-formed candidates with explicit user/client attribution; agent-authored, shell, or ambiguous items stay pending.
5. **Resume:** `flg status` and `flg context --mode resume --budget 4000` (add `--query "..."` for older task-specific judgments, or `--mode manifest` / `--mode work` for compact views).

## CLI Reference

Hosts normally call these commands in the background; they remain directly available for inspection, scripting, and debugging.

| Command | Purpose |
| --- | --- |
| `flg onboard [--skip-demo] [--yes]` | Check environment and install the `flowgrid-operator` skill |
| `flg init <name> [--language en\|zh]` | Initialize a project ledger and `.flg/` state |
| `flg frame` | Check framing completeness and generate a frame patch |
| `flg status` | Show live `DECISIONS.md` counts, patches, captures, and task notices |
| `flg context --mode resume [--query TEXT]` | Build the bounded startup Context Pack (with optional lexical recall) |
| `flg context --mode manifest \| work` | Build the compact Continuity Manifest or Source-backed Work View |
| `flg closeout --transcript <file>` | Archive a raw session and extract candidate changes into a patch |
| `flg session save <file>` | Archive a raw session under `.flg/sessions/` with a stable name |
| `flg capture add \| list \| show \| review` | Capture and review real-time judgment candidates |
| `flg capture followups \| followup-record` | Track waiting, due, drifted, and explicitly closed candidates |
| `flg review --patch <file> [--report-only \| --autonomous]` | Screen and selectively adopt attributed patch candidates |
| `flg merge --patch <file> --yes` | Apply accepted decisions and routine progress to the ledger |
| `flg patch supersede \| discard <id> --reason <text>` | Retire stale or non-adoptable patches while preserving audit trail |
| `flg source inventory \| prepare \| record \| pending \| show` | Discover sources and track version-bound review spans and targets |
| `flg source acknowledge \| resolve \| trace` | Acknowledge notices, retire stale receipts, or reverse-trace files |
| `flg evidence \| trace \| impact <decision-id>` | Inspect provenance, relations (including archived refs), and impact |
| `flg doctor [--strict]` / `flg reindex` | Verify cross-file consistency or rebuild the evidence index |
| `flg handoff` / `flg export-handoff` | Generate or export a resumable handoff summary |
| `flg task ...` / `flg delivery ...` / `flg wiki ...` | Optional task continuation, active delivery contract, and wiki index |
| `flg audit <path>` / `flg import <source>` | Audit or import an existing directory without blind migration |

Run `flg <command> --help` for full options.

## Project Layout

```text
example-project/
├── PROJECT.md
├── FRAMING.md
├── DECISIONS.md
├── DECISIONS-ARCHIVE.md   # optional; archived IDs recognized by doctor/trace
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

## Fit, Boundaries, and Validation

FlowGrid fits a solo project owner or small team carrying rationale-heavy work across sessions and AI hosts (proposals, strategy, product/operations governance, research briefs, retrospectives). It is **not** a generic PM tracker, a coding-agent orchestrator, or an autonomous decision-maker without human review boundaries.

FlowGrid is **local-first**, not local-only by guarantee: optional remote-LLM extraction requires explicit per-command `--allow-remote-llm` consent. Files, source health, automated tests, and human review remain distinct forms of evidence.

Run local verification after installation:

```bash
python -m pytest -q
python scripts/check_current_state.py
FLOWGRID_SMOKE_SOURCE=1 python scripts/smoke_test.py
flg doctor --strict   # inside an initialized project
```

## Public Benchmark & Related Repositories

[![AML Academic Textual #8](https://img.shields.io/badge/AML%20Academic%20Textual-%238-7C3AED)](https://agentmemories.ai/leaderboard/academic/textual)

The standalone [FlowGrid AML Retriever](https://github.com/dlxeva/flowgrid-aml-retriever) ranked **#8** on the first public Agent Memory Leaderboard Academic Textual track (**43.98**, 1.08 points behind #1). It shares provenance and conflict-preservation ideas with FlowGrid Core, but is a separate benchmark system and does not establish FlowGrid Core adoption or general superiority.

Related repositories in the FlowGrid family (independent experiments/cores, not Core runtime dependencies):

- **[flowgrid-agent-memory](https://github.com/dlxeva/flowgrid-agent-memory)** — standalone evidence-first, governed local memory core for AI agents (whereas **FlowGrid** is the human-facing project-state workflow protocol).
- **[flowgrid-aml-retriever](https://github.com/dlxeva/flowgrid-aml-retriever)** — deterministic `Add`/`Search` retriever for the Agent Memory Leaderboard.
- **[flowgrid-memory-runtime](https://github.com/dlxeva/flowgrid-memory-runtime)** — runtime experiment for governed agent memory.
- **[flowgrid-qwen-memory-agent](https://github.com/dlxeva/flowgrid-qwen-memory-agent)** — Qwen Cloud memory-agent integration experiment.

## Documentation

- [Protocol](./docs/protocol.md) · [Current state](./docs/product/current-state.md) · [Changelog](./CHANGELOG.md)
- [Context Pack contract](./docs/product/context-pack-contract.md) · [Task-aware context](./docs/product/task-aware-context.md)
- [Source review continuity](./docs/product/source-continuity.md) · [Candidate follow-up](./docs/product/candidate-followup.md)
- [Judgment capture pipeline](./docs/product/judgment-capture-pipeline.md) · [Decision relations](./docs/product/decision-relations-v0.md)
- [Experimental local task continuation](./docs/product/task-continuity.md) · [User pain model](./docs/product/user-pain-model.md)
- [Synthetic client-solution use case](./docs/use-cases/client-solution-continuation.md) · [Development log](./docs/devlog/README.md)
- [Security policy](./SECURITY.md) · [Contributing](./CONTRIBUTING.md)

![FlowGrid current system map](./docs/assets/flowgrid-system-map.svg)

## Governance and License

FlowGrid Core is released under the [MIT License](./LICENSE). See [TRADEMARK.md](./TRADEMARK.md) for name and logo usage, and [SECURITY.md](./SECURITY.md) for security reports.
