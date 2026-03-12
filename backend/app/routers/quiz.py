from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_db
from app.services import openai_service, supabase_service
from app.utils.auth import get_current_user

router = APIRouter()


@router.post("/generate")
async def generate_quiz(
    payload: dict,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    domain = payload.get("domain", "General")
    difficulty = payload.get("difficulty", "intermediate")
    question_count = min(max(int(payload.get("question_count", 10)), 5), 20)

    questions = await openai_service.generate_quiz(domain, difficulty, question_count)
    quiz_id = await supabase_service.create_quiz_session(db, current_user["id"], domain, difficulty, questions)
    return {"quiz_id": quiz_id, "domain": domain, "difficulty": difficulty, "questions": questions}


@router.post("/submit")
async def submit_quiz(
    payload: dict,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    quiz_id = payload.get("quiz_id")
    answers = payload.get("answers", {})
    result = await supabase_service.score_and_save_quiz(db, current_user["id"], quiz_id, answers)
    return result
