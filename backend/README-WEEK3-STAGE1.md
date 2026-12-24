# Week 3 Stage 1 — Password + Email OTP Login

This stage adds:

- `POST /auth/login/start`
- `POST /auth/login/verify`

Login flow:

```text
Email + password
  -> password hash verified
  -> 6-digit OTP generated
  -> only OTP hash stored in otp_challenges
  -> OTP emailed
  -> OTP verified within 5 minutes
  -> user becomes ACTIVE
  -> session token created; only token hash stored in sessions
```

Local email uses Mailpit, a local fake inbox for development.

Start Mailpit:

```powershell
docker run -d --name customer360-mailpit -p 1025:1025 -p 8025:8025 axllent/mailpit
```

Open inbox:

```text
http://localhost:8025
```

Copy the `backend` folder contents into `C:\Projects\customer360-portal\backend`, replacing existing files.

Run backend, open `/docs`, execute `/auth/login/start` with the demo user, read the OTP from Mailpit, then execute `/auth/login/verify`.

Never share real OTPs in screenshots. The demo OTP is local-only, but still avoid posting it publicly.
