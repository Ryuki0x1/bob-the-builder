# Cross-Harness Capability Adapters & Context Architecture

Bob-the-Builder (`bob-the-builder`) follows the universal Agent Skills specification (`SKILL.md` + `references/` + `scripts/` + `assets/`) and uses **ICM-style numbered stage folders** inside `.btb/` (`01_intake_qna/`–`11_release/`, inspired by `RinDig/icm-architect`, Van Clief & McDermott) so state and contracts are human-readable plain files on any harness.

## Harness Tool Mapping

| Abstract BTB Capability | Antigravity (`agy`) | Codex CLI / App | Claude Code | Cursor / Windsurf / Gemini CLI |
|---|---|---|---|---|
| **Skill Discovery Root** | `.agents/skills/`, `~/.gemini/config/` | `~/.codex/skills/`, `.agents/skills/` | `~/.claude/skills/`, `.claude/skills/` | `.cursor/skills/`, `.gemini/skills/`, `.agents/skills/` |
| **Web / Community Search** | `search_web` / `browser` subagent | Built-in search / `agent-reach` | `WebSearch` / `WebFetch` | Built-in search / fetch / MCP |
| **User Q&A / Grill** | `ask_question` or direct reply | `request_user_input` or direct reply | `AskUserQuestion` or direct reply | Direct structured reply |
| **Subagent Dispatch** | `invoke_subagent` (pass `.btb/0k_*/CONTEXT.md`) | `spawn_agent` / subagent workers | `Agent` / `Task` tool | Subagent or sequential role simulation |
| **Browser Visual Check** | `browser` subagent (`Model: "flash"`) | `playwright` / `readme-screenshots` | Playwright / Browser MCP | Browser tool / Playwright |
| **Shell & Scripts** | `run_command` (Windows: `python`, not `python3`) | `shell` / terminal tool | `Bash` tool | Terminal tool |

## Optional Linux Context-Efficiency Adapter: `openai/mcpfs`
When running inside Linux or container environments with many MCP servers:
- **`openai/mcpfs`** (`https://github.com/openai/mcpfs`) mounts trusted MCP servers as a read-only Linux filesystem (`mcpfs-fusefs` or `mcpfs-virtiofs`), allowing agents to inspect skill/resource catalogs via standard `ls`/`cat` and run tools via shell commands without flooding model context with oversized MCP schemas.
- **Caveats to enforce**: Upstream marks `mcpfs` as an early experimental developer demo (not production-ready), Linux FUSE/virtio-fs only, and requires using **trusted MCP servers only** (catalogs process on mount). Keep BTB's default execution independent of `mcpfs` so Windows and macOS harnesses work identically.

## Sequential Fallback (Harnesses Without Subagents)
If the current harness has no subagent spawning tool, execute active phases sequentially in the main thread:
1. Read `.btb/CONSTRAINTS.json` and only the current `.btb/<stage>/CONTEXT.md`.
2. Perform the Phase 4 Critic Audit and Phase 7 QA cold against `.btb/CONSTRAINTS.json`, `.btb/02_research/EVIDENCE.md`, and `.btb/04_contract_critic/TRACEABILITY.md`.
3. Rely on `scripts/btb_audit.py` and real test runs rather than memory.
