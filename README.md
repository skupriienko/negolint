# comm-nego-linter

[![CI](https://github.com/skupriienko/comm-nego-linter/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/comm-nego-linter/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency negotiation preparation linter, rhetorical tone analyzer, Giles Communication Accommodation Theory scorer, stance dissonance detector, and Ethos/Pathos/Logos brief compiler with Pure Safe Rust core.

## Why It Exists

High-stakes negotiations and executive communications fail when BATNA/ZOPA prep is incomplete, passive-aggressive phrasing triggers defensiveness, or rhetorical stance drifts mid-message. `comm-nego-linter` lints negotiation prep, scores tone and linguistic accommodation, detects stance dissonance, and compiles Ethos/Pathos/Logos influence briefs.

## First-Principles Architecture

- **`engine.py`**:
  - `lint_negotiation_prep` — Validates BATNA, ZOPA, reservation price, and concession-ladder completeness.
  - `lint_rhetorical_tone` — Flags aggressive, passive-aggressive, or hedging anti-patterns.
  - `score_communication_accommodation` — Giles Communication Accommodation Theory (CAT) convergence/divergence scorer.
  - `detect_stance_dissonance` — Detects contradictory commitments or tone shifts within a draft.
  - `compile_influence_brief` & `audit_text` — Compiles structured Ethos/Pathos/Logos briefs and runs full text audits.
- **`rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker (`comm-nego-worker`) with pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: 9 CLI subcommands (`lint-prep`, `lint-tone`, `accommodation`, `stance`, `compile-brief`, `audit-text`, `verify-license`, `benchmark`, `mcp`) and 8 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/comm-nego-linter.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
comm-nego-linter lint-tone --text "Per my last email, this is unacceptable."
comm-nego-linter audit-text --text "We propose a phased rollout with shared milestones."
comm-nego-linter benchmark --iterations 200
```

## Python API Quickstart

```python
from comm_nego_linter import audit_text, lint_rhetorical_tone

tone = lint_rhetorical_tone("Per my last email, this is unacceptable.")
audit = audit_text("We propose a phased rollout with shared milestones.")
```

## MCP Server Configuration

Add `comm-nego-linter-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "comm-nego-linter": {
      "command": "comm-nego-linter-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
