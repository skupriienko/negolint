# negolint — Architecture

`negolint` (`v1.0.2`, legacy alias `comm-nego-linter`) is a zero-dependency Python `>=3.10` rhetorical and negotiation linter with a Pure Safe Rust core (`comm_nego_core`, `#![forbid(unsafe_code)]`). It checks negotiation preparation briefs for weak **BATNA** framing, flags passive-aggressive or hedging **rhetorical tone drift**, computes **Giles Communication Accommodation Theory (CAT)** convergence scores, detects **stance dissonance**, and compiles **Ethos/Pathos/Logos** brief structures locally with zero external API calls.

## System Topology & Dataflow

```text
+-------------------------------------------------------------------------+
|              Caller: Executive / Sales / Legal Ops / AI Agent           |
|  `negolint` (`comm-nego-linter`) | `negolint-mcp` (MCP 2026-07-28)      |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                       src/negolint/engine.py                            |
|   - lint_rhetorical_tone(text)                                          |
|   - Negotiation prep / BATNA linter                                     |
|   - Giles CAT convergence scorer                                        |
|   - Stance dissonance detector                                          |
|   - Ethos / Pathos / Logos brief compiler                               |
+------------------------------------+------------------------------------+
                                     |
        +----------------------------+----------------------------+
        |                                                         |
        v                                                         v
+----------------------------------+   +----------------------------------+
|  src/negolint/rust_core/         |   |  Pure-Python Fallback            |
|  `comm_nego_core`                |   |  Exact parity when Rust binary   |
|  #![forbid(unsafe_code)] worker  |   |  is not compiled                 |
+----------------------------------+   +----------------------------------+
        |                                                         |
        +----------------------------+----------------------------+
                                     |
                                     v
             +-----------------------------------------------+
             |  Deterministic Local JSON Output (0 Egress)   |
             |  cli.py (`negolint`) & mcp_server.py          |
             +-----------------------------------------------+
```

## Module Breakdown

### 1. `src/negolint/engine.py` — Five Communication & Negotiation Analyzers
- **Rhetorical Tone Linter (`lint_rhetorical_tone`)**: Flags passive-aggressive phrases (e.g., `"Per my last email, we need this ASAP."`), hedging language, and urgency drift before high-stakes messages are sent.
- **Negotiation Prep / BATNA Linter**: Checks preparation briefs for missing Best Alternative to a Negotiated Agreement (BATNA) framing and asymmetric concessions.
- **Giles CAT Convergence Scorer**: Measures lexical communication accommodation (convergence vs divergence) across multi-party transcripts.
- **Stance Dissonance Detector**: Flags contradictory commitments or stance flips across proposal sections or email threads.
- **Ethos / Pathos / Logos Brief Compiler**: Structures persuasive proposals into balanced rhetorical components.

### 2. `src/negolint/rust_core/` & `rust/` — Pure Safe Rust Core
- `comm_nego_core` compiles with `#![forbid(unsafe_code)]` and zero unsafe blocks.
- Falls back automatically to exact-parity pure Python when the compiled Rust binary is absent.

### 3. `src/negolint/cli.py` and `src/negolint/mcp_server.py`
- **`cli.py`**: Registered under both `negolint` and legacy alias `comm-nego-linter`, including `negolint benchmark`.
- **`mcp_server.py`**: Zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`), also aliased as `comm-nego-linter-mcp`.

## Design Invariants

- **Zero External API Calls:** Confidential proposals, executive memos, and negotiation briefs never leave the local machine.
- **Deterministic Parity:** Pure Safe Rust worker and pure-Python fallback emit identical tone/CAT/dissonance findings.
- **Zero Runtime Dependencies:** Runs cleanly on stock Python `>=3.10` (`dependencies = []`) without Ollama, PyTorch, or cloud NLP APIs.
- **Dual-Licensed Open Core:** Apache-2.0 for open-source and Community Seed (`<200` employees, `<$10M` revenue).

## Verification & Quality Gates

- `pytest -W error` (configured in `pyproject.toml`, Hypothesis property tests).
- `ruff check src tests` (line-length 100, Python 3.10 target).
- `mypy src/negolint`.
- `cargo build --manifest-path rust/Cargo.toml --release`.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Potential Effect | Severity (1-10) | Mitigation |
| :--- | :--- | :--- | :---: | :--- |
| **FM-01** | Passive-aggressive phrasing sent | Relationship damage / stalled deal | 7 | `lint_rhetorical_tone()` flags phrases pre-send |
| **FM-02** | Missing BATNA / asymmetric concession | Weak leverage in negotiation | 8 | Negotiation prep linter checks framing completeness |
| **FM-03** | Contradictory stance across thread | Credibility loss / dispute | 8 | Stance dissonance detector flags conflicting claims |
| **FM-04** | Draft uploaded to cloud grammar SaaS | Confidential deal leak | 10 | 100% local zero-egress execution |
| **FM-05** | Used as binding legal contract review | Uncaught legal liability | 10 | Explicit non-goal in `When NOT to Use` |
| **FM-06** | Non-English / code-switched transcript | Noisy CAT convergence score | 6 | Explicit non-goal in `When NOT to Use` |
| **FM-07** | Rust binary absent in container | Runtime failure | 4 | Exact-parity pure-Python fallback |

## Operational Boundaries

- **Best Fit:** Pre-send checks on English negotiation briefs, executive proposals, and AI-drafted outreach inside local CI or MCP workflows.
- **Not a Replacement For:** Legal contract review/compliance sign-off, binding redlining, or ground-truth sentiment analysis on non-English or heavily code-switched transcripts.

## Python Package Entrypoints

- `negolint = "negolint.cli:main"` — Primary CLI entrypoint.
- `negolint-mcp = "negolint.mcp_server:main"` — Primary stdio MCP server.
- `comm-nego-linter = "negolint.cli:main"` — Legacy CLI alias.
- `comm-nego-linter-mcp = "negolint.mcp_server:main"` — Legacy MCP alias.

## Ethos / Pathos / Logos Compilation Structure

| Pillar | Rhetorical Function | Required Brief Element | Common Failure Mode |
| :--- | :--- | :--- | :--- |
| **Ethos** | Credibility & authority | Relevant track record, verified scope, objective constraints | Unsupported claims or defensive tone |
| **Pathos** | Stakeholder impact | Shared goals, concrete pain removed, empathy for counterparty | Passive-aggressive urgency (`ASAP`) |
| **Logos** | Evidence & logic | Quantified trade-offs, options, explicit BATNA boundaries | Contradictory stance or vague asks |

## Giles Communication Accommodation Theory (CAT) Signals

- **Convergence:** Aligning vocabulary, register, and pacing with the counterparty to build rapport and collaborative momentum.
- **Divergence:** Shifting into abrupt, overly formal, or adversarial phrasing (e.g., `"Per my last email"`) that widens psychological distance.
- **Stance Dissonance:** Holding incompatible positions across sections of the same proposal (e.g., promising strict deadlines while disclaiming delivery commitment).

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, SDK, and MCP configuration
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Ecosystem research, competitor profiles, and primary citations
- [LICENSE](../LICENSE) — Apache-2.0 license terms
