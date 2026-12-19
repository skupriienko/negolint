"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'comm-nego-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def lint_negotiation_prep_raw(prep: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    norm = dict(prep)
    res = _dispatch("lint_negotiation_prep", norm, backend)
    return res if res is not None else fallback.lint_negotiation_prep(norm)


def lint_rhetorical_tone_raw(text: str, *, backend: str = "auto") -> dict[str, Any]:
    norm = str(text)
    res = _dispatch("lint_rhetorical_tone", {"text": norm}, backend)
    return res if res is not None else fallback.lint_rhetorical_tone(norm)


def score_accommodation_convergence_raw(
    speaker_a_turns: Sequence[str],
    speaker_b_turns: Sequence[str],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm_a = [str(t) for t in speaker_a_turns]
    norm_b = [str(t) for t in speaker_b_turns]
    res = _dispatch(
        "score_accommodation_convergence",
        {"speaker_a_turns": norm_a, "speaker_b_turns": norm_b},
        backend,
    )
    return res if res is not None else fallback.score_accommodation_convergence(norm_a, norm_b)


def detect_stance_dissonance_raw(
    statements: Sequence[str], *, backend: str = "auto"
) -> dict[str, Any]:
    norm = [str(s) for s in statements]
    res = _dispatch("detect_stance_dissonance", {"statements": norm}, backend)
    return res if res is not None else fallback.detect_stance_dissonance(norm)


def compile_influence_brief_raw(
    brief: Mapping[str, Any], *, backend: str = "auto"
) -> dict[str, Any]:
    norm = dict(brief)
    res = _dispatch("compile_influence_brief", norm, backend)
    return res if res is not None else fallback.compile_influence_brief(norm)


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    prep = {
        "batna": "Alternative supplier at $95k",
        "reservation_price": 100000,
        "target_anchor": 125000,
        "role": "seller",
        "concessions": [{"party": "us", "delta": 5000}, {"party": "them", "delta": 5000}],
        "draft_text": "We propose $125,000 for the annual enterprise license.",
    }
    tone_text = "Per my last email, this delay is unacceptable and we need a response ASAP."
    turns_a = ["How do we align on the Q3 delivery timeline?"]
    turns_b = ["We can align on the Q3 delivery timeline today."]
    statements = [
        "We are committed and guaranteed to deliver on Friday.",
        "However, this is subject to change and we cannot guarantee it.",
    ]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.lint_negotiation_prep(prep)
        fallback.lint_rhetorical_tone(tone_text)
        fallback.score_accommodation_convergence(turns_a, turns_b)
        fallback.detect_stance_dissonance(statements)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            lint_negotiation_prep_raw(prep, backend="rust")
            lint_rhetorical_tone_raw(tone_text, backend="rust")
            score_accommodation_convergence_raw(turns_a, turns_b, backend="rust")
            detect_stance_dissonance_raw(statements, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
