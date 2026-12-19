"""Command-line interface for negolint (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .engine import (
    audit_text,
    compile_influence_brief,
    detect_stance_dissonance,
    lint_negotiation_prep,
    lint_rhetorical_tone,
    score_accommodation_convergence,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="negolint",
        description="Negotiation preparation, rhetorical tone, Giles CAT, stance dissonance, and Ethos/Pathos/Logos linter.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_prep = sub.add_parser(
        "lint-prep", help="Validate BATNA, reservation price, anchor, reciprocity, and weak modals"
    )
    p_prep.add_argument("input_json", type=Path)
    p_prep.add_argument("--json", action="store_true")

    p_tone = sub.add_parser(
        "lint-tone", help="Detect passive aggression, ambiguity, and escalation triggers"
    )
    p_tone.add_argument("target", nargs="?", default=None, help="Path to text file")
    p_tone.add_argument("--text", default=None, help="Inline text to analyze")
    p_tone.add_argument("--json", action="store_true")

    p_acc = sub.add_parser("accommodation", help="Score Giles CAT convergence between 2 speakers")
    p_acc.add_argument("input_json", type=Path)
    p_acc.add_argument("--json", action="store_true")

    p_stance = sub.add_parser(
        "stance", help="Detect stance and commitment dissonance across statements"
    )
    p_stance.add_argument("input_json", type=Path)
    p_stance.add_argument("--json", action="store_true")

    p_brief = sub.add_parser(
        "compile-brief", help="Compile and score an Ethos/Pathos/Logos influence brief"
    )
    p_brief.add_argument("input_json", type=Path)
    p_brief.add_argument("--json", action="store_true")

    p_audit = sub.add_parser("audit-text", help="Run full tone and stance audit on a text file")
    p_audit.add_argument("input_file", type=Path)
    p_audit.add_argument("--json", action="store_true")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or Commercial license token"
    )
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "lint-prep":
        payload = _read_json_input(args.input_json)
        prep = payload["prep"] if isinstance(payload, dict) and "prep" in payload else payload
        _emit(lint_negotiation_prep(prep), as_json=True)
        return 0
    if args.command == "lint-tone":
        if args.text is not None:
            content = str(args.text)
        elif args.target is not None:
            content = Path(args.target).read_text(encoding="utf-8")
        else:
            parser.error("lint-tone requires either a file path or --text")
        _emit(lint_rhetorical_tone(content), as_json=True)
        return 0
    if args.command == "accommodation":
        payload = _read_json_input(args.input_json)
        _emit(
            score_accommodation_convergence(
                payload.get("speaker_a_turns", []),
                payload.get("speaker_b_turns", []),
            ),
            as_json=True,
        )
        return 0
    if args.command == "stance":
        payload = _read_json_input(args.input_json)
        statements = payload["statements"] if isinstance(payload, dict) else payload
        _emit(detect_stance_dissonance(statements), as_json=True)
        return 0
    if args.command == "compile-brief":
        payload = _read_json_input(args.input_json)
        brief = payload["brief"] if isinstance(payload, dict) and "brief" in payload else payload
        _emit(compile_influence_brief(brief), as_json=True)
        return 0
    if args.command == "audit-text":
        _emit(audit_text(args.input_file), as_json=True)
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
