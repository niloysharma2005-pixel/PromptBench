# PromptBench

[![CI](https://github.com/niloysharma2005-pixel/PromptBench/actions/workflows/ci.yml/badge.svg)](https://github.com/niloysharma2005-pixel/PromptBench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18.3+-61DAFB.svg)](https://reactjs.org/)

> **An automated, production-ready benchmarking platform that rigorously evaluates how effectively candidates collaborate with AI to solve high-stakes business and operational case studies.**

---

<!-- DEMO / SCREENSHOT PLACEHOLDER:
<p align="center">
  <img src="docs/assets/dashboard-demo.png" alt="PromptBench Platform Dashboard Demo" width="850"/>
</p>
-->

## The Problem
Traditional technical and business hiring relies heavily on subjective interviews, take-home case studies, or artificial coding quizzes. As generative AI becomes standard in every engineering, product, and operations role, companies face a new challenge: **evaluating a candidate's ability to steer AI assistants, verify outputs, catch hallucinations, and diagnose complex problems without getting tricked by plausible-sounding AI errors.**

Most LLM grading systems suffer from non-deterministic score jitter ($\pm 10-15$ points), prompt injection vulnerabilities, and susceptibility to candidate gaming. **PromptBench solves this with an air-gapped Dual-LLM architecture, median-of-N sequential sampling, deterministic cap/floor consistency overrides, and automated arithmetic case verification.**

---

## Core Features

- 🛡️ **Dual-LLM Architectural Isolation**: Candidate interacts with a sandboxed Helper AI having zero access to ground truth or rubrics. Grading is performed post-submission by an authoritative Judge AI inside strict XML isolation tags.
- 🎯 **Median-of-N Sequential Sampling**: Production evaluations run $N=3$ sequential evaluations at `temperature = 0.0`. Median dimension aggregation reduces score noise to a standard deviation of $\pm 0.67$ points.
- 🪤 **Planted Flaw Majority Voting**: Each case includes intentional, subtle flaws introduced by the assistant. Uncaught flaws trigger deterministic caps on `hallucination_catching` ($\le 4$), while caught flaws trigger floors ($\ge 6$).
- 🧩 **Comprehensive 8-Case Library**: Diverse case studies spanning Product Retention, International Expansion, Incident Management, E-Commerce Funnels, AI Rollout Strategy, Logistics Fulfillment, API Monetization, and a dedicated **"More Information Needed"** DevOps case study.
- 🔢 **Automated Arithmetic Case Validation**: Includes [backend/tools/validate_cases.py](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/backend/tools/validate_cases.py) to mathematically guarantee that all percentages, totals, and deltas in case contexts agree with ground truth notes.
- 📊 **Empirical Calibration Suite**: Pre-calibrated against scripted WEAK, MEDIUM, and STRONG candidate tiers demonstrating **100% monotonic ordering integrity ($W < M < S$)** and a **+96.0 point mean separation** ([docs/03-judge-calibration.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/03-judge-calibration.md)).
- 🚀 **Cloud-Native Deployment**: Production-ready configurations for Neon Serverless PostgreSQL, Render FastAPI web services, and Vercel React SPA with zero-downtime rollback runbooks ([docs/04-deployment.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/04-deployment.md)).

---

## Dual-LLM Architecture

```mermaid
flowchart TD
    subgraph CandidateWorkspace["Candidate Sandbox"]
        Candidate["Candidate"] -->|Interactive Queries| Helper["Helper AI (Gemini 3.5 Flash)\n• sees prompt + context data\n• ZERO access to ground truth\n• ZERO access to rubric"]
        Helper -->|Collaborative Turns| Candidate
        Candidate -->|Final Recommendation| Submission["Final Answer Submission"]
    end

    subgraph AuthoritativeJudge["Authoritative Evaluator (Post-Submission)"]
        Submission --> XMLSanitize["XML Sanitization & Escaping\n[context_escaped], [task_escaped]"]
        XMLSanitize --> JudgeRuns["Judge AI (Median-of-N, Temp 0.0)\n• Private Ground Truth Notes\n• Weighted Dimension Rubrics\n• Strict Scoring Anchors (0-10)"]
        JudgeRuns --> Consistency["Deterministic Consistency Rules\n• Uncaught flaw: Cap <= 4\n• All caught: Floor >= 6\n• No flaw: Dynamic Renormalization"]
        Consistency --> Scorecard["Comprehensive Scorecard & Score Spread (+/- sigma)"]
    end
```

---

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Alembic (database migrations), slowapi (rate limiting), Pydantic v2.
- **Frontend**: React 18, Vite, Tailwind CSS, Axios, Lucide React icons.
- **Database**: PostgreSQL 16 (Neon pooled serverless in production; portable / Docker locally).
- **LLM Engine**: Google Gemini API (`gemini-3.5-flash` / `gemini-3.5-flash-lite`) via `google-genai` SDK with OpenAPI structured JSON output mode.
- **Testing & CI**: `pytest`, GitHub Actions (Alembic drift checks, unit tests, frontend build).
- **Infrastructure**: Docker, Docker Compose, Render (`render.yaml`), Vercel (`vercel.json`).

---

## Quickstart

### 1. Local Setup

```bash
# Clone the repository
git clone https://github.com/niloysharma2005-pixel/PromptBench.git
cd PromptBench

# Configure backend environment
cp backend/.env.example backend/.env
# Edit backend/.env and populate GEMINI_API_KEY and JWT_SECRET_KEY

# Setup Python virtual environment
python -m venv backend/venv
# Windows:
backend\venv\Scripts\activate
# Linux/macOS:
source backend/venv/bin/activate

pip install -r backend/requirements.lock

# Start PostgreSQL and run migrations
alembic upgrade head
python backend/seed.py

# Start Backend API (runs on http://localhost:8000)
uvicorn backend.app.main:app --reload --port 8000

# In a separate terminal, start Frontend:
cd frontend
npm ci
npm run dev
# Frontend runs on http://localhost:5173
```

### 2. Docker Compose

```bash
# Start PostgreSQL and Backend API with one command:
docker-compose up --build
```

---

## Environment Variables

| Variable | Scope | Description | Default / Example |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | Backend | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/postgres` |
| `TEST_DATABASE_URL` | Backend | Isolated test database URL | `postgresql://postgres:postgres@localhost:5432/promptbench_test` |
| `GEMINI_API_KEY` | Backend | Google Gemini API Key | `AIzaSy...` |
| `GEMINI_MODEL` | Backend | Gemini model identifier | `gemini-3.5-flash` |
| `JWT_SECRET_KEY` | Backend | Secret key for signing JWT auth tokens | `openssl rand -hex 32` |
| `ENV` | Backend | Runtime environment (`development`, `testing`, `production`) | `development` |
| `RUN_LLM_TESTS` | Backend | Enable live Gemini calls during testing | `false` |
| `JUDGE_RUNS` | Backend | Sequential judge evaluations per submission | `3` (`1` during tests) |
| `CORS_ORIGINS` | Backend | Comma-separated allowed CORS origins | `http://localhost:5173,http://127.0.0.1:5173` |
| `VITE_API_URL` | Frontend | Backend API base URL for client requests | `http://localhost:8000/api` |

---

## Testing & Quality Assurance

PromptBench maintains **42 automated unit and integration tests** with strict test database isolation:

```bash
# Run full backend test suite:
ENV=testing python -m pytest backend/test_flow.py -v

# Run mathematical case consistency validation:
python backend/tools/validate_cases.py

# Run judge calibration suite:
python backend/calibration/run_calibration.py --runs 2 --sleep 3.0

# Verify frontend production bundle:
cd frontend && npm run build
```

---

## Detailed Documentation Suite

- [01-architecture.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/01-architecture.md): Dual-LLM security boundary, anti-gaming heuristics, and entity relationships.
- [02-grading-pipeline.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/02-grading-pipeline.md): Median-of-N aggregation, deterministic cap/floor consistency overrides, and score spread ($\sigma$).
- [03-judge-calibration.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/03-judge-calibration.md): Empirical calibration metrics across WEAK, MEDIUM, and STRONG tiers.
- [04-deployment.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/04-deployment.md): Step-by-step production runbooks for Neon + Render + Vercel.
- [05-testing-and-ci.md](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/docs/05-testing-and-ci.md): Test database isolation, schema drift verification, and CI pipelines.

---

## Team & Contributions

This project reflects the collaborative development of:

- **Ridham Goyal** ([github.com/ridhamgoyal05](https://github.com/ridhamgoyal05))
  - 69 commits across Pull Requests #1 through #6 in project history.
  <!-- TODO(Niloy): confirm role -->
- **Niloy Sharma** ([github.com/niloysharma2005-pixel](https://github.com/niloysharma2005-pixel))
  - 58+ commits establishing production hardening, grading reliability, and calibration suites.
  <!-- TODO(Niloy): confirm role -->

---

## Limitations & Roadmap

### Current Limitations
1. **Scripted Calibration vs Human Noise**: Calibration currently uses scripted candidate tiers; human candidates introduce spelling mistakes, informal phrasing, and non-linear logic.
2. **Same-Family LLM Bias**: Using Gemini for both assistance and judging introduces potential latent model family bias.
3. **Single Evaluation Language**: Case studies and evaluations are currently optimized for English-language transcripts.

### Roadmap
- [ ] **Cross-Model Judging**: Support Anthropic Claude 3.5 Sonnet and OpenAI GPT-4o as judge options alongside Gemini.
- [ ] **Candidate Voice/Audio Mode**: Support real-time voice interview interaction using Gemini Live API.
- [ ] **Custom Case Authoring UI**: Enterprise recruiter portal to upload private business cases with automated arithmetic and flaw validation.
- [ ] **Human Calibration Benchmarks**: Ingest anonymized human interview cohorts to continuously calibrate dimension scoring anchors.

---

## License

This project is licensed under the MIT License - see the [LICENSE](file:///c:/Users/Hp/OneDrive/Desktop/PromptBench/LICENSE) file for details.
