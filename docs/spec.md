# negolint Specification

## Scope
`negolint` lints negotiation preparation briefs, detects passive-aggressive or hedging rhetorical tone, scores Giles Communication Accommodation Theory (CAT) convergence, flags stance dissonance, and compiles Ethos/Pathos/Logos influence briefs.

## Components
1. **Negotiation Prep Linter (`engine.py`, `rust_core`)**: Validates BATNA, reservation price, anchor framing, concession symmetry, and hedging language.
2. **Rhetorical Tone & Stance Dissonance (`engine.py`, `rust_core`)**: Flags abrasive phrasing, passive-aggressive markers, and contradictory commitments across statements.
3. **Giles CAT Convergence Scorer (`engine.py`, `rust_core`)**: Measures lexical and structural alignment across conversational turns.
4. **Influence Brief Compiler (`engine.py`, `rust_core`)**: Organizes arguments into Ethos, Pathos, and Logos pillars.

## Interfaces
- **CLI**: `negolint` (alias `comm-nego-linter`).
- **MCP**: `negolint-mcp` (alias `comm-nego-linter-mcp`, stdio JSON-RPC 2.0, `2026-07-28`).
