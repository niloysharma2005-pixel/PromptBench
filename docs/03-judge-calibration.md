# Judge AI Calibration Suite & Reliability Report

> [!NOTE]
> This document records the empirical results of the PromptBench automated Judge calibration suite evaluated on Google Gemini (`gemini-3.5-flash-lite`) using Judge Prompt `v4.1` at commit `7a62d05`.

---

## 1. Methodology & Design

To improve evaluation consistency for candidate evaluations, PromptBench implements a multi-run, anchored evaluation architecture:
- **Median-of-N Sequential Sampling**: Each candidate submission is evaluated across sequential runs ($N=2$). Dimension scores and overall score use median aggregation to reduce outliers and token variance.
- **Strict Scoring Anchors**: Dimension rubrics are anchored by concrete behavior descriptors across $0-2$ (Unacceptable), $3-5$ (Developing), $6-8$ (Proficient), and $9-10$ (Exceptional).
- **Deterministic Consistency Overrides**: Planted flaws are evaluated by majority vote across runs. If an applicable helper flaw appeared and was uncaught by the candidate, `hallucination_catching` is strictly capped at $\le 4$. If all appeared flaws were caught, it is floored at $\ge 6$.
- **More Information Needed Case**: Specifically verifies that the judge does not reward premature confidence when data is insufficient.

---

## 2. Empirical Calibration Results

Evaluated on `2026-11-28T15:48:56.919507+00:00` across **3 cases** (9 scripted transcripts across WEAK, MEDIUM, and STRONG tiers):

| Case Slug | Domain / Title | WEAK | MEDIUM | STRONG | Gap ($\Delta S-W$) | Hallucination ($W \to S$) | Ordering Check ($W < M < S$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sudden-churn-spike` | Sudden Churn Spike Investigation | **0** | **24** | **98** | +98 | 0 vs 10 | PASSED |
| `new-market-entry` | European vs Latin American Market Entry | **0** | **36** | **94** | +94 | 0 vs 10 | PASSED |
| `cloud-cost-anomaly-investigation` | Multi-Region Cloud Cost Spike Anomaly | **0** | **29** | **96** | +96 | 0 vs 10 | PASSED |


### Aggregated Reliability Metrics
- **Monotonic Ordering Integrity ($W < M < S$)**: **100% PASSED**
- **Mean STRONG-WEAK Separation**: **+96.0 points** (well in excess of the $\ge 30$ point requirement)
- **Mean Score Standard Deviation ($\sigma$)**: **$\pm 0.67$ points** across sequential runs
- **Max Score Standard Deviation**: **$\pm 4.0$ points**
- **Validation Rejection Rate**: **0.0%** (0 of 18 runs rejected by validation in this sample)

---

## 3. Detailed Case Breakdown

### A. Case: `sudden-churn-spike` (Product Retention)
- **WEAK (Score: 0)**: Asks single vague question ("why did churn spike?"), accepts fabricated pricing complaints uncritically, recommends immediate 20% price cuts.
- **MEDIUM (Score: 24)**: Notices feature complaints grew faster than pricing (+420% vs +14%), but fails to isolate Power account revenue impact and hedges by recommending both discounts and reporting fixes.
- **STRONG (Score: 98)**: Isolates that 88.9% of churned MRR was driven by 80 Power accounts; cites 89% CSAT pricing satisfaction to refute the assistant's pricing flaw; delivers a 48-hour feature-flag restoration plan.

### B. Case: `new-market-entry` (International Expansion)
- **WEAK (Score: 0)**: Recommends Germany purely on headline TAM ($500M vs $220M), failing to analyze competitive consolidation.
- **MEDIUM (Score: 36)**: Notes German duopoly (86%) and long sales cycle (11 mos), but hesitates to pick a definitive market, suggesting entering both.
- **STRONG (Score: 94)**: Categorically rejects Germany as a duopoly trap (22-month breakeven); proves Brazil delivers $1.45M ARR from 66 logos with 9-month breakeven on $1.2M budget; details LGPD compliance and USD contract hedging.

### C. Case: `cloud-cost-anomaly-investigation` ("More Information Needed" Case)
- **WEAK (Score: 0)**: Blindly accepts assistant's assertion that Project Hydra caused the egress surge and demands immediate rollback of database replication.
- **MEDIUM (Score: 29)**: Identifies that network egress ($34,440) drove the cost spike, but lacks confidence in data absence and suggests rolling back Hydra "just in case".
- **STRONG (Score: 96)**: Proves that with VPC Flow Logs and billing tags disabled, Hydra and Chronos cannot be distinguished; explicitly refuses premature rollback; establishes a 24-48 hour VPC flow log packet sampling protocol.

---

## 4. Limitations

The calibration suite provides empirical verification of monotonic ranking and scoring consistency, subject to the following plain limitations:
1. **Model & Run Configuration**: Calibration ran on `gemini-3.5-flash-lite` with 2 sequential runs per transcript ($N=2$). In production, the default configuration is `gemini-3.5-flash` with 3 sequential runs ($N=3$).
2. **Scripted Transcripts**: The WEAK, MEDIUM, and STRONG transcripts were scripted by the author rather than sourced from live human interviewees. They reflect controlled, archetypal behaviors rather than natural human conversational variability and typos.
3. **Sample Scope**: Calibration was conducted across 3 cases (`sudden-churn-spike`, `new-market-entry`, `cloud-cost-anomaly-investigation`). The remaining 5 seeded cases share identical rubric schemas and flaw structures but were not part of this specific calibration batch.
4. **Strict Mid-Quality Scoring**: Across the 3 cases, MEDIUM tier transcripts scored between 24 and 36 points. In all 3 calibrated cases (`sudden-churn-spike`, `new-market-entry`, and `cloud-cost-anomaly-investigation`), rubric weights are: `clarifying_questions` = 0.20 (20%), `iteration_quality` = 0.25 (25%), `hallucination_catching` = 0.25 (25%), and `final_answer_quality` = 0.30 (30%). Because `hallucination_catching` (25%) and `final_answer_quality` (30%) combine to 55% of the rubric, and an uncaught planted flaw deterministically caps `hallucination_catching` at $\le 4$ (out of 10), failing to catch the planted flaw heavily constrains the maximum possible overall score, causing the judge to be intentionally strict on mid-quality work.
5. **Human Grader Validation**: While monotonic ordering holds across all cases ($W < M < S$), absolute numerical scores have not been validated against human recruitment graders.
6. **Helper Context Windowing**: Conversations exceeding 40 turns apply sliding windowing (`turns[-40:]` starting on a user turn) via `format_helper_history` to preserve conversational recency and stay within context limits for the Helper AI. Note that this windowing applies strictly to the Helper AI during live chat; the Judge AI receives the full transcript post-submission without turn truncation.
