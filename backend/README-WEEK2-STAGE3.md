# Week 2 Stage 3 — Registration API

Decision: password + OTP on every login.

This stage creates `POST /auth/register`.

It creates:

- One row in `customers`
- One row in `portal_users` with role `CUSTOMER_ADMIN`
- One row in `audit_logs`

The password is stored only as an Argon2 hash in `password_hash`.
The user status starts as `PENDING_VERIFICATION` because email OTP verification comes in Week 3.

## Copy files

Copy the `backend` folder contents into:

```text
C:\Projects\customer360-portal\backend
```

Replace `app\main.py` and `app\database.py` when Windows asks.

## Run

```powershell
cd C:\Projects\customer360-portal\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Expand `POST /auth/register`, click **Try it out**, and use a test account. Do not use a real password you use elsewhere.

Example:

```json
{
  "company_name": "Demo Logistics",
  "first_name": "Demo",
  "last_name": "User",
  "email": "demo.user@example.com",
  "phone": "+1-214-555-0199",
  "password": "DemoPassword123!"
}
```

Expected status: `201 Created`.

Then check DBeaver tables `customers`, `portal_users`, and `audit_logs`.
Never share the raw password or `.env` file in screenshots.
