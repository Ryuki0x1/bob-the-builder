# Sector Brain: Web, Product UI & Design Craft (`web-ui`)

Activate whenever building websites, SaaS dashboards, landing pages, browser extensions, or mobile UIs.

## 1. Design Direction Stack (`PRODUCT.md` + `DESIGN.md` + `impeccable` + `taste-skill`)
1. **Product & Surface Mode**: Lock Visitor Mode before styling (*Persuade* = marketing/landing, *Operate* = dashboards/tools, *Read* = docs/articles, *Experience* = portfolios/showcases).
2. **`impeccable` Workflow** (if present in `SKILL_REGISTRY.json`):
   - Run `<impeccable_dir>/scripts/impeccable context` once per session (`impeccable.cmd` on Windows when `sh` is unavailable; if launcher fails, read `PRODUCT.md`, `DESIGN.md`, and `reference/craft-floor.md` directly).
   - Enforce `reference/craft-floor.md` bans: no uniform card-grid defaults, no nested cards, no gratuitous eyebrow kickers/`01/02/03` filler, no gradient text crutches, no emoji standing in for SVG icons.
3. **`taste-skill` (`leonxlnx/taste-skill@design-taste-frontend`) Integration**:
   - Write a short **Design Read** (business type, visual world, restraint level, layout/motion dials) before generating components.
   - Apply one-section-per-screen rhythm, authentic typography pairing (`tabular-nums` for metrics, `65-75ch` prose measure), tinted neutrals, and single primary accent (`>= 4.5:1` WCAG AA contrast).
   - If `taste-skill` is missing locally and the user wants advanced frontend polish, surface `npx skills add leonxlnx/taste-skill@design-taste-frontend` via Skill Radar (`btb_radar.py`).
4. **Coherent Component Foundation**: Pick one base (`shadcn/ui`, `daisyUI`, `BoardUI`, `assistant-ui` / `CopilotKit` for AI chat, or targeted `Magic UI` / `React Bits` motion accents) aligned to `DESIGN.md` tokens.

## 2. Mandatory Two-Pass Visual & DOM Verification
Verify rendered output across `375px`, `768px`, `1280px`, and `1440px` after final UI edits:
- **Pass A (Visual / Spatial)**: Run `impeccable shot` / browser subagent / Playwright to inspect squint hierarchy, spacing rhythm, text wrapping, empty/loading/error states, and dark/light contrast.
- **Pass B (Mechanical DOM Box Audit)**: Run `impeccable detect --json --scope layout` (or `taste-skill` `gate.mjs` / Playwright DOM check) proving zero horizontal overflow (`scrollWidth <= innerWidth`), zero sibling bounding-box collisions, zero clipped text, and `>= 44x44px` (or `>= 24x24px` non-overlapping) touch targets.
- Record all visual/DOM checks as `[OBS]` in `TRACEABILITY.md`.
