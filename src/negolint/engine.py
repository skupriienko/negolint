"""Public high-level API for negolint."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .rust_core import (
    compile_influence_brief_raw,
    detect_stance_dissonance_raw,
    lint_negotiation_prep_raw,
    lint_rhetorical_tone_raw,
    score_accommodation_convergence_raw,
)


def lint_negotiation_prep(prep: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Validate BATNA, reservation price, target anchor, concession reciprocity, and weak modals."""
    return lint_negotiation_prep_raw(prep, backend=backend)


def lint_rhetorical_tone(text: str, *, backend: str = "auto") -> dict[str, Any]:
    """Detect passive aggression, ambiguity, and escalation triggers in text."""
    return lint_rhetorical_tone_raw(text, backend=backend)


def score_accommodation_convergence(
    speaker_a_turns: Sequence[str],
    speaker_b_turns: Sequence[str],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Score Giles Communication Accommodation Theory convergence between two speakers."""
    return score_accommodation_convergence_raw(speaker_a_turns, speaker_b_turns, backend=backend)


def detect_stance_dissonance(statements: Sequence[str], *, backend: str = "auto") -> dict[str, Any]:
    """Detect internal stance and commitment dissonance across statements."""
    return detect_stance_dissonance_raw(statements, backend=backend)


def compile_influence_brief(brief: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Compile and score an Aristotelian Ethos/Pathos/Logos influence brief."""
    return compile_influence_brief_raw(brief, backend=backend)


def audit_text(text_or_path: str | Path, *, backend: str = "auto") -> dict[str, Any]:
    """Run a combined rhetorical tone and stance dissonance audit on text or a file."""
    if isinstance(text_or_path, Path):
        content = text_or_path.read_text(encoding="utf-8")
    else:
        content = str(text_or_path)
    tone = lint_rhetorical_tone(content, backend=backend)
    lines = [ln.strip() for ln in content.splitlines() if ln.strip()]
    if not lines and content.strip():
        lines = [content.strip()]
    stance = detect_stance_dissonance(lines, backend=backend)
    combined_health = round(
        max(
            0.0,
            min(
                100.0,
                (tone["tone_health_0_100"] * 0.6)
                + ((100.0 - stance["dissonance_score_0_100"]) * 0.4),
            ),
        ),
        2,
    )
    return {
        "combined_health_0_100": combined_health,
        "tone": tone,
        "stance": stance,
        "backend": tone["backend"],
    }
