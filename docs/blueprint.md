# Salesforce Customer Portal with Grounded Virtual Agent
## End-to-End Blueprint: Login to ETL Transformation

**Prepared for:** Rohith Varma Galipalli  
**Date:** December 19, 2026  
**Working project name:** Customer360 Portal

## 1. Product idea

Build a customer portal where a customer can:

1. Create an account and verify their email with an OTP.
2. Log in with email and password, followed by an email OTP on every login.
3. View and update their profile and company information.
4. Request sensitive-data changes through an authorized approval workflow.
5. View their Salesforce account, contacts, opportunities and support cases.
6. Ask a virtual agent questions grounded only in their own cleaned and approved data.
7. See data-quality status, pending changes and audit history.

Behind the portal, build a complete data-engineering pipeline that extracts data from the portal and Salesforce, cleans and validates it, models it into customer-360 datasets, and supplies trusted data to dashboards and the virtual agent.

### Recommended assumption

Use **email + password + email OTP on every login**. This is stronger than OTP-only login because the portal contains sensitive customer data. The design can be changed to passwordless email OTP if preferred.

---

## 2. High-level architecture

```text
                         ┌────────────────────────────┐
                         │        Customer            │
                         └─────────────┬──────────────┘
                                       │
                              HTTPS / Web Portal
                                       │
                         ┌─────────────▼──────────────┐
                         │       Portal Frontend      │
                         │ Register | Login | Profile │
                         │ Dashboard | Agent Chat     │
                         └─────────────┬──────────────┘
                                       │ REST API
                         ┌─────────────▼──────────────┐
                         │        Backend API         │
                         │ Auth | OTP | Authorization │
                         │ Profile | Change Requests  │
                         │ Salesforce Sync | Agent    │
                         └──────┬──────────┬──────────┘
                                │          │
                 ┌──────────────▼───┐  ┌───▼────────────────┐
                 │ Portal PostgreSQL│  │     Salesforce     │
                 │ Users, sessions  │  │ Account, Contact   │
                 │ OTP, audit logs  │  │ Opportunity, Case  │
                 │ Change requests  │  └─────────┬──────────┘
                 └──────────────┬───┘            │
                                │ Events / CDC / API extracts
                         ┌──────▼─────────────────────▼──────┐
                         │          ETL / ELT Pipeline        │
                         │ Extract → Bronze → Silver → Gold   │
                         │ dbt + Python + Dagster/Airflow     │
                         └──────────────┬─────────────────────┘
                                        │
                         ┌──────────────▼─────────────────────┐
                         │      Warehouse / Analytics DB      │
                         │ Customer 360 | Pipeline | Support  │
                         │ Data Quality | Agent Documents     │
                         └──────────────┬─────────────────────┘
                                        │
                         ┌──────────────▼─────────────────────┐
                         │       Grounded Virtual Agent       │
                         │ Record search | Read-only SQL      │
                         │ Document retrieval | Citations     │
                         └────────────────────────────────────┘
```

### Data ownership

| System | Responsibility |
|---|---|
| Portal PostgreSQL | Login identity, password hash, OTP challenges, sessions, roles, profile-change requests and audit logs |
| Salesforce | Business customer record: Account, Contact, Opportunity, Case and Task |
| Warehouse | Cleaned historical and analytical data, customer-360 models, data-quality results and agent-ready datasets |
| Vector store | Embeddings for approved case notes, knowledge articles and account summaries |
| Object storage, optional | Raw extracts, uploaded documents and pipeline artifacts |

The warehouse must never be used as the direct transactional database for login or profile updates. It receives approved data through the pipeline.

---

## 3. User roles and authorization

### Roles

1. **Customer User**
   - View own profile.
   - Update normal profile fields.
   - Request sensitive changes.
   - View own company data if permitted.
   - Use the virtual agent within their account boundary.

2. **Customer Admin**
   - Everything a Customer User can do.
   - Manage users belonging to the same company.
   - Update company-level information.
   - Approve or reject internal company-user requests, if enabled.

3. **Support Agent**
   - View assigned customer records with sensitive fields masked.
   - Review change requests.
   - Add review notes.
   - Cannot view passwords or OTPs.

4. **System Admin**
   - Manage roles and configuration.
   - Approve high-risk sensitive changes.
   - View audit and pipeline status.
   - Cannot retrieve plain-text passwords or OTP values because they are never stored that way.

### Authorization rules

- Every API request checks both authentication and permission.
- A customer can access only records linked to their `customer_id` or `account_id`.
- The virtual agent receives the account boundary from the authenticated session, never from the user's prompt.
- Sensitive changes require step-up OTP verification and, for high-risk fields, admin approval.
- Every sensitive action creates an audit event.

---

## 4. Registration flow

```text
Customer opens registration page
        ↓
Enters name, email, phone, company, address and password
        ↓
Backend validates format and checks duplicate email
        ↓
Account created in PENDING_VERIFICATION status
        ↓
OTP sent to email
        ↓
Customer enters OTP
        ↓
Email marked verified and account becomes ACTIVE
        ↓
Salesforce Account/Contact created or linked
        ↓
Welcome email sent
        ↓
Customer redirected to login or dashboard
```

### Registration rules

- Email must be unique for portal login.
- Password is hashed with Argon2id or bcrypt.
- OTP expires in 5 minutes.
- OTP can be attempted at most 5 times.
- Resend is allowed after 60 seconds.
- OTP is stored only as a hash.
- Registration does not reveal whether an email already exists in a way that helps account enumeration.
- Terms, privacy consent and consent timestamp are stored.
- Salesforce creation is idempotent: retrying must not create duplicate Accounts or Contacts.
- Use a Salesforce external ID such as `Portal_Customer_Id__c` to link records safely.

### Salesforce linking logic

When a customer registers:

1. Search Salesforce by verified email and company domain.
2. If a matching Contact exists, link the portal user to that Contact and Account after validation.
3. If no match exists, create a new Account and Contact.
4. Store `salesforce_account_id` and `salesforce_contact_id` in the portal database.
5. If matching is uncertain, place the account in a manual-review queue instead of guessing.

---

## 5. Login and OTP flow

```text
Customer enters email and password
        ↓
Backend verifies password hash
        ↓
Backend creates an OTP challenge
        ↓
6-digit OTP sent to registered email
        ↓
Customer enters OTP
        ↓
Backend verifies OTP hash, expiry and attempts
        ↓
Session created
        ↓
Dashboard opens
```

### OTP controls

- 6-digit numeric OTP.
- 5-minute expiry.
- Maximum 5 verification attempts.
- 60-second resend cooldown.
- Rate limits by account, email and IP address.
- OTP challenge is single-use.
- A new OTP invalidates the previous unused OTP for the same purpose.
- OTP purpose is stored separately: registration, login, email change, phone change or sensitive update.
- OTP values are never written to application logs.
- Failed-login and OTP events are audited.

### Session controls

- Short-lived access token or secure server-side session.
- Refresh-token rotation if JWTs are used.
- Secure, HttpOnly, SameSite cookies for browser sessions.
- Idle timeout and absolute session timeout.
- Logout revokes the session.
- Password or email change revokes other active sessions.
- New-device login sends an email notification.

---

## 6. Profile update design

### Normal fields: direct update

Examples:

- Display name
- Profile photo
- Preferred language
- Time zone
- Notification preferences
- Communication preferences

Flow:

```text
Customer edits field → validation → save → audit event → sync event → Salesforce/warehouse update
```

### Medium-risk fields: step-up OTP

Examples:

- Phone number
- Mailing address
- Job title
- Company website

Flow:

```text
Customer edits field → OTP sent to registered email → OTP verified → save → audit → sync
```

### High-risk sensitive fields: OTP plus authorization

Examples:

- Login email
- Legal name
- Billing information
- Tax identification information
- Bank/payment details
- Company-admin ownership
- Account deletion or deactivation

Flow:

```text
Customer submits change request
        ↓
OTP verification using current registered email
        ↓
New email/phone verification when applicable
        ↓
Change request created as PENDING_APPROVAL
        ↓
Admin reviews masked old/new values and supporting details
        ↓
Approve or reject with reason
        ↓
If approved, change becomes effective
        ↓
Confirmation sent to old and new contact points
        ↓
Salesforce and warehouse synchronized
        ↓
Audit history updated
```

Important: pending sensitive values must not replace verified values in Salesforce, the warehouse or the virtual agent until approved.

### Change-request statuses

- `DRAFT`
- `OTP_PENDING`
- `PENDING_APPROVAL`
- `APPROVED`
- `REJECTED`
- `CANCELLED`
- `EXPIRED`
- `APPLIED`
- `SYNC_FAILED`

---

## 7. Portal database model

### Core tables

#### `customers`
- `customer_id` UUID primary key
- `salesforce_account_id`
- `company_name`
- `legal_name`
- `industry`
- `website_domain`
- `status`
- `created_at`, `updated_at`

#### `portal_users`
- `user_id` UUID primary key
- `customer_id` foreign key
- `salesforce_contact_id`
- `first_name`, `last_name`, `display_name`
- `email`
- `email_verified_at`
- `phone`
- `password_hash`
- `role`
- `status`
- `last_login_at`
- `created_at`, `updated_at`

#### `otp_challenges`
- `otp_id` UUID primary key
- `user_id`
- `purpose`
- `otp_hash`
- `expires_at`
- `attempt_count`
- `max_attempts`
- `used_at`
- `created_at`
- `request_ip_hash` or protected IP metadata

#### `sessions`
- `session_id`
- `user_id`
- `refresh_token_hash`
- `device_summary`
- `created_at`
- `expires_at`
- `revoked_at`

#### `profile_change_requests`
- `change_request_id`
- `user_id`
- `customer_id`
- `field_name`
- `old_value_encrypted_or_masked`
- `new_value_encrypted`
- `risk_level`
- `status`
- `otp_verified_at`
- `reviewed_by`
- `reviewed_at`
- `review_reason`
- `applied_at`
- `created_at`, `updated_at`

#### `audit_logs`
- `audit_id`
- `actor_user_id`
- `customer_id`
- `action`
- `entity_type`, `entity_id`
- `old_value_masked`
- `new_value_masked`
- `result`
- `created_at`

#### `outbox_events`
- `event_id`
- `aggregate_type`, `aggregate_id`
- `event_type`
- `payload_json`
- `status`
- `retry_count`
- `created_at`, `processed_at`

The transactional outbox pattern ensures a profile update and its synchronization event are saved together. A background worker then sends the event to Salesforce and the ETL pipeline reliably.

#### `salesforce_sync_logs`
- `sync_id`
- `entity_type`, `entity_id`
- `salesforce_record_id`
- `operation`
- `status`
- `error_code`, `error_message`
- `attempt_count`
- `created_at`, `completed_at`

---

## 8. Salesforce design

### Standard objects

- **Account:** customer company.
- **Contact:** portal user or company contact.
- **Opportunity:** sales pipeline.
- **Case:** support requests.
- **Task:** follow-ups and activities.
- **Note / ContentNote:** approved notes where appropriate.

### Suggested custom fields

On Account:

- `Portal_Customer_Id__c` external ID
- `Portal_Status__c`
- `Data_Quality_Score__c`
- `Account_Health_Score__c`
- `Last_Portal_Sync__c`

On Contact:

- `Portal_User_Id__c` external ID
- `Portal_Role__c`
- `Email_Verified__c`
- `Last_Portal_Login__c`

### Synchronization direction

| Data | Primary direction |
|---|---|
| Portal login identity and roles | Portal → Salesforce summary fields |
| Customer profile approved changes | Portal → Salesforce |
| Opportunities and Cases | Salesforce → Portal/Warehouse |
| Account health and data-quality scores | Warehouse → Salesforce through reverse ETL |
| Pending sensitive changes | Portal only until approved |

### Conflict handling

- Define a field-owner matrix so the same field is not edited independently in two systems without rules.
- Store source system, source record ID, source updated timestamp and sync version.
- Use idempotency keys for create/update operations.
- Retry temporary API failures with exponential backoff.
- Send permanent failures to a dead-letter/review queue.
- Reconcile record counts and checksums daily.

---

## 9. ETL / ELT pipeline

### Sources

1. Portal PostgreSQL events and tables.
2. Salesforce Account, Contact, Opportunity, Case and Task.
3. Optional CSV uploads or external enrichment data.
4. Knowledge-base documents for agent grounding.

### Extraction

- Initial load: Salesforce Bulk API 2.0 or REST API.
- Incremental load: records where `LastModifiedDate` is greater than the saved watermark.
- Portal changes: outbox events or change-data-capture style incremental extraction.
- Store extraction watermark, batch ID, source object, record count and completion status.
- Make every load idempotent through upserts keyed by source record ID.

### Bronze layer: raw data

Purpose: preserve source data exactly as received.

Example tables:

- `bronze.salesforce_account_raw`
- `bronze.salesforce_contact_raw`
- `bronze.salesforce_opportunity_raw`
- `bronze.salesforce_case_raw`
- `bronze.portal_user_events_raw`

Each record includes:

- Raw JSON payload
- Source system
- Source record ID
- Batch ID
- Extracted timestamp
- Source modified timestamp
- Schema version

### Silver layer: cleaned and conformed data

Transformations include:

- Trim whitespace and normalize capitalization.
- Lowercase and validate email addresses.
- Standardize phone numbers to E.164 format where possible.
- Standardize country, state and industry values.
- Parse and validate dates.
- Convert currency and numeric fields to correct types.
- Remove exact duplicates.
- Identify likely duplicate Accounts and Contacts.
- Resolve customer identity across portal and Salesforce IDs.
- Standardize Opportunity stages and Case statuses/priorities.
- Replace invalid values with null and record the reason.
- Apply slowly changing dimension logic for important historical fields.
- Mask or tokenize sensitive fields for analytics use.

Example silver tables:

- `silver.customers`
- `silver.contacts`
- `silver.opportunities`
- `silver.support_cases`
- `silver.profile_changes`
- `silver.identity_links`
- `silver.quarantined_records`

### Gold layer: business-ready models

Example models:

- `gold.customer_360`
  - Company profile
  - Primary contacts
  - Open opportunities and total pipeline
  - Open/high-priority cases
  - Last activity date
  - Account health score
  - Data-quality score

- `gold.pipeline_health`
  - Opportunity stage, amount, close date, age and risk flags

- `gold.support_sla`
  - Case age, priority, response time, resolution time and SLA status

- `gold.data_quality_daily`
  - Completeness, validity, uniqueness, consistency and freshness scores

- `gold.agent_customer_context`
  - Approved, permission-filtered fields the agent may use

- `gold.agent_documents`
  - Cleaned case summaries and knowledge chunks prepared for embeddings

### Data-quality checks

- Required fields are present.
- Email and phone formats are valid.
- Salesforce IDs are unique.
- Every Contact links to a valid Account or is quarantined.
- Opportunity amount is not negative.
- Close date logic is valid for the stage.
- Case priority and status use approved values.
- No duplicate portal email exists.
- Freshness: data is no older than the defined SLA.
- Reconciliation: source count equals bronze count for the batch.

Failed records go to quarantine with rule name, field, value category and failure reason. They are not silently deleted.

### Orchestration

Use Dagster or Airflow to schedule:

```text
Extract portal events
Extract Salesforce changes
        ↓
Load bronze
        ↓
Run dbt silver models
        ↓
Run data-quality tests
        ↓
Build gold models
        ↓
Refresh agent documents/embeddings
        ↓
Publish data-quality and freshness status
```

Each run records start time, end time, records read/written, failures, retries and data freshness.

---

## 10. Grounded virtual agent

### Agent data sources

The agent may use:

1. Gold customer-360 tables.
2. Approved Salesforce record summaries.
3. Cleaned support-case history.
4. Knowledge-base articles.
5. Metric definitions and business glossary.
6. Data-quality and pending-change status visible to that customer.

The agent must not use:

- Passwords or OTPs.
- Unapproved sensitive-change values.
- Another customer's data.
- Raw unvalidated records when a cleaned model exists.
- Sensitive fields that are not required for the answer.

### Agent tools

- `get_customer_profile`
- `search_customer_records`
- `get_open_cases`
- `get_pipeline_summary`
- `search_knowledge_base`
- `run_readonly_analytics_query`
- `get_data_quality_status`
- `create_support_case_draft` later, with customer confirmation

### Grounding rules

- Retrieve evidence before answering.
- Filter every retrieval by authenticated `customer_id`/`account_id`.
- Cite Salesforce or portal record IDs in the answer.
- Use approved metric definitions for calculations.
- State the data freshness timestamp when relevant.
- Say when evidence is missing instead of guessing.
- Never allow prompt text to override account permissions.
- Log tool calls and cited record IDs for audit and evaluation.
- Initially make the agent read-only. Actions such as creating a case or change request require explicit customer confirmation.

### Example interaction

Customer: “Why is our account health score low?”

Agent retrieves customer-360, open cases, stale opportunities and data-quality issues, then answers:

> Your score is 62/100 as of 10:30 AM CT. The main reasons are two high-priority cases open for more than five days, one opportunity with a past close date, and missing industry and phone information. Sources: Case 00001024, Case 00001031, Opportunity 006... and the latest data-quality run.

---

## 11. Portal screens

### Customer screens

1. Registration
2. Email OTP verification
3. Login
4. Login OTP
5. Dashboard
6. My Profile
7. Company Profile
8. Sensitive Change Request
9. Pending Requests
10. Support Cases
11. Opportunities / Pipeline
12. Data Quality
13. Virtual Agent Chat
14. Audit / Activity History
15. Session and Security Settings

### Admin screens

1. Customer search
2. Sensitive-change approval queue
3. Salesforce sync failures
4. Duplicate-record review
5. Data-quality dashboard
6. Pipeline run history
7. Audit-log search
8. Role management

---

## 12. API blueprint

### Authentication

- `POST /auth/register`
- `POST /auth/register/verify-otp`
- `POST /auth/login`
- `POST /auth/login/verify-otp`
- `POST /auth/otp/resend`
- `POST /auth/logout`
- `POST /auth/password/forgot`
- `POST /auth/password/reset`

### Profile

- `GET /me`
- `PATCH /me/profile`
- `POST /me/sensitive-change-requests`
- `GET /me/change-requests`
- `POST /me/change-requests/{id}/verify-otp`
- `POST /me/change-requests/{id}/cancel`

### Customer data

- `GET /customer/dashboard`
- `GET /customer/cases`
- `GET /customer/opportunities`
- `GET /customer/data-quality`
- `GET /customer/activity`

### Agent

- `POST /agent/chat`
- `GET /agent/conversations`
- `GET /agent/conversations/{id}`

### Admin

- `GET /admin/change-requests`
- `POST /admin/change-requests/{id}/approve`
- `POST /admin/change-requests/{id}/reject`
- `GET /admin/sync-failures`
- `GET /admin/pipeline-runs`
- `GET /admin/audit-logs`

---

## 13. Recommended technology stack

| Layer | MVP choice |
|---|---|
| Frontend | Next.js + TypeScript |
| Backend | FastAPI + Python |
| Portal database | PostgreSQL |
| Warehouse | PostgreSQL initially; Snowflake or BigQuery later |
| Vector search | pgvector |
| Salesforce integration | REST API + Bulk API 2.0 |
| Transformation | dbt |
| Orchestration | Dagster or Airflow |
| Data quality | dbt tests + Great Expectations |
| Email/OTP delivery | Amazon SES, SendGrid or Resend |
| Background jobs | Redis + Celery/RQ, or Dagster jobs |
| Local development | Docker Compose |
| CI/CD | GitHub Actions |
| Secrets | Environment-based secret manager; never commit secrets |
| Monitoring | Structured logs, pipeline metrics and alerts |

Start with PostgreSQL for both portal and warehouse schemas to keep the MVP inexpensive. Separate them logically by database/schema and permissions. Move analytics to Snowflake or BigQuery when volume or portfolio goals justify it.

---

## 14. Repository structure

```text
customer360-portal/
├── frontend/
│   ├── app/
│   ├── components/
│   └── lib/
├── backend/
│   ├── app/
│   │   ├── auth/
│   │   ├── users/
│   │   ├── profile_changes/
│   │   ├── salesforce/
│   │   ├── agent/
│   │   └── admin/
│   └── tests/
├── data_pipeline/
│   ├── extractors/
│   ├── loaders/
│   ├── orchestration/
│   └── dbt/
│       ├── models/
│       │   ├── bronze/
│       │   ├── silver/
│       │   └── gold/
│       ├── tests/
│       └── seeds/
├── infrastructure/
│   ├── docker-compose.yml
│   └── migrations/
├── docs/
│   ├── architecture.md
│   ├── data-dictionary.md
│   ├── security.md
│   └── runbook.md
└── README.md
```

---

## 15. Build plan

### Phase 1: Foundation and authentication

- Create Salesforce Developer Org.
- Set up frontend, backend and PostgreSQL with Docker.
- Build registration and email OTP verification.
- Build password login plus OTP on every login.
- Add roles, sessions, audit logs and rate limiting.

**Done when:** a new customer can register, verify email, log in with OTP and reach a protected dashboard.

### Phase 2: Profile and Salesforce sync

- Build profile and company pages.
- Implement normal updates.
- Implement sensitive-change requests and admin approval.
- Create/link Salesforce Account and Contact.
- Add outbox worker, retries and sync logs.

**Done when:** approved profile changes appear in Salesforce, while pending sensitive changes do not.

### Phase 3: ETL pipeline

- Seed Salesforce with realistic clean and messy data.
- Extract Accounts, Contacts, Opportunities and Cases.
- Build bronze, silver and gold models with dbt.
- Add deduplication, standardization, quarantine and quality tests.
- Schedule the pipeline and record run metadata.

**Done when:** the portal can show customer-360 data, freshness and data-quality scores from gold models.

### Phase 4: Grounded virtual agent

- Create agent-ready customer context and document chunks.
- Add embeddings and pgvector search.
- Implement permission-filtered tools.
- Add citations, freshness and refusal behavior.
- Build an evaluation set of expected questions and answers.

**Done when:** the agent answers account questions using only the logged-in customer's cleaned data and cites record IDs.

### Phase 5: Hardening and portfolio polish

- Add automated tests and CI.
- Add monitoring, alerts and backup/restore procedures.
- Write architecture and data-dictionary documentation.
- Create demo data and a guided demo script.
- Record a short walkthrough showing registration, OTP, sensitive approval, ETL quality results and agent grounding.

---

## 16. Testing checklist

### Authentication and security

- Duplicate email cannot create a second login.
- Expired, reused and incorrect OTPs are rejected.
- OTP attempt and resend limits work.
- Customer cannot access another customer's profile by changing an ID in the URL/API.
- Sensitive change cannot be applied without required OTP/approval.
- Password and OTP values never appear in logs or API responses.
- Sessions are revoked after password/email change.

### Salesforce and ETL

- Registration retry does not duplicate Salesforce records.
- Incremental extraction loads only changed records.
- Re-running a batch does not duplicate warehouse records.
- Invalid emails/phones are quarantined or flagged.
- Duplicate accounts are detected.
- Source-to-bronze and silver-to-gold counts reconcile.
- Pipeline failure alerts and preserves the last good gold dataset.

### Agent

- Agent cannot retrieve another customer's records.
- Agent cites evidence for factual answers.
- Agent refuses or states insufficient data when evidence is absent.
- Agent does not reveal pending sensitive values, passwords or OTPs.
- Metric answers match gold-model calculations.

---

## 17. MVP scope versus later enhancements

### MVP

- Registration, email verification and OTP login
- Customer/admin roles
- Profile updates and sensitive-change approval
- Salesforce Account/Contact sync
- Salesforce data extraction
- Bronze/silver/gold ETL with dbt
- Data-quality dashboard
- Read-only grounded agent with citations
- Audit logs and sync-failure handling

### Later

- Salesforce Change Data Capture or Pub/Sub API streaming
- Snowflake/BigQuery warehouse
- Reverse ETL for health and data-quality scores
- Agent-created support-case drafts
- Document upload and extraction
- Multi-factor options such as authenticator app or passkeys
- Customer-admin invitations and team management
- Advanced duplicate-merge workflow
- Predictive SLA and account-health models

---

## 18. Final product story

This project demonstrates:

- Secure customer identity and OTP authentication
- Role-based authorization and sensitive-data approval
- Salesforce integration and synchronization
- API extraction and incremental loading
- ETL/ELT transformation with bronze, silver and gold layers
- Data cleaning, deduplication, validation and quarantine
- Customer-360 data modeling
- Pipeline orchestration and observability
- Grounded AI agent design with permissions and citations
- Full-stack portal development
- Auditability, security and production-style failure handling
