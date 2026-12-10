# GitHub Publisher, Employee Handoff Pack & Visual README Pipeline (Phase 11)

Run this pipeline strictly in order at the end of a project. Never skip the secret scan, handoff verification, or audit gate—even in `auto` publish mode.

## Step 1: Full Verification & Deterministic Audit
1. Run the project's actual test suite, linter, typecheck, and production build after the last edit.
2. Generate/verify the **Capable-Employee Handoff Pack** (when `handoff.employee_handoff_pack == true`):
   - `docs/ARCHITECTURE.md`: System topology (horizontal Mermaid diagram), module/workflow boundaries, external integrations, and explicit *"How to Customize / Extend"* points.
   - `docs/CONFIGURATION.md`: Complete table of every env var, Infisical secret path, feature flag, webhook URL, and account mapping—paired with `.env.example` (empty placeholders only).
   - `docs/RUNBOOK.md`: Local dev (`infisical run --env=dev -- ...`), staging/prod deploy, health checks, webhook replay/DLQ recovery, secret rotation, and rollback.
   - `docs/SECURITY.md`: Threat model, auth/RBAC rules, webhook HMAC/replay/idempotency guarantees, and audit summary.
   - `docs/ADR/`: Key architectural decision records preserved from `05_architecture/DECISIONS.md`.
3. Run BTB's deterministic auditor:
   ```bash
   python <skill_dir>/scripts/btb_audit.py --workspace . --pre-publish --check-evidence --check-handoff [--check-automation]
   ```
4. Fix every error before proceeding.

## Step 2: Deep Repo Scan & Personality Detection (`readme-skill` Pattern)
Scan real signals (`package.json`/`pyproject.toml`, `.github/workflows/`, tests, tree, routes/workflows, git history) and tailor `README.md` to project personality (*CLI/DevTool*, *Web App/SaaS*, *Automation/Integration*, or *API/Library*), preserving manual user edits when updating existing repos.

## Step 3: Brand Marks, Banners, Screenshots & Diagrams
1. **Logo & Favicon Suite**: Run `logo-design` workflow if a brand mark is needed (`python` on Windows).
2. **Header Banner & Footer SVGs**:
   ```bash
   python <skill_dir>/scripts/btb_banner.py --title "<Project Name>" --subtitle "<One-line value prop>" --author "<Author>" --out-dir assets
   ```
3. **Screenshots & Horizontal Minimal Diagrams**: Embed real captured screenshots (`assets/`) and use clean horizontal (`flowchart LR`) Mermaid diagrams with 1–3 word node labels derived strictly from implemented modules.

## Step 4: Structured `README.md` Blueprint
Assemble `README.md` with: banner SVG -> linked shields.io badges -> Visual Preview/Screenshots & Implemented Features -> Architecture diagram & `docs/` handoff index -> Quickstart & Infisical/env setup -> Verified Free-Tier / Deployment Notes -> License & clickable footer SVG (no duplicate plain-text footer signature below it).

## Step 5: Self-Improvement Retro, Sanitization & Publish Gate (`confirm` vs `auto`)
1. Log verified lessons from this build (`btb_handoff.py log-lesson`) and fold confirmed facts (`btb_handoff.py fold`).
2. Run `python <skill_dir>/scripts/btb_sanitize.py --workspace . --dry-run` first (use `--keep-memory` if keeping `.btb/` multi-project state locally; never commit raw logs or `.hook_state.json`).
3. Read `publish.publish_mode` from `CONSTRAINTS.json` **before** `--apply`:
   - `local_only`: Keep local without remote push.
   - `confirm` *(Default)*: Present dry-run manifest, `docs/` handoff summary, README summary, visibility, and tag (`v0.1.0`/`v1.0.0`), and wait for explicit approval.
   - `auto`: Confirm `btb_audit.py --pre-publish --check-evidence --check-handoff` exited `0` and all tests passed -> run `btb_sanitize.py --apply`, commit, tag, set topics, and push via `gh`/`git`. If `gh` is absent or unauthenticated, report exact local commit status and never fake a push.
