# comm-nego-linter

> **Zero-Dependency Negotiation Prep Linter, Rhetorical Tone Analyzer, Giles Communication Accommodation Theory (CAT) Scorer, Stance Dissonance Detector, and Ethos/Pathos/Logos Influence Brief Compiler.**

- **Version:** `1.0.0` · **License:** `Apache-2.0` + [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) (Community Seed Free `<200` employees; `$79/mo` Pro / `$149/mo` Team & Enterprise)
- **Runtime Dependencies:** `0` (`Python >=3.10` stdlib + `#![forbid(unsafe_code)]` Pure Safe Rust worker `comm-nego-worker`)
- **MCP Protocol:** `2026-07-28` (`comm-nego-linter-mcp`, 8 tools, 4 MiB stdin guard)

## Quickstart

```bash
pip install -e .
comm-nego-linter lint-tone --text "Per my last email, this is unacceptable."
comm-nego-linter benchmark --iterations 200
```

## CLI Subcommands (9)

- `lint-prep <prep.json>` — Validate BATNA, reservation price, target anchor, concession reciprocity, and weak hedging modals
- `lint-tone <file_or_text>` — Detect passive aggression, ambiguity, and escalation triggers
- `accommodation <turns.json>` — Giles CAT lexical Jaccard, sentence-length ratio, and question-rate convergence
- `stance <statements.json>` — Detect internal stance & commitment dissonance across statements
- `compile-brief <brief.json>` — Compile and score an Aristotelian Ethos/Pathos/Logos influence brief
- `audit-text <file>` — Run full tone, stance, and hedging audit on a text file
- `verify-license` — Community Seed or HMAC-SHA256 commercial token check
- `benchmark` — Python fallback vs Pure Safe Rust worker latency comparison
- `mcp` — Stdio JSON-RPC 2.0 MCP server (`2026-07-28`)
