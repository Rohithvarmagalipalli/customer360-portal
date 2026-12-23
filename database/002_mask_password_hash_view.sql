-- Customer360 Portal — password display security
-- The real password is never stored. portal_users.password_hash contains
-- a one-way Argon2 hash used only to verify login attempts.
-- This view is for admin/support screens and reports: it shows stars
-- instead of exposing even the hash.

CREATE OR REPLACE VIEW portal_users_masked AS
SELECT
    user_id,
    customer_id,
    salesforce_contact_id,
    first_name,
    last_name,
    display_name,
    email,
    email_verified_at,
    phone,
    '***********'::text AS password_display,
    role,
    status,
    last_login_at,
    created_at,
    updated_at
FROM portal_users;

COMMENT ON COLUMN portal_users.password_hash IS
'One-way Argon2 password hash. Never return from APIs, never log, and never show in admin screens. Use portal_users_masked for display.';

-- Verification query:
-- SELECT email, password_display, role, status FROM portal_users_masked;
