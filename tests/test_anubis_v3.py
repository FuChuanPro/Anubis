"""Integration tests for Anubis v3.0 (GC-ARIS Dual-Engine + PaperSpine-Plus)."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import anubis
from core import auditor, config_loader, context_builder, handoff, paperspine_bridge, state_manager as sm
from mcp import anubis_mcp


class AnubisV3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.projects_dir = Path(self.tmp.name) / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.p1 = patch.object(sm, "PROJECTS_DIR", self.projects_dir)
        self.p2 = patch.object(config_loader, "PROJECTS_DIR", self.projects_dir)
        self.p1.start()
        self.p2.start()
        self.addCleanup(self.p1.stop)
        self.addCleanup(self.p2.stop)

    def test_paperspine_plus_all_engines_ready(self) -> None:
        health = paperspine_bridge.check_paperspine_plus_health()
        self.assertTrue(health["all_ready"], health)
        for key in (
            "paperspine_followwriting",
            "defensive_dissolution",
            "academic_figure_table_v2",
            "tech_roadmap_studio",
            "delivery_guards",
        ):
            self.assertTrue(health["engines"][key]["ready"], key)

    def test_anubis_v3_init_11_stages_and_progress(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = anubis.main([
                "init", "anubis-demo",
                "--title", "Anubis Demo Study",
                "--topic", "Dual-engine research",
                "--mode", "gate",
                "--profile", "general",
            ])
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["schema_version"], "3.0")

        proj_dir = Path(payload["project_dir"])
        state = sm.load_state(proj_dir)
        self.assertTrue(sm.is_v3(state))
        self.assertEqual(state["codename"], "Anubis")
        self.assertEqual(len(state["stages"]), 11)
        for sid in ("04b_visuals", "05b_dissolution", "07_delivery"):
            self.assertIn(sid, state["stages"])
            self.assertTrue((proj_dir / sid).is_dir())
        # Parallel tracks preserved intact
        self.assertIn("02_data", state["parallel_tracks"])
        self.assertIn("06b_second_review", state["parallel_tracks"])

        prog = handoff.compute_project_progress(state)
        self.assertEqual(prog["total_steps"], 11)
        self.assertEqual(prog["current_step_key"], "01_proposal")

    def test_new_v3_prompts_render_with_embedded_playbooks(self) -> None:
        proj_dir = sm.init_project("anubis-prompts", "Demo", "Topic", pipeline_version="3.0")
        p_vis = context_builder.build_stage_prompt(proj_dir, "04b_visuals")
        self.assertIn("04b_visuals", p_vis)
        self.assertIn("PaperSpine-Plus Visual Studio", p_vis)

        p_dis = context_builder.build_stage_prompt(proj_dir, "05b_dissolution")
        self.assertIn("05b_dissolution", p_dis)
        self.assertIn("D1", p_dis)

        p_del = context_builder.build_stage_prompt(proj_dir, "07_delivery")
        self.assertIn("07_delivery", p_del)
        self.assertIn("latex_guard.py", p_del)

    def test_dissolution_cli_and_auditor_hard_invariants(self) -> None:
        proj_dir = sm.init_project("anubis-audit", "Demo", "Topic", pipeline_version="3.0")
        (proj_dir / "05_conclusion" / "manuscript_current.md").write_text(
            "Predicted endurance was 18.7 s longer (95% CI 7.3 to 30.2). "
            "The contribution of daily movement remains uncertain.",
            encoding="utf-8",
        )
        # Valid dissolved manuscript: keeps numbers, dissolves defensive wording
        (proj_dir / "05b_dissolution" / "manuscript_dissolved.md").write_text(
            "Reallocating sedentary time to MVPA predicted 18.7 s longer endurance (95% CI 7.3 to 30.2).",
            encoding="utf-8",
        )
        res = paperspine_bridge.run_project_dissolution(proj_dir, venue="epidemiology")
        self.assertEqual(res["mode"], "compare")
        self.assertTrue(res["invariants_ok"])
        self.assertGreater(res["hits_reduced"], 0)
        self.assertTrue((proj_dir / "05b_dissolution" / "dissolution_report.json").is_file())
        self.assertTrue((proj_dir / "05b_dissolution" / "dissolution_report.md").is_file())

        # Now inject a fabricated number and verify auditor catches it as critical!
        (proj_dir / "05b_dissolution" / "manuscript_dissolved.md").write_text(
            "Reallocating sedentary time to MVPA predicted 25.9 s longer endurance (95% CI 7.3 to 30.2).",
            encoding="utf-8",
        )
        audit = auditor.run_static_audit(proj_dir)
        codes = [f["code"] for f in audit["findings"]]
        self.assertIn("DISSOLUTION_INVARIANT_VIOLATION", codes)
        self.assertFalse(audit["passed"])

    def test_anubis_mcp_tools_exposed(self) -> None:
        names = {t["name"] for t in anubis_mcp.TOOLS}
        for required in (
            "anubis_doctor",
            "anubis_init",
            "anubis_codex_run",
            "anubis_dissolve",
            "anubis_visuals_status",
            "anubis_audit",
        ):
            self.assertIn(required, names)


if __name__ == "__main__":
    unittest.main()
