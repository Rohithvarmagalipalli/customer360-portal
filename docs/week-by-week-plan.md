# Customer360 Portal — Week-by-Week Study + Build Plan

Prepared for Rohith, Dec 19, 2026. Built from the blueprint and learning roadmap in this chat.

**Assumed pace:** about 6 hours/week alongside the job search (for example, 1 hour on 4 weekdays + 2 hours on a weekend). If a week has interviews, repeat that week — do not skip its checkpoint. You already have Python, Git/CI-CD, and cloud/networking, so this plan spends your time on the new parts: SQL/PostgreSQL, web auth, Salesforce APIs, dbt/ETL, and the grounded agent.

**Rule for every week:** learn only that week's topics, then build that week's slice. No week is "just videos."

---

## Week 1 — SQL + PostgreSQL, using your own portal tables
Learn: tables, primary/foreign keys, SELECT/WHERE, JOINs, GROUP BY, CTEs, indexes, transactions, constraints (unique, not-null, check).
Build: create `customers`, `portal_users`, `otp_challenges`, `sessions`, `profile_change_requests`, and `audit_logs` in local PostgreSQL (Docker). Insert sample customers, including a few intentionally messy rows (duplicate emails, missing phone, inconsistent country names) — you will clean these in Week 7.
Checkpoint: you can answer in SQL: "Which customers have duplicate emails?" and "Which sensitive-change requests are still pending?"

## Week 2 — Backend API + registration
Learn: HTTP/REST, JSON, FastAPI routing, Pydantic validation, password hashing (Argon2id/bcrypt), environment variables/secrets.
Build: `POST /register` and `GET /me`. Store only password hashes. Account starts as Pending Verification.
Checkpoint: registering via Postman creates a pending user; the same email cannot register twice.

## Week 3 — Email OTP on every login + sessions
Learn: OTP generation/hashing, expiry, attempt limits, resend cooldown, secure cookies/sessions, rate limiting, audit logging.
Build: email OTP for registration verification and for every login (password first, then 6-digit OTP, 5-minute expiry, max 5 attempts, 60-second resend wait). Use a dev email service (Resend/SendGrid/SES sandbox) or log the OTP locally while learning — never log it in a real deployment.
Checkpoint: full flow works end to end — register → verify → logout → login → OTP → dashboard data from `GET /me`. Wrong/expired OTPs are rejected and audited.

## Week 4 — Frontend portal (minimum screens)
Learn: React components/state/hooks, Next.js routing and forms, form validation, calling APIs, protected routes.
Build: Register, Login, OTP, Dashboard, and Profile screens wired to your Week 2–3 APIs. Keep styling plain; function first.
Checkpoint: a new customer can register and log in through the browser, and cannot open the dashboard without a session.

## Week 5 — Profile updates + sensitive-change authorization
Learn: role-based access control (customer, customer admin, support, system admin), record-level authorization, step-up verification, approval workflows.
Build: normal fields (display name, notification preferences) update directly; medium-risk fields (phone, address) need a fresh OTP; sensitive fields (login email, legal name, billing/tax) create a Pending Approval request an admin approves or rejects. Old verified value stays active until approval. Every change writes an audit log.
Checkpoint: Customer A cannot view or change Customer B's data (test this deliberately), and a sensitive change does nothing until approved.

## Week 6 — Salesforce sync
Learn: Salesforce Developer Org, Account/Contact/Opportunity/Case objects, external IDs, SOQL, REST API, OAuth/Connected App, upserts, idempotency, retries with backoff, transactional outbox.
Build: verified registration creates or links a Salesforce Account + Contact (store both Salesforce IDs); approved profile changes sync via background jobs with retries and sync logs. Seed Salesforce with messy Accounts/Cases/Opportunities for the ETL weeks.
Checkpoint: re-running a sync creates no duplicates, and a failed sync is visible and retryable.

## Week 7 — ETL: bronze → silver
Learn: ETL vs ELT, batch + incremental loads with watermarks, medallion architecture, data cleaning/standardization, deduplication, quarantine tables.
Build: extract Salesforce + portal data into bronze (raw, with batch ID and extraction time), then silver models that standardize email/phone/country, deduplicate, and quarantine invalid rows with reasons.
Checkpoint: before/after data-quality numbers exist (e.g., duplicate rate, missing-phone rate) and bad rows sit in quarantine, not silently dropped.

## Week 8 — dbt + gold models + data quality
Learn: dbt sources/models/tests/snapshots, Great Expectations basics, completeness/validity/uniqueness/freshness metrics, source-to-target reconciliation, Dagster or Airflow scheduling.
Build: gold models `customer_360`, `pipeline_health`, `support_sla`, `data_quality_daily`; schedule the pipeline; add a simple data-quality page to the portal showing scores and freshness.
Checkpoint: pipeline runs on schedule, tests fail loudly on bad data, and the portal shows when data was last refreshed.

## Week 9 — Grounded virtual agent
Learn: LLM tool calling, embeddings + pgvector, RAG, hybrid SQL + vector search, permission-filtered retrieval, citations, PII redaction, prompt-injection defense, agent evaluation.
Build: agent chat that answers only from the logged-in customer's cleaned data, cites Salesforce record IDs, shows data freshness, and says it does not have enough data instead of guessing. Read-only; it can never approve sensitive changes. Pending sensitive values, passwords, and OTPs never enter its data.
Checkpoint: ask about another customer's account — the agent must refuse/return nothing; ask an unanswerable question — it must say so.

## Week 10 — Testing, deployment, demo
Learn: pytest, API integration tests, Playwright end-to-end tests, Docker Compose, GitHub Actions CI/CD, backups, HTTPS/secrets in deployment.
Build: tests for registration, OTP login, sensitive approval, Salesforce sync idempotency, ETL run, and agent grounding; deploy; write the README with architecture diagram, data dictionary, screenshots, and a 3-minute demo script using the messy-data before/after story.
Checkpoint: another engineer can clone, run, and understand the project from the README.

---

## Deliberately later (not MVP)
Snowflake/BigQuery, Kafka/streaming, Kubernetes, Salesforce Change Data Capture/Pub/Sub, passkeys, predictive health/SLA models, reverse ETL (first post-MVP feature: push account-health and data-quality scores back into Salesforce).

## If time gets tight
Cut in this order, never the security core: (1) Week 4 styling/charts, (2) Week 8 Great Expectations (dbt tests alone are enough), (3) Week 9 vector search (structured SQL tools alone still make a grounded agent). Do not cut OTP rules, record-level authorization, audit logs, or sync idempotency — those are what make this project credible.
