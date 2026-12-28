# negolint — Competitive Research (2024–2026)

## Executive Summary

Open-source negotiation and contract-review tools in 2024–2026 have proliferated around **LLM-powered legal redlining** (`Rrosario88/PlayBookRedline`, `nkasuku/terms-ai`, `itzneel05/redline`, `Open-Source-Legal/OpenContracts`, `pattaj764/contract-nlp`) alongside **cloud writing assistants** (`Grammarly`). Legal redliners focus on parsing PDF/DOCX contracts against clause playbooks (`CUAD`), while cloud grammar tools upload sensitive drafts to external servers for generic tone checks. `negolint` (`v1.0.2`) occupies the **zero-egress, zero-dependency Python + Pure Safe Rust rhetorical and negotiation-prep linter niche**—checking BATNA framing, passive-aggressive tone drift, Giles CAT convergence, stance dissonance, and Ethos/Pathos/Logos structure with a `2026-07-28` stdio MCP server.

## Key Research & Ecosystem Findings (Cited)

1. **Playbook-Driven AI Redlining (`PlayBookRedline`):** Open-source React/Node/Claude application classifying contract clauses as Green/Yellow/Red against custom legal playbooks and exporting `.docx` tracked changes (<https://github.com/Rrosario88/PlayBookRedline>).
2. **Plain-Language Contract Review (`terms-ai`):** Open-source tool providing executive summaries, clause risk profiles, drafting-quality scores, and redline suggestions (<https://github.com/nkasuku/terms-ai>).
3. **Local-First Private Red-Flag Scanning (`itzneel05/redline`):** Runs entirely offline on open-weight LLMs via Ollama to keep sensitive legal agreements on-device (<https://github.com/itzneel05/redline>).
4. **Open-Source Legal AI Backend (`OpenContracts`):** MIT-licensed document ingestion, citation-graph, and MCP server backend for heavy legal workflows (<https://github.com/Open-Source-Legal/OpenContracts>).
5. **CUAD Benchmark Dataset (`contract-nlp`):** Uses the Contract Understanding Atticus Dataset (500+ contracts, 13,000+ annotations across 41 clause categories) for commercial risk scoring (<https://github.com/pattaj764/contract-nlp>).
6. **Giles Communication Accommodation Theory (CAT):** Linguistic framework modeling how speakers converge or diverge lexically during dialogue—adapted in `negolint` as a deterministic local signal for negotiation alignment.

## Competitor & Adjacent Ecosystem Profiles

### 1. `Rrosario88/PlayBookRedline`
- **Stack:** React, Vite, TypeScript, Node.js, Express, PostgreSQL, Anthropic Claude.
- **Strengths:** Full-stack PDF/DOCX ingestion, playbook-based Green/Yellow/Red clause grading, and `.docx` tracked-change exports.
- **Weaknesses:** Requires PostgreSQL and cloud LLM API calls; targets legal contract redlining rather than lightweight offline BATNA/CAT/rhetorical-tone linting.

### 2. `itzneel05/redline`
- **Stack:** Local-first CLI/UI powered by Ollama (Llama, Qwen, Gemma).
- **Strengths:** Strong privacy—sensitive freelancer/SMB contracts never leave the local machine.
- **Weaknesses:** Requires Ollama and gigabyte-scale model weights; slower and non-deterministic compared to pure-stdlib/Rust rule linting.

### 3. `Open-Source-Legal/OpenContracts`
- **Stack:** MIT-licensed full-stack document backend with REST/GraphQL APIs and MCP server.
- **Strengths:** Enterprise-grade legal annotation, permissions, citation graphs, and MCP integration.
- **Weaknesses:** Heavy deployment footprint for teams that only need a zero-dependency pre-send negotiation/tone linter.

### 4. `nkasuku/terms-ai` & `pattaj764/contract-nlp`
- **Stack:** Open-source contract risk scoring and plain-language revision apps (leveraging `CUAD`).
- **Strengths:** Tailored specifically to commercial legal clauses (indemnification, liability caps, termination).
- **Weaknesses:** Legal clause focus; do not check BATNA preparation briefs, Giles CAT convergence, or Ethos/Pathos/Logos rhetorical structure.

## Competitive Comparison Matrix (8 Dimensions)

| Dimension | `negolint` | `PlayBookRedline` | `itzneel05/redline` | `OpenContracts` | `contract-nlp` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Runtime Footprint** | Zero deps (Python + Rust) | Node + Postgres + API | Ollama + LLM weights | Full-stack server | Python + SQLite/NLP |
| **2. Offline Privacy (Zero Egress)** | 100% local | Cloud API (Claude) | 100% local | Self-hosted | 100% local |
| **3. BATNA / Concession Prep Lint** | Built-in | None | None | None | None |
| **4. Rhetorical Tone & Dissonance** | Built-in (`lint_rhetorical_tone`) | Clause risk only | Red-flag scan | Annotation | Risk score |
| **5. Giles CAT Convergence** | Built-in | None | None | None | None |
| **6. `.docx` Tracked-Change Redline** | No | Native | Text suggestions | Document backend | No |
| **7. CUAD Legal Clause Scoring** | No | Playbook-driven | LLM-driven | Annotation/RAG | Native (`CUAD`) |
| **8. Built-In Stdio MCP Server** | Native (`2026-07-28`) | None | None | Native | None |

## When Competitors Are Strictly Superior

- **Choose `PlayBookRedline`** when reviewing formal PDF/DOCX contracts against a corporate legal playbook and exporting `.docx` tracked changes.
- **Choose `OpenContracts`** when deploying a full-stack legal AI document platform with permissions, citation graphs, and GraphQL/MCP APIs.
- **Choose `itzneel05/redline`** when running offline open-weight LLM red-flag scans on freelancer contracts.
- **Choose `contract-nlp`** when scoring commercial legal agreements against the `CUAD` clause-risk dataset—and always involve qualified legal counsel for binding agreements.

## Architectural Deep-Dive: Pre-Send Rhetorical Hygiene

High-stakes negotiation emails and executive proposals rarely fail on spelling alone; they fail on:
1. **Passive-Aggressive Leaks:** Phrases like `"Per my last email, we need this ASAP."` trigger defensive divergence before the substance is read.
2. **Weak BATNA Framing:** Entering a negotiation without articulating credible alternatives invites asymmetric concessions.
3. **Stance Dissonance:** Making conflicting commitments across paragraphs erodes trust and gives counterparties leverage.
4. **Unbalanced Persuasion:** Structuring briefs across Ethos (credibility), Pathos (stakeholder impact), and Logos (evidence) improves executive clarity.

## Threat Model & Non-Goals

- **In Scope:** Pre-send rhetorical tone linting, BATNA/concession brief checks, Giles CAT lexical convergence, stance dissonance detection, and Ethos/Pathos/Logos brief compilation.
- **Out of Scope:** Legal contract review, binding compliance sign-off, `.docx` tracked-change generation, and non-English / heavily code-switched CAT sentiment scoring.

## Adoption & Integration Checklist

1. Install `negolint` (`pip install "git+https://github.com/skupriienko/negolint.git"`, zero runtime deps).
2. Optionally compile the Pure Safe Rust core (`cargo build --manifest-path rust/Cargo.toml --release`).
3. Run `python examples/quickstart.py` and `negolint benchmark` to verify local parity.
4. Lint high-stakes drafts with `lint_rhetorical_tone()` before sending proposals or escalations.
5. Register `negolint-mcp` (`MCP 2026-07-28`) for AI drafting agents performing local pre-send checks.
6. Route formal legal agreements through `PlayBookRedline`, `OpenContracts`, or licensed legal counsel.

## Frequently Asked Architectural Questions

- **Is `negolint` a substitute for a lawyer or contract review?** No. It is a pre-send rhetorical and negotiation-prep linter, never legal advice.
- **Does `negolint` upload my drafts to the cloud?** No. All checks execute 100% locally with zero network egress.
- **Does it require Ollama or PyTorch?** No. It uses pure Python `>=3.10` stdlib with an optional `#![forbid(unsafe_code)]` Rust worker.
- **Are legacy CLI aliases preserved?** Yes—`comm-nego-linter` and `comm-nego-linter-mcp` remain installed.
- **Does CAT convergence work reliably on non-English text?** No. Lexical convergence scores target English transcripts and should not be treated as ground truth for non-English or heavily code-switched text.

## Research Limitations & Future Work

- **Multi-Language Lexicons:** Adding Ukrainian and EU-language rhetorical tone and hedging rulesets.
- **Thread-Level Diffing:** Tracking stance dissonance automatically across multi-turn email exports.
- **Playbook Rule Extensions:** Allowing teams to supply custom banned-phrase and concession-policy JSON overlays.
- **Non-Invasive Editor Hooks:** Integrating `negolint` into local Markdown/PR pre-commit hooks for RFCs and executive memos.

## Evidence Notes & Methodology

- Legaltech and redlining comparisons draw directly from public GitHub repositories (`Rrosario88/PlayBookRedline`, `nkasuku/terms-ai`, `itzneel05/redline`, `Open-Source-Legal/OpenContracts`, `pattaj764/contract-nlp`).
- Local API symbols and CLI aliases match `src/negolint/` and `pyproject.toml` (`v1.0.2`).
- No speculative deal-win rates or unverified vendor pricing metrics are claimed.

## Verified Primary Sources (2024–2026)

1. **`Rrosario88/PlayBookRedline`** (Playbook-driven contract redlining) — <https://github.com/Rrosario88/PlayBookRedline>
2. **`nkasuku/terms-ai`** (Open-source contract review & plain-language linter) — <https://github.com/nkasuku/terms-ai>
3. **`itzneel05/redline`** (Local-first Ollama contract scanner) — <https://github.com/itzneel05/redline>
4. **`Open-Source-Legal/OpenContracts`** (Legal AI document backend & MCP) — <https://github.com/Open-Source-Legal/OpenContracts>
5. **`pattaj764/contract-nlp`** (CUAD-based commercial contract risk NLP) — <https://github.com/pattaj764/contract-nlp>
6. **Communication Accommodation Theory (CAT)** — <https://en.wikipedia.org/wiki/Communication_accommodation_theory>

## Negotiation-Prep vs Legal-Redlining Comparison

| Concern | `negolint` (Pre-Send Prep) | `PlayBookRedline` / `OpenContracts` (Legal Review) |
| :--- | :--- | :--- |
| **Primary Artifact** | Emails, proposals, RFCs, BATNA briefs | Formal PDF/DOCX contracts |
| **Primary Risk Caught** | Tone drift, weak BATNA, stance dissonance | Unfavorable indemnity/liability clauses |
| **Theoretical Basis** | Giles CAT + Ethos/Pathos/Logos + BATNA | Corporate legal playbooks + `CUAD` |
| **Runtime Requirement** | Zero deps (Python + Safe Rust) | Postgres/Claude or full-stack server |
| **Output Format** | Structured JSON lint findings | `.docx` tracked changes / annotations |

## Recommended Pre-Send Proposal Workflow

- **Drafting:** Compile core arguments across Ethos, Pathos, and Logos pillars before drafting prose.
- **BATNA Check:** Verify credible walk-away alternatives and symmetric concession limits are documented.
- **Tone Lint:** Run `lint_rhetorical_tone()` to catch passive-aggressive phrasing or premature hedging.
- **Dissonance Pass:** Check multi-paragraph drafts for contradictory commitments before sending externally.
- **Legal Escalation:** Hand formal binding agreements to `PlayBookRedline`, `OpenContracts`, or licensed counsel.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, SDK, and MCP configuration
- [ARCHITECTURE.md](ARCHITECTURE.md) — System topology, module breakdown, and AIAG-VDA FMEA
- [LICENSE](../LICENSE) — Apache-2.0 license terms
- [examples/quickstart.py](../examples/quickstart.py) — Runnable quickstart script
- [pyproject.toml](../pyproject.toml) — Package metadata, CLI aliases, and quality checks
