"""Integration tests for negolint CLI and MCP server."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from negolint.cli import main as cli_main
from negolint.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_cli_all_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    prep_file = tmp_path / "prep.json"
    prep_file.write_text(
        json.dumps({"batna": "Walk away", "reservation_price": 100, "target_anchor": 120}),
        encoding="utf-8",
    )
    assert cli_main(["lint-prep", str(prep_file)]) == 0
    assert json.loads(capsys.readouterr().out)["passed"] is True

    assert cli_main(["lint-tone", "--text", "Per my last email, please respond."]) == 0
    assert json.loads(capsys.readouterr().out)["passive_aggression_hits"] == 1

    acc_file = tmp_path / "acc.json"
    acc_file.write_text(
        json.dumps(
            {
                "speaker_a_turns": ["Can we ship Friday?"],
                "speaker_b_turns": ["Yes, we can ship Friday."],
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["accommodation", str(acc_file)]) == 0
    assert json.loads(capsys.readouterr().out)["convergence_score_0_100"] > 0

    stance_file = tmp_path / "stance.json"
    stance_file.write_text(
        json.dumps({"statements": ["We agree.", "We reject."]}), encoding="utf-8"
    )
    assert cli_main(["stance", str(stance_file)]) == 0
    assert json.loads(capsys.readouterr().out)["dissonance_detected"] is True

    brief_file = tmp_path / "brief.json"
    brief_file.write_text(
        json.dumps(
            {
                "audience": "Board",
                "objective": "Approve budget",
                "ethos_points": ["Audited track record"],
                "pathos_points": ["Protects customer trust"],
                "logos_points": ["Saves 25% cost"],
                "call_to_action": "Approve today",
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["compile-brief", str(brief_file)]) == 0
    assert json.loads(capsys.readouterr().out)["missing_pillars"] == []

    txt_file = tmp_path / "email.txt"
    txt_file.write_text("Thank you for your review.", encoding="utf-8")
    assert cli_main(["audit-text", str(txt_file)]) == 0
    assert json.loads(capsys.readouterr().out)["combined_health_0_100"] == 100.0

    assert cli_main(["verify-license"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True

    assert cli_main(["benchmark", "--iterations", "10"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True


def test_mcp_protocol_and_tools() -> None:
    init = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None
    assert init["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert PROTOCOL_VERSION == "2026-07-28"

    listed = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert listed is not None
    assert len(listed["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    call_res = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "nego_lint_tone", "arguments": {"text": "This is unacceptable."}},
        }
    )
    assert call_res is not None
    assert call_res["result"]["isError"] is False
    payload = json.loads(call_res["result"]["content"][0]["text"])
    assert payload["escalation_hits"] == 1
