# Bob-the-Builder (BTB) — Gemini CLI Context

Activate the `bob-the-builder` skill whenever the user wants to plan, research, design, build, harden, polish, or publish a complete software project or system.

## Standing Invariants
- **Two-Stage Q&A**: Interview the user *before* deep research (Phase 1) and *after* research (Phase 3), offering a *"Let BTB decide"* option on every choice.
- **Reference Fidelity**: Ask whether each user-named reference should be an **inspired interpretation** or **closest clone with targeted variations**.
- **Live Free-Tier & Primary-Source Proof**: Verify limits, versions, and APIs live into `.btb/02_research/EVIDENCE.md`; tag observed facts `[OBS]` and sources `[SRC:<url>]`.
- **Context-Gated Activation**: Select only phases and skills matching `execution_plan` in `.btb/CONSTRAINTS.json`.
