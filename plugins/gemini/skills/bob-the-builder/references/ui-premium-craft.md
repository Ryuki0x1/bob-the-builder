# Anti-Slop Design System & Premium UI/UX Craft (Phase 9 — Conditional)

Activate Phase 9 only when the project has a visual UI (web, desktop, mobile, extension). Never force UI registries onto pure CLI tools or headless APIs. Always lock an explicit design system first.

If **`impeccable`** (`pbakaus/impeccable`), `ui-ux-pro-max`, or `unslop` exists in `.btb/SKILL_REGISTRY.json`, apply them alongside `DESIGN.md` (`impeccable context`, `impeccable shot`, `impeccable detect --json --scope layout`).

## 1. Lock Visual Identity with `DESIGN.md` (`awesome-design-md`)
- Use **`VoltAgent/awesome-design-md`** (`https://github.com/voltagent/awesome-design-md`) as the structural blueprint for a project-root **`DESIGN.md`**.
- Define concrete tokens before writing UI components:
  - **Visitor Mode**: *Persuade / Experience* (bold expressive landing/showcase) vs. *Operate / Read* (precision, predictable density for dashboards/docs).
  - **Product World & Tinted Neutral Ramp**: Cohesive background, elevated surface, hairline border, muted text, primary text (tint secondary text from the surface hue—never dead neutral gray on colored backgrounds).
  - **Single Primary Accent + Semantic Tokens**: >= 4.5:1 WCAG AA body contrast (>= 3:1 large text).
  - **Typography & Browser Surfaces**: Intentional display/body/mono pairing (`65–75ch` measure, `16px` body, `tabular-nums` for metrics) plus **themed browser-native surfaces** (`::selection`, custom scrollbars, `:focus-visible` rings, caret, underline offset).

## 2. Craft Floor & Explicit Slop Bans (`impeccable/reference/craft-floor.md`)
Refuse generic AI-template defaults unless explicitly requested by the user's brand:
- **No lazy card grids or nested cards**: Never default the whole page to uniform icon+heading+text card boxes; never nest cards inside cards.
- **No decorative kickers/numbers**: Omit gratuitous uppercase eyebrow labels above headings and decorative `01 / 02 / 03` numbering unless sequence carries real meaning.
- **No cheap surface crutches**: No gradient text, no one-sided accent bars (`border-left: 4px solid` on rounded boxes), no zero-blur neobrutalist offset shadows (`4px 4px 0`) outside an actual neobrutalist brief, no unauthored glow halos, no fake sparklines/progress rings as filler, and no emoji standing in for an SVG icon system.
- **Clean Typography & Rhythm**: Strict `4px` spacing scale with deliberate contrast between tight groups and generous separation (more space *above* a heading than *below* it).
- **Custom Logo & Icons**: When the project needs a custom logo, app icon, or favicon suite and `logo-design` (`kaankiziltug/logo-design-skill`) is installed, run its black-first SVG workflow, `svg_audit.py`, and `export_variants.py` (using `python` on Windows).

## 3. Curated Non-Slop UI Library Matrix
Recommend verified registries matched to the project type (and search **`https://toolfolio.com`** when specialized components fit):

| Project Category | Recommended Open-Source / Free Registries | Best Fit |
|---|---|---|
| **AI Chat, Agents & Workflows** | **assistant-ui**, **AI Elements**, **CopilotKit** | Agentic apps, tool UIs, thread approvals, copilot panels |
| **General App UI & Dashboards** | **shadcn/ui**, **BoardUI**, **daisyUI** | SaaS apps, data tables, admin panels, clean dark/light themes |
| **Animations & Landing Pages** | **RareUI**, **Magic UI**, **Aceternity UI**, **React Bits** | Marketing heroes, signature micro-interactions, showcase motion |

Pick one coherent foundation (`shadcn/ui` or `daisyUI`), layer targeted accent pieces cleanly via `DESIGN.md` tokens, and verify package/Tailwind versions live before installing.

## 4. Layout & Box Placement Verification
After building/polishing UI, run both **Pass A (Spatial & Squint Assessment)** and **Pass B (Mechanical DOM Box/Overlap/Overflow/Contrast Scan)** in [qa-verification.md](qa-verification.md) across `375px`, `768px`, `1280px`, and `1440px` before moving to Phase 10/11.
