# Sector Brain: Software Engineering & Backend APIs (`soft-eng-api`)

Activate for backend services, full-stack applications, SDKs, CLIs, data pipelines, and system architecture.

## 1. Modular, Employee-Customizable Architecture
- **Contract-First Boundaries**: Define explicit request/response, event, and DB schemas (`Zod`, `Pydantic`, `OpenAPI`, JSON Schema, or typed dataclasses) at every boundary before writing handlers.
- **Dependency Inversion & Config Isolation**: Isolate external providers (DB, auth, email, LLM, payment, queue) behind thin adapter interfaces driven by environment/config files—never scatter vendor SDK calls or magic URLs inside business logic.
- **Keep Functions Single-Purpose**: Shallow nesting, early returns, explicit error types, and zero duplicated logic across endpoints or modules.

## 2. Engineering & Testing Discipline
1. **Time-Boxed Spikes First**: Prove risky unknowns (streaming APIs, OAuth callbacks, DB drivers) in isolated throwaway spikes and log verified patterns in `05_architecture/SKILL_NOTES.md`.
2. **TDD / High-Signal Tests**:
   - Cover happy paths, invalid/empty payloads (`400`/`422`), auth/ownership denials (`401`/`403` IDOR checks), external timeout/retry paths, and DB round-trips/migrations.
   - Deterministic tests: avoid flaky real-network dependencies in unit suites; run real integration/smoke checks separately and record `[OBS]`.
3. **Structured Observability**: Emit structured logs (correlation/request ID, latency, error code—with **zero** PII or secret tokens) and explicit health/readiness endpoints (`/healthz`).
4. **Cold Verification Gate**: Run full unit tests, typecheck, linter, and production build **after the final edit** before claiming completion.
