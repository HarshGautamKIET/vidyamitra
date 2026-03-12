from fastapi import APIRouter, Depends, HTTPException
from supabase import Client

from app.database import get_db
from app.models.plan import PlanRequest, TrainingPlan
from app.services import openai_service, supabase_service, youtube_service, pexels_service
from app.utils.auth import get_current_user

router = APIRouter()


@router.post("/generate", response_model=TrainingPlan)
async def generate_plan(
    payload: PlanRequest,
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    # Generate week-by-week plan from GPT-4
    plan_weeks = await openai_service.generate_training_plan(
        payload.job_role, payload.skill_gaps, payload.duration_weeks
    )

    # Enrich each week with YouTube and Pexels resources
    for week in plan_weeks:
        week["youtube_resources"] = await youtube_service.search_videos(week["topic"])
        week["visual_assets"] = await pexels_service.search_images(week["topic"])

    record = await supabase_service.save_training_plan(db, current_user["id"], payload, plan_weeks)
    return record


@router.get("/current", response_model=TrainingPlan)
async def get_current_plan(
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    record = await supabase_service.get_active_plan(db, current_user["id"])
    if not record:
        raise HTTPException(status_code=404, detail="No active training plan found.")
    return record
