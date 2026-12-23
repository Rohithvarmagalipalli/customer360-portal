# Week 2 Stage 2 — Connect FastAPI to PostgreSQL

Goal: prove the FastAPI backend can connect to the Docker PostgreSQL database using `DATABASE_URL` from the project-root `.env` file.

## Files to copy

Copy the `backend` folder contents into:

```text
C:\Projects\customer360-portal\backend
```

This adds:

```text
backend\app\config.py
backend\app\database.py
```

And replaces:

```text
backend\app\main.py
```

## Before running

Make sure Docker PostgreSQL is running:

```powershell
cd C:\Projects\customer360-portal
docker compose ps
```

If it is stopped:

```powershell
docker compose up -d
```

## Run backend

```powershell
cd C:\Projects\customer360-portal\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/health/db
```

Expected response:

```json
{"status":"ok","database":"connected"}
```

Do not screenshot or share the `.env` file.
