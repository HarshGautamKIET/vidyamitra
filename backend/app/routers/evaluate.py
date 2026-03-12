from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_db
from app.models.skill import EvaluationRequest, SkillGapResponse
from app.services import openai_service, supabase_service
from app.utils.auth import get_current_user

router = APIRouter()


@router.post("/skills", response_model=SkillGapResponse)
async def evaluate_skills(
    payload: EvaluationRequest,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    result = await openai_service.evaluate_skills(payload.job_role, payload.user_skills)
    record = await supabase_service.save_evaluation(db, current_user["id"], payload, result)
    return record
