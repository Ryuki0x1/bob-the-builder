# Product Demo & Real Screenshot Production Guide (Phase 10 — Conditional)

Activate Phase 10 only when the user opted into a demo/screenshots in Phase 3 or the project is a visual showcase where live screenshots clearly elevate documentation. Always match the toolchain to the project's real platform.

## 1. Real App Screenshots for README & Visual Proof — `Ryuki0x1/readme-screenshots`
For capturing crisp, verified screenshots of a built application (before/alongside video demos):
- **Workflow (`https://github.com/Ryuki0x1/readme-screenshots`)**:
  - **Web apps / static sites / MV3 extensions**: Start the local dev/preview server and capture key routes via headless Chromium (Playwright) across desktop and mobile viewports.
  - **Mobile / Flutter targets**: Use existing platform toolchains only when already installed (`adb screencap` for Android, `xcrun simctl` on macOS+Xcode for iOS)—**never** silently download gigabyte SDKs; if a native toolchain is absent, state the exact missing dependency honestly.
- **Storage & Hygiene**: Save compressed PNG/WebP captures inside `assets/` or `docs/images/` (kept lightweight for fast clones) and reference them with relative Markdown links (`./assets/...`).

## 2. Full Walkthrough Videos — `product-demo-agent-toolkit`
For interactive SaaS apps and frontends where the user wants a customer-ready video demo:
- **`chapter-dev-pty-ltd/product-demo-agent-toolkit`** (MIT, `https://github.com/chapter-dev-pty-ltd/product-demo-agent-toolkit`):
  ```bash
  npx @chapterdev/product-demo-agent-toolkit setup
  product-demo-agent-toolkit explore http://localhost:<port>
  product-demo-agent-toolkit rehearse film.json
  ```
- Produces 1080p/60fps walkthroughs with human-like cursor motion, realistic typing, smart element-load waits, editable `film.json` storyboards, browser frames, and optional voiceover. Review `film.json` against `.btb/04_contract_critic/SPEC.md` before final render.

## 3. Verified Companion Demo Toolkits
- **Remotion (`npx remotion skills add`)**: Programmatic React 1080p/60fps product launch/motion videos with custom callouts and device frames.
- **`archify` (when installed)**: Interactive HTML explainers, dual-theme animated SVGs, and 1080p MP4/WebM story videos for backend pipelines, APIs, and system architectures.
- **Repo Packaging**: Commit lightweight `.svg` / `.png` / `.webp` / `.gif` previews in `assets/`; upload heavy `.mp4` videos to GitHub Releases rather than bloating git history.
