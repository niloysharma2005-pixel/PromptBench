import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.app.config import (
    RATE_LIMIT_MESSAGE,
    RATE_LIMIT_SUBMIT,
    DAILY_MESSAGE_LIMIT,
    DAILY_SUBMIT_LIMIT,
    LLM_MODE,
    GEMINI_API_KEY
)
from backend.app.limiter import limiter
from backend.app.db import get_db
from backend.app.models import Submission, Question, TranscriptTurn, Evaluation
from backend.app.schemas import SubmissionCreate, SubmissionResponse, MessageCreate, MessageResponse, SubmitFinal, EvaluationResponse
from backend.app.auth import get_current_user
from backend.app.candidate_llm import call_helper_ai
from backend.app.judge_llm import call_judge_ai
from backend.app.anti_gaming import run_anti_gaming_checks
from backend.app.llm_client import LLMQuotaExceededError, is_quota_error, extract_retry_after

router = APIRouter(prefix="/submissions", tags=["submissions"])
logger = logging.getLogger("submissions")

def format_helper_history(turns: list, max_turns: int = 40) -> list:
    recent = turns[-max_turns:]
    while recent and (getattr(recent[0], "role", None) or (recent[0].get("role") if isinstance(recent[0], dict) else "")) != "user":
        recent = recent[1:]
    return [
        {
            "role": t.role if hasattr(t, "role") else t["role"],
            "content": t.content if hasattr(t, "content") else t["content"]
        }
        for t in recent
    ]

@router.post("", status_code=status.HTTP_201_CREATED)
def create_submission(
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    question = db.query(Question).filter(Question.id == payload.question_id).first()
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )

    # Per-user daily cap check on new submissions
    today_utc_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    user_submissions_today = (
        db.query(Submission)
        .filter(
            Submission.user_id == current_user.id,
            Submission.started_at >= today_utc_start
        )
        .count()
    )
    if isinstance(user_submissions_today, (int, float)) and user_submissions_today >= DAILY_SUBMIT_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily submission limit reached ({DAILY_SUBMIT_LIMIT} submissions/day). Please try again tomorrow."
        )
    
    # Create submission
    submission = Submission(
        user_id=current_user.id,
        question_id=payload.question_id,
        status="in_progress",
        started_at=datetime.now(timezone.utc)
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    
    return {"submission_id": submission.id}

@router.get("/{submission_id}")
def get_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    if submission.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: You do not own this submission"
        )
    
    turns = db.query(TranscriptTurn).filter(
        TranscriptTurn.submission_id == submission.id
    ).order_by(TranscriptTurn.turn_index.asc()).all()

    evaluation = db.query(Evaluation).filter(Evaluation.submission_id == submission.id).first()
    is_mock = False
    if evaluation and isinstance(evaluation.raw_runs_json, dict):
        is_mock = bool(evaluation.raw_runs_json.get("mock", False))
    elif LLM_MODE == "mock":
        is_mock = True

    return {
        "id": submission.id,
        "status": submission.status,
        "final_answer_text": submission.final_answer_text,
        "question_id": submission.question_id,
        "mock": is_mock,
        "question": {
            "id": submission.question.id,
            "title": submission.question.title,
            "category": submission.question.category,
            "difficulty": submission.question.difficulty,
            "prompt_text": submission.question.prompt_text,
            "context_data": submission.question.context_data
        },
        "transcript": [{"role": t.role, "content": t.content} for t in turns]
    }

@router.post("/{submission_id}/message", response_model=MessageResponse)
@limiter.limit(RATE_LIMIT_MESSAGE)
def add_message(
    request: Request,
    submission_id: int,
    payload: MessageCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
        
    # Ownership verification
    if submission.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: You do not own this submission"
        )
        
    # State validation
    if submission.status != "in_progress":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Submission is not in progress"
        )

    # Per-user daily cap on messages
    today_utc_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    user_message_count = (
        db.query(TranscriptTurn)
        .join(Submission, Submission.id == TranscriptTurn.submission_id)
        .filter(
            Submission.user_id == current_user.id,
            TranscriptTurn.role == "user",
            TranscriptTurn.created_at >= today_utc_start
        )
        .count()
    )
    if isinstance(user_message_count, (int, float)) and user_message_count >= DAILY_MESSAGE_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily message limit reached ({DAILY_MESSAGE_LIMIT} messages/day). Please try again tomorrow."
        )

    def _save_turn_with_retry(sub_id: int, role: str, content: str) -> TranscriptTurn:
        try:
            idx = db.query(TranscriptTurn).filter(TranscriptTurn.submission_id == sub_id).count()
            t = TranscriptTurn(
                submission_id=sub_id,
                turn_index=idx,
                role=role,
                content=content,
                created_at=datetime.now(timezone.utc)
            )
            db.add(t)
            db.commit()
            db.refresh(t)
            return t
        except IntegrityError:
            db.rollback()
            idx = db.query(TranscriptTurn).filter(TranscriptTurn.submission_id == sub_id).count()
            t = TranscriptTurn(
                submission_id=sub_id,
                turn_index=idx,
                role=role,
                content=content,
                created_at=datetime.now(timezone.utc)
            )
            db.add(t)
            db.commit()
            db.refresh(t)
            return t

    # Save candidate's message
    user_turn = _save_turn_with_retry(submission.id, "user", payload.message)

    # Fetch all turns for this submission to pass history to helper LLM (capped to last 40 turns, starting with user)
    turns = db.query(TranscriptTurn).filter(
        TranscriptTurn.submission_id == submission.id
    ).order_by(TranscriptTurn.turn_index.asc()).all()
    
    history = format_helper_history(turns, max_turns=40)
    
    try:
        reply = call_helper_ai(
            prompt_text=submission.question.prompt_text,
            context_data=submission.question.context_data,
            history=history,
            planted_flaws=submission.question.planted_flaws
        )
    except Exception as e:
        # If helper LLM fails, rollback the user turn we just added to keep transcript clean
        db.delete(user_turn)
        db.commit()
        logger.error(f"Helper AI call failed for submission {submission_id}: {e}", exc_info=True)
        if is_quota_error(e):
            ra = extract_retry_after(e)
            headers = {"Retry-After": str(ra)} if ra is not None else None
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="The AI service has reached its daily free limit. Please try again later.",
                headers=headers
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Helper AI error: Failed to generate response"
        )

    # Save helper AI's reply
    assistant_turn = _save_turn_with_retry(submission.id, "assistant", reply)
    
    is_mock = (LLM_MODE == "mock" or not GEMINI_API_KEY)
    return {"reply": reply, "mock": is_mock}

@router.post("/{submission_id}/submit", response_model=EvaluationResponse)
@limiter.limit(RATE_LIMIT_SUBMIT)
def submit_answer(
    request: Request,
    submission_id: int,
    payload: SubmitFinal,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
        
    # Ownership check
    if submission.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: You do not own this submission"
        )
        
    # Allowed states: in_progress, evaluation_failed
    if submission.status == "submitted":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Submission has already been evaluated"
        )

    # Per-user daily cap on evaluations
    today_utc_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    completed_submissions_today = (
        db.query(Submission)
        .filter(
            Submission.user_id == current_user.id,
            Submission.submitted_at != None,
            Submission.submitted_at >= today_utc_start,
            Submission.id != submission.id
        )
        .count()
    )
    if isinstance(completed_submissions_today, (int, float)) and completed_submissions_today >= DAILY_SUBMIT_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily submission limit reached ({DAILY_SUBMIT_LIMIT} evaluations/day). Please try again tomorrow."
        )

    # First submission or retry logic
    is_retry = submission.status == "evaluation_failed"
    
    submission.final_answer_text = payload.final_answer_text
    if not is_retry:
        submission.submitted_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(submission)
    
    # Load transcript turns for anti-gaming checks and Judge evaluation
    turns = db.query(TranscriptTurn).filter(
        TranscriptTurn.submission_id == submission.id
    ).order_by(TranscriptTurn.turn_index.asc()).all()
    
    transcript_list = [{"role": turn.role, "content": turn.content} for turn in turns]

    # Run anti-gaming checks (uses original submission times)
    anti_gaming_flags = run_anti_gaming_checks(
        started_at=submission.started_at,
        submitted_at=submission.submitted_at,
        transcript_turns=transcript_list,
        final_answer_text=submission.final_answer_text
    )

    # Call Judge AI
    question = submission.question
    try:
        eval_result = call_judge_ai(
            prompt_text=question.prompt_text,
            context_data=question.context_data,
            transcript=transcript_list,
            final_answer=submission.final_answer_text,
            ground_truth_notes=question.ground_truth_notes,
            rubric_json=question.rubric_json,
            planted_flaws=question.planted_flaws,
            key_findings=question.key_findings,
            red_herrings=question.red_herrings,
            must_include=question.must_include
        )
        
        # Successful evaluation: Create evaluation record, update status to submitted.
        # To avoid duplicates on retry success, delete any existing failed evaluation entries (normally none should exist)
        db.query(Evaluation).filter(Evaluation.submission_id == submission.id).delete()
        
        is_mock = bool(eval_result.get("mock", False) or (LLM_MODE == "mock"))

        raw_runs_payload = {
            "runs": eval_result.get("raw_runs"),
            "adjustments": eval_result.get("adjustments", []),
            "mock": is_mock,
            "score_spread": {
                "std_dev": eval_result.get("score_std_dev", 0.0),
                "min": eval_result.get("score_min"),
                "max": eval_result.get("score_max"),
                "variance": eval_result.get("score_variance", 0.0)
            }
        }

        evaluation = Evaluation(
            submission_id=submission.id,
            overall_score=eval_result["overall_score"],
            dimension_scores_json=eval_result["dimension_scores"],
            dimension_reasoning_json=eval_result.get("dimension_reasoning"),
            flaw_results_json=eval_result.get("flaw_results"),
            raw_runs_json=raw_runs_payload,
            judge_reasoning=eval_result["reasoning"],
            anti_gaming_flags=anti_gaming_flags,
            model=eval_result.get("model"),
            prompt_version=eval_result.get("prompt_version"),
            judge_runs=eval_result.get("judge_runs"),
            score_variance=eval_result.get("score_variance"),
            created_at=datetime.now(timezone.utc)
        )
        db.add(evaluation)
        submission.status = "submitted"
        db.commit()
        db.refresh(evaluation)
        
        # Populate response schema fields
        # Note: mapping JSON data correctly to returning structure
        return EvaluationResponse(
            id=evaluation.id,
            submission_id=submission.id,
            overall_score=evaluation.overall_score,
            dimension_scores_json=evaluation.dimension_scores_json,
            dimension_reasoning_json=evaluation.dimension_reasoning_json,
            flaw_results_json=evaluation.flaw_results_json,
            judge_reasoning=evaluation.judge_reasoning,
            anti_gaming_flags=evaluation.anti_gaming_flags,
            model=evaluation.model,
            mock=is_mock,
            prompt_version=evaluation.prompt_version,
            judge_runs=evaluation.judge_runs,
            score_variance=evaluation.score_variance,
            score_std_dev=eval_result.get("score_std_dev"),
            score_min=eval_result.get("score_min"),
            score_max=eval_result.get("score_max"),
            created_at=evaluation.created_at,
            question_title=question.title,
            question_difficulty=question.difficulty,
            question_category=question.category,
            final_answer_text=submission.final_answer_text,
            transcript=[
                {"role": t.role, "content": t.content, "created_at": t.created_at}
                for t in turns
            ]
        )
    except Exception as e:
        logger.error(f"Judge evaluation failed for submission {submission_id}: {str(e)}", exc_info=True)
        if is_quota_error(e):
            submission.status = "in_progress"
            db.query(Evaluation).filter(Evaluation.submission_id == submission.id).delete()
            db.commit()
            ra = extract_retry_after(e)
            headers = {"Retry-After": str(ra)} if ra is not None else None
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="The AI service has reached its daily free limit. Please try again later.",
                headers=headers
            )

        # Transition to evaluation_failed
        submission.status = "evaluation_failed"
        db.commit()
        
        # Safe user-facing error message
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="We couldn't evaluate your response right now. Please try again."
        )
