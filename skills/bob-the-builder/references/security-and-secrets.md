# Dedicated Security, Infisical & Webhook Hardening (Phase 8 — Conditional)

Activate Phase 8 whenever the project handles API keys, webhooks, OAuth/auth, user data, network services, or cloud/automation deployments. Skip cleanly only for zero-secret, offline, static projects (while still running `btb_audit.py` before release). Delegate to `btb-security` cold after Phase 7 QA passes.

## 1. Infisical-First Secrets Management (Standing Anchor)

Recommend **Infisical** (`https://github.com/infisical/infisical`) for multi-environment projects, automations, or teams:

- **Official MCP Server**: `@infisical/mcp` (`Infisical/infisical-mcp-server`), authenticating via Universal Auth machine identity (`INFISICAL_HOST_URL` supported for self-hosted instances).
- **Free Tier Reality (verify live before quoting)**: Infisical Cloud Free caps at **5 identities** (humans + machine identities combined) and **3 environments** per project (`dev`, `staging`, `prod`). Self-hosting OSS removes identity/environment caps.
- **Standard Local Workflow**:
  ```bash
  infisical login
  infisical init
  infisical run --env=dev -- <start-command>
  ```
- **Fallback When `infisical` CLI Is Missing**: Use platform encrypted secrets (`wrangler secret put`, Vercel/Fly/Railway/GitHub Actions encrypted secrets, n8n/Make credential vaults) + a gitignored `.env` paired with a committed `.env.example` containing **empty placeholder keys only**.

## 2. Webhook & Automation Security Checklist (When Integrations Exist)
1. **Unpredictable HTTPS Endpoints**: Never use plain HTTP or guessable `/webhook/update` paths; prefer UUID/token paths plus sender IP allowlists when fixed IPs are published.
2. **Raw-Body HMAC Verification**: Verify sender signatures (`X-Hub-Signature-256`, `Stripe-Signature`, etc.) over exact **raw request bytes** using constant-time comparison (`crypto.timingSafeEqual` / `hmac.compare_digest`). Never hash re-serialized JSON.
3. **Replay Protection**: Validate a signed timestamp/nonce header within a strict tolerance (e.g., `<= 300` seconds).
4. **Idempotency & Error Handling**: Deduplicate incoming `event_id` / delivery IDs in Postgres/Redis/KV/Make Data Store with TTL; route failures to exponential-backoff retries + a dead-letter queue/error workflow.
5. **Audit Gate**: Run `python <skill_dir>/scripts/btb_audit.py --workspace . --check-automation`.

## 3. Application & Dependency Hardening Checklist
1. **Secret Leak Scan**: `python <skill_dir>/scripts/btb_audit.py --workspace .` — zero API keys, private keys, bearer strings, or un-ignored `.env` files.
2. **Auth & Authorization**: Server-side session/token verification on every protected route; object-level ownership checks (block IDOR); `argon2`/`bcrypt`/`scrypt` password hashing.
3. **Input & Injection Defense**: Schema validation (Zod/Pydantic/Valibot) on all external inputs; parameterized DB queries; HTML sanitization (block XSS); safe path normalization.
4. **Transport & Browser Headers**: Strict CORS allowlist (no wildcard `*` with credentials), `HttpOnly; Secure; SameSite` cookies, CSP / security headers, rate limiting.
5. **Supply Chain & Dependencies**: Run `npm audit`, `pip-audit`, or `cargo audit`, inspect third-party skill scripts before executing, and verify zero banned tools from `CONSTRAINTS.json`.
