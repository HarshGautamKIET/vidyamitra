from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_db
from app.services import supabase_service
from app.utils.auth import get_current_user

router = APIRouter()


@router.get("/")
async def get_progress(
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    return await supabase_service.get_progress_summary(db, current_user["id"])
