# Setup Guide — Laptop to First GitHub Push

Follow these steps in order. Do not skip the verification commands.

## Step 1 — Install these tools on your laptop

| Tool | Why | Notes |
|---|---|---|
| Git | Version control and pushing to GitHub | Required |
| VS Code | Code editor | Recommended extensions: Python, ESLint, Prettier, Docker, GitLens |
| Docker Desktop | Runs PostgreSQL and services locally | Required from Week 1 |
| Python 3.12 or newer | Backend and data pipeline | Required |
| Node.js LTS (20 or newer) | Next.js frontend | Required from Week 4; install now |
| Postman | Test backend APIs | Required from Week 2 |
| DBeaver or pgAdmin | Inspect PostgreSQL tables | Required from Week 1; DBeaver recommended |

Later, not now: Salesforce Developer Org (Week 6), dbt (Week 8), Dagster/Airflow (Week 8).

### Windows
- Install Git for Windows, VS Code, Docker Desktop, Python and Node.js LTS from their official sites.
- During Python installation, enable "Add python.exe to PATH".
- Docker Desktop may ask to enable WSL 2; accept and restart if prompted.
- Use PowerShell or Windows Terminal for commands.

### Mac
- Install Git (or Xcode Command Line Tools), VS Code, Docker Desktop, Python and Node.js LTS from their official sites.
- Use Terminal for commands.
- On Apple Silicon, choose the Apple Silicon/arm64 downloads.

## Step 2 — Verify every tool

Run these commands. Each must print a version number:

```bash
git --version
python --version      # Windows; use python3 on Mac if needed
node --version
npm --version
docker --version
docker compose version
code --version
```

If a command is "not recognized" / "command not found", reinstall that tool or fix PATH before continuing. Open Docker Desktop once and wait until it says it is running.

## Step 3 — Create your GitHub account (skip if you have one)

1. Go to https://github.com and sign up with your email.
2. Choose a professional username, for example `rohith-varma-galipalli` or similar if available.
3. Verify your email.
4. Turn on two-factor authentication: Settings → Password and authentication → Two-factor authentication.
5. Never share your GitHub password or recovery codes in chat.

## Step 4 — Create the repository on GitHub

1. On GitHub, click **New repository**.
2. Repository name: `customer360-portal`
3. Description: `Salesforce customer portal with OTP login, ETL pipeline and grounded virtual agent`
4. Visibility: **Public** if you want it as a portfolio project; **Private** while learning if you prefer. You can change this later.
5. Do **not** add a README, .gitignore or license on GitHub — this starter already has them, and adding them creates a merge conflict on first push.
6. Click **Create repository** and keep the page open; you need the repository URL.

## Step 5 — Configure Git on your laptop (one time)

```bash
git config --global user.name "Rohith Varma Galipalli"
git config --global user.email "YOUR_GITHUB_EMAIL"
git config --global init.defaultBranch main
```

Use the email attached to your GitHub account. If you enabled GitHub email privacy, use the `users.noreply.github.com` address GitHub shows in Settings → Emails.

## Step 6 — Put this starter project on your laptop

Option A — clone after creating an empty repo is not possible for these files, so use Option B for the first push.

Option B — unzip `customer360-portal-starter.zip`, then in a terminal:

```bash
cd path/to/customer360-portal
git init
git add .
git status
git commit -m "Initial commit: project blueprint and setup"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/customer360-portal.git
git push -u origin main
```

When Git asks you to sign in, complete the browser sign-in. Do not type your GitHub password into the terminal; GitHub uses browser authentication or a personal access token.

Before committing, run `git status` and confirm no `.env` file is listed. Only `.env.example` should be committed.

## Step 7 — Start local PostgreSQL (Week 1)

1. Copy `.env.example` to `.env` and replace the placeholder password with a local-only password.
2. Start the database:

```bash
docker compose up -d
docker compose ps
```

3. Connect DBeaver to `localhost`, port `5432`, database `customer360`, with the user/password from your `.env`.
4. Stop it when done:

```bash
docker compose down
```

## Daily Git routine

```bash
git status
git add .
git commit -m "Describe what changed"
git push
```

Commit small, working slices. Never commit secrets, real customer data, OTPs or Salesforce credentials.
