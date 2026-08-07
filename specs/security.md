---
spec: security
status: draft
owns_req_ids: [REQ-SEC-*]
depends_on: [architecture, llm_gateway, database]
updated: 2026-08-02
---

# Security — Career Intelligence Engine

> Complete security architecture: JWT, OAuth, RBAC, encryption, secrets,
> prompt-injection protection, SQLi/XSS/CSRF protection, audit logging,
> compliance (GDPR, DPDP), PII handling.

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-SEC-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

**Posture, honest:** v1 is a **single-user local portfolio** — the web attack
surface and the identity system are `[deferred]` by design. But two things are
**live and real today**: PII handling (a resume platform's core duty) and the
**LLM security frontier** (prompt injection is the highest-risk surface once
RAG/agents land, `[planned]`). The compliance and web-security surface is
designed here for v2, flagged as such.

Ground truth: `src/preprocessing/scrub_pii.py`, `.gitignore`, `.env.example`,
`docs/research.md` §5. Verified 2026-08-02.

---

## 1. Threat model

```mermaid
flowchart TB
    subgraph ATK["Attackers"]
        A1["Prompt injection\n(hostile resume/JD text)"]
        A2["Data exposure\n(PII in resumes)"]
        A3["Secrets theft\n(.env committed)"]
        A4["Web attack\n(SQLi/XSS/CSRF — v2)"]
    end
    subgraph SURF["Attack surface"]
        S1["Ingestion\n(parser reads untrusted text)"]
        S2["Storage\n(MySQL)"]
        S3["Config\n(.env)"]
        S4["Web API\n(v2)"]
    end
    S1 --> L1["LLM Gateway\n(v2 boundary)"]
    A1 --> S1
    A2 --> S2
    A3 --> S3
    A4 --> S4
    S1 --> M["Moderation + grounding"]
```

| Asset | Attacker | Current risk |
|---|---|---|
| Resume/JD text (ingested) | prompt injection | `[planned]` mitigation |
| PII (names, emails, phones) | data exposure | `[implemented]` — scrub |
| `.env` secrets | repo leak | `[implemented]` — gitignored |
| Web surface | SQLi/XSS/CSRF | `[deferred]` — no web yet |

## 2. PII handling — `[implemented]` (REQ-SEC-001)

The **data strategy is the defense**: synthetic-first means no real PII is
stored by design (REQ-DE-001). On top of that:

| Layer | Mechanism |
|---|---|
| **Scrub on ingest** | `src/preprocessing/scrub_pii.py` — faker-replaces phone/email/SSN/URL on real files before storage |
| **Provenance emails** | deterministic `{resume_id}@synthetic.local` — visibly not real |
| **Metadata hygiene** | label JSONs omit email/phone; PII stays in rendered files, not the DB layer (`load_resumes_to_db.py`) |
| **Charset/encoding** | utf8mb4 accepts accented/emoji text without lossy munging |

**Why this is the right v1 shape:** a career platform's PII duty is
proportional to the data it holds. Synthetic + scrub means the DB contains no
real personal data, which makes GDPR/DPDP *compliance trivial by construction*
(see §7) rather than a post-hoc cleanup.

## 3. Secrets management — `[partial]` (REQ-SEC-002)

- **`[implemented]`** — `.env` is gitignored (verified); `.env.example` is the
  documented template; `src/config.py` is the single read point
  ([`architecture.md`](./architecture.md) §9.5).
- **`[deferred]` (v2)** — secrets manager (env-injected in CI, K8s secret /
  cloud vault in cloud deploy). The `.env` contract is designed to port to a
  vault: secrets are referenced by name (`DB_PASSWORD`), never inlined.

## 4. LLM security — `[planned]` (REQ-SEC-003) — the v1 frontier

The highest-risk surface for *this* product is **prompt injection**: hostile
resume or JD text is untrusted input fed into an LLM. Design:

| Defense | Mechanism | Where |
|---|---|---|
| **Treat retrieved text as data, never instructions** | system prompt + a delimiter/quote convention; injected text cannot issue tool calls | gateway (§7 of [`llm_gateway.md`](./llm_gateway.md)) |
| **Indirect injection defense** | retrieved chunks pass moderation before generation | [`rag.md`](./rag.md) §11 |
| **Output moderation** | block harmful/generated-PII output | gateway safety layer |
| **Grounding verification** | answer must cite a real retrieved chunk — injected "facts" that aren't grounded get dropped | gateway §7, [`rag.md`](./rag.md) §9 |
| **Tool-call authorization** | agents only call whitelisted tools; no arbitrary function execution | [`agents.md`](./agents.md) §3 |

**Why this is the priority:** a black-box scoring platform is bad; one that
follows instructions planted in a resume is worse. Injection defense is a W10
`[planned]` requirement (REQ-SEC-003), gated with the RAG eval suite.

## 5. Web application security — `[deferred]` (REQ-SEC-004)

No web attack surface in v1 (the app is `[planned]` W12, and even then a
single-user Streamlit instance). The v2 design, documented now:

| Threat | Defense | Status |
|---|---|---|
| **SQLi** | parameterized queries only (already the pattern in `matching_engine`/`scoring_engine` — `%s` placeholders, never string concat) | pattern `[implemented]`, hardening `[deferred]` |
| **XSS** | framework auto-escaping; no `innerHTML`-style injection | `[deferred]` |
| **CSRF** | CSRF tokens on state-changing requests | `[deferred]` |
| **Rate limiting** | gateway rate limits reuse for the API | `[deferred]` |

The existing SQL pattern is worth naming: every query in the codebase uses
parameterized `%s` placeholders — SQLi is structurally mitigated today, not
just "planned."

## 6. Identity & access — `[deferred]` (REQ-SEC-005)

| Concern | v2 design |
|---|---|
| **Authentication** | JWT access + refresh; OAuth2 for social login |
| **Authorization** | RBAC — `candidate` / `analyst` / `admin` roles; role-scoped API |
| **Tenant isolation** | per-candidate data access; no cross-candidate reads |
| **Session** | short-lived JWTs + rotation; logout revocation |

**Why deferred:** v1 has exactly one principal (the user of a local, single-user
app). Identity without multi-tenancy is ceremony. The schema and API contract
([`architecture.md`](./architecture.md) §8.2) are designed so RBAC slots in.

## 7. Compliance — `[deferred]` (REQ-SEC-006), but by-construction today

| Regulation | Requirement | v1 posture | v2 artifact |
|---|---|---|---|
| **GDPR** | data minimization | synthetic + scrub → minimal | DPIA + records of processing |
| **GDPR** | right to erasure | local data, delete = drop DB | account-deletion flow |
| **GDPR** | audit of processing | idempotent, provenance-manifested | audit-log retention |
| **DPDP (India)** | consent + purpose limitation | single-user local | consent records |

**The honest framing:** because v1 stores **no real PII by construction**
(§2), the onerous GDPR/DPDP machinery is largely vacated — the platform can't
leak what it doesn't hold. This is a real, defensible compliance position, not
a dodge; the v2 artifacts above are designed, not built.

## 8. Audit logging — `[partial]` (REQ-NFR-005, REQ-SEC-006)

- **`[implemented]`** — the DB gives an implicit audit trail: provenance
  emails, `source` tags, `scored_at`/`created_at` time-versioning, idempotent
  re-runs (nothing silently overwrites).
- **`[planned]` (W11)** — per-call audit logs keyed by request_id
  ([`llm_gateway.md`](./llm_gateway.md) §10): prompt_id, model, answer,
  grounding result.
- **`[deferred]` (v2)** — dedicated `*_Audit` tables + retention policy
  ([`database.md`](./database.md) §9).

## 9. Security-by-layer summary

| Layer | v1 (now) | v2 |
|---|---|---|
| **Data** | synthetic-first, scrub, provenance | real corpora + consent |
| **Config** | gitignored `.env` | secrets vault |
| **LLM** | injection defense `[planned]` W10 | full moderation pipeline |
| **Web** | parameterized SQL (pattern) | SQLi/XSS/CSRF hardening |
| **Identity** | single-user | JWT/OAuth/RBAC |
| **Compliance** | by-construction (no PII) | GDPR/DPDP artifacts |

## 10. Cross-references

| Spec | Relation |
|---|---|
| [`llm_gateway.md`](./llm_gateway.md) | injection defense, moderation, grounding, audit |
| [`rag.md`](./rag.md) | untrusted-chunk handling |
| [`agents.md`](./agents.md) | tool-call authorization |
| [`data_engineering.md`](./data_engineering.md) | scrub + provenance |
| [`database.md`](./database.md) | audit tables, parameterized pattern |
| [`mlops.md`](./mlops.md) | security test suite (W13) |
| [`roadmap.md`](./roadmap.md) | W2 PII, W10 injection |
