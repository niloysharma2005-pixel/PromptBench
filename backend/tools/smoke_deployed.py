#!/usr/bin/env python3
"""
Post-Deployment Smoke Verification Script for PromptBench (Stage 4).
Performs non-destructive end-to-end checks against a live deployed or local backend:
1. GET /health: verifies HTTP 200 and database connectivity ("database": "connected").
2. OPTIONS /api/questions: verifies CORS preflight returns matching Access-Control-Allow-Origin.
3. POST /api/auth/signup: registers a unique throwaway user.
4. POST /api/auth/login: logs in and acquires a valid JWT token.
5. GET /api/questions: verifies access to all 8 seeded case studies.
Makes ZERO LLM calls. Exits non-zero with a clear error on any failure.
"""

import sys
import uuid
import time
import argparse
import requests

def check_health(base_url: str, session: requests.Session, timeout: float = 10.0) -> dict:
    url = f"{base_url.rstrip('/')}/health"
    try:
        resp = session.get(url, timeout=timeout)
    except requests.RequestException as e:
        raise RuntimeError(f"Failed to connect to health endpoint at {url}: {e}")

    if resp.status_code != 200:
        raise RuntimeError(f"Health check failed with status code {resp.status_code}: {resp.text}")

    try:
        data = resp.json()
    except Exception:
        raise RuntimeError(f"Health check did not return valid JSON: {resp.text}")

    if data.get("status") != "ok" or data.get("database") != "connected":
        raise RuntimeError(f"Health check indicates degraded system: {data}")

    return data

def check_cors_preflight(base_url: str, origin: str, session: requests.Session, timeout: float = 10.0) -> str:
    url = f"{base_url.rstrip('/')}/api/questions"
    headers = {
        "Origin": origin,
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "Authorization,Content-Type"
    }
    try:
        resp = session.options(url, headers=headers, timeout=timeout)
    except requests.RequestException as e:
        raise RuntimeError(f"CORS preflight request to {url} failed: {e}")

    if resp.status_code not in (200, 204):
        raise RuntimeError(f"CORS preflight failed with HTTP {resp.status_code}: {resp.text}")

    allow_origin = resp.headers.get("access-control-allow-origin", "")
    if allow_origin != "*" and allow_origin.rstrip("/") != origin.rstrip("/"):
        raise RuntimeError(
            f"CORS preflight rejected origin '{origin}'. "
            f"Access-Control-Allow-Origin returned: '{allow_origin}'"
        )

    return allow_origin

def register_and_login_throwaway_user(base_url: str, session: requests.Session, timeout: float = 10.0) -> tuple:
    uid = uuid.uuid4().hex[:8]
    email = f"smoke_test_{int(time.time())}_{uid}@example.com"
    password = f"SmokePass_{uid}_123!"
    name = f"Smoke Tester {uid}"

    # 1. Signup
    signup_url = f"{base_url.rstrip('/')}/api/auth/signup"
    signup_payload = {"name": name, "email": email, "password": password}
    try:
        signup_resp = session.post(signup_url, json=signup_payload, timeout=timeout)
    except requests.RequestException as e:
        raise RuntimeError(f"Signup request to {signup_url} failed: {e}")

    if signup_resp.status_code not in (200, 201):
        raise RuntimeError(f"User registration failed with status {signup_resp.status_code}: {signup_resp.text}")

    # 2. Login
    login_url = f"{base_url.rstrip('/')}/api/auth/login"
    login_payload = {"email": email, "password": password}
    try:
        login_resp = session.post(login_url, json=login_payload, timeout=timeout)
    except requests.RequestException as e:
        raise RuntimeError(f"Login request to {login_url} failed: {e}")

    if login_resp.status_code != 200:
        raise RuntimeError(f"User login failed with status {login_resp.status_code}: {login_resp.text}")

    login_data = login_resp.json()
    token = login_data.get("token") or login_data.get("access_token")
    if not token:
        raise RuntimeError(f"No auth token returned in login response: {login_data}")

    return email, token

def check_questions_count(base_url: str, token: str, session: requests.Session, timeout: float = 10.0, expected_count: int = 8) -> list:
    url = f"{base_url.rstrip('/')}/api/questions"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        resp = session.get(url, headers=headers, timeout=timeout)
    except requests.RequestException as e:
        raise RuntimeError(f"Questions request to {url} failed: {e}")

    if resp.status_code != 200:
        raise RuntimeError(f"Questions listing failed with status {resp.status_code}: {resp.text}")

    try:
        questions = resp.json()
    except Exception:
        raise RuntimeError(f"Questions response is not valid JSON: {resp.text}")

    if not isinstance(questions, list):
        raise RuntimeError(f"Expected questions list, got {type(questions).__name__}")

    if len(questions) != expected_count:
        raise RuntimeError(f"Expected {expected_count} case studies, found {len(questions)}")

    return questions

def run_smoke_test(base_url: str, origin: str = "https://promptbench.vercel.app", timeout: float = 10.0, session: requests.Session = None) -> bool:
    print(f"=== Running PromptBench Post-Deploy Smoke Verification ===")
    print(f"Target Base URL: {base_url}")
    print(f"CORS Origin:     {origin}")
    print(f"Request Timeout: {timeout}s\n")

    s = session or requests.Session()

    # Step 1: Health
    print("[1/4] Checking system health and database connectivity...")
    health = check_health(base_url, s, timeout)
    print(f"      ✓ Health OK: status='{health.get('status')}', database='{health.get('database')}'")

    # Step 2: CORS Preflight
    print(f"[2/4] Testing CORS preflight from origin '{origin}'...")
    allow_origin = check_cors_preflight(base_url, origin, s, timeout)
    print(f"      ✓ CORS OK: Access-Control-Allow-Origin='{allow_origin}'")

    # Step 3: Auth Signup & Login
    print("[3/4] Registering and authenticating throwaway smoke test user...")
    email, token = register_and_login_throwaway_user(base_url, s, timeout)
    print(f"      ✓ Auth OK: Registered & logged in {email}")

    # Step 4: Questions Listing
    print("[4/4] Verifying case study catalog count (expects 8 cases)...")
    questions = check_questions_count(base_url, token, s, timeout, expected_count=8)
    slugs = [q.get("slug") for q in questions if isinstance(q, dict)]
    print(f"      ✓ Catalog OK: Found {len(questions)} cases: {', '.join(slugs[:3])}...")

    print("\nSUCCESS: All post-deployment smoke verification checks passed 100%!")
    return True

def main():
    parser = argparse.ArgumentParser(description="PromptBench Post-Deployment Smoke Test")
    parser.add_argument("base_url", help="Base URL of the deployed FastAPI backend (e.g. https://promptbench-api.onrender.com)")
    parser.add_argument("--origin", default="https://promptbench.vercel.app", help="Frontend origin for CORS preflight testing")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP request timeout in seconds (default: 10.0)")

    args = parser.parse_args()

    try:
        run_smoke_test(base_url=args.base_url, origin=args.origin, timeout=args.timeout)
        return 0
    except Exception as e:
        print(f"\nSMOKE VERIFICATION FAILED: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
