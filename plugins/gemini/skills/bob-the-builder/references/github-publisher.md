# GitHub Publisher & Visual README Pipeline (Phase 11)

Run this pipeline strictly in order at the end of a project. Never skip the secret scan or audit gate—even in `auto` publish mode.

## Step 1: Full Verification & Deterministic Audit
1. Run the project's actual test suite, linter, typecheck, and production build after the last code edit.
2. Run BTB's deterministic auditor:
   ```bash
   python <skill_dir>/scripts/btb_audit.py --workspace . --pre-publish --check-evidence
   ```
3. Fix every error (banned packages, leaked secrets, tracked `.env`, broken relative links) before proceeding.

## Step 2: Deep Repo Scan & Personality Detection (`Sheshiyer/readme-skill` Pattern)
Before writing `README.md`, scan the actual repository so the README reads like an authentic landing page rather than a generic template:
1. **Scan real signals**: package manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`), `.github/workflows/*.yml` CI checks, test suites, directory tree, CLI entrypoints/routes, and git history.
2. **Detect project personality** and adapt sections/tone accordingly:
   - *CLI / DevTool*: quick install, command/flag reference, real terminal output examples.
   - *Web App / SaaS*: hero screenshots (`Ryuki0x1/readme-screenshots`), live demo/free-tier hosting guide, env/Infisical setup.
   - *API / Library*: endpoint/API examples, auth/security overview, SDK snippet.
3. **Preserve manual edits on updates**: When updating an existing `README.md`, respect user-written sections (or marker blocks such as `<!-- btb:start:* -->` / `<!-- btb:end:* -->`).

## Step 3: Brand Marks, Banners, Screenshots & Diagrams
1. **Logo & Favicon Suite**: If the project needs a real brand mark/app icon and `logo-design` (`kaankiziltug/logo-design-skill`) is installed, run its black-first SVG workflow, `svg_audit.py`, and `export_variants.py` (`favicon.ico`, PNG icons, monochrome/reversed lockups; on Windows run with `python`, not `python3`).
2. **Header Banner & Footer SVGs**: Generate animated retro SVG header & footer visuals (avoid generic boilerplate badges or filler text):
   ```bash
   python <skill_dir>/scripts/btb_banner.py --title "<Project Name>" --subtitle "<One-line value prop>" --author "<Author>" --out-dir assets
   ```
3. **Screenshots & Horizontal Minimal Diagrams**:
   - Embed real captured UI screenshots in `assets/` (if web/UI app).
   - Use **horizontal (`flowchart LR`)** Mermaid diagrams with **minimal 1–3 word labels** grouped cleanly by stage (never tall vertical boxes stuffed with prose), or `archify` exports derived strictly from **implemented modules and routes**.

## Step 4: Structured `README.md` Blueprint
Assemble `README.md` with:
1. Centered SVG banner (`./assets/banner.svg`) + logo (if created) + 1–2 sentence hook.
2. Verified shields.io badges matching user preference (`flat`, `flat-square`, or `for-the-badge` — license, stack, CI/test status; only include live GitHub stat badges when a real `owner/repo` exists).
3. **Visual Preview / Screenshots** (for UI apps) & **Core Features** (implemented only).
4. **Architecture** (verified Mermaid diagram + directory/module guide).
5. **Quickstart & Secrets Setup** (verified commands actually run in this session; Infisical `infisical run` or `.env.example` instructions).
6. **Verified Free-Tier / Deployment Notes** (if `budget.mode == "free_tier_only"`).
7. **License & Contributing** + centered SVG footer (`./assets/footer.svg`).

## Step 5: Context-Aware Sanitization & Publish Gate (`confirm` vs `auto`)
1. Run `python <skill_dir>/scripts/btb_sanitize.py --workspace . --dry-run` first to preview removed scratch dirs (`.btb/`, `.archify/`, caches, logs), preserved essentials (`Dockerfile`, `.env.example`, `assets/`, lockfiles), and `.gitignore` updates.
2. Read `publish.publish_mode` from `.btb/CONSTRAINTS.json` **before** `--apply`:
   - `local_only`: Keep local without remote push.
   - `confirm` *(Default)*: Present the dry-run sanitize manifest, README summary, target visibility, and semantic tag (`v0.1.0`/`v1.0.0`), and wait for explicit approval before `--apply` and push.
   - `auto`: Confirm `btb_audit.py --workspace . --pre-publish --check-evidence` exited `0` with zero secrets/errors and all tests passed -> run `btb_sanitize.py --workspace . --apply`, commit, tag (`v0.1.0`/`v1.0.0`), set repo topics, and push via `gh` / `git`. If `gh` is absent or unauthenticated, report exact local commit status and never fake a push.
