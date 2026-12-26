# Week 4 Stage 1 — Frontend Portal

This stage adds a Next.js frontend with:

- Home page
- Register page
- Login page with password + OTP
- Dashboard page using `GET /auth/me`

Backend updates included:

- CORS for `http://localhost:3000`
- `GET /auth/me` protected by bearer session token

Copy `backend` contents into `C:\Projects\customer360-portal\backend` and `frontend` contents into `C:\Projects\customer360-portal\frontend`, replacing files when asked. Do not delete backend `.venv`.

Run backend on port 8000, Mailpit on 8025, then frontend:

```powershell
cd C:\Projects\customer360-portal\frontend
npm install
npm run dev
```

Open http://localhost:3000
