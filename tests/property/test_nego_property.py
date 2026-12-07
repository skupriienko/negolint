"""Hypothesis property tests for comm-nego-linter."""
from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from comm_nego_linter import (
    compile_influence_brief,
    detect_stance_dissonance,
    lint_negotiation_prep,
    lint_rhetorical_tone,
    score_accommodation_convergence,
)


@given(st.text(max_size=200))
def test_rhetorical_tone_bounds(text: str) -> None:
    res = lint_rhetorical_tone(text, backend="python")
    assert 0.0 <= res["risk_score_0_100"] <= 100.0
    assert 0.0 <= res["tone_health_0_100"] <= 100.0
    assert res["risk_score_0_100"] + res["tone_health_0_100"] == 100.0


@given(
    st.lists(st.text(min_size=1, max_size=60), min_size=1, max_size=5),
    st.lists(st.text(min_size=1, max_size=60), min_size=1, max_size=5),
)
def test_accommodation_bounds(turns_a: list[str], turns_b: list[str]) -> None:
    res = score_accommodation_convergence(turns_a, turns_b, backend="python")
    assert 0.0 <= res["lexical_jaccard"] <= 1.0
    assert 0.0 <= res["sentence_length_ratio"] <= 1.0
    assert 0.0 <= res["question_rate_convergence"] <= 1.0
    assert 0.0 <= res["convergence_score_0_100"] <= 100.0
    assert res["accommodation_mode"] in {"convergent", "neutral", "divergent"}


@given(
    st.floats(min_value=1.0, max_value=10000.0, allow_nan=False, allow_infinity=False),
    st.floats(min_value=1.0, max_value=10000.0, allow_nan=False, allow_infinity=False),
)
def test_prep_score_bounds(res_price: float, anchor: float) -> None:
    res = lint_negotiation_prep(
        {"batna": "Walk away", "reservation_price": res_price, "target_anchor": anchor},
        backend="python",
    )
    assert 0.0 <= res["readiness_score_0_100"] <= 100.0


@given(st.lists(st.text(max_size=80), max_size=6))
def test_stance_dissonance_bounds(stmts: list[str]) -> None:
    res = detect_stance_dissonance(stmts, backend="python")
    assert 0.0 <= res["dissonance_score_0_100"] <= 100.0
    assert 0.0 <= res["commitment_ratio"] <= 1.0


@given(
    st.lists(st.text(max_size=40), max_size=4),
    st.lists(st.text(max_size=40), max_size=4),
    st.lists(st.text(max_size=40), max_size=4),
)
def test_influence_brief_bounds(ethos: list[str], pathos: list[str], logos: list[str]) -> None:
    res = compile_influence_brief(
        {"ethos_points": ethos, "pathos_points": pathos, "logos_points": logos},
        backend="python",
    )
    assert 0.0 <= res["overall_readiness_0_100"] <= 100.0
    assert 0.0 <= res["balance_score_0_100"] <= 100.0
