"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for negolint."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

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

SERVER_NAME = "negolint-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "nego_lint_prep",
        "description": "Validate BATNA, reservation price, target anchor, concession reciprocity, and weak hedging modals.",
        "inputSchema": {
            "type": "object",
            "required": ["prep"],
            "properties": {"prep": {"type": "object"}},
        },
    },
    {
        "name": "nego_lint_tone",
        "description": "Detect passive aggression, ambiguity, and escalation triggers in negotiation text.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}},
        },
    },
    {
        "name": "nego_score_accommodation",
        "description": "Score Giles CAT lexical Jaccard, sentence-length ratio, and question-rate convergence.",
        "inputSchema": {
            "type": "object",
            "required": ["speaker_a_turns", "speaker_b_turns"],
            "properties": {
                "speaker_a_turns": {"type": "array"},
                "speaker_b_turns": {"type": "array"},
            },
        },
    },
    {
        "name": "nego_detect_stance_dissonance",
        "description": "Detect internal stance and commitment dissonance across statements.",
        "inputSchema": {
            "type": "object",
            "required": ["statements"],
            "properties": {"statements": {"type": "array"}},
        },
    },
    {
        "name": "nego_compile_influence_brief",
        "description": "Compile and score an Aristotelian Ethos/Pathos/Logos influence brief.",
        "inputSchema": {
            "type": "object",
            "required": ["brief"],
            "properties": {"brief": {"type": "object"}},
        },
    },
    {
        "name": "nego_audit_text",
        "description": "Run combined rhetorical tone and stance dissonance audit on text.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}},
        },
    },
    {
        "name": "nego_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "nego_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "nego_lint_prep":
        prep = args.get("prep", args)
        return lint_negotiation_prep(prep)
    if name == "nego_lint_tone":
        return lint_rhetorical_tone(str(args["text"]))
    if name == "nego_score_accommodation":
        return score_accommodation_convergence(args["speaker_a_turns"], args["speaker_b_turns"])
    if name == "nego_detect_stance_dissonance":
        return detect_stance_dissonance(args["statements"])
    if name == "nego_compile_influence_brief":
        brief = args.get("brief", args)
        return compile_influence_brief(brief)
    if name == "nego_audit_text":
        return audit_text(str(args["text"]))
    if name == "nego_verify_license":
        return verify_license_token(args.get("token"))
    if name == "nego_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
