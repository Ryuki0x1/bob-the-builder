# Anti-Slop Design System & Premium UI/UX Craft (Phase 9 — Conditional)

Activate Phase 9 only when the project has a visual UI (web, desktop, mobile, extension). Never force UI registries onto pure CLI tools, headless APIs, or headless automations. Always lock an explicit design system first.

Activate installed/available craft skills together: **`impeccable`** (`pbakaus/impeccable`), **`taste-skill`** (`leonxlnx/taste-skill@design-taste-frontend`), `awesome-design-md`, `ui-ux-pro-max`, or `unslop` via `SKILL_REGISTRY.json` / `btb_radar.py`. If `impeccable` or `taste-skill` is missing when planning a UI project in Phase 3, propose installing it **as a recommended default** before starting UI engineering.

## 1. Lock Visual Identity (`PRODUCT.md` + `DESIGN.md` + Taste Design Read)
- Use **`VoltAgent/awesome-design-md`** (`https://github.com/voltagent/awesome-design-md`) and `impeccable init` (`PRODUCT.md`) + `DESIGN.md` as the visual contract before coding components.
- Write a brief **`taste-skill` Design Read** (domain/vibe, restraint dial, motion/variance dial) and lock concrete tokens:
  - **Visitor Mode**: *Persuade / Experience* (bold expressive landing/showcase) vs. *Operate / Read* (precision, predictable density for dashboards/docs).
  - **Product World & Tinted Neutral Ramp**: Cohesive background, elevated surface, hairline border, muted text, primary text (tint secondary text from surface hue—never dead gray on colored surfaces).
  - **Single Primary Accent + Semantic Tokens**: `>= 4.5:1` WCAG AA body contrast (`>= 3:1` large text).
  - **Typography & Browser Surfaces**: Intentional display/body/mono pairing (`65-75ch` measure, `16px` body, `tabular-nums` for metrics) plus themed `::selection`, scrollbars, and `:focus-visible` rings.

## 2. Craft Floor & Explicit Slop Bans (`impeccable/reference/craft-floor.md` + `taste-skill`)
Refuse generic AI-template defaults unless explicitly requested by the user's brief:
- **No lazy card grids or nested cards**: Never default the whole page to uniform icon+heading+text card boxes; never nest cards inside cards.
- **No decorative kickers/numbers**: Omit gratuitous uppercase eyebrow labels above headings and decorative `01 / 02 / 03` numbering unless sequence carries real meaning.
- **No cheap surface crutches**: No gradient text, no one-sided accent bars (`border-left: 4px solid` on rounded boxes), no unrequested neobrutalist offset shadows, no unauthored glow halos, no fake sparklines/progress rings as filler, and no emoji standing in for an SVG icon system.
- **Clean Rhythm & Custom Marks**: Strict `4px` spacing scale with deliberate separation (more space *above* a heading than *below* it). Use `logo-design` black-first SVG workflow when a brand mark/favicon is needed.

## 3. Curated Non-Slop UI Library Matrix
Pick one coherent foundation (`shadcn/ui` or `daisyUI`), layer targeted pieces cleanly via `DESIGN.md` tokens, and verify package/Tailwind versions live before installing:

| Project Category | Recommended Open-Source / Free Registries | Best Fit |
|---|---|---|
| **AI Chat, Agents & Workflows** | **assistant-ui**, **AI Elements**, **CopilotKit** | Agentic apps, tool UIs, thread approvals, copilot panels |
| **General App UI & Dashboards** | **shadcn/ui**, **BoardUI**, **daisyUI** | SaaS apps, data tables, admin panels, clean dark/light themes |
| **Animations & Landing Pages** | **RareUI**, **Magic UI**, **Aceternity UI**, **React Bits** | Marketing heroes, signature micro-interactions, showcase motion |

## 4. Layout & Box Placement Verification
Run both **Pass A (Spatial & Squint Assessment)** and **Pass B (Mechanical DOM Box/Overlap/Overflow/Contrast Scan)** in [qa-verification.md](qa-verification.md) across `375px`, `768px`, `1280px`, and `1440px` using `impeccable shot` / `impeccable detect --json --scope layout` (and `taste-skill` `gate.mjs` / Playwright when installed) before moving to Phase 10/11.
