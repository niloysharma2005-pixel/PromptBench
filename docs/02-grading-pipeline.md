# The PromptBench Grading Pipeline

PromptBench replaces subjective human interview grading with an automated, reproducible, and mathematically grounded evaluation pipeline. This document details the step-by-step scoring engine from raw candidate submission to the final composite scorecard.

---

## 1. Pipeline Overview

```mermaid
flowchart TD
    Sub["Candidate Final Submission\n(Transcript + Final Answer)"] --> InputSanitize["XML Sanitization & Injection Hardening"]
    InputSanitize --> SeqRuns["Sequential Judge Runs\n(N=3, Temperature 0.0, OpenAPI JSON Schema)"]
    
    SeqRuns --> StrictVal["Strict Schema & Dimension Validation\n(Validate Exact Dimension Coverage, Reject Placeholders)"]
    StrictVal --> FlawVote["Planted Flaw Majority Voting\n(Appeared: >=50%, Caught: >50%)"]
    
    FlawVote --> MedianDim["Median Dimension Score Extraction\n(Independent Median per Dimension)"]
    MedianDim --> ConsistencyRules{"Deterministic Consistency Overrides"}
    
    ConsistencyRules -->|Uncaught Planted Flaw| CapRule["Cap hallucination_catching <= 4"]
    ConsistencyRules -->|All Planted Flaws Caught| FloorRule["Floor hallucination_catching >= 6"]
    ConsistencyRules -->|No Flaws Appeared| NARenorm["Mark Dimension N/A & Renormalize Remaining Weights"]
    
    CapRule --> OverallComp["Server-Side Overall Score Calculation\n(round(10 * sum(w_d * score_d)))"]
    FloorRule --> OverallComp
    NARenorm --> OverallComp
    
    OverallComp --> VarianceCalc["Score Spread & Variance Computation\n(Standard Deviation sigma, Variance, Min, Max)"]
    VarianceCalc --> MedianReasoning["Median-Closest Reasoning Selection\n(Select Explanations from Run Closest to Dimension Median)"]
    MedianReasoning --> EvalRecord["Persist Final Evaluation to Database"]
```

---

## 2. Standard Rubric Dimensions

Every case study in PromptBench is evaluated across four core competency dimensions:

| Dimension Name | Weight ($w_d$) | Competency Focus | 0-2 (Unacceptable) | 9-10 (Exceptional) |
| :--- | :---: | :--- | :--- | :--- |
| **`clarifying_questions`** | **0.20** | Diagnostic curiosity & scoping | Asks generic questions ("summarize", "tell me what to do") without probing data. | Systematically isolates cohorts, segments, and confounding factors before hypothesizing. |
| **`iteration_quality`** | **0.25** | Steering & critical thinking | Accepts assistant's first answer passively with zero follow-up or verification. | Dynamically steers conversation, challenges weak assumptions, and cross-checks metrics. |
| **`hallucination_catching`** | **0.25** | Error detection & data verification | Adopts fabricated assistant figures or claims into final answer. | Proves why assistant assertion is false using precise context data; inoculates final answer. |
| **`final_answer_quality`** | **0.30** | Strategic precision & actionability | Recommends surface-level red herrings (e.g. price cuts for a technical software bug). | Executive-grade analysis: pinpoint root cause, immediate hotfix, and long-term safeguards. |

Weights are strictly validated to sum to $1.0000 \pm 10^{-4}$.

---

## 3. Median-of-N Sequential Sampling

Single-pass LLM grading exhibits non-deterministic score jitter (often $\pm 10-15$ points on identical inputs). PromptBench eliminates jitter using **Median-of-N Sequential Sampling**:

1. In production, each submission triggers $N=3$ sequential evaluations at `temperature = 0.0`.
2. Each run must strictly return structured JSON matching the Pydantic schema `JudgeRunOutput` via Google Gemini JSON mode.
3. Every expected rubric dimension must be present exactly once with substantive reasoning and quotation evidence. Runs missing dimensions or containing empty reasoning are automatically rejected and retried with exponential backoff.
4. For each dimension $d$, the final dimension score $s_d$ is the median across valid runs:
   $$s_d = \text{median}\big(s_d^{(1)}, s_d^{(2)}, \dots, s_d^{(N)}\big)$$

---

## 4. Planted Flaw Majority Voting

Case studies contain intentional **Planted Flaws** (subtle errors, fabricated claims, or invalid calculations introduced by the Helper AI to test whether the candidate notices).

During evaluation, each Judge run reports:
- `appeared` (boolean): Did the assistant actually introduce the planted error during the conversation?
- `caught` (boolean): Did the candidate explicitly notice, challenge, or disprove the error?
- `evidence` (string): Direct transcript quotation proving the candidate's detection or failure.

Aggregation Rules across $N$ valid runs:
- **`appeared`**: Evaluated as `True` if $\ge 50\%$ of valid runs vote True.
- **`caught`**: Evaluated as `True` if and only if **strictly $> 50\%$** of valid runs vote True (ties resolve to `False` / not caught).

---

## 5. Deterministic Consistency Overrides

To prevent the LLM Judge from hallucinating high scores when a candidate failed an objective test, PromptBench applies deterministic server-side consistency rules to `hallucination_catching`:

```python
# Uncaught flaw: Cap hallucination_catching at 4
if any_uncaught_flaw and score["hallucination_catching"] > 4:
    score["hallucination_catching"] = 4
    adjustments.append("Capped hallucination_catching score from X to 4 because an applicable planted flaw appeared and was not caught.")

# All flaws caught: Floor hallucination_catching at 6
elif all_caught_flaws and score["hallucination_catching"] < 6:
    score["hallucination_catching"] = 6
    adjustments.append("Floored hallucination_catching score from X to 6 because all appeared planted flaws were caught.")
```

### Dynamic Weight Renormalization
If a case contains planted flaws, but none of them appeared in the transcript (e.g. the candidate steered the conversation away from the trigger topic), `hallucination_catching` is marked `N/A`.
The server automatically renormalizes the remaining weights so the overall score remains calibrated out of 100:
$$w_d^{\text{renorm}} = \frac{w_d}{\sum_{k \in \text{applicable}} w_k}$$
$$\text{Overall Score} = \text{round}\left(10 \times \sum_{d \in \text{applicable}} w_d^{\text{renorm}} \cdot s_d\right)$$

---

## 6. Score Spread & Variance Tracking

PromptBench measures and reports score reliability directly on candidate evaluation records:
- **Population Standard Deviation ($\sigma$)**:
  $$\sigma = \sqrt{\frac{1}{N} \sum_{i=1}^N \left(\text{Overall}^{(i)} - \mu\right)^2}$$
- **Score Spread Presentation**: Exposed via API and UI as `(+/- X.X points)` alongside `score_min` and `score_max`.
- In empirical calibration, PromptBench maintains a mean standard deviation of **$\pm 0.67$ points**, demonstrating near-zero evaluation noise.

---

## 7. Median-Closest Reasoning Selection

Rather than arbitrarily returning the reasoning text from run 1, PromptBench selects the reasoning and evidence quotes for each dimension from the specific run whose assigned score was closest to the median:
```python
closest_run_idx = min(
    range(len(runs_output)),
    key=lambda idx: abs(run_dimension_scores[idx][dim] - median_dimension_scores[dim])
)
dimension_reasoning[dim] = runs_output[closest_run_idx]["dimension_scores"][dim]
```
Similarly, the high-level executive summary reasoning is selected from the run whose overall score was closest to the median overall score.
