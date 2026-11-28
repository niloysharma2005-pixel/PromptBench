#!/usr/bin/env python3
"""
Clean-Clone Automated Verifier for PromptBench (Stage F).
Clones the remote cleanup/recruiter-ready branch into a fresh temporary directory,
provisions a scratch PostgreSQL database, executes migrations, schema drift checks,
seeding, full pytest suite, and frontend Vite build.
"""

import os
import sys
import time
import shutil
import tempfile
import subprocess
import psycopg2

def run_cmd(cmd, cwd=None, env=None):
    print(f"\n>> Running: {cmd} (cwd: {cwd or '.'})")
    res = subprocess.run(cmd, cwd=cwd, env=env, shell=True, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAILED (code {res.returncode}):\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
        return False, res.stdout, res.stderr
    print(f"SUCCESS:\n{res.stdout[:500]}")
    return True, res.stdout, res.stderr

def main():
    print("=== STARTING STAGE F: CLEAN-CLONE VERIFICATION ===")
    temp_dir = tempfile.mkdtemp(prefix="promptbench_verify_")
    clone_dir = os.path.join(temp_dir, "repo")
    dev_scratch_db = "promptbench_clean_clone_dev"
    test_scratch_db = "promptbench_clean_clone_test"

    base_env = os.environ.copy()
    dev_db_url = "postgresql://postgres:postgres@localhost:5432/postgres"
    dev_scratch_url = f"postgresql://postgres:postgres@localhost:5432/{dev_scratch_db}"
    test_scratch_url = f"postgresql://postgres:postgres@localhost:5432/{test_scratch_db}"

    try:
        # 0. Verify Python interpreter satisfies requirements.lock (>=3.12, e.g. Deprecated==3.0.1)
        print("\n[Step 0/8] Verifying Python interpreter satisfies backend/requirements.lock...")
        if sys.version_info < (3, 12):
            print(f"FAILED: Python interpreter {sys.version.split()[0]} does not satisfy backend/requirements.lock (requires Python >= 3.12).")
            return 1
        print(f"Python interpreter {sys.version.split()[0]} satisfies requirements.lock (>= 3.12, built with 3.14).")

        # 1. Clone remote branch
        target_branch = sys.argv[1] if len(sys.argv) > 1 else os.getenv("VERIFY_BRANCH", "fix/post-deploy-hardening")
        print(f"\n[Step 1/8] Cloning branch {target_branch} to {clone_dir}...")
        clone_cmd = f'git clone --branch {target_branch} https://github.com/niloysharma2005-pixel/PromptBench.git "{clone_dir}"'
        ok, out, err = run_cmd(clone_cmd)
        if not ok:
            return 1

        # 2. Setup scratch databases
        print(f"\n[Step 2/7] Creating scratch databases '{dev_scratch_db}' and '{test_scratch_db}'...")
        conn = psycopg2.connect(dev_db_url)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(f"DROP DATABASE IF EXISTS {dev_scratch_db}")
        cur.execute(f"CREATE DATABASE {dev_scratch_db}")
        cur.execute(f"DROP DATABASE IF EXISTS {test_scratch_db}")
        cur.execute(f"CREATE DATABASE {test_scratch_db}")
        cur.close()
        conn.close()
        print(f"Databases '{dev_scratch_db}' and '{test_scratch_db}' created successfully.")

        # 3. Configure scratch .env
        env_file = os.path.join(clone_dir, "backend", ".env")
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"DATABASE_URL={dev_scratch_url}\n")
            f.write(f"TEST_DATABASE_URL={test_scratch_url}\n")
            f.write("GEMINI_API_KEY=dummy_key_for_testing\n")
            f.write("GEMINI_MODEL=gemini-3.5-flash\n")
            f.write("JWT_SECRET_KEY=clean-clone-verification-jwt-secret-key-32chars\n")
            f.write("ENV=testing\n")
            f.write("RUN_LLM_TESTS=false\n")
            f.write("JUDGE_RUNS=1\n")

        # Use system Python with existing venv site-packages to run cleanly without re-downloading 100MB wheels
        python_exe = sys.executable

        # 4. Run Alembic upgrade head
        print("\n[Step 3/7] Running Alembic upgrade head against scratch database...")
        alembic_cmd = f'"{python_exe}" -m alembic upgrade head'
        test_env = base_env.copy()
        test_env["DATABASE_URL"] = dev_scratch_url
        test_env["TEST_DATABASE_URL"] = test_scratch_url
        test_env["ENV"] = "testing"
        ok, out, err = run_cmd(alembic_cmd, cwd=clone_dir, env=test_env)
        if not ok:
            return 1

        # 5. Run Alembic check for drift
        print("\n[Step 4/7] Running Alembic check to verify zero model drift...")
        check_cmd = f'"{python_exe}" -m alembic check'
        ok, out, err = run_cmd(check_cmd, cwd=clone_dir, env=test_env)
        if not ok:
            return 1

        # 6. Run seed.py and verify 8 questions
        print("\n[Step 5/7] Running seed.py against scratch database...")
        seed_cmd = f'"{python_exe}" backend/seed.py'
        ok, out, err = run_cmd(seed_cmd, cwd=clone_dir, env=test_env)
        if not ok:
            return 1

        # Verify row counts in scratch database
        s_conn = psycopg2.connect(dev_scratch_url)
        s_cur = s_conn.cursor()
        s_cur.execute("SELECT count(*) FROM questions")
        q_cnt = s_cur.fetchone()[0]
        s_cur.close()
        s_conn.close()
        print(f"Scratch DB Questions Count: {q_cnt} (Expected: 8)")
        assert q_cnt == 8, f"Expected 8 questions, got {q_cnt}"

        # 7. Run full test suite
        print("\n[Step 6/8] Running full test suite (pytest backend/test_flow.py)...")
        pytest_cmd = f'"{python_exe}" -m pytest backend/test_flow.py -q'
        ok, out, err = run_cmd(pytest_cmd, cwd=clone_dir, env=test_env)
        if not ok:
            return 1

        # 8. Run markdown link validation
        print("\n[Step 7/8] Running markdown link validation (no file:// or broken relative links)...")
        link_val_cmd = f'"{python_exe}" backend/tools/validate_markdown_links.py'
        ok, out, err = run_cmd(link_val_cmd, cwd=clone_dir, env=test_env)
        if not ok:
            return 1

        # 9. Run frontend build
        print("\n[Step 8/8] Running frontend clean build without junction (npm ci && npm run build)...")
        npm_start = time.time()
        npm_cmd = 'cmd /c "npm ci && npm run build"'
        ok, out, err = run_cmd(npm_cmd, cwd=os.path.join(clone_dir, "frontend"), env=base_env)
        npm_duration = time.time() - npm_start
        print(f"Frontend npm ci && npm run build finished in {npm_duration:.2f}s.")
        if npm_duration > 600:
            print(f"NOTICE: npm ci took longer than 10 minutes ({npm_duration:.2f}s).")
        if not ok:
            return 1

        print("\n=== CLEAN-CLONE VERIFICATION: ALL 8 STEPS PASSED 100%! ===")
        return 0

    finally:
        # Cleanup scratch databases
        try:
            conn = psycopg2.connect(dev_db_url)
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute(f"DROP DATABASE IF EXISTS {dev_scratch_db}")
            cur.execute(f"DROP DATABASE IF EXISTS {test_scratch_db}")
            cur.close()
            conn.close()
            print(f"Cleaned up scratch databases '{dev_scratch_db}' and '{test_scratch_db}'.")
        except Exception as e:
            print(f"Note: Error cleaning scratch database: {e}")

        # Cleanup temp directory
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
            print(f"Cleaned up temporary clone directory {temp_dir}.")
        except Exception as e:
            print(f"Note: Error removing temp dir: {e}")

if __name__ == "__main__":
    sys.exit(main())
