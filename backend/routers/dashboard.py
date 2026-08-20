from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from backend.models.database import get_db, User, ChatSession, TriageRecord
from backend.services.auth import get_current_user
from backend.services.auth import hash_password
from typing import Optional

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")


@router.get("/dashboard")
async def dashboard(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    recent_chats = db.query(ChatSession).filter(ChatSession.user_id == user.id).order_by(ChatSession.updated_at.desc()).limit(3).all()
    recent_triages = db.query(TriageRecord).filter(TriageRecord.user_id == user.id).order_by(TriageRecord.created_at.desc()).limit(3).all()
    total_chats = db.query(ChatSession).filter(ChatSession.user_id == user.id).count()
    total_triages = db.query(TriageRecord).filter(TriageRecord.user_id == user.id).count()
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "recent_chats": recent_chats,
        "recent_triages": recent_triages,
        "total_chats": total_chats,
        "total_triages": total_triages,
    })


@router.get("/profile")
async def profile_page(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse("profile.html", {"request": request, "user": user, "success": None, "error": None})


@router.post("/profile")
async def update_profile(
    request: Request,
    full_name: str = Form(...),
    age: int = Form(...),
    is_postpartum: str = Form(...),
    pregnancy_week: Optional[int] = Form(default=None),
    birth_method: Optional[str] = Form(default=None),
    pre_existing_conditions: Optional[str] = Form(default=None),
    new_password: Optional[str] = Form(default=None),
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user.full_name = full_name
    user.age = age
    user.is_postpartum = is_postpartum
    user.pregnancy_week = pregnancy_week if is_postpartum == "no" else None
    user.birth_method = birth_method
    user.pre_existing_conditions = pre_existing_conditions
    if new_password and len(new_password) >= 6:
        user.hashed_password = hash_password(new_password)
    db.commit()
    return templates.TemplateResponse("profile.html", {"request": request, "user": user, "success": "Profile updated successfully.", "error": None})
