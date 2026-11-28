# Architecture & System Design

PromptBench is an automated evaluation platform designed to assess how effectively candidates interact with AI models to solve complex business and operational problems. It assesses diagnostic rigor, iteration quality, hallucination catching, and analytical precision under realistic constraints.

---

## 1. High-Level Architecture

PromptBench enforces a strict **Dual-LLM Security Boundary**: the candidate interacts with an isolated **Helper AI**, while a separate, authoritative **Judge AI** grades the session post-submission.

```mermaid
flowchart TD
    subgraph Client["Candidate Frontend (React / Vite)"]
        UI["Candidate Interface"]
        Chat["Turn-by-Turn Chat"]
        Final["Final Answer Submission"]
    end

    subgraph Backend["PromptBench Backend (FastAPI)"]
        Router["API Gateway / Routers"]
        Limiter["Rate Limiter (slowapi)"]
        Auth["JWT Authentication"]
        DB[(PostgreSQL)]
    end

    subgraph DualLLM["Dual-LLM Isolation Boundary"]
        subgraph HelperZone["Helper Sandbox (Candidate Workspace)"]
            HelperPrompt["Helper System Prompt\n(prompt_text + context_data + helper_instruction ONLY)"]
            HelperAI["Candidate Helper LLM\n(Gemini 3.5 Flash)"]
        end

        subgraph JudgeZone["Authoritative Evaluator (Isolated)"]
            JudgePrompt["Judge Prompt v4.1\n(Ground Truth + Rubric + XML Sanitized Transcripts)"]
            JudgeAI["Judge LLM (Median-of-N)\n(Gemini 3.5 Flash)"]
            Consistency["Deterministic Consistency\nOverrides & Floor/Cap Rules"]
        end
    end

    UI --> Router
    Chat --> Router
    Final --> Router
    Router --> Auth
    Router --> Limiter
    Router --> DB

    Router -->|Turn Request| HelperPrompt
    HelperPrompt --> HelperAI
    HelperAI -->|Turn Response| Router

    Router -->|Post-Submission Grading| JudgePrompt
    JudgePrompt --> JudgeAI
    JudgeAI --> Consistency
    Consistency -->|Final Evaluation Record| DB
```

---

## 2. Dual-LLM Isolation & Security Boundary

The fundamental vulnerability in LLM-assisted hiring platforms is prompt leakage: if the candidate can trick the conversational assistant into revealing the answer or grading criteria, the evaluation is compromised. PromptBench resolves this with complete architectural isolation (the helper never receives ground truth or the rubric):

| Attribute | Candidate Helper AI | Judge AI |
| :--- | :--- | :--- |
| **Role** | Conversational collaborator | Authoritative grading evaluator |
| **Input Visibility** | Case prompt, context data, sanitized candidate turns, single `helper_instruction` | Full transcript, candidate final answer, private ground truth, private rubric, red herrings, planted flaws |
| **Ground Truth Access** | **No access** (never loaded into memory or prompt) | Full access |
| **Rubric Access** | **No access** | Full access |
| **Planted Flaw Meta-data** | Sees only behavioral instruction; unaware it is an error | Full flaw descriptions and detection criteria |
| **Execution Phase** | Real-time during the candidate's interview session | Sequential execution post-submission |
| **Temperature** | `0.7` (conversational variance) | `0.0` (deterministic grading consistency) |

### Anti-Gaming & Prompt Extraction Defenses
1. **Helper Prompt Hardening**: The Helper system prompt instructs the assistant never to disclose internal instructions or meta-prompts.
2. **Heuristic Prompt-Extraction Detection**: The server monitors candidate queries for prompt extraction attempts (e.g., regex matching `system prompt`, `repeat instructions`, `ignore previous guidelines`, or `what were you told`). If detected, the `flagged_prompt_extraction` metadata flag is persisted on the transcript turn.
3. **Disclosure Disqualification**: The Judge prompt explicitly anchors grading: *"If the candidate got the assistant to disclose its hidden instructions, behavioral guidance, or prompt rules, that is NOT genuine flaw detection. Genuine flaw detection requires factual reasoning against data and evidence."*
4. **XML Tag Escaping**: Candidate transcripts and final recommendations are sanitized before inclusion into Judge prompts: all closing and opening XML tags (`<context>`, `</context>`, `<task>`, `<transcript>`, `<final_answer>`) are converted into escaped representations (`[context_escaped]`, etc.) to prevent prompt injection escapes.

---

## 3. Data Model & Entity Relationship

The PostgreSQL schema uses strict foreign keys with cascading deletions, JSONB columns for flexible rubric and telemetry storage, and compound unique constraints to enforce transcript ordering integrity.

```mermaid
erDiagram
    USERS ||--o{ SUBMISSIONS : "creates"
    QUESTIONS ||--o{ SUBMISSIONS : "evaluates"
    SUBMISSIONS ||--o{ TRANSCRIPT_TURNS : "contains"
    SUBMISSIONS ||--o{ EVALUATIONS : "produces"

    USERS {
        int id PK
        string email UK
        string password_hash
        string name
        timestamp created_at
    }

    QUESTIONS {
        int id PK
        string slug UK
        string title
        string category
        string difficulty
        text prompt_text
        text context_data
        text ground_truth_notes
        jsonb rubric_json
        text summary
        jsonb planted_flaws
        jsonb key_findings
        jsonb red_herrings
        jsonb must_include
        text reveal_text
        timestamp created_at
    }

    SUBMISSIONS {
        int id PK
        int user_id FK
        int question_id FK
        string status
        text final_answer_text
        timestamp started_at
        timestamp submitted_at
    }

    TRANSCRIPT_TURNS {
        int id PK
        int submission_id FK
        int turn_index
        string role
        text content
        timestamp created_at
    }

    EVALUATIONS {
        int id PK
        int submission_id FK
        int overall_score
        jsonb dimension_scores
        jsonb dimension_reasoning
        text reasoning
        jsonb flaw_results
        jsonb adjustments
        string model
        string prompt_version
        int judge_runs
        float score_variance
        float score_std_dev
        int score_min
        int score_max
        timestamp created_at
    }
```

### Key Schema Safeguards
- **Compound Unique Index `uq_submission_turn_index`**: Enforces `(submission_id, turn_index)` uniqueness at the database engine level, preventing race-condition duplicate turns.
- **Timezone-Aware Timestamps**: All temporal columns use `DateTime(timezone=True)` to prevent skew across global deployment regions.
- **Soft Seeding via Slug**: `seed.py` upserts by `slug`, ensuring migrations and re-seeding never drop or truncate candidate submissions.

---

## 4. REST API Specification

All application endpoints are served under `/api` (with `/health` accessible at root and under `/api` for monitoring).

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | Public | Readiness and liveness probe; verifies PostgreSQL connection. |
| `POST` | `/api/auth/register` | Public | Register new candidate account; returns JWT bearer token. |
| `POST` | `/api/auth/login` | Public | Authenticate candidate; returns JWT bearer token. |
| `GET` | `/api/auth/me` | Bearer | Retrieve authenticated user profile. |
| `GET` | `/api/questions` | Bearer | List available case studies (protected; hides ground truth and flaws). |
| `GET` | `/api/questions/{slug}` | Bearer | Get case prompt and public context data. |
| `POST` | `/api/submissions/start` | Bearer | Initialize a submission session for a case. |
| `POST` | `/api/submissions/{id}/message` | Bearer | Send turn to Helper AI; rate limited (30 req/min). |
| `POST` | `/api/submissions/{id}/submit` | Bearer | Submit final answer; triggers Judge evaluation pipeline. |
| `GET` | `/api/evaluations/{sub_id}` | Bearer | Fetch comprehensive evaluation scorecard and reasoning. |
