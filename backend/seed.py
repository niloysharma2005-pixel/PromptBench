import os
import sys

# Ensure backend directory is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.db import engine, SessionLocal
from backend.app.models import Question
from backend.app.cases import CASES

def seed_database(db=None):
    is_local_session = False
    if db is None:
        db = SessionLocal()
        is_local_session = True

    try:
        print("Upserting questions by slug...")
        for q_data in CASES:
            slug = q_data["slug"]
            existing = db.query(Question).filter(Question.slug == slug).first()
            if not existing:
                existing = db.query(Question).filter(Question.title == q_data["title"]).first()

            if existing:
                existing.slug = slug
                existing.title = q_data["title"]
                existing.category = q_data["category"]
                existing.difficulty = q_data["difficulty"]
                existing.prompt_text = q_data["prompt_text"]
                existing.context_data = q_data["context_data"]
                existing.ground_truth_notes = q_data["ground_truth_notes"]
                existing.rubric_json = q_data["rubric_json"]
                existing.summary = q_data.get("summary")
                existing.planted_flaws = q_data.get("planted_flaws")
                existing.key_findings = q_data.get("key_findings")
                existing.red_herrings = q_data.get("red_herrings")
                existing.must_include = q_data.get("must_include")
                existing.reveal_text = q_data.get("reveal_text")
            else:
                new_q = Question(**q_data)
                db.add(new_q)

        db.commit()
        print(f"Database seeded successfully with {len(CASES)} questions (upserted by slug)!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        if is_local_session:
            db.close()

if __name__ == "__main__":
    seed_database()
