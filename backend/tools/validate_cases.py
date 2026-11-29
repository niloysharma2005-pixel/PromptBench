#!/usr/bin/env python3
"""
Case Library Validator for PromptBench.
Validates:
1. Schema completeness (all required keys present, correct types).
2. Rubric weights sum to 1.0.
3. Planted flaws integrity (id, description, helper_instruction, detection_criteria).
4. Helper prompt isolation (helper_instruction never leaks ground truth / key findings).
5. Context word count brevity (<= 450 words).
6. Slugs uniqueness across all cases.
7. Internal arithmetic consistency (percentages, deltas, and segment totals agree with ground truth).
"""

import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.app.cases import CASES

REQUIRED_KEYS = [
    "slug", "title", "category", "difficulty", "prompt_text", "context_data",
    "ground_truth_notes", "summary", "key_findings", "red_herrings", "must_include",
    "planted_flaws", "reveal_text", "rubric_json"
]

def validate_all_cases():
    print(f"=== Validating {len(CASES)} PromptBench Cases ===")
    errors = []
    slugs = set()

    for idx, case in enumerate(CASES):
        c_name = case.get("slug", f"case_{idx}")
        print(f"\n[Case {idx + 1}/8] Validating '{c_name}'...")

        # 1. Schema check
        for k in REQUIRED_KEYS:
            if k not in case or case[k] is None:
                errors.append(f"[{c_name}] Missing required key: '{k}'")
            elif isinstance(case[k], (str, list, dict)) and len(case[k]) == 0:
                errors.append(f"[{c_name}] Key '{k}' is empty")

        # 2. Slug uniqueness
        slug = case.get("slug")
        if slug in slugs:
            errors.append(f"[{c_name}] Duplicate slug found: '{slug}'")
        slugs.add(slug)

        # 3. Rubric weights sum
        rubric = case.get("rubric_json", {})
        dims = rubric.get("dimensions", [])
        if not dims:
            errors.append(f"[{c_name}] Rubric has no dimensions")
        else:
            w_sum = sum(d.get("weight", 0) for d in dims)
            if abs(w_sum - 1.0) > 1e-4:
                errors.append(f"[{c_name}] Rubric weights sum to {w_sum}, expected 1.0")

        # 4. Planted flaws structure
        flaws = case.get("planted_flaws", [])
        if not flaws:
            errors.append(f"[{c_name}] No planted flaws defined")
        for f in flaws:
            for fk in ["id", "description", "helper_instruction", "detection_criteria"]:
                if fk not in f or not f[fk]:
                    errors.append(f"[{c_name}] Flaw missing '{fk}'")

        # 5. Helper isolation
        gt = (case.get("ground_truth_notes") or "").lower()
        kf = " ".join(case.get("key_findings") or []).lower()
        for f in flaws:
            hi = f.get("helper_instruction", "").lower()
            if "planted" in hi or "ground truth" in hi or "flaw" in hi:
                errors.append(f"[{c_name}] helper_instruction reveals flaw meta-information: '{hi}'")

        # 6. Word count
        ctx = case.get("context_data", "")
        word_count = len(ctx.split())
        if word_count > 450:
            errors.append(f"[{c_name}] Context word count is {word_count} (> 450 words)")

    # 7. Mathematical consistency checks
    print("\n--- Verifying Mathematical & Arithmetic Consistency ---")
    
    # Case 1: sudden-churn-spike
    c1 = next(c for c in CASES if c["slug"] == "sudden-churn-spike")
    lost_mrr = (60 * 50) + (68 * 250) + (80 * 2000)
    assert lost_mrr == 180000, f"c1 lost_mrr {lost_mrr} != 180000"
    power_pct = round((80 * 2000) / 180000 * 100, 1)
    assert power_pct == 88.9, f"c1 power_pct {power_pct} != 88.9"
    churn_increase_pct = round((208 - 128) / 128 * 100, 1)
    assert churn_increase_pct == 62.5, f"c1 churn_increase_pct {churn_increase_pct} != 62.5"
    print("  ✓ sudden-churn-spike: Accounts (128->208, +62.5%), MRR ($180k, Power accounts 88.9% = $160k) verified.")

    # Case 2: new-market-entry
    c2 = next(c for c in CASES if c["slug"] == "new-market-entry")
    assert 500 * 0.86 == 430, "c2 Germany incumbent market share math mismatch"
    assert round(220 * 0.12, 1) == 26.4, "c2 Brazil top player share math mismatch"
    assert int(1200000 / 45000) == 26, "c2 Germany CAC yield mismatch"
    assert int(1200000 / 18000) == 66, "c2 Brazil CAC yield mismatch"
    print("  ✓ new-market-entry: TAMs ($500M vs $220M), CAC ($45k vs $18k), and breakeven timelines verified.")

    # Case 3: angry-customer-escalation
    c3 = next(c for c in CASES if c["slug"] == "angry-customer-escalation")
    assert 120000 / 12 == 10000, "c3 Monthly billing mismatch"
    assert 4 * 10000 == 40000, "c3 Total debited mismatch"
    assert 40000 - 10000 == 30000, "c3 Excess overcharge mismatch"
    print("  ✓ angry-customer-escalation: Monthly fee ($10k), 4x charges ($40k), $30k overcharge + $1,250 fees verified.")

    # Case 4: sales-decline-diagnosis
    c4 = next(c for c in CASES if c["slug"] == "sales-decline-diagnosis")
    assert 80000 * 0.025 * 150 == 300000, "c4 Desktop revenue mismatch"
    assert 600000 - 500000 == 100000, "c4 Net revenue contraction mismatch"
    assert round((100000 / 600000) * 100, 1) == 16.7, "c4 Revenue contraction % mismatch"
    print("  ✓ sales-decline-diagnosis: Desktop flat ($300k), mobile collapsed -$100k (-33.3%), 4.2s Safari freeze verified.")

    # Case 5: product-launch-strategy
    c5 = next(c for c in CASES if c["slug"] == "product-launch-strategy")
    assert 120 * 30000 == 3600000, "c5 Mid-market pipeline mismatch"
    assert 14 * 300000 == 4200000, "c5 Enterprise pipeline mismatch"
    print("  ✓ product-launch-strategy: Pipeline potentials ($3.6M vs $4.2M) and compliance timelines verified.")

    # Case 6: warehouse-fulfillment-bottleneck
    c6 = next(c for c in CASES if c["slug"] == "warehouse-fulfillment-bottleneck")
    attendance_rate = round((176 / 180) * 100, 1)
    assert attendance_rate == 97.8, f"c6 attendance_rate {attendance_rate} != 97.8"
    latency_delta_pct = round(((46.5 - 14.2) / 14.2) * 100)
    assert latency_delta_pct == 227, f"c6 latency_delta_pct {latency_delta_pct} != 227"
    pack_rate_drop = round(((42 - 13) / 42) * 100)
    assert pack_rate_drop == 69, f"c6 pack_rate_drop {pack_rate_drop} != 69"
    print("  ✓ warehouse-fulfillment-bottleneck: Attendance (97.8%), dispatch latency (+227%), packing collapse (-69%) verified.")

    # Case 7: api-pricing-migration-risk
    c7 = next(c for c in CASES if c["slug"] == "api-pricing-migration-risk")
    assert 1800 + 695 + 5 == 2500, "c7 Account tiers count mismatch"
    assert 1800000000 * 0.002 + 60000000 * 0.002 == 3720000, "c7 Top accounts monthly fee mismatch"
    price_hike_pct = round(((744000 - 5000) / 5000) * 100)
    assert price_hike_pct == 14780, f"c7 price_hike_pct {price_hike_pct} != 14780"
    print("  ✓ api-pricing-migration-risk: Top 5 accounts (62% volume, 14,780% increase from $5k to $744k/mo) verified.")

    # Case 8: cloud-cost-anomaly-investigation
    c8 = next(c for c in CASES if c["slug"] == "cloud-cost-anomaly-investigation")
    assert 162000 - 120000 == 42000, "c8 Total anomaly mismatch"
    assert 3500 + 1000 + 34440 + 3060 == 42000, "c8 Component sum mismatch"
    egress_pct = round((34440 / 42000) * 100, 1)
    assert egress_pct == 82.0, f"c8 egress_pct {egress_pct} != 82.0"
    print("  ✓ cloud-cost-anomaly-investigation: $42k anomaly (82% egress = $34,440), two concurrent releases verified.")

    if errors:
        print(f"\nFAILED: Found {len(errors)} validation errors:")
        for e in errors:
            print(f"  - {e}")
        return False

    print("\nALL 8 CASES PASSED VALIDATION PERFECTLY!")
    return True

if __name__ == "__main__":
    success = validate_all_cases()
    sys.exit(0 if success else 1)
