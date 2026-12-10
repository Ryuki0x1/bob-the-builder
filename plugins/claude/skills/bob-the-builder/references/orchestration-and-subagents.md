# Subagent Orchestration, Multi-Instance CLI & Cost Control Guide

Bob-the-Builder **never forces one orchestration style**. During **Phase 1 (Pre-Research Q&A)**, ask how BTB workers should be orchestrated (always offering **"Let BTB decide"**):

| Mode | How It Works | Best When |
|---|---|---|
| **`in_chat_subagents`** | Spawns native in-chat workers with fresh contexts (`invoke_subagent` / `define_subagent` in Antigravity, subagent prompts in Codex, `Agent` tool in Claude Code). | Interactive IDE/chat sessions needing clean fresh-context reviewers/builders. |
| **`swarm`** | Uses native Swarm coordination (`swarm` in Antigravity when `/swarm` is active, or parallel isolated git worktree workers via a shared board). | Large builds with parallel tracks (`backend`, `frontend`, `tests`, `verifier`). **Rule**: Never invoke Antigravity's `swarm` tool unless `/swarm` is active or a swarm already exists. |
| **`cli_multi`** | Launches multiple headless CLI instances (`agy -p`, `codex exec`, `claude -p`, `gemini -p`) in parallel via `scripts/btb_spawn.py`. | Multi-process isolation across CLI tools/models or automated terminal pipelines. |
| **`sequential`** | Single agent executes active phases in order, reading only one `0k_*/` folder + `HANDOFF.md` at a time. | Harnesses without subagent support or ultra-lean quota budgets. |

## 1. Auto-Creating Specialist Subagents

In **Phase 4** (after Blueprint & Critic Gate pass), if `orchestration.auto_scaffold_agents == true`:
1. **In-Chat Creation (Antigravity)**: Call `define_subagent` for active phase specialists or promoted `brain-*` skills (`Workspace: "inherit"` for readers/critics/QA; `"share"`/`"branch"` for parallel code authors).
2. **In-Chat Prompting (Codex / Claude Code)**: Prompt native subagent threads passing only file pointers (`CONSTRAINTS.json`, `HANDOFF.md`, `0k_*/CONTEXT.md`).
3. **Persistent Project Agent Files (`scripts/btb_agents.py`)**:
   ```bash
   python <skill_dir>/scripts/btb_agents.py --workspace . [--project <slug>] --harness <antigravity|codex|claude|all> --phases <active_phases>
   ```
   Generates **only** agents for `active_phases`. Temporary `btb-*` files are cleaned by `btb_sanitize.py`; user-promoted `brain-*` agents survive sanitize.

## 2. Headless Multi-Instance CLI Workers (`scripts/btb_spawn.py`) & `TokenEconomizer` Compatibility

| CLI Tool | Verified Non-Interactive Command Pattern | `microsoft/TokenEconomizer` Role |
|---|---|---|
| **Antigravity (`agy`)** | `agy -p "<prompt>" --output-format json` | **Do not rely on `TokenEconomizer` on `agy`**: `agy` lacks `NO_SIDE_CALLS`, disabling proposer/pruning/loop-judge. Use BTB's native `hooks.json` (`btb_hook.py` + `btb_handoff.py`) instead. |
| **Codex (`codex`)** | `codex exec "<prompt>" --json -o <output_file>` | Optional companion plugin (`TokenEconomizer` officially supports Codex for ~18–31% multi-session cost savings). |
| **Claude Code (`claude`)** | `claude -p "<prompt>" --output-format json` | Optional companion plugin (`TokenEconomizer` officially supports Claude Code). |
| **Gemini CLI (`gemini`)** | `gemini -p "<prompt>"` | Use native BTB ICM scoping + `btb_handoff.py`. |

Always run `btb_spawn.py --dry-run` or check `btb_radar.py` CLI availability first; if a binary is missing from `PATH`, report it honestly and fall back to `in_chat_subagents` or `sequential`.
