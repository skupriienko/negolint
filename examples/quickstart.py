"""Runnable quickstart for negolint."""

from __future__ import annotations

from negolint import (
    lint_negotiation_prep,
    lint_rhetorical_tone,
    score_accommodation_convergence,
)


def main() -> None:
    prep = {
        "batna": "Alternative vendor at $95k",
        "reservation_price": 100000,
        "target_anchor": 125000,
        "role": "seller",
        "concessions": [{"party": "us", "delta": 5000}, {"party": "them", "delta": 5000}],
        "draft_text": "Maybe we can just lower the price if possible.",
    }
    prep_res = lint_negotiation_prep(prep)
    print("Prep keys:", sorted(prep_res.keys()))

    tone = lint_rhetorical_tone(
        "Per my last email, this delay is unacceptable and we need it ASAP."
    )
    print("Tone keys:", sorted(tone.keys()))

    conv = score_accommodation_convergence(
        ["How do we align on Q3 delivery? Let us review the SLA."],
        ["We can align on Q3 delivery today. Does the SLA look good?"],
    )
    print("Convergence keys:", sorted(conv.keys()))


if __name__ == "__main__":
    main()
