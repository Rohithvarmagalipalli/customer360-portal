# Week 2 Stage 1 — FastAPI backend skeleton

Goal: create the Python virtual environment, install backend packages, and run the first FastAPI health endpoint.

## Files to copy into the project

Copy the `backend` folder contents into:

```text
C:\Projects\customer360-portal\backend
```

Expected files:

```text
backend\requirements.txt
backend\app\__init__.py
backend\app\main.py
```

## Commands

Open PowerShell and run one command at a time.

```powershell
cd C:\Projects\customer360-portal\backend
```

```powershell
py -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

Success: the PowerShell prompt starts with `(.venv)`.

```powershell
python -m pip install --upgrade pip
```

```powershell
pip install -r requirements.txt
```

```powershell
uvicorn app.main:app --reload
```

Success: Uvicorn says the application startup is complete and shows `http://127.0.0.1:8000`.

Open in browser:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","service":"customer360-portal-api"}
```

Also open:

```text
http://127.0.0.1:8000/docs
```

This is the automatic FastAPI API documentation page.

Stop the server with `Ctrl + C` only after confirming the health endpoint works.
