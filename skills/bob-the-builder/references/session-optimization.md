# Senior-Dev Session Optimization & Context Engineering Protocol

Long chat sessions fail not from lack of model intelligence, but from **context rot** (attention dilution over accumulated terminal logs, stale retries, and competing instructions). Apply these six deterministic controls to ship like a senior engineer:

## 1. Externalize State — Treat Chat as Transient
- Never keep architecture specs, API discoveries, or requirements solely in chat history.
- Write specs to `04_contract_critic/SPEC.md`, verified external docs to `02_research/EVIDENCE.md`, ADRs to `05_architecture/DECISIONS.md`, and run `btb_handoff.py checkpoint` at every phase boundary.
- Reference file paths rather than duplicating large blocks of markdown or JSON in chat replies.

## 2. One Active Project, One Active Stage
- In multi-project conversations, check `.btb/ACTIVE_PROJECTS.json` (`btb_handoff.py status`).
- Load **only** the active project's `< 2 KB` `HANDOFF.md`, `CONSTRAINTS.json`, and active `0k_*/CONTEXT.md` stage folder. Never load unrelated projects or all 11 stages at once.

## 3. Progressive Disclosure & Trigger Discipline
- Keep `SKILL.md` files concise (`< 250` lines) with third-person, intent-triggered descriptions (`<= 1024` chars) so they consume minimal baseline tokens and load references only on demand.
- Activate MCP servers and external skills strictly for the active project (`execution_plan.selected_skills`) instead of dumping unused schemas into every turn.

## 4. 3-Strike Root-Cause Pivot (Loop-Breaking)
- Never brute-force the same failing command or test patch more than twice.
- On the 3rd consecutive failure (`btb_hook.py` also flags this on Antigravity `PreInvocation`), stop retrying, inspect the actual config/docs/environment, log the root cause in `.btb/LESSONS.jsonl`, or escalate to a clean subagent / user question.

## 5. Fresh-Context Cold Verification (`verification-before-completion`)
- Do not let the same polluted author trajectory grade its own work when subagents are available (`orchestration.mode`: `in_chat_subagents` / `swarm` / `cli_multi`).
- **Anti-Rationalization Iron Law**: Never say *"fixed"*, *"should work"*, *"linter passed so it builds"*, or *"ready"* without running the full verification command **after the final edit** and observing exit code `0` (`[OBS]`).

## 6. Clean Session Handoffs & Self-Improvement Folding
- Before `/compact`, or when a thread grows noisy after major milestones, run:
  ```bash
  python <skill_dir>/scripts/btb_handoff.py --workspace . --project <slug> checkpoint --phase <N> --status "<state>" --next-action "<exact next step>"
  ```
- When an operational quirk or fix is verified (`[OBS]`), log it with `btb_handoff.py log-lesson` and run `btb_handoff.py fold` so facts confirmed across `>= 2` tasks auto-promote into `.btb/FACTS.json` (and contradicted facts are pruned).
- In Antigravity, if starting a fresh thread is cleaner than compacting, use `ConversationService` (`conversations` skill) or start a new chat seeded with `HANDOFF.md`.
