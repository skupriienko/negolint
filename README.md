# negolint

![Version](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/negolint/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/negolint/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Catch weak BATNA framing, rhetorical tone drift, and stance dissonance in high-stakes proposals before you hit send — zero-dependency Python with a Pure Safe Rust core.

## The Problem Weak BATNA, Tone Drift & Stance Dissonance

High-stakes negotiations and executive proposals fail quietly when drafts leak hedging language, asymmetric concessions, passive-aggressive phrasing, or contradictory commitments across threads. `negolint` lints preparation briefs, scores conversational convergence, and compiles Ethos/Pathos/Logos structures locally with zero external API calls.

## Installation

```bash
pip install "git+https://github.com/skupriienko/negolint.git"

# Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically)
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

Deterministic `negolint` workflows and examples for **Quickstart** are documented below.

### CLI

```bash
negolint --help
negolint benchmark
```

Legacy alias `comm-nego-linter` is also installed.

### Python API

```python
from negolint import lint_rhetorical_tone

res = lint_rhetorical_tone("Per my last email, we need this ASAP.")
print(res)
```

See [examples/quickstart.py](examples/quickstart.py) for a full runnable example.

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "negolint": {
      "command": "negolint-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`engine.py` & `rust_core/` (`comm_nego_core`)**: Negotiation prep linter, rhetorical tone detector, Giles Communication Accommodation Theory (CAT) convergence scorer, stance dissonance detector, and Ethos/Pathos/Logos brief compiler. Runs in Pure Safe Rust (`#![forbid(unsafe_code)]`) with exact pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: Deterministic CLI and stdio JSON-RPC 2.0 MCP server (`2026-07-28`) with zero external network calls.

## Competitive Comparison Matrix

| Capability | `negolint` | Grammarly / Cloud AI | Manual Review |
| :--- | :--- | :--- | :--- |
| BATNA / concession brief linting | Yes (Pure Safe Rust) | Generic tone | Time-consuming |
| Giles CAT convergence scoring | Yes | No | No |
| Zero-egress local execution | Yes (`negolint-mcp`) | Cloud upload | N/A |

See [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## When NOT to Use

- Do not use `negolint` as a substitute for legal contract review or binding compliance sign-off.
- Do not treat lexical convergence scores as ground-truth sentiment in non-English or heavily code-switched transcripts.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
