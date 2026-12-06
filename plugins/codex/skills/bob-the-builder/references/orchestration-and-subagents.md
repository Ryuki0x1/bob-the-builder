# Subagent Orchestration & Multi-Instance CLI Guide

Bob-the-Builder **never forces one orchestration style**. During **Phase 1 (Pre-Research Q&A)**, ask the user how they want BTB workers orchestrated (always offering **"Let BTB decide"**):

| Mode | How It Works | Best When |
|---|---|---|
| **`in_chat_subagents`** | Spawns native in-chat workers with fresh contexts (`invoke_subagent` / `define_subagent` in Antigravity, subagent prompts in Codex, `Agent` tool in Claude Code). | Interactive IDE/chat sessions where you want visibility and quick turn-around. |
| **`swarm`** | Uses native Swarm coordination (`swarm` in Antigravity when `/swarm` is active, or parallel isolated git worktree workers communicating via a shared board). | Large builds with parallel tracks (`backend`, `frontend`, `tests`, `verifier`). **Rule**: Never invoke Antigravity's `swarm` tool unless `/swarm` is active or a swarm already exists. |
| **`cli_multi`** | Launches multiple headless CLI instances (`agy -p`, `codex exec`, `claude -p`, `gemini -p`) in parallel via `scripts/btb_spawn.py`. | True multi-process isolation across different CLI tools/models or automated terminal pipelines. |
| **`sequential`** | Single agent executes active phases in order, reading only one `.btb/<stage>/` folder at a time. | Harnesses without subagent support or ultra-lean token/quota budgets. |

## 1. Auto-Creating Specialist Subagents

In **Phase 4** (after the Blueprint & Critic Gate pass), if `orchestration.auto_scaffold_agents == true`:
1. **In-Chat Creation (Antigravity)**: Call `define_subagent` for each active phase specialist (`btb-architect`, `btb-builder`, `btb-qa`, plus conditional `btb-security`, `btb-designer`, `btb-demo`, `btb-publisher`), or invoke them with `Workspace: "inherit"` (researchers/QA/critics) and `"share"`/`"branch"` (parallel code writers).
2. **In-Chat Prompting (Codex / Claude Code)**: Prompt native subagent threads directly (`spawn_agent` / `Agent` tool), passing only file pointers (`.btb/CONSTRAINTS.json` and `.btb/<stage>/CONTEXT.md`).
3. **Persistent Project Agent Files (`scripts/btb_agents.py`)**: Run:
   ```bash
   python <skill_dir>/scripts/btb_agents.py --workspace . --harness <antigravity|codex|claude|all> --phases <active_phases>
   ```
   This scaffolds native role definitions into `.agents/agents/btb-*.md` (Antigravity/universal), `.codex/agents/btb-*.toml` (Codex), or `.claude/agents/btb-*.md` (Claude Code)—generating **only** agents for active phases. (Clean up `.agents/agents/btb-*`, `.codex/agents/btb-*`, or `.claude/agents/btb-*` on publish if they were temporary project helpers rather than user-owned repo config.)

## 2. Running Headless Multi-Instance CLI Workers (`scripts/btb_spawn.py`)

When `orchestration.mode == "cli_multi"`, dispatch parallel or targeted headless CLI workers using verified flags:

| CLI Tool | Verified Non-Interactive Command Pattern |
|---|---|
| **Antigravity (`agy`)** | `agy -p "<prompt>" --output-format json` *(optional `--mode accept-edits` / `--mode plan`)* |
| **Codex (`codex`)** | `codex exec "<prompt>" --json -o <output_file>` |
| **Claude Code (`claude`)** | `claude -p "<prompt>" --output-format json` *(optional `--allowedTools`)* |
| **Gemini CLI (`gemini`)** | `gemini -p "<prompt>"` *(optional `--approval-mode`)* |

Run via BTB's deterministic dispatcher:
```bash
python <skill_dir>/scripts/btb_spawn.py --workspace . --cli <auto|agy|codex|claude|gemini> --tasks-file .btb/04_contract_critic/CLI_TASKS.json --dry-run
```
- Always run `--dry-run` or verify `shutil.which` availability first; if a CLI binary is missing from `PATH`, report it honestly and fall back to `in_chat_subagents` or `sequential` with user awareness.
- Each worker receives a short prompt pointing to `.btb/CONSTRAINTS.json` + `.btb/<stage>/CONTEXT.md` and writes logs to `.btb/<stage>/worker_<role>.log`.
