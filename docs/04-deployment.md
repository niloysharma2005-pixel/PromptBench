# Production Deployment Guide: Neon + Render + Vercel

This guide documents the end-to-end production deployment procedure for PromptBench using:
- **Database**: [Neon Serverless PostgreSQL](https://neon.tech)
- **Backend API**: [Render Web Services](https://render.com) (FastAPI + Uvicorn)
- **Frontend SPA**: [Vercel](https://vercel.com) (React + Vite)

---

## Architecture Overview

```
                                      +-------------------------+
                                      |         Vercel          |
                                      |  (React/Vite Frontend)  |
                                      | https://promptbench.app |
                                      +------------+------------+
                                                   |
                                                   | HTTPS REST Calls
                                                   v
                                      +------------+------------+
                                      |         Render          |
                                      |   (FastAPI / Uvicorn)   |
                                      | https://api.promptbench |
                                      +------------+------------+
                                                   |
                                                   | PostgreSQL (SSL)
                                                   v
                                      +------------+------------+
                                      |      Neon Postgres      |
                                      |   (Pooled Connection)   |
                                      |    sslmode=require      |
                                      +-------------------------+
```

---

## Step 1: Provision Neon PostgreSQL Database

1. Sign in to [Neon Console](https://console.neon.tech) and click **New Project**.
2. Name the project `promptbench-prod` and select your target region (e.g. `US East - Ohio` or `Frankfurt` to match your Render deployment region).
3. Under **Dashboard > Connection Details**, copy the **Pooled connection string**.
   It looks like:
   ```text
   postgresql://user:password@ep-sample-pooler.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```
   > [!IMPORTANT]
   > Verify that `?sslmode=require` is present at the end of your connection string. Neon strictly requires TLS-encrypted connections.

---

## Step 2: Deploy Backend Web Service to Render

1. Sign in to [Render Dashboard](https://dashboard.render.com).
2. Click **New > Web Service** and link your GitHub repository `PromptBench`.
3. Configure service settings:
   - **Name**: `promptbench-api`
   - **Region**: Match Neon region (e.g., `Oregon (US West)` or `Ohio (US East)`)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r backend/requirements.lock`
   - **Start Command**: `alembic upgrade head && python backend/seed.py && uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path**: `/health`
4. Add **Environment Variables** in Render Dashboard:

| Variable | Recommended Value | Secret / Sync |
| :--- | :--- | :--- |
| `PYTHON_VERSION` | `3.14` (matches requirements.lock requirements $\ge 3.12$) | Plain text |
| `DATABASE_URL` | Neon pooled connection string (`sslmode=require`) | `sync: false` (Secret) |
| `JWT_SECRET_KEY` | Generate via `openssl rand -hex 32` | `sync: false` (Secret) |
| `GEMINI_API_KEY` | Your Google AI Studio API key | `sync: false` (Secret) |
| `GEMINI_MODEL` | `gemini-3.5-flash` | Plain text |
| `ENV` | `production` | Plain text |
| `LLM_MODE` | `live` (refuses to start if set to `mock` under `production`; `RUN_LLM_TESTS` deprecated alias) | Plain text |
| `JUDGE_RUNS` | `1` (free-tier default; see note below on raising to 3) | Plain text |
| `DAILY_MESSAGE_LIMIT` | `40` (per-user daily message cap stored in DB) | Plain text |
| `DAILY_SUBMIT_LIMIT` | `5` (per-user daily evaluation cap stored in DB) | Plain text |
| `RATE_LIMIT_MESSAGE` | `30/minute` | Plain text |
| `RATE_LIMIT_SUBMIT` | `10/minute` | Plain text |
| `CORS_ORIGINS` | `https://your-frontend.vercel.app` (update after Step 3) | Plain text |

> [!NOTE]
> **Free-Tier Quota, Daily Caps, & Raising `JUDGE_RUNS`**:
> On the Google Gemini API Free Tier, daily limits (such as 20 Requests-Per-Day per preview model like `gemini-3.5-flash` or `gemini-3.6-flash`) mean unlimited multi-pass evaluations can exhaust quota quickly. PromptBench enforces two complementary defenses:
> 1. **Per-user daily DB caps**: `DAILY_MESSAGE_LIMIT=40` (chat turns/user/day) and `DAILY_SUBMIT_LIMIT=5` (case submissions/user/day) prevent single-user runaway loops and return a friendly HTTP 429 when exhausted.
> 2. **Evaluation passes (`JUDGE_RUNS`)**: Defaults to `1` in `render.yaml` for free deployments so each evaluated submission consumes exactly 1 call.
>
> **How to raise `JUDGE_RUNS` to 3 for production median aggregation**:
> 1. Open your **Render Dashboard** and select `promptbench-backend`.
> 2. Navigate to **Environment**.
> 3. Change `JUDGE_RUNS` from `1` to `3` (ensure you have attached a Google Cloud billing account with Pay-as-you-go quota or switched to a model with sufficient daily allowance).
> 4. Click **Save Changes** — Render will redeploy with 3-run median aggregation active.

5. Click **Create Web Service**.
6. Once deployed, verify health by calling:
   ```bash
   curl -i https://promptbench-api.onrender.com/health
   ```
   Expected response (`HTTP 200 OK`):
   ```json
   {"status": "ok", "database": "connected"}
   ```

---

## Step 3: Deploy Frontend SPA to Vercel

1. Sign in to [Vercel Dashboard](https://vercel.com).
2. Click **Add New > Project** and import the `PromptBench` repository.
3. Configure project settings:
   - **Framework Preset**: `Vite`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
4. Add **Environment Variables**:
   - `VITE_API_URL`: `https://promptbench-api.onrender.com/api`
   - `VITE_API_BASE_URL`: `https://promptbench-api.onrender.com/api`
5. Click **Deploy**.
6. Vercel automatically honors [frontend/vercel.json](../frontend/vercel.json) to handle client-side Single Page Application (SPA) routing without 404 errors.

---

## Step 4: Finalize CORS Configuration

1. Copy your assigned Vercel URL (e.g., `https://promptbench-app.vercel.app`).
2. Return to **Render > Environment Variables** for `promptbench-api`.
3. Set `CORS_ORIGINS`:
   ```text
   https://promptbench-app.vercel.app
   ```
4. Trigger a fast redeploy on Render so CORS updates take effect.
5. In your browser, navigate to your Vercel URL, sign in / register, and complete a test case study interaction.

---

## Step 5: Verify Your Deployment (Smoke Script)

PromptBench includes an automated, non-destructive post-deployment smoke verification tool in `backend/tools/smoke_deployed.py`:
- Validates system health and database connectivity (`GET /health`).
- Checks CORS preflight handling from your frontend origin (`OPTIONS /api/questions`).
- Registers and authenticates a throwaway smoke test user (`POST /api/auth/signup`, `POST /api/auth/login`).
- Asserts that all 8 seeded case studies are present and accessible (`GET /api/questions`).
- Makes no LLM calls (consumes no Gemini API quota).

```bash
# Run against your production deployment:
python backend/tools/smoke_deployed.py https://promptbench-api.onrender.com --origin https://promptbench-app.vercel.app

# Run against a local development server:
python backend/tools/smoke_deployed.py http://localhost:8000 --origin http://localhost:5173
```

---

## Operational Runbooks & Rollback Procedures

### Rollback Runbook
If a regression or critical defect is detected in production:
1. **Frontend Rollback**:
   - In Vercel Dashboard, go to **Deployments**.
   - Find the previous green deployment and click **Instant Rollback**. Takes effect globally within seconds.
2. **Backend Rollback**:
   - In Render Dashboard, go to **Events / Deploys**.
   - Click **Rollback to this deploy** on the last stable release.
3. **Database Migration Safety**:
   - PromptBench Alembic migrations are backward-compatible.
   - If an explicit downgrade is required, connect to Neon via CLI and run:
     ```bash
     alembic downgrade -1
     ```
   - Note: 0001_baseline explicitly rejects dropping production baseline tables.
