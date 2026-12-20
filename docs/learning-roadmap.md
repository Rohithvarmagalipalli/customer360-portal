# Customer360 Portal — Learning Roadmap

Learn each group just before building that part of the project. Do not try to learn everything first.

## Stage 1 — Foundations

- [ ] Git and GitHub: branches, commits, pull requests, README
- [ ] HTTP, REST APIs, JSON, status codes and API testing with Postman
- [ ] SQL: joins, grouping, CTEs, window functions, indexes and transactions
- [ ] Python for backend and data work: functions, classes, virtual environments, packages and error handling
- [ ] JavaScript and TypeScript basics
- [ ] HTML, CSS and responsive design basics
- [ ] Docker and Docker Compose
- [ ] Environment variables and secrets management

**Checkpoint:** Run a frontend, backend and PostgreSQL database locally with Docker Compose.

## Stage 2 — Portal frontend

- [ ] React components, props, state and hooks
- [ ] Next.js routing, layouts, server/client components and forms
- [ ] Form validation and error messages
- [ ] Calling backend APIs and handling loading/error states
- [ ] Protected routes and session handling
- [ ] Tables, dashboards, filters and charts
- [ ] Accessibility and mobile responsiveness

**Checkpoint:** Registration, login, OTP, dashboard and profile screens work against the backend.

## Stage 3 — Backend and database

- [ ] FastAPI routing, request/response models and Pydantic validation
- [ ] PostgreSQL schema design, primary/foreign keys and normalization
- [ ] SQLAlchemy or another ORM, plus Alembic migrations
- [ ] Database indexes, constraints, transactions and connection pooling
- [ ] Background jobs and queues
- [ ] Structured logging and API error handling
- [ ] File/document upload basics, if included later

**Checkpoint:** Customer, user, session, OTP, change-request and audit tables are implemented through migrations.

## Stage 4 — Authentication, authorization and security

- [ ] Password hashing with Argon2id or bcrypt
- [ ] Email OTP generation, hashing, expiry, attempts and resend rules
- [ ] Secure cookies, sessions, JWTs and refresh-token rotation
- [ ] Role-based access control: customer, customer admin, support and system admin
- [ ] Record-level authorization so customers see only their own data
- [ ] Step-up authentication for sensitive changes
- [ ] Admin approval workflows and audit logs
- [ ] Rate limiting, account lockout and abuse prevention
- [ ] OWASP basics: SQL injection, XSS, CSRF, broken access control and sensitive-data exposure
- [ ] Encryption in transit/at rest, masking, tokenization and PII handling
- [ ] Email delivery with Amazon SES, SendGrid or Resend

**Checkpoint:** A customer can register, verify email, log in with OTP every time, update normal data directly, and request sensitive changes that require OTP plus approval.

## Stage 5 — Salesforce

- [ ] Salesforce Developer Org setup
- [ ] Standard objects: Account, Contact, Opportunity, Case and Task
- [ ] Custom fields, relationships, validation rules and external IDs
- [ ] SOQL queries
- [ ] Salesforce REST API and Bulk API 2.0
- [ ] OAuth and Connected App setup
- [ ] Create, update and upsert operations
- [ ] API limits, pagination, retries and error handling
- [ ] Salesforce data model and record ownership/sharing basics
- [ ] Later: Change Data Capture, Platform Events and Pub/Sub API

**Checkpoint:** Registration creates or links Salesforce Account/Contact records without duplicates, and approved profile changes sync to Salesforce.

## Stage 6 — Integration patterns

- [ ] Webhooks and event-driven design
- [ ] Transactional outbox pattern
- [ ] Idempotency keys
- [ ] Retry with exponential backoff
- [ ] Dead-letter queues and manual-review queues
- [ ] Synchronization logs and reconciliation
- [ ] Conflict resolution and field-ownership rules
- [ ] API versioning and schema evolution

**Checkpoint:** A failed Salesforce sync retries safely, is visible to admins, and never creates duplicate records.

## Stage 7 — Data engineering and ETL/ELT

- [ ] ETL versus ELT
- [ ] Batch processing and incremental loading
- [ ] Watermarks using modified timestamps
- [ ] Change data capture concepts
- [ ] Medallion architecture: bronze, silver and gold layers
- [ ] Raw JSON storage and schema versioning
- [ ] Data cleaning and standardization
- [ ] Deduplication and entity/identity resolution
- [ ] Dimensional modeling: facts, dimensions and slowly changing dimensions
- [ ] Customer-360 modeling
- [ ] Backfills, reprocessing and idempotent pipeline runs
- [ ] Data lineage, metadata and data dictionaries

**Checkpoint:** Salesforce and portal data flow into bronze, cleaned silver tables and gold customer-360 models.

## Stage 8 — dbt and data quality

- [ ] dbt projects, sources, models and materializations
- [ ] dbt tests: unique, not-null, relationships and accepted values
- [ ] Custom data tests
- [ ] dbt snapshots for historical changes
- [ ] Macros, documentation and lineage
- [ ] Data profiling
- [ ] Great Expectations or similar validation framework
- [ ] Quarantine tables for invalid records
- [ ] Completeness, validity, uniqueness, consistency and freshness metrics
- [ ] Source-to-target reconciliation

**Checkpoint:** Bad records are quarantined with reasons, quality scores are calculated, and the portal shows data freshness.

## Stage 9 — Orchestration and warehouse

- [ ] Dagster or Apache Airflow
- [ ] DAGs/assets, schedules, dependencies, retries and sensors
- [ ] Pipeline run metadata and failure alerts
- [ ] PostgreSQL warehouse design for the MVP
- [ ] Later: Snowflake or BigQuery, partitioning/clustering and cost control
- [ ] Semantic layer and approved metric definitions
- [ ] Reverse ETL concepts

**Checkpoint:** The pipeline runs on schedule, records each run, alerts on failure and preserves the last good gold dataset.

## Stage 10 — Grounded virtual agent

- [ ] LLM API basics and structured outputs
- [ ] Prompt design for grounded answers
- [ ] Tool/function calling
- [ ] Embeddings and vector search with pgvector
- [ ] Chunking documents and case notes
- [ ] Retrieval-augmented generation, or RAG
- [ ] Hybrid search: structured SQL plus vector retrieval
- [ ] Permission-filtered retrieval by customer/account
- [ ] Citations, freshness timestamps and insufficient-data responses
- [ ] PII redaction and prompt-injection defenses
- [ ] Safe read-only SQL generation and validation
- [ ] Agent evaluation datasets and answer-quality scoring
- [ ] Conversation/tool-call audit logs and observability

**Checkpoint:** The agent answers only from the logged-in customer's cleaned data, cites record IDs, and refuses to guess when evidence is missing.

## Stage 11 — Testing

- [ ] Python unit tests with pytest
- [ ] API integration tests
- [ ] Frontend component tests
- [ ] End-to-end tests with Playwright
- [ ] Authentication and authorization tests
- [ ] Salesforce sync and retry tests
- [ ] dbt and data-quality tests
- [ ] Pipeline idempotency and reconciliation tests
- [ ] Agent grounding and cross-customer access tests

**Checkpoint:** Critical flows are covered: registration, OTP login, sensitive approval, Salesforce sync, ETL run and agent answer.

## Stage 12 — DevOps and deployment

- [ ] Docker images and multi-service local environments
- [ ] GitHub Actions CI/CD
- [ ] Cloud deployment basics
- [ ] Managed PostgreSQL and backups/restore
- [ ] HTTPS, domains and DNS
- [ ] Secrets management
- [ ] Logging, metrics, tracing and alerts
- [ ] Database migration deployment
- [ ] Cost monitoring

**Checkpoint:** The project can be deployed from GitHub, monitored, backed up and restored.

## Stage 13 — Documentation and portfolio presentation

- [ ] Architecture diagrams
- [ ] Data dictionary and field-ownership matrix
- [ ] API documentation
- [ ] Security and authorization design
- [ ] Pipeline runbook and failure handling
- [ ] Demo data with intentionally messy records
- [ ] README with setup instructions and screenshots
- [ ] Short demo video/script

**Checkpoint:** Another engineer can run the project and understand the design from the repository.

## Learn later, not required for MVP

- Salesforce streaming with Change Data Capture/Pub/Sub API
- Snowflake or BigQuery advanced optimization
- Kafka or another streaming platform
- Kubernetes
- Passkeys or authenticator-app MFA
- Predictive account-health or SLA models
- Advanced entity-resolution/machine-learning matching
- Multi-region deployment

## Recommended learning order

1. SQL + PostgreSQL
2. FastAPI + authentication/OTP
3. React/Next.js portal screens
4. Salesforce objects, SOQL and APIs
5. Integration patterns: outbox, idempotency and retries
6. ETL concepts + dbt
7. Dagster/Airflow + data quality
8. RAG, pgvector and grounded agent tools
9. Testing, Docker, CI/CD and deployment
10. Documentation and demo
