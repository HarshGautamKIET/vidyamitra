from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client

from app.database import get_db
from app.models.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.utils.auth import create_access_token, hash_password, verify_password

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: Client = Depends(get_db)):
    existing = db.table("users").select("id").eq("email", payload.email).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(payload.password)
    result = (
        db.table("users")
        .insert({"username": payload.username, "email": payload.email, "password_hash": hashed})
        .execute()
    )
    user = result.data[0]
    return UserResponse(
        id=user["id"],
        username=user["username"],
        email=user["email"],
        created_at=str(user["created_at"]),
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: Client = Depends(get_db)):
    result = db.table("users").select("*").eq("email", payload.email).execute()
    if not result.data:
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    user = result.data[0]
    if not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    token = create_access_token({"sub": user["id"]})
    return TokenResponse(access_token=token)
