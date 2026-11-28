# Testing Philosophy & CI/CD Pipeline

PromptBench enforces automated testing, schema verification, and database isolation across development, continuous integration, and production environments.

---

## 1. Test Architecture Overview

The test suite is consolidated in `backend/test_flow.py` and runs via `pytest`. It comprises **42 deterministic unit and integration tests** covering:
- **Authentication & Authorization**: Password hashing (bcrypt), JWT generation/validation, token expiration, authorization guards.
- **Database Isolation & Integrity**: Compound unique constraint enforcement on `(submission_id, turn_index)`, transaction rollback on integrity error, seed idempotence, and non-destructive data preservation.
- **Grading & Reliability Engine**: Median-of-N aggregation, deterministic cap/floor consistency overrides, dynamic weight renormalization, score variance/standard deviation, and dimension schema validation.
- **Prompt Injection & Anti-Gaming**: XML tag escaping, prompt extraction regex heuristics, and helper prompt isolation.
- **Case Library Mathematics**: Automated arithmetic consistency validation across all 8 case studies.

---

## 2. Test Database Isolation

PromptBench implements hard isolation to prevent automated tests from touching or corrupting development or production databases.

```python
def check_test_db_isolation(dev_url: str = None, test_url: str = None):
    d_url = dev_url if dev_url is not None else DATABASE_URL
    t_url = test_url if test_url is not None else TEST_DATABASE_URL
    if d_url and t_url and d_url.strip().rstrip("/") == t_url.strip().rstrip("/"):
        raise RuntimeError(
            "FATAL: TEST_DATABASE_URL cannot equal DATABASE_URL. "
            "Tests must run against an isolated test database to protect development data."
        )
```

- When `ENV=testing`, `test_flow.py` explicitly binds the SQLAlchemy engine to `TEST_DATABASE_URL`.
- If `TEST_DATABASE_URL` equals `DATABASE_URL`, tests immediately abort with a fatal error before running any migrations or test cases.

---

## 3. GitHub Actions Continuous Integration

The repository includes a GitHub Actions workflow in `.github/workflows/ci.yml` that executes on every push and pull request to `main` and `cleanup/*` branches.

### Workflow Stages
1. **Linting & Code Formatting**: Static analysis on backend and frontend code.
2. **PostgreSQL Service Container**: Spins up a clean PostgreSQL 16 container (`promptbench_test`) with health checking.
3. **Database Migration & Drift Verification**:
   - Executes `alembic upgrade head` to verify migration transactionality.
   - Runs `alembic check` to guarantee zero model-to-migration schema drift.
4. **Backend Test Suite**: Runs all 42 tests via `pytest` with code coverage reports.
5. **Frontend Production Build**: Runs `npm ci && npm run build` via Vite to catch TypeScript or bundling regressions.

---

## 4. Running Tests Locally

### Backend Test Suite
```bash
# Windows PowerShell
$env:ENV="testing"
backend\venv\Scripts\python.exe -m pytest backend/test_flow.py -v

# Linux / macOS
ENV=testing python -m pytest backend/test_flow.py -v
```

### Case Library Mathematical Validation
```bash
python backend/tools/validate_cases.py
```

### Judge Calibration Suite
```bash
# Evaluates WEAK, MEDIUM, and STRONG tiers across 3 diverse cases
python backend/calibration/run_calibration.py --runs 2 --sleep 3.0
```

### Frontend Build Verification
```bash
cd frontend
npm ci
npm run build
```
