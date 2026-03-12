from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from supabase import Client

from app.database import get_db
from app.models.resume import ParsedResume
from app.services import openai_service, supabase_service
from app.utils.auth import get_current_user

router = APIRouter()

ALLOWED_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("/parse", response_model=ParsedResume)
async def parse_resume(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported file type. Use PDF or DOCX.")

    content = await file.read()
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="File size exceeds 5 MB limit.")

    # Extract raw text
    raw_text = openai_service.extract_text_from_bytes(content, file.content_type)

    # AI-powered parsing
    parsed = await openai_service.parse_resume(raw_text)

    # Persist to Supabase
    record = await supabase_service.save_resume(db, current_user["id"], parsed, raw_text)
    return record


@router.get("/latest", response_model=ParsedResume)
async def get_latest_resume(
    current_user: dict = Depends(get_current_user),
    db: Client = Depends(get_db),
):
    record = await supabase_service.get_latest_resume(db, current_user["id"])
    if not record:
        raise HTTPException(status_code=404, detail="No resume found for this user.")
    return record
