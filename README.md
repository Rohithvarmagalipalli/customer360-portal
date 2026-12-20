# Customer360 Portal

An end-to-end Salesforce data-engineering project: a customer portal with email OTP login, sensitive-change authorization, Salesforce synchronization, an ETL pipeline (bronze → silver → gold), data-quality checks, and a virtual agent grounded only in the logged-in customer's cleaned data.

## Status

Planning complete. Build follows the 10-week study-and-build plan in `docs/week-by-week-plan.md`.

## Architecture

```text
Customer Portal (Next.js)
        ↓
Backend API (FastAPI) — auth, OTP, authorization, Salesforce sync
        ↓
Portal PostgreSQL  +  Salesforce (Account, Contact, Opportunity, Case)
        ↓
ETL / ELT (dbt + Dagster/Airflow): bronze → silver → gold
        ↓
Customer-360 warehouse + data-quality models
        ↓
Grounded virtual agent (permission-filtered, cited answers)
```

## Repository layout

```text
frontend/        Next.js customer portal
backend/         FastAPI API: auth, OTP, profile changes, Salesforce sync, agent
data_pipeline/   Extraction, dbt models, orchestration, data-quality checks
infrastructure/  Docker Compose and deployment configuration
docs/            Blueprint, learning roadmap and week-by-week plan
```

## Getting started

See `SETUP.md` for laptop tools, verification commands, GitHub repository creation and the first push.

## Security rules

- Never commit `.env` files, passwords, OTPs, API keys or Salesforce credentials.
- Passwords and OTPs are stored only as hashes.
- Sensitive-data changes require OTP verification and admin approval before they become active.
- The virtual agent can access only the authenticated customer's approved data.
