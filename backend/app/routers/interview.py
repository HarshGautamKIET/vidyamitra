from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_db
from app.services import openai_service, supabase_service
from app.utils.auth import get_current_user

router = APIRouter()


@router.post("/start")
async def start_interview(
    payload: dict,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    job_role = payload.get("job_role", "Software Engineer")
    experience_level = payload.get("experience_level", "entry")
    total_rounds = int(payload.get("total_rounds", 5))

    question = await openai_service.generate_interview_question(job_role, experience_level, round_number=1)
    session_id = await supabase_service.create_interview_session(
        db, current_user["id"], job_role, experience_level, total_rounds
    )
    return {
        "session_id": session_id,
        "job_role": job_role,
        "current_round": 1,
        "total_rounds": total_rounds,
        "question": question,
    }


@router.post("/answer")
async def submit_answer(
    payload: dict,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    session_id = payload.get("session_id")
    round_num = int(payload.get("round", 1))
    answer = payload.get("answer", "")

    session = await supabase_service.get_interview_session(db, session_id, current_user["id"])
    feedback = await openai_service.evaluate_interview_answer(
        session["job_role"], round_num, answer
    )

    next_question = None
    if round_num < session["total_rounds"]:
        next_question = await openai_service.generate_interview_question(
            session["job_role"], session["experience_level"], round_number=round_num + 1
        )

    await supabase_service.save_interview_round(db, session_id, round_num, answer, feedback)
    return {"session_id": session_id, "round": round_num, "feedback": feedback, "next_question": next_question}


@router.post("/complete")
async def complete_interview(
    payload: dict,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    session_id = payload.get("session_id")
    result = await supabase_service.finalize_interview_session(
        db, session_id, current_user["id"]
    )
    return result
