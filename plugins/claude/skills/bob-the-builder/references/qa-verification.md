# Aspect-by-Aspect QA & UI Layout Verification Guide (Phase 7 & Post-UI QA)

Run QA **cold after the final edit** in Phase 6 (and re-run UI/Security QA after Phases 8–9). Every active aspect of the project must have its own dedicated QA verification and `[OBS]` proof recorded in `.btb/04_contract_critic/TRACEABILITY.md`.

## 1. Per-Aspect QA Matrix (Activate Only Relevant Aspects)

| Project Aspect | Mandatory QA Checks | Required `[OBS]` Evidence |
|---|---|---|
| **1. Functional & Core Logic** | Happy paths, boundary/empty values, invalid inputs, state transitions, CLI flags & non-zero exit codes | Test suite output (`pytest`, `vitest`, `unittest`, etc.) run after final edit |
| **2. Data & Persistence** *(if DB/files)* | Schema/migration apply cleanly, CRUD round-trip, uniqueness/foreign-key failures, corrupt/empty state recovery | Integration test or observed DB/query command output |
| **3. API & Integration** *(if backend/API)* | HTTP status codes (`200/400/401/403/404/429`), schema validation, auth guards, timeouts/retries | Observed endpoint test results (`curl`/test client logs) |
| **4. Security & Secrets** *(Phase 8)* | `btb_audit.py`, zero hardcoded secrets, app boots with Infisical / `.env.example`, auth/IDOR, XSS/SQLi, CORS/CSP, CVE audit | `btb_audit.py` JSON/text pass + audit output |
| **5. UI Placement, Layout & Visuals** *(Phase 9)* | Two-pass Layout + Mechanical Box/Overlap/Overflow/Contrast QA across `375px`, `768px`, `1280px`, `1440px` + SVG/asset render inspection | Rendered screenshots inspected + bounding-box/audit pass (see §2) |
| **6. Build & Performance** | Clean production build (`npm run build`, typecheck), zero console/page errors, asset size/lazy loading | Observed build exit code `0` & console-clean log |
| **7. Demo, Docs & Release** *(Phases 10–11)* | Quickstart commands tested, horizontal Mermaid diagram readable, relative image links resolve, `btb_audit.py --pre-publish --strict-clean --check-evidence` | Observed audit exit `0` + verified link check |

---

## 2. UI Placement, Layout & Box Integrity QA (`pbakaus/impeccable` Standard)

Whenever the project includes a UI (or generated SVG visuals like `banner.svg` / logos), run **two isolated assessments** before sign-off:

### Pass A — Visual & Spatial Layout Assessment (`impeccable/reference/layout.md`)
Inspect rendered screenshots across mobile (`375px`), tablet (`768px`), and desktop (`1280px`/`1440px`) and answer with concrete evidence (never a bare "yes"):
1. **Squint Test / Reading Order**: With detail blurred, do primary, secondary, and supporting groups read clearly in priority order?
2. **Box & Text Placement**: Are all boxes, text labels, icons, badges, and shadows aligned cleanly without clipping, collision, awkward wrapping, or asymmetric drift?
3. **Grouping & Proximity**: Are related elements grouped by tight spacing rather than lazy wrapper borders/cards? Is there more space *above* a heading than *below* it?
4. **Rhythm & Structure**: Does spacing contrast deliberately (`4px` scale) instead of repeating one uniform gap everywhere? Does topology match content instead of cookie-cutter equal card grids?
5. **Density & Visitor Mode**: Does density fit *Persuade/Experience* (editorial/landing) vs. *Operate/Read* (dashboards/docs)?
6. **Extremes & Adaptation**: Test long strings, empty states, loading/error states, 200% zoom, sticky headers, modals, and RTL (`dir="rtl"`) if applicable. Verify DOM/focus order matches visual order.

### Pass B — Mechanical DOM & Audit Scan (`impeccable/reference/audit.md`)
If `impeccable` is installed, run:
```bash
impeccable detect --json --scope layout
impeccable shot <url-or-page>
```
Otherwise run an automated browser/Playwright check verifying **every** mechanical invariant:
- **Zero Overlap / Collision**: Sibling interactive controls, cards, and text boxes have zero unintended `getBoundingClientRect()` overlap.
- **Zero Horizontal Overflow**: `document.documentElement.scrollWidth <= window.innerWidth` at every breakpoint.
- **Zero Clipped Text**: Elements with `overflow: hidden` / `text-overflow` do not silently truncate critical headings, labels, or buttons.
- **Touch & Contrast**: Contrast >= 4.5:1 body (>= 3:1 large text); touch targets >= 44x44px (or WCAG SC 2.5.8 >= 24x24px with non-overlapping spacing); `prefers-reduced-motion` preserves state transitions.
- **Rendered SVG Check**: Render generated SVGs (`render_png.py` or headless Chrome) and inspect the PNG visually to verify shadow, font, and icon alignment.

### 5-Dimension UI Audit Scorecard (`0–4` each, `/20` total)
Score **Accessibility**, **Performance**, **Theming**, **Responsive Design & Touch**, and **Implementation Integrity** (tagging issues `P0` Blocking -> `P3` Polish) and resolve all `P0`/`P1` findings before Phase 10/11.
