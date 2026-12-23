# Password security update

We do not store the customer's real password in the database.

During registration, FastAPI converts the password into a one-way Argon2 hash and stores only that hash in `portal_users.password_hash`.

An admin who opens the raw table may see a hash value, but cannot reverse it to learn the customer's password.

For admin screens, support views, screenshots, and reports, use `portal_users_masked`. It displays:

```text
***********
```

instead of the hash.

Important rules:

- Never return `password_hash` from an API.
- Never log passwords, OTPs, or password hashes.
- Never store stars as the actual password value, because login verification would be impossible.
- Database superusers can still access raw tables, so production must also use least-privilege database roles, restricted admin access, audit logs, and secrets management.
