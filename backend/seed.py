import os
import sys
import json
import re

# Ensure backend directory is in python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(backend_dir)
sys.path.append(root_dir)

from backend.app.db import engine, SessionLocal, Base
from backend.app.models import Question
from backend.app.cases import CASES, DEFAULT_RUBRIC

def seed_database(db=None, clear_existing: bool = False):
    is_local_session = False
    if db is None:
        db = SessionLocal()
        is_local_session = True

    try:
        if clear_existing:
            print("Clearing existing questions...")
            db.query(Question).delete()
            db.commit()

        # 1. Upsert curated cases from CASES (by slug / title)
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
        print(f"Curated questions seeded/upserted successfully ({len(CASES)} cases)!")

        # 2. Automatically read backend/generated_questions.json if present
        generated_json_path = os.path.join(backend_dir, "generated_questions.json")
        if os.path.exists(generated_json_path):
            print(f"Reading additional questions from: {generated_json_path}")
            try:
                with open(generated_json_path, "r", encoding="utf-8") as f:
                    generated_cases = json.load(f)

                existing_by_title = {q.title: q for q in db.query(Question).all()}
                existing_slugs = {q.slug for q in existing_by_title.values() if q.slug}

                additional_seeded = 0
                for item in generated_cases:
                    title = item.get("title", "").strip()
                    if not title:
                        continue
                    normalized_difficulty = (item.get("difficulty") or "medium").strip().lower()
                    if title in existing_by_title:
                        existing_q = existing_by_title[title]
                        if (existing_q.difficulty or "").strip().lower() != normalized_difficulty:
                            existing_q.difficulty = normalized_difficulty
                        continue

                    base_slug = item.get("slug") or re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:50]
                    slug = base_slug
                    counter = 1
                    while slug in existing_slugs:
                        slug = f"{base_slug}-{counter}"
                        counter += 1

                    question_obj = Question(
                        slug=slug,
                        title=title,
                        category=item.get("category", "data_diagnosis"),
                        difficulty=normalized_difficulty,
                        prompt_text=item.get("prompt_text", ""),
                        context_data=item.get("context_data", ""),
                        ground_truth_notes=item.get("ground_truth_notes", ""),
                        rubric_json=item.get("rubric_json") or DEFAULT_RUBRIC,
                        summary=item.get("summary"),
                        planted_flaws=item.get("planted_flaws"),
                        key_findings=item.get("key_findings"),
                        red_herrings=item.get("red_herrings"),
                        must_include=item.get("must_include"),
                        reveal_text=item.get("reveal_text"),
                    )
                    db.add(question_obj)
                    existing_by_title[title] = question_obj
                    existing_slugs.add(slug)
                    additional_seeded += 1

                db.commit()
                print(f"Successfully seeded {additional_seeded} additional questions from generated_questions.json.")
            except Exception as e:
                print(f"Warning: Could not process generated_questions.json: {e}")
        else:
            print("No backend/generated_questions.json found. Skipping additional questions.")

        # 3. Backfill slugs for any legacy questions without a slug
        unslugged = db.query(Question).filter(Question.slug.is_(None)).all()
        if unslugged:
            existing_slugs = {row[0] for row in db.query(Question.slug).filter(Question.slug.isnot(None)).all()}
            for q in unslugged:
                base_slug = re.sub(r'[^a-z0-9]+', '-', q.title.lower()).strip('-')[:50]
                slug = base_slug
                counter = 1
                while slug in existing_slugs:
                    slug = f"{base_slug}-{counter}"
                    counter += 1
                q.slug = slug
                existing_slugs.add(slug)
            db.commit()
            print(f"Backfilled slugs for {len(unslugged)} existing questions.")

        total_questions = db.query(Question).count()
        print(f"Database seeding complete! Total questions in database: {total_questions}")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        if is_local_session:
            db.close()

if __name__ == "__main__":
    clear_flag = "--clear" in sys.argv
    seed_database(clear_existing=clear_flag)
