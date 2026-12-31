# Anubis v3.0 — 双引擎自主科研与高阶发表系统

> **前身演进**：由 **GC-ARIS v2.0（Gemini + Codex 并行协作研究系统）** 全面进化更名而来。  
> **核心理念**：完整保留 GC-ARIS 原有的 **Gemini ↔ Codex 双引擎并行协作、沙箱隔离、JSON Schema 强契约与双审对抗闭环**，并将 **PaperSpine 强化版**（范文仿写 Followwriting + 中英双语防御性消解 + 2015–2022 反 AI 感经典科研图表与三线表 v2.0 + 整篇论文技术路线图工作室）深度嵌入为底盘支撑引擎，在原有流水线上新增三大高回报环节（`04b_visuals`、`05b_dissolution`、`07_delivery`）。

---

## 1. Anubis v3.0 全链路 11 阶段协作架构

```mermaid
flowchart TD
    U["用户提出研究题目与投稿目标"] --> S1["01_proposal · 研究方案与路线初稿 (Gemini)<br/>支撑: PaperSpine 立题 + Tech Roadmap"]
    S1 --> S1B["01b_journal_anchor · 目标期刊锚定 (Gemini)<br/>支撑: PaperSpine target-journal-research"]
    S1B --> S2["02_data · 同题并行数据收集与互评 (Gemini ∥ Codex workspace-write)<br/>【完整保留原双端并行核心】"]
    S2 --> S3["03_draft · 范文驱动论文初稿 (Gemini · EXP_ANCHOR)<br/>支撑: PaperSpine Followwriting"]
    S3 --> S4["04_experiments · 实验代码与实证执行 (Codex workspace-write)<br/>metrics.json + code + logs"]
    S4 --> S4B["04b_visuals · 【新增】经典出版级图表/三线表/技术路线图 (Gemini)<br/>支撑: Academic Figure Studio v2.0 + Tech Roadmap"]
    S4B --> S5["05_conclusion · 实验回填与结论凝练 (Gemini)<br/>claims_ledger.jsonl + manuscript_current.md"]
    S5 --> S5B["05b_dissolution · 【新增】防御性消解与目标期刊语调校准 (Gemini + 硬门控)<br/>支撑: Defensive-Writing Dissolution D1–D6 + 零篡改校验"]
    S5B --> A0["静态程序化审计 (core/auditor.py)<br/>锚点 + 指标 + 视觉清单 + 防御性消解硬不变量"]
    A0 --> S6A["06a_first_review · 严谨性初审 (Codex read-only + JSON Schema)<br/>Evidence-to-Claim + 统计合规"]
    S6A --> S6B["06b_second_review · 并行编辑二审与共识 (Gemini ∥ Codex read-only)<br/>录用潜力 + anti_defensiveness_check"]
    S6B --> V{"审稿判决 verdict"}
    V -->|"ACCEPT"| S7["07_delivery · 【新增】多格式出版交付与证据封包 (Gemini)<br/>DOCX / LaTeX / PDF + 600DPI矢量图 + 完整证据链"]
    V -->|"REVISE_DISSOLUTION"| S5B
    V -->|"REVISE_VISUALS"| S4B
    V -->|"REVISE_CONCLUSION_OR_DRAFT"| S5
    V -->|"REVISE_EXPERIMENTS"| S4
    V -->|"REVISE_DATA"| S2
```

---

## 2. 模块边界与目录规划

| 层级 | 目录路径 | 核心职责 |
| :--- | :--- | :--- |
| **顶层入口** | `anubis.py`、`config/pipeline_anubis.yaml` | Anubis v3.0 统一入口（默认初始化 11 阶段流水线，100% 向下兼容 GC-ARIS v1/v2 项目）。 |
| **双引擎核心骨架** | `core/`（`cli.py`, `codex_bridge.py`, `state_manager.py`, `handoff.py`, `context_builder.py`, `auditor.py`, `paperspine_bridge.py`, `dashboard.py`, `quota_tracker.py`, `monitor.py`） | 管理 Gemini ↔ Codex 双端并行状态机、沙箱调用、提示词动态装配、静态硬审计、实时额度看板与 PaperSpine-Plus 桥接。 |
| **PaperSpine 强化支撑引擎** | `engines/paperspine_plus/writing/` | 内置 PaperSpine 全部核心写作/审稿手册 + **防御性消解协议（`defensive-dissolution.md`）** + 确定性不变量校验器（`defensive_dissolution_check.py`, `latex_guard.py`, `word_guard.py`）。 |
| **经典科研视觉引擎** | `engines/paperspine_plus/visuals/academic_figure_table/`、`engines/paperspine_plus/visuals/tech_roadmap/` | 2015–2022 反 AI 感 Visio/TikZ/Origin/MATLAB/国标三线表引擎 + 整篇论文可编辑 PPTX/PDF/PNG 技术路线图渲染器。 |
| **契约与提示词层** | `prompts/`（13 个阶段提示词）、`schemas/`（5 个强类型 JSON Schema）、`config/profiles/` | 严控每阶段双端角色职责、学科规则与结构化验收标准。 |
| **前端监控台（全视之眼）** | `core/dashboard.py`、`core/dashboard_ui.py`、`assets/all_seeing_eye_*`、`scripts/launch_dashboard.pyw` | **「全视之眼 · THE ALL-SEEING EYE」** 埃及神话风（黑曜石×青金石×圣金×尼罗青）双端合作专监台：仅监控双端合作项目（自动静默屏蔽无关单端对话），内置 Anubis v3.0 11 阶进度轨、PaperSpine-Plus 引擎状态条与一键 `05b` 防御消解校验。 |
| **MCP 协作层** | `mcp/anubis_mcp.py`（新版 10 工具）+ `mcp/codex_partner_mcp.py`（兼容旧版） | 零依赖 stdio MCP Server，供 Antigravity/Gemini 直接调用 Codex 执行、防御性消解与静态审计。 |

---

## 3. 快速上手命令

```powershell
# 1. 全系统体检（Codex CLI + PaperSpine-Plus 四大支撑引擎）
python anubis.py doctor

# 2. 初始化 Anubis v3.0 11阶段双引擎项目
python anubis.py init my-paper --title "Paper Title" --topic "Research Topic" --mode gate --profile general

# 3. 执行 Codex 阶段（数据采集 / 实验执行 / 初审 / 并行二审）
python anubis.py codex-run my-paper experiments
python anubis.py codex-run my-paper first_review

# 4. 执行防御性消解扫描或硬不变量对比校验
python anubis.py dissolve my-paper --venue epidemiology
python anubis.py dissolve --compare orig.md revised.md --venue epidemiology --markdown

# 5. 检查经典科研视觉引擎状态 / 渲染技术路线图
python anubis.py visuals my-paper
python anubis.py roadmap path/to/spec.json -o out_dir

# 6. 静态硬审计（含锚点、指标、视觉清单、防御性消解零篡改不变量）
python anubis.py audit my-paper

# 7. 启动「全视之眼 · THE ALL-SEEING EYE」合作项目实时监控台（或安装开始菜单快捷方式）
python anubis.py monitor my-paper --pretty
python anubis.py dashboard
powershell -ExecutionPolicy Bypass -File scripts/install_start_menu.ps1
```

---

## 4. 自动化测试验证

```powershell
python -m unittest tests/test_void_watcher.py tests/test_anubis_v3.py -v
```
- `tests/test_void_watcher.py`：47 项原 GC-ARIS / Void Watcher 回归测试（确保并行机制、额度监控、严格 Schema 零退化）。
- `tests/test_anubis_v3.py`：Anubis v3.0 11 阶段流水线、`paperspine_bridge`、防御性消解硬门控拦截、视觉引擎检查、`anubis.py` CLI 与 `anubis_mcp.py` 集成测试。
