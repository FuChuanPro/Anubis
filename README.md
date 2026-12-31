<p align="center">
  <img src="assets/all_seeing_eye_logo.svg" alt="全视之眼 · THE ALL-SEEING EYE" width="128" height="128" />
</p>

<h1 align="center">Anubis v3.0 × 全视之眼（THE ALL-SEEING EYE）</h1>

<p align="center">
  <strong>双引擎自主科研与高阶发表系统（Gemini × Codex） + PaperSpine-Plus 支撑引擎 + 全套科研 Skills & 工作流 + 埃及神话风桌面监控台</strong>
</p>

---

> **架构演进**：由 **GC-ARIS v2.0（Gemini + Codex 并行协作研究系统）** 全面升级更名为 **Anubis v3.0**，监控前端全面重构更名为 **「全视之眼 · THE ALL-SEEING EYE」**。  
> **核心理念**：完整保留 GC-ARIS 原有的 **Gemini ↔ Codex 双引擎并行协作、沙箱隔离、JSON Schema 强契约与双审对抗闭环**，并将 **PaperSpine-Plus**（范文仿写 Followwriting + 中英双语 D1–D6 防御性消解 + 2015–2022 反 AI 感经典科研图表与三线表 v2.0 + 整篇论文技术路线图工作室）深度嵌入为底盘支撑引擎，在原有流水线上新增三大高回报环节（`04b_visuals`、`05b_dissolution`、`07_delivery`）。

---

## 1. Anubis v3.0 全链路 11 阶段协作工作流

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

## 2. 「全视之眼 · THE ALL-SEEING EYE」合作项目专监桌面 App

- **埃及神话美学**：黑曜石 × 青金石夜幕画布、圣金（`#F2CE6C / #D4A537`）发丝边与尼罗青（`#2DD4BF`）遥测光效，搭配原生多 DPI 荷鲁斯之眼（Wedjat）矢量与 Windows 11 任务栏图标（`assets/all_seeing_eye_logo.ico`）。
- **纯净合作专监模式**：仅监控 Gemini × Codex 双端合作项目与双端总控中枢，自动静默过滤非合作单端闲聊；游戏全屏自动触发免打扰结界。
- **Anubis v3.0 专属遥测**：自适应 6×2 十一阶段圣金进度轨（高亮 `04b / 05b / 07` v3 阶段）、PaperSpine-Plus 5 引擎实时就绪状态条、卡片一键触发 `05b` 防御消解不变量校验与任意阶段加跑一轮（Repeat Round）。

---

## 3. 全套集成模块、Skills 与工作流目录

| 层级 | 目录路径 | 核心职责 |
| :--- | :--- | :--- |
| **顶层入口与工作流配置** | `anubis.py`、`config/pipeline_anubis.yaml`、`config/pipeline.yaml` | Anubis v3.0 统一 CLI（默认初始化 11 阶段流水线，100% 向下兼容 GC-ARIS v1/v2 项目）。 |
| **双引擎核心骨架** | `core/`（`cli.py`, `codex_bridge.py`, `state_manager.py`, `handoff.py`, `context_builder.py`, `auditor.py`, `paperspine_bridge.py`, `quota_tracker.py`, `monitor.py`, `notifier.py`） | 管理 Gemini ↔ Codex 双端并行状态机、沙箱调用、提示词动态装配、静态硬审计、实时额度监测与 PaperSpine-Plus 桥接。 |
| **前端监控 App（全视之眼）** | `core/dashboard.py`、`core/dashboard_ui.py`、`assets/all_seeing_eye_*`、`scripts/launch_dashboard.pyw`、`scripts/install_start_menu.ps1` | 零构建依赖的「全视之眼」本地桌面 App（Edge/Chrome `--app` 无边框窗口 + 原生任务栏图标 + 合作项目实时监控）。 |
| **PaperSpine-Plus 支撑引擎** | `engines/paperspine_plus/writing/`、`engines/paperspine_plus/visuals/` | 内嵌 PaperSpine 写作/审稿手册 + 双语防御性消解器（`defensive_dissolution_check.py`）+ `latex_guard.py` / `word_guard.py` + 经典科研图表 v2.0 + 技术路线图渲染器。 |
| **全套 Agent Skills（可直接安装）** | `skills/anubis/`、`skills/gemini-codex-aris/`、`skills/academic-figure-table/`、`skills/tech-roadmap/`、`skills/yingfenshen-deai/` | 打包全部 5 大科研与出版 Skill（Anubis v3.0 主工作流、GC-ARIS v2.0、经典科研图表与三线表 v2.0、整篇论文技术路线图、影分身降 AI），复制到任意工作区 `.agents/skills/` 即可即插即用。 |
| **契约、提示词与 MCP 层** | `prompts/`（13 阶段提示词）、`schemas/`（5 强类型 JSON Schema）、`mcp/anubis_mcp.py`（10 工具） | 严控每阶段双端角色职责与验收标准；零依赖 stdio MCP Server 供 Antigravity/Gemini 直接调度 Codex 与防御消解审计。 |

> 同步独立维护的 PaperSpine 强化分支仓库：[FuChuanPro/PaperSpine-Plus](https://github.com/FuChuanPro/PaperSpine-Plus)（包含 `main`、`feat/defensive-dissolution` 与 `feat/unified-codex-studio` 分支）。

---

## 4. 快速上手命令

```powershell
# 1. 全系统体检（Codex CLI + PaperSpine-Plus 五大支撑引擎）
python anubis.py doctor

# 2. 启动「全视之眼 · THE ALL-SEEING EYE」合作项目实时监控台
python anubis.py dashboard

# 3. 安装 Windows 开始菜单快捷方式（全视之眼 + 荷鲁斯之眼原生图标）
powershell -ExecutionPolicy Bypass -File scripts/install_start_menu.ps1

# 4. 初始化 Anubis v3.0 11 阶段双引擎合作项目
python anubis.py init my-paper --title "Paper Title" --topic "Research Topic" --mode gate --profile general

# 5. 执行 Codex 阶段 / 防御性消解校验 / 视觉引擎检查 / 静态硬审计
python anubis.py codex-run my-paper experiments
python anubis.py dissolve my-paper --venue epidemiology
python anubis.py visuals my-paper
python anubis.py audit my-paper
```

---

## 5. 自动化测试验证

```powershell
python -m unittest tests/test_void_watcher.py tests/test_anubis_v3.py -v
```
- `tests/test_void_watcher.py`：47 项原 GC-ARIS 回归测试（确保并行机制、额度监控、严格 Schema 零退化）。
- `tests/test_anubis_v3.py`：7 项 Anubis v3.0 & 全视之眼集成测试（11 阶段流水线、PaperSpine-Plus 健康检查、防御性消解硬门控、全视之眼合作专监过滤与 HTTP 实盘端点验证）。
