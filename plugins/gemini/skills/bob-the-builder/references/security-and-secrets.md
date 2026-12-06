# Dedicated Security & Secrets Hardening (Phase 8 — Conditional)

Activate Phase 8 whenever the project handles API keys, authentication, user data, network services, or cloud deployments. Skip cleanly only for zero-secret, offline, static projects (while still running `btb_audit.py` before release). Delegate to `btb-security` cold after Phase 7 QA passes.

## 1. Secrets Management (Zero Hardcoded Keys)

Ask/check `.btb/CONSTRAINTS.json -> security.secrets_manager` (recommend **Infisical** for multi-environment projects or teams):

### Infisical (`https://github.com/infisical/infisical`)
- **Why**: Injects secrets into process memory at runtime without storing live credentials in committed `.env` files.
- **Free Tier Reality (verify live before quoting)**: Infisical Cloud Free caps at **5 identities** (humans + machine identities combined) and **3 environments** per project (e.g., `dev`, `staging`, `prod`), plus API rate limits. Self-hosting the open-source core removes identity/environment caps.
- **Standard Local Workflow**:
  ```bash
  infisical login
  infisical init
  infisical run --env=dev -- <start-command>
  ```
- **CI/CD Workflow**: Authenticate via Machine Identity / Service Token stored in the CI provider's encrypted secrets (counting against the 5-identity limit on Cloud Free).
- **Fallback (`platform_native` or `local_env_only`)**: Use platform secrets (`wrangler secret put`, Vercel/Fly/GitHub Actions encrypted secrets) and a gitignored local `.env` paired with a committed `.env.example` containing **empty placeholder keys only**.

## 2. Application & Dependency Hardening Checklist

Verify every applicable item before leaving Phase 8:
1. **Secret Leak Scan**: Run `python <skill_dir>/scripts/btb_audit.py --workspace .` — zero API keys, private keys, or un-ignored `.env` files.
2. **Auth & Authorization**: Server-side session/token verification on every protected route; object-level ownership checks (prevent IDOR); secure password hashing (`argon2`/`bcrypt`/`scrypt`) when not delegating to OAuth.
3. **Input & Injection Defense**: Schema validation (Zod/Pydantic/Valibot) on all external inputs; parameterized DB queries only; sanitize HTML/Markdown rendering to block XSS; safe path normalization to prevent path traversal.
4. **Transport & Browser Headers**: Strict CORS allowlist (no wildcard `*` with credentials), `HttpOnly; Secure; SameSite` cookies, CSP / security headers (`X-Content-Type-Options`, `Referrer-Policy`), and rate limiting on auth/write/AI endpoints.
5. **Supply Chain & Dependencies**: Run ecosystem vulnerability audit (`npm audit`, `pip-audit`, `cargo audit`, etc.) and verify zero banned tools from `.btb/CONSTRAINTS.json`.
6. **Installed Skill Routing**: If `security-audit` or `security-best-practices` exists in `.btb/SKILL_REGISTRY.json`, execute its full review checklist.
