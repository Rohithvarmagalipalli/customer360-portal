-- Customer360 Portal — Week 1, Stage 2
-- First portal tables + sample data (including intentionally messy rows
-- you will clean in Week 7). Safe to run once on a fresh database.
-- Run inside DBeaver against database: customer360

BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- A customer company. contact_email is deliberately NOT unique here:
-- raw/imported company data can contain duplicates, and finding and
-- cleaning those duplicates is part of the Week 7 ETL work.
CREATE TABLE IF NOT EXISTS customers (
    customer_id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    salesforce_account_id TEXT UNIQUE,
    company_name          TEXT NOT NULL,
    legal_name            TEXT,
    industry              TEXT,
    website_domain        TEXT,
    contact_email         TEXT,
    phone                 TEXT,
    country               TEXT,
    status                TEXT NOT NULL DEFAULT 'ACTIVE'
                          CHECK (status IN ('ACTIVE', 'PENDING', 'SUSPENDED')),
    created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- A person who can log in. Unlike customers.contact_email, the login
-- email MUST be unique — two accounts can never share one login.
-- Only a password HASH is stored, never the password itself.
CREATE TABLE IF NOT EXISTS portal_users (
    user_id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id           UUID NOT NULL REFERENCES customers(customer_id),
    salesforce_contact_id TEXT UNIQUE,
    first_name            TEXT NOT NULL,
    last_name             TEXT NOT NULL,
    display_name          TEXT,
    email                 TEXT NOT NULL,
    email_verified_at     TIMESTAMPTZ,
    phone                 TEXT,
    password_hash         TEXT NOT NULL,
    role                  TEXT NOT NULL DEFAULT 'CUSTOMER_USER'
                          CHECK (role IN ('CUSTOMER_USER', 'CUSTOMER_ADMIN',
                                          'SUPPORT_AGENT', 'SYSTEM_ADMIN')),
    status                TEXT NOT NULL DEFAULT 'PENDING_VERIFICATION'
                          CHECK (status IN ('PENDING_VERIFICATION', 'ACTIVE',
                                            'SUSPENDED', 'DISABLED')),
    last_login_at         TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Case-insensitive uniqueness for login email: A@x.com and a@x.com
-- are the same login.
CREATE UNIQUE INDEX IF NOT EXISTS portal_users_email_unique
    ON portal_users (lower(email));

-- One row per OTP sent. Only the OTP hash is stored.
CREATE TABLE IF NOT EXISTS otp_challenges (
    otp_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES portal_users(user_id),
    purpose         TEXT NOT NULL
                    CHECK (purpose IN ('REGISTRATION', 'LOGIN',
                                       'SENSITIVE_CHANGE', 'EMAIL_CHANGE')),
    otp_hash        TEXT NOT NULL,
    expires_at      TIMESTAMPTZ NOT NULL,
    attempt_count   INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
    max_attempts    INTEGER NOT NULL DEFAULT 5 CHECK (max_attempts > 0),
    used_at         TIMESTAMPTZ,
    request_ip_hash TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS otp_challenges_user_created_idx
    ON otp_challenges (user_id, created_at DESC);

-- Login sessions. Only a hash of the refresh token is stored.
CREATE TABLE IF NOT EXISTS sessions (
    session_id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID NOT NULL REFERENCES portal_users(user_id),
    refresh_token_hash TEXT NOT NULL,
    device_summary     TEXT,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at         TIMESTAMPTZ NOT NULL,
    revoked_at         TIMESTAMPTZ
);

-- Sensitive profile changes wait here for authorization.
-- The old verified value stays active until a request is APPROVED.
CREATE TABLE IF NOT EXISTS profile_change_requests (
    change_request_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id           UUID NOT NULL REFERENCES portal_users(user_id),
    customer_id       UUID NOT NULL REFERENCES customers(customer_id),
    field_name        TEXT NOT NULL,
    old_value_masked  TEXT,
    new_value_encrypted TEXT NOT NULL,
    risk_level        TEXT NOT NULL
                      CHECK (risk_level IN ('MEDIUM', 'HIGH')),
    status            TEXT NOT NULL DEFAULT 'PENDING_APPROVAL'
                      CHECK (status IN ('PENDING_APPROVAL', 'APPROVED',
                                        'REJECTED', 'CANCELLED', 'EXPIRED',
                                        'APPLIED', 'SYNC_FAILED')),
    otp_verified_at   TIMESTAMPTZ,
    reviewed_by       UUID REFERENCES portal_users(user_id),
    reviewed_at       TIMESTAMPTZ,
    review_reason     TEXT,
    applied_at        TIMESTAMPTZ,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS profile_change_requests_status_idx
    ON profile_change_requests (status, created_at);

-- Who did what. Values are masked, never secrets.
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_user_id  UUID REFERENCES portal_users(user_id),
    customer_id    UUID REFERENCES customers(customer_id),
    action         TEXT NOT NULL,
    entity_type    TEXT NOT NULL,
    entity_id      TEXT,
    old_value_masked TEXT,
    new_value_masked TEXT,
    result         TEXT NOT NULL DEFAULT 'SUCCESS'
                   CHECK (result IN ('SUCCESS', 'DENIED', 'FAILED')),
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ------------------------------------------------------------------
-- Sample data. Three rows are intentionally messy (duplicate contact
-- email, missing phone, inconsistent country names) for Week 7.
-- ------------------------------------------------------------------
INSERT INTO customers (company_name, legal_name, industry, website_domain,
                       contact_email, phone, country)
VALUES
    ('Acme Logistics', 'Acme Logistics LLC', 'Transportation',
     'acmelogistics.example', 'ops@acmelogistics.example',
     '+1-214-555-0101', 'USA'),
    ('Acme Logistics (duplicate import)', 'Acme Logistics LLC',
     'Transportation', 'acmelogistics.example',
     'OPS@acmelogistics.example', NULL, 'United States'),
    ('BluePeak Health', 'BluePeak Health Inc.', 'Healthcare',
     'bluepeakhealth.example', 'admin@bluepeakhealth.example',
     '+1-469-555-0142', 'U.S.A.'),
    ('Northwind Retail', 'Northwind Retail Group', 'Retail',
     'northwindretail.example', 'support@northwindretail.example',
     NULL, 'US')
ON CONFLICT DO NOTHING;

COMMIT;

-- ------------------------------------------------------------------
-- Week 1 checkpoint queries — run these after the script above.
-- ------------------------------------------------------------------

-- 1) Which customers have duplicate contact emails?
SELECT lower(contact_email) AS email, count(*) AS rows_found
FROM customers
WHERE contact_email IS NOT NULL
GROUP BY lower(contact_email)
HAVING count(*) > 1;

-- 2) Which sensitive-change requests are still pending?
--    (Empty result is correct until Week 5 creates requests.)
SELECT change_request_id, field_name, risk_level, status, created_at
FROM profile_change_requests
WHERE status = 'PENDING_APPROVAL'
ORDER BY created_at;

-- 3) Confirm all six tables exist.
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
