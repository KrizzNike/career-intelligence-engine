---
spec: security
status: draft
owns_req_ids: [REQ-SEC-*]
depends_on: [architecture, llm_gateway, database]
updated: 2026-08-02
---

# Security — Career Intelligence Engine

> Complete security architecture: JWT, OAuth, RBAC, encryption, secrets
> management, prompt-injection protection, SQL-injection protection, XSS, CSRF,
> audit logging, compliance (GDPR, DPDP), PII handling.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state (verified)

- **PII handling `[implemented]`** — `src/preprocessing/scrub_pii.py` (faker
  replacement on ingest); synthetic-first data strategy (no real PII stored).
- **Secrets `[partial]`** — `.env` gitignored + `.env.example` template; no
  secrets manager (v2).
- **`[deferred]`** — JWT/OAuth/RBAC (single-user v1), SQLi/XSS/CSRF hardening
  (no web surface yet — app is W12), audit logging beyond DB conventions,
  GDPR/DPDP artifacts.
- No web/API attack surface in v1 → injection protection becomes critical once
  the app + LLM gateway land (W9–12).

## Domain coverage (to be authored one-by-one)

- Identity & access: JWT, OAuth, RBAC (v2 surface, designed now).
- Data protection: encryption at rest/in transit, secrets management.
- Application security: SQLi/XSS/CSRF patterns against the actual DB/app.
- **LLM security: prompt injection, prompt exfiltration, jailbreak, output
  moderation, grounding verification** — the highest-risk frontier for this
  product (see [`llm_gateway.md`](./llm_gateway.md)).
- Compliance: GDPR + DPDP (India) requirements mapped to features.

## Authoring

Depends on [architecture](./architecture.md) + [llm_gateway](./llm_gateway.md)
+ [database](./database.md). Cross-refs to: [rag](./rag.md), [agents](./agents.md),
[mlops](./mlops.md). Run the Consistency Contract before writing.
