"""Zero-dependency Stdio MCP Server for Anubis v3.0 (Gemini + Codex + PaperSpine-Plus).

Exposes Anubis dual-engine orchestration, Codex stage execution, Defensive-Writing
Dissolution verification, Classic Visual Studio checks, static auditing, and live
dual-harness monitoring as native MCP tools.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
ANUBIS_CLI = ROOT_DIR / "anubis.py"

TOOLS = [
    {
        "name": "anubis_doctor",
        "description": "Check Codex CLI health, profiles, and all Anubis PaperSpine-Plus engines (Followwriting, Dissolution, Figure Studio, Tech Roadmap).",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "anubis_init",
        "description": "Initialize a new Anubis v3.0 11-stage dual-engine research project.",
        "inputSchema": {
            "type": "object",
            "required": ["slug", "title", "topic"],
            "properties": {
                "slug": {"type": "string"},
                "title": {"type": "string"},
                "topic": {"type": "string"},
                "mode": {"type": "string", "enum": ["gate", "auto"]},
                "profile": {"type": "string"},
                "constraints": {"type": "string"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_status",
        "description": "Read the JSON state machine of an Anubis research project.",
        "inputSchema": {
            "type": "object",
            "required": ["slug"],
            "properties": {"slug": {"type": "string"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_codex_run",
        "description": "Run a Codex stage (data_codex, experiments, first_review, second_review_codex, review) via local codex exec.",
        "inputSchema": {
            "type": "object",
            "required": ["slug", "stage_key"],
            "properties": {
                "slug": {"type": "string"},
                "stage_key": {
                    "type": "string",
                    "enum": ["data_codex", "experiments", "first_review", "second_review_codex", "review"],
                },
                "extra": {"type": "string"},
                "model": {"type": "string"},
                "resume": {"type": "boolean"},
                "fresh": {"type": "boolean"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_dissolve",
        "description": "Run Defensive-Writing Dissolution D1-D6 scan or original-vs-dissolved hard-invariant verification on a project manuscript.",
        "inputSchema": {
            "type": "object",
            "required": ["slug"],
            "properties": {
                "slug": {"type": "string"},
                "venue": {"type": "string", "enum": ["epidemiology", "engineering", "thesis_zh", "general"]},
                "lang": {"type": "string", "enum": ["auto", "en", "zh"]},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_visuals_status",
        "description": "Inspect Anubis Visual Studio (Academic Figure & Table Studio v2.0 + Tech Roadmap Studio) engine readiness and project visual artifacts.",
        "inputSchema": {
            "type": "object",
            "properties": {"slug": {"type": "string"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_audit",
        "description": "Run full Anubis static Evidence-to-Claim, anchor, visual manifest, and Defensive-Dissolution invariant audit.",
        "inputSchema": {
            "type": "object",
            "required": ["slug"],
            "properties": {"slug": {"type": "string"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_quota",
        "description": "Fetch live remaining quotas for both local Codex/ChatGPT and Antigravity/Gemini.",
        "inputSchema": {
            "type": "object",
            "properties": {"refresh": {"type": "boolean"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_monitor",
        "description": "Inspect live Dual-Harness (Antigravity + Codex) reply progress and quotas.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "slug": {"type": "string"},
                "refresh_quota": {"type": "boolean"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "anubis_launch_harnesses",
        "description": "Ensure Antigravity and/or Codex local desktop harnesses are running.",
        "inputSchema": {
            "type": "object",
            "properties": {"target": {"type": "string", "enum": ["both", "antigravity", "codex"]}},
            "additionalProperties": False,
        },
    },
]


def _call_cli(args: list[str]) -> str:
    kwargs: dict[str, Any] = {}
    if sys.platform == "win32":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        kwargs["startupinfo"] = si
    proc = subprocess.run(
        [sys.executable, str(ANUBIS_CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(ROOT_DIR),
        **kwargs,
    )
    out = proc.stdout.strip()
    err = proc.stderr.strip()
    if proc.returncode != 0 and not out:
        return json.dumps({"ok": False, "returncode": proc.returncode, "stderr": err}, ensure_ascii=False)
    return out or err


def _handle_tool_call(name: str, arguments: dict[str, Any]) -> str:
    if name == "anubis_doctor":
        return _call_cli(["doctor"])
    if name == "anubis_init":
        cmd = [
            "init",
            str(arguments["slug"]),
            "--title",
            str(arguments["title"]),
            "--topic",
            str(arguments["topic"]),
            "--v3",
        ]
        if arguments.get("mode"):
            cmd.extend(["--mode", str(arguments["mode"])])
        if arguments.get("profile"):
            cmd.extend(["--profile", str(arguments["profile"])])
        if arguments.get("constraints"):
            cmd.extend(["--constraints", str(arguments["constraints"])])
        return _call_cli(cmd)
    if name == "anubis_status":
        return _call_cli(["status", str(arguments["slug"])])
    if name == "anubis_audit":
        return _call_cli(["audit", str(arguments["slug"])])
    if name == "anubis_dissolve":
        cmd = ["dissolve", str(arguments["slug"])]
        if arguments.get("venue"):
            cmd.extend(["--venue", str(arguments["venue"])])
        if arguments.get("lang"):
            cmd.extend(["--lang", str(arguments["lang"])])
        return _call_cli(cmd)
    if name == "anubis_visuals_status":
        cmd = ["visuals"]
        if arguments.get("slug"):
            cmd.append(str(arguments["slug"]))
        return _call_cli(cmd)
    if name == "anubis_quota":
        cmd = ["quota"]
        if arguments.get("refresh"):
            cmd.append("--refresh")
        return _call_cli(cmd)
    if name == "anubis_monitor":
        cmd = ["monitor"]
        if arguments.get("slug"):
            cmd.append(str(arguments["slug"]))
        if arguments.get("refresh_quota"):
            cmd.append("--refresh-quota")
        return _call_cli(cmd)
    if name == "anubis_launch_harnesses":
        return _call_cli(["launch-harnesses", "--target", str(arguments.get("target") or "both")])
    if name == "anubis_codex_run":
        cmd = ["codex-run", str(arguments["slug"]), str(arguments["stage_key"])]
        if arguments.get("extra"):
            cmd.extend(["--extra", str(arguments["extra"])])
        if arguments.get("model"):
            cmd.extend(["--model", str(arguments["model"])])
        if arguments.get("resume"):
            cmd.append("--resume")
        if arguments.get("fresh"):
            cmd.append("--fresh")
        return _call_cli(cmd)
    raise ValueError(f"Unknown Anubis MCP tool: {name}")


def _send(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}
        if method == "initialize":
            _send(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": "anubis-research-mcp", "version": "3.0.0"},
                    },
                }
            )
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            try:
                text = _handle_tool_call(str(params.get("name", "")), params.get("arguments") or {})
                _send({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": text}]}})
            except Exception as exc:
                _send(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {"isError": True, "content": [{"type": "text", "text": f"Error: {exc}"}]},
                    }
                )
        elif req_id is not None:
            _send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}})


if __name__ == "__main__":
    main()
