"""Unit and Rust/Python parity tests for negolint."""

from __future__ import annotations

import pytest

from negolint import (
    audit_text,
    compile_influence_brief,
    detect_stance_dissonance,
    issue_offline_token,
    lint_negotiation_prep,
    lint_rhetorical_tone,
    score_accommodation_convergence,
    using_rust_backend,
    verify_license_token,
)


def _strip_backend(res: dict[str, object]) -> dict[str, object]:
    return {k: v for k, v in res.items() if k != "backend"}


def test_rust_python_parity_all_engines() -> None:
    if not using_rust_backend():
        pytest.skip("Rust worker binary not built")

    prep = {
        "batna": "Alternative vendor at $95k",
        "reservation_price": 100000,
        "target_anchor": 125000,
        "role": "seller",
        "concessions": [{"party": "us", "delta": 5000}, {"party": "them", "delta": 5000}],
        "draft_text": "Maybe we can just lower the price if possible.",
    }
    assert _strip_backend(lint_negotiation_prep(prep, backend="rust")) == _strip_backend(
        lint_negotiation_prep(prep, backend="python")
    )

    text = "Per my last email, this delay is unacceptable and we need it ASAP."
    assert _strip_backend(lint_rhetorical_tone(text, backend="rust")) == _strip_backend(
        lint_rhetorical_tone(text, backend="python")
    )

    turns_a = ["How do we align on Q3 delivery? Let us review the SLA."]
    turns_b = ["We can align on Q3 delivery today. Does the SLA look good?"]
    assert _strip_backend(
        score_accommodation_convergence(turns_a, turns_b, backend="rust")
    ) == _strip_backend(score_accommodation_convergence(turns_a, turns_b, backend="python"))

    stmts = [
        "We are committed and guaranteed to deliver on Friday.",
        "However, this is subject to change and we cannot guarantee it.",
    ]
    assert _strip_backend(detect_stance_dissonance(stmts, backend="rust")) == _strip_backend(
        detect_stance_dissonance(stmts, backend="python")
    )

    brief = {
        "audience": "VP Engineering",
        "objective": "Approve Q3 rollout",
        "ethos_points": ["Proven 99.99% uptime track record"],
        "pathos_points": ["Protects on-call team from burnout"],
        "logos_points": ["Reduces latency by 42% and saves $120k"],
        "call_to_action": "Sign off by Friday",
    }
    assert _strip_backend(compile_influence_brief(brief, backend="rust")) == _strip_backend(
        compile_influence_brief(brief, backend="python")
    )


def test_lint_negotiation_prep_cases() -> None:
    good_buyer = lint_negotiation_prep(
        {
            "batna": "In-house build",
            "reservation_price": 50000,
            "target_anchor": 35000,
            "role": "buyer",
            "draft_text": "Our target budget is $35,000 for the annual term.",
        }
    )
    assert good_buyer["passed"] is True
    assert good_buyer["readiness_score_0_100"] == 100.0

    bad_prep = lint_negotiation_prep(
        {
            "batna": "",
            "reservation_price": 50000,
            "target_anchor": 65000,
            "role": "buyer",
            "concessions": [5.0, 10.0],
            "draft_text": "Sorry to bother, maybe we can try to meet.",
        }
    )
    assert bad_prep["passed"] is False
    codes = {f["code"] for f in bad_prep["findings"]}
    assert "MISSING_BATNA" in codes
    assert "ANCHOR_RESERVATION_INVERSION" in codes
    assert "NON_DIMINISHING_CONCESSIONS" in codes
    assert "WEAK_HEDGING_MODALS" in codes


def test_lint_rhetorical_tone_and_audit() -> None:
    clean = lint_rhetorical_tone(
        "Thank you for sending the updated schedule. Let us review at 2 PM."
    )
    assert clean["risk_score_0_100"] == 0.0
    assert clean["tone_health_0_100"] == 100.0

    risky = audit_text(
        "Per my last email, we demand a response ASAP.\nWe agree to partner, but we reject the terms."
    )
    assert risky["tone"]["passive_aggression_hits"] >= 1
    assert risky["tone"]["escalation_hits"] >= 1
    assert risky["stance"]["dissonance_detected"] is True
    assert risky["combined_health_0_100"] < 60.0


def test_license_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NEGO_ENFORCE_LICENSE", raising=False)
    monkeypatch.delenv("NEGO_LICENSE_TOKEN", raising=False)
    seed = verify_license_token(None)
    assert seed["valid"] is True
    assert seed["tier"] == "community_seed"

    tok = issue_offline_token("acme", tier="pro")
    verified = verify_license_token(tok)
    assert verified["valid"] is True
    assert verified["tier"] == "pro"
    assert verified["org"] == "acme"

    live = verify_license_token("nego_live_1234567890abcdef")
    assert live["valid"] is True
    assert live["tier"] == "team_live"

    monkeypatch.setenv("NEGO_ENFORCE_LICENSE", "1")
    assert verify_license_token(None)["valid"] is False
    assert verify_license_token("nego_offline_acme_pro_badbad")["valid"] is False
