"""comm-nego-linter: Zero-dependency negotiation prep and rhetorical communication linter."""
from __future__ import annotations

from .engine import (
    audit_text,
    compile_influence_brief,
    detect_stance_dissonance,
    lint_negotiation_prep,
    lint_rhetorical_tone,
    score_accommodation_convergence,
)
from .license_guard import issue_offline_token, verify_license_token
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "audit_text",
    "benchmark_backends",
    "compile_influence_brief",
    "detect_stance_dissonance",
    "issue_offline_token",
    "lint_negotiation_prep",
    "lint_rhetorical_tone",
    "score_accommodation_convergence",
    "using_rust_backend",
    "verify_license_token",
]
