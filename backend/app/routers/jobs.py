from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_db
from app.services import openai_service, supabase_service
from app.utils.auth import get_current_user

router = APIRouter()


@router.get("/recommend")
async def recommend_jobs(
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    latest_eval = await supabase_service.get_latest_evaluation(db, current_user["id"])
    user_skills = latest_eval.get("matched_skills", []) if latest_eval else []
    recommendations = await openai_service.recommend_jobs(user_skills)
    return {"recommended_roles": recommendations}
