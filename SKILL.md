---
name: anubis
description: >-
  Anubis v3.0 — Dual-engine autonomous research & publication system evolved from GC-ARIS
  (Gemini + Codex parallel collaboration) and supercharged with PaperSpine-Plus
  (reference-guided Followwriting, bilingual D1-D6 Defensive-Writing Dissolution with hard
  numeric/anti-inflation invariants, 2015-2022 classic Academic Figure & Table Studio v2.0,
  and Tech Roadmap Studio). Use whenever the user asks to run, manage, or customize an
  Anubis / upgraded GC-ARIS dual-engine research workflow.
---

# Anubis v3.0 协作协议（Gemini + Codex + PaperSpine-Plus）

- **项目根目录**：`d:\【论文】2027 - 副本\Anubis`
- **统一 CLI**：`python "d:\【论文】2027 - 副本\Anubis\anubis.py"`
- **MCP 服务**：`d:\【论文】2027 - 副本\Anubis\mcp\anubis_mcp.py`

## 核心角色分工（保留原 GC-ARIS 并行合作基石 + PaperSpine 强化支持）

1. **Gemini（Antigravity 主控/作者/视觉架构师）**：
   - `01_proposal`：研究方案设计 + 整篇技术路线初稿（可调用 `tech_roadmap`）。
   - `01b_journal_anchor`：锚定 1–3 本目标期刊与范文学习卡（PaperSpine `target-journal-research`）。
   - `02_data`（并行 Gemini 轨）：文献调研、定性证据与双端数据互评归并。
   - `03_draft`：范文驱动论文初稿（PaperSpine `Followwriting`，待测结果强制使用 `<!-- EXP_ANCHOR: EXP_ID -->`）。
   - `04b_visuals`（新增）：基于 Codex `metrics.json` 调用 `engines/paperspine_plus/visuals/`（`academic_figure_table` v2.0 + `tech_roadmap`）绘制反 AI 感经典矢量图、三线表与路线图，并执行视觉自检。
   - `05_conclusion`：回填全部实验锚点并更新 `00_meta/claims_ledger.jsonl`。
   - `05b_dissolution`（新增）：执行中英双语 D1–D6 防御性消解与目标期刊语调校准，运行 `python anubis.py dissolve <slug> --venue <profile>` 确保零篡改/防夸大硬不变量 `PASS`。
   - `06b_second_review`（并行 Gemini 编辑轨）：与 Codex 编辑轨并行评估录用潜力、创新锋芒并汇总共识。
   - `07_delivery`（新增）：产出干净投稿包（DOCX/LaTeX/PDF + 矢量图包）与复现证据包。
2. **Codex / GPT CLI（实验执行者 + 独立审稿人）**：
   - `02_data`（并行 Codex 轨，`workspace-write`）：`python anubis.py codex-run <slug> data_codex`。
   - `04_experiments`（`workspace-write`）：`python anubis.py codex-run <slug> experiments`，产出可复现代码、日志与 `metrics.json`。
   - `06a_first_review`（`read-only` + JSON Schema）：先运行 `python anubis.py audit <slug>`，再运行 `codex-run <slug> first_review`。
   - `06b_second_review`（并行 Codex 编辑轨，`read-only`）：`codex-run <slug> second_review_codex`（含 `anti_defensiveness_check`）。

## 常用命令速查

```powershell
python "d:\【论文】2027 - 副本\Anubis\anubis.py" doctor
python "d:\【论文】2027 - 副本\Anubis\anubis.py" init <slug> --title "..." --topic "..." --mode gate --profile general
python "d:\【论文】2027 - 副本\Anubis\anubis.py" render-prompt <slug> <stage_key>
python "d:\【论文】2027 - 副本\Anubis\anubis.py" dissolve <slug> --venue epidemiology
python "d:\【论文】2027 - 副本\Anubis\anubis.py" visuals <slug>
python "d:\【论文】2027 - 副本\Anubis\anubis.py" audit <slug>
python "d:\【论文】2027 - 副本\Anubis\anubis.py" codex-run <slug> <data_codex|experiments|first_review|second_review_codex>
```
