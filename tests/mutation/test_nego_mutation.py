"""Deterministic mutation tests for negolint."""

from __future__ import annotations

from negolint import (
    compile_influence_brief,
    detect_stance_dissonance,
    lint_negotiation_prep,
    lint_rhetorical_tone,
)


def test_mutation_role_flip_inverts_anchor_validity() -> None:
    base = {"batna": "Alt", "reservation_price": 100.0, "target_anchor": 120.0, "role": "seller"}
    mutated = {**base, "role": "buyer"}
    assert lint_negotiation_prep(base)["passed"] is True
    assert lint_negotiation_prep(mutated)["passed"] is False


def test_mutation_escalation_trigger_drops_tone_health() -> None:
    calm = lint_rhetorical_tone("We propose a revised delivery schedule for Friday.")
    escalated = lint_rhetorical_tone("We demand a revised delivery schedule; this is unacceptable.")
    assert escalated["tone_health_0_100"] < calm["tone_health_0_100"]


def test_mutation_hedging_flips_stance_dissonance() -> None:
    consistent = detect_stance_dissonance(["We are committed and guaranteed to deliver."])
    contradictory = detect_stance_dissonance(
        [
            "We are committed and guaranteed to deliver.",
            "Actually, we cannot guarantee delivery and it is subject to change.",
        ]
    )
    assert consistent["dissonance_detected"] is False
    assert contradictory["dissonance_detected"] is True


def test_mutation_missing_pillar_drops_brief_balance() -> None:
    full = compile_influence_brief(
        {
            "ethos_points": ["Proven track record"],
            "pathos_points": ["Protects team morale"],
            "logos_points": ["Saves 30% cost"],
        }
    )
    partial = compile_influence_brief(
        {
            "ethos_points": ["Proven track record"],
            "pathos_points": [],
            "logos_points": ["Saves 30% cost"],
        }
    )
    assert partial["balance_score_0_100"] < full["balance_score_0_100"]
    assert "pathos" in partial["missing_pillars"]
