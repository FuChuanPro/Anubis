# Anubis v3.0 架构设计文档（GC-ARIS × PaperSpine-Plus）

## 1. 为什么叫 Anubis（阿努比斯）？

在科研自动化工作流中，最危险的两极是：**过度发散导致数据幻觉** vs. **过度审计导致全文防御性过重、丧失发表锋芒**。  
**Anubis v3.0** 以“真理之秤（平衡严谨与锋芒）”为设计哲学：
- **左盘（严谨性护盾）**：继承 **GC-ARIS v2.0** 的 Gemini ↔ Codex 双引擎沙箱隔离、实证代码执行、`metrics.json` 锚点回填、`claims_ledger.jsonl` 证据链与 `read-only` 严谨初审；
- **右盘（发表锋芒与视觉出版力）**：深度融合 **PaperSpine 强化版**（范文驱动 Followwriting、D1–D6 双语防御性消解与目标期刊语调校准、2015–2022 经典反 AI 感图表/三线表 v2.0 与技术路线图工作室）。

## 2. 从 GC-ARIS v2.0 到 Anubis v3.0 的增量演进

| 演进维度 | GC-ARIS v2.0 | Anubis v3.0（究极强化版） |
| :--- | :--- | :--- |
| **流程骨架** | 8 阶段（含 `02_data` 与 `06b_second_review` 双端并行） | **11 阶段**：100% 保留原 8 阶段及全部并行机制，新增 `04b_visuals`、`05b_dissolution`、`07_delivery` 三大高回报环节（且向下兼容 v1/v2 项目）。 |
| **写作支撑** | 提示词级反防御宪章 | 嵌入完整 **PaperSpine Followwriting + Assertive Scientific Writing** 方法论与 `context_builder` 自动规范注入。 |
| **去防御化保障** | 仅依赖二审人工/LLM 软提示 | 升级为 **软硬双保险**：`05b_dissolution` 专章消解 + `defensive_dissolution_check.py` 确定性扫描/硬不变量校验 + `core/auditor.py` 自动拦截数值篡改与非法因果/显著性夸大。 |
| **科研制图与三线表** | 依赖 Codex 临时手写 matplotlib | 内置 **Academic Figure & Table Studio v2.0**（Visio/TikZ/Origin/MATLAB/国标三线表）与 **Tech Roadmap Studio**（可编辑 PPTX/PDF/PNG 路线图），强制执行反 AI 感视觉 QA 门禁。 |
| **出版级交付** | Markdown 终稿 + Excel 核对表 | 新增 `07_delivery`：联动 PaperSpine `latex_guard.py` / `word_guard.py` 输出干净投稿包 + 本地复现证据包。 |
| **统一接口** | `core/cli.py` + `codex_partner_mcp.py` | 升级为 `anubis.py` + `mcp/anubis_mcp.py`（10 个原生 MCP 工具），新增 `dissolve`、`visuals`、`roadmap` 命令。 |

## 3. 分阶段演进规划（Module Roadmap）

1. **M1 · 双引擎协作内核（已稳定）**：`core/codex_bridge.py`、`state_manager.py`、`handoff.py`、`dashboard.py`、`quota_tracker.py`。
2. **M2 · PaperSpine 写作与防御性消解引擎（v3.0 已集成）**：`core/paperspine_bridge.py`、`engines/paperspine_plus/writing/`、`05b_dissolution` 阶段与 `auditor.py` 硬门控。
3. **M3 · 经典视觉与技术路线图引擎（v3.0 已集成）**：`engines/paperspine_plus/visuals/`、`04b_visuals` 阶段与 `anubis.py visuals / roadmap`。
4. **M4 · 深度自动化联动（v3.1 规划）**：
   - 将 `04_experiments/metrics.json` 自动映射为 `origin_matlab_plots.py` / `three_line_table.py` 预设配置；
   - 在 `core/dashboard.py` Web 看板中可视化呈现 11 阶段进度、D1–D6 防御密度曲线与视觉 QA 缩略图。
