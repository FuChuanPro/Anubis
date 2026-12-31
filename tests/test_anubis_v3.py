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

    def test_all_seeing_eye_assets_and_ui_collab_only(self) -> None:
        from core import dashboard, dashboard_ui

        assets_dir = config_loader.ROOT_DIR / "assets"
        for fname in (
            "all_seeing_eye_logo.svg",
            "all_seeing_eye_mark.svg",
            "all_seeing_eye_logo.png",
            "all_seeing_eye_32.png",
            "all_seeing_eye_48.png",
            "all_seeing_eye_logo.ico",
        ):
            p = assets_dir / fname
            self.assertTrue(p.is_file() and p.stat().st_size > 100, f"Missing or empty asset: {fname}")

        html = dashboard_ui.DASHBOARD_HTML
        self.assertIn("全视之眼 · THE ALL-SEEING EYE", html)
        self.assertIn("all_seeing_eye_logo.svg", html)
        self.assertIn("all_seeing_eye_logo.ico", html)
        # Collaborative-projects-only: solo stream views must be removed
        self.assertNotIn('id="view-antigravity"', html)
        self.assertNotIn('id="view-codex"', html)
        self.assertNotIn('id="ovAgyStream"', html)
        self.assertNotIn('id="ovCxStream"', html)
        # Anubis v3.0 stages & built-in concise manual exposed in UI
        for sid in ("04b_visuals", "05b_dissolution", "07_delivery", 'id="view-manual"', "简明使用说明书"):
            self.assertIn(sid, html)
        self.assertIn("paperspine_followwriting", html)

    def test_all_seeing_eye_collab_only_payload_and_http_endpoints(self) -> None:
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer
        from core import dashboard

        # Mock solo + collaborative sessions to verify solo sessions are filtered out
        fake_agy = [
            {"item_key": "antigravity:solo1", "conversation_id": "solo1", "state": "completed", "is_collaborative": False, "is_master_control": False},
            {"item_key": "antigravity:col1", "conversation_id": "col1", "state": "responding", "is_collaborative": True, "is_master_control": False},
        ]
        fake_cx = [
            {"item_key": "codex:solo2", "session_id": "solo2", "state": "waiting_for_user", "is_collaborative": False, "is_master_control": False},
            {"item_key": "codex:master1", "session_id": "master1", "state": "completed", "is_collaborative": False, "is_master_control": True},
        ]
        with patch.object(dashboard, "list_all_projects", return_value=[]), \
             patch.object(dashboard, "list_antigravity_sessions", return_value=fake_agy), \
             patch.object(dashboard, "list_associated_codex_sessions", return_value=fake_cx), \
             patch.object(dashboard, "_annotate_sessions_with_collab_and_viewed", return_value=(fake_agy, fake_cx, [])), \
             patch.object(dashboard, "bind_shared_receipts", return_value=[]), \
             patch.object(dashboard, "_get_quotas_nonblocking", return_value={"antigravity": {}, "codex": {}}), \
             patch.object(dashboard, "_invalidate_overview_async", return_value=None):
            payload = dashboard.build_overview_payload(force_quota=False)

        self.assertTrue(payload["collab_only"])
        self.assertEqual(payload["app_name"], "全视之眼 · THE ALL-SEEING EYE")
        self.assertEqual(payload["solo_filtered_count"], 2)
        self.assertEqual(len(payload["antigravity_sessions"]), 1)
        self.assertEqual(payload["antigravity_sessions"][0]["conversation_id"], "col1")
        self.assertEqual(len(payload["associated_sessions"]), 1)
        self.assertEqual(payload["associated_sessions"][0]["session_id"], "master1")
        self.assertTrue(payload["paperspine_plus"]["all_ready"])

        # Live ephemeral HTTP server smoke test for All-Seeing Eye routes
        srv = ThreadingHTTPServer(("127.0.0.1", 0), dashboard.DashboardHandler)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        base = f"http://127.0.0.1:{port}"

        with opener.open(f"{base}/api/health", timeout=3) as r:
            health = json.loads(r.read().decode("utf-8"))
        self.assertEqual(health["service"], "anubis-all-seeing-eye")

        with opener.open(f"{base}/api/manual", timeout=3) as r:
            man = json.loads(r.read().decode("utf-8"))
        self.assertTrue(man["ok"])
        self.assertIn("全视之眼", man["app_name"])
        self.assertTrue(Path(man["readme_path"]).is_file())

        with opener.open(f"{base}/assets/all_seeing_eye_logo.ico", timeout=3) as r:
            ico_bytes = r.read()
        self.assertGreater(len(ico_bytes), 500)

        with opener.open(f"{base}/api/visuals", timeout=3) as r:
            vis = json.loads(r.read().decode("utf-8"))
        self.assertTrue(vis["ok"])
        self.assertTrue(vis["paperspine_plus"]["all_ready"])

        # POST /api/projects/create defaults to Anubis v3.0 11-stage
        with patch.object(dashboard, "_invalidate_overview_async", return_value=None):
            req = urllib.request.Request(
                f"{base}/api/projects/create",
                data=json.dumps({"title": "Eye Test Project", "slug": "eye-test"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=5) as r:
                created = json.loads(r.read().decode("utf-8"))
            self.assertTrue(created["ok"])
            self.assertEqual(created["pipeline_version"], "3.0")
            pdir = Path(created["project_dir"])
            self.assertTrue(sm.is_v3(sm.load_state(pdir)))

            # POST /api/projects/dissolve works end-to-end on v3.0 project
            (pdir / "05_conclusion" / "manuscript_current.md").write_text(
                "Observed effect was 12.4% (95% CI 8.1% to 16.7%).",
                encoding="utf-8",
            )
            req_d = urllib.request.Request(
                f"{base}/api/projects/dissolve",
                data=json.dumps({"slug": "eye-test", "venue": "general"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req_d, timeout=5) as r:
                dres = json.loads(r.read().decode("utf-8"))
            self.assertTrue(dres["ok"])
            self.assertTrue(dres["passed"])


if __name__ == "__main__":
    unittest.main()
