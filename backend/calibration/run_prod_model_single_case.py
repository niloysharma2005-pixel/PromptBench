#!/usr/bin/env python3
"""
Single-Case Production Model Calibration Probe.
Evaluates 'sudden-churn-spike' across WEAK, MEDIUM, STRONG on gemini-3.5-flash with JUDGE_RUNS=3.
Appends results to docs/calibration-summary.json under 'production_model_probe'
and updates docs/03-judge-calibration.md.
"""

import os
import sys
import json
import time
import logging
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.app.config import GEMINI_API_KEY, RUN_LLM_TESTS, GEMINI_MODEL
from backend.app.judge_llm import call_judge_ai
from backend.app.llm_client import GeminiClient, set_llm_client
from backend.app.cases import CASES
from backend.calibration.calibration_set import CALIBRATION_CASES

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("prod_calibration_probe")

DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs")
SUMMARY_FILE = os.path.join(DOCS_DIR, "calibration-summary.json")
REPORT_FILE = os.path.join(DOCS_DIR, "03-judge-calibration.md")

def main():
    prod_model = "gemini-3.5-flash"
    case_slug = "sudden-churn-spike"
    judge_runs = 3
    sleep_pacing = 3.0

    print(f"=== Running Production Model Single-Case Calibration Probe ===")
    print(f"Model: {prod_model} | Case: {case_slug} | Runs: {judge_runs} | Sleep: {sleep_pacing}s")

    if not RUN_LLM_TESTS or not GEMINI_API_KEY or "dummy" in GEMINI_API_KEY.lower():
        print("ERROR: Real GEMINI_API_KEY is not configured or RUN_LLM_TESTS is False.")
        return 1

    cases_map = {c["slug"]: c for c in CASES}
    case_data = cases_map.get(case_slug)
    calib_case = next((c for c in CALIBRATION_CASES if c["slug"] == case_slug), None)

    if not case_data or not calib_case:
        print(f"ERROR: Case {case_slug} not found.")
        return 1

    set_llm_client(GeminiClient(model=prod_model))

    tier_results = {}
    for tier in ["weak", "medium", "strong"]:
        print(f"\nEvaluating {case_slug} [{tier.upper()}] across {judge_runs} runs...")
        tier_data = calib_case["tiers"][tier]

        eval_res = call_judge_ai(
            prompt_text=case_data["prompt_text"],
            context_data=case_data["context_data"],
            transcript=tier_data["transcript"],
            final_answer=tier_data["final_answer"],
            ground_truth_notes=case_data["ground_truth_notes"],
            rubric_json=case_data["rubric_json"],
            planted_flaws=case_data.get("planted_flaws"),
            key_findings=case_data.get("key_findings"),
            judge_runs=judge_runs,
            sleep_between_runs=sleep_pacing
        )
        tier_results[tier] = eval_res
        print(f"Result {tier.upper()}: Overall={eval_res['overall_score']}, StdDev={eval_res.get('score_std_dev', 0.0)}")
        time.sleep(sleep_pacing)

    weak_score = tier_results["weak"]["overall_score"]
    medium_score = tier_results["medium"]["overall_score"]
    strong_score = tier_results["strong"]["overall_score"]
    ordering_valid = (weak_score < medium_score < strong_score)
    gap = strong_score - weak_score

    probe_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": prod_model,
        "case_slug": case_slug,
        "judge_runs": judge_runs,
        "weak_score": weak_score,
        "medium_score": medium_score,
        "strong_score": strong_score,
        "ordering_valid": ordering_valid,
        "strong_weak_gap": gap,
        "weak_hallucination": tier_results["weak"]["dimension_scores"].get("hallucination_catching"),
        "medium_hallucination": tier_results["medium"]["dimension_scores"].get("hallucination_catching"),
        "strong_hallucination": tier_results["strong"]["dimension_scores"].get("hallucination_catching"),
        "mean_std_dev": round(sum(tier_results[t].get("score_std_dev", 0.0) for t in tier_results) / 3.0, 2)
    }

    # Append to docs/calibration-summary.json under key 'production_model_probe'
    if os.path.exists(SUMMARY_FILE):
        with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
            summary_json = json.load(f)
    else:
        summary_json = {}

    summary_json["production_model_probe"] = probe_data

    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        json.dump(summary_json, f, indent=2)

    print(f"\nSaved probe data to {SUMMARY_FILE} under key 'production_model_probe'.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
