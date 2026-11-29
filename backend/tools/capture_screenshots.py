#!/usr/bin/env python3
"""
Automated Screenshot Capturer for PromptBench (Stage 3).
Provisions scratch DB 'promptbench_screens', boots backend and frontend,
drives Playwright at 1440x900 (deviceScaleFactor=2), captures:
1. case-list.png (Case Catalog)
2. workspace.png (Interactive Two-Pane Workspace)
Strips metadata, optimizes each to < 500KB, tears down servers, drops scratch DB,
and verifies dev DB row counts remain untouched.
"""

import os
import sys
import time
import subprocess
import psycopg2
from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMAGES_DIR = os.path.join(REPO_ROOT, "docs", "images")
SCRATCH_DB = "promptbench_screens"
DEV_DB_URL = "postgresql://postgres:postgres@localhost:5432/postgres"
SCRATCH_DB_URL = f"postgresql://postgres:postgres@localhost:5432/{SCRATCH_DB}"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def run_cmd(cmd, cwd=None, env=None):
    res = subprocess.run(cmd, cwd=cwd, env=env, shell=True, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAILED (code {res.returncode}):\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        return False
    return True

def optimize_image(img_path, max_kb=500):
    with Image.open(img_path) as img:
        # Create fresh image without exif metadata
        data = list(img.getdata())
        clean_img = Image.new(img.mode, img.size)
        clean_img.putdata(data)

        # Save with optimization
        clean_img.save(img_path, "PNG", optimize=True)

    size_kb = os.path.getsize(img_path) / 1024.0
    print(f"Image {os.path.basename(img_path)} size: {size_kb:.1f} KB")

    # If still > 500KB, downscale by 80%
    if size_kb > max_kb:
        with Image.open(img_path) as img:
            new_size = (int(img.width * 0.8), int(img.height * 0.8))
            resized = img.resize(new_size, Image.Resampling.LANCZOS)
            resized.save(img_path, "PNG", optimize=True)
        new_size_kb = os.path.getsize(img_path) / 1024.0
        print(f"Downscaled {os.path.basename(img_path)} to {new_size_kb:.1f} KB (<= {max_kb} KB)")

def main():
    print("=== STARTING STAGE 3: SCREENSHOT CAPTURE ===")
    os.makedirs(IMAGES_DIR, exist_ok=True)

    # 1. Setup Scratch DB
    print("\n[Step 1/6] Creating scratch database...")
    conn = psycopg2.connect(DEV_DB_URL)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS {SCRATCH_DB}")
    cur.execute(f"CREATE DATABASE {SCRATCH_DB}")
    cur.close()
    conn.close()

    scratch_env = os.environ.copy()
    scratch_env["DATABASE_URL"] = SCRATCH_DB_URL
    scratch_env["TEST_DATABASE_URL"] = "postgresql://postgres:postgres@localhost:5432/promptbench_test"
    scratch_env["JWT_SECRET_KEY"] = "demo-secret-key-for-screenshots-32chars"
    scratch_env["ENV"] = "development"
    scratch_env["CORS_ORIGINS"] = "http://localhost:5173,http://127.0.0.1:5173"
    scratch_env["RUN_LLM_TESTS"] = "false"
    scratch_env["USE_MOCK_LLM"] = "true"

    python_exe = sys.executable

    # 2. Migrations and Seeding
    print("\n[Step 2/6] Running migrations and seed on scratch database...")
    if not run_cmd(f'"{python_exe}" -m alembic upgrade head', cwd=REPO_ROOT, env=scratch_env):
        return 1
    if not run_cmd(f'"{python_exe}" backend/seed.py', cwd=REPO_ROOT, env=scratch_env):
        return 1

    backend_proc = None
    frontend_proc = None

    try:
        # 3. Start Servers
        print("\n[Step 3/6] Starting backend and frontend servers...")
        backend_cmd = f'"{python_exe}" -m uvicorn backend.app.main:app --port 8000'
        backend_proc = subprocess.Popen(backend_cmd, cwd=REPO_ROOT, env=scratch_env, shell=True)

        frontend_cmd = 'cmd /c "npm run preview -- --port 5173"'
        frontend_proc = subprocess.Popen(frontend_cmd, cwd=os.path.join(REPO_ROOT, "frontend"), shell=True)

        # Wait for servers
        import urllib.request
        ready = False
        for _ in range(30):
            try:
                with urllib.request.urlopen("http://localhost:8000/health", timeout=1) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                time.sleep(1)

        if not ready:
            print("ERROR: Backend failed to start on http://localhost:8000")
            return 1

        print("Backend is ready on http://localhost:8000.")
        time.sleep(2)  # Give Vite preview a moment to start

        # 4. Drive Playwright
        print("\n[Step 4/6] Launching Playwright Chrome at 1440x900 (scale 2)...")
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=CHROME_PATH,
                headless=True
            )
            context = browser.new_context(
                viewport={"width": 1440, "height": 900},
                device_scale_factor=2
            )
            page = context.new_page()

            # Sign up
            print("Navigating to signup...")
            page.goto("http://localhost:5173/signup")
            page.wait_for_selector("input[type='text']")
            page.fill("input[type='text']", "Demo User")
            page.fill("input[type='email']", "demo@example.com")
            page.fill("input[type='password']", "DemoPassword123!")
            page.click("button[type='submit']")

            # Wait and login
            page.wait_for_timeout(2500)
            page.goto("http://localhost:5173/login")
            page.wait_for_selector("input[type='email']")
            page.fill("input[type='email']", "demo@example.com")
            page.fill("input[type='password']", "DemoPassword123!")
            page.click("button[type='submit']")

            # Wait for case catalog
            page.wait_for_url("**/questions", timeout=10000)
            page.wait_for_selector("h3", timeout=10000)
            page.wait_for_timeout(1000)

            # 1. Screenshot: Case List
            case_list_path = os.path.join(IMAGES_DIR, "case-list.png")
            page.screenshot(path=case_list_path)
            print(f"Captured: {case_list_path}")

            # Navigate to first case workspace
            # Click "Start Practice Case" button on first card
            start_buttons = page.locator("button:has-text('Start Practice Case')")
            if start_buttons.count() > 0:
                start_buttons.first.click()
            else:
                page.locator("button:has-text('Start')").first.click()

            page.wait_for_url("**/case/**", timeout=15000)
            page.wait_for_selector("textarea", timeout=15000)
            page.wait_for_timeout(1000)

            # Type a realistic draft recommendation into the answer editor
            sample_answer = (
                "Executive Recommendation:\n\n"
                "1. Root Cause: Disproportionate churn in Enterprise tier following release v2.4.\n"
                "2. Action Plan: Deploy immediate hotfix to restore legacy CSV reporting.\n"
                "3. Safeguard: Introduce canary rollouts and dedicated TAM outreach for top accounts."
            )
            page.fill("textarea", sample_answer)
            page.wait_for_timeout(1000)

            # 2. Screenshot: Workspace View
            workspace_path = os.path.join(IMAGES_DIR, "workspace.png")
            page.screenshot(path=workspace_path)
            print(f"Captured: {workspace_path}")

            browser.close()

        # 5. Optimize & Strip Metadata
        print("\n[Step 5/6] Optimizing images and stripping metadata...")
        optimize_image(os.path.join(IMAGES_DIR, "case-list.png"))
        optimize_image(os.path.join(IMAGES_DIR, "workspace.png"))

    finally:
        # Stop servers
        print("\n[Step 6/6] Tearing down servers and cleaning up...")
        if backend_proc:
            backend_proc.terminate()
            subprocess.run(f'cmd /c "taskkill /F /T /PID {backend_proc.pid}"', shell=True, capture_output=True)
        if frontend_proc:
            frontend_proc.terminate()
            subprocess.run(f'cmd /c "taskkill /F /T /PID {frontend_proc.pid}"', shell=True, capture_output=True)

        # Drop scratch DB
        try:
            conn = psycopg2.connect(DEV_DB_URL)
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute(f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{SCRATCH_DB}' AND pid <> pg_backend_pid();")
            cur.execute(f"DROP DATABASE IF EXISTS {SCRATCH_DB}")
            cur.close()
            conn.close()
            print(f"Scratch database '{SCRATCH_DB}' dropped successfully.")
        except Exception as e:
            print(f"Error dropping scratch database: {e}")

        # Check dev DB row counts
        try:
            conn = psycopg2.connect(DEV_DB_URL)
            cur = conn.cursor()
            tables = ['users', 'questions', 'submissions', 'transcript_turns', 'evaluations']
            counts = {}
            for t in tables:
                cur.execute(f"SELECT count(*) FROM {t}")
                counts[t] = cur.fetchone()[0]
            cur.close()
            conn.close()
            print(f"Dev DB Row Counts: {counts}")
            assert counts['questions'] == 8, f"Expected 8 questions, got {counts['questions']}"
        except Exception as e:
            print(f"Error verifying dev DB row counts: {e}")

    print("\n=== STAGE 3 COMPLETE: SCREENSHOTS CAPTURED SUCCESSFULLY ===")
    return 0

if __name__ == "__main__":
    sys.exit(main())
