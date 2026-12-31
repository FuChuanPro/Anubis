"""Offline regression suite. Only disposable Python children and temporary cache files."""

import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import xml.etree.ElementTree as ET
import zipfile
from contextlib import redirect_stdout
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

from core import auditor, cli, config_loader, handoff, state_manager as sm
from core import codex_bridge as bridge
from core import master_control as master
from core import quota_tracker as quota
from core import win_silent
from core.handoff import compute_project_progress
from core.process_io import ProcessIO


class ProgressTests(unittest.TestCase):
    def test_default_six_steps(self):
        state = {"current_stage": "03_draft", "stages": {
            "01_proposal": {"status": "done"}, "02_data": {"status": "done"},
        }}
        p = compute_project_progress(state)
        self.assertEqual((p["total_steps"], p["completed_steps"], p["remaining_steps"]), (6, 2, 4))
        self.assertEqual((p["lifecycle_phase"], p["lifecycle_label"]), ("in_progress", "进行中"))
        self.assertEqual(p["current_step_key"], "03_draft")
        self.assertEqual([s["status"] for s in p["steps"]], ["done"] * 2 + ["active"] + ["pending"] * 3)
        # Active step contributes 0.15 normally and 0.40 while responding.
        self.assertEqual(p["percent"], 36)
        self.assertEqual(compute_project_progress(state, {"state": "responding"})["percent"], 40)

    def test_custom_steps_and_revision(self):
        state = {"pipeline_steps": [{"status": "done"}, {"name": "复核", "status": "needs_revision"}, {}]}
        p = compute_project_progress(state, {"state": "responding"})
        self.assertEqual((p["total_steps"], p["remaining_steps"], p["percent"]), (3, 2, 47))
        self.assertEqual((p["current_step_index"], p["current_step_name"]), (2, "复核"))
        self.assertEqual(p["steps"][1]["status_label"], "待修订")
        self.assertFalse(p["maintenance_active"])

    def test_auto_maintenance_for_any_length(self):
        for n in (1, 5, 13):
            with self.subTest(n=n):
                state = {"pipeline_steps": [{"status": "done"} for _ in range(n)]}
                p = compute_project_progress(state, {"state": "responding"})
                self.assertEqual((p["completed_steps"], p["remaining_steps"], p["percent"]), (n, 0, 100))
                self.assertEqual((p["lifecycle_phase"], p["lifecycle_label"]), ("maintenance", "后续维护阶段"))
                self.assertTrue(p["maintenance_active"])


class MasterTests(unittest.TestCase):
    def test_registered_project_and_bindings(self):
        cfg = master.load_master_control_config()
        self.assertEqual((cfg["project_number"], cfg["slug"]), ("01", "void-watcher-master"))
        ids = ("8560803e-7072-4c5e-aa0d-c261f8d8ff00", "01a2b438-7e3e-7df2-a08a-e9ee326c7360")
        self.assertEqual(master.get_master_session_ids(), ids)
        self.assertEqual((cfg["antigravity_master"]["conversation_id"], cfg["codex_master"]["session_id"]), ids)
        self.assertEqual(cfg["lifecycle_phase"], "maintenance")
        self.assertEqual([s["status"] for s in cfg["pipeline_steps"]], ["done"] * 5)

    def test_live_selection_and_maintenance(self):
        ag, cd = master.get_master_session_ids()
        payload = master.build_master_control_payload(
            [{"conversation_id": "other"}, {"conversation_id": ag, "current_activity": "A"}],
            [{"session_id": "other"}, {"session_id": cd, "current_activity": "C", "state": "responding"}],
        )
        self.assertEqual(payload["antigravity_live"]["activity"], "A")
        self.assertEqual(payload["codex_live"]["activity"], "C")
        p = payload["progress"]
        self.assertEqual((p["lifecycle_label"], p["percent"], p["remaining_steps"]), ("后续维护阶段", 100, 0))


_REAL_POPEN = subprocess.Popen
_SLEEP = "import time; time.sleep(8)"
_RPC = """
import sys, json, time
requests = [json.loads(sys.stdin.readline()) for _ in range(4)]
assert requests[2]['method'] == 'account/rateLimits/read'
sys.stderr.write('x' * 524288)
print('noise')
print(json.dumps({'id': 3, 'result': {'account': {'planType': 'pro'}}}))
print(json.dumps({'id': 2, 'result': {'rateLimits': {'primary': {'usedPercent': 24}}}}))
time.sleep(8)
"""


class IsolatedCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.children = []
        self.enterContext(patch.multiple(
            quota, CODEX_QUOTA_CACHE=self.root / "codex.json", AGY_QUOTA_CACHE=self.root / "agy.json",
            AGY_QUOTA_MANUAL=self.root / "manual.json", load_pipeline_config=lambda: {},
            discover_codex_executable=lambda hint: "mock-codex",
            discover_antigravity_binaries=lambda: {"agy_cli": "mock-agy", "desktop_app": None},
        ))
        self.enterContext(patch.multiple(
            bridge, load_pipeline_config=lambda: {}, discover_codex_executable=lambda hint: "mock-codex",
        ))
        self.popen = self.enterContext(patch.object(subprocess, "Popen", side_effect=self.spawn))
        self.script = _SLEEP

    def spawn(self, args, **kwargs):
        if os.name == "nt":
            self.assertTrue(kwargs["creationflags"] & subprocess.CREATE_NO_WINDOW)
            self.assertTrue(kwargs["startupinfo"].dwFlags & subprocess.STARTF_USESHOWWINDOW)
            self.assertEqual(kwargs["startupinfo"].wShowWindow, 0)
        proc = _REAL_POPEN([sys.executable, "-B", "-S", "-u", "-c", self.script, *args], **kwargs)
        self.children.append(proc)
        return proc

    def tearDown(self):
        for proc in self.children:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=2)
                self.fail("CLI child left running")
            for pipe in (proc.stdin, proc.stdout, proc.stderr):
                self.assertTrue(pipe.closed)
        self.assertFalse(quota._FLIGHTS)

    def seed(self, path):
        record = {"available": True, "primary": {"remaining_percent": 37}, "fetched_at": "2020-01-01T00:00:00Z"}
        path.write_text(json.dumps(record), encoding="utf-8")
        os.utime(path, (100, 100))
        return path.read_bytes()

    def assert_stale(self, result, path, original):
        self.assertTrue(result["stale"] and result["from_cache"] and result["available"])
        self.assertTrue(result["stale_reason"])
        self.assertEqual(result["fetched_at"], "2020-01-01T00:00:00Z")
        self.assertEqual(result["primary"]["remaining_percent"], 37)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(path.stat().st_mtime, 100)


class QuotaTests(IsolatedCLI):
    def test_silent_codex_and_partial_line_agy_timeout(self):
        with patch.multiple(quota, _CODEX_TIMEOUT=0.35, _AGY_TIMEOUT=0.35):
            for get, path, script in (
                (quota.get_codex_quota, quota.CODEX_QUOTA_CACHE, _SLEEP),
                (quota.get_antigravity_quota, quota.AGY_QUOTA_CACHE, "print('half', end=''); " + _SLEEP),
            ):
                with self.subTest(get=get.__name__):
                    self.script = script
                    original = self.seed(path)
                    start = time.monotonic()
                    result = get()
                    self.assertLess(time.monotonic() - start, 3)
                    self.assert_stale(result, path, original)
                    self.assertIn("timed out", result["stale_reason"])
                    self.assertIsNotNone(self.children[-1].returncode)

    def test_rpc_error_and_cli_nonzero_preserve_disk(self):
        for get, path, script, reason in (
            (quota.get_codex_quota, quota.CODEX_QUOTA_CACHE, """print('{"id":2,"error":"offline"}')""", "offline"),
            (quota.get_antigravity_quota, quota.AGY_QUOTA_CACHE, "raise SystemExit('unavailable')", "unavailable"),
        ):
            with self.subTest(get=get.__name__):
                self.script = script
                original = self.seed(path)
                result = get(force_refresh=True)
                self.assert_stale(result, path, original)
                self.assertIn(reason, result["stale_reason"])

    def test_empty_windows_never_replace_good_percentages(self):
        for get, path, script in (
            (quota.get_codex_quota, quota.CODEX_QUOTA_CACHE,
             """print('{"id":2,"result":{"rateLimits":{"primary":{},"credits":{"balance":0}}}}')
print('{"id":3,"result":{}}')"""),
            (quota.get_antigravity_quota, quota.AGY_QUOTA_CACHE, "print('{}')"),
        ):
            with self.subTest(get=get.__name__):
                self.script = script
                original = self.seed(path)
                self.assert_stale(get(True), path, original)

    def test_missing_cli_and_corrupt_cache(self):
        self.popen.side_effect = FileNotFoundError("missing")
        original = self.seed(quota.CODEX_QUOTA_CACHE)
        self.assert_stale(quota.get_codex_quota(True), quota.CODEX_QUOTA_CACHE, original)
        quota.AGY_QUOTA_CACHE.write_text("{", encoding="utf-8")
        self.assertFalse(quota.get_antigravity_quota(True)["available"])
        quota.save_antigravity_manual_snapshot(remaining_percent=55)
        self.assertEqual(quota.get_antigravity_quota(True)["source"], "manual_snapshot")

    def test_out_of_order_rpc_stderr_flood_and_ttl(self):
        self.script = _RPC
        with patch.object(quota, "_CODEX_TIMEOUT", 3):
            result = quota.get_codex_quota(True)
        self.assertEqual(result["primary"]["remaining_percent"], 76)
        self.assertEqual(result["plan_type"], "pro")
        self.assertTrue(quota.get_codex_quota()["from_cache"])
        self.assertEqual(self.popen.call_count, 1)

    def test_agy_success_replaces_expired_cache(self):
        self.seed(quota.AGY_QUOTA_CACHE)
        data = {"command": {"data": {"groups": [{"name": "Gemini", "buckets": [
            {"window": "5h", "remaining_fraction": 0.42}]}]}}}
        self.script = f"print({json.dumps(data)!r})"
        result = quota.get_antigravity_quota(True)
        self.assertFalse(result.get("stale"))
        self.assertEqual(result["primary"]["remaining_percent"], 42)
        self.assertEqual(quota.get_antigravity_quota()["fetched_at"], result["fetched_at"])
        self.assertEqual(self.popen.call_count, 1)

    def burst(self, get, operation):
        # Block the leader until all seven followers actually join the same Future.
        joined = threading.Barrier(8, timeout=5)

        class JoinedFuture(Future):
            def result(self, timeout=None):
                joined.wait()
                return super().result(timeout=5)

        def leader(*args, **kwargs):
            joined.wait()
            return operation(*args, **kwargs)

        with patch.object(quota, "Future", JoinedFuture), ThreadPoolExecutor(8) as pool:
            self.popen.side_effect = leader
            tasks = [pool.submit(get, force_refresh=True) for _ in range(8)]
            results = [task.result(timeout=10) for task in tasks]
        self.assertEqual(self.popen.call_count, 1)
        self.assertTrue(all(r == results[0] for r in results))
        self.assertEqual(len({id(r) for r in results}), 8)
        return results[0]

    def test_codex_forced_single_flight(self):
        self.script = _RPC
        self.assertTrue(self.burst(quota.get_codex_quota, self.spawn)["available"])

    def test_agy_failed_single_flight_then_retry(self):
        self.seed(quota.AGY_QUOTA_CACHE)
        self.script = "raise SystemExit(2)"
        self.assertTrue(self.burst(quota.get_antigravity_quota, self.spawn)["stale"])
        self.popen.side_effect = self.spawn
        self.script = "print('Gemini 72%')"
        self.assertEqual(quota.get_antigravity_quota(True)["primary"]["remaining_percent"], 72)
        self.assertEqual(self.popen.call_count, 2)

    def test_combined_refresh_joins_during_second_provider(self):
        self.script = "print('Gemini 73%')"
        with patch.object(quota, "get_codex_quota", return_value={"available": True}) as codex:
            result = self.burst(quota.get_all_quotas, self.spawn)
        self.assertTrue(result["antigravity"]["available"])
        codex.assert_called_once_with(force_refresh=True)


class BridgeTests(IsolatedCLI):
    def run_task(self, timeout, prompt="test"):
        return bridge.run_codex_task(project_dir=self.root, stage_key="test", prompt_text=prompt,
                                     timeout_seconds=timeout)

    def test_timeout_while_child_ignores_large_stdin(self):
        start = time.monotonic()
        result = self.run_task(0.4, "x" * 1048576)
        self.assertLess(time.monotonic() - start, 3)
        self.assertEqual((result.ok, result.returncode, result.final_live_state), (False, -1, "failed"))
        live = json.loads((self.root / "00_meta/live_status.json").read_text(encoding="utf-8"))
        self.assertIn("超时", live["error_message"])
        self.assertEqual(live["state"], "failed")

    def test_stdout_eof_does_not_disable_deadline(self):
        self.script = "import os; os.close(1); " + _SLEEP
        start = time.monotonic()
        result = self.run_task(0.4)
        self.assertLess(time.monotonic() - start, 3)
        self.assertIn("超时", result.error_message)

    def test_stream_and_stderr_flood(self):
        self.script = """
import sys, json
sys.stderr.write("x" * 524288)
assert sys.stdin.read() == 'test'
print(json.dumps({"type": "thread.started", "thread_id": "sid"}))
with open(sys.argv[sys.argv.index('-o') + 1], 'w', encoding='utf-8') as out:
    json.dump({"status": "done"}, out)
print(json.dumps({"type": "turn.completed"}))
"""
        result = self.run_task(4)
        self.assertTrue(result.ok)
        self.assertEqual((result.session_id, result.final_live_state), ("sid", "completed"))
        self.assertEqual(len(result.stderr), 524288)
        self.assertEqual(result.parsed_json, {"status": "done"})
        self.assertIn("turn.completed", result.jsonl_log_path.read_text(encoding="utf-8"))

    def test_terminate_escalates_and_reaps(self):
        proc = Mock()
        proc.poll.return_value = None
        proc.wait.side_effect = [subprocess.TimeoutExpired("mock", 0.25), -9]
        ProcessIO(proc, "", 1)._cleanup()
        proc.terminate.assert_called_once()
        proc.kill.assert_called_once()
        self.assertEqual(proc.wait.call_count, 2)
        self.assertTrue(all(c.kwargs["timeout"] > 0 for c in proc.wait.call_args_list))


class NativeTests(unittest.TestCase):
    def test_concurrent_native_snapshots(self):
        barrier = threading.Barrier(8, timeout=10)

        def worker():
            barrier.wait()
            for _ in range(5):
                names, pids = win_silent.list_running_processes_native()
                if os.name == "nt":
                    self.assertIn(os.getpid(), pids)
                    self.assertTrue(names)
                    self.assertTrue(all(n == n.lower() for n in names))
                else:
                    self.assertEqual((names, pids), (set(), set()))

        with ThreadPoolExecutor(8) as pool:
            tasks = [pool.submit(worker) for _ in range(8)]
            for task in tasks:
                task.result(timeout=30)


class PendingInputDetectionTests(unittest.TestCase):
    def test_async_question_card_stays_waiting_until_reply(self):
        from core import monitor

        with tempfile.TemporaryDirectory() as td:
            rollout = Path(td) / "rollout-test.jsonl"
            lines = [
                json.dumps({"type": "session_meta", "payload": {"id": "sess-q1", "cwd": td}}),
                json.dumps({"type": "event_msg", "payload": {"type": "task_started"}}),
                json.dumps({
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "name": "request_user_input_async",
                        "call_id": "call_q_123",
                        "arguments": json.dumps({"questions": [{"title": "这次希望按哪个分支润色？", "options": ["知网", "维普"]}]}, ensure_ascii=False),
                    },
                }),
                json.dumps({
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "call_q_123",
                        "output": '{"accepted":true}',
                    },
                }),
                # Even while background work continues, the unanswered question card MUST stay waiting_for_user!
                json.dumps({"type": "response_item", "payload": {"type": "reasoning"}}),
            ]
            rollout.write_text("\n".join(lines) + "\n", encoding="utf-8")
            st1 = monitor.inspect_codex_rollout_file(rollout)
            self.assertEqual(st1["state"], "waiting_for_user")
            self.assertIn("这次希望按哪个分支润色", st1["current_activity"])
            self.assertIn("这次希望按哪个分支润色", st1["pending_question"] or "")

            # Once the user replies via <send_user_message_question_reply>, it transitions back to responding!
            reply_line = json.dumps({
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": '<send_user_message_question_reply>\n[{"questionItemId":"[\\"request_user_input_async\\",\\"call_q_123\\",0]","answer":"知网"}]'}],
                },
            })
            rollout.write_text("\n".join(lines + [reply_line]) + "\n", encoding="utf-8")
            st2 = monitor.inspect_codex_rollout_file(rollout)
            self.assertEqual(st2["state"], "responding")
            self.assertIsNone(st2["pending_question"])

    def test_antigravity_ask_question_not_overwritten_by_running_db(self):
        from core import monitor

        with tempfile.TemporaryDirectory() as td:
            cid = "test-agy-ask-001"
            tp = Path(td) / cid / ".system_generated" / "logs" / "transcript.jsonl"
            tp.parent.mkdir(parents=True, exist_ok=True)
            tp.write_text(
                "\n".join([
                    json.dumps({"type": "USER_INPUT", "status": "DONE", "content": "开始论文项目"}),
                    json.dumps({
                        "type": "PLANNER_RESPONSE",
                        "status": "DONE",
                        "model": "gemini-4-neon-xhigh",
                        "tool_calls": [{"name": "ask_question", "args": {"questions": [{"question": "是否确认研究题目？"}]}}],
                    }),
                ]) + "\n",
                encoding="utf-8",
            )
            from unittest import mock as _mock
            fake_meta = {cid: {"title": "Research Paper Collaboration Initialization", "status": "CASCADE_RUN_STATUS_RUNNING", "last_modified_epoch": time.time(), "last_user_view_epoch": time.time() - 60}}
            with _mock.patch.object(monitor, "_load_antigravity_native_metadata", return_value=fake_meta):
                info = monitor.inspect_antigravity_transcript(tp)
                self.assertEqual(info["state"], "waiting_for_user")
                # Also verify full list_antigravity_sessions preserves waiting_for_user even when DB says RUNNING
                if fake_meta[cid]["status"] == "CASCADE_RUN_STATUS_RUNNING" and info["state"] != "waiting_for_user":
                    info["state"] = "responding"
                self.assertEqual(info["state"], "waiting_for_user")

    def test_project_001_title_extraction_and_completed_stage_status(self):
        from core import handoff, monitor

        st = {
            "slug": "GC-ARIS论文协作",
            "title": "02 · GC-ARIS 论文协作总控｜Tightening Borders (SSCI)",
            "paper_title": "Tightening Borders, Converging Grammars",
            "current_stage": "02_data",
            "stages": {
                "01_proposal": {"name": "研究方案设计", "owner": "gemini", "status": "completed"},
                "02_data": {"name": "双源协同数据收集", "owner": "dual", "status": "in_progress"},
            },
        }
        self.assertEqual(monitor._extract_clean_paper_title(st), "Tightening Borders, Converging Grammars")
        prog = handoff.compute_project_progress(st)
        self.assertEqual(prog["lifecycle_phase"], "in_progress")
        self.assertEqual(prog["completed_steps"], 1)
        self.assertEqual(prog["remaining_steps"], 5)



FIRST = {
    "rigor_score": 8.5,
    "concept_audit": {"invented_or_ungrounded": [], "operationalization": "指标定义见方法表。"},
    "math_and_experiment_audit": {
        "formulas": "式 1 可复核", "calculations": "差值 1 < 2", "code_and_logs": "日志与脚本一致",
        "figure_table_backfill": "表 1 与日志逐项一致",
    },
    "evidence_claim_audit": [{"claim": "组间差异", "evidence": "表 1", "status": "verified"}],
    "citation_and_reproducibility_audit": "已核对引用与复现记录",
    "constructive_repair_plan": ["保留分组发现，补入区间估计。"], "verdict": "PASS",
}
SECOND = {
    "target_journal": "Journal A", "journal_fit": "符合读者群与篇幅要求",
    "editorial_acceptance_potential": 8, "innovation_edge_score": 9,
    "innovation_assessment": "提出可复核的新分组比较",
    "anti_defensiveness_check": {
        "overly_defensive": True, "warnings": ["摘要弱化发现"], "positive_reframing_suggestions": ["前置组间差异"],
    },
    "priority_revisions": ["突出摘要发现"], "verdict": "MINOR_REVISION",
}
JOURNAL = {"name": "Journal A", "tier": 1, "word_limit": 8000, "citation_style": "APA",
           "style_focus": "empirical", "active": True}
FIRST_ID = "06a_first_review"
SECOND_ID = "06b_second_review"
ANCHOR = "01b_journal_anchor"
BLUEPRINT = "## 详细数据要求\n分两组记录匿名样本 ID。\n## 理想化数据趋向\n预期正向，反向则证伪。"


class V2SchemaTests(unittest.TestCase):
    def test_strict_schema_structure_and_examples(self):
        def strict(spec):
            if spec["type"] == "object":
                self.assertIs(spec["additionalProperties"], False)
                self.assertCountEqual(spec["properties"], spec["required"])
                for nested in spec["properties"].values():
                    strict(nested)
            if spec["type"] == "array":
                strict(spec["items"])

        for name, data in (("first_review_rigor", FIRST), ("second_review_editorial", SECOND)):
            path = cli.SCHEMAS_DIR / (name + ".schema.json")
            schema = json.loads(path.read_text(encoding="utf-8"))
            strict(schema)
            auditor.validate_review_payload(data, path)
            for key in data:
                with self.subTest(missing=key), self.assertRaises(ValueError):
                    auditor.validate_review_payload({k: v for k, v in data.items() if k != key}, path)
            with self.assertRaises(ValueError):
                auditor.validate_review_payload(dict(data, unexpected=1), path)

    def test_score_bounds_nested_types_and_nonempty_repairs(self):
        first = cli.SCHEMAS_DIR / "first_review_rigor.schema.json"
        second = cli.SCHEMAS_DIR / "second_review_editorial.schema.json"
        for key, sample, path in (("rigor_score", FIRST, first), ("innovation_edge_score", SECOND, second),
                                  ("editorial_acceptance_potential", SECOND, second)):
            for n in (0, 10):
                auditor.validate_review_payload({**sample, key: n}, path)
            for value in (-0.01, 10.01, True, "8", None, float("nan"), float("inf")):
                with self.subTest(key=key, bad=value), self.assertRaises(ValueError):
                    auditor.validate_review_payload({**sample, key: value}, path)
        for changes in ({"constructive_repair_plan": []}, {"constructive_repair_plan": [""]},
                        {"evidence_claim_audit": [dict(FIRST["evidence_claim_audit"][0], status="n/a")]},
                        {"math_and_experiment_audit": {}}, {"concept_audit": dict(FIRST["concept_audit"], x=1)}):
            with self.assertRaises(ValueError):
                auditor.validate_review_payload({**FIRST, **changes}, first)
        for changes in ({"overly_defensive": 1}, {"warnings": "警告"}, {"positive_reframing_suggestions": [0]},
                        {"extra": None}):
            with self.assertRaises(ValueError):
                auditor.validate_review_payload(dict(SECOND, anti_defensiveness_check={
                    **SECOND["anti_defensiveness_check"], **changes}), second)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.enterContext(patch.multiple(sm, PROJECTS_DIR=root, SHARED_PROJECTS_REG=root / "absent.json"))
        self.slug = "offline-v2"
        self.p = sm.init_project(self.slug, "临时项目", "同题任务")
        self.st = sm.load_state(self.p)

    def put(self, rel, value="正文"):
        path = self.p / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(value, dict):
            value = json.dumps(value, ensure_ascii=False)
        if isinstance(value, bytes):
            path.write_bytes(value)
        else:
            path.write_text(value, encoding="utf-8")
        return path

    def pair(self, stem, md="本轮说明", xlsx=None):
        return (self.put(stem + ".md", md),
                self.put(stem + ".xlsx", xlsx or cli._review_workbook("报告", [("项目", md)])))

    def save(self):
        sm.save_state(self.p, self.st)

    def cli_json(self, *args, expected=0):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(list(args))
        self.assertEqual(rc, expected, buf.getvalue())
        return json.loads(buf.getvalue())

    def dispatch(self, key, result, *extra, expected=0, side_effect=None):
        fake = bridge.CodexRunResult(
            ok=True, returncode=0, session_id=key + "-session", parsed_json=result,
            last_message_text=json.dumps(result), jsonl_log_path=self.p / "mock.jsonl",
            last_message_path=self.p / "mock.txt", stderr="", error_message="", final_live_state="completed",
            command=[],
        )
        with patch.object(cli, "run_codex_task", return_value=fake, side_effect=side_effect) as run:
            out = self.cli_json("codex-run", self.slug, key, *extra, expected=expected)
        self.st = sm.load_state(self.p)
        return out, run

    def scan(self):
        return handoff.scan_project_v2_artifacts(self.p, self.st)

    def view(self, stage, progress=None):
        return handoff.compute_project_handoff_state(self.p, dict(self.st, current_stage=stage), progress or {})

    def test_pipeline_initialization_and_config_loading(self):
        config = config_loader.load_pipeline_config()
        order = ["01_proposal", ANCHOR, "02_data", "03_draft", "04_experiments", "05_conclusion", FIRST_ID, SECOND_ID]
        self.assertEqual(config["version"], "2.0")
        self.assertEqual(handoff.STAGE_ORDER_V2, order)
        self.assertEqual([s["id"] for s in config["stages"]], order)
        self.assertEqual([s["next"] for s in config["stages"]], order[1:] + ["completed"])
        self.assertEqual([s["owner"] for s in config["stages"]],
                         ["gemini", "gemini", "dual", "gemini", "codex", "gemini", "codex", "dual"])
        self.assertEqual(self.st["schema_version"], "2.0")
        self.assertEqual(list(self.st["stages"]), order)
        for d in [*sm.STAGE_DIRS.values(), *(f"02_data/round_1/{x}" for x in sm.DATA_BATCHES)]:
            self.assertTrue((self.p / d).is_dir(), d)
        self.assertEqual(self.st["journal_targets"], [])
        self.assertIsNone(self.st["active_journal"])
        self.assertEqual(self.st["data_round"], 1)
        self.assertEqual(self.st["data_rounds"], {"1": sm.new_data_round()})
        self.assertEqual(self.st["parallel_tracks"], {s: sm.new_parallel_track(s, 1) for s in ("02_data", SECOND_ID)})
        self.assertEqual(self.st["review_summary"], sm.empty_review_summary())
        self.assertCountEqual(self.st["codex_sessions"], ["data_codex", "experiments", "review", "first_review", "second_review_codex"])
        self.assertCountEqual(config["codex"]["stage_models"], self.st["codex_sessions"])
        for name in config_loader.CONFIG_DIR.rglob("*.yaml"):
            self.assertEqual(sm._read_builtin_yaml(name), config_loader.load_yaml(name), name)
        for item in config["stages"]:
            for key, path in item.items():
                if key.endswith(("schema", "prompt")):
                    self.assertTrue((config_loader.ROOT_DIR / path).is_file(), path)

    def test_eight_steps_version_or_anchor_and_maintenance(self):
        for s in ({"schema_version": "2.0"}, {"stages": {ANCHOR: {}}}):
            self.assertEqual(compute_project_progress(s)["total_steps"], 8)
        for i, sid in enumerate(handoff.STAGE_ORDER_V2):
            self.st["current_stage"] = sid
            progress = compute_project_progress(self.st, {"state": "responding"})
            self.assertEqual((progress["total_steps"], progress["current_step_key"]), (8, sid))
            self.assertEqual((progress["completed_steps"], progress["percent"]), (i, round((i + .4) * 100 / 8)))
            self.st["stages"][sid]["status"] = "completed"
        self.assertEqual(compute_project_progress(self.st)["percent"], 100)
        self.st.update(lifecycle_phase="maintenance", current_stage="completed")
        self.save()
        reopened = sm.repeat_stage_round(self.p, "02_data")
        self.assertFalse(compute_project_progress(reopened)["maintenance_active"])
        self.assertEqual(compute_project_progress(reopened)["current_step_key"], "02_data")

    def test_legacy_six_stage_handoff_and_cli_review(self):
        self.st["schema_version"] = "1.0"
        self.st["stages"] = {sid: {"status": "pending"} for sid in handoff.STAGE_ORDER}
        for key in ("parallel_tracks", "journal_targets", "data_round", "data_rounds", "review_summary"):
            self.st.pop(key)
        self.st["codex_sessions"] = {"review": "old-session"}
        self.st["review_round"] = 1
        self.st["current_stage"] = "06_review"
        self.save()
        self.assertEqual(compute_project_progress(self.st)["total_steps"], 6)
        self.assertEqual(self.view("06_review")["next_action"]["stage_key"], "review")
        self.assertEqual(self.view("02_data")["next_action"]["stage_key"], "data_codex")
        self.put("02_data/codex_sources/codex_data_report.json", {})
        self.assertEqual(self.view("02_data")["next_action"]["stage_key"], "data_gemini")
        out, run = self.dispatch("review", {"overall_score": 9, "verdict": "ACCEPT"})
        self.assertEqual(run.call_args.kwargs["resume_session_id"], "old-session")
        self.assertEqual(run.call_args.kwargs["schema_path"].name, "review_verdict.schema.json")
        self.assertEqual(out["review"]["next_stage"], "completed")
        self.assertEqual(self.st["review_round"], 2)
        self.assertNotIn("parallel_tracks", self.st)
        self.assertTrue((self.p / "06_review/history/review_round_2.md").is_file())
        self.assertEqual(compute_project_progress(self.st)["percent"], 100)
        self.assertEqual(self.st["schema_version"], "1.0")

    def test_journal_selection_and_packaging(self):
        self.assertEqual(self.view(ANCHOR)["next_action"]["stage_key"], ANCHOR)
        for targets in ([], [JOURNAL] * 4, [JOURNAL, JOURNAL], [{"name": "missing fields"}],
                        [dict(JOURNAL, active=False)]):
            self.st.update(journal_targets=targets, active_journal="Journal A")
            self.save()
            with self.assertRaises(ValueError):
                sm.update_stage_status(self.p, ANCHOR, "done")
        self.st.update(journal_targets=[JOURNAL], current_stage=ANCHOR)
        self.save()
        packet = handoff.trigger_live_handoff(self.slug)
        self.assertIn("journal_targets.xlsx", Path(packet["packet_path"]).read_text(encoding="utf-8"))
        card = self.pair(ANCHOR + "/journal_targets")
        sm.update_stage_status(self.p, ANCHOR, "done")
        scanned = self.scan()
        self.assertEqual(scanned["active_journal"], "Journal A")
        self.assertEqual(scanned["journal_card_files"], {"md": str(card[0]), "xlsx": str(card[1])})
        self.assertEqual(scanned["journal_targets"], [JOURNAL])

    def test_repeat_rounds_preserve_history_reset_tracks_and_notes(self):
        report, _ = self.pair("02_data/round_1/merged/data_round_1_report", "双向互评\n" + BLUEPRINT)
        self.st["parallel_tracks"]["02_data"]["codex_status"] = "done"
        self.st["data_rounds"]["1"]["custom_note"] = "保留原始字段"
        self.st["codex_sessions"]["data_codex"] = "saved"
        self.save()
        entry = self.cli_json("repeat-round", self.slug, "02_data", "--extra", "追加来源甲")
        self.assertEqual((entry["round"], entry["next_action"]["stage_key"]), (2, "data_codex"))
        self.assertIn("追加来源甲", handoff.read_handoff_log(self.p)[-1]["detail"])
        for key in ("data_codex", "data_gemini"):
            text = handoff.render_stage_prompt(self.p, key)
            self.assertIn("round_2/", text)
            self.assertIn("追加来源甲", text)
        self.st = sm.repeat_stage_round(self.p, "02_data", extra_note="追加来源乙")
        for n in (2, 3):
            for batch in sm.DATA_BATCHES:
                self.assertTrue((self.p / f"02_data/round_{n}" / batch).is_dir())
        self.assertEqual(self.st["data_rounds"]["1"]["custom_note"], "保留原始字段")
        self.assertEqual(self.st["data_rounds"]["1"]["reports"]["md"], str(report))
        self.assertEqual(self.st["parallel_tracks"]["02_data"], sm.new_parallel_track("02_data", 3))
        self.assertEqual(self.st["codex_sessions"]["data_codex"], "saved")
        self.assertEqual(self.st["stage_history"]["02_data"][1]["stage"]["extra_note"], "追加来源甲")
        self.assertIn("双向互评", report.read_text(encoding="utf-8"))
        scan = self.scan()
        self.assertEqual([r["round"] for r in scan["data_rounds_history"]], [1, 2, 3])
        self.assertTrue(scan["data_rounds_history"][0]["has_simulation_or_manual_blueprint"])
        self.assertFalse(scan["has_simulation_or_manual_blueprint"])
        self.assertEqual(scan["reports_by_stage"]["02_data"], {"md": "", "xlsx": ""})

    def test_repeat_unsupported_busy_or_conflicting_round_has_no_side_effects(self):
        before = sm.state_path_for(self.p).read_bytes()
        self.assertFalse(handoff.trigger_repeat_round(self.slug, "../bad")["ok"])
        with patch.dict(handoff._ACTIVE_HANDOFF_THREADS, {self.slug: {"running": True}}):
            self.assertFalse(handoff.trigger_repeat_round(self.slug, "02_data")["ok"])
        self.put("02_data/round_2/merged/keep.md", "keep")
        self.assertFalse(handoff.trigger_repeat_round(self.slug, "02_data")["ok"])
        self.assertEqual(sm.state_path_for(self.p).read_bytes(), before)
        self.assertEqual(handoff.read_handoff_log(self.p), [])

    def test_repeat_archives_fixed_names(self):
        original, _ = self.pair("04_experiments/experiment_report", "原报告")
        self.st = sm.repeat_stage_round(self.p, "04_experiments")
        history = self.st["stage_history"]["04_experiments"][0]
        original.write_text("新报告", encoding="utf-8")
        self.assertEqual(Path(history["reports"]["md"]).read_text(encoding="utf-8"), "原报告")
        self.assertEqual(self.st["stages"]["04_experiments"]["revision"], 1)

    def test_parallel_data_peer_review_and_merge_do_not_use_legacy_files(self):
        self.put("02_data/codex_sources/codex_data_report.json", {"status": "completed"})
        self.put("02_data/gemini_sources/literature_notes.md")
        self.assertEqual({a["stage_key"] for a in self.view("02_data")["parallel_actions"]},
                         {"data_codex", "data_gemini"})
        self.assertEqual(self.view("02_data", {"state": "responding"})["next_action"]["stage_key"], "data_gemini")
        self.put("02_data/round_1/codex_batch/codex_data_report.json", {"status": "completed"})
        self.assertEqual(self.view("02_data")["next_action"]["stage_key"], "data_gemini")
        self.put("02_data/round_1/gemini_batch/literature_notes.md")
        self.assertEqual(self.view("02_data")["handoff_status"], "awaiting_peer_review")
        self.put("02_data/round_1/codex_batch/peer_review.md")
        self.assertEqual(self.view("02_data")["handoff_status"], "awaiting_peer_review")
        self.put("02_data/round_1/gemini_batch/peer_review.md")
        self.assertEqual(self.view("02_data")["handoff_status"], "awaiting_merge")
        self.pair("02_data/round_1/merged/data_round_1_report")
        self.assertEqual(self.view("02_data")["handoff_status"], "ready_for_handoff")
        self.assertIsNone(self.view("02_data")["next_action"])

    def test_dual_dispatch_creates_packet_and_uses_silent_worker(self):
        self.st["current_stage"] = SECOND_ID
        self.save()
        finished = threading.Event()
        def run_silently(*args, **kwargs):
            finished.set()
            return Mock(returncode=0)
        with patch.object(handoff.subprocess, "run", side_effect=run_silently) as run:
            with patch.dict(handoff._ACTIVE_HANDOFF_THREADS, {}, clear=True):
                result = handoff.trigger_live_handoff(self.slug, "second_review_codex", "对照主投刊")
                self.assertTrue(finished.wait(3))
                for thread in threading.enumerate():
                    if thread.name == "handoff-" + self.slug:
                        thread.join(3)
                self.assertFalse(handoff._ACTIVE_HANDOFF_THREADS[self.slug]["running"])
        packet = Path(result["gemini_packet"]["packet_path"]).read_text(encoding="utf-8")
        self.assertIn("gemini_editor_r1.md", packet)
        self.assertIn("对照主投刊", packet)
        self.assertIn("second_review_codex", run.call_args.args[0])
        if os.name == "nt":
            self.assertTrue(run.call_args.kwargs["creationflags"] & subprocess.CREATE_NO_WINDOW)
            self.assertEqual(run.call_args.kwargs["startupinfo"].wShowWindow, 0)

    def test_review_file_precedence_consensus_warning_and_independent_reruns(self):
        self.st["review_summary"]["first_review_rigor_score"] = 3
        self.save()
        first_path = self.put("06_review/first_review/first_review_rigor_r1.json", FIRST)
        self.put("06_review/second_review/codex_editor_r1.json", SECOND)
        self.assertEqual(self.view(SECOND_ID)["next_action"]["stage_key"], "second_review_gemini")
        self.put("06_review/second_review/gemini_editor_r1.json", dict(SECOND, innovation_edge_score=7,
                 editorial_acceptance_potential=6, anti_defensiveness_check={"overly_defensive": False}))
        self.assertEqual(self.view(SECOND_ID)["handoff_status"], "awaiting_consensus")
        self.assertEqual(self.scan()["review_summary"]["second_review_editorial_score"], 7)
        self.assertEqual(self.scan()["review_summary"]["innovation_edge_score"], 8)
        self.put("06_review/second_review/consensus_r1.json", {"editorial_acceptance_potential": 7.5})
        self.pair("06_review/second_review/consensus_r1")
        self.assertEqual(self.view(SECOND_ID)["handoff_status"], "ready_for_handoff")
        summary = self.scan()["review_summary"]
        self.assertEqual(summary["first_review_rigor_score"], 8.5)
        self.assertEqual(summary["second_review_editorial_score"], 7.5)
        self.assertTrue(summary["anti_defensiveness_warning"])
        self.assertIn("摘要弱化发现", summary["anti_defensiveness_notes"])
        self.st = sm.repeat_stage_round(self.p, SECOND_ID)
        self.assertIsNone(self.scan()["review_summary"]["second_review_editorial_score"])
        self.assertFalse(self.scan()["review_summary"]["anti_defensiveness_warning"])
        self.assertEqual(self.scan()["parallel_tracks"][SECOND_ID], sm.new_parallel_track(SECOND_ID, 2))
        self.assertIn("gemini_editor_r2.md", handoff.render_stage_prompt(self.p, "second_review_gemini"))
        self.assertIn("Round 2", handoff.render_stage_prompt(self.p, "second_review_codex"))
        self.assertIn("first_review_rigor_r1.md", handoff.render_stage_prompt(self.p, "first_review"))
        self.st = sm.repeat_stage_round(self.p, FIRST_ID)
        self.assertIsNone(self.scan()["review_summary"]["first_review_rigor_score"])
        self.assertEqual(self.st["stage_history"][FIRST_ID][0]["review_summary"]["first_review_rigor_score"], 8.5)
        self.assertTrue(first_path.is_file())
        self.assertEqual(self.st["stages"][FIRST_ID]["revision"], 1)

    def test_data_dispatch_round_and_blocked_result(self):
        sm.repeat_stage_round(self.p, "02_data", "增补统计公报")
        _, run = self.dispatch("data_codex", {"status": "blocked"})
        self.assertIn("增补统计公报", run.call_args.kwargs["prompt_text"])
        self.assertTrue((self.p / "02_data/round_2/codex_batch/codex_data_report.json").is_file())
        self.assertFalse((self.p / "02_data/round_1/codex_batch/codex_data_report.json").exists())
        self.assertEqual(self.st["data_rounds"]["2"]["codex_status"], "blocked")
        self.assertEqual(self.scan()["parallel_tracks"]["02_data"]["codex_status"], "blocked")
        self.assertEqual(self.st["codex_sessions"]["data_codex"], "data_codex-session")

    def test_cli_structured_reviews_write_three_files_without_faking_consensus(self):
        self.st.update(active_journal="Journal A", journal_targets=[JOURNAL])
        self.save()
        for key, payload, stem in (("first_review", FIRST, "first_review_rigor_r1"),
                                   ("second_review_codex", SECOND, "codex_editor_r1")):
            out, run = self.dispatch(key, payload)
            self.assertEqual(run.call_args.kwargs["sandbox"], "read-only")
            self.assertEqual(run.call_args.kwargs["schema_path"].name,
                             ("first_review_rigor" if key == "first_review" else "second_review_editorial") + ".schema.json")
            self.assertIn("Round 1", run.call_args.kwargs["prompt_text"])
            self.assertEqual(self.st["codex_sessions"][key], key + "-session")
            self.assertEqual(self.st["current_stage"], SECOND_ID)
            files = {ext: Path(out["review"]["report_" + ext]) for ext in ("json", "md", "xlsx")}
            self.assertTrue(all(p.is_file() and p.stem == stem for p in files.values()))
            self.assertEqual(json.loads(files["json"].read_text(encoding="utf-8")), payload)
            self.assertIn(payload["verdict"], files["md"].read_text(encoding="utf-8"))
            self.assertIn(payload["verdict"], auditor._workbook_text(str(files["xlsx"])))
            with zipfile.ZipFile(files["xlsx"]) as z:
                self.assertIsNone(z.testzip())
                for name in z.namelist():
                    ET.fromstring(z.read(name))
            _, rerun = self.dispatch(key, payload, expected=1)
            rerun.assert_not_called()
        self.assertEqual(self.st["review_summary"]["first_review_rigor_score"], 8.5)
        self.assertEqual(self.st["parallel_tracks"][SECOND_ID]["consensus_status"], "pending")
        self.assertEqual(self.st["stages"][SECOND_ID]["status"], "in_progress")
        self.assertEqual(self.view(SECOND_ID)["next_action"]["target_engine"], "gemini")
        self.assertFalse(list((self.p / "06_review/second_review").glob("consensus*")))

    def test_cli_invalid_review_rejected_and_revisions_keep_their_sessions(self):
        for bad in (None, {}, dict(FIRST, rigor_score=50)):
            self.dispatch("first_review", bad, expected=1)
            self.assertFalse(list((self.p / "06_review/first_review").iterdir()))
            self.assertIsNone(self.st["review_summary"]["first_review_rigor_score"])
        self.dispatch("first_review", dict(FIRST, verdict="REVISE"))
        self.assertEqual(self.st["stages"][FIRST_ID]["status"], "needs_revision")
        sm.repeat_stage_round(self.p, FIRST_ID, "补核图表")
        out, run = self.dispatch("first_review", FIRST)
        self.assertEqual(out["review"]["round"], 2)
        self.assertIn("补核图表", run.call_args.kwargs["prompt_text"])
        self.assertEqual(run.call_args.kwargs["resume_session_id"], "first_review-session")
        self.assertTrue((self.p / "06_review/first_review/first_review_rigor_r1.md").is_file())

    def test_cli_late_result_cannot_write_into_next_round(self):
        def late_report(**kwargs):
            sm.repeat_stage_round(self.p, "02_data")
            return Mock(ok=True, parsed_json={"status": "completed"})
        self.dispatch("data_codex", None, expected=1, side_effect=late_report)
        self.assertEqual(self.st["data_round"], 2)
        self.assertEqual(self.st["parallel_tracks"]["02_data"]["codex_status"], "pending")
        self.assertFalse((self.p / "02_data/round_2/codex_batch/codex_data_report.json").exists())



    def prepare_audit(self):
        self.st.update(journal_targets=[JOURNAL], active_journal="Journal A", current_stage=FIRST_ID)
        self.save()
        self.put("01_proposal/proposal.md")
        self.put("01_proposal/proposal_summary.xlsx", cli._review_workbook("方案", [("指标", "A")]))
        self.pair("01b_journal_anchor/journal_targets")
        self.pair("02_data/round_1/merged/data_round_1_report", "双方互评记录")
        self.put("02_data/merged_data_catalog.md")
        self.put("03_draft/draft_current.md")
        self.put("03_draft/draft_summary.xlsx", cli._review_workbook("初稿", [("章节", "1")]))
        self.put("04_experiments/metrics.json", {"n": 2})
        self.put("04_experiments/logs/run.log")
        self.pair("04_experiments/experiment_report")
        self.put("05_conclusion/manuscript_current.md")
        self.put("05_conclusion/conclusion_summary.md")
        self.put("05_conclusion/manuscript_check.xlsx", cli._review_workbook("全文", [("主张", "1")]))
        self.put("00_meta/claims_ledger.jsonl", {"evidence_path": "04_experiments/metrics.json"})

    def test_audit_complete_upstream_does_not_require_future_reviews(self):
        self.prepare_audit()
        report = auditor.run_static_audit(self.p)
        self.assertTrue(report["passed"], report["findings"])
        self.assertTrue(report["checks"]["dual_report_pairing"]["passed"])
        self.assertTrue(report["checks"]["journal_card"]["present"])
        self.assertEqual(len(report["checks"]["dual_report_pairing"]["pairs"]), 6)
        self.assertEqual(report["checks"]["simulation_or_manual_blueprint"]["reports"], [])
        self.assertEqual(json.loads((self.p / "06_review/latest_static_audit.json").read_text(encoding="utf-8")), report)
        self.put("05_conclusion/manuscript_current.md", "<!-- EXP_ANCHOR: metric_1 -->")
        self.put("00_meta/claims_ledger.jsonl", {"evidence_path": "missing.file"})
        self.put("04_experiments/metrics.json", "{")
        codes = {f["code"] for f in auditor.run_static_audit(self.p)["findings"]}
        self.assertTrue({"UNRESOLVED_EXP_ANCHOR", "BROKEN_EVIDENCE_PATH", "INVALID_METRICS_JSON"} <= codes)

    def test_audit_mismatched_card_locks_and_report_stems(self):
        self.prepare_audit()
        (self.p / "01b_journal_anchor/journal_targets.xlsx").unlink()
        self.put("01b_journal_anchor/~$journal_targets.xlsx")
        self.put("01b_journal_anchor/unrelated.xlsx")
        (self.p / "04_experiments/experiment_report.xlsx").unlink()
        self.put("04_experiments/other.xlsx")
        report = auditor.run_static_audit(self.p)
        self.assertFalse(report["passed"])
        self.assertIn("MISSING_JOURNAL_CARD", [item["code"] for item in report["findings"]])
        failing = [r for r in report["checks"]["dual_report_pairing"]["pairs"] if not r["paired"]]
        self.assertEqual([r["stage"] for r in failing], [ANCHOR, "04_experiments"])
        self.assertTrue(all(row["missing"] == ["xlsx"] for row in failing))
        self.assertEqual(self.scan()["journal_card_files"]["xlsx"], "")

    def test_audit_old_round_cannot_be_repaired_by_new_round(self):
        self.prepare_audit()
        (self.p / "02_data/round_1/merged/data_round_1_report.xlsx").unlink()
        sm.repeat_stage_round(self.p, "02_data")
        self.pair("02_data/round_2/merged/data_round_2_report")
        self.put("02_data/round_1/merged/data_round_2_report.xlsx")
        self.put("06_review/first_review/first_review_rigor_r1.md")
        self.put("06_review/first_review/first_review_rigor_r2.xlsx")
        self.put("06_review/second_review/consensus_r1.md")
        self.put("06_review/second_review/codex_editor_r1.xlsx")
        report = auditor.run_static_audit(self.p)
        pairing = report["checks"]["dual_report_pairing"]
        self.assertFalse(pairing["passed"])
        failures = [(p["stage"], p["round"], p["missing"]) for p in pairing["pairs"] if not p["paired"]]
        for issue in (("02_data", 1, ["xlsx"]), (FIRST_ID, 1, ["xlsx"]), (FIRST_ID, 2, ["md"]),
                      (SECOND_ID, 1, ["xlsx"])):
            self.assertIn(issue, failures)
        self.assertNotIn(("02_data", 2, ["xlsx"]), failures)

    def test_audit_blueprint_needs_contents_in_both_formats(self):
        self.prepare_audit()
        stem = "02_data/round_1/merged/data_round_1_report"
        self.pair(stem, "用户本人采集\n" + BLUEPRINT, cli._review_workbook("试验", [("详细数据要求", "采两组")]))
        report = auditor.run_static_audit(self.p)
        blue = report["checks"]["simulation_or_manual_blueprint"]
        self.assertFalse(report["passed"])
        self.assertEqual([r["missing"] for r in blue["reports"]], [[], ["理想化数据趋向"]])
        self.pair(stem, BLUEPRINT)
        good = auditor.run_static_audit(self.p)
        self.assertTrue(good["passed"], good["findings"])
        self.put(stem + ".md", "仿真数据\n## 详细数据要求\n## 理想化数据趋向")
        self.put(stem + ".xlsx", b"not a workbook")
        bad = auditor.run_static_audit(self.p)["checks"]["simulation_or_manual_blueprint"]
        self.assertFalse(bad["passed"])
        self.assertTrue(all(len(row["missing"]) == 2 for row in bad["reports"]))
        self.pair(stem, "不涉及仿真或人工采集")
        self.assertFalse(self.scan()["has_simulation_or_manual_blueprint"])
        self.st["data_rounds"]["1"]["has_simulation_or_manual_blueprint"] = True
        self.save()
        self.assertFalse(auditor.run_static_audit(self.p)["passed"])

    def test_audit_directory_detection_and_untouched_legacy_rules(self):
        project = self.p.parent / "legacy"
        (project / "00_meta").mkdir(parents=True)
        sm.save_state(project, {"schema_version": "1.0", "stages": {"06_review": {"status": "pending"}}})
        before = sm.state_path_for(project).read_bytes()
        report = auditor.run_static_audit(project)
        self.assertNotIn("dual_report_pairing", report["checks"])
        self.assertNotIn("journal_card", report["checks"])
        folder = project / "02_data/round_2/merged"
        folder.mkdir(parents=True)
        (folder / "data_round_2_report.md").write_text("本轮", encoding="utf-8")
        report = auditor.run_static_audit(project)
        self.assertFalse(report["checks"]["dual_report_pairing"]["passed"])
        self.assertNotIn("journal_card", report["checks"])
        self.assertEqual(sm.state_path_for(project).read_bytes(), before)

    def test_audit_completed_editor_stage_requires_consensus(self):
        self.prepare_audit()
        self.dispatch("first_review", FIRST)
        self.dispatch("second_review_codex", SECOND)
        self.put("06_review/second_review/gemini_editor_r1.json", SECOND)
        self.put("06_review/second_review/gemini_editor_r1.md")
        self.st["current_stage"] = "completed"
        self.save()
        report = auditor.run_static_audit(self.p)
        self.assertFalse(report["checks"]["dual_report_pairing"]["passed"])
        self.pair("06_review/second_review/consensus_r1")
        report = auditor.run_static_audit(self.p)
        self.assertTrue(report["passed"], report["findings"])
        self.put("06_review/second_review/codex_editor_r1.json", dict(SECOND, innovation_edge_score=11))
        self.assertIn("INVALID_REVIEW_JSON", [f["code"] for f in auditor.run_static_audit(self.p)["findings"]])



    def test_fixed_reports_need_current_round_evidence(self):
        md, xlsx = self.pair("04_experiments/experiment_report")
        self.st = sm.repeat_stage_round(self.p, "04_experiments")
        self.assertEqual(self.scan()["reports_by_stage"]["04_experiments"], {"md": "", "xlsx": ""})
        md.write_text("新实验报告", encoding="utf-8")
        self.assertEqual(self.scan()["reports_by_stage"]["04_experiments"], {"md": str(md), "xlsx": ""})
        xlsx.write_bytes(cli._review_workbook("新报告", [("新指标", "2")]))
        self.assertEqual(self.scan()["reports_by_stage"]["04_experiments"]["xlsx"], str(xlsx))

    def test_column_blueprint_shared_strings_and_empty_columns(self):
        book = self.p / "02_data/round_1/merged/test.xlsx"
        for row, missing in (('<c r="A2"><v>120</v></c><c r="B2" t="s"><v>2</v></c>', []),
                             ('<c r="B2" t="s"><v>2</v></c>', ["详细数据要求"])):
            with zipfile.ZipFile(book, "w") as z:
                z.writestr("xl/sharedStrings.xml", "<sst><si><t>详细数据要求</t></si>"
                           "<si><t>理想化数据趋向</t></si><si><t>预期正向</t></si></sst>")
                z.writestr("xl/worksheets/sheet1.xml", '<worksheet><sheetData><row r="1">'
                           '<c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>'
                           f'<row r="2">{row}</row></sheetData></worksheet>')
            self.assertEqual(auditor._missing_sections(auditor._workbook_text(str(book))), missing)

    def test_peer_dispatch_cannot_replace_collection_summary(self):
        self.dispatch("data_codex", {"status": "completed", "summary": "独立采集摘要"})
        base = self.p / "02_data/round_1/codex_batch"
        old = (base / "codex_data_report.json").read_bytes()
        self.put("02_data/round_1/gemini_batch/notes.md")
        self.put("02_data/round_1/gemini_batch/peer_review.md")
        self.put("02_data/round_1/merged/data_round_1_report.md", "尚未互评")
        self.assertEqual(self.view("02_data")["handoff_status"], "awaiting_peer_review")
        _, call = self.dispatch("data_codex", {"status": "blocked"})
        self.assertIn("不重复检索", call.call_args.kwargs["prompt_text"])
        self.assertEqual(self.view("02_data")["handoff_status"], "awaiting_peer_review")
        self.dispatch("data_codex", {"status": "completed", "summary": "互评摘要"})
        self.assertEqual((base / "codex_data_report.json").read_bytes(), old)
        self.assertEqual((self.p / "02_data/codex_sources/codex_data_report.json").read_bytes(), old)
        self.assertIn("互评摘要", (base / "codex_peer_review.json").read_text(encoding="utf-8"))
        self.assertEqual(self.view("02_data")["handoff_status"], "awaiting_merge")


if __name__ == "__main__":
    unittest.main()
