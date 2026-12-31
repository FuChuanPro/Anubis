"""PaperSpine-Plus supporting engine bridge for Anubis v3.0.

Connects Anubis's dual-engine GC-ARIS workflow to:
- PaperSpine writing/followwriting/delivery playbooks & guards
- Bilingual Defensive-Writing Dissolution scanner & hard-invariant verifier
- Academic Figure & Table Studio v2.0 (2015-2022 anti-AI-slop engines)
- Tech Roadmap Studio (editable PPTX/PDF/PNG roadmap renderer)
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .config_loader import ROOT_DIR

PAPERSPINE_ROOT = ROOT_DIR / "engines" / "paperspine_plus"
WRITING_REFS_DIR = PAPERSPINE_ROOT / "writing" / "references"
WRITING_SCRIPTS_DIR = PAPERSPINE_ROOT / "writing" / "scripts"
VISUALS_ROOT = PAPERSPINE_ROOT / "visuals"
FIGURE_STUDIO_DIR = VISUALS_ROOT / "academic_figure_table"
TECH_ROADMAP_DIR = VISUALS_ROOT / "tech_roadmap"

DISSOLUTION_SCRIPT = WRITING_SCRIPTS_DIR / "defensive_dissolution_check.py"
ROADMAP_SCRIPT = TECH_ROADMAP_DIR / "scripts" / "render_roadmap.py"


def _load_dissolution_module():
    if not DISSOLUTION_SCRIPT.is_file():
        raise FileNotFoundError(f"Missing defensive_dissolution_check.py at {DISSOLUTION_SCRIPT}")
    spec = importlib.util.spec_from_file_location("anubis_defensive_dissolution", DISSOLUTION_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module from {DISSOLUTION_SCRIPT}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_paperspine_plus_health() -> dict[str, Any]:
    """Return readiness status for all PaperSpine-Plus sub-engines embedded in Anubis."""
    engines = {
        "paperspine_followwriting": {
            "ready": (WRITING_REFS_DIR / "rewrite.md").is_file()
            and (WRITING_REFS_DIR / "assertive-scientific-writing.md").is_file()
            and (WRITING_REFS_DIR / "target-journal-research.md").is_file(),
            "path": str(WRITING_REFS_DIR.relative_to(ROOT_DIR).as_posix()),
        },
        "defensive_dissolution": {
            "ready": DISSOLUTION_SCRIPT.is_file()
            and (WRITING_REFS_DIR / "defensive-dissolution.md").is_file(),
            "script": str(DISSOLUTION_SCRIPT.relative_to(ROOT_DIR).as_posix()),
            "playbook": str((WRITING_REFS_DIR / "defensive-dissolution.md").relative_to(ROOT_DIR).as_posix()),
        },
        "academic_figure_table_v2": {
            "ready": all(
                (FIGURE_STUDIO_DIR / "engines" / f).is_file()
                for f in (
                    "style_core.py",
                    "origin_matlab_plots.py",
                    "tikz_visio_diagrams.py",
                    "three_line_table.py",
                )
            ),
            "engines_dir": str((FIGURE_STUDIO_DIR / "engines").relative_to(ROOT_DIR).as_posix()),
            "disciplines": sorted(
                p.name
                for p in (FIGURE_STUDIO_DIR / "disciplines").iterdir()
                if p.is_dir() and not p.name.startswith("_")
            )
            if (FIGURE_STUDIO_DIR / "disciplines").is_dir()
            else [],
        },
        "tech_roadmap_studio": {
            "ready": ROADMAP_SCRIPT.is_file()
            and (TECH_ROADMAP_DIR / "references" / "spec_format.md").is_file(),
            "script": str(ROADMAP_SCRIPT.relative_to(ROOT_DIR).as_posix()),
            "disciplines": sorted(
                p.name
                for p in (TECH_ROADMAP_DIR / "disciplines").iterdir()
                if p.is_dir() and not p.name.startswith("_")
            )
            if (TECH_ROADMAP_DIR / "disciplines").is_dir()
            else [],
        },
        "delivery_guards": {
            "ready": (WRITING_SCRIPTS_DIR / "latex_guard.py").is_file()
            and (WRITING_SCRIPTS_DIR / "word_guard.py").is_file(),
            "scripts_dir": str(WRITING_SCRIPTS_DIR.relative_to(ROOT_DIR).as_posix()),
        },
    }
    return {
        "codename": "Anubis PaperSpine-Plus",
        "all_ready": all(item["ready"] for item in engines.values()),
        "engines": engines,
    }


def load_playbook_excerpt(rel_name: str, max_chars: int = 5000) -> str:
    """Read a PaperSpine-Plus or Visual Studio playbook excerpt for prompt injection."""
    candidates = [
        WRITING_REFS_DIR / rel_name,
        FIGURE_STUDIO_DIR / rel_name,
        TECH_ROADMAP_DIR / rel_name,
    ]
    for path in candidates:
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            if len(text) <= max_chars:
                return text
            return text[:max_chars] + f"\n\n... [完整规范见 `{path.relative_to(ROOT_DIR).as_posix()}`] ..."
    return f"（未找到规范文件：`{rel_name}`）"


def run_dissolution_scan(
    manuscript_path: Path,
    venue: str = "general",
    lang: str = "auto",
) -> tuple[dict[str, Any], str]:
    mod = _load_dissolution_module()
    text = manuscript_path.read_text(encoding="utf-8", errors="replace")
    report = mod.scan_defensive_patterns(text, lang=lang, venue=venue, path=manuscript_path.as_posix())
    return asdict(report), mod.scan_to_markdown(report)


def run_dissolution_compare(
    original_path: Path,
    revised_path: Path,
    venue: str = "general",
    lang: str = "auto",
    reference_numbers: set[str] | None = None,
) -> tuple[dict[str, Any], str]:
    mod = _load_dissolution_module()
    orig_text = original_path.read_text(encoding="utf-8", errors="replace")
    rev_text = revised_path.read_text(encoding="utf-8", errors="replace")
    report = mod.verify_dissolution_invariants(
        orig_text,
        rev_text,
        lang=lang,
        venue=venue,
        original_path=original_path.as_posix(),
        revised_path=revised_path.as_posix(),
        reference_numbers=reference_numbers,
    )
    return asdict(report), mod.compare_to_markdown(report)


def run_project_dissolution(
    project_dir: Path,
    venue: str = "general",
    lang: str = "auto",
) -> dict[str, Any]:
    """Run dissolution scan or original-vs-dissolved compare inside an Anubis project."""
    orig_ms = project_dir / "05_conclusion" / "manuscript_current.md"
    dissolved_ms = project_dir / "05b_dissolution" / "manuscript_dissolved.md"
    out_dir = project_dir / "05b_dissolution"
    out_dir.mkdir(parents=True, exist_ok=True)

    if orig_ms.is_file() and dissolved_ms.is_file():
        payload, md = run_dissolution_compare(orig_ms, dissolved_ms, venue=venue, lang=lang)
        mode = "compare"
    elif orig_ms.is_file():
        payload, md = run_dissolution_scan(orig_ms, venue=venue, lang=lang)
        mode = "scan"
    else:
        raise FileNotFoundError(
            f"未找到待检手稿：{orig_ms}（请先完成 05_conclusion 阶段，或提供 --file 参数）。"
        )

    result = {"mode": mode, **payload}
    (out_dir / "dissolution_report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "dissolution_report.md").write_text(md, encoding="utf-8")
    return result


def render_tech_roadmap(spec_json: Path, out_dir: Path, extra_args: list[str] | None = None) -> int:
    if not ROADMAP_SCRIPT.is_file():
        raise FileNotFoundError(f"Tech Roadmap renderer not found: {ROADMAP_SCRIPT}")
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(ROADMAP_SCRIPT), str(spec_json), "-o", str(out_dir), *(extra_args or [])]
    return subprocess.call(cmd)
