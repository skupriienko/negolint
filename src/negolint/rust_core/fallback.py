"""Pure-Python fallback parity engine for negolint."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

WEAK_HEDGING_MODALS: tuple[str, ...] = (
    "maybe",
    "perhaps",
    "sort of",
    "kind of",
    "i guess",
    "hopefully",
    "just",
    "a little bit",
    "if possible",
    "sorry to bother",
    "might be able to",
    "try to",
)

PASSIVE_AGGRESSIVE_PHRASES: tuple[str, ...] = (
    "per my last email",
    "as previously stated",
    "as i already mentioned",
    "with all due respect",
    "not sure why",
    "clearly you",
    "obviously",
    "just checking in again",
    "friendly reminder",
    "going forward",
    "thanks in advance",
    "hope that helps",
)

AMBIGUITY_PHRASES: tuple[str, ...] = (
    "soon",
    "asap",
    "around",
    "roughly",
    "somehow",
    "things",
    "stuff",
    "various",
    "several",
    "etc",
    "tbd",
    "at your earliest convenience",
)

ESCALATION_TRIGGERS: tuple[str, ...] = (
    "unacceptable",
    "ridiculous",
    "demand",
    "ultimatum",
    "never",
    "always",
    "incompetent",
    "breach",
    "lawsuit",
    "legal action",
    "last warning",
    "walk away",
    "non-negotiable",
    "either you",
)

STRONG_COMMITMENT_MARKERS: tuple[str, ...] = (
    "must",
    "always",
    "guaranteed",
    "definitely",
    "committed",
    "100%",
    "non-negotiable",
    "will deliver",
)

HEDGING_WITHDRAWAL_MARKERS: tuple[str, ...] = (
    "maybe",
    "cannot guarantee",
    "not sure",
    "might",
    "subject to change",
    "no commitment",
    "unlikely",
    "impossible",
)

COOPERATIVE_MARKERS: tuple[str, ...] = (
    "agree",
    "accept",
    "approve",
    "support",
    "partner",
    "collaborate",
)

ADVERSARIAL_MARKERS: tuple[str, ...] = (
    "reject",
    "refuse",
    "decline",
    "oppose",
    "veto",
    "terminate",
)


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _contains_word_bounded(haystack_lower: str, needle_lower: str) -> bool:
    if not needle_lower:
        return False
    start = 0
    n_len = len(needle_lower)
    h_len = len(haystack_lower)
    while True:
        idx = haystack_lower.find(needle_lower, start)
        if idx == -1:
            return False
        end_idx = idx + n_len
        left_ok = idx == 0 or not haystack_lower[idx - 1].isalnum()
        right_ok = end_idx == h_len or not haystack_lower[end_idx].isalnum()
        if left_ok and right_ok:
            return True
        start = idx + 1


def _tokenize_words(text: str) -> list[str]:
    tokens: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch.lower())
        elif cur:
            tokens.append("".join(cur))
            cur.clear()
    if cur:
        tokens.append("".join(cur))
    return tokens


def _split_sentences(text: str) -> list[str]:
    sentences: list[str] = []
    cur: list[str] = []
    for ch in text:
        if ch in ".!?":
            trimmed = "".join(cur).strip()
            if trimmed:
                sentences.append(trimmed)
            cur.clear()
        else:
            cur.append(ch)
    trimmed = "".join(cur).strip()
    if trimmed:
        sentences.append(trimmed)
    return sentences


def _as_float(val: Any) -> float | None:
    if isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    return None


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "worker": "python-fallback",
        "forbid_unsafe": True,
    }


def lint_negotiation_prep(prep: Mapping[str, Any]) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    score = 100.0

    batna = prep.get("batna")
    has_batna = False
    if isinstance(batna, str):
        has_batna = bool(batna.strip())
    elif isinstance(batna, (int, float)) and not isinstance(batna, bool):
        has_batna = True
    elif isinstance(batna, Mapping):
        has_batna = len(batna) > 0

    if not has_batna:
        score -= 30.0
        findings.append(
            {
                "code": "MISSING_BATNA",
                "severity": "error",
                "message": "BATNA is missing or empty; define a concrete walk-away alternative before negotiating.",
            }
        )

    reservation = _as_float(prep.get("reservation_price"))
    anchor = _as_float(prep.get("target_anchor"))
    role_raw = prep.get("role")
    role = role_raw.strip().lower() if isinstance(role_raw, str) else "seller"

    if reservation is None:
        score -= 25.0
        findings.append(
            {
                "code": "MISSING_RESERVATION_PRICE",
                "severity": "error",
                "message": "Reservation price is missing; set a numeric walk-away threshold.",
            }
        )
    if anchor is None:
        score -= 20.0
        findings.append(
            {
                "code": "MISSING_TARGET_ANCHOR",
                "severity": "error",
                "message": "Target anchor is missing; set an opening/target numeric anchor.",
            }
        )
    if reservation is not None and anchor is not None:
        if role == "buyer":
            if anchor > reservation:
                score -= 25.0
                findings.append(
                    {
                        "code": "ANCHOR_RESERVATION_INVERSION",
                        "severity": "error",
                        "message": "Buyer target_anchor exceeds reservation_price; anchor must be <= walk-away maximum.",
                    }
                )
        elif anchor < reservation:
            score -= 25.0
            findings.append(
                {
                    "code": "ANCHOR_RESERVATION_INVERSION",
                    "severity": "error",
                    "message": "Seller target_anchor is below reservation_price; anchor must be >= walk-away minimum.",
                }
            )

    our_concessions = 0.0
    their_concessions = 0.0
    unreciprocated_streak = 0
    max_unreciprocated_streak = 0
    non_diminishing = False
    numeric_steps: list[float] = []

    concs = prep.get("concessions")
    if isinstance(concs, Sequence) and not isinstance(concs, (str, bytes)):
        for item in concs:
            if isinstance(item, Mapping):
                party_raw = item.get("party")
                party = party_raw.strip().lower() if isinstance(party_raw, str) else "us"
                delta = abs(_as_float(item.get("delta")) or 0.0)
                if party in ("them", "counterparty"):
                    their_concessions += delta
                    unreciprocated_streak = 0
                else:
                    our_concessions += delta
                    unreciprocated_streak += 1
                    max_unreciprocated_streak = max(
                        max_unreciprocated_streak, unreciprocated_streak
                    )
            else:
                num = _as_float(item)
                if num is not None:
                    numeric_steps.append(abs(num))
        if len(numeric_steps) >= 2:
            for i in range(1, len(numeric_steps)):
                if numeric_steps[i] > numeric_steps[i - 1]:
                    non_diminishing = True
                    break

    if our_concessions == 0.0:
        reciprocity_ratio = 1.0
    else:
        reciprocity_ratio = their_concessions / our_concessions

    if max_unreciprocated_streak >= 2 or (our_concessions > 0.0 and reciprocity_ratio < 0.5):
        score -= 15.0
        findings.append(
            {
                "code": "CONCESSION_ASYMMETRY",
                "severity": "warning",
                "message": "Concessions are unreciprocated or asymmetric; require a counterparty trade before conceding again.",
            }
        )
    if non_diminishing:
        score -= 10.0
        findings.append(
            {
                "code": "NON_DIMINISHING_CONCESSIONS",
                "severity": "warning",
                "message": "Concession steps are increasing rather than diminishing; taper concession sizes.",
            }
        )

    draft_raw = prep.get("draft_text")
    draft_lower = draft_raw.lower() if isinstance(draft_raw, str) else ""
    weak_modals_found = [m for m in WEAK_HEDGING_MODALS if _contains_word_bounded(draft_lower, m)]
    if weak_modals_found:
        penalty = min(len(weak_modals_found) * 4.0, 20.0)
        score -= penalty
        findings.append(
            {
                "code": "WEAK_HEDGING_MODALS",
                "severity": "warning",
                "message": "Draft text contains weak hedging modals that erode anchoring authority.",
            }
        )

    clamped_score = round(_clamp(score, 0.0, 100.0), 2)
    has_error = any(f["severity"] == "error" for f in findings)
    return {
        "passed": not has_error,
        "readiness_score_0_100": clamped_score,
        "concession_reciprocity_ratio": round(reciprocity_ratio, 4),
        "weak_modals_found": weak_modals_found,
        "finding_count": len(findings),
        "findings": findings,
        "backend": "python",
    }


def lint_rhetorical_tone(text: str) -> dict[str, Any]:
    lower = text.lower()
    words = _tokenize_words(text)
    findings: list[dict[str, str]] = []
    pa_hits = 0
    amb_hits = 0
    esc_hits = 0

    for phrase in PASSIVE_AGGRESSIVE_PHRASES:
        if _contains_word_bounded(lower, phrase):
            pa_hits += 1
            findings.append(
                {
                    "category": "passive_aggression",
                    "phrase": phrase,
                    "severity": "warning",
                }
            )
    for phrase in AMBIGUITY_PHRASES:
        if _contains_word_bounded(lower, phrase):
            amb_hits += 1
            findings.append(
                {
                    "category": "ambiguity",
                    "phrase": phrase,
                    "severity": "info",
                }
            )
    for phrase in ESCALATION_TRIGGERS:
        if _contains_word_bounded(lower, phrase):
            esc_hits += 1
            findings.append(
                {
                    "category": "escalation_trigger",
                    "phrase": phrase,
                    "severity": "error",
                }
            )

    raw_risk = (pa_hits * 18.0) + (amb_hits * 8.0) + (esc_hits * 25.0)
    risk_score = round(_clamp(raw_risk, 0.0, 100.0), 2)
    tone_health = round(100.0 - risk_score, 2)

    return {
        "word_count": len(words),
        "passive_aggression_hits": pa_hits,
        "ambiguity_hits": amb_hits,
        "escalation_hits": esc_hits,
        "total_findings": len(findings),
        "risk_score_0_100": risk_score,
        "tone_health_0_100": tone_health,
        "findings": findings,
        "backend": "python",
    }


def _analyze_speaker_turns(turns: Sequence[str]) -> tuple[set[str], float, float]:
    vocab: set[str] = set()
    total_words = 0
    total_sentences = 0
    total_questions = 0

    for turn in turns:
        tokens = _tokenize_words(turn)
        total_words += len(tokens)
        vocab.update(tokens)
        sents = _split_sentences(turn)
        total_sentences += len(sents)
        total_questions += turn.count("?")

    avg_sent_len = (total_words / total_sentences) if total_sentences > 0 else 0.0
    q_rate = _clamp(total_questions / total_sentences, 0.0, 1.0) if total_sentences > 0 else 0.0
    return vocab, avg_sent_len, q_rate


def score_accommodation_convergence(
    speaker_a_turns: Sequence[str],
    speaker_b_turns: Sequence[str],
) -> dict[str, Any]:
    vocab_a, avg_len_a, q_rate_a = _analyze_speaker_turns(speaker_a_turns)
    vocab_b, avg_len_b, q_rate_b = _analyze_speaker_turns(speaker_b_turns)

    union_len = len(vocab_a | vocab_b)
    lexical_jaccard = (len(vocab_a & vocab_b) / union_len) if union_len > 0 else 0.0

    max_len = max(avg_len_a, avg_len_b)
    sentence_length_ratio = (min(avg_len_a, avg_len_b) / max_len) if max_len > 0.0 else 1.0

    question_rate_convergence = _clamp(1.0 - abs(q_rate_a - q_rate_b), 0.0, 1.0)

    convergence_score = round(
        (0.40 * lexical_jaccard + 0.35 * sentence_length_ratio + 0.25 * question_rate_convergence)
        * 100.0,
        2,
    )
    if convergence_score >= 65.0:
        mode = "convergent"
    elif convergence_score >= 35.0:
        mode = "neutral"
    else:
        mode = "divergent"

    return {
        "speaker_a_avg_sentence_len": round(avg_len_a, 2),
        "speaker_b_avg_sentence_len": round(avg_len_b, 2),
        "speaker_a_question_rate": round(q_rate_a, 4),
        "speaker_b_question_rate": round(q_rate_b, 4),
        "lexical_jaccard": round(lexical_jaccard, 4),
        "sentence_length_ratio": round(sentence_length_ratio, 4),
        "question_rate_convergence": round(question_rate_convergence, 4),
        "convergence_score_0_100": convergence_score,
        "accommodation_mode": mode,
        "backend": "python",
    }


def detect_stance_dissonance(statements: Sequence[str]) -> dict[str, Any]:
    commit_indices: list[int] = []
    hedge_indices: list[int] = []
    coop_indices: list[int] = []
    adv_indices: list[int] = []

    for idx, stmt in enumerate(statements):
        lower = stmt.lower()
        if any(_contains_word_bounded(lower, m) for m in STRONG_COMMITMENT_MARKERS):
            commit_indices.append(idx)
        if any(_contains_word_bounded(lower, m) for m in HEDGING_WITHDRAWAL_MARKERS):
            hedge_indices.append(idx)
        if any(_contains_word_bounded(lower, m) for m in COOPERATIVE_MARKERS):
            coop_indices.append(idx)
        if any(_contains_word_bounded(lower, m) for m in ADVERSARIAL_MARKERS):
            adv_indices.append(idx)

    contradictions: list[dict[str, Any]] = []
    if commit_indices and hedge_indices:
        contradictions.append(
            {
                "type": "commitment_vs_hedging",
                "statement_a_idx": commit_indices[0],
                "statement_b_idx": hedge_indices[0],
                "detail": "Absolute commitment markers co-occur with hedging/withdrawal markers.",
            }
        )
    if coop_indices and adv_indices:
        contradictions.append(
            {
                "type": "cooperative_vs_adversarial",
                "statement_a_idx": coop_indices[0],
                "statement_b_idx": adv_indices[0],
                "detail": "Cooperative agreement stance co-occurs with adversarial rejection markers.",
            }
        )

    total_stance_hits = len(commit_indices) + len(hedge_indices)
    commitment_ratio = 0.5 if total_stance_hits == 0 else (len(commit_indices) / total_stance_hits)
    dissonance_score = round(_clamp(len(contradictions) * 45.0, 0.0, 100.0), 2)

    return {
        "statement_count": len(statements),
        "dissonance_detected": bool(contradictions),
        "dissonance_score_0_100": dissonance_score,
        "commitment_ratio": round(commitment_ratio, 4),
        "contradictions": contradictions,
        "backend": "python",
    }


def _score_pillar(points: Sequence[str], keywords: tuple[str, ...], check_digits: bool) -> float:
    non_empty = [p for p in points if p.strip()]
    if not non_empty:
        return 0.0
    if len(non_empty) == 1:
        base = 55.0
    elif len(non_empty) == 2:
        base = 75.0
    else:
        base = 85.0
    joined = " ".join(p.lower() for p in non_empty)
    has_kw = any(_contains_word_bounded(joined, kw) for kw in keywords)
    has_digit = check_digits and any(ch.isdigit() for ch in joined)
    bonus = 15.0 if (has_kw or has_digit) else 0.0
    return _clamp(base + bonus, 0.0, 100.0)


def compile_influence_brief(brief: Mapping[str, Any]) -> dict[str, Any]:
    aud_raw = brief.get("audience")
    audience = (
        aud_raw.strip() if isinstance(aud_raw, str) and aud_raw.strip() else "Executive Stakeholder"
    )
    obj_raw = brief.get("objective")
    objective = obj_raw.strip() if isinstance(obj_raw, str) else ""
    cta_raw = brief.get("call_to_action")
    cta = cta_raw.strip() if isinstance(cta_raw, str) else ""

    def _extract(key: str) -> list[str]:
        val = brief.get(key)
        if not isinstance(val, Sequence) or isinstance(val, (str, bytes)):
            return []
        return [str(x).strip() for x in val if isinstance(x, str) and x.strip()]

    ethos = _extract("ethos_points")
    pathos = _extract("pathos_points")
    logos = _extract("logos_points")

    ethos_score = _score_pillar(
        ethos,
        ("experience", "track record", "certified", "trust", "audit", "proven"),
        False,
    )
    pathos_score = _score_pillar(
        pathos,
        ("team", "customer", "risk", "relief", "protect", "mission", "impact"),
        False,
    )
    logos_score = _score_pillar(
        logos,
        ("roi", "percent", "data", "benchmark", "cost", "latency"),
        True,
    )

    missing_pillars: list[str] = []
    if ethos_score == 0.0:
        missing_pillars.append("ethos")
    if pathos_score == 0.0:
        missing_pillars.append("pathos")
    if logos_score == 0.0:
        missing_pillars.append("logos")

    mean_pillar = (ethos_score + pathos_score + logos_score) / 3.0
    balance_penalty = len(missing_pillars) * 20.0
    balance_score = round(_clamp(mean_pillar - balance_penalty, 0.0, 100.0), 2)
    cta_bonus = 10.0 if (objective and cta) else 0.0
    overall_readiness = round(_clamp(balance_score * 0.9 + cta_bonus, 0.0, 100.0), 2)

    def _bullets(items: list[str]) -> str:
        return "- (none provided)" if not items else "\n".join(f"- {s}" for s in items)

    compiled_md = (
        f"# Influence Brief\n"
        f"**Audience:** {audience}\n"
        f"**Objective:** {objective if objective else '(unspecified)'}\n\n"
        f"## Ethos (Credibility)\n{_bullets(ethos)}\n\n"
        f"## Pathos (Stakes & Alignment)\n{_bullets(pathos)}\n\n"
        f"## Logos (Evidence & Metrics)\n{_bullets(logos)}\n\n"
        f"## Call to Action\n{cta if cta else '(unspecified)'}\n"
    )

    return {
        "ethos_score": round(ethos_score, 2),
        "pathos_score": round(pathos_score, 2),
        "logos_score": round(logos_score, 2),
        "balance_score_0_100": balance_score,
        "overall_readiness_0_100": overall_readiness,
        "missing_pillars": missing_pillars,
        "compiled_markdown": compiled_md,
        "backend": "python",
    }
