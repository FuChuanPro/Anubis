#!/usr/bin/env python3
"""Anubis v3.0 Unified CLI Launcher.

Preserves GC-ARIS dual-engine Gemini+Codex parallel collaboration backbone while
activating PaperSpine-Plus supporting engines (Followwriting, Defensive-Writing
Dissolution, Academic Figure & Table Studio v2.0, Tech Roadmap Studio).

Usage examples:
  python anubis.py doctor
  python anubis.py init my-study --title "..." --topic "..." --mode gate --profile general
  python anubis.py dissolve my-study --venue epidemiology
  python anubis.py visuals my-study
  python anubis.py audit my-study
  python anubis.py codex-run my-study experiments
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.cli import main as _cli_main


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    # `anubis.py init ...` defaults to Anubis v3.0 11-stage pipeline unless --v2 is explicitly passed.
    if args and args[0] == "init" and "--v2" not in args and "--v3" not in args:
        args.append("--v3")
    return _cli_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
