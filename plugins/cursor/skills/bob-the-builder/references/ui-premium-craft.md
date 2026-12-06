# Anti-Slop Design System & Premium UI/UX Craft (Phase 9 — Conditional)

Activate Phase 9 only when the project has a visual UI (web, desktop, mobile, extension). Never force UI registries onto pure CLI tools or headless APIs. Always lock an explicit design system first to avoid AI template slop.

## 1. Lock Visual Identity with `DESIGN.md` (`awesome-design-md`)
- Use **`VoltAgent/awesome-design-md`** (`https://github.com/voltagent/awesome-design-md`) as the structural blueprint for a project-root **`DESIGN.md`**.
- Define concrete design tokens in `DESIGN.md` before writing UI components:
  - **Visual Direction & World**: Grounded metaphor (editorial paper, precision telemetry, studio craft—never vague words like "modern/sleek").
  - **Tinted Neutral Ramp**: Cohesive background, elevated surface, hairline border, muted text, and primary text.
  - **Single Primary Accent + Semantic Tokens**: >= 4.5:1 WCAG AA text contrast verified.
  - **Typography & Spacing**: Explicit font pairing (`16px` body, `1.5` line height, `tabular-nums` for metrics) on a strict **4px spacing grid**.
- If `ui-ux-pro-max` or `unslop` exists in `.btb/SKILL_REGISTRY.json`, run them alongside `DESIGN.md` to audit and elevate every screen.
- When the project needs a custom logo, app icon, or favicon suite and `logo-design` (`kaankiziltug/logo-design-skill`) is installed, route to it for black-first SVG construction, `svg_audit.py`, and `export_variants.py` (using `python` on Windows).

## 2. Curated Non-Slop UI Library Matrix

Recommend verified registries matched to the project type (and search **`https://toolfolio.com`** when specialized components or design tools fit the brief):

| Project Category | Recommended Open-Source / Free Registries | Best Fit |
|---|---|---|
| **AI Chat, Agents & Workflows** | **assistant-ui** (React chat runtime + tool UIs + thread approvals), **AI Elements** (plans, tasks, tools, workflow canvas on Tailwind + shadcn/ui + AI SDK), **CopilotKit** (app-aware React/Next.js copilots) | Agentic apps, multi-step tool UIs, human-in-the-loop approvals |
| **General App UI & Dashboards** | **shadcn/ui** (Tailwind + Radix/Base UI owned primitives), **BoardUI** (data-heavy dashboards with React Aria + TanStack Table + chat components), **daisyUI** (free semantic Tailwind classes + themes/dark mode) | SaaS apps, admin panels, data tables, fast clean theming |
| **Animations & Landing Pages** | **RareUI** (`rareui.com` / `swamimalode07/rare-ui` — Tailwind + Motion + shadcn CLI/MCP unique components, honors `prefers-reduced-motion`), **Magic UI** (`magicui.design`), **Aceternity UI** (`ui.aceternity.com`), **React Bits** | Marketing heroes, signature micro-interactions, showcase sections |

**Rules for Using Component Registries:**
- Prefer copy/CLI-owned primitives (`shadcn` CLI / Tailwind classes) over bloated opaque runtime wrappers.
- Never mix conflicting design systems randomly—pick one foundation (`shadcn/ui` or `daisyUI`) and layer targeted accent pieces (`RareUI` / `Magic UI` / `assistant-ui`) coherently using `DESIGN.md` tokens.
- Verify package names, CLI commands, and Tailwind v3/v4 compatibility against live official docs before installing.

## 3. Structural Craft & Visual Verification
- **Complete Interactive States**: Real loading skeletons, helpful empty states with primary action, and recoverable error banners.
- **Accessibility & Responsive Polish**: Keyboard navigation (`:focus-visible`, `Escape`, `aria-label` on icon-only controls), `prefers-reduced-motion`, `44x44px` mobile touch targets, zero horizontal overflow across `375px`, `768px`, `1280px`, and `1440px`.
- **Browser Inspection**: Start the dev server and inspect rendered desktop/mobile screenshots (via `browser` subagent or `playwright`) to catch overlap, contrast, or alignment bugs before Phase 10/11.
