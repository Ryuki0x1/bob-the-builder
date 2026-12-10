# Sector Brain: DevOps, Infisical Secrets & Security Hardening (`devops-security`)

Activate whenever a project handles API keys, OAuth, user data, cloud hosting, CI/CD, containers, or production deployments.

## 1. Infisical-First Secrets Architecture (Standing Memory Anchor)
Never store live secrets in git, exported workflow JSONs, or committed `.env` files:
1. **Preferred Manager — Infisical (`https://github.com/infisical/infisical`)**:
   - Local runtime injection: `infisical login` -> `infisical init` -> `infisical run --env=dev -- <cmd>`.
   - AI/Agent bridge: Official **`@infisical/mcp`** (`Infisical/infisical-mcp-server`) authenticated via Universal Auth machine identity (`INFISICAL_HOST_URL` supported for self-hosting).
   - Free-tier awareness (verify live): Infisical Cloud Free caps at **5 identities** and **3 environments** (`dev`, `staging`, `prod`) per project; self-hosting OSS removes those limits.
2. **Clean Fallback When `infisical` CLI Is Absent**: Use platform native encrypted secrets (`wrangler secret put`, GitHub Actions Secrets, Vercel/Fly/Railway env vaults) + local gitignored `.env` + committed `.env.example` with empty placeholder keys only.

## 2. Security, Supply-Chain & CI/CD Gates
- **Auth & Authorization**: Server-side token/session verification on every protected route; enforce object-level ownership (prevent IDOR); `argon2`/`bcrypt` for passwords.
- **Injection & Browser Defense**: Parameterized queries only; schema validation (`Zod`/`Pydantic`) on external input; HTML sanitization; strict CORS allowlist (no `*` with credentials); `HttpOnly; Secure; SameSite` cookies; CSP & rate limits.
- **Supply Chain & CI**: Include reproducible build/test CI (`.github/workflows/ci.yml`), multi-stage minimal `Dockerfile` (non-root user when containerized), pinned dependency lockfiles, and run `npm audit` / `pip-audit` + `btb_audit.py --workspace . --check-automation --check-handoff`.
- **Fail-Safe Defaults**: Check for fail-open auth, debug endpoints left enabled, or wildcard permissions (see `trailofbits/skills@insecure-defaults` pattern).
